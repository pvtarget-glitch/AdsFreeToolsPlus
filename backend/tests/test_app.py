import io
import os
import shutil
import socket
import subprocess
import sys
import time
import wave
from ipaddress import ip_address

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from backend.app import broker, inspector, transport
from backend.app import diagnostics as diag
from backend.app.config import Settings
from backend.app.jobs import data_path
from backend.app.main import create_app

HOST = 'http://localhost:8080'
MEDIA = 'https://media.example.org/test.wav'


def settings(tmp_path, password='', tcp_hosts=frozenset()):
    return Settings(data=tmp_path / 'data', frontend=tmp_path / 'web', password=password,
                    hosts=('localhost', '127.0.0.1'), allowed_origins=frozenset(),
                    tcp_hosts=tcp_hosts, proxies={}, cleanup_hours=24,
                    max_file=1024**2, max_output=8*1024**2, slots=2)


def request(client, path, body=None, method='POST', **kw):
    return client.request(method, path, json=body or {}, **kw)


def wav():
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as fp:
        fp.setnchannels(1)
        fp.setsampwidth(2)
        fp.setframerate(8000)
        fp.writeframes(b'\x00\x00' * 4000)
    return buf.getvalue()


def await_job(client, job, seconds=25):
    until = time.monotonic() + seconds
    while time.monotonic() < until:
        result = client.get('/api/jobs/' + job['id']).json()
        if result['status'] in ('complete', 'failed'):
            assert result['status'] == 'complete', result
            return result
        time.sleep(.10)
    pytest.fail('Media job did not finish')


@pytest.mark.parametrize('address', ['127.0.0.1', '::1', '192.168.10.8', '10.10.0.1',
                                      '169.254.0.1', '100.64.1.1', '::ffff:8.8.8.8',
                                      '64:ff9b::0808:0808', '0.0.0.0', '239.0.0.1'])
def test_non_public_validation(address):
    with pytest.raises(transport.NetworkPolicyError):
        transport.ensure_public(address)


@pytest.mark.parametrize('url', ['file:///tmp/file.txt', 'http://user:pass@example.org/',
                                 'http://example.org:8080/', 'https://bad.example.org\\foo',
                                 'http://localhost/', 'https://example.org/\r\n'])
def test_disallowed_url(url):
    with pytest.raises(transport.NetworkPolicyError):
        transport.parse_target(url)


def test_pinned_connection_and_tls_name(monkeypatch):
    class S:
        timeout = None
        def settimeout(self, n):
            self.timeout = n
        def close(self):
            pass
        def getpeercert(self):
            return {'notAfter': 'Jan  1 01:00:00 2099 GMT'}
    sock = S()
    calls = []
    def dial(ip, port):
        calls.append((str(ip), port))
        return sock
    def wrap(s, server_hostname):
        assert s is sock
        calls.append(server_hostname)
        return s
    def request_(self, method, path, body, headers):
        assert self.sock is sock and path == '/path' and headers['Host'] == 'example.org'
    monkeypatch.setattr(transport, 'resolve_public', lambda host: (ip_address('8.8.8.8'),))
    monkeypatch.setattr(transport, 'dial', dial)
    monkeypatch.setattr(transport.TLS, 'wrap_socket', wrap)
    monkeypatch.setattr(transport.http.client.HTTPConnection, 'request', request_)
    monkeypatch.setattr(transport.http.client.HTTPConnection, 'getresponse', lambda self: io.BytesIO())
    with transport.open_url('https://example.org/path'):
        pass
    assert calls == [('8.8.8.8', 443), 'example.org']


def test_dns_mixed_answers_fail_closed(monkeypatch):
    class Resolver:
        def resolve(self, host, typ, **options):
            return ['8.8.8.8'] if typ == 'A' else ['fd00::1']
    monkeypatch.setattr(transport.dns.resolver, 'Resolver', Resolver)
    with pytest.raises(transport.NetworkPolicyError):
        transport.resolve_public('example.org')


