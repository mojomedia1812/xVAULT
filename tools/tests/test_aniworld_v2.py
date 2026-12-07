"""AniWorld V2 search, episode identity, language and fresh hoster references."""
import ast
import datetime
import html
import json
from pathlib import Path
import re
import types
import unittest
from unittest.mock import Mock, patch
from urllib.parse import urlparse, urljoin, urlencode, parse_qs

from tools.tests.test_serienstream_episodes import load_scraper

ROOT = Path(__file__).resolve().parents[2]


def load_aniworld():
    definitions = ast.parse((ROOT / 'sites/aniworld.py').read_text(encoding='utf8'))
    definitions.body = [n for n in definitions.body if isinstance(n, (ast.ClassDef, ast.FunctionDef))]
    clean = load_scraper().__init__.__globals__['cleantitle']
    scope = dict(re=re, datetime=datetime, json=json, urlparse=urlparse, urljoin=urljoin,
                 urlencode=urlencode, parse_qs=parse_qs, html_unescape=html.unescape,
                 SITE_IDENTIFIER='aniworld', SITE_DOMAIN='aniworld.to', log_utils=False,
                 getSetting=lambda key, default='': default, cleantitle=clean,
                 provider_logins=types.SimpleNamespace(get_credentials=lambda _: ('', '')),
                 dom_parser=types.SimpleNamespace(parse_dom=lambda *a, **k: []))
    exec(compile(definitions, 'aniworld.py', 'exec'), scope)
    return scope['source']


SOURCE = load_aniworld()
EPISODE = 'https://aniworld.to/anime/fixture/staffel-2/episode-3'


def episode_page(season=2, episode=3):
    return ('<title>Fixture S%02dE%02d | AniWorld</title>'
            '<h1><span class="episode-title__context">Fixture · Staffel %d · Episode %d</span>'
            '<span class="episode-title__main">Die Prüfung &amp; der Test</span></h1>' %
            (season, episode, season, episode)) + ''.join(
        '<button data-link-id="%s" data-play-url="/r?t=%s" data-provider-name="%s" data-language-id="%s"></button>' %
        row for row in [('de', 'fresh-de', 'VOE', '1'), ('desub', 'fresh-desub', 'Doodstream', '3'),
                        ('ensub', 'fresh-ensub', 'VOE', '2'), ('unknown', 'bad', 'Anbieter', '1')])


