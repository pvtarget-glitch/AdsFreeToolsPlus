"""Deny IP sockets in a worker process and all descendants, even on exec."""
import ctypes
import errno
import socket
import sys


class ArgCompare(ctypes.Structure):
    _fields_ = [('arg', ctypes.c_uint), ('op', ctypes.c_uint),
                ('datum_a', ctypes.c_uint64), ('datum_b', ctypes.c_uint64)]


def restrict_worker():
    if sys.platform != 'linux':
        raise RuntimeError('Media workers require Linux libseccomp')
    lib = ctypes.CDLL('libseccomp.so.2')
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(38, 1, 0, 0, 0) != 0:  # PR_SET_NO_NEW_PRIVS
        raise RuntimeError('Could not set no_new_privs')
    lib.seccomp_init.argtypes = [ctypes.c_uint32]
    lib.seccomp_init.restype = ctypes.c_void_p
    lib.seccomp_syscall_resolve_name.argtypes = [ctypes.c_char_p]
    lib.seccomp_rule_add_array.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int,
                                           ctypes.c_uint, ctypes.POINTER(ArgCompare)]
    lib.seccomp_load.argtypes = [ctypes.c_void_p]
    lib.seccomp_release.argtypes = [ctypes.c_void_p]
    context = lib.seccomp_init(0x7fff0000)  # SCMP_ACT_ALLOW
    if not context:
        raise RuntimeError('Could not initialize the worker sandbox')
    deny = 0x00050000 | errno.EPERM  # SCMP_ACT_ERRNO
    try:
        for name in ('socket', 'socketpair', 'socketcall', 'io_uring_setup',
                     'io_uring_enter', 'io_uring_register', 'ptrace',
                     'process_vm_writev', 'process_vm_readv', 'pidfd_getfd', 'bpf', 'setns'):
            call = lib.seccomp_syscall_resolve_name(name.encode())
            if call < 0:
                if name == 'socket':
                    raise RuntimeError('Missing socket syscall in sandbox')
                continue
            compare = ArgCompare(0, 1, socket.AF_UNIX, 0)  # SCMP_CMP_NE
            count = 1 if name == 'socketpair' else 0
            if lib.seccomp_rule_add_array(context, deny, call, count,
                                          ctypes.pointer(compare) if count else None) != 0:
                raise RuntimeError(f'Could not install network isolation: {name}')
        if lib.seccomp_load(context) != 0:
            raise RuntimeError('Could not load worker sandbox')
    finally:
        lib.seccomp_release(context)
