from __future__ import annotations

import shutil
import subprocess

import pytest
from fastapi.testclient import TestClient

from backend.app.main import create_app
from test_app import HOST, await_job, settings


@pytest.fixture(scope='module')
def media_clip(tmp_path_factory):
    if not shutil.which('ffmpeg'):
        pytest.skip('FFmpeg executable required')
    source = tmp_path_factory.mktemp('synthetic') / 'clip.mp4'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=blue:s=96x64:r=10',
                    '-f', 'lavfi', '-i', 'sine=frequency=440:sample_rate=48000', '-t', '0.5',
                    '-c:v', 'libx264', '-c:a', 'aac', str(source)], check=True, timeout=30)
    return source.read_bytes()


@pytest.mark.parametrize('fmt', ['mp4', 'webm', 'mkv', 'mp3', 'wav', 'ogg'])
def test_all_native_output_formats(tmp_path, media_clip, fmt):
    with TestClient(create_app(settings(tmp_path)), base_url=HOST) as client:
        response = client.post(f'/api/convert?format={fmt}&height=720&quality=high',
                               content=media_clip, headers={'Content-Type':'application/octet-stream'})
        assert response.status_code == 202, response.text
        file = await_job(client, response.json())['files'][0]
        assert file['filename'].endswith('.' + fmt) and file['before_bytes'] == len(media_clip)
        result = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type',
                                '-of', 'csv=p=0', str(tmp_path / 'data/downloads' / file['filename'])],
                                check=True, capture_output=True, text=True, timeout=10)
        channels = set(result.stdout.split())
        assert channels == ({'video', 'audio'} if fmt in ('mp4','mkv','webm') else {'audio'})
