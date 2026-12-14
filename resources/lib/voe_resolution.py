"""Read the public VOE player configuration without executing its scripts."""

import base64
import codecs
import json
import re
import time
from html import unescape
from urllib.parse import urlencode, urljoin, urlsplit

from resources.lib.source_failures import SourceFailure
from resources.lib.stream_probe import is_media_stream


_PLAYER_JSON = re.compile(
    r"""<script\b[^>]*\btype\s*=\s*['"]application/json['"][^>]*>(.*?)</script\s*>""",
    re.I | re.S,
)
_SCRIPT_SRC = re.compile(r"""<script\b[^>]*\bsrc\s*=\s*['"]([^'"]+)['"][^>]*>""", re.I)
_REDIRECT = re.compile(r"""window\.location\.href\s*=\s*['"]([^'"]+)['"]""")
_REPLACEMENTS = re.compile(r"(\[(?:'\W{2}'[,\]]){1,9})")
_LOADER_PATH = re.compile(r'/loader(?:[._-][\w.-]+)?\.js$', re.I)
_USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'


def _player_config(html, page_url):
    """Pair a configuration with its loader, even across intervening scripts."""
    for data in _PLAYER_JSON.finditer(html):
        try:
            payload = json.loads(data[1])
        except ValueError:
            continue
        if not (isinstance(payload, list) and len(payload) == 1
                and isinstance(payload[0], str) and payload[0]):
            continue
        tail = html[data.end():]
        adjacent = _SCRIPT_SRC.match(tail.lstrip())
        for script in _SCRIPT_SRC.finditer(tail):
            loader_url = urljoin(page_url, unescape(script[1]))
            loader = urlsplit(loader_url)
            if loader.scheme != 'https' or loader.netloc != urlsplit(page_url).netloc:
                continue
            if _LOADER_PATH.search(loader.path):
                return payload[0], loader_url
        if adjacent:
            loader_url = urljoin(page_url, unescape(adjacent[1]))
            loader = urlsplit(loader_url)
            if loader.scheme == 'https' and loader.netloc == urlsplit(page_url).netloc:
                return payload[0], loader_url
    return None


def _decode(encoded, replacements):
    value = codecs.decode(encoded, 'rot_13')
    for token in replacements[2:-2].split("','"):
        value = value.replace(token, '')
    shifted = base64.b64decode(value).decode('utf-8')
    decoded = ''.join(chr(ord(char) - 3) for char in shifted)
    return json.loads(base64.b64decode(decoded[::-1]).decode('utf-8'))


def _request(session, url, headers, deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError('VOE request budget exhausted')
    with session.get(url, headers=headers, timeout=min(5, remaining), stream=True) as response:
        if (response.status_code in (401, 403, 429)
                or response.headers.get('cf-mitigated', '').lower() == 'challenge'):
            raise SourceFailure('access', 300)
        if response.status_code in (404, 410):
            raise SourceFailure('not_found', 1800)
        response.raise_for_status()
        body = bytearray()
        for chunk in response.iter_content(chunk_size=8192):
            body.extend(chunk)
            if time.monotonic() >= deadline:
                raise TimeoutError('VOE request budget exhausted')
            if len(body) > 1024 * 1024:
                raise ValueError('VOE player response too large')
        return body.decode('utf-8', 'replace'), response.url


def resolve(url, check_stream):
    import requests

    deadline = time.monotonic() + 20
    page_url = str(url).split('|', 1)[0]
    headers = {'User-Agent': _USER_AGENT, 'Accept': 'text/html,application/xhtml+xml,*/*;q=0.8'}
    with requests.Session() as session:
        for _ in range(4):
            html, page_url = _request(session, page_url, headers, deadline)
            if 'altcha-widget' in html.lower():
                raise SourceFailure('access', 300)
            config = _player_config(html, page_url)
            if config:
                break
            redirect = _REDIRECT.search(html)
            if not redirect:
                return None
            page_url = urljoin(page_url, unescape(redirect[1]))
            if urlsplit(page_url).scheme != 'https':
                return None
        else:
            return None
        script, _ = _request(session, config[1], dict(headers, Referer=page_url), deadline)

    replacements = _REPLACEMENTS.search(script)
    if not replacements:
        return None
    data = _decode(config[0], replacements[1])
    if not isinstance(data, dict):
        return None
    # The browser player uses its declared media source. Only consider the
    # separate download URL when the player permits direct access.
    candidates = (data.get('source'), data.get('file'),
                  data.get('direct_access_url') if data.get('direct_access_allowed') is True else None)
    stream_headers = urlencode({'Accept': '*/*', 'User-Agent': _USER_AGENT, 'Referer': page_url})
    for media_url in dict.fromkeys(value for value in candidates if isinstance(value, str) and value):
        parsed = urlsplit(media_url)
        if parsed.scheme != 'https' or not parsed.hostname:
            continue
        stream = media_url + '|' + stream_headers
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        if not check_stream or is_media_stream(stream, timeout=min(4, remaining)):
            return stream
    return None
