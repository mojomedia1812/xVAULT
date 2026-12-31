"""Local-first start page and bounded series radar, using existing playback/sync."""
from collections import defaultdict
import contextlib
import datetime
import json
import os
import sqlite3
import sys
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urlsplit

from resources.lib import control, watch_progress
from resources.lib.movie_identity import imdb_value, title_key, year_value

CACHE_TTL = 6 * 3600
RETRY_DELAY = 5 * 60
WORK_BUDGET = 25
IDENTITY_PREFIX = 'series-identity:'
SERIES_SECTIONS = ('seriesRadar', 'personalNext')
REFRESH_PROPERTY = 'xvault.personal.refresh'
PRIORITY_PROPERTY = 'xvault.personal.refresh_priority'
_worker = None


@contextlib.contextmanager
def database():
    os.makedirs(control.dataPath, exist_ok=True)
    conn = sqlite3.connect(os.path.join(control.dataPath, 'personal.sqlite'), timeout=3)
    try:
        conn.execute('CREATE TABLE IF NOT EXISTS shows (id TEXT PRIMARY KEY, meta TEXT NOT NULL, added REAL NOT NULL)')
        conn.execute('CREATE TABLE IF NOT EXISTS cache (id TEXT PRIMARY KEY, value TEXT NOT NULL, checked REAL NOT NULL)')
        yield conn
        conn.commit()
    finally:
        conn.close()


def subscriptions():
    with database() as conn:
        return [json.loads(row[0]) for row in conn.execute('SELECT meta FROM shows ORDER BY added DESC')]


def cached():
    with database() as conn:
        return {row[0]: dict(json.loads(row[1]), checked=row[2]) for row in conn.execute('SELECT id,value,checked FROM cache')}


def save_cache(identifier, value, *, from_history=False, checked=None):
    identifier = str(identifier)
    row = (identifier, json.dumps(value), time.time() if checked is None else checked)
    with database() as conn:
        if from_history:
            conn.execute('INSERT OR REPLACE INTO cache VALUES (?,?,?)', row)
        else:
            # Test the subscription in the same statement as the write.
            conn.execute('INSERT OR REPLACE INTO cache SELECT ?,?,? WHERE EXISTS (SELECT 1 FROM shows WHERE id=?)',
                         row + (identifier,))


def save_source_status(identifier, snapshot, status):
    from resources.lib.radar_probe import is_incomplete

    now = time.time()
    identifier = str(identifier)
    checked = snapshot['checked']
    with database() as conn:
        row = conn.execute('SELECT value FROM cache WHERE id=? AND checked=?', (identifier, checked)).fetchone()
        if row is None:
            return False
        value = json.loads(row[0])
        if value.get('episode') != snapshot.get('episode') or value.get('last') != snapshot.get('last'):
            return False
        if is_incomplete(status):
            value['source_retry_after'] = now + RETRY_DELAY
            if not value.get('source_checked'):
                value['source_status'] = status
        else:
            value.pop('source_retry_after', None)
            value.update(source_status=status, source_checked=now)
        # Another refresh may have updated the row after the read.
        result = conn.execute('UPDATE cache SET value=? WHERE id=? AND checked=? AND value=?',
                              (json.dumps(value), identifier, checked, row[0]))
        return result.rowcount == 1


def _source_check_due(value, now):
    retry_after = value.get('source_retry_after')
    if retry_after:
        return now >= retry_after
    return now - value.get('source_checked', 0) >= CACHE_TTL


def toggle(meta):
    identifier = str(meta.get('tmdb_id') or '')
    if not identifier.isdigit():
        control.infoDialog('Für diese Serie fehlt die TMDb-ID.')
        return
    with database() as conn:
        exists = conn.execute('SELECT 1 FROM shows WHERE id=?', (identifier,)).fetchone()
        if exists:
            conn.execute('DELETE FROM shows WHERE id=?', (identifier,))
            conn.execute('DELETE FROM cache WHERE id=?', (identifier,))
        else:
            value = dict(meta, mediatype='tvshow')
            value.pop('episodes', None)
            conn.execute('INSERT INTO shows VALUES (?,?,?)', (identifier, json.dumps(value), time.time()))
    request_refresh()
    control.infoDialog('Aus Serien-Radar entfernt' if exists else 'Im Serien-Radar vorgemerkt')
    control.execute('Container.Refresh')


