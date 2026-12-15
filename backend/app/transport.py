"""Small HTTP client with DNS pinning. Never delegate a target name to a proxy."""
from __future__ import annotations

import http.client
from contextlib import suppress
import ipaddress
import re
import socket
import ssl
import threading
import time
from dataclasses import dataclass
from urllib.parse import quote, urljoin, urlsplit, urlunsplit

import dns.resolver


class NetworkPolicyError(ValueError):
    """Invalid destination or transport not permitted by policy."""


BLOCKS = tuple(ipaddress.ip_network(n) for n in (
    '64:ff9b::/96', '64:ff9b:1::/48', '2001::/32', '2002::/16', '::/96',
))
HOST_RE = re.compile(r'(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$')
REDIRECTS = {301, 302, 303, 307, 308}
SAFE_HEADERS = {
    'accept', 'accept-language', 'user-agent', 'referer', 'origin', 'range',
    'if-modified-since', 'if-none-match', 'content-type', 'cookie', 'authorization',
}
TLS = ssl.create_default_context()


def normalize_host(host: str) -> str:
    if not host or '%' in host or len(host) > 253:
        raise NetworkPolicyError('Invalid host')
    try:
        return str(ipaddress.ip_address(host))
    except ValueError:
        pass
    try:
        host = host.removesuffix('.').encode('idna').decode('ascii').lower()
    except UnicodeError as exc:
        raise NetworkPolicyError('Invalid host') from exc
    if not HOST_RE.fullmatch(host) or host.endswith(('.localhost', '.local', '.internal', '.test', '.invalid', '.home.arpa')):
        raise NetworkPolicyError('A public fully qualified domain name or IP is required')
    return host


def ensure_public(address):
    ip = ipaddress.ip_address(address)
    if (not ip.is_global or ip.is_multicast or ip.is_loopback or ip.is_link_local
            or ip.is_reserved or ip.is_unspecified or getattr(ip, 'ipv4_mapped', None) is not None
            or any(ip.version == net.version and ip in net for net in BLOCKS)):
        raise NetworkPolicyError('Non-public destinations are not permitted')
    return ip


def resolve_public(host: str):
    try:
        raw = [ipaddress.ip_address(host)]
    except ValueError:
        resolver = dns.resolver.Resolver()
        raw = []
        # Fail closed on resolver errors, not just on a private result.
        for typ in ('A', 'AAAA'):
            try:
                raw.extend(ipaddress.ip_address(str(x)) for x in resolver.resolve(
                    host + '.', typ, lifetime=2.5, search=False
                ))
            except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN):
                continue
    if not raw:
        raise NetworkPolicyError('No public DNS answers')
    return tuple(dict.fromkeys(ensure_public(ip) for ip in raw))


@dataclass(frozen=True)
class Target:
    scheme: str
    host: str
    port: int
    path: str
    url: str

    @property
    def authority(self):
        host = f'[{self.host}]' if ':' in self.host else self.host
        return host if self.port == (80 if self.scheme == 'http' else 443) else f'{host}:{self.port}'


def parse_target(url: str) -> Target:
    if not isinstance(url, str) or not 1 <= len(url) <= 8192 or re.search(r'[\x00-\x20\x7f\\]', url):
        raise NetworkPolicyError('Invalid URL')
    try:
        p = urlsplit(url)
        if p.scheme not in ('http', 'https') or not p.hostname or p.username is not None or p.password is not None:
            raise NetworkPolicyError('Only HTTP(S) URLs without credentials are allowed')
        host = normalize_host(p.hostname)
        port = p.port if p.port is not None else (443 if p.scheme == 'https' else 80)
    except (ValueError, UnicodeError) as exc:
        raise NetworkPolicyError('Invalid HTTP(S) URL') from exc
    if port not in (80, 443):
        raise NetworkPolicyError('HTTP inspection and downloads are limited to ports 80 and 443')
    path = quote(p.path or '/', safe="/%:@!$&'()*+,;=-._~")
    query = quote(p.query, safe="=&?/%[]:@!$'()*+,;~-._")
    path_query = path + ('?' + query if query else '')
    authority = f'[{host}]' if ':' in host else host
    if port != (443 if p.scheme == 'https' else 80):
        authority += ':' + str(port)
    return Target(p.scheme, host, port, path_query, urlunsplit((p.scheme, authority, path, query, '')))


