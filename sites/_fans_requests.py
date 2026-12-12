"""First-party FilmFans and SerienFans reads and temporary access errors."""
import json
from http.client import HTTPException
from urllib.error import HTTPError, URLError

from resources.lib.source_failures import classify


class FansTemporarilyUnavailable(Exception):
    def __init__(self, message, reason='network', ttl=300):
        super().__init__(message)
        self.xvault_provider_reason = reason
        self.xvault_provider_ttl = ttl


def _challenge(headers):
    return bool(headers and headers.get('cf-mitigated', '').lower() == 'challenge')


def read_provider(request, stage):
    try:
        body = request.request_bounded(timeout=4, budget=6, limit=2 * 1024 * 1024)
    except HTTPError as exc:
        if _challenge(exc.headers):
            raise FansTemporarilyUnavailable(
                f'{stage}: Cloudflare verlangt eine Browserprüfung (HTTP {exc.code})', 'cloudflare'
            ) from None
        if exc.code in (404, 410) and stage != 'Index':
            return ''
        failure = classify(exc)
        raise FansTemporarilyUnavailable(
            f'{stage}: HTTP {exc.code}', failure.reason if failure else 'access'
        ) from None
    except (URLError, OSError, HTTPException, ValueError) as exc:
        failure = classify(exc)
        raise FansTemporarilyUnavailable(
            f'{stage}: Anbieterabruf fehlgeschlagen ({type(exc).__name__})',
            failure.reason if failure else 'network'
        ) from None
    if _challenge(request.getResponseHeader()):
        raise FansTemporarilyUnavailable(f'{stage}: Cloudflare verlangt eine Browserprüfung', 'cloudflare')
    return body


def read_release_data(request):
    body = read_provider(request, 'Release-Daten')
    if not body:
        return {}
    try:
        data = json.loads(body)
    except ValueError:
        raise FansTemporarilyUnavailable('Release-Daten: ungültige Antwort', 'invalid_response') from None
    if not isinstance(data, dict):
        raise FansTemporarilyUnavailable('Release-Daten: ungültige Antwort', 'invalid_response')
    return data
