"""Presentation only: these names must never be used for disk access."""
import re
import unicodedata
from urllib.parse import quote


def clean(stem, suffix):
    stem = ''.join(' ' if c in '/\\:*?"<>|' or unicodedata.category(c).startswith('C')
                   else c for c in stem)
    stem = ' '.join(stem.split()).strip(' .')
    if stem.lower().endswith(suffix):
        stem = stem[:-len(suffix)].rstrip(' .')
    if re.fullmatch(r'CON|PRN|AUX|NUL|(?:COM|LPT)[1-9¹²³]', stem.partition('.')[0].rstrip(), re.I):
        stem = '_' + stem
    stem = stem[:120-len(suffix)].encode()[:255-len(suffix)].decode('utf-8', 'ignore')
    return (stem.rstrip(' .') or 'Media') + suffix


def download_name(item):
    # The catalog key has already been checked against the server's allowlist.
    suffix = '.' + item['filename'].rsplit('.', 1)[1]
    title = item.get('title')
    return clean(title if isinstance(title, str) else '', suffix)


def disposition(name):
    stem, ext = name.rsplit('.', 1)
    ascii_stem = unicodedata.normalize('NFKD', stem).encode('ascii', 'ignore').decode()
    fallback = clean(re.sub(r'[^a-zA-Z0-9 ._()-]', ' ', ascii_stem), '.' + ext)
    return f"""attachment; filename="{fallback}"; filename*=UTF-8''{quote(name, safe='')}"""