def dial(ip, port, timeout=4):
    # Numeric address, explicit family, no second resolution.
    sock = socket.socket(socket.AF_INET6 if ip.version == 6 else socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        sock.connect((str(ip), port))
    except BaseException:
        sock.close()
        raise
    return sock


@dataclass(frozen=True)
class Proxy:
    scheme: str
    host: str
    port: int

    @classmethod
    def parse(cls, value):
        try:
            p = urlsplit(value)
            if (p.scheme not in ('http', 'socks5') or p.username is not None or p.password is not None
                    or p.path not in ('', '/') or p.query or p.fragment or p.port is None
                    or p.port == 0 or not p.hostname):
                raise ValueError()
            return cls(p.scheme, normalize_host(p.hostname), p.port)
        except (ValueError, UnicodeError) as exc:
            raise NetworkPolicyError('Use an approved http://host:port or socks5://host:port proxy without credentials') from exc


def recv_exact(sock, length):
    data = b''
    while len(data) < length:
        block = sock.recv(length - len(data))
        if not block:
            raise OSError('Proxy closed connection')
        data += block
    return data


def open_tunnel(proxy, ip, port):
    # A private proxy is deliberately allowed only via an operator-approved literal URL.
    try:
        proxy_ip = ipaddress.ip_address(proxy.host)
    except ValueError:
        proxy_ip = resolve_public(proxy.host)[0]
    sock = dial(proxy_ip, proxy.port)
    try:
        if proxy.scheme == 'socks5':
            sock.sendall(b'\x05\x01\x00')
            if recv_exact(sock, 2) != b'\x05\x00':
                raise OSError('Proxy requires unsupported authentication')
            sock.sendall(b'\x05\x01\x00' + (b'\x01' if ip.version == 4 else b'\x04') + ip.packed + port.to_bytes(2, 'big'))
            version, status, _, atyp = recv_exact(sock, 4)
            if version != 5 or status != 0:
                raise OSError('Proxy tunnel refused')
            count = {1: 4, 4: 16}.get(atyp)
            if count is None:
                if atyp != 3:
                    raise OSError('Invalid proxy response')
                count = recv_exact(sock, 1)[0]
            recv_exact(sock, count + 2)
        else:
            addr = f'[{ip}]:{port}' if ip.version == 6 else f'{ip}:{port}'
            sock.sendall(f'CONNECT {addr} HTTP/1.1\r\nHost: {addr}\r\n\r\n'.encode('ascii'))
            status = b''
            while not status.endswith(b'\r\n\r\n'):
                left = recv_exact(sock, 1)
                status += left
                if len(status) > 8192:
                    raise OSError('Invalid proxy response')
            if not re.match(rb'HTTP/1\.[01] 200(?: |[\r\n])', status):
                raise OSError('Proxy tunnel refused')
        return sock
    except BaseException:
        sock.close()
        raise


def safe_headers(headers, *, media=False):
    allowed = SAFE_HEADERS if media else {'accept', 'user-agent'}
    out = {'User-Agent': 'AdsFreeToolsPlus/0.1', 'Accept-Encoding': 'identity', 'Connection': 'close'}
    for k, v in (headers or {}).items():
        if not isinstance(k, str) or not isinstance(v, str):
            continue
        key = k.lower()
        allowed_vendor = media and re.fullmatch(r'x-(?:youtube|goog)-[a-z0-9-]{1,60}', key)
        if key not in allowed and not allowed_vendor:
            continue
        if not v.isascii() or any(ord(c) < 32 or ord(c) == 127 for c in v) or len(v) > 16384:
            raise NetworkPolicyError('Invalid request headers')
        out[key] = v
    return out


def socket_deadline(sock, seconds):
    def expire():
        with suppress(OSError):
            sock.shutdown(socket.SHUT_RDWR)
    task = threading.Timer(seconds, expire)
    task.daemon = True
    task.start()
    return task


class OpenResponse:
    def __init__(self, client, response, target, ip, started, tls, timer):
        self.client, self.response, self.target, self.ip = client, response, target, ip
        self.tls = tls
        self.timer = timer
        self.elapsed_ms = round((time.monotonic() - started) * 1000)
    def __enter__(self):
        return self
    def __exit__(self, *exc):
        self.timer.cancel()
        self.response.close()
        self.client.close()


def open_url(url, *, method='GET', headers=None, body=None, proxy=None, media=False):
    target = parse_target(url)
    if method not in ('GET', 'HEAD', 'POST') or (not media and method == 'POST'):
        raise NetworkPolicyError('Unsupported HTTP method')
    if body is not None and (method != 'POST' or not isinstance(body, bytes) or len(body) > 512 * 1024):
        raise NetworkPolicyError('Invalid HTTP request body')
    checked = resolve_public(target.host)
    # Try a maximum of two already-validated DNS answers if one address family is unavailable.
    ordered = sorted(checked, key=lambda a: a.version != 4)[:2]
    started = time.monotonic()
    last_error = None
    for ip in ordered:
        client = http.client.HTTPConnection(target.host, target.port, timeout=6)
        sock = None
        header_timer = None
        try:
            sock = open_tunnel(proxy, ip, target.port) if proxy else dial(ip, target.port)
            peer = None
            if target.scheme == 'https':
                sock = TLS.wrap_socket(sock, server_hostname=target.host)
                peer = sock.getpeercert()
            sock.settimeout(6)
            client.sock = sock
            header_timer = socket_deadline(sock, 12)
            request_headers = safe_headers(headers, media=media)
            request_headers['Host'] = target.authority
            client.request(method, target.path, body=body, headers=request_headers)
            response = client.getresponse()
            header_timer.cancel()
            return OpenResponse(client, response, target, ip, started, peer,
                                socket_deadline(sock, 1100 if media else 12))
        except ssl.SSLCertVerificationError:
            if header_timer:
                header_timer.cancel()
            client.close()
            if sock:
                sock.close()
            raise
        except (OSError, http.client.HTTPException) as exc:
            last_error = exc
            if header_timer:
                header_timer.cancel()
            client.close()
            if sock:
                sock.close()
    raise OSError('Upstream connection failed') from last_error


def safe_redirect(current, location):
    new = parse_target(urljoin(current, location)).url
    if current.startswith('https:') and new.startswith('http:'):
        raise NetworkPolicyError('HTTPS downgrade refused')
    return new


def read_limited(response, max_bytes, deadline_seconds=12):
    mime_encoding = response.getheader('Content-Encoding', 'identity').lower()
    if mime_encoding not in ('identity', ''):
        raise NetworkPolicyError('Unexpected compressed HTTP response')
    hint = response.getheader('Content-Length')
    if hint and hint.isdigit() and int(hint) > max_bytes:
        raise NetworkPolicyError('Response exceeds size limit')
    end = time.monotonic() + deadline_seconds
    acc = bytearray()
    while len(acc) <= max_bytes:
        if time.monotonic() > end:
            raise TimeoutError('Response timed out')
        chunk = response.read1(min(65536, max_bytes + 1 - len(acc)))
        if not chunk:
            return bytes(acc)
        acc.extend(chunk)
    raise NetworkPolicyError('Response exceeds size limit')
