from __future__ import annotations

import asyncio
import hashlib
import hmac
import re
import secrets
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager, suppress
from importlib.metadata import version
from pathlib import Path
from typing import Annotated, Literal
from urllib.parse import urlsplit

from fastapi import FastAPI, HTTPException, Request, Response, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from pydantic import BaseModel, ConfigDict, Field, model_validator
from starlette.staticfiles import StaticFiles

from .config import Settings
from .inspector import inspect_network, read_page
from .names import disposition
from .jobs import Busy, JobStore, atomic_write, data_path
from .transport import NetworkPolicyError, REDIRECTS, open_url, parse_target, read_limited, safe_redirect

COOKIE = 'aftplus_session'
SESSION_SECONDS = 8 * 3600
MAX_COOKIES = 512 * 1024
UPLOAD_PATHS = ('/api/convert', '/api/media/cookies')
CACHE_HEADERS = {'Cache-Control': 'no-store'}
SECURITY_HEADERS = {
    'Cross-Origin-Opener-Policy': 'same-origin',
    'Cross-Origin-Embedder-Policy': 'require-corp',
    'X-Content-Type-Options': 'nosniff',
    'X-Frame-Options': 'DENY',
    'Referrer-Policy': 'no-referrer',
}


class Model(BaseModel):
    model_config = ConfigDict(extra='forbid')


class Login(Model):
    password: str = Field(max_length=1024)


class Link(Model):
    url: str = Field(min_length=8, max_length=8192)


class MediaInfo(Link):
    proxy: str | None = Field(default=None, max_length=500)


class Download(MediaInfo):
    preset: Literal['video', 'mp3', 'flac', 'm4a', 'format'] = 'video'
    format_id: str | None = Field(default=None, pattern=r'^[A-Za-z0-9._-]{1,60}$')

    @model_validator(mode='after')
    def require_format(self):
        if self.preset == 'format' and not self.format_id:
            raise ValueError('Select a format')
        return self


class Network(Model):
    target: str = Field(min_length=1, max_length=8192)
    ports: list[Annotated[int, Field(ge=1, le=65535)]] = Field(default_factory=list, max_length=4)


class RateLimit:
    def __init__(self):
        self.by_key = defaultdict(deque)

    def permit(self, mode, ip, count, window):
        now = time.monotonic()
        if len(self.by_key) >= 512:
            for k, entries in list(self.by_key.items()):
                if not entries or entries[-1] < now - 120:
                    self.by_key.pop(k)
            if len(self.by_key) >= 512 and (mode, ip) not in self.by_key:
                return False
        events = self.by_key[mode, ip]
        while events and events[0] <= now - window:
            events.popleft()
        if len(events) >= count:
            return False
        events.append(now)
        return True


def valid_host(raw, hosts):
    try:
        u = urlsplit('http://' + raw)
        name = f'[{u.hostname}]' if u.hostname and ':' in u.hostname else u.hostname
        return bool(name and name in hosts and u.port != 0 and not u.path and not u.query and not u.fragment
                    and u.username is None and u.password is None and raw.isascii())
    except (ValueError, UnicodeError):
        return False


def same_origin(origin, host, scheme, allowed):
    if not origin or not host:
        return False
    expected = ('https' if scheme in ('https', 'wss') else 'http') + '://' + host
    return origin == expected or origin in allowed


def cookie_valid(token, secret):
    try:
        expiry, signature = token.split('.')
        number = int(expiry)
        if number <= time.time() or number > time.time() + SESSION_SECONDS + 1:
            return False
        return hmac.compare_digest(signature, hmac.new(secret, expiry.encode(), hashlib.sha256).hexdigest())
    except (AttributeError, ValueError, TypeError):
        return False


def cookie_format(content):
    if len(content) > MAX_COOKIES:
        raise ValueError('Cookie file exceeds 512 KiB')
    try:
        raw = content.decode('utf-8-sig')
    except UnicodeError as exc:
        raise ValueError('Use a UTF-8 Netscape cookies.txt file') from exc
    if not raw.splitlines() or raw.splitlines()[0] not in ('# Netscape HTTP Cookie File', '# HTTP Cookie File'):
        raise ValueError('Use a Netscape cookies.txt file')
    cookies = 0
    for line in raw.splitlines():
        if line.startswith('#HttpOnly_'):
            line = line.removeprefix('#HttpOnly_')
        elif not line or line.startswith('#'):
            continue
        fields = line.split('\t')
        if (len(fields) != 7 or fields[1] not in ('TRUE', 'FALSE') or fields[3] not in ('TRUE', 'FALSE')
                or not re.fullmatch(r'\d{0,14}', fields[4]) or not fields[5] or not fields[0]):
            raise ValueError('Malformed cookie line')
        cookies += 1
        if cookies > 1200:
            raise ValueError('Cookie count exceeds 1200')
    if not cookies:
        raise ValueError('Cookie file contains no entries')
    return raw.encode()


