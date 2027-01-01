"""Open xVAULT's manual source selection from a TMDb Helper home widget."""

import re
import sys
from urllib.parse import parse_qsl, urlencode, urlsplit


def _pick_tmdb_id(*values):
    for value in values:
        candidate = str(value or '')
        if re.fullmatch(r'[1-9][0-9]*', candidate):
            return candidate
    return ''


def widget_params(item):
    path = urlsplit(item.getPath())
    if path.scheme != 'plugin' or path.netloc != 'plugin.video.themoviedb.helper':
        return None

    tag = item.getVideoInfoTag()
    media_type = tag.getMediaType()
    query = dict(parse_qsl(path.query))
    params = {'action': 'manualTMDbHelper', 'tmdbhelper': '1', 'mediatype': media_type}

    if media_type == 'movie':
        params.update(
            title=tag.getTitle(),
            originaltitle=tag.getOriginalTitle(),
            year=tag.getYear(),
            tmdb_id=_pick_tmdb_id(query.get('tmdb_id'), tag.getUniqueID('tmdb')),
            imdb_id=tag.getUniqueID('imdb'),
            premiered=tag.getPremieredAsW3C(),
            poster=item.getArt('poster'),
        )
    elif media_type == 'episode':
        try:
            season = int(query.get('season', tag.getSeason()))
            episode = int(query.get('episode', tag.getEpisode()))
        except (ValueError, TypeError):
            return None
        if season < 0 or episode < 1:
            return None

        # A TMDb Helper episode URL points to the series. The episode's own
        # TMDb and IMDb IDs cannot be used to look up that series.
        params.update(
            title=tag.getTVShowTitle(),
            originaltitle=item.getProperty('tvshow.originaltitle'),
            year=item.getProperty('tvshow.year'),
            tmdb_id=_pick_tmdb_id(
                query.get('tmdb_id'), tag.getUniqueID('tvshow.tmdb'), item.getProperty('tvshow.tmdb_id'),
            ),
            imdb_id=tag.getUniqueID('tvshow.imdb') or item.getProperty('tvshow.imdb_id'),
            season=season,
            episode=episode,
            premiered=item.getProperty('tvshow.premiered'),
            episode_title=tag.getTitle(),
            episode_premiered=tag.getPremieredAsW3C() or tag.getFirstAiredAsW3C(),
            poster=item.getArt('tvshow.poster') or item.getArt('poster'),
        )
    else:
        return None

    if not params['title'] or not params['tmdb_id']:
        return None
    return {name: value for name, value in params.items() if value not in (None, '')}


if __name__ == '__main__':
    import xbmc
    import xbmcgui

    item = getattr(sys, 'listitem', None)
    params = widget_params(item) if item else None
    if params:
        xbmc.executebuiltin('RunPlugin(plugin://plugin.video.xvault/?%s)' % urlencode(params))
    else:
        xbmcgui.Dialog().notification('xVAULT', 'Film oder Folge konnte nicht eindeutig zugeordnet werden.')
