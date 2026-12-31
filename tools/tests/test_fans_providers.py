"""Provider request and error handling for the FilmFans and SerienFans catalogs."""

import importlib.util
from email.message import Message
from html import unescape
import json
from pathlib import Path
import re
import sys
import types
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import quote_plus, urljoin

from resources.lib.fans_requests import FansTemporarilyUnavailable


ROOT = Path(__file__).resolve().parents[2]
HOSTER = 'https://fixture-hoster.invalid/upload'


class FixtureRequests:
    def __init__(self):
        self.responses = {}
        self.calls = []

    def deny(self, url, challenge=False):
        headers = Message()
        headers['Server'] = 'cloudflare'
        if challenge:
            headers['CF-Mitigated'] = 'challenge'
        self.responses[url] = HTTPError(url, 403, 'Forbidden', headers, None)

    def __call__(self, url, **options):
        def bounded(**limits):
            if not options.get('ssl_verify'):
                raise AssertionError('The provider request must verify TLS')
            self.calls.append((url, limits))
            response = self.responses[url]
            if isinstance(response, HTTPError):
                response.close()
                raise response
            return response

        def read_hoster():
            if url != HOSTER:
                raise AssertionError('The provider request must use a bounded read')
            return ''

        return types.SimpleNamespace(addHeaderEntry=lambda *args: None,
                                     request_bounded=bounded, request=read_hoster,
                                     getRealUrl=lambda: url, getResponseHeader=Message)


def load_provider(name, requests):
    control = types.SimpleNamespace(getSetting=lambda key, default: default,
                                    quote_plus=quote_plus, urljoin=urljoin)
    utils = types.SimpleNamespace(isBlockedHoster=lambda url, **_: (False, 'Fixture hoster', url, 100))
    scrapers = types.ModuleType('scrapers')
    scrapers.modules = types.ModuleType('scrapers.modules')
    scrapers.modules.cleantitle = types.SimpleNamespace(
        get=lambda title: re.sub(r'[^a-z0-9]', '', unescape(title).casefold()))
    scrapers.modules.source_utils = types.SimpleNamespace(check_url=lambda _: '1080p')
    stubs = {'resources.lib.control': control, 'resources.lib.utils': utils,
             'resources.lib.requestHandler': types.SimpleNamespace(cRequestHandler=requests),
             'scrapers': scrapers, 'scrapers.modules': scrapers.modules}
    spec = importlib.util.spec_from_file_location('fixture_' + name, ROOT / 'sites' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, stubs):
        spec.loader.exec_module(module)
    return module.source()


