import os
from dataclasses import dataclass
from pathlib import Path

from .transport import Proxy, normalize_host


def setting_int(name, default, low, high):
    value = int(os.environ.get(name, default))
    if not low <= value <= high:
        raise RuntimeError(f'{name} must be between {low} and {high}')
    return value


@dataclass
class Settings:
    data: Path
    frontend: Path
    password: str
    hosts: tuple[str, ...]
    allowed_origins: frozenset[str]
    tcp_hosts: frozenset[str]
    proxies: dict[str, Proxy]
    cleanup_hours: int
    max_file: int
    max_output: int
    slots: int
    secure_cookies: bool = False

    @classmethod
    def from_env(cls):
        return cls(
            data=Path(os.environ.get('DATA_DIR', 'data')).resolve(),
            frontend=Path(os.environ.get('FRONTEND_DIR', 'frontend/dist')).resolve(),
            password=os.environ.get('APP_PASSWORD', ''),
            hosts=tuple(h.strip() for h in os.environ.get(
                'APP_HOSTS', 'localhost,127.0.0.1,[::1]').split(',') if h.strip()),
            allowed_origins=frozenset(o.strip().removesuffix('/') for o in os.environ.get('APP_ORIGINS', '').split(',') if o.strip()),
            tcp_hosts=frozenset(normalize_host(h.strip().strip('[]')) for h in os.environ.get('TCP_PROBE_HOSTS', '').split(',') if h.strip()),
            proxies={p.strip(): Proxy.parse(p.strip()) for p in os.environ.get('MEDIA_ALLOWED_PROXIES', '').split(',') if p.strip()},
            cleanup_hours=setting_int('CLEANUP_HOURS', 24, 1, 720),
            max_file=setting_int('MAX_UPLOAD_MIB', 250, 1, 512) * 1024 ** 2,
            max_output=setting_int('MAX_OUTPUT_MIB', 2048, 5, 2048) * 1024 ** 2,
            slots=setting_int('MEDIA_SLOTS', 2, 1, 4),
            secure_cookies=os.environ.get('SECURE_COOKIES', '').lower() in {'true', '1'},
        )
