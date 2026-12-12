import hashlib
from itertools import chain
import time

from resources.lib import bookmarkDB, control, playcountDB, watch_progress
from resources.lib.sync import device, storage
from resources.lib.sync.api_client import ApiError, Client


FILENAME = 'sync_binge_state.json'


def record_playback(meta, name, year, current_time, total_time, completed=None, push=True, session_id=None, base_revision=None, sequence=0, watch_base_revision=None, record_completion=True):
    try:
        duration = int(total_time or 0)
        position = int(current_time or 0)
    except Exception:
        return False
    if duration <= 0 or position <= 0:
        return False
    watched_percent = round((float(position) / float(duration)) * 100.0, 2)
    if completed is None:
        completed = watch_progress.is_completed_position(position, duration)
    item = {
        'schema_version': 1,
        'item_key': item_key(meta, name, year),
        'title': meta.get('title') or name,
        'name': name,
        'year': str(year or meta.get('year') or '0'),
        'season': _maybe_int(meta.get('season')),
        'episode': _maybe_int(meta.get('episode')),
        'position_seconds': position,
        'duration_seconds': duration,
        'watched_percent': watched_percent,
        'completed': bool(completed),
        'provider': 'xvault',
        'updated_at': iso_now(),
        'extra': {
            'mediatype': ('episode' if meta.get('mediatype') != 'movie' and _maybe_int(meta.get('episode')) is not None and _maybe_int(meta.get('season')) is not None else meta.get('mediatype')),
            'imdb_id': meta.get('imdb_id') or meta.get('imdbnumber') or meta.get('imdb'),
            'tmdb_id': meta.get('tmdb_id'),
            'meta': {k: meta[k] for k in ('title', 'originaltitle', 'year', 'mediatype', 'tmdb_id', 'imdb_id', 'imdbnumber', 'season', 'episode', 'episode_title', 'episode_premiered', 'poster', 'fanart', 'plot', 'premiered', 'number_of_seasons') if k in meta},
        },
    }
    item['sequence'] = sequence
    save_items([item])
    from resources.lib.sync import engine
    engine.record(item, session_id=session_id, base_revision=base_revision)
    if completed and record_completion:
        engine.record(item, kind='watch', base_revision=watch_base_revision)
    if push and storage.is_enabled() and storage.is_logged_in():
        push_local(silent=True)
    return True


def update_watch_status_from_params(params, push=True):
    try:
        import json
        meta = json.loads(params.get('meta') or '{}')
    except Exception:
        return False
    watched = str(params.get('playCount', '0')) == '1'
    return update_watch_status(meta, watched=watched, push=push)


def update_watch_status(meta, watched=True, push=True):
    item = _manual_watch_item(meta, watched)
    if not item:
        return False
    save_items([item])
    from resources.lib.sync import engine
    engine.record(item, kind='watch')
    if push and storage.is_enabled() and storage.is_logged_in():
        push_local(silent=True)
    return True


def item_key(meta, name, year):
    season = _maybe_int(meta.get('season'))
    episode = _maybe_int(meta.get('episode'))
    kind = meta.get('mediatype') or ('episode' if episode is not None else 'movie')
    if kind == 'movie':
        season = episode = None
    elif season is not None and episode is not None and episode > 0:
        kind = 'episode'
    elif kind == 'season':
        episode = None
    else:
        kind, season, episode = 'tvshow', None, None
    suffix = '%s:%s' % (season if season is not None else '', episode if episode is not None else '')
    if meta.get('tmdb_id'):
        base = '%s:tmdb:%s:%s' % (kind, meta.get('tmdb_id'), suffix)
    elif meta.get('imdb_id') or meta.get('imdbnumber') or meta.get('imdb'):
        base = '%s:imdb:%s:%s' % (kind, meta.get('imdb_id') or meta.get('imdbnumber') or meta.get('imdb'), suffix)
    else:
        base = '%s:name:%s:%s:%s' % (kind, (meta.get('title') or name).strip(), year, suffix)
    return hashlib.sha256(base.encode('utf-8')).hexdigest()


def normalize_legacy_item(item):
    value = dict(item)
    meta = dict(item.get('extra') or {})
    meta.update(title=item.get('title') or item.get('name'), season=item.get('season'), episode=item.get('episode'))
    value['item_key'] = item_key(meta, item.get('name') or item.get('title') or '', str(item.get('year') or '0'))
    return value


