"""Conservative one-target network diagnostics and text extraction."""
import re
import socket
import ssl
import time
from datetime import datetime, timezone
from urllib.parse import urljoin

import dns.resolver
from bs4 import BeautifulSoup
from markdownify import markdownify
from readability import Document

from .transport import (NetworkPolicyError, REDIRECTS, dial, normalize_host, open_url,
                        parse_target, read_limited, resolve_public, safe_redirect)


DNS_TYPES = ('A', 'AAAA', 'CNAME', 'MX', 'TXT', 'NS')
TEXT_LIMIT = 256_000
HTML_LIMIT = 2 * 1024 * 1024


def certificate_details(peer):
    def name(field):
        return ', '.join(f'{key}={value}' for group in peer.get(field, ()) for key, value in group)[:500]
    expires = datetime.fromtimestamp(ssl.cert_time_to_seconds(peer['notAfter']), timezone.utc)
    return {
        'subject': name('subject'), 'issuer': name('issuer'),
        'expires': expires.isoformat(), 'valid': True,
        'days_remaining': (expires - datetime.now(timezone.utc)).days,
    }


def _fetch_chain(url, method='GET'):
    chain = []
    deadline = time.monotonic() + 18
    for _ in range(5):
        if time.monotonic() >= deadline:
            raise TimeoutError('Redirect chain timed out')
        with open_url(url, method=method) as opened:
            target = opened.target
            response = opened.response
            chain.append({
                'url': target.url, 'status': response.status, 'elapsed_ms': opened.elapsed_ms,
                'headers': {k: (v[:1500] if k.lower() not in ('set-cookie', 'www-authenticate') else '[redacted]')
                            for k, v in response.getheaders()[:60]},
                'tls': certificate_details(opened.tls) if opened.tls else None,
            })
            if response.status in REDIRECTS and response.getheader('Location'):
                url = safe_redirect(target.url, response.getheader('Location'))
                continue
            if method == 'GET':
                ct = response.getheader('Content-Type', '').split(';', 1)[0].strip().lower()
                if not 200 <= response.status < 300 or ct not in ('text/html', 'application/xhtml+xml'):
                    raise ValueError('The destination did not return a readable HTML page')
                raw = read_limited(response, HTML_LIMIT, deadline_seconds=max(0.1, deadline-time.monotonic()))
                return chain, raw
            return chain, b''
    raise NetworkPolicyError('Redirect limit exceeded')


def lookup_dns(host, host_is_ip):
    answers = {}
    if host_is_ip:
        return answers
    resolver = dns.resolver.Resolver()
    for typ in DNS_TYPES:
        try:
            records = resolver.resolve(host + '.', typ, search=False, lifetime=1.6)
            answers[typ] = [r.to_text()[:1000] for r in list(records)[:32]]
        except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN, dns.resolver.NoNameservers, dns.exception.Timeout):
            answers[typ] = []
    return answers


def inspect_network(value, ports, approved):
    import ipaddress
    if '://' in value:
        target = parse_target(value)
        host = target.host
        request_urls = [target.url]
    else:
        host = normalize_host(value.strip().strip('[]'))
        authority = f'[{host}]' if ':' in host else host
        request_urls = [f'https://{authority}/', f'http://{authority}/']
    ips = resolve_public(host)
    ports = list(dict.fromkeys(ports))
    if host not in approved and any(port not in (80, 443) for port in ports):
        raise NetworkPolicyError('Ports other than 80 and 443 require this exact host in TCP_PROBE_HOSTS')
    checks = []
    for url in request_urls:
        try:
            chain, _ = _fetch_chain(url, method='HEAD')
            checks.append({'url': url, 'chain': chain})
        except ssl.SSLCertVerificationError:
            checks.append({'url': url, 'error': 'Certificate validation failed', 'tls': {'valid': False}})
        except (OSError, ValueError):
            checks.append({'url': url, 'error': 'Unreachable, timed out or blocked by destination policy'})
    results = []
    # One verified address and a short manually requested list, not a discovery scan.
    if ports:
        ip = sorted(ips, key=lambda a: a.version != 4)[0]
        for port in ports:
            start = time.monotonic()
            try:
                with dial(ip, port, timeout=1.5):
                    status = 'open'
            except ConnectionRefusedError:
                status = 'closed'
            except (TimeoutError, socket.error):
                status = 'unreachable'
            results.append({'port': port, 'status': status, 'address': str(ip),
                            'elapsed_ms': round((time.monotonic() - start) * 1000)})
    try:
        ipaddress.ip_address(host)
        is_ip = True
    except ValueError:
        is_ip = False
    return {'host': host, 'addresses': [str(ip) for ip in ips],
            'http': checks, 'dns': lookup_dns(host, is_ip), 'tcp': results}


def http_link(base, raw):
    if not isinstance(raw, str) or not raw or len(raw) > 4000:
        return None
    try:
        return parse_target(urljoin(base, raw)).url
    except ValueError:
        return None


def extract_document(url, html):
    dom = BeautifulSoup(html, 'lxml')
    meta = []
    for tag in dom.find_all('meta', limit=160):
        name = tag.get('property') or tag.get('name') or tag.get('http-equiv')
        value = tag.get('content')
        if isinstance(name, str) and isinstance(value, str):
            meta.append({'name': name[:120], 'content': value[:2000]})
    links = []
    seen = set()
    for a in dom.find_all('a', href=True, limit=500):
        href = http_link(url, a.get('href'))
        if href and href not in seen:
            seen.add(href)
            links.append({'text': a.get_text(' ', strip=True)[:240], 'url': href})
    canonical = dom.find('link', rel='canonical')
    readable = Document(str(dom), url=url)
    article = BeautifulSoup(readable.summary(html_partial=True), 'lxml')
    for tag in list(article.find_all(['script', 'style', 'form', 'iframe', 'object', 'embed',
                                      'input', 'nav', 'aside', 'footer', 'img', 'svg', 'video', 'audio'])):
        tag.decompose()
    for a in article.find_all('a', href=True):
        if href := http_link(url, a.get('href')):
            a['href'] = href
        else:
            del a['href']
    text = re.sub(r'\n{3,}', '\n\n', article.get_text('\n', strip=True))[:TEXT_LIMIT]
    return {'url': url, 'title': readable.short_title()[:240],
            'markdown': markdownify(str(article), heading_style='ATX').strip()[:TEXT_LIMIT],
            'text': text, 'metadata': meta, 'links': links,
            'canonical': http_link(url, canonical.get('href')) if canonical else None}


def read_page(url):
    chain, data = _fetch_chain(url)
    return extract_document(chain[-1]['url'], data)
