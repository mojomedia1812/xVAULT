import importlib.util
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[2]
DUPLICATE = {
    'watched_at': '2026-12-29T18:39:10.000Z',
    'expires_at': '2026-12-29T18:49:10.000Z',
}
EPISODE = {'systitle': 'Support test', 'tmdb': '123', 'season': 2, 'episode': 6}


class TraktScrobbleTests(unittest.TestCase):
    def setUp(self):
        library = ModuleType('resources.lib')
        library.control = SimpleNamespace()
        library.log_utils = SimpleNamespace(LOGINFO=1, LOGWARNING=2, log=Mock())
        library.playcountDB = SimpleNamespace()
        sync = ModuleType('resources.lib.sync')
        sync.binge_sync = SimpleNamespace()
        sync.storage = SimpleNamespace()
        spec = importlib.util.spec_from_file_location('trakt_scrobble_under_test', ROOT / 'resources/lib/trakt.py')
        self.trakt = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {'resources.lib': library, 'resources.lib.sync': sync}):
            spec.loader.exec_module(self.trakt)
        self.request = Mock()
        self.trakt.requests = SimpleNamespace(request=self.request)
        self.trakt._client_id = Mock(return_value='fixture-client')
        self.trakt._user_agent = Mock(return_value='fixture-agent')
        self.trakt._valid_access_token = Mock(return_value='fixture-token')
        self.trakt._refresh_access_token = Mock(return_value=False)
        self.trakt._bool = Mock(return_value=True)
        self.trakt._can_use_oauth = Mock(return_value=True)
        self.trakt._log = Mock()
        self.trakt.update_watch_status = Mock()

    def reply(self, status, body=None):
        self.request.return_value = SimpleNamespace(
            status_code=status, headers={}, content=b'fixture', json=Mock(return_value=body),
        )

    def test_existing_completed_scrobble_is_accepted_without_another_history_update(self):
        self.reply(409, DUPLICATE)
        self.assertTrue(self.trakt.record_playback(EPISODE, 900, 900, completed=True))
        self.request.assert_called_once()
        self.assertEqual(self.request.call_args.args, ('POST', self.trakt.BASE_URL + '/scrobble/stop'))
        self.assertEqual(self.request.call_args.kwargs['json']['episode']['number'], 6)
        self.assertEqual(self.request.call_args.kwargs['json']['episode']['season'], 2)
        self.trakt.update_watch_status.assert_not_called()
        self.trakt._log.assert_called_once_with('scrobble stop: Abschluss bereits bei Trakt erfasst.')

    def test_normal_completed_scrobble_is_accepted(self):
        self.reply(201, {'action': 'scrobble', 'id': 42})
        self.assertTrue(self.trakt.record_playback(EPISODE, 900, 900, completed=True))
        self.request.assert_called_once()
        self.trakt._log.assert_not_called()
        self.trakt.update_watch_status.assert_not_called()

    def test_progress_only_stop_and_other_endpoints_keep_http_409_as_error(self):
        self.reply(409, DUPLICATE)
        self.assertFalse(self.trakt.record_playback(EPISODE, 300, 900, completed=False))
        self.assertFalse(self.trakt.scrobble_start(EPISODE, 900, 900))
        self.assertFalse(self.trakt.scrobble_pause(EPISODE, 900, 900))
        with self.assertRaises(self.trakt.TraktError) as raised:
            self.trakt._request('POST', '/sync/history', payload={'progress': 100}, oauth=True)
        self.assertEqual(raised.exception.status, 409)
        self.trakt.update_watch_status.assert_not_called()

    def test_conflict_requires_both_valid_ordered_timestamps(self):
        for body in (
            {'error': 'conflict'},
            {'watched_at': DUPLICATE['watched_at']},
            {'watched_at': None, 'expires_at': DUPLICATE['expires_at']},
            {'watched_at': '2026-12-29T18:39:10', 'expires_at': DUPLICATE['expires_at']},
            {'watched_at': DUPLICATE['expires_at'], 'expires_at': DUPLICATE['watched_at']},
        ):
            with self.subTest(body=body):
                self.reply(409, body)
                self.assertFalse(self.trakt.record_playback(EPISODE, 900, 900, completed=True))
                self.assertEqual(self.trakt._log.call_args.args[1], self.trakt.log_utils.LOGWARNING)
        self.reply(409)
        self.request.return_value.json.side_effect = ValueError('invalid JSON')
        self.assertFalse(self.trakt.record_playback(EPISODE, 900, 900, completed=True))
        self.trakt.update_watch_status.assert_not_called()

    def test_auth_rate_limit_server_and_network_errors_remain_warnings(self):
        for status in (401, 403, 429, 503):
            with self.subTest(status=status):
                self.reply(status, DUPLICATE)
                self.assertFalse(self.trakt.record_playback(EPISODE, 900, 900, completed=True))
                self.assertEqual(self.trakt._log.call_args.args[1], self.trakt.log_utils.LOGWARNING)
        self.trakt._refresh_access_token.assert_called_once()
        self.request.side_effect = TimeoutError('fixture connection timed out')
        self.assertFalse(self.trakt.record_playback(EPISODE, 900, 900, completed=True))
        self.assertEqual(self.trakt._log.call_args.args[1], self.trakt.log_utils.LOGWARNING)
        self.trakt.update_watch_status.assert_not_called()


if __name__ == '__main__':
    unittest.main()