def context(meta):
    return ('Serien-Radar: vormerken / entfernen', 'RunPlugin(%s)' % url('radarToggle', sysmeta=json.dumps(meta)))


def url(action, **params):
    return 'plugin://plugin.video.xvault/?' + urlencode(dict(action=action, **params))


def series_section(path, action=None):
    parsed = urlsplit(path)
    if parsed.scheme != 'plugin' or parsed.netloc != control.addonId:
        return ''
    query = parse_qs(parsed.query)
    current = query.get('action', [''])[0]
    section = current if action is None else query.get('section', [''])[0]
    return section if section in SERIES_SECTIONS and (action is None or current == action) else ''


def item_meta(item):
    extra = item.get('extra') or {}
    meta = dict(extra.get('meta') or {})
    for field in ('mediatype', 'tmdb_id', 'imdb_id'):
        if extra.get(field) and not meta.get(field):
            meta[field] = extra[field]
    if item.get('name'):
        meta['sysname'] = item['name']
    meta.update(title=meta.get('title') or item.get('title') or item.get('name'), year=item.get('year') or meta.get('year') or '0')
    if item.get('season') is not None and item.get('episode') is not None:
        meta.update(mediatype='episode', season=item['season'], episode=item['episode'])
    else:
        meta.setdefault('mediatype', 'movie')
    return meta


def progress_items():
    from resources.lib.sync import binge_sync
    return sorted(binge_sync.load_items(), key=lambda i: i.get('updated_at') or '', reverse=True)


def continuing(items=None, mediatype=None):
    from resources.lib import playback_state
    result = []
    is_hidden = None
    for item in progress_items() if items is None else items:
        if not _resumable(item):
            continue
        meta = item_meta(item)
        if mediatype is not None and meta.get('mediatype') != mediatype:
            continue
        if is_hidden is None:
            is_hidden = playback_state.hidden_filter()
        if not is_hidden(meta):
            result.append(item)
            if len(result) == 30:
                break
    return result


def _resumable(item):
    return (not item.get('progress_reset') and not item.get('completed')
            and watch_progress.should_store_resume(item.get('position_seconds'), item.get('duration_seconds')))


def _series_identity(meta, cache):
    identifier = str(meta.get('tmdb_id') or '')
    if identifier or not _series_title(meta):
        return identifier, {}
    key = imdb_value(meta.get('imdb_id')) or json.dumps([_series_title(meta), year_value(meta.get('year'))])
    key = IDENTITY_PREFIX + key
    resolved = cache.get(key, {}).get('identity') or {}
    return resolved.get('tmdb_id') or key, resolved


def last_episodes(items, cache):
    """Group current history by the known or locally resolved series ID."""
    result = {}
    for item in items:
        if _episode_number(item) is None:
            continue
        meta = item_meta(item)
        identifier, resolved = _series_identity(meta, cache)
        if not identifier or identifier in result:
            continue
        if resolved:
            meta = with_series_art(dict(meta, tmdb_id=identifier), resolved)
        result[identifier] = item, meta
    return result


def _episode_number(item, season='season', episode='episode'):
    try:
        return int(item[season]), int(item[episode])
    except (KeyError, TypeError, ValueError):
        return None


def _series_title(meta):
    return str(meta.get('tvshowtitle') or meta.get('title') or '').strip().casefold()


def with_series_art(meta, cached_meta):
    """Use cached series art without taking its episode or playback metadata."""
    art = {key: control.selectArtwork((cached_meta[key], meta.get(key)))
           for key in ('poster', 'fanart') if cached_meta.get(key)}
    return dict(meta, **art) if art else meta


def _series_keys(meta):
    for field in ('tmdb_id', 'imdb_id'):
        if meta.get(field):
            yield field, str(meta[field])
    title = _series_title(meta)
    if title:
        yield 'title', title


