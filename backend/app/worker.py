"""Fixed entry point for yt-dlp and FFmpeg. Never accept arbitrary CLI options."""
import base64
import functools
import http.cookiejar
import io
import json
import math
import os
import resource
import re
import socket
import subprocess
import sys
import urllib.request
from email.message import Message
from pathlib import Path

from .diagnostics import classify
from .sandbox import restrict_worker
from .transport import REDIRECTS, parse_target, safe_redirect


def write_event(kind, **fields):
    print(json.dumps({'kind': kind, **fields}, ensure_ascii=True, allow_nan=False), flush=True)


class SocketBody(io.BufferedIOBase):
    def __init__(self, stream, sock, size=None):
        self.stream, self.sock, self.remaining = stream, sock, size
        self.frame_left, self.eof = 0, False
    def readable(self):
        return True
    def read(self, size=-1):
        if size is None:
            size = -1
        data = bytearray()
        while not self.eof and (size < 0 or len(data) < size):
            if not self.frame_left:
                packet = self.stream.read(4)
                if len(packet) != 4:
                    raise OSError('Incomplete upstream response')
                self.frame_left = int.from_bytes(packet, 'big')
                if self.frame_left > 65536:
                    raise OSError('Invalid upstream frame')
                if not self.frame_left:
                    if self.remaining not in (0, None):
                        raise OSError('Truncated upstream response')
                    self.eof = True
                    break
            count = self.frame_left if size < 0 else min(self.frame_left, size - len(data))
            chunk = self.stream.read(count)
            if len(chunk) != count:
                raise OSError('Incomplete upstream response')
            self.frame_left -= count
            if self.remaining is not None:
                self.remaining -= count
                if self.remaining < 0:
                    raise OSError('Upstream response exceeds Content-Length')
            data.extend(chunk)
        return bytes(data)
    def close(self):
        if not self.closed:
            self.stream.close()
            self.sock.close()
        super().close()


class CookieResponse:
    def __init__(self, headers):
        self.headers = headers
    def info(self):
        return self.headers


def fetch_unix(control, url, method, headers, body):
    sock, peer = socket.socketpair()
    sock.settimeout(20)
    try:
        with peer:
            socket.send_fds(control, [b'R'], [peer.fileno()])
        payload = {'url': url, 'method': method, 'headers': headers,
                   'body': base64.b64encode(body).decode() if body is not None else None}
        sock.sendall(json.dumps(payload, ensure_ascii=True).encode() + b'\n')
        stream = sock.makefile('rb')
        meta = json.loads(stream.readline(200_000))
        if 'error' in meta:
            stream.close()
            raise OSError(meta['error'])
        header_msg = Message()
        for k, v in meta['headers']:
            header_msg.add_header(k, v)
        size = header_msg.get('Content-Length')
        return meta, header_msg, SocketBody(stream, sock, int(size) if size and size.isdigit() and method != 'HEAD' else None)
    except BaseException:
        sock.close()
        raise


def safe_public_link(value):
    try:
        t = parse_target(value)
        # Thumbnails are returned as links, never loaded automatically by our UI.
        return t.url if not t.path.startswith('//') else None
    except (ValueError, TypeError):
        return None


def summarize(item):
    d = item if isinstance(item, dict) else {}
    output = {'title': str(d.get('title') or 'Media')[:240],
              'thumbnail': safe_public_link(d.get('thumbnail')),
              'duration': d.get('duration') if isinstance(d.get('duration'), (float, int))
                        and math.isfinite(d['duration']) else None,
              'playlist': d.get('_type') in ('playlist', 'multi_video'),
              'formats': []}
    if output['playlist']:
        output['entries'] = min(20, len(d.get('entries') or []))
    for f in (d.get('formats') or [])[-160:]:
        ident = str(f.get('format_id', ''))
        if not re.fullmatch(r'[A-Za-z0-9._-]{1,60}', ident) or f.get('has_drm'):
            continue
        if f.get('protocol') not in ('http', 'https', 'http_dash_segments', 'm3u8_native'):
            continue
        height = f.get('height') if isinstance(f.get('height'), int) else None
        output['formats'].append({
            'id': ident, 'ext': str(f.get('ext', ''))[:12], 'height': height,
            'label': str(f.get('format_note') or f.get('resolution') or '')[:50],
            'audio': f.get('acodec') not in (None, 'none'), 'video': f.get('vcodec') not in (None, 'none'),
        })
    return output