def load_items():
    data = storage.read_json(FILENAME, {'items': []})
    return data.get('items', [])


def prepare_resume(meta, name, year):
    """Apply an ID-matched account position to this device's playback label."""
    if control.getSetting('bookmarks') != 'true':
        return
    extra = dict(meta)
    extra['imdb_id'] = extra.get('imdb_id') or extra.get('imdbnumber') or extra.get('imdb')
    probe = {'extra': extra, 'title': meta.get('title') or name, 'name': name,
             'year': year, 'season': meta.get('season'), 'episode': meta.get('episode')}
    keys = set(_candidate_keys(probe))
    def compatible(item):
        other = item.get('extra') or {}
        for field in ('tmdb_id', 'imdb_id'):
            if extra.get(field) and other.get(field) and str(extra[field]) != str(other[field]):
                return False
        return bool(keys.intersection(_candidate_keys(item)))
    matches = [item for item in load_items() if compatible(item)]
    if not matches:
        return
    latest = max(matches, key=lambda i: i.get('updated_at') or '')
    bookmark = _bookmark_id(name, year)
    if latest.get('progress_reset') or latest.get('completed') or (_is_unwatched_marker(latest) and not latest.get('position_seconds')):
        bookmarkDB.remove_query(bookmark, 'bookmarks')
    elif watch_progress.should_store_resume(latest.get('position_seconds'), latest.get('duration_seconds')):
        bookmarkDB.save_query(bookmark, str(latest['position_seconds']), 'bookmarks')


def save_items(items):
    merged = _merge_items(load_items(), items)
    storage.write_json(FILENAME, {'schema_version': 1, 'items': list(merged.values())})


def _merge_items(existing_items, incoming_items):
    merged = {}
    aliases = {}
    identities = {}
    for item in chain(existing_items or (), incoming_items or ()):
        if not isinstance(item, dict):
            continue
        keys = _candidate_keys(item)
        if not keys:
            continue
        ids = _media_ids(item.get('extra') or {})
        group = None
        for candidate in keys:
            matches = [index for index in aliases.get(candidate, ())
                       if _compatible_ids(ids, identities[index])]
            if len(matches) == 1:
                group = matches[0]
                break
        if group is None:
            group = len(merged)
            identities[group] = {}
        identities[group].update(ids)
        current = merged.get(group)
        latest = item if current is None or is_newer(item, current) else current
        extra = latest.get('extra') or {}
        missing_ids = {key: value for key, value in identities[group].items() if not extra.get(key)}
        if missing_ids:
            latest = dict(latest, extra=dict(extra, **missing_ids))
        merged[group] = latest
        for candidate in keys:
            aliases.setdefault(candidate, set()).add(group)
    return merged


def _merge_key(item):
    keys = _candidate_keys(item)
    return keys[0] if keys else item.get('item_key')


def _candidate_keys(item):
    extra = item.get('extra') or {}
    mediatype = _item_mediatype(item)
    keys = []
    if mediatype == 'movie':
        imdb_id = str(extra.get('imdb_id') or '')
        if imdb_id:
            keys.append('movie:imdb:%s' % imdb_id)
        tmdb_id = str(extra.get('tmdb_id') or '')
        if tmdb_id:
            keys.append('movie:tmdb:%s' % tmdb_id)
        keys.append('movie:name:%s:%s' % (_norm_title(item.get('title') or item.get('name')), str(item.get('year') or '')))
    if mediatype == 'tvshow':
        imdb_id = str(extra.get('imdb_id') or '')
        if imdb_id:
            keys.append('tvshow:imdb:%s' % imdb_id)
        tmdb_id = str(extra.get('tmdb_id') or '')
        if tmdb_id:
            keys.append('tvshow:tmdb:%s' % tmdb_id)
        keys.append('tvshow:name:%s' % _norm_title(item.get('title') or item.get('name')))
    if mediatype == 'season':
        tmdb_id = str(extra.get('tmdb_id') or '')
        season = _maybe_int(item.get('season'))
        if tmdb_id and season is not None:
            keys.append('season:tmdb:%s:%s' % (tmdb_id, season))
        keys.append('season:name:%s:%s' % (_norm_title(item.get('title')), season if season is not None else ''))
    if mediatype == 'episode':
        tmdb_id = str(extra.get('tmdb_id') or '')
        imdb_id = str(extra.get('imdb_id') or '')
        season = _maybe_int(item.get('season'))
        episode = _maybe_int(item.get('episode'))
        if imdb_id and season is not None and episode is not None:
            keys.append('episode:imdb:%s:%s:%s' % (imdb_id, season, episode))
        if tmdb_id and season is not None and episode is not None:
            keys.append('episode:tmdb:%s:%s:%s' % (tmdb_id, season, episode))
        keys.append('episode:name:%s:%s:%s' % (_norm_title(item.get('title')), season if season is not None else '', episode if episode is not None else ''))
    if item.get('item_key'):
        keys.append('item:%s' % item.get('item_key'))
    return [key for key in keys if key and '::' not in key]