def test_worker_inet_creation_denied():
    command = """from backend.app.sandbox import restrict_worker
import socket, subprocess, sys
try:
 socket.socket(socket.AF_UNIX).close()
 unix_allowed = True
except PermissionError:
 unix_allowed = False
restrict_worker()
try:
 socket.socket(socket.AF_INET)
except PermissionError: pass
else: raise RuntimeError('IP sockets were not blocked')
x, y = socket.socketpair()
x.close(); y.close()
p = subprocess.run([sys.executable,'-c','import socket; socket.socket(socket.AF_INET)'],capture_output=True)
assert p.returncode and b'PermissionError' in p.stderr
"""
    subprocess.run([sys.executable, '-c', command], check=True, timeout=15)


def test_auth_origin_and_admin_files(tmp_path):
    cfg = settings(tmp_path, password='synthetic-integration-password')
    with TestClient(create_app(cfg), base_url=HOST) as client:
        assert client.get('/api/health').status_code == 200
        assert client.get('/api/media/history').status_code == 401
        assert client.get('/api/health', headers={'Host':'unapproved.example.org'}).status_code == 400
        assert request(client, '/api/auth/login', {'password': cfg.password},
                       headers={'Origin':'https://unapproved.example.org'}).status_code == 403
        assert request(client, '/api/auth/login', {'password': 'wrong'}).status_code == 401
        result = request(client, '/api/auth/login', {'password': cfg.password}, headers={'Origin':HOST})
        assert result.status_code == 200 and 'HttpOnly' in result.headers['set-cookie']
        assert client.get('/api/media/history').json() == []
        with client.websocket_connect('ws://localhost:8080/ws/downloads', headers={'Origin':HOST}) as ws:
            assert ws.receive_json() == {'jobs': []}
        with pytest.raises(WebSocketDisconnect):
            with client.websocket_connect('ws://localhost:8080/ws/downloads', headers={'Origin':'https://unapproved.example.org'}):
                pass
        content = b'# Netscape HTTP Cookie File\nexample.org\tFALSE\t/\tTRUE\t2000000000\tfixture\tvalue\n'
        r = client.post('/api/media/cookies', content=content,
                        headers={'Content-Type':'application/octet-stream','Origin':HOST})
        assert r.status_code == 200, r.text
        stored = cfg.data / 'config' / 'cookies.txt'
        assert stored.read_bytes() == content and (stored.stat().st_mode & 0o777) == 0o600
        assert request(client, '/api/media/cookies', method='DELETE').json() == {'configured': False}
        assert not stored.exists()
        assert request(client, '/api/media/download', {'url':MEDIA, 'proxy':'http://127.0.0.1:8080'}).status_code == 403
        assert request(client, '/api/media/update-engine').json()['updated'] is False
        assert request(client, '/api/auth/logout').json() == {'authenticated': False}
        assert client.get('/api/media/settings').status_code == 401


class FakeHttp(io.BytesIO):
    def __init__(self, data, status=200, typ='text/html', headers=()):
        super().__init__(data)
        self.status = status
        self.headers = {'Content-Type': typ, 'Content-Length': str(len(data)), **dict(headers)}
    def getheader(self, k, default=None):
        return next((v for header,v in self.headers.items() if header.lower() == k.lower()), default)
    def getheaders(self):
        return list(self.headers.items())


def fake_response(url, data, status=200, typ='text/html', headers=()):
    class C:
        target = transport.parse_target(url)
        elapsed_ms = 9
        tls = None
        response = FakeHttp(data, status, typ, headers)
        def __enter__(self):
            return self
        def __exit__(self, *exc):
            self.response.close()
    return C()