def _episode_history(items, cache=None):
    """Index series aliases while preserving newest-first playback order."""
    index = defaultdict(list)
    for order, item in enumerate(items):
        number = _episode_number(item)
        if number is None:
            continue
        meta = item_meta(item)
        if cache and not meta.get('tmdb_id'):
            identifier, resolved = _series_identity(meta, cache)
            if resolved:
                meta['tmdb_id'] = identifier
        watched = item.get('watch_state') != 'unwatched' and (
            item.get('completed') or item.get('watch_state') == 'watched')
        for key in _series_keys(meta):
            index[key].append((number, order, meta, watched))
    return index


def _same_series(meta, other):
    ids = [(str(meta[field]), str(other[field])) for field in ('tmdb_id', 'imdb_id')
           if meta.get(field) and other.get(field)]
    if ids:
        return all(left == right for left, right in ids)
    years = {str(m.get('year') or '0') for m in (meta, other)} - {'0'}
    return _series_title(meta) == _series_title(other) and len(years) <= 1


def _watched_episodes(history, meta):
    latest = {}
    for key in _series_keys(meta):
        for number, order, other, watched in history.get(key, ()):
            if (number not in latest or order < latest[number][0]) and _same_series(meta, other):
                latest[number] = order, watched
    return {number for number, (_, watched) in latest.items() if watched}


def _cache_matches(value, marker, watched):
    if value.get('last') != marker:
        return False
    episode = value.get('episode')
    if not episode:
        return True
    number = _episode_number(episode, 'season_number', 'episode_number')
    return number is not None and number not in watched


def series_continuations(items=None):
    """Offer unfinished episodes and series with a next episode or a pending check."""
    from resources.lib import playback_state
    items = progress_items() if items is None else list(items)
    if not items:
        return []
    cache = cached()
    latest = last_episodes(items, cache)
    if not latest:
        return []
    history = _episode_history(items, cache)
    is_hidden = playback_state.hidden_filter()
    result = []
    for identifier, (last, meta) in latest.items():
        if is_hidden(meta):
            continue
        watched = _watched_episodes(history, meta)
        resume = _episode_number(last) not in watched and _resumable(last)
        value = cache.get(identifier, {}) if meta.get('tmdb_id') else {}
        meta = with_series_art(meta, value.get('meta') or {})
        marker = [last.get('season'), last.get('episode'), last.get('completed')]
        if not _cache_matches(value, marker, watched):
            value = {}
        # A failed check may retain a previous successful result. Only an
        # explicit null episode means the series was confirmed caught up.
        if not resume and 'episode' in value and value['episode'] is None:
            continue
        if value:
            value = dict(value, meta=with_series_art(value.get('meta') or meta, meta))
        result.append({'meta': meta, 'last': last, 'resume': resume, 'cache': value})
    return result


def radar_rows():
    cache = cached()
    items = progress_items()
    latest = last_episodes(items, cache)
    history = _episode_history(items, cache)
    rows = []
    for meta in subscriptions():
        identifier = str(meta.get('tmdb_id'))
        value = cache.get(identifier, {})
        last, _ = latest.get(identifier, (None, None))
        marker = [last.get('season'), last.get('episode'), last.get('completed')] if last else None
        if not _cache_matches(value, marker, _watched_episodes(history, meta)):
            value = {}
        rows.append({'meta': meta, 'cache': value, 'resume': False})
    return rows


def next_episode(episodes, last, watched=()):
    """Use aired, unwatched regular episodes; handle season boundaries explicitly."""
    today = datetime.date.today().isoformat()
    episodes = sorted((e for e in episodes if e.get('season_number', 0) > 0 and e.get('air_date') and e['air_date'] <= today
                       and _episode_number(e, 'season_number', 'episode_number') not in watched),
                      key=lambda e: (e['season_number'], e['episode_number']))
    if not last:
        return episodes[-1] if episodes else None
    current = (int(last.get('season') or 0), int(last.get('episode') or 0)) if last else (0, 0)
    for episode in episodes:
        number = (episode['season_number'], episode['episode_number'])
        if number > current or (number == current and not last.get('completed')):
            return episode
    return None


def _temporary_catalogue_error(error):
    if isinstance(error, HTTPError):
        return error.code in (408, 429, 500, 502, 503, 504)
    return isinstance(error, (TimeoutError, URLError, ConnectionError))