def media(params):
    # Imports happen after kernel restrictions are active.
    import yt_dlp
    from yt_dlp.networking.common import RequestHandler, Response
    from yt_dlp.networking.exceptions import HTTPError, RequestError, TransportError
    from yt_dlp.plugins import load_all_plugins

    control = socket.socket(fileno=params['broker_fd'])
    os.set_inheritable(control.fileno(), False)

    class UnixBrokerRH(RequestHandler):
        _SUPPORTED_URL_SCHEMES = ('http', 'https')

        def _check_extensions(self, ext):
            super()._check_extensions(ext)
            for k in ('cookiejar', 'timeout', 'legacy_ssl', 'keep_header_casing'):
                ext.pop(k, None)
            # Do not silently downgrade an extractor asking for impersonation.
            if ext.get('impersonate') is None:
                ext.pop('impersonate', None)

        def _send(self, request):
            body = request.data
            if body is not None and not isinstance(body, bytes):
                raise RequestError('Unsupported request body')
            url = request.url
            method = request.method
            orig_headers = self._get_headers(request)
            try:
                cookies = self._get_cookiejar(request)
                for _ in range(7):
                    normalized = parse_target(url)
                    headers = {k: v for k, v in orig_headers.items() if k.lower() != 'cookie'}
                    cookie_req = urllib.request.Request(normalized.url)
                    cookies.add_cookie_header(cookie_req)
                    if cookie := cookie_req.get_header('Cookie'):
                        headers['Cookie'] = cookie
                    meta, header_msg, response = fetch_unix(control, normalized.url, method, headers, body)
                    cookies.extract_cookies(CookieResponse(header_msg), cookie_req)
                    status = meta['status']
                    if status in REDIRECTS and header_msg.get('Location'):
                        response.close()
                        new = safe_redirect(normalized.url, header_msg['Location'])
                        dest = parse_target(new)
                        if (dest.scheme, dest.host, dest.port) != (normalized.scheme, normalized.host, normalized.port):
                            # Do not carry credentials or mutating requests onto a different origin.
                            if method == 'POST' and status in (307, 308):
                                raise RequestError('Cross-origin POST redirect blocked')
                            orig_headers = {k: v for k, v in orig_headers.items()
                                            if k.lower() not in ('authorization', 'origin', 'referer')}
                        if status == 303 or (status in (301, 302) and method == 'POST'):
                            method = 'HEAD' if method == 'HEAD' else 'GET'
                            body = None
                        url = new
                        continue
                    result = Response(response, normalized.url, {}, status)
                    result.headers = header_msg
                    if 200 <= status < 300:
                        return result
                    raise HTTPError(result)
                raise RequestError('Media redirect limit exceeded')
            except (OSError, ValueError, TypeError) as exc:
                raise TransportError('Media request denied or unavailable', cause=exc) from exc

    class BrokerYoutubeDL(yt_dlp.YoutubeDL):
        @functools.cached_property
        def _request_director(self):
            return self.build_request_director([UnixBrokerRH])

    # Disable entry-point/user plugin discovery. Only bundled official extractors.
    from yt_dlp.globals import plugin_dirs
    plugin_dirs.value = []
    load_all_plugins()

    def progress(d):
        downloaded = d.get('downloaded_bytes') or 0
        total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
        if d.get('status') in ('downloading', 'finished'):
            write_event('progress', status='processing' if d['status'] == 'finished' else 'downloading',
                        percent=min(99, round(100 * downloaded / total, 1)) if total else None,
                        bytes=downloaded, total=total or None,
                        speed=d.get('speed') if d['status'] == 'downloading' else None,
                        eta=d.get('eta') if d['status'] == 'downloading' else None)

    options = {
        'quiet': True, 'no_warnings': True, 'noprogress': True, 'nocolor': True,
        'outtmpl': 'entry-%(playlist_index|0)s-%(id).60B.%(ext)s',
        'restrictfilenames': True, 'trim_file_name': 96,
        'continuedl': True, 'cachedir': False, 'enable_file_urls': False, 'proxy': '',
        'noplaylist': False, 'playlistend': 20, 'max_downloads': 21,
        'skip_unavailable_fragments': False, 'fragment_retries': 1, 'retries': 1, 'extractor_retries': 1,
        'hls_prefer_native': True, 'concurrent_fragment_downloads': 1,
        'socket_timeout': 10, 'progress_hooks': [progress],
        'max_filesize': params['limit'], 'ignoreerrors': False,
        'js_runtimes': {'node': {'path': 'node'}}, 'remote_components': set(),
    }
    if 'cookie' in params:
        options['cookiefile'] = params['cookie']  # Worker-local copy, never written back to admin storage.
    good = '[protocol~="^(https?|m3u8_native|http_dash_segments)$"][has_drm!=?true]'
    mode = params.get('preset')
    if mode == 'video':
        options['format'] = f'bv*[ext=mp4]{good}+ba[ext=m4a]{good}/b[ext=mp4]{good}/bv*{good}+ba{good}/b{good}/b*{good}'
        options['merge_output_format'] = 'mp4'
        options['postprocessors'] = [{'key': 'FFmpegVideoRemuxer', 'preferedformat': 'mp4'}]
    elif mode in ('mp3', 'flac', 'm4a'):
        options['format'] = f'ba{good}/b{good}/b*{good}'
        options['postprocessors'] = [{'key': 'FFmpegExtractAudio', 'preferredcodec': mode,
                                     **({'preferredquality': '320'} if mode == 'mp3' else {})}]
    elif mode == 'format':
        ident = params['format_id']
        if not re.fullmatch(r'[A-Za-z0-9._-]{1,60}', ident):
            raise ValueError('Invalid format ID')
        options['format'] = f'b*[format_id={ident}]{good}'
    if params['action'] == 'download':
        options['download_archive'] = '.aft-download-archive'
    if params['action'] == 'info':
        options['extract_flat'] = 'in_playlist'
        options['quiet'] = True
    # Match each playlist entry to its final path *after* remux/audio extraction.
    from yt_dlp.postprocessor.common import PostProcessor

    class RecordTitlePP(PostProcessor):
        def run(self, info):
            if info.get('filepath') and info.get('title'):
                write_event('title', output=Path(info['filepath']).name, title=str(info['title'])[:240])
            return [], info

    from yt_dlp.postprocessor.ffmpeg import FFmpegExtractAudioPP, FFmpegVideoRemuxerPP

    class AtomicOutput:
        # Keep interrupted FFmpeg output outside yt-dlp's candidate filenames.
        def real_run_ffmpeg(self, inputs, outputs, **kwargs):
            pairs = [(Path(dst), Path(dst).with_name('.aft-ffmpeg-' + Path(dst).name), args)
                     for dst, args in outputs]
            write_event('progress', status='processing', speed=None, eta=None)
            result = super().real_run_ffmpeg(inputs, [(str(tmp), args) for _, tmp, args in pairs], **kwargs)
            for dst, tmp, _ in pairs:
                os.replace(tmp, dst)
            return result

    class SafeAudio(AtomicOutput, FFmpegExtractAudioPP):
        pass

    class SafeRemux(AtomicOutput, FFmpegVideoRemuxerPP):
        pass

    configured = options.pop('postprocessors', [])
    with BrokerYoutubeDL(options) as ydl:
        for config in configured:
            key = config.pop('key')
            pp = SafeAudio if key == 'FFmpegExtractAudio' else SafeRemux
            ydl.add_post_processor(pp(ydl, **config))
        ydl.add_post_processor(RecordTitlePP(ydl), when='after_move')
        item = ydl.extract_info(params['url'], download=params['action'] == 'download')
    write_event('media', info=summarize(item))