def test_reader_and_redirect_policy(tmp_path, monkeypatch):
    html = b'<html><head><title>Fixture article</title><meta property="og:title" content="Example"></head><body><main><h1>Useful article</h1><p>A long readable paragraph. ' + b'Example text. ' * 35 + b'</p><a href="/reference">Reference</a><script>window.fakeCall()</script></main></body></html>'
    def fetch(url, **opts):
        if url.endswith('/redirect'):
            return fake_response(url, b'', 302, headers=[('Location', 'file:///local')])
        return fake_response(url, html)
    monkeypatch.setattr(inspector, 'open_url', fetch)
    with TestClient(create_app(settings(tmp_path)), base_url=HOST) as client:
        r = request(client, '/api/reader', {'url':'https://example.org/post'})
        assert r.status_code == 200, r.text
        assert 'Example text' in r.json()['markdown'] and 'fakeCall' not in r.json()['markdown']
        assert {'name':'og:title','content':'Example'} in r.json()['metadata']
        assert {'text':'Reference','url':'https://example.org/reference'} in r.json()['links']
        assert request(client, '/api/reader', {'url':'https://example.org/redirect'}).status_code == 400


def test_network_one_target_opt_in(tmp_path, monkeypatch):
    monkeypatch.setattr(inspector, 'resolve_public', lambda _: (ip_address('8.8.8.8'),))
    monkeypatch.setattr(inspector, 'open_url', lambda url, **kw: fake_response(url, b''))
    monkeypatch.setattr(inspector, 'lookup_dns', lambda host, ips: {'A':['8.8.8.8']})
    monkeypatch.setattr(inspector, 'dial', lambda ip, port, timeout=0: io.BytesIO())
    with TestClient(create_app(settings(tmp_path, tcp_hosts=frozenset({'example.org'}))), base_url=HOST) as client:
        r = request(client, '/api/network/inspect', {'target':'example.org','ports':[443, 443, 80]})
        assert r.status_code == 200, r.text
        assert [x['port'] for x in r.json()['tcp']] == [443,80]
        assert r.json()['http'][0]['chain'][0]['status'] == 200
        assert request(client, '/api/network/inspect', {'target':'example.org','ports':[8080]}).status_code == 200
        assert request(client, '/api/network/inspect', {'target':'another.example.org','ports':[443, 8080]}).status_code == 400


@pytest.mark.parametrize('host', ['example.org', '8.8.8.8', '2606:4700:4700::1111'])
def test_public_web_ports_only_on_request(tmp_path, monkeypatch, host):
    ip = ip_address('8.8.8.8' if host == 'example.org' else host)
    calls = []

    def fixture_dial(address, port, timeout):
        calls.append((address, port, timeout))
        return io.BytesIO()

    monkeypatch.setattr(inspector, 'resolve_public', lambda _: (ip,))
    monkeypatch.setattr(inspector, '_fetch_chain', lambda *a, **kw: ([], None))
    monkeypatch.setattr(inspector, 'lookup_dns', lambda *a: {})
    monkeypatch.setattr(inspector, 'dial', fixture_dial)
    with TestClient(create_app(settings(tmp_path)), base_url=HOST) as client:
        url = '/api/network/inspect'
        assert request(client, url, {'target': host}).json()['tcp'] == []
        assert request(client, url, {'target': host, 'ports': [80, 8080]}).status_code == 400
        assert calls == []
        assert request(client, url, {'target': host, 'ports': [80, 443]}).status_code == 200
        assert calls == [(ip, 80, 1.5), (ip, 443, 1.5)]


@pytest.mark.skipif(not shutil.which('ffmpeg'), reason='FFmpeg executable required')
def test_real_conversion_ws_download_and_delete(tmp_path):
    with TestClient(create_app(settings(tmp_path)), base_url=HOST) as client:
        with client.websocket_connect('ws://localhost:8080/ws/downloads', headers={'Origin':HOST}) as ws:
            ws.receive_json()
            r = client.post('/api/convert?format=mp3&quality=medium', content=wav(),
                            headers={'Content-Type':'application/octet-stream','Origin':HOST})
            assert r.status_code == 202, r.text
            result = await_job(client, r.json())
            items = ws.receive_json()['jobs']
            assert items[0]['id'] == result['id']
        file = result['files'][0]
        assert file['before_bytes'] == len(wav())
        assert file['filename'].endswith('.mp3')
        got = client.get('/api/media/file/' + file['filename'])
        assert got.status_code == 200 and got.content
        assert got.headers['content-disposition'].startswith('attachment;')
        assert len(client.get('/api/media/history').json()) == 1
        assert request(client, '/api/media/file/' + file['filename'], method='DELETE').status_code == 200
        assert client.get('/api/media/history').json() == []