def fetch(path, deadline, **params):
    from resources.lib.requestHandler import cRequestHandler
    from resources.lib.tmdb import cTMDB
    api = cTMDB()
    query = urlencode(dict(params, api_key=api.api_key, language='de-DE'))
    url = api.URL + path + '?' + query
    for attempt in range(2):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError('Radar budget exhausted')
        budget = min(3 if attempt == 0 else 4, remaining)
        try:
            return json.loads(cRequestHandler(url, caching=False).request_bounded(
                timeout=budget, budget=budget, limit=2 * 1024 * 1024))
        except (OSError, URLError) as exc:
            # Retry a transient connection once if the original deadline permits it.
            # Rate limiting is retried by the next background check instead.
            if (attempt or not _temporary_catalogue_error(exc)
                    or getattr(exc, 'code', None) == 429 or deadline - time.monotonic() < 0.5):
                raise


def _tmdb_art(data):
    sizes = {'poster': ('poster_path', 'w342'), 'fanart': ('backdrop_path', 'w1280')}
    return {key: 'https://image.tmdb.org/t/p/' + size + data[field]
            for key, (field, size) in sizes.items() if str(data.get(field) or '').startswith('/')}


def resolve_series_identity(meta):
    """Resolve legacy series with a unique IMDb or exact TMDb name match."""
    deadline = time.monotonic() + 4
    imdb = imdb_value(meta.get('imdb_id'))
    if imdb:
        data = fetch('find/' + imdb, deadline, external_source='imdb_id')
        matches = data.get('tv_results') or []
    else:
        name = meta.get('tvshowtitle') or meta.get('title')
        year = year_value(meta.get('year'))
        query = {'query': name}
        if year:
            query['first_air_date_year'] = year
        data = fetch('search/tv', deadline, **query)
        if data.get('total_pages', 1) > 1:
            return {}
        wanted = title_key(name)
        matches = [show for show in data.get('results') or []
                   if wanted and wanted in (title_key(show.get('name')), title_key(show.get('original_name')))
                   and (not year or year_value(show.get('first_air_date')) == year)]
    if len(matches) != 1:
        return {}
    identifier = str(matches[0].get('id') or '')
    return dict(_tmdb_art(matches[0]), tmdb_id=identifier) if identifier.isdigit() else {}


def refresh_one(meta, last=None, watched=()):
    deadline = time.monotonic() + WORK_BUDGET
    identifier = str(meta['tmdb_id'])
    detail = fetch('tv/' + identifier, deadline)
    meta = dict(meta, number_of_seasons=detail.get('number_of_seasons', 0))
    meta.update(_tmdb_art(detail))
    seasons = [s for s in detail.get('seasons', []) if s.get('season_number', 0) > 0 and s.get('air_date') and s['air_date'] <= datetime.date.today().isoformat()]
    start = int(last.get('season') or 1) if last else (seasons[-1]['season_number'] if seasons else 1)
    episodes = []
    # At most two seasons per check, including the next season after a finale.
    for season in [s for s in seasons if s['season_number'] >= start][:2]:
        episodes.extend(fetch('tv/%s/season/%s' % (identifier, season['season_number']), deadline).get('episodes', []))
    episode = next_episode(episodes, last, watched)
    value = {'meta': meta, 'episode': episode, 'source_status': 'nicht geprüft'}
    if episode:
        value['meta'] = dict(meta, mediatype='episode', season=episode['season_number'], episode=episode['episode_number'],
                             episode_title=episode.get('name', ''), episode_premiered=episode.get('air_date', ''))
    return value


def request_refresh(force=False):
    import xbmcgui
    if force:
        with database() as conn:
            conn.execute('UPDATE cache SET checked=0')
    win = xbmcgui.Window(10000)
    if force or not win.getProperty(REFRESH_PROPERTY):
        win.setProperty(REFRESH_PROPERTY, 'force' if force else 'pending')


def episode_completed(meta):
    import xbmcgui
    identifier = str(meta.get('tmdb_id') or '')
    if not identifier.isdigit():
        identifier, _ = _series_identity(meta, cached())
    if identifier:
        xbmcgui.Window(10000).setProperty(PRIORITY_PROPERTY, identifier)
    request_refresh()