async def collect(request, limit, sink):
    length = request.headers.get('content-length')
    if length is None or not length.isascii() or not length.isdigit() or len(length) > 10:
        raise HTTPException(411, 'A finite Content-Length is required')
    if int(length) > limit:
        raise HTTPException(413, 'File exceeds the upload limit')
    actual = 0
    try:
        async with asyncio.timeout(90):
            async for chunk in request.stream():
                actual += len(chunk)
                if actual > limit or actual > int(length):
                    raise HTTPException(413, 'File exceeds the upload limit')
                if chunk:
                    await asyncio.to_thread(sink, chunk)
    except TimeoutError as exc:
        raise HTTPException(408, 'Upload timed out') from exc
    if actual != int(length) or not actual:
        raise HTTPException(400, 'Upload incomplete or empty')
    return actual


def create_app(settings=None):
    cfg = settings or Settings.from_env()
    secret = secrets.token_bytes(32)
    rates = RateLimit()
    inspector_slots = asyncio.Semaphore(2)

    @asynccontextmanager
    async def life(app):
        app.state.jobs = JobStore(cfg.data, ttl_hours=cfg.cleanup_hours, max_file=cfg.max_file,
                                 max_output=cfg.max_output, slots=cfg.slots)
        async def cleanup():
            while True:
                await asyncio.sleep(600)
                await asyncio.to_thread(app.state.jobs.purge)
        task = asyncio.create_task(cleanup())
        try:
            yield
        finally:
            task.cancel()
            with suppress(asyncio.CancelledError):
                await task
            await asyncio.to_thread(app.state.jobs.close)

    app = FastAPI(title='AdsFreeToolsPlus', version='0.1.0', lifespan=life,
                  docs_url=None, redoc_url=None, openapi_url=None)

    def is_auth(obj):
        return not cfg.password or cookie_valid(obj.cookies.get(COOKIE, ''), secret)

    def ip(obj):
        return obj.client.host if obj.client else 'unknown'

    def check_rate(obj, key, count, window=60):
        if not rates.permit(key, ip(obj), count, window):
            raise HTTPException(429, 'Too many requests; wait and retry')

    def guard_result(status, detail):
        return JSONResponse({'detail': detail}, status_code=status, headers={**SECURITY_HEADERS, **CACHE_HEADERS})

    @app.middleware('http')
    async def enforce(request, call_next):
        path = request.url.path
        raw_host = request.headers.get('host', '')
        if not valid_host(raw_host, cfg.hosts):
            return guard_result(400, 'Unapproved Host header')
        if path.startswith('/api/'):
            if request.method not in ('GET', 'HEAD', 'OPTIONS'):
                origin = request.headers.get('origin')
                if (request.headers.get('sec-fetch-site') == 'cross-site'
                        or (origin and not same_origin(origin, raw_host, request.url.scheme, cfg.allowed_origins))):
                    return guard_result(403, 'Cross-origin request rejected')
                if path in UPLOAD_PATHS and request.method == 'POST':
                    if request.headers.get('content-type', '').lower().split(';')[0] != 'application/octet-stream':
                        return guard_result(415, 'Use an application/octet-stream upload')
                else:
                    if request.headers.get('content-type', '').lower().split(';')[0] != 'application/json':
                        return guard_result(415, 'Use application/json')
                    length = request.headers.get('content-length', '')
                    if not length.isascii() or not length.isdigit() or len(length) > 5 or int(length) > 32768:
                        return guard_result(413, 'JSON body is missing or exceeds 32 KiB')
            if path not in ('/api/health', '/api/auth/status', '/api/auth/login') and not is_auth(request):
                return guard_result(401, 'Enter the server password')
        response = await call_next(request)
        for k, v in SECURITY_HEADERS.items():
            response.headers.setdefault(k, v)
        if path.startswith('/api/') or path in ('/', '/sw.js', '/registerSW.js', '/manifest.webmanifest'):
            response.headers['Cache-Control'] = 'no-store'
        return response

    @app.exception_handler(NetworkPolicyError)
    async def rejected(_, exc):
        return guard_result(400, str(exc))

    @app.exception_handler(Busy)
    async def busy(_, exc):
        return guard_result(429, str(exc))

    from fastapi.exceptions import RequestValidationError
    @app.exception_handler(RequestValidationError)
    async def invalid(_, exc):
        # Do not echo raw request fields (which can include credentials).
        return guard_result(422, 'Invalid parameters; check the input and limits')

    @app.get('/api/health')
    async def health():
        return {'status': 'ok'}

    @app.get('/api/auth/status')
    async def auth_status(request: Request):
        return {'required': bool(cfg.password), 'authenticated': is_auth(request)}

    @app.post('/api/auth/login')
    async def login(data: Login, request: Request, response: Response):
        check_rate(request, 'login', 5)
        if not cfg.password:
            return {'authenticated': True}
        if not hmac.compare_digest(data.password.encode(), cfg.password.encode()):
            raise HTTPException(401, 'Incorrect password')
        expiry = str(int(time.time()) + SESSION_SECONDS)
        signature = hmac.new(secret, expiry.encode(), hashlib.sha256).hexdigest()
        response.set_cookie(COOKIE, expiry + '.' + signature, httponly=True, samesite='strict',
                            secure=cfg.secure_cookies, max_age=SESSION_SECONDS, path='/')
        return {'authenticated': True}

    @app.post('/api/auth/logout')
    async def logout(response: Response):
        response.delete_cookie(COOKIE, path='/', samesite='strict', secure=cfg.secure_cookies)
        return {'authenticated': not cfg.password}

    def jobs():
        return app.state.jobs

    def choose_proxy(value):
        if not value:
            return None
        if not cfg.password or value not in cfg.proxies:
            raise HTTPException(403, 'Only an operator-approved proxy may be selected with password protection enabled')
        return cfg.proxies[value]

    @app.get('/api/media/settings')
    async def media_settings():
        return {'protected': bool(cfg.password),
                'proxy_options': list(cfg.proxies) if cfg.password else [],
                'cookies_configured': bool(cfg.password and jobs().cookies.is_file() and not jobs().cookies.is_symlink()),
                'version': version('yt-dlp'), 'playlist_limit': 20}

    @app.post('/api/media/cookies')
    async def upload_cookies(request: Request):
        if not cfg.password:
            raise HTTPException(403, 'Set APP_PASSWORD before uploading private cookies')
        check_rate(request, 'cookies', 3)
        parts = bytearray()
        await collect(request, MAX_COOKIES, parts.extend)
        try:
            data = cookie_format(parts)
            await asyncio.to_thread(atomic_write, jobs().cookies, data)
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        return {'configured': True}

    @app.delete('/api/media/cookies')
    async def delete_cookies(request: Request):
        if not cfg.password:
            raise HTTPException(403, 'Set APP_PASSWORD first')
        check_rate(request, 'cookies', 3)
        await asyncio.to_thread(jobs().cookies.unlink, missing_ok=True)
        return {'configured': False}

    @app.post('/api/media/update-engine')
    async def update_engine():
        return {'current': version('yt-dlp'), 'updated': False, 'mode': 'rebuild',
                'message': 'This server never installs code from a web request. Update the pinned dependencies and rebuild the image.',
                'command': 'docker compose build --pull && docker compose up -d'}

    def media_submit(kind, data, request):
        check_rate(request, 'media', 10)
        value = parse_target(data.url)
        return jobs().submit(kind, {**data.model_dump(exclude={'proxy'}), 'url': value.url,
                                    'use_cookies': bool(cfg.password)}, proxy=choose_proxy(data.proxy))

    @app.post('/api/media/info', status_code=202)
    async def info(data: MediaInfo, request: Request):
        return media_submit('info', data, request)

    @app.post('/api/media/download', status_code=202)
    async def download(data: Download, request: Request):
        return media_submit('download', data, request)

    @app.get('/api/media/thumbnail/{job_id}')
    async def thumbnail(job_id: str, request: Request):
        check_rate(request, 'thumbnail', 8)
        entry = jobs().snapshot(job_id)
        url = entry.get('info', {}).get('thumbnail') if entry and entry.get('status') == 'complete' else None
        if not url:
            raise HTTPException(404, 'Thumbnail unavailable')
        def get_picture(current):
            for _ in range(4):
                with open_url(current) as res:
                    r = res.response
                    if r.status in REDIRECTS and r.getheader('Location'):
                        current = safe_redirect(res.target.url, r.getheader('Location'))
                        continue
                    mime = r.getheader('Content-Type', '').split(';', 1)[0].strip().lower()
                    if r.status != 200 or mime not in ('image/jpeg', 'image/png', 'image/webp'):
                        raise ValueError('Unsupported image type')
                    data = read_limited(r, 512 * 1024, deadline_seconds=6)
                    valid = (mime == 'image/jpeg' and data.startswith(b'\xff\xd8\xff')
                             or mime == 'image/png' and data.startswith(b'\x89PNG\r\n\x1a\n')
                             or mime == 'image/webp' and data[:4] == b'RIFF' and data[8:12] == b'WEBP')
                    if not valid:
                        raise ValueError('Invalid image')
                    return Response(data, media_type=mime)
            raise ValueError('Thumbnail redirected too often')
        return await inspect_limited(get_picture, url)

    @app.get('/api/media/history')
    async def history():
        return await asyncio.to_thread(jobs().history)

    @app.get('/api/media/file/{filename}')
    async def fetch_file(filename: str):
        try:
            path = data_path(jobs().downloads, filename)
        except FileNotFoundError as exc:
            raise HTTPException(404, 'File not found') from exc
        name = await asyncio.to_thread(jobs().attachment_name, filename)
        return FileResponse(path, media_type='application/octet-stream',
                            headers={'Content-Disposition': disposition(name)})

    @app.delete('/api/media/file/{filename}')
    async def delete_file(filename: str, request: Request):
        check_rate(request, 'files', 20)
        try:
            await asyncio.to_thread(jobs().delete, filename)
        except FileNotFoundError as exc:
            raise HTTPException(404, 'File not found') from exc
        return {'deleted': True}

    @app.get('/api/jobs/{job_id}')
    async def job(job_id: str):
        result = jobs().snapshot(job_id)
        if not result:
            raise HTTPException(404, 'Job not found')
        return result

    @app.post('/api/jobs/{job_id}/{action}', status_code=202)
    async def control_job(request: Request, job_id: str, action: Literal['pause', 'resume', 'cancel']):
        check_rate(request, 'job-control', 30)
        try:
            return await asyncio.to_thread(jobs().change, job_id, action)
        except KeyError:
            raise HTTPException(404, 'Job not found') from None
        except Busy:
            raise
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from None

    @app.websocket('/ws/downloads')
    async def ws(socket: WebSocket):
        host = socket.headers.get('host', '')
        origin = socket.headers.get('origin')
        if (not valid_host(host, cfg.hosts)
                or not same_origin(origin, host, socket.url.scheme, cfg.allowed_origins)
                or not is_auth(socket) or not rates.permit('ws', ip(socket), 10, 60)):
            await socket.close(code=1008)
            return
        await socket.accept()
        expires = time.monotonic() + 1800
        try:
            previous = None
            while time.monotonic() < expires and is_auth(socket):
                state = jobs().snapshot()
                if state != previous:
                    await socket.send_json({'jobs': state})
                    previous = state
                try:
                    event = await asyncio.wait_for(socket.receive(), timeout=.8)
                    if event.get('type') == 'websocket.disconnect':
                        return
                    await socket.close(code=1008)
                    return
                except TimeoutError:
                    pass
            await socket.close(code=1000)
        except (RuntimeError, WebSocketDisconnect, OSError):
            return

    @app.post('/api/convert', status_code=202)
    async def conversion(request: Request, format: Literal['mp4','webm','mkv','mp3','wav','ogg'] = 'mp4',
                        quality: Literal['high', 'medium', 'web'] = 'medium',
                        height: int | None = None, audio_only: bool = False):
        if height is not None and height not in (480, 720, 1080):
            raise HTTPException(422, 'Invalid output resolution')
        check_rate(request, 'convert', 8)
        if audio_only and format not in ('mp3', 'wav', 'ogg'):
            format = 'mp3'
        folder = jobs().stage()
        try:
            with (folder / 'source.bin').open('xb') as file:
                await collect(request, jobs().max_file, file.write)
            return jobs().submit('convert', {'format': format, 'quality': quality, 'height': height}, stage=folder)
        except BaseException:
            await asyncio.to_thread(jobs().discard, folder)
            raise

    async def inspect_limited(fn, *args):
        if inspector_slots.locked():
            raise HTTPException(429, 'Inspector is busy; try again shortly')
        async with inspector_slots:
            try:
                return await asyncio.to_thread(fn, *args)
            except NetworkPolicyError:
                raise
            except (OSError, ValueError):
                raise HTTPException(422, 'Target unavailable, untrusted or not supported') from None
            except Exception:
                raise HTTPException(422, 'Could not resolve or read target') from None

    @app.post('/api/network/inspect')
    async def network(data: Network, request: Request):
        check_rate(request, 'network', 12)
        return await inspect_limited(inspect_network, data.target, data.ports, cfg.tcp_hosts)

    @app.post('/api/reader')
    async def reader(data: Link, request: Request):
        check_rate(request, 'reader', 12)
        return await inspect_limited(read_page, data.url)

    @app.api_route('/api/{rest:path}', methods=['GET', 'HEAD', 'POST', 'DELETE', 'PUT', 'PATCH'], include_in_schema=False)
    async def unknown_api(rest: str):
        raise HTTPException(404, 'Unknown API endpoint')

    if cfg.frontend.is_dir():
        async def route_alias(request: Request):
            return RedirectResponse('/#' + request.url.path)
        for route in ('/media-downloader', '/server-media-converter', '/network-inspector', '/web-reader'):
            app.add_api_route(route, route_alias, methods=['GET'], include_in_schema=False)
        app.mount('/', StaticFiles(directory=cfg.frontend, html=True), name='frontend')

    return app


app = create_app()