@pytest.mark.skipif(not shutil.which('ffmpeg'), reason='FFmpeg executable required')
def test_actual_ytdlp_over_mocked_egress(tmp_path, monkeypatch):
    calls = []
    def staged_http(url, *, method, headers, **options):
        calls.append((url, method))
        return fake_response(url, wav(), typ='audio/wav')
    monkeypatch.setattr(broker, 'open_url', staged_http)
    with TestClient(create_app(settings(tmp_path)), base_url=HOST) as client:
        metar = request(client, '/api/media/info', {'url':MEDIA})
        assert metar.status_code == 202
        result = await_job(client, metar.json())
        assert not result['info']['playlist']
        r = request(client, '/api/media/download', {'url':MEDIA,'preset':'mp3'})
        assert r.status_code == 202
        result = await_job(client, r.json())
        assert result['files'][0]['filename'].endswith('.mp3')
        assert calls and all(u == MEDIA for u,_ in calls)


def test_file_policy_and_cleanup(tmp_path):
    cfg = settings(tmp_path)
    app = create_app(cfg)
    with TestClient(app, base_url=HOST) as client:
        root = cfg.data / 'downloads'
        fake = root / ('d'*32 + '.mp3')
        outside = tmp_path / 'outside'
        outside.write_text('fixture')
        fake.symlink_to(outside)
        assert client.get('/api/media/file/' + fake.name).status_code == 404
        with pytest.raises(FileNotFoundError):
            data_path(root, '../outside')
        assert client.post('/api/media/cookies', content=b'abc',
                           headers={'Content-Type':'application/octet-stream'}).status_code == 403
        expired = root / ('a'*32 + '.mp3')
        expired.write_text('old')
        old = time.time() - 25*3600
        os.utime(expired, (old, old))
        app.state.jobs.purge()
        assert not expired.exists() and outside.read_text() == 'fixture'


def test_http_proxy_gets_numeric_connect_authority(monkeypatch):
    class Tunnel(io.BytesIO):
        written = b''
        def recv(self, n):
            return self.read(n)
        def sendall(self, value):
            self.written += value
    sock = Tunnel(b'HTTP/1.1 200 Connection established\r\n\r\n')
    monkeypatch.setattr(transport, 'dial', lambda ip, port: sock)
    proxy = transport.Proxy.parse('http://127.0.0.1:3128')
    with transport.open_tunnel(proxy, ip_address('8.8.8.8'), 443):
        assert sock.written == b'CONNECT 8.8.8.8:443 HTTP/1.1\r\nHost: 8.8.8.8:443\r\n\r\n'


def test_socks_proxy_gets_pinned_ipv4_no_domain(monkeypatch):
    class Tunnel(io.BytesIO):
        written = b''
        def recv(self, n):
            return self.read(n)
        def sendall(self, value):
            self.written += value
    sock = Tunnel(b'\x05\x00\x05\x00\x00\x01\x00\x00\x00\x00\x00\x00')
    monkeypatch.setattr(transport, 'dial', lambda ip, port: sock)
    proxy = transport.Proxy.parse('socks5://127.0.0.1:1080')
    with transport.open_tunnel(proxy, ip_address('8.8.8.8'), 443):
        assert sock.written == b'\x05\x01\x00\x05\x01\x00\x01\x08\x08\x08\x08\x01\xbb'



def test_expired_orphan_workspace_is_removed_while_upload_is_active(tmp_path):
    cfg = settings(tmp_path)
    app = create_app(cfg)
    with TestClient(app, base_url=HOST):
        jobs = app.state.jobs
        active = jobs.stage()
        orphan = jobs.work / ('a' * 32)
        orphan.mkdir()
        old = time.time() - 25 * 3600
        os.utime(active, (old, old))
        os.utime(orphan, (old, old))
        jobs.purge()
        assert active.is_dir() and not orphan.exists()
        jobs.discard(active)