def refresh_visible_series():
    if any(control.condVisibility(condition) for condition in (
            'Window.IsActive(fullscreenvideo)', 'Window.IsActive(busydialog)',
            'Window.IsActive(busydialognocancel)', 'Container.IsUpdating')):
        return False
    if series_section(control.getInfoLabel('Container.FolderPath') or ''):
        control.execute('Container.Refresh')
    return True


def worker():
    import xbmc
    import xbmcgui
    from resources.lib import update_maintenance
    monitor = xbmc.Monitor()
    win = xbmcgui.Window(10000)
    next_check = time.monotonic() + 15
    refresh_pending = False
    while not monitor.waitForAbort(1) and not update_maintenance.requested():
        if refresh_pending:
            refresh_pending = not refresh_visible_series()
        request = win.getProperty(REFRESH_PROPERTY)
        priority = win.getProperty(PRIORITY_PROPERTY)
        if time.monotonic() < next_check and not request and not priority:
            continue
        if xbmc.Player().isPlayingVideo() or control.getSetting('personal.display', '1') == '0':
            continue
        win.clearProperty(REFRESH_PROPERTY)
        win.clearProperty(PRIORITY_PROPERTY)
        next_check = time.monotonic() + 30
        try:
            cache = cached()
            items = progress_items()
            history = last_episodes(items, cache)
            episode_history = _episode_history(items, cache)
            subscriptions_by_id = {str(m['tmdb_id']): m for m in subscriptions()}
            shows = dict(subscriptions_by_id)
            # Completed episodes also populate the next-episode section without subscription.
            shows.update({key: meta for key, (_, meta) in history.items() if key not in shows})
            if priority in shows:
                shows = {priority: shows[priority], **shows}
            for identifier, meta in shows.items():
                if monitor.abortRequested() or update_maintenance.requested():
                    return
                last, _ = history.get(identifier, (None, None))
                marker = [last.get('season'), last.get('episode'), last.get('completed')] if last else None
                old = cache.get(identifier, {})
                needs_identity = identifier.startswith(IDENTITY_PREFIX)
                watched = () if needs_identity else _watched_episodes(episode_history, meta)
                cache_matches = needs_identity or _cache_matches(old, marker, watched)
                now = time.time()
                if request != 'force' and cache_matches and (
                        now < old.get('retry_after', 0)
                        or now - old.get('checked', 0) < CACHE_TTL and not old.get('error')):
                    if identifier == priority and not needs_identity and not old.get('error'):
                        refresh_pending = True
                        break
                    continue
                try:
                    value = {'identity': resolve_series_identity(meta)} if needs_identity else refresh_one(meta, last, watched)
                    value['last'] = marker
                    episode = value.get('episode')
                    previous_episode = old.get('episode')
                    if (not needs_identity and episode and previous_episode
                            and _episode_number(episode, 'season_number', 'episode_number')
                            == _episode_number(previous_episode, 'season_number', 'episode_number')):
                        for key in ('source_status', 'source_checked', 'source_retry_after'):
                            if key in old:
                                value[key] = old[key]
                    # cache also supports recently watched, non-subscribed shows
                    save_cache(identifier, value, from_history=last is not None)
                    if identifier == priority:
                        if needs_identity:
                            resolved = value['identity'].get('tmdb_id')
                            if resolved and not win.getProperty(PRIORITY_PROPERTY):
                                win.setProperty(PRIORITY_PROPERTY, resolved)
                        else:
                            # Kodi reloads the directory with a busy dialog.
                            # Only the result of the just-finished episode warrants that reload.
                            refresh_pending = True
                except Exception as exc:
                    xbmc.log('xVAULT radar: %s; erneuter Versuch im Hintergrund' % type(exc).__name__, xbmc.LOGWARNING)
                    failed = dict(old if cache_matches else {}, last=marker, error=type(exc).__name__,
                                  retry_after=time.time() + RETRY_DELAY)
                    failed['meta'] = failed.get('meta') or meta
                    # The time shown in the menu still describes the last successful observation.
                    checked = failed.pop('checked', 0)
                    save_cache(identifier, failed, from_history=last is not None, checked=checked)
                # One bounded show per tick prevents long startup/network bursts.
                break
            else:
                # Sources are optional metadata. Publish the episode before
                # issuing any hoster requests, including on slow devices.
                from resources.lib.radar_probe import PROBE_UNAVAILABLE, probe
                for identifier in subscriptions_by_id:
                    value = cache.get(identifier, {})
                    if not value.get('episode') or not _source_check_due(value, time.time()):
                        continue
                    try:
                        status = probe(value['meta'], budget=12)
                    except Exception as exc:
                        xbmc.log('xVAULT radar sources: ' + type(exc).__name__, xbmc.LOGWARNING)
                        status = PROBE_UNAVAILABLE
                    save_source_status(identifier, value, status)
                    break
        except Exception as exc:
            xbmc.log('xVAULT personal worker: ' + type(exc).__name__, xbmc.LOGWARNING)


