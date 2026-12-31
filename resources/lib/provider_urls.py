"""Validate index origins and external source URLs before making requests."""

import re
from urllib.parse import unquote, urlsplit


def http_url(value, *, kodi_headers=False):
    if not isinstance(value, str):
        return ''
    value = value.strip()
    separator = headers = ''
    if kodi_headers:
        value, separator, headers = value.partition('|')
        if separator and ('|' in headers or re.search(r'[\x00-\x1f\x7f]', unquote(headers))):
            return ''
    if value.startswith('//'):
        value = 'https:' + value
    if re.search(r'[\s\\|]', value):
        return ''
    try:
        url = urlsplit(value)
        port = url.port
        hostname = url.hostname
    except ValueError:
        return ''
    if (url.scheme not in ('http', 'https') or not hostname or url.username is not None
            or '.' not in hostname or url.netloc.endswith(':') or port == 0
            or not re.fullmatch(r'[a-z0-9.-]+', hostname, re.I)):
        return ''
    return value + separator + headers


def configured_domain(value):
    value = str(value or '').strip()
    if not value.lower().startswith(('http://', 'https://', '//')):
        value = 'https://' + value
    url = http_url(value)
    if url:
        return urlsplit(url).hostname.rstrip('.')
    return ''
