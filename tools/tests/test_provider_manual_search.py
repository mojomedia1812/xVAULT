"""An expanded provider search uses both languages without changing settings."""

import ast
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
from types import SimpleNamespace
import unittest
from urllib.parse import quote_plus

from resources.lib import provider_scope


ROOT = Path(__file__).resolve().parents[2]


def load_provider(name, settings):
    tree = ast.parse((ROOT / 'sites' / (name + '.py')).read_text(encoding='utf-8-sig'))
    provider = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'source')
    namespace = {
        'getSetting': settings.get,
        'provider_scope': provider_scope,
        're': re,
        'quote_plus': quote_plus,
        'SITE_NAME': name,
        'logger': SimpleNamespace(info=lambda *args: None, error=lambda *args: None),
    }
    exec(compile(ast.Module(body=[provider], type_ignores=[]), name + '.py', 'exec'), namespace)
    provider = namespace['source']
    return provider.__new__(provider)


class ManualProviderSearchTests(unittest.TestCase):
    def test_expanded_scope_isolation_and_exception_restore(self):
        settings = {'hosts.language': '1'}
        with ThreadPoolExecutor(max_workers=1) as pool, provider_scope.manual_search():
            self.assertEqual(provider_scope.search_language(settings.get), '0')
            self.assertEqual(pool.submit(provider_scope.search_language, settings.get).result(), '1')
            with self.assertRaises(RuntimeError), provider_scope.manual_search():
                raise RuntimeError('fixture exception')
            self.assertEqual(provider_scope.search_language(settings.get), '0')
        self.assertEqual(provider_scope.search_language(settings.get), '1')
        self.assertEqual(settings, {'hosts.language': '1'})

    def test_each_provider_expands_languages_only_for_manual_search(self):
        cases = (
            ('bsto', '_requested_language_codes', (), ['de'], ['de', 'en', 'des']),
            ('cineto', '_preferred_language_id', (), '2', '0'),
            ('kkiste', '_language_queries', (), ['2'], ['2', '3']),
            ('kinox', '_wantedLanguage', ('2',), False, True),
            ('kinokiste', '_languageQueries', (), ['4'], ['4', '3']),
            ('movie2k', '_language_queries', (), ['4'], ['4', '3']),
            ('movie4k', '_language_queries', (), [('2', 'de', 'Deutsch')],
             [('2', 'de', 'Deutsch'), ('3', 'en', 'Englisch')]),
            ('vixstream', '_stream_languages', (), [('de', 'Deutsch')],
             [('de', 'Deutsch'), ('en', 'Englisch')]),
        )
        settings = {'hosts.language': '1'}
        for provider, method, args, ordinary, expanded in cases:
            with self.subTest(provider=provider):
                query = getattr(load_provider(provider, settings), method)
                self.assertEqual(query(*args), ordinary)
                with provider_scope.manual_search():
                    self.assertEqual(query(*args), expanded)
                self.assertEqual(query(*args), ordinary)

    def test_kinokiste_finds_english_by_title_when_german_already_matched_by_id(self):
        provider = load_provider('kinokiste', {'hosts.language': '1'})
        provider.imdb_link = 'id/%s/%s'
        provider.search_link = 'title/%s/%s/%s/%s'
        provider.sources = []
        requests = []
        media_ids = []
        responses = {
            'id/4/tt000001': {'movies': [{'_id': 'de', 'title': 'Fixture', 'year': 2026}]},
            'id/3/tt000001': {'movies': []},
            'title/3/Fixture/2026/movies': {'movies': [{'_id': 'en', 'title': 'Fixture', 'year': 2026}]},
        }

        def request(url, **kwargs):
            requests.append(url)
            return responses.get(url)

        provider._request = request
        provider._getStreams = lambda match, episode, host_dict: media_ids.append(match[0])
        with provider_scope.manual_search():
            provider.run(['Fixture'], 2026, imdb='tt000001')
        self.assertEqual(requests, list(responses))
        self.assertEqual(media_ids, ['de', 'en'])


if __name__ == '__main__':
    unittest.main()