def start_background():
    global _worker
    if _worker is None or not _worker.is_alive():
        _worker = threading.Thread(target=worker, name='xvault-personal', daemon=True)
        _worker.start()


def add(label, action, meta=None, folder=False, description='', context_items=None, icon=None, section=''):
    import xbmcgui
    import xbmcplugin
    params = {'sysmeta': json.dumps(meta)} if meta else {}
    if section and action == 'personalPlay':
        params['section'] = section
        if folder:
            params['select'] = '1'
    target = url(action, **params)
    item = xbmcgui.ListItem(label=label, offscreen=True)
    art = {'thumb': (meta or {}).get('poster') or 'DefaultTVShows.png', 'fanart': (meta or {}).get('fanart') or control.addonFanart()}
    if meta and meta.get('poster'):
        art['poster'] = art['thumb']
    if icon:
        # Estuary's small ListItem.Icon prefers thumb. Keep the existing large
        # artwork as poster, which its preview panel prefers over thumb.
        glyph = os.path.join(control.artPath(), 'personal', icon)
        art.update(poster=art['thumb'], icon=glyph, thumb=glyph)
    item.setArt(art)
    info = item.getVideoInfoTag()
    plot = description or (meta or {}).get('plot', '')
    native = hasattr(info, 'setPlot')
    if native:
        info.setTitle(label)
        info.setPlot(plot)
    else:
        item.setInfo('video', {'title': label, 'plot': plot})
    # personalPlay first performs source selection, just like a regular search
    # result. Advertising a playable item makes Kodi wait for a resolved video
    # even when the action only opens the source directory.
    item.setProperty('IsPlayable', 'true' if action == 'play' else 'false')
    if meta:
        from resources.lib import playback_state
        context_items = list(context_items or [])
        if action == 'personalPlay':
            manual_params = dict(params, manual='1')
            manual_params.pop('select', None)
            context_items.insert(0, playback_state.stream_selection_context(
                sys.argv[0], action='personalPlay', **manual_params))
        context_items = playback_state.merge_context(context_items, meta)
        state = playback_state.progress_for(meta)
        if state:
            mediatype = playback_state.normalize(meta)['mediatype']
            playcount = 1 if state.get('completed') else 0
            if native:
                info.setMediaType(mediatype)
                info.setPlaycount(playcount)
            else:
                item.setInfo('video', {'mediatype': mediatype, 'playcount': playcount})
            if hasattr(info, 'setResumePoint') and not state.get('completed') and not state.get('progress_reset'):
                info.setResumePoint(float(state.get('position_seconds') or 0), float(state.get('duration_seconds') or 0))
    if context_items:
        item.addContextMenuItems(context_items)
    xbmcplugin.addDirectoryItem(int(sys.argv[1]), target, item, folder)


