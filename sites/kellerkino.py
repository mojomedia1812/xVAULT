"""KellerKino catalog and public player metadata."""

import json
import re
import time
from html import unescape
from urllib.parse import urlencode, urljoin, urlsplit

from resources.lib import movie_identity
from resources.lib.control import getSetting
from resources.lib.requestHandler import cRequestHandler
from scrapers.modules import dom_parser


SITE_IDENTIFIER = 'kellerkino'
SITE_DOMAIN = 'kellerkino.to'
SITE_NAME = 'KellerKino'

_DOMAINS = {SITE_DOMAIN, 'www.' + SITE_DOMAIN}
_HOSTERS = {
    'voe': ('VOE', 'https://voe.sx/e/'),
    'dood': ('DoodStream', 'https://myvidplay.com/e/'),
    'veev': ('Veev', 'https://veev.to/e/'),
}
_LANGUAGES = {'german': 'de', 'de': 'de', 'english': 'en', 'en': 'en', 'multi': 'multi'}
_DETAIL_PATH = re.compile(r'^/(filme|serien)/(\d+)-[^/]+\.html$')
_EMBED_ID = re.compile(r'[a-z0-9_-]{3,120}', re.I | re.ASCII)
_SCHEMA_TITLE = re.compile(r'^\s*\{\s*(?:"@context"\s*:\s*"[^"]*"\s*,\s*)?'
                           r'"@type"\s*:\s*"(?:Movie|TVSeries)"\s*,\s*"name"\s*:\s*("(?:[^"\\]|\\.)*")')
_IMDB_REFERENCE = re.compile(r'"sameAs"\s*:\s*\[\s*"https://(?:www\.)?imdb\.com/title/(tt\d{5,12})/?"'
                             r'\s*\]\s*\}\s*$', re.I)


class source:
    def __init__(self):
        configured = getSetting('provider.kellerkino.domain', SITE_DOMAIN).strip().lower()
        self.domain = configured if configured in _DOMAINS else SITE_DOMAIN
        self.base_link = 'https://' + self.domain
        self.priority = 5
        self.language = ['de', 'en']

    def run(self, titles, year, season=0, episode=0, imdb='', hostDict=None):
        try:
            season, episode = int(season or 0), int(episode or 0)
        except (ValueError, TypeError):
            return []
        mediatype = getattr(self, 'mediatype', None)
        series = mediatype in ('tvshow', 'tv', 'episode', 'season') or episode > 0
        if season < 0 or episode < 0 or (series and (not episode or mediatype == 'movie')):
            return []
        if not series and season:
            return []

        aliases = {}
        for title in titles:
            key = movie_identity.title_key(title)
            if key:
                aliases.setdefault(key, title)
        self._deadline = time.monotonic() + 12
        checked = set()
        collection = 'serien' if series else 'filme'
        for title in list(aliases.values())[:3]:
            query = urlencode({'do': 'search', 'subaction': 'search', 'story': title})
            page = self._request(self.base_link + '/?' + query)
            for url, post_id in self._candidates(page, aliases, collection):
                if url in checked:
                    continue
                if len(checked) >= 4:
                    return []
                checked.add(url)
                details = self._request(url)
                identity = self._identity(details)
                if movie_identity.title_key(identity['title']) not in aliases and not identity['imdb']:
                    continue
                status = movie_identity.classify(titles, year, imdb, identity)
                if status == 'conflict' or (series and status != 'verified'):
                    continue
                player = dom_parser.parse_dom(details, 'div', attrs={'id': 'streams'}, req='data-news-id')
                if not player or player[0].attrs['data-news-id'] != post_id:
                    continue
                query = urlencode({'mod': 'video_manager', 'action': 'player', 'post_id': post_id})
                raw = self._request(self.base_link + '/engine/ajax/controller.php?' + query,
                                    accept='application/json', referer=url)
                rows = self._streams(json.loads(raw), series, season, episode)
                if rows:
                    return rows if series else movie_identity.annotate(rows, titles, year, imdb, identity)
        return []

    def _candidates(self, page, aliases, collection):
        cards = dom_parser.parse_dom(page, 'a', attrs={'class': 'movie-thumb'}, req='href')
        for card in cards:
            images = dom_parser.parse_dom(card.content, 'img', req='alt')
            if not images or movie_identity.title_key(images[0].attrs['alt']) not in aliases:
                continue
            url = urlsplit(urljoin(self.base_link, unescape(card.attrs['href'])))
            match = _DETAIL_PATH.fullmatch(url.path)
            if url.scheme == 'https' and url.netloc in _DOMAINS and match and match[1] == collection:
                yield self.base_link + url.path, match[2]

    @staticmethod
    def _identity(page):
        identity = movie_identity.from_html(page)
        # KellerKino's JSON-LD datePublished is the catalog posting date.
        years = dom_parser.parse_dom(page, 'div', attrs={'class': 'info-row-jahr'})
        links = dom_parser.parse_dom(years[:1], 'a')
        identity['year'] = movie_identity.year_value(movie_identity.text(links[0].content)) if links else ''
        if not identity['imdb']:
            # Some TVSeries JSON-LD is malformed. Read only the primary item's trailing sameAs field.
            scripts = dom_parser.parse_dom(page, 'script', attrs={'type': 'application/ld+json'})
            ids = set()
            for script in scripts:
                title = _SCHEMA_TITLE.match(script.content)
                reference = _IMDB_REFERENCE.search(script.content)
                if not title or not reference:
                    continue
                try:
                    if movie_identity.title_key(json.loads(title[1])) == movie_identity.title_key(identity['title']):
                        ids.add(reference[1].lower())
                except ValueError:
                    continue
            if len(ids) == 1:
                identity['imdb'] = ids.pop()
        return identity

    @staticmethod
    def _streams(payload, series, season, episode):
        if not isinstance(payload, dict) or payload.get('ok') is False:
            return []
        if payload.get('kind') != ('serial' if series else 'movie'):
            return []
        entries = payload.get('sources')
        if not isinstance(entries, list):
            return []

        results, seen = [], set()
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            if (str(entry.get('season')), str(entry.get('episode'))) != (str(season), str(episode)):
                continue
            platform = str(entry.get('platform') or '').lower()
            hoster = _HOSTERS.get(platform)
            identifier = entry.get('primary_id')
            if not hoster or not isinstance(identifier, str) or not _EMBED_ID.fullmatch(identifier):
                continue
            name, prefix = hoster
            url = prefix + identifier
            language = _LANGUAGES.get(str(entry.get('language') or '').lower(), 'unknown')
            if (url, language) in seen:
                continue
            seen.add((url, language))
            results.append({'source': name, 'url': url, 'language': language,
                            'quality': str(entry.get('quality') or ''), 'direct': False,
                            'prioHoster': 999 if platform == 'dood' else 0})
        return results

    def _request(self, url, accept='text/html', referer=None):
        remaining = self._deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError('KellerKino: Suchzeitlimit erreicht')
        request = cRequestHandler(url, caching=False, ssl_verify=True, preserve_url=True, follow_redirects=False)
        request.addHeaderEntry('Accept', accept)
        request.addHeaderEntry('Referer', referer or self.base_link + '/')
        limit = 512 * 1024 if accept == 'application/json' else 1536 * 1024
        return request.request_bounded(timeout=4, budget=remaining, limit=limit)

    def resolve(self, url):
        if not isinstance(url, str):
            return None
        for _, prefix in _HOSTERS.values():
            if url.startswith(prefix) and _EMBED_ID.fullmatch(url[len(prefix):]):
                return url
        return None
