"""Bounded subprocess jobs, private staging and an atomic download catalog."""
from __future__ import annotations

import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import diagnostics as diag
from .broker import EgressBroker
from .names import download_name

EXTENSIONS = {'mp3', 'm4a', 'flac', 'mp4', 'mkv', 'webm', 'wav', 'ogg', 'opus', 'aac'}
FILENAME_RE = re.compile(r'[a-f0-9]{32}\.(?:' + '|'.join(sorted(EXTENSIONS)) + r')$')
REPORT_KEYS = ('percent', 'bytes', 'total', 'speed', 'eta', 'status')
TERMINAL = frozenset(('complete', 'failed', 'cancelled'))


def data_path(root, filename, *, must_exist=True):
    if not FILENAME_RE.fullmatch(filename):
        raise FileNotFoundError()
    leaf = root / filename
    if leaf.is_symlink() or leaf.resolve().parent != root.resolve() or (must_exist and not leaf.is_file()):
        raise FileNotFoundError()
    return leaf


def atomic_write(path, data, mode=0o600):
    if path.is_symlink():
        raise ValueError('Refusing to overwrite a symbolic link')
    fd, name = tempfile.mkstemp(dir=path.parent, prefix='.new-')
    try:
        with os.fdopen(fd, 'wb') as fp:
            os.fchmod(fp.fileno(), mode)
            fp.write(data)
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


class Busy(ValueError):
    pass