def render_preview():
    show_movies, show_series = enabled('continue'), enabled('next')
    history = progress_items() if show_movies or show_series else []
    for item in (continuing(history, mediatype='movie')[:3] if show_movies else []):
        add('Filme fortsetzen · %s · %s' % (item.get('name') or item['title'], watch_progress.format_time(item['position_seconds'])), 'personalPlay', item_meta(item))
    for row in (series_continuations(history)[:3] if show_series else []):
        entry = row['cache']
        if row['resume']:
            meta, last = row['meta'], row['last']
            add('Serien fortsetzen · %s · S%02dE%02d · ab %s' % (meta['title'], int(meta['season']), int(meta['episode']), watch_progress.format_time(last['position_seconds'])), 'personalPlay', meta)
        elif entry.get('episode'):
            meta = entry['meta']
            add('Serien fortsetzen · %s · S%02dE%02d' % (meta['title'], int(meta['season']), int(meta['episode'])), 'personalPlay', meta)
    radar_enabled = enabled('radar')
    subscribed = {str(m['tmdb_id']) for m in subscriptions()} if radar_enabled else set()
    for key, entry in (cached().items() if subscribed else []):
        if key in subscribed and entry.get('episode'):
            meta = entry['meta']
            add('Serien-Radar · %s · S%02dE%02d · %s' % (meta['title'], int(meta['season']), int(meta['episode']), entry.get('source_status', 'nicht geprüft')), 'personalPlay', meta)
            break
    if enabled('radio') and control.getSetting('radio.enabled', 'true') != 'false':
        from resources.lib import radio
        index = radio.recent_programs()
        if index:
            programs = index
            recent = radio.stored('radio.history')
            for identifier in sorted(recent, key=recent.get, reverse=True)[:2]:
                station = radio.find(identifier, programs)
                if station:
                    import xbmcplugin
                    xbmcplugin.addDirectoryItem(int(sys.argv[1]), radio.url('radioPlay', id=station['id']), radio.music_item(station, 'Zuletzt gehört · ' + station['name']), False)


def enabled(section):
    return control.getSetting('personal.' + section, 'true') != 'false'


def home():
    import xbmcplugin
    if enabled('continue'):
        add('Filme fortsetzen', 'personalContinue', folder=True, icon='continue.png')
    if enabled('next'):
        add('Serien fortsetzen', 'personalNext', folder=True, icon='next-episodes.png')
    if enabled('radar'):
        add('Serien-Radar · vorgemerkte Serien', 'seriesRadar', folder=True, icon='series-radar.png')
    if enabled('radio') and control.getSetting('radio.enabled', 'true') != 'false':
        add('Meine Radiofavoriten', 'radioFavorites', folder=True, icon='radio-favorites.png')
        add('Zuletzt gehörte Sender', 'radioRecent', folder=True, icon='radio-recent.png')
        from resources.lib import radio
        radio.quick_favorites()
    add('Systemcheck', 'systemCheck', folder=True)
    add('Wiedergabedaten verwalten', 'playbackManage', folder=True)
    xbmcplugin.setPluginCategory(int(sys.argv[1]), 'Mein xVAULT')
    xbmcplugin.addSortMethod(int(sys.argv[1]), xbmcplugin.SORT_METHOD_UNSORTED)
    xbmcplugin.endOfDirectory(int(sys.argv[1]), cacheToDisc=False)