def test_download_names_survive_restart(tmp_path):
    from urllib.parse import quote
    cfg = settings(tmp_path)
    app = create_app(cfg)
    title = 'Мой   ролик / \\ : * ? " < > | Test\r\n123'
    with TestClient(app, base_url=HOST):
        jobs = app.state.jobs
        folder = jobs.stage()
        (folder / 'track.mp3').write_bytes(b'audio')
        (folder / 'clip.mp4').write_bytes(b'video')
        jobs.jobs['sample'] = {}
        jobs._save('sample', folder, 'Playlist', titles={'clip.mp4': title, 'track.mp3': 'Трек'})
        original = jobs.jobs['sample']['files']
    with TestClient(create_app(cfg), base_url=HOST) as client:
        history = client.get('/api/media/history').json()
        assert len(history) == 2
        for item in history:
            assert item in original
            video = item['filename'].endswith('.mp4')
            assert item['title'] == (title if video else 'Трек')
            expected = 'Мой ролик Test 123.mp4' if video else 'Трек.mp3'
            fallback = 'Test 123.mp4' if video else 'Media.mp3'
            assert item['download_name'] == expected
            response = client.get('/api/media/file/' + item['filename'])
            assert response.content == (b'video' if video else b'audio')
            assert response.headers['content-disposition'] == (
                f"""attachment; filename="{fallback}"; filename*=UTF-8''{quote(expected)}""")


@pytest.mark.parametrize('title', ['😀' * 300, 'А' * 240, 'NUL', ' . ', 'Clip.mp3'])
def test_download_name_limits(title):
    from backend.app.names import download_name
    name = download_name({'filename': 'a' * 32 + '.mp3', 'title': title})
    assert len(name) <= 120 and len(name.encode()) <= 255
    assert name.endswith('.mp3') and name not in ('NUL.mp3', '.mp3', 'Clip.mp3.mp3')


@pytest.mark.parametrize('kind', ['hls', 'dash'])
def test_segmented_download_via_worker(tmp_path, monkeypatch, kind):
    """Real manifests, fragments, redirects, yt-dlp, Unix broker and FFmpeg."""
    fixture = tmp_path / 'fixture'
    fixture.mkdir()
    manifest = 'stream.m3u8' if kind == 'hls' else 'stream.mpd'
    mime = 'application/vnd.apple.mpegurl' if kind == 'hls' else 'application/dash+xml'
    mux = ['-hls_time', '1', '-hls_list_size', '0'] if kind == 'hls' else ['-seg_duration', '1']
    subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'sine=frequency=440:duration=9',
                    '-c:a', 'aac', '-f', kind, *mux, manifest], cwd=fixture, check=True)
    served = set()

    def staged_http(url, **opts):
        from urllib.parse import urlsplit
        name = urlsplit(url).path.split('/')[-1]
        if name == manifest:
            return fake_response(url, (fixture / name).read_bytes(), typ=mime)
        if '/cdn/' not in url:
            return fake_response(url, b'', 302, headers=[('Location', '/cdn/' + name)])
        served.add(name)
        return fake_response(url, (fixture / name).read_bytes(), typ='application/octet-stream')

    monkeypatch.setattr(broker, 'open_url', staged_http)
    with TestClient(create_app(settings(tmp_path)), base_url=HOST) as client:
        url = 'https://media.example.org/' + manifest
        r = request(client, '/api/media/download', {'url':url, 'preset':'mp3'})
        result = await_job(client, r.json())
        assert len(served) >= 8
        output = tmp_path / 'data' / 'downloads' / result['files'][0]['filename']
        duration = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                            '-of', 'csv=p=0', str(output)])
        assert 8.9 < float(duration) < 9.5


