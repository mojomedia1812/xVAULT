import io
import time
import types
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError, URLError

from tools.tests import test_personal


class RadarFailureTests(unittest.TestCase):
    def setUp(self):
        profile = test_personal.PersonalTests()
        profile.setUp()
        self.addCleanup(profile.doCleanups)
        self.personal = profile.module
        self.radar = test_personal.load('radar_probe_tested', 'resources/lib/radar_probe.py', {})

    def test_metadata_requests_retry_once_with_the_same_deadline(self):
        request = Mock(side_effect=[URLError('network unavailable'), '{"id": 123}'])
        handler = Mock(return_value=types.SimpleNamespace(request_bounded=request))
        modules = {
            'resources.lib.requestHandler': types.SimpleNamespace(cRequestHandler=handler),
            'resources.lib.tmdb': types.SimpleNamespace(cTMDB=lambda: types.SimpleNamespace(
                api_key='test', URL='https://metadata.invalid/')),
        }
        with patch.dict('sys.modules', modules), patch.object(self.personal.time, 'monotonic', side_effect=[2, 4, 5]):
            self.assertEqual(self.personal.fetch('tv/123', 6), {'id': 123})
        self.assertEqual([attempt.kwargs['budget'] for attempt in request.call_args_list], [3, 1])

    def test_metadata_rate_limit_waits_for_the_background_retry(self):
        error = HTTPError('https://metadata.invalid/', 429, 'rate limited', {}, io.BytesIO())
        self.addCleanup(error.close)
        request = Mock(side_effect=error)
        modules = {
            'resources.lib.requestHandler': types.SimpleNamespace(cRequestHandler=lambda *a, **k:
                types.SimpleNamespace(request_bounded=request)),
            'resources.lib.tmdb': types.SimpleNamespace(cTMDB=lambda: types.SimpleNamespace(
                api_key='test', URL='https://metadata.invalid/')),
        }
        with patch.dict('sys.modules', modules), self.assertRaises(HTTPError):
            self.personal.fetch('tv/123', time.monotonic() + 10)
        request.assert_called_once()

    def test_failed_probe_preserves_last_confirmed_sources_and_can_retry(self):
        episode = {'season_number': 1, 'episode_number': 2}
        self.personal.save_cache('123', {
            'episode': episode, 'source_checked': 960, 'source_status': '2 deutsche Quellen gemeldet',
        }, from_history=True, checked=900)
        snapshot = self.personal.cached()['123']
        # The catalogue worker may have written a failure after the probe began.
        self.personal.save_cache('123', {
            'episode': episode, 'source_checked': 960, 'source_status': '2 deutsche Quellen gemeldet',
            'error': 'URLError', 'retry_after': 1300,
        }, from_history=True, checked=900)
        with patch.object(self.personal.time, 'time', return_value=1000):
            self.assertTrue(self.personal.save_source_status('123', snapshot, self.radar.PROBE_UNAVAILABLE))
        value = self.personal.cached()['123']
        self.assertEqual(value['checked'], 900)
        self.assertEqual(value['error'], 'URLError')
        self.assertEqual(value['source_checked'], 960)
        self.assertEqual(value['source_status'], '2 deutsche Quellen gemeldet')
        self.assertFalse(self.personal._source_check_due(value, 1299))
        self.assertTrue(self.personal._source_check_due(value, 1300))
        with patch.object(self.personal.time, 'time', return_value=1300):
            self.assertTrue(self.personal.save_source_status('123', value, '1 deutsche Quellen gemeldet'))
        self.assertNotIn('source_retry_after', self.personal.cached()['123'])

    def test_probe_distinguishes_unavailable_services_from_an_empty_search(self):
        from contextlib import nullcontext

        fake = types.SimpleNamespace(
            sourceDict=[('serienstream', types.SimpleNamespace()), ('huhu', types.SimpleNamespace())],
            _getHostDict=lambda: [],
            _getSource=Mock(),
            _shutdownExecutor=lambda: None,
            _normalizeStreamLanguage=lambda item: item['language'],
        )
        modules = {
            'resources.lib.sources': types.SimpleNamespace(sources=lambda: fake),
            'resources.lib.requestHandler': types.SimpleNamespace(bounded_requests=lambda _deadline: nullcontext()),
        }
        responses = {
            'serienstream': ([], False, None),
            'huhu': ([], True, ('timeout', 30)),
        }
        fake._getSource.side_effect = lambda titles, year, season, episode, imdb, name, *_: responses[name]
        with patch.dict('sys.modules', modules):
            self.assertEqual(self.radar.probe({'title': 'Serie'}, budget=1), self.radar.PROBE_UNAVAILABLE)
            responses['serienstream'] = ([{'language': 'de'}], False, None)
            self.assertEqual(self.radar.probe({'title': 'Serie'}, budget=1), '1 deutsche Quellen gemeldet')
            responses['serienstream'] = ([], False, None)
            responses['huhu'] = ([], False, None)
            self.assertIn('keine deutschen Quellen', self.radar.probe({'title': 'Serie'}, budget=1))


if __name__ == '__main__':
    unittest.main()