class JobStore:
    def __init__(self, data, *, ttl_hours=24, max_file=268435456, max_output=2048 * 1024**2, slots=2,
                 total_output=2147483648, job_seconds=1200):
        self.data = Path(data).resolve()
        self.downloads, self.config = self.data / 'downloads', self.data / 'config'
        self.work = self.downloads / '.work'
        self.cookies = self.config / 'cookies.txt'
        self.ttl = ttl_hours * 3600
        self.max_file, self.max_output, self.total_output = max_file, max_output, total_output
        self.job_seconds = job_seconds
        self.pool = ThreadPoolExecutor(max_workers=slots)
        self.slots = threading.BoundedSemaphore(slots)
        self.lock = threading.RLock()
        self.jobs, self.procs, self.staging, self.working = {}, {}, set(), set()
        self.closed = False
        self.controls = {}
        self.pause_limit = slots
        for directory in (self.data, self.downloads, self.config, self.work):
            directory.mkdir(mode=0o700, parents=True, exist_ok=True)
            if directory.is_symlink() or not directory.is_dir():
                raise RuntimeError('Invalid data directory')
        self.purge()

    def stage(self):
        with self.lock:
            if len(self.staging) >= 2:
                raise Busy('Upload limit reached')
            folder = self.work / uuid.uuid4().hex
            folder.mkdir(mode=0o700)
            self.staging.add(folder)
            return folder

    def discard(self, path):
        with self.lock:
            self.staging.discard(path)
        shutil.rmtree(path, ignore_errors=True)

    def update(self, ident, **fields):
        with self.lock:
            if self.jobs[ident].get('status') in TERMINAL | {'pausing', 'paused', 'cancelling'}:
                return
            self._update(ident, **fields)

    def _update(self, ident, **fields):
        self.jobs[ident].update(fields, updated_at=time.time(),
                                revision=self.jobs[ident].get('revision', 0) + 1)

    def snapshot(self, ident=None):
        with self.lock:
            if ident:
                if ident not in self.jobs:
                    return None
                return dict(self.jobs[ident])
            return [dict(j) for j in sorted(self.jobs.values(), key=lambda x: -x['created_at'])[:60]]

    def submit(self, kind, opts, *, proxy=None, stage=None):
        with self.lock:
            if self.closed or not self.slots.acquire(blocking=False):
                raise Busy('All media slots are occupied; try again shortly')
            ident = uuid.uuid4().hex
            folder = stage or self.work / ident
            try:
                if stage is None:
                    folder.mkdir(mode=0o700)
                opts = dict(opts, action=kind,
                            limit=self.max_output if kind != 'info' else 16 * 1024 * 1024)
                self.jobs[ident] = {'id': ident, 'kind': kind, 'status': 'queued',
                                    'created_at': time.time(), 'revision': 0}
                control = dict(folder=folder, opts=opts, proxy=proxy, stop=None,
                               bytes_left=opts['limit'], calls_left=10000,
                               seconds=min(self.job_seconds, 45) if kind == 'info' else self.job_seconds)
                self.controls[ident] = control
                self.staging.discard(folder)
                self.working.add(folder)
                self.pool.submit(self._run, ident, control)
            except BaseException:
                self.slots.release()
                self.jobs.pop(ident, None)
                self.controls.pop(ident, None)
                self.working.discard(folder)
                shutil.rmtree(folder, ignore_errors=True)
                raise
            return self.snapshot(ident)

    def change(self, ident, action):
        with self.lock:
            job = self.jobs.get(ident)
            if job is None:
                raise KeyError(ident)
            state = job['status']
            if job['kind'] != 'download' or state in TERMINAL:
                raise ValueError('This download is not active')
            control = self.controls[ident]
            if action == 'resume':
                if state != 'paused':
                    raise ValueError('Download is not paused')
                if self.closed or not self.slots.acquire(blocking=False):
                    raise Busy('All media slots are occupied; try again shortly')
                control['stop'] = None
                self._update(ident, status='queued', speed=None, eta=None)
                self.pool.submit(self._run, ident, control)
            elif action == 'cancel':
                if state in ('queued', 'paused'):
                    self._dispose(ident, control['folder'])
                    if state == 'queued':
                        self.slots.release()
                    self._update(ident, status='cancelled', error=None, speed=None, eta=None)
                else:
                    control['stop'] = 'cancel'
                    self._update(ident, status='cancelling', error=None, speed=None, eta=None)
            elif action == 'pause':
                if state not in ('queued', 'starting', 'downloading', 'processing'):
                    raise ValueError('Download cannot be paused in this phase')
                parked = sum(c['stop'] == 'pause' for c in self.controls.values())
                if parked >= self.pause_limit:
                    raise Busy('Too many paused downloads; resume or cancel one first')
                control['stop'] = 'pause'
                self._update(ident, status='pausing', speed=None, eta=None)
            return self.snapshot(ident)

    def _dispose(self, ident, folder):
        shutil.rmtree(folder, ignore_errors=True)
        self.controls.pop(ident, None)
        self.working.discard(folder)

    def _invoke(self, ident, folder, options, timeout, pass_fds=()):
        project = str(Path(__file__).resolve().parents[2])
        env = {'PATH': os.environ.get('PATH', '/usr/local/bin:/usr/bin:/bin'),
               'HOME': str(folder), 'TMPDIR': str(folder), 'PYTHONPATH': project,
               'LANG': 'C.UTF-8', 'PYTHONUNBUFFERED': '1'}
        with self.lock:
            if self.closed or self.controls[ident]['stop']:
                raise RuntimeError('Job stopped')
            proc = subprocess.Popen([sys.executable, '-m', 'backend.app.worker'],
                                    cwd=folder, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                    stderr=subprocess.DEVNULL, start_new_session=True, text=True, pass_fds=pass_fds)
            self.procs[ident] = proc
        result = {}
        last_emit = [0.0]

        def read_events():
            for line in proc.stdout:
                if len(line) > 250_000:
                    continue
                try:
                    e = json.loads(line)
                    if e.get('kind') == 'progress':
                        now = time.monotonic()
                        if e.get('status') == 'processing' or now - last_emit[0] > .2:
                            last_emit[0] = now
                            self.update(ident, **{k: e[k] for k in REPORT_KEYS if k in e})
                    elif e.get('kind') == 'title':
                        self.controls[ident].setdefault('titles', {})[e['output']] = e['title']
                    elif e.get('kind') == 'media':
                        result['info'] = e['info']
                    elif e.get('kind') == 'failure':
                        result['error'] = e['message'] if e['message'] in diag.MESSAGES else diag.UNKNOWN
                except (ValueError, KeyError, TypeError):
                    continue

        thread = threading.Thread(target=read_events, daemon=True)
        thread.start()
        try:
            proc.stdin.write(json.dumps(options) + '\n')
            proc.stdin.close()
            deadline = time.monotonic() + timeout
            terminate_at = None
            timed_out = False
            while os.waitid(os.P_PID, proc.pid, os.WEXITED | os.WNOHANG | os.WNOWAIT) is None:
                with self.lock:
                    stopped = self.closed or self.controls[ident]['stop']
                if not stopped and time.monotonic() >= deadline:
                    timed_out = True
                if stopped or timed_out:
                    if terminate_at is None:
                        terminate_at = time.monotonic()
                        self.kill(proc, signal.SIGTERM)
                    elif time.monotonic() - terminate_at >= .5:
                        self.kill(proc)
                        break
                time.sleep(.025)
            # Kill any descendants before reaping the leader: its unreaped PID
            # prevents reuse of the process-group ID between exit and cleanup.
            self.kill(proc)
            code = proc.wait()
            if timed_out:
                raise ValueError(diag.TIMEOUT if options['action'] == 'download' else 'The job exceeded its time limit')
            thread.join(timeout=3)
            if code:
                raise ValueError(result.get('error', 'Media worker failed. Check source and server limits.'))
            return result
        finally:
            if proc.returncode is None:
                self.kill(proc)
            proc.wait()
            thread.join(timeout=3)
            proc.stdout.close()
            with self.lock:
                self.procs.pop(ident, None)

    @staticmethod
    def kill(proc, sig=signal.SIGKILL):
        try:
            os.killpg(proc.pid, sig)
        except ProcessLookupError:
            pass

    def _run(self, ident, control):
        folder, opts, proxy = control['folder'], dict(control['opts']), control['proxy']
        kind = opts['action']
        with self.lock:
            if ident not in self.controls:
                return  # A queued job was already cancelled and released.
            skip = self.closed or control['stop']
            if not skip:
                self._update(ident, status='starting')
        try:
            if skip:
                return
            if kind == 'convert':
                before = (folder / 'source.bin').stat().st_size
                self._invoke(ident, folder, opts, self.job_seconds)
                with self.lock:
                    if not self.closed:
                        self._save(ident, folder, 'Converted media', before)
            else:
                if opts.pop("use_cookies", False) and self.cookies.is_file() and not self.cookies.is_symlink():
                    if self.cookies.stat().st_size > 512 * 1024:
                        raise ValueError('Cookie file exceeds the configured limit')
                    cookie = folder / 'cookies.txt'
                    atomic_write(cookie, self.cookies.read_bytes())
                    opts['cookie'] = str(cookie)
                else:
                    (folder / 'cookies.txt').unlink(missing_ok=True)
                started = time.monotonic()
                seconds = control['seconds']
                if seconds <= 0:
                    raise ValueError(diag.TIMEOUT)
                gateway = EgressBroker(proxy=proxy, max_bytes=control['bytes_left'],
                                  max_calls=control['calls_left'], seconds=seconds)
                try:
                    with gateway:
                        opts['broker_fd'] = gateway.child.fileno()
                        try:
                            result = self._invoke(ident, folder, opts, seconds, pass_fds=(gateway.child.fileno(),))
                        except ValueError as exc:
                            if gateway.failure and gateway.failure != diag.UNKNOWN and str(exc) == diag.UNKNOWN:
                                raise ValueError(gateway.failure) from None
                            raise
                finally:
                    control['seconds'] -= time.monotonic() - started
                    control['bytes_left'] = gateway.bytes_left
                    control['calls_left'] = gateway.calls_left
                with self.lock:
                    if self.closed or control['stop']:
                        return
                    if kind == 'info':
                        if 'info' not in result:
                            raise ValueError('No media metadata was returned')
                        self._update(ident, status='complete', percent=100, info=result['info'])
                    else:
                        self._save(ident, folder, result.get('info', {}).get('title', 'Downloaded media'),
                                   titles=control.get('titles', {}))
        except ValueError as exc:
            self.update(ident, status='failed', error=str(exc)[:240])
        except Exception:
            self.update(ident, status='failed', error='The media job could not finish. Check server configuration and input.')
        finally:
            with self.lock:
                if control['stop'] == 'pause' and not self.closed:
                    # Keep published partial downloads and segment bookkeeping for continuedl.
                    (folder / 'cookies.txt').unlink(missing_ok=True)
                    for temp in folder.glob('.aft-ffmpeg-*'):
                        temp.unlink(missing_ok=True)
                    self._update(ident, status='paused', error=None, speed=None, eta=None)
                else:
                    self._dispose(ident, folder)
                    if self.closed or control['stop'] == 'cancel':
                        if self.jobs[ident]['status'] not in TERMINAL:
                            self._update(ident, status='cancelled', error=None, speed=None, eta=None)
                self.slots.release()

    def _save(self, ident, folder, title, before=None, *, titles=None):
        files = []
        total = 0
        for p in sorted(folder.iterdir()):
            ext = p.suffix.lower().lstrip('.')
            if p.name.startswith('.') or p.is_symlink() or not p.is_file() or ext not in EXTENSIONS or (titles is not None and p.name not in titles):
                continue
            if len(files) >= 20:
                raise ValueError('Too many output files')
            length = p.stat().st_size
            total += length
            if not length or total > self.max_output:
                raise ValueError(diag.SIZE if length else 'The media file is empty.')
            name = uuid.uuid4().hex + '.' + ext
            files.append((p, {'filename': name, 'title': str((titles or {}).get(p.name) or title)[:240], 'bytes': length,
                              'created_at': time.time(), 'before_bytes': before}))
        if not files:
            raise ValueError('No supported output file was generated')
        saved = []
        with self.lock:
            used = sum(p.stat().st_size for p in self.downloads.iterdir()
                       if FILENAME_RE.fullmatch(p.name) and not p.is_symlink() and p.is_file())
            if used + total > self.total_output:
                raise ValueError('Download storage quota exceeded; delete old files first')
            try:
                for source, item in files:
                    dest = data_path(self.downloads, item['filename'], must_exist=False)
                    os.replace(source, dest)
                    dest.chmod(0o600)
                    saved.append(dest)
                    atomic_write(dest.with_name(dest.name + '.json'), json.dumps(item).encode())
            except Exception:
                for dest in saved:
                    dest.unlink(missing_ok=True)
                    dest.with_name(dest.name + '.json').unlink(missing_ok=True)
                raise
        self.update(ident, status='complete', percent=100, files=[dict(item, download_name=download_name(item))
                                                               for _, item in files])

    def catalog_entry(self, name):
        with self.lock:
            path = data_path(self.downloads, name)
            meta = path.with_name(name + '.json')
            if meta.is_symlink() or not meta.is_file() or meta.stat().st_size > 4096:
                raise FileNotFoundError()
            item = json.loads(meta.read_bytes())
            if item['filename'] != name:
                raise ValueError('Mismatched catalog record')
            return dict(item, download_name=download_name(item))

    def attachment_name(self, name):
        try:
            return self.catalog_entry(name)['download_name']
        except (ValueError, OSError, KeyError, TypeError):
            return download_name({'filename': name})

    def history(self):
        out = []
        with self.lock:
            for p in self.downloads.glob('*.json'):
                try:
                    out.append(self.catalog_entry(p.name.removesuffix('.json')))
                except (ValueError, OSError, KeyError, TypeError):
                    continue
        return sorted(out, key=lambda x: -x['created_at'])[:120]

    def delete(self, name):
        with self.lock:
            path = data_path(self.downloads, name)
            path.unlink()
            path.with_name(path.name + '.json').unlink(missing_ok=True)

    def purge(self):
        cutoff = time.time() - self.ttl
        with self.lock:
            for p in self.downloads.iterdir():
                if p.is_symlink() or not p.is_file() or p.stat().st_mtime >= cutoff:
                    continue
                if FILENAME_RE.fullmatch(p.name) or (p.suffix == '.json' and FILENAME_RE.fullmatch(p.stem)):
                    p.unlink(missing_ok=True)
            for p in self.work.iterdir():
                if p in self.staging or p in self.working:
                    continue
                if p.is_dir() and not p.is_symlink() and re.fullmatch(r'[a-f0-9]{32}', p.name) and p.stat().st_mtime < cutoff:
                    shutil.rmtree(p, ignore_errors=True)
            for ident, control in list(self.controls.items()):
                job = self.jobs[ident]
                if job['status'] == 'paused' and job['updated_at'] < cutoff:
                    self._dispose(ident, control['folder'])
                    self._update(ident, status='cancelled', error=None)
            ages = sorted(((id_, j['created_at']) for id_, j in self.jobs.items()
                           if j['status'] in TERMINAL and id_ not in self.controls), key=lambda row: -row[1])
            for i, (id_, age) in enumerate(ages):
                if age < cutoff or i >= 140:
                    self.jobs.pop(id_, None)

    def close(self):
        with self.lock:
            self.closed = True
            for ident, control in list(self.controls.items()):
                if self.jobs[ident]['status'] == 'paused':
                    self._dispose(ident, control['folder'])
                    self._update(ident, status='cancelled', error=None)
        self.pool.shutdown(wait=True)