class FansProviderTests(unittest.TestCase):
    def test_denied_index_is_a_provider_failure_and_is_only_requested_once(self):
        for name, season in (('filmfans', 0), ('serienfans', 2)):
            with self.subTest(provider=name):
                requests = FixtureRequests()
                provider = load_provider(name, requests)
                index = provider.base_link + '/index/q'
                requests.deny(index)
                with self.assertRaises(FansTemporarilyUnavailable) as failure:
                    provider.run(['QA Film', 'QA Original'], 2026, season, 3)
                self.assertEqual(failure.exception.xvault_provider_reason, 'access')
                self.assertGreater(failure.exception.xvault_provider_ttl, 0)
                self.assertEqual(requests.calls, [(index, {'timeout': 4, 'budget': 6, 'limit': 2 * 1024 * 1024})])

    def test_filmfans_still_reads_a_release_and_deduplicates_index_letters(self):
        requests = FixtureRequests()
        provider = load_provider('filmfans', requests)
        base = provider.base_link
        index = base + '/index/q'
        requests.responses.update({
            index: '<a href="/qa-film">QA Film (2026)</a>',
            base + '/qa-film': '<a href="/qa-film/release">QA.Film.2026.German.1080p</a>',
            base + '/qa-film/release': "<script>initMovie('fixture');</script>",
            base + '/api/v1/fixture?rls=QA.Film.2026.German.1080p':
                json.dumps({'html': f'<a href="{HOSTER}">Fixture</a>'}),
        })
        results = provider.run(['QA Film', 'QA Original'], 2026)
        self.assertEqual([(row['url'], row['language']) for row in results], [(HOSTER, 'de')])
        self.assertEqual(sum(url == index for url, _ in requests.calls), 1)

    def test_explicit_browser_challenge_is_distinct_from_generic_http_denial(self):
        requests = FixtureRequests()
        provider = load_provider('serienfans', requests)
        requests.deny(provider.base_link + '/index/q', challenge=True)
        with self.assertRaises(FansTemporarilyUnavailable) as failure:
            provider.run(['QA Serie'], 2026, 2, 3)
        self.assertEqual(failure.exception.xvault_provider_reason, 'cloudflare')

    def test_serienfans_still_reads_the_requested_episode_and_deduplicates_index_letters(self):
        requests = FixtureRequests()
        provider = load_provider('serienfans', requests)
        base = provider.base_link
        index = base + '/index/q'
        requests.responses.update({
            index: '<a href="/qa-serie">QA Serie</a>',
            base + '/qa-serie': "<script>initSeason('fixture');</script>",
            base + '/api/v1/fixture/season/2?lang=ALL': json.dumps({
                'html': f'<div>QA.Serie.S02E03.German.1080p <a href="{HOSTER}">Fixture</a></div>'
                        '<div>QA.Serie.S02E04.English.1080p <a href="https://wrong.invalid/file">Wrong</a></div>',
            }),
        })
        results = provider.run(['QA Serie', 'QA Original'], 2026, 2, 3)
        self.assertEqual([(row['url'], row['language']) for row in results], [(HOSTER, 'de')])
        self.assertEqual(sum(url == index for url, _ in requests.calls), 1)

    def test_late_access_failure_keeps_an_already_found_result(self):
        for name, season, find, read in (
            ('filmfans', 0, '_find_movie_pages', '_read_movie_page'),
            ('serienfans', 2, '_find_series_pages', '_read_season'),
        ):
            with self.subTest(provider=name):
                requests = FixtureRequests()
                provider = load_provider(name, requests)
                blocked = provider.base_link + '/blocked'
                requests.deny(blocked)
                row = {'source': 'Fixture hoster', 'url': HOSTER}

                def read_page(url, *_):
                    if url == blocked:
                        provider._request(url)
                    else:
                        provider.sources.append(row)

                with patch.object(provider, find, return_value=[provider.base_link + '/ok', blocked]), \
                        patch.object(provider, read, side_effect=read_page):
                    self.assertEqual(provider.run(['QA Show'], 2026, season, 3), [row])
                self.assertTrue(provider.search_incomplete)

    def test_a_forbidden_release_does_not_hide_the_next_release(self):
        requests = FixtureRequests()
        provider = load_provider('filmfans', requests)
        base = provider.base_link
        requests.responses.update({
            base + '/index/q': '<a href="/qa-film">QA Film (2026)</a>',
            base + '/qa-film': '<a href="/qa-film/a">QA.Film.German.1080p</a>'
                                '<a href="/qa-film/b">QA.Film.English.1080p</a>',
            base + '/qa-film/b': "<script>initMovie('fixture');</script>",
            base + '/api/v1/fixture?rls=QA.Film.English.1080p': json.dumps({'html': f'<a href="{HOSTER}">Fixture</a>'}),
        })
        requests.deny(base + '/qa-film/a')
        self.assertEqual([row['url'] for row in provider.run(['QA Film'], 2026)], [HOSTER])
        self.assertTrue(provider.search_incomplete)

    def test_browser_challenge_on_detail_stops_calling_that_provider(self):
        requests = FixtureRequests()
        provider = load_provider('serienfans', requests)
        base = provider.base_link
        requests.responses[base + '/index/q'] = '<a href="/a">QA Serie</a><a href="/b">QA Serie</a>'
        requests.deny(base + '/a', challenge=True)
        with self.assertRaises(FansTemporarilyUnavailable) as failure:
            provider.run(['QA Serie'], 2026, 2, 3)
        self.assertEqual(failure.exception.xvault_provider_reason, 'cloudflare')
        self.assertEqual([url for url, _ in requests.calls], [base + '/index/q', base + '/a'])


if __name__ == '__main__':
    unittest.main()
