"""Exercise metadata fallbacks using TMDb-style decoded JSON responses."""
import ast
import json
from pathlib import Path
import re
import unittest
from urllib.parse import quote_plus


class MetadataTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[2] / 'resources/lib/tmdb.py'
        tree = ast.parse(path.read_text(encoding='utf-8'))
        namespace = dict(getSetting=lambda key: '', json=json, quote_plus=quote_plus, re=re)
        definition = next(node for node in tree.body if isinstance(node, ast.ClassDef))
        exec(compile(ast.Module(body=[definition], type_ignores=[]), str(path), 'exec'), namespace)
        self.tmdb = namespace['cTMDB']()

    def test_retry_without_year_returns_matching_result_and_keeps_detail_request(self):
        for kind, method in [('movie', self.tmdb.search_movie_name), ('tv', self.tmdb.search_tvshow_name)]:
            calls = []

            def response(action, query=''):
                calls.append((action, query))
                if 'year=' in query:
                    return {'total_results': 0, 'results': []}
                if action.startswith('search/'):
                    return {'total_results': 1, 'results': [{'id': 42}]}
                return {'id': 42, 'overview': 'Details'}

            with self.subTest(kind=kind):
                self.tmdb._call = response
                self.assertEqual(method('Fixture', '1999', page=2, advanced='true')['overview'], 'Details')
                self.assertEqual([action for action, _ in calls], ['search/' + kind, 'search/' + kind, kind + '/42'])
                self.assertIn('page=2', calls[1][1])

    def test_optional_alternative_titles_with_empty_country_keep_media_metadata(self):
        self.tmdb._call = lambda *args: {}
        meta = self.tmdb._formatSuper({'id': 42, 'mediatype': 'tvshow', 'name': 'Fixture',
            'origin_country': [], 'alternative_titles': {'results': [{'iso_3166_1': 'DE', 'title': 'Alias'}]}}, '')
        self.assertEqual(meta['title'], 'Fixture')
        self.assertEqual(meta['aliases'], ['Alias'])
