"""Private, bounded HTTP broker for workers without Internet sockets."""
from __future__ import annotations

import base64
import json
import os
import socket
import socketserver
import threading
import time

from . import diagnostics as diag
from .transport import NetworkPolicyError, open_url


class EgressBroker:
    """Private inherited control socket; send a fresh connected Unix FD per request."""
    def __init__(self, *, proxy=None, max_bytes=2048 * 1024**2, seconds=1200, max_calls=10000):
        self.proxy = proxy
        self.failure = None
        self.bytes_left = max_bytes
        self.calls_left = max_calls
        self.deadline = time.monotonic() + seconds
        self.lock = threading.Lock()
        self.slots = threading.BoundedSemaphore(1)
        self.control, self.child = socket.socketpair()

    def spend(self, *, count=0, size=0):
        with self.lock:
            self.bytes_left -= size
            self.calls_left -= count
            if self.bytes_left < 0:
                raise ValueError(diag.SIZE)
            if self.calls_left < 0:
                raise ValueError(diag.CALLS)
            if time.monotonic() >= self.deadline:
                raise TimeoutError()

    def serve(self):
        try:
            while True:
                data, fds, flags, _ = socket.recv_fds(self.control, 1, 1)
                if data != b'R' or len(fds) != 1 or flags & socket.MSG_CTRUNC:
                    for fd in fds:
                        os.close(fd)
                    return
                fd = fds[0]
                try:
                    connected = socket.socket(fileno=fd)
                except OSError:
                    os.close(fd)
                    continue
                with connected:
                    os.set_inheritable(connected.fileno(), False)
                    if connected.family == socket.AF_UNIX and connected.type == socket.SOCK_STREAM:
                        BrokerHandler(connected, None, self)
        except OSError:
            return

    def __enter__(self):
        self.thread = threading.Thread(target=self.serve, daemon=True)
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.child.close()
        try:
            self.control.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        self.control.close()
        self.thread.join(timeout=8)


class BrokerHandler(socketserver.StreamRequestHandler):
    def handle(self):
        self.connection.settimeout(8)
        if not self.server.slots.acquire(blocking=False):
            self.send_meta({'error': 'Network request limit reached'})
            return
        started = False
        try:
            self.server.failure = None
            self.server.spend(count=1)
            raw = self.rfile.readline(800_000)
            if not raw.endswith(b'\n'):
                raise NetworkPolicyError('Invalid worker request')
            msg = json.loads(raw)
            payload = base64.b64decode(msg['body'], validate=True) if msg.get('body') is not None else None
            if (not isinstance(msg['headers'], dict) or len(msg['headers']) > 80):
                raise NetworkPolicyError('Invalid worker headers')
            with open_url(msg['url'], method=msg['method'], headers=msg['headers'], body=payload,
                          proxy=self.server.proxy, media=True) as upstream:
                r = upstream.response
                self.server.failure = {403: diag.DENIED, 429: diag.RATE}.get(r.status)
                hint = r.getheader('Content-Length')
                if msg['method'] != 'HEAD' and hint and hint.isdigit() and int(hint) > self.server.bytes_left:
                    raise ValueError(diag.SIZE)
                if r.getheader('Content-Encoding', 'identity').lower() not in ('identity', ''):
                    raise NetworkPolicyError('Unexpected compressed HTTP response')
                headers = [(k, v) for k, v in r.getheaders()
                           if k.lower() not in {'connection', 'transfer-encoding', 'content-encoding'}]
                self.send_meta({
                    'status': r.status, 'target': upstream.target.url,
                    'headers': headers,
                })
                started = True
                if msg['method'] == 'HEAD' or r.status in (301, 302, 303, 307, 308):
                    self.wfile.write(bytes(4))
                    return
                while True:
                    self.server.spend()
                    block = r.read1(65536)
                    if not block:
                        self.wfile.write(bytes(4))
                        break
                    self.server.spend(size=len(block))
                    self.wfile.write(len(block).to_bytes(4, "big") + block)
        except Exception as exc:
            if str(exc) in (diag.SIZE, diag.CALLS):
                self.server.failure = str(exc)
            elif not self.server.failure:
                self.server.failure = diag.classify(exc)
            # Never include upstream URLs, response content or cookies in diagnostics.
            if not started:
                try:
                    self.send_meta({'error': 'Destination denied' if isinstance(exc, NetworkPolicyError) else 'Upstream request failed'})
                except OSError:
                    pass
        finally:
            self.server.slots.release()

    def send_meta(self, data):
        self.wfile.write(json.dumps(data, ensure_ascii=True).encode() + b'\n')
