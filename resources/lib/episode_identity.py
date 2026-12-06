"""Bounded, cached title translations for one explicitly identified episode."""
import json
import re
import time


def episode_titles(tmdb_id, season, episode, imdb=None):
    try:
        from resources.lib import control
        from resources.lib.requestHandler import bounded_requests
        from resources.lib.tmdb import cTMDB
        season, episode = int(season), int(episode)
        show_id = str(tmdb_id or '')
        imdb = str(imdb or '')
        if season < 0 or episode < 1:
            return []
        if not show_id.isdigit() and not re.fullmatch(r'tt\d+', imdb):
            return []
        key = '%s:%s:%s' % (show_id if show_id.isdigit() else imdb, season, episode)
        prop = 'xvault.episode.title-translations.v1'
        try:
            cache = json.loads(control.window.getProperty(prop) or '{}')
            if not isinstance(cache, dict):
                cache = {}
        except (ValueError, TypeError):
            cache = {}
        now = time.time()
        cached = cache.get(key, {})
        if cached.get('expires', 0) > now:
            return cached.get('titles', [])
        client = cTMDB(lang='en')
        if not client.api_key:
            return []
        titles = []
        with bounded_requests(time.monotonic() + 4):
            if not show_id.isdigit():
                found = client._call('find/' + imdb, 'external_source=imdb_id').get('tv_results') or []
                if len(found) != 1:
                    return []
                show_id = str(found[0].get('id') or '')
                if not show_id.isdigit():
                    return []
            data = client._call('tv/%s/season/%d/episode/%d' % (show_id, season, episode),
                                'append_to_response=translations')
            if (data.get('season_number'), data.get('episode_number')) == (season, episode):
                titles = [data.get('name')]
                for translation in (data.get('translations') or {}).get('translations') or []:
                    titles.append((translation.get('data') or {}).get('name'))
                titles = sorted({t.strip() for t in titles if isinstance(t, str) and t.strip()})
        cache = {k: v for k, v in cache.items() if isinstance(v, dict) and v.get('expires', 0) > now}
        if len(cache) >= 100:
            cache.pop(min(cache, key=lambda k: cache[k].get('expires', 0)))
        cache[key] = {'expires': now + (21600 if titles else 300), 'titles': titles}
        control.window.setProperty(prop, json.dumps(cache))
        return titles
    except Exception:
        # A failed identity lookup never relaxes the scraper's existing checks.
        return []
