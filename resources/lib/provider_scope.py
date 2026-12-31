"""Provider media restrictions and per-search language scope."""

from contextlib import contextmanager
from threading import local


_search = local()


@contextmanager
def manual_search():
    """Allow the active search worker to query all supported languages."""
    previous = manual_search_active()
    _search.manual = True
    try:
        yield
    finally:
        _search.manual = previous


def manual_search_active():
    return getattr(_search, 'manual', False)


def search_language(get_setting):
    return '0' if manual_search_active() else (get_setting('hosts.language') or '0')


def allowed(provider, mediatype=None, season=None, episode=None):
    if provider != 'movie2k2':
        return True
    if str(mediatype or '').lower() in ('tv', 'tvshow', 'season', 'episode'):
        return False
    # Season zero is also used by films; an episode number identifies specials.
    # Reject malformed non-empty coordinates rather than searching a film title.
    return all(value in (None, '', 0, '0', '0.0') for value in (season, episode))