FORMAT = {
    'mp4': ('libx264', 'aac'), 'webm': ('libvpx-vp9', 'libopus'), 'mkv': ('libx264', 'aac'),
    'mp3': (None, 'libmp3lame'), 'wav': (None, 'pcm_s16le'), 'ogg': (None, 'libvorbis'),
}
DEMUXERS = 'mov,matroska,webm,avi,mpeg,mp3,wav,ogg,aac,flac,mpegts,asf'


def convert(params):
    input_name = 'source.bin'
    fmt = params['format']
    video, audio = FORMAT[fmt]
    probe = ['ffprobe', '-v', 'error', '-protocol_whitelist', 'file,pipe',
             '-format_whitelist', DEMUXERS, '-show_entries', 'format=duration',
             '-of', 'default=noprint_wrappers=1:nokey=1', input_name]
    result = subprocess.run(probe, capture_output=True, timeout=30, check=True, text=True)
    try:
        duration = float(result.stdout.strip())
    except ValueError:
        duration = 0
    if not math.isfinite(duration) or duration > 4 * 3600:
        raise ValueError('Unsupported media duration')
    cmd = ['ffmpeg', '-nostdin', '-hide_banner', '-v', 'error', '-y',
           '-protocol_whitelist', 'file,pipe', '-format_whitelist', DEMUXERS,
           '-threads', '2', '-i', input_name, '-threads', '2', '-map_metadata', '-1',
           '-sn', '-dn']
    crf = {'high': 18, 'medium': 24, 'web': 30}[params['quality']]
    if video:
        cmd += ['-map', '0:v:0', '-map', '0:a:0?', '-c:v', video, '-pix_fmt', 'yuv420p',
                '-crf', str(crf + (10 if fmt == 'webm' else 0))]
        if fmt == 'webm':
            cmd += ['-b:v', '0', '-deadline', 'good', '-cpu-used', '4']
        else:
            cmd += ['-preset', 'fast']
        if params.get('height'):
            h = int(params['height'])
            if h not in (480, 720, 1080):
                raise ValueError('Invalid dimension')
            cmd += ['-vf', f"scale=-2:'trunc(min(ih,{h})/2)*2'"]
        if fmt == 'mp4':
            cmd += ['-movflags', '+faststart']
    else:
        cmd += ['-map', '0:a:0', '-vn']
    cmd += ['-c:a', audio]
    if fmt == 'ogg':
        cmd += ['-ar', '48000', '-q:a', {'high': '6', 'medium': '4', 'web': '2'}[params['quality']]]
    elif fmt == 'webm':
        cmd += ['-ar', '48000', '-b:a', {'high': '160k', 'medium': '112k', 'web': '80k'}[params['quality']]]
    elif fmt in ('mp4', 'mkv'):
        cmd += ['-ar', '48000', '-b:a', {'high': '192k', 'medium': '128k', 'web': '96k'}[params['quality']]]
    elif fmt == 'mp3':
        cmd += ['-ar', '44100', '-b:a', {'high': '320k', 'medium': '192k', 'web': '128k'}[params['quality']]]
    cmd += ['-fs', str(params['limit']), '-progress', 'pipe:1', 'converted.' + fmt]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) as process:
        for line in process.stdout:
            if duration > 0 and (m := re.fullmatch(r'out_time_us=(\d+)\s*', line)):
                write_event('progress', status='converting',
                            percent=min(99, round(int(m[1]) / 1e4 / duration, 1)))
        if process.wait():
            raise ValueError('Media could not be converted to the chosen format')
    size = Path('converted.' + fmt).stat().st_size
    if size >= params['limit'] - 64 * 1024:
        raise ValueError('Output exceeded size limit')


if __name__ == '__main__':
    try:
        params = json.loads(sys.stdin.readline(15_000))
        restrict_worker()
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        file_limit = int(params['limit'])
        resource.setrlimit(resource.RLIMIT_FSIZE, (file_limit, file_limit))
        if params['action'] == 'convert':
            convert(params)
        else:
            media(params)
    except Exception as exc:
        write_event('failure', message=classify(exc))
        sys.exit(1)