def show(action):
    import xbmcplugin
    if action == 'personalContinue':
        rows = continuing(mediatype='movie')
        for item in rows:
            add('%s · ab %s' % (item.get('name') or item['title'], watch_progress.format_time(item['position_seconds'])), 'personalPlay', item_meta(item))
        if not rows:
            add('Noch keine begonnenen Filme', 'personalInfo')
    else:
        from resources.lib import playback_settings
        source_folder = playback_settings.get_mode() == playback_settings.MODE_DIRECTORY
        rows = radar_rows() if action == 'seriesRadar' else series_continuations()
        for row in rows:
            meta, value = row['meta'], row['cache']
            if row['resume']:
                last = row['last']
                add('%s · S%02dE%02d · ab %s' % (meta['title'], int(meta['season']), int(meta['episode']), watch_progress.format_time(last['position_seconds'])),
                    'personalPlay', meta, folder=source_folder, section=action,
                    description='Unterbrochene Folge an der gespeicherten Position fortsetzen.')
                continue
            ep = value.get('episode')
            checked = value.get('checked', 0)
            stale = checked and time.time() - checked >= CACHE_TTL
            label = meta.get('title', 'Serie')
            if ep:
                label += ' · S%02dE%02d · %s' % (ep['season_number'], ep['episode_number'], ep.get('name') or '')
                status = value.get('source_status', 'nicht geprüft')
                if value.get('source_retry_after') and value.get('source_checked'):
                    status += ' · erneute Prüfung ausstehend'
                elif value.get('source_checked') and time.time() - value['source_checked'] > CACHE_TTL:
                    status = 'Quellenprüfung veraltet'
                label += ' · ' + status
            else:
                label += ' · ' + ('Prüfung vorübergehend nicht möglich' if value.get('error') else 'keine weitere ausgestrahlte Folge gefunden' if value else 'Prüfung ausstehend')
            if ep and value.get('error'):
                label += ' · letzte Prüfung fehlgeschlagen'
            if stale and value:
                label += ' · Stand veraltet'
            contexts = [context(meta)]
            if ep:
                contexts.append(('Deutsche Quellen jetzt prüfen', 'RunPlugin(%s)' % url('radarSources', id=str(meta['tmdb_id']))))
            target_meta = value.get('meta') or meta
            target_action = 'personalPlay' if ep else 'personalInfo'
            if not ep and value and not value.get('error') and target_meta.get('number_of_seasons'):
                target_action = 'seasons'
            add(label, target_action, target_meta, folder=target_action == 'seasons' or (bool(ep) and source_folder),
                section=action, context_items=contexts,
                description='Quellenangaben sind Anbieterangaben, keine bestätigte Tonspur. Stand: %s' %
                (time.strftime('%d.%m.%Y %H:%M', time.localtime(checked)) if checked else 'noch nicht erfolgreich geprüft'))
        if not rows:
            add('Serien über ihr Kontextmenü vormerken' if action == 'seriesRadar' else 'Aktuell keine Serien zum Fortsetzen', 'personalInfo')
        add('Serienprüfung im Hintergrund anfordern', 'radarRefresh')
    xbmcplugin.setPluginCategory(int(sys.argv[1]), 'Mein xVAULT / ' + {'seriesRadar': 'Serien-Radar', 'personalNext': 'Serien fortsetzen', 'personalContinue': 'Filme fortsetzen'}[action])
    xbmcplugin.addSortMethod(int(sys.argv[1]), xbmcplugin.SORT_METHOD_UNSORTED)
    xbmcplugin.endOfDirectory(int(sys.argv[1]), cacheToDisc=False)
    if action in SERIES_SECTIONS:
        request_refresh()


def play(meta, section='', select=None, *, manual=False):
    # Fetch the latest account position before the existing source/player path.
    from resources.lib.sync import storage, engine
    if storage.is_enabled() and storage.is_logged_in():
        synced = False
        try:
            synced = engine.synchronize(active=True)
        except Exception as exc:
            from resources.lib import log_utils
            log_utils.log('xVAULT personal sync: ' + type(exc).__name__, log_utils.LOGWARNING)
        if not synced:
            control.infoDialog('Abgleich derzeit nicht erreichbar; lokaler Wiedergabestand wird verwendet.', time=5000)
    from resources.lib.sources import sources
    params = {'sysmeta': json.dumps(meta)}
    if section in SERIES_SECTIONS:
        params['_xvault_personal_section'] = section
        if select == '1':
            params['select'] = select
    source_player = sources()
    return source_player.manual(params) if manual else source_player.play(params)


def source_check(identifier):
    """Use the normal source collector in an isolated Kodi script, never the menu."""
    import xbmc
    import xbmcgui
    win = xbmcgui.Window(10000)
    if win.getProperty('xvault.radar.sources'):
        control.infoDialog('Eine Quellenprüfung läuft bereits.')
        return
    value = cached().get(str(identifier))
    if not value or not value.get('episode'):
        return
    if not _source_check_due(value, time.time()):
        control.infoDialog(value.get('source_status', 'Nicht geprüft'))
        return
    win.setProperty('xvault.radar.sources', str(identifier))
    xbmc.executebuiltin('RunScript(%s,%s)' % (os.path.join(control.addonPath, 'resources', 'lib', 'radar_probe.py'), identifier))
    control.infoDialog('Deutsche Quellen werden im Hintergrund geprüft (max. 20 Sekunden).')
