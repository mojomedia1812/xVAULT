"""Translations must belong to the requested episode; failures never relax identity."""
from contextlib import contextmanager
import copy
import sys
import types
import unittest
from unittest.mock import patch

from resources.lib.episode_identity import episode_titles


class EpisodeIdentityTests(unittest.TestCase):
    def test_identity_validation_cache_and_ambiguous_show(self):
        props, calls = {}, []
        data = dict(season_number=1, episode_number=4, name='First Date',
                    translations={'translations': [{'data': {'name': 'Das erste Date'}}]})
        find = [{'id': 309974}]
        def request(action, query):
            calls.append(action)
            return {'tv_results': find} if action.startswith('find/') else copy.deepcopy(data)
        @contextmanager
        def budget(deadline):
            yield
        modules = {
            'resources.lib.control': types.SimpleNamespace(window=types.SimpleNamespace(
                getProperty=lambda k: props.get(k, ''), setProperty=props.__setitem__)),
            'resources.lib.requestHandler': types.SimpleNamespace(bounded_requests=budget),
            'resources.lib.tmdb': types.SimpleNamespace(cTMDB=lambda **kw: types.SimpleNamespace(api_key='fixture', _call=request))}
        with patch.dict(sys.modules, modules):
            expected = ['Das erste Date', 'First Date']
            self.assertEqual(episode_titles(309974, 1, 4), expected)
            self.assertEqual(episode_titles(309974, 1, 4), expected)
            self.assertEqual(len(calls), 1)
            props.clear()
            self.assertEqual(episode_titles(None, 1, 4, 'tt39304754'), expected)
            self.assertEqual(len(calls), 3)
            props.clear()
            data['episode_number'] = 3
            self.assertEqual(episode_titles(309974, 1, 4), [])
            props.clear()
            find.append({'id': 999})
            self.assertEqual(episode_titles(None, 1, 4, 'tt39304754'), [])
            self.assertEqual(episode_titles(None, 1, 4, 'invalid'), [])
            self.assertEqual(episode_titles(309974, 1, 0), [])


if __name__ == '__main__':
    unittest.main()
