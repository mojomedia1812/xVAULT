"""Bounded FilmFans and SerienFans requests and temporary access errors."""
import json
from http.client import HTTPException
from urllib.error import HTTPError, URLError

from resources.lib.source_failures import browser_challenge, classify


class FansTemporarilyUnavailable(Exception):
    def __init__(self, message, reason='network', ttl=300):
        super().__init__(message)
        self.xvault_provider_reason = reason
        self.xvault_provider_ttl = ttl


def read_provider(request, stage):
    try:
        body = request.request_bounded(timeout=4, budget=6, limit=2 * 1024 * 1024)
    except HTTPError as exc:
        if browser_challenge(exc.headers):
            raise FansTemporarilyUnavailable(
                f'{stage}: Cloudflare verlangt eine Browserprüfung (HTTP {exc.code})', 'cloudflare'
            ) from None
        if exc.code in (404, 410):
            return ''
        failure = classify(exc)
        raise FansTemporarilyUnavailable(
            f'{stage}: HTTP {exc.code}', failure.reason if failure else 'http',
            300 if stage == 'Index' or exc.code == 429 else 0
        ) from None
    except (URLError, OSError, HTTPException, ValueError) as exc:
        failure = classify(exc)
        raise FansTemporarilyUnavailable(
            f'{stage}: Anbieterabruf fehlgeschlagen ({type(exc).__name__})',
            failure.reason if failure else 'network', 60 if stage == 'Index' else 0
        ) from None
    if browser_challenge(request.getResponseHeader()):
        raise FansTemporarilyUnavailable(f'{stage}: Cloudflare verlangt eine Browserprüfung', 'cloudflare')
    return body


def read_release_data(request):
    body = read_provider(request, 'Release-Daten')
    if not body:
        return {}
    try:
        data = json.loads(body)
    except ValueError:
        raise FansTemporarilyUnavailable('Release-Daten: ungültige Antwort', 'invalid_response', 0) from None
    if not isinstance(data, dict):
        raise FansTemporarilyUnavailable('Release-Daten: ungültige Antwort', 'invalid_response', 0)
    return data


def read_alternative(provider, read, *args, **kwargs):
    try:
        return read(*args, **kwargs)
    except FansTemporarilyUnavailable as exc:
        if exc.xvault_provider_ttl:
            raise
        provider.search_incomplete = True