@pytest.mark.parametrize('message, expected', [
    ('HTTP Error 403: Forbidden', diag.DENIED),
    ('Sign in to confirm your age', diag.DENIED),
    ('login required', diag.DENIED),
    ('HTTP Error 429', diag.RATE),
    ('Too Many Requests', diag.RATE),
    ('[Errno 27] File too large', diag.SIZE),
    ('Read timed out', diag.TIMEOUT),
    ('Connection reset by peer', diag.TIMEOUT),
    ('Destination denied', diag.POLICY),
    ('Unknown error', diag.UNKNOWN),
])
def test_safe_media_diagnostic(message, expected):
    err = RuntimeError(f'{message}: /app/data/private?token=secret')
    assert diag.classify(err) == expected
    assert 'secret' not in diag.classify(err)


@pytest.mark.parametrize('reason', [diag.DENIED, diag.RATE, diag.TIMEOUT, diag.SIZE, diag.POLICY])
def test_real_worker_reports_broker_reason(tmp_path, monkeypatch, reason):
    def staged_http(url, **opts):
        if reason == diag.POLICY:
            raise transport.NetworkPolicyError('private /app/path')
        if reason == diag.TIMEOUT:
            raise ConnectionResetError('private details')
        if reason == diag.SIZE:
            return fake_response(url, b'', headers=[('Content-Length', str(9 * 1024**2))])
        return fake_response(url, b'private details', 403 if reason == diag.DENIED else 429)

    monkeypatch.setattr(broker, 'open_url', staged_http)
    with TestClient(create_app(settings(tmp_path)), base_url=HOST) as client:
        r = request(client, '/api/media/download', {'url':MEDIA, 'preset':'mp3'})
        job_id = r.json()['id']
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            job = client.get('/api/jobs/' + job_id).json()
            if job['status'] in ('complete', 'failed'):
                assert job['status'] == 'failed' and job['error'] == reason, job
                return
            time.sleep(.25)
        pytest.fail('Worker did not terminate')


def test_media_limits(monkeypatch):
    monkeypatch.delenv('MAX_OUTPUT_MIB', raising=False)
    assert Settings.from_env().max_output == 2048 * 1024**2
    monkeypatch.setenv('MAX_OUTPUT_MIB', '768')
    assert Settings.from_env().max_output == 768 * 1024**2
    with broker.EgressBroker() as gateway:
        for _ in range(1200):
            gateway.spend(count=1)
        with pytest.raises(ValueError, match='budget exhausted'):
            gateway.spend(count=gateway.calls_left + 1)


def wait_for_state(client, job, want, check=lambda _: True):
    until = time.monotonic() + 30
    while time.monotonic() < until:
        result = client.get('/api/jobs/' + job['id']).json()
        if result['status'] == want and check(result):
            return result
        if result['status'] in {'failed', 'complete', 'cancelled'} and result['status'] != want:
            pytest.fail(str(result))
        time.sleep(.025)
    pytest.fail(f'No {want} state: {result!r}')


@pytest.mark.parametrize('stop', ['resume', 'cancel', 'restart'])
def test_media_control_range_and_slot(tmp_path, monkeypatch, stop):
    data = b'RIFF' + b'A' * (4 * 1024**2)
    ranges = []
    remaining = data

    class SlowHttp(FakeHttp):
        def read1(self, size):
            time.sleep(.02)
            return super().read1(size)

    def staged_http(url, *, method, headers, **options):
        nonlocal remaining
        start = 0
        if value := next((v for k, v in headers.items() if k.lower() == 'range'), None):
            start = int(value.split('=')[1].split('-')[0])
            ranges.append(start)
        if url.endswith('probe.wav'):
            return fake_response(url, wav(), typ='audio/wav')
        if stop == 'restart' and start:
            # An origin ignoring Range should trigger yt-dlp's normal restart.
            start = 0
        remaining = data[start:]
        response_headers = {'Content-Range': f'bytes {start}-{len(data)-1}/{len(data)}'} if start else {}
        fake = fake_response(url, b'')
        fake.response = SlowHttp(remaining, 206 if start else 200, 'audio/wav', response_headers.items())
        return fake

    monkeypatch.setattr(broker, 'open_url', staged_http)
    cfg = settings(tmp_path)
    cfg.slots = 1
    app = create_app(cfg)
    with TestClient(app, base_url=HOST) as client:
        j = request(client, '/api/media/download', {'url':MEDIA, 'preset':'format', 'format_id':'wav'}).json()
        started = wait_for_state(client, j, 'downloading', lambda j: (j.get('bytes') or 0) > 65536)
        route = f"/api/jobs/{j['id']}"
        assert request(client, route + '/pause').status_code == 202
        paused = wait_for_state(client, j, 'paused')
        assert paused['percent'] == started['percent'] or paused['percent'] >= started['percent']
        folder = app.state.jobs.work / j['id']
        part, = folder.glob('*.part')
        size = part.stat().st_size
        assert 0 < size < len(data)
        os.utime(folder, (0, 0))
        app.state.jobs.purge()
        assert part.exists()
        with client.websocket_connect('ws://localhost:8080/ws/downloads', headers={'Origin':HOST}) as ws:
            assert any(row['id'] == j['id'] and row['status'] == 'paused' for row in ws.receive_json()['jobs'])
        probe = request(client, '/api/media/info', {'url':'https://media.example.org/probe.wav'})
        assert probe.status_code == 202
        await_job(client, probe.json())
        if stop == 'cancel':
            assert request(client, route + '/cancel').status_code == 202
            assert wait_for_state(client, j, 'cancelled').get('error') is None
            assert not folder.exists()
        else:
            assert request(client, route + '/resume').status_code == 202
            final = await_job(client, j)
            assert size in ranges
            assert client.get('/api/media/file/' + final['files'][0]['filename']).content == data
            assert not folder.exists()