def sync_local_playcounts():
    local_items = collect_local_playcount_items()
    if not local_items:
        return False
    before = _state_signature(load_items())
    save_items(local_items)
    return _state_signature(load_items()) != before


def collect_local_playcount_items():
    try:
        watched = playcountDB.getWatchedItems()
    except Exception as exc:
        log_sync_warning('failed to collect local playcounts: %s' % exc)
        return []
    items = []
    for row in watched.get('movies', []):
        items.append(_movie_row_to_item(row))
    for row in watched.get('episodes', []):
        items.append(_episode_row_to_item(row))
    for row in watched.get('seasons', []):
        items.append(_season_row_to_item(row))
    for row in watched.get('tvshows', []):
        items.append(_tvshow_row_to_item(row))
    return [item for item in items if item]


def _movie_row_to_item(row):
    title = row.get('title') or row.get('name') or ''
    name = row.get('name') or title
    if not title or not name:
        return None
    imdb_id = row.get('imdb_id') or ''
    year = _year_from_name(name)
    meta = {'mediatype': 'movie', 'imdb_id': imdb_id}
    return {
        'schema_version': 1,
        'item_key': item_key(meta, name, year),
        'title': title,
        'name': name,
        'year': str(year or '0'),
        'season': None,
        'episode': None,
        'position_seconds': 0,
        'duration_seconds': 0,
        'watched_percent': 100.0,
        'completed': True,
        'provider': 'xvault-playcount',
        'updated_at': iso_now(),
        'extra': {
            'mediatype': 'movie',
            'imdb_id': imdb_id,
            'tmdb_id': '',
        },
    }


def _episode_row_to_item(row):
    title = row.get('title') or ''
    name = row.get('name') or title
    season = _maybe_int(row.get('season'))
    episode = _maybe_int(row.get('episode'))
    if not title or not name or season is None or episode is None:
        return None
    meta = {'mediatype': 'episode', 'season': season, 'episode': episode}
    return {
        'schema_version': 1,
        'item_key': item_key(meta, name, '0'),
        'title': title,
        'name': name,
        'year': '0',
        'season': season,
        'episode': episode,
        'position_seconds': 0,
        'duration_seconds': 0,
        'watched_percent': 100.0,
        'completed': True,
        'provider': 'xvault-playcount',
        'updated_at': iso_now(),
        'extra': {
            'mediatype': 'episode',
            'imdb_id': '',
            'tmdb_id': '',
        },
    }


def _season_row_to_item(row):
    title = row.get('title') or ''
    season = _maybe_int(row.get('season'))
    if not title or season is None:
        return None
    name = row.get('name') or '%s S%02d' % (title, season)
    meta = {'mediatype': 'season', 'season': season}
    return {
        'schema_version': 1,
        'item_key': item_key(meta, name, '0'),
        'title': title,
        'name': name,
        'year': '0',
        'season': season,
        'episode': None,
        'position_seconds': 0,
        'duration_seconds': 0,
        'watched_percent': 100.0,
        'completed': True,
        'provider': 'xvault-playcount',
        'updated_at': iso_now(),
        'extra': {
            'mediatype': 'season',
            'imdb_id': '',
            'tmdb_id': '',
            'number_of_episodes': row.get('number_of_episodes') or '',
        },
    }


def _tvshow_row_to_item(row):
    title = row.get('title') or row.get('name') or ''
    if not title:
        return None
    name = row.get('name') or title
    imdb_id = row.get('imdb_id') or ''
    meta = {'mediatype': 'tvshow', 'imdb_id': imdb_id}
    return {
        'schema_version': 1,
        'item_key': item_key(meta, name, '0'),
        'title': title,
        'name': name,
        'year': '0',
        'season': None,
        'episode': None,
        'position_seconds': 0,
        'duration_seconds': 0,
        'watched_percent': 100.0,
        'completed': True,
        'provider': 'xvault-playcount',
        'updated_at': iso_now(),
        'extra': {
            'mediatype': 'tvshow',
            'imdb_id': imdb_id,
            'tmdb_id': '',
            'number_of_seasons': row.get('number_of_seasons') or '',
        },
    }


