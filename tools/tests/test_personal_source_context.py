"""Resume must use the same provider/cache context as regular episode search."""
import ast
import json
import types
import unittest
from unittest.mock import Mock

from tools.tests.test_personal import PersonalTests, ROOT
from tools.tests.test_serienstream_episodes import SOURCE


class PersonalSourceContextTests(PersonalTests):
    def source_context(self, meta):
        tree = ast.parse((ROOT / 'resources/lib/sources.py').read_text(encoding='utf8'))
        cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'sources')
        method = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == 'get')
        scope = dict(json=json, py2_encode=lambda value: value,
                     playback_settings=types.SimpleNamespace(normalize_mode=lambda value, default: value))
        exec(compile(ast.Module(body=[method], type_ignores=[]), 'sources.py', 'exec'), scope)
        obj = types.SimpleNamespace()
        args = scope['get'](obj, {'sysmeta': json.dumps(meta)})
        return obj, args

    def test_resume_special_matches_search_and_reaches_serienstream(self):
        for season in (0, 1, 2):
            with self.subTest(season=season):
                meta = self.module.item_meta(dict(title='Stargate Universe', year='2009',
                    season=season, episode=1, extra={'meta': {'title': 'Stargate Universe',
                    'mediatype': 'tvshow', 'imdb_id': 'tt1286039'}}))
                self.assertEqual(meta['mediatype'], 'episode')
                resumed, args = self.source_context(meta)
                regular, search_args = self.source_context(dict(meta, mediatype='tvshow'))
                self.assertEqual(resumed.mediatype, regular.mediatype)
                self.assertEqual(args[:7], search_args[:7])
                self.assertEqual(json.loads(args[7])['mediatype'], 'episode')
                scraper = SOURCE()
                scraper.mediatype = resumed.mediatype
                # Abort at the first network request: reaching it proves S00
                # is no longer silently rejected before searching.
                request = Mock(side_effect=RuntimeError('fixture request'))
                scraper.run.__globals__['cRequestHandler'] = request
                try:
                    scraper.run(['Stargate Universe'], 2009, season, 1, 'tt1286039')
                    self.assertTrue(request.called)
                finally:
                    scraper.run.__globals__.pop('cRequestHandler', None)

    def test_movie_keeps_movie_context(self):
        obj, args = self.source_context({'title': 'Film', 'mediatype': 'movie'})
        self.assertEqual(obj.mediatype, 'movie')
        self.assertEqual(args[3:5], (0, 0))