class AniWorldTests(unittest.TestCase):
    def test_search_reads_shows_only_and_does_not_duplicate_path(self):
        scraper = SOURCE()
        payload = dict(shows=[dict(name='Fixture &amp; Test', url='/anime/fixture'),
                              dict(name='External', url='https://other.invalid/anime/wrong'),
                              dict(name='Episode', url='/anime/fixture/staffel-1/episode-1')],
                       episodes=[dict(name='Wrong', url='/anime/other')], people=[], genres=[])
        self.assertEqual(scraper._parse_search_results(json.dumps(payload)),
                         [('/anime/fixture', 'Fixture & Test')])
        for value in ('fixture', '/anime/stream/fixture', '/anime/fixture', 'https://aniworld.to/anime/fixture'):
            self.assertEqual(scraper._series_path(value), '/anime/fixture')
        self.assertEqual(scraper._parse_search_results('[{"link":"fixture","name":"Old"}]'),
                         [('/anime/fixture', 'Old')])
        for value in ('{}', 'null', '[]', '<html>error</html>'):
            self.assertEqual(scraper._parse_search_results(value), [])

    def test_search_endpoint_and_unicode_query_use_uncached_requests(self):
        requests = []

        class Request:
            def __init__(self, url, **kwargs):
                requests.append((url, kwargs))

            def addHeaderEntry(self, *args):
                pass

            def request(self):
                return '{"shows":[{"url":"/anime/fixture","name":"Fixture"}]}'

        scope = SOURCE.__init__.__globals__
        old = scope.get('cRequestHandler')
        scope['cRequestHandler'] = Request
        try:
            self.assertEqual(SOURCE()._search_title('Ä Ö & 東京'), [('/anime/fixture', 'Fixture')])
            url, kwargs = requests[0]
            self.assertEqual(urlparse(url).path, '/api/search/suggest')
            self.assertEqual(parse_qs(urlparse(url).query)['term'], ['Ä Ö & 東京'])
            self.assertFalse(kwargs['caching'])
        finally:
            scope['cRequestHandler'] = old

    def test_hoster_and_language_selection_stays_exact(self):
        scraper = SOURCE()
        scraper._request_page = Mock(return_value=episode_page())
        rows = scraper.run2('/anime/stream/fixture', 2026, 2, 3)
        self.assertEqual([(r['source'], r['language'], r['info']) for r in rows],
                         [('VOE', 'de', 'Deutsch'), ('Doodstream', 'unknown', 'Ger-Sub'),
                          ('VOE', 'unknown', 'Eng-Sub')])
        self.assertTrue(all(r['url'].startswith(EPISODE + '#xvault-link=') for r in rows))
        self.assertEqual([r['subtitle_language'] for r in rows], ['', 'de', 'en'])
        self.assertEqual(scraper._extract_episode_title(episode_page()), 'Die Prüfung & der Test')
        self.assertEqual(scraper._request_page.call_args.args[0], EPISODE)
        self.assertEqual(scraper._episode_numbers(episode_page()), (2, 3))

    def test_wrong_episode_and_missing_identity_do_not_generate_sources(self):
        for page in (episode_page(1, 3), episode_page(2, 4), '<h2>Kommentare</h2>'):
            scraper = SOURCE()
            scraper._request_page = Mock(return_value=page)
            self.assertEqual(scraper.run2('/anime/fixture', 2026, 2, 3), [])

    def test_original_title_is_retained_and_unmatched_episode_fails_closed(self):
        scraper = SOURCE()
        page = episode_page() + '<span class="episode-title__alt">Original title [Episode 003]</span>'
        title = scraper._extract_episode_title(page)
        self.assertIn('(Original title)', title)
        self.assertTrue(scraper._episode_titles_match('Original title', title))
        scraper.episode_title = 'Completely different requested name'
        scraper._request_page = Mock(return_value=page)
        scraper._find_matching_episode_page = Mock(return_value=None)
        self.assertEqual(scraper.run2('/anime/fixture', 2026, 2, 3), [])

    def test_translated_title_requires_matching_numbers_and_verified_metadata(self):
        page = episode_page(1, 4).replace('Die Prüfung &amp; der Test', 'First Date')
        for titles, expected in [(['Das erste Date', 'First Date'], True),
                                 (['Different episode', 'First Date'], False), ([], False)]:
            scraper = SOURCE()
            scraper.episode_title = 'Das erste Date'
            scraper._request_page = Mock(return_value=page)
            scraper._find_matching_episode_page = Mock(return_value=None)
            with patch('resources.lib.episode_identity.episode_titles', return_value=titles):
                rows = scraper.run2('/anime/fixture', 2026, 1, 4, imdb='tt39304754')
            self.assertEqual(bool(rows), expected)
            self.assertEqual(scraper._find_matching_episode_page.called, not expected)
        scraper = SOURCE()
        scraper.episode_title = 'Das erste Date'
        with patch('resources.lib.episode_identity.episode_titles', return_value=['Das erste Date','First Date']) as lookup:
            self.assertTrue(scraper._should_find_matching_episode(page, 2, 4, 'tt39304754'))
            lookup.assert_not_called()

    def test_alternate_scan_is_bounded_and_upload_date_alone_is_not_identity(self):
        scraper = SOURCE()
        scraper._available_seasons = lambda *a: [2]
        scraper._request_page = Mock(return_value=episode_page())
        scraper._parse_episode_links = lambda *a: ['/anime/fixture/staffel-2/episode-%d' % i for i in range(1, 101)]
        self.assertIsNone(scraper._find_matching_episode_page('/anime/fixture', 2, 3, 'Unmatched title', '2026-01-01'))
        self.assertTrue(scraper.search_incomplete)
        self.assertLessEqual(scraper._request_page.call_count, 25)
        self.assertIsNone(scraper._find_matching_episode_page('/anime/fixture', 2, 3, None, '2026-01-01'))

    def test_cached_reference_refreshes_exact_hoster_and_language(self):
        scraper = SOURCE()
        scraper._request_page = Mock(return_value=episode_page())
        ref = scraper._stable_source_url(EPISODE, 'de', 'VOE', '1')
        self.assertEqual(scraper._refresh_source_url(ref), 'https://aniworld.to/r?t=fresh-de')
        scraper._request_page.assert_called_with(EPISODE, fresh=True)
        for bad in (ref.replace('xvault-link=de', 'xvault-link=removed'),
                    ref.replace('language=1', 'language=2'), ref.replace('hoster=VOE', 'hoster=Doodstream'),
                    ref.replace('aniworld.to', 'other.invalid')):
            self.assertIsNone(scraper._refresh_source_url(bad))
        scraper._request_page.return_value = episode_page(1, 3)
        self.assertIsNone(scraper._refresh_source_url(ref))

    def test_legacy_markup_and_redirect_paths_remain_recognized(self):
        tag = '<li data-link-id="42" data-link-target="/redirect/42" data-lang-key="1"><h4>VOE</h4></li>'
        scraper = SOURCE()
        self.assertEqual(scraper._parse_stream_link_buttons(tag), [tag])
        self.assertEqual(scraper._hoster_from_link(tag), 'VOE')
        self.assertTrue(scraper._is_internal_redirect_url('https://aniworld.to/redirect/42'))
        self.assertTrue(scraper._is_internal_redirect_url('https://aniworld.to/r?t=abc'))
        self.assertFalse(scraper._is_internal_redirect_url('https://voe.sx/r?t=abc'))

    def test_resolver_never_returns_internal_page_or_unresolved_token(self):
        scraper = SOURCE()
        scraper._resolve_http_redirect = Mock(return_value=None)
        scraper._request_page = Mock(return_value=episode_page())
        # A failed request must not leak the internal URL to the player.
        scope = SOURCE.__init__.__globals__
        old = scope.get('cRequestHandler')
        scope['cRequestHandler'] = Mock(side_effect=OSError('offline'))
        try:
            self.assertIsNone(scraper.resolve('https://aniworld.to/r?t=expired'))
            self.assertIsNone(scraper.resolve(EPISODE))
        finally:
            scope['cRequestHandler'] = old
        scraper._resolve_http_redirect.return_value = 'https://voe.sx/selected'
        ref = scraper._stable_source_url(EPISODE, 'de', 'VOE', '1')
        self.assertEqual(scraper.resolve(ref), 'https://voe.sx/selected')


if __name__ == '__main__':
    unittest.main()