def _year_from_name(name):
    text = str(name or '').strip()
    if len(text) >= 6 and text[-1:] == ')' and text[-6:-5] == '(':
        year = text[-5:-1]
        if year.isdigit():
            return year
    return '0'


def _state_signature(items):
    return sorted('%s:%s:%s:%s' % (
        _merge_key(item),
        item.get('completed'),
        item.get('watched_percent'),
        item.get('position_seconds'),
    ) for item in items if isinstance(item, dict))


def combined_items():
    sync_local_playcounts()
    merged = _merge_items([], load_items())
    return list(merged.values())


def push_local(silent=False, client=None, require_login=True):
    from resources.lib.sync import engine
    try:
        return engine.synchronize(client=client)
    except Exception as exc:
        log_sync_warning('device sync pending: %s' % exc)
        if not silent:
            control.infoDialog('Abgleich ausstehend. Lokale Änderungen bleiben gespeichert.', icon='WARNING')
        return False


def pull_remote(apply_bookmarks=True, silent=False, client=None, require_login=True):
    from resources.lib.sync import engine
    try:
        return engine.synchronize(client=client, apply_bookmarks=apply_bookmarks)
    except Exception as exc:
        log_sync_warning('device sync pending: %s' % exc)
        return False


def apply_to_bookmarks(items):
    for item in items:
        if item.get('completed'):
            apply_to_playcount(item)
            continue
        if _is_unwatched_marker(item):
            apply_to_unwatched(item)
            continue
        name = item.get('name') or item.get('title')
        year = str(item.get('year') or '0')
        position = item.get('position_seconds')
        if not name or not position:
            continue
        try:
            bookmarkDB.save_query(_bookmark_id(name, year), str(position), 'bookmarks')
        except Exception as exc:
            log_sync_warning('failed to apply bookmark state: %s' % exc)


def apply_local_states(items, clear_bookmarks=(), apply_library=True):
    """Apply only changed keys, with one playcount commit and bookmark flush."""
    updates, removed = {}, set()
    with playcountDB.batch_updates():
        for key, item in items.items():
            bookmark = _bookmark_id(item.get('name') or item.get('title'), item.get('year') or '0')
            if item.get('completed'):
                apply_to_playcount(item, strict=True)
                removed.add(bookmark)
            else:
                if _is_unwatched_marker(item):
                    apply_to_unwatched(item, strict=True)
                if key in clear_bookmarks or item.get('progress_reset'):
                    removed.add(bookmark)
                elif item.get('position_seconds'):
                    updates[bookmark] = str(item['position_seconds'])
        bookmarkDB.update_queries(updates, removed, 'bookmarks')
    if apply_library:
        from resources.lib import library_state, personal
        for item in items.values():
            library_state.write(personal.item_meta(item), completed=bool(item.get('completed')),
                                position=0 if item.get('completed') or item.get('progress_reset') else item.get('position_seconds') or 0,
                                total=item.get('duration_seconds') or 0)


def apply_to_playcount(item, strict=False):
    title = item.get('title') or item.get('name') or ''
    name = item.get('name') or title
    if not title or not name:
        return False
    extra = item.get('extra') or {}
    mediatype = extra.get('mediatype') or ('episode' if item.get('season') is not None and item.get('episode') is not None else 'movie')
    imdb_id = extra.get('imdb_id') or ''
    season = _maybe_int(item.get('season'))
    episode = _maybe_int(item.get('episode'))
    try:
        if mediatype == 'movie' and imdb_id:
            playcountDB.createEntry('movie', title, name, imdb_id, None, None, None, None)
            playcountDB.updatePlaycount('movie', title, name, imdb_id, None, None, None, None, 1)
            return True
        if mediatype == 'tvshow':
            playcountDB.setTvshowStatus(title, name, imdb_id, extra.get('number_of_seasons'), 1)
            return True
        if mediatype == 'season' and season is not None:
            playcountDB.setSeasonStatus(title, name, season, extra.get('number_of_episodes'), 1)
            return True
        if season is not None and episode is not None:
            playcountDB.createEntry('episode', title, name, imdb_id, None, season, None, episode)
            playcountDB.updatePlaycount('episode', title, name, imdb_id, None, season, None, episode, 1)
            return True
    except Exception as exc:
        if strict:
            raise
        log_sync_warning('failed to apply watched state: %s' % exc)
    return False