def test_job_control_access(tmp_path):
    with TestClient(create_app(settings(tmp_path, password='secret')), base_url=HOST) as client:
        route = '/api/jobs/123/cancel'
        assert request(client, route).status_code == 401
        assert request(client, route, headers={'Origin':'https://evil.example'}).status_code == 403


def test_cancel_before_worker_starts(tmp_path):
    import threading
    from backend.app.jobs import JobStore
    jobs = JobStore(tmp_path, slots=1)
    unblock = threading.Event()
    blocker = jobs.pool.submit(unblock.wait, 10)
    try:
        job = jobs.submit('download', {'url':MEDIA})
        folder = jobs.work / job['id']
        assert folder.is_dir()
        cancelled = jobs.change(job['id'], 'cancel')
        assert cancelled['status'] == 'cancelled'
        assert not folder.exists()
        next_job = jobs.submit('download', {'url':MEDIA})
        assert jobs.change(next_job['id'], 'cancel')['status'] == 'cancelled'
    finally:
        unblock.set()
        blocker.result()
        jobs.close()
    assert jobs.snapshot(job['id'])['status'] == 'cancelled'


def test_cancel_kills_process_group(tmp_path, monkeypatch):
    from backend.app.jobs import JobStore
    real = subprocess.Popen
    program = """
import json, os, signal, sys, time
sys.stdin.readline()
signal.signal(signal.SIGTERM, signal.SIG_IGN)
child = os.fork()
if not child:
    while True:
        time.sleep(1)
open('child-pid', 'w').write(str(child))
print(json.dumps({'kind':'progress','status':'downloading','bytes':1}),flush=True)
while True:
    time.sleep(1)
"""
    def mock_worker(args, **kw):
        return real([sys.executable, '-c', program], **kw)
    monkeypatch.setattr(subprocess, 'Popen', mock_worker)
    with TestClient(create_app(settings(tmp_path)), base_url=HOST) as client:
        j = request(client, '/api/media/download', {'url':MEDIA, 'preset':'mp3'}).json()
        wait_for_state(client, j, 'downloading')
        folder = tmp_path / 'data/downloads/.work' / j['id']
        child = int((folder / 'child-pid').read_text())
        response = request(client, '/api/jobs/' + j['id'] + '/cancel')
        assert response.status_code == 202
        assert response.json()['status'] == 'cancelling'
        wait_for_state(client, j, 'cancelled')
        proc_status = __import__('pathlib').Path(f'/proc/{child}/stat')
        try:
            assert proc_status.read_text().split(') ',1)[1][0] == 'Z'
        except FileNotFoundError:
            pass
        assert not folder.exists()