def apply_to_unwatched(item, strict=False):
    title = item.get('title') or item.get('name') or ''
    name = item.get('name') or title
    if not title or not name:
        return False
    extra = item.get('extra') or {}
    mediatype = extra.get('mediatype') or ('episode' if item.get('season') is not None and item.get('episode') is not None else 'movie')
    imdb_id = extra.get('imdb_id') or ''
    season = _maybe_int(item.get('season'))
    episode = _maybe_int(item.get('episode'))
    try:
        if mediatype == 'movie' and imdb_id:
            playcountDB.createEntry('movie', title, name, imdb_id, None, None, None, None)
            playcountDB.updatePlaycount('movie', title, name, imdb_id, None, None, None, None, 0)
            return True
        if mediatype == 'tvshow':
            playcountDB.setTvshowStatus(title, name, imdb_id, extra.get('number_of_seasons'), 0)
            return True
        if mediatype == 'season' and season is not None:
            playcountDB.setSeasonStatus(title, name, season, extra.get('number_of_episodes'), 0)
            return True
        if season is not None and episode is not None:
            playcountDB.createEntry('episode', title, name, imdb_id, None, season, None, episode)
            playcountDB.updatePlaycount('episode', title, name, imdb_id, None, season, None, episode, 0)
            return True
    except Exception as exc:
        if strict:
            raise
        log_sync_warning('failed to apply unwatched state: %s' % exc)
    return False


def is_movie_watched(meta):
    wanted = _media_ids(meta)
    for item in completed_items():
        if _item_mediatype(item) != 'movie':
            continue
        ids = _media_ids(item.get('extra') or {})
        if not _compatible_ids(wanted, ids):
            continue
        if wanted.keys() & ids.keys():
            return True
        if _same_title_year(meta.get('title') or meta.get('originaltitle'), meta.get('year'), item):
            return True
    return False


def is_episode_watched(title, season, episode, meta=None):
    season = _maybe_int(season)
    episode = _maybe_int(episode)
    if season is None or episode is None:
        return False
    wanted = _media_ids(meta or {})
    for item in completed_items():
        if _item_mediatype(item) != 'episode':
            continue
        if _maybe_int(item.get('season')) != season or _maybe_int(item.get('episode')) != episode:
            continue
        ids = _media_ids(item.get('extra') or {})
        if not _compatible_ids(wanted, ids):
            continue
        if wanted.keys() & ids.keys():
            return True
        if _norm_title(item.get('title')) == _norm_title(title):
            return True
        if _norm_title(item.get('name')).startswith(_norm_title(title) + ' s%02d' % season):
            return True
    return False


def is_season_watched(title, season, number_of_episodes=None):
    season = _maybe_int(season)
    total = _maybe_int(number_of_episodes)
    if season is None or not total:
        return False
    for item in completed_items():
        if _item_mediatype(item) == 'season' and _maybe_int(item.get('season')) == season and _norm_title(item.get('title')) == _norm_title(title):
            return True
    watched = set()
    for item in completed_items():
        if _item_mediatype(item) != 'episode':
            continue
        if _maybe_int(item.get('season')) != season:
            continue
        if _norm_title(item.get('title')) != _norm_title(title):
            continue
        episode = _maybe_int(item.get('episode'))
        if episode:
            watched.add(episode)
    return len(watched) >= total


def completed_items():
    result = []
    for item in load_items():
        if _item_completed(item):
            result.append(item)
    return result


def _item_completed(item):
    if _is_unwatched_marker(item):
        return False
    if item.get('watch_state') == 'watched':
        return True
    try:
        position = int(float(item.get('position_seconds') or 0))
        duration = int(float(item.get('duration_seconds') or 0))
    except Exception:
        position = 0
        duration = 0
    if duration > 0 and position > 0:
        return watch_progress.is_completed_position(position, duration)
    return bool(item.get('completed') or float(item.get('watched_percent') or 0) >= 100.0)


def _item_mediatype(item):
    extra = item.get('extra') or {}
    mediatype = extra.get('mediatype')
    if mediatype != 'movie' and item.get('season') is not None and _maybe_int(item.get('episode')) is not None and _maybe_int(item.get('episode')) > 0:
        return 'episode'
    if mediatype in ('movie', 'episode', 'season', 'tvshow'):
        return mediatype
    if mediatype == 'movie':
        return 'movie'
    if item.get('season') is not None and item.get('episode') is not None:
        return 'episode'
    if item.get('season') is not None:
        return 'season'
    return mediatype or 'movie'


def _media_ids(meta):
    values = {'tmdb_id': meta.get('tmdb_id'),
              'imdb_id': meta.get('imdb_id') or meta.get('imdbnumber') or meta.get('imdb')}
    return {key: value for key, value in values.items() if value}


def _compatible_ids(left, right):
    return all(str(left[key]) == str(right[key]) for key in left.keys() & right.keys())


def _same_title_year(title, year, item):
    if _norm_title(title) != _norm_title(item.get('title')):
        return False
    item_year = str(item.get('year') or '')
    return not year or not item_year or str(year) == item_year


def _norm_title(value):
    return str(value or '').strip().lower()


def log_sync_warning(message):
    try:
        from resources.lib import log_utils
        log_utils.log('xVAULT sync: %s' % message, log_utils.LOGWARNING)
    except Exception:
        pass


def _bookmark_id(name, year):
    digest = hashlib.md5()
    for value in (name, year):
        for char in str(value):
            digest.update(char.encode('utf-8'))
    return digest.hexdigest()


def is_newer(candidate, current):
    # Reset and intentional later playback are explicit session transitions.
    if candidate.get('progress_reset') or current.get('progress_reset'):
        return (candidate.get('updated_at') or '') >= (current.get('updated_at') or '')

    if _is_unwatched_marker(candidate):
        return (candidate.get('updated_at') or '') >= (current.get('updated_at') or '')
    if _is_unwatched_marker(current) and not candidate.get('completed'):
        return candidate.get('provider') == 'xvault' and (candidate.get('updated_at') or '') >= (current.get('updated_at') or '')
    if current.get('completed') and not candidate.get('completed'):
        return False
    if candidate.get('completed') and not current.get('completed'):
        return True
    if candidate.get('completed') and current.get('completed'):
        if _is_playcount_import(candidate) and not _is_playcount_import(current):
            return False
        if _is_playcount_import(current) and not _is_playcount_import(candidate):
            return True
    c_time = candidate.get('updated_at') or ''
    old_time = current.get('updated_at') or ''
    if c_time != old_time:
        return c_time > old_time
    return int(candidate.get('position_seconds') or 0) >= int(current.get('position_seconds') or 0)


def _is_playcount_import(item):
    return item.get('provider') == 'xvault-playcount'


def _is_unwatched_marker(item):
    return item.get('watch_state') == 'unwatched'


def _manual_watch_item(meta, watched):
    title = meta.get('systitle') or meta.get('title') or meta.get('showtitle') or meta.get('name') or ''
    name = meta.get('sysname') or meta.get('name') or title
    season = _maybe_int(meta.get('season'))
    episode = _maybe_int(meta.get('episode'))
    mediatype = meta.get('mediatype')
    if not mediatype:
        if season is not None and episode is not None:
            mediatype = 'episode'
        elif season is not None:
            mediatype = 'season'
        else:
            mediatype = 'movie'
    if not title or not name:
        return None
    year = str(meta.get('year') or '0')
    key_meta = {
        'mediatype': mediatype,
        'title': title,
        'imdb_id': meta.get('imdb_id') or meta.get('imdb') or meta.get('imdbnumber'),
        'tmdb_id': meta.get('tmdb_id'),
        'season': season,
        'episode': episode,
    }
    return {
        'schema_version': 1,
        'item_key': item_key(key_meta, name, year),
        'title': title,
        'name': name,
        'year': year,
        'season': season,
        'episode': episode,
        'position_seconds': 0,
        'duration_seconds': 0,
        'watched_percent': 100.0 if watched else 0.0,
        'completed': bool(watched),
        'watch_state': 'watched' if watched else 'unwatched',
        'provider': 'xvault-manual',
        'updated_at': iso_now(),
        'extra': {
            'mediatype': mediatype,
            'imdb_id': key_meta.get('imdb_id') or '',
            'tmdb_id': key_meta.get('tmdb_id') or '',
            'number_of_seasons': meta.get('number_of_seasons') or '',
            'number_of_episodes': meta.get('number_of_episodes') or '',
        },
    }


def _maybe_int(value):
    try:
        return int(value)
    except Exception:
        return None


def iso_now():
    return time.strftime('%Y-%m-%dT%H:%M:%S%z')
