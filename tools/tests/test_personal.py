"""Start page edge cases, real SQLite persistence and scoped radio timers."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[2]


def load(name, path, modules):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, modules):
        spec.loader.exec_module(module)
    return module


class PersonalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.props = {}
        self.control = types.ModuleType('resources.lib.control')
        self.control.dataPath = self.temp.name
        self.control.infoDialog = Mock()
        self.control.execute = Mock()
        self.control.selectArtwork = lambda candidates: next((art for art in candidates if art), '')
        self.win = types.SimpleNamespace(setProperty=self.props.__setitem__, getProperty=lambda k: self.props.get(k, ''), clearProperty=lambda k: self.props.pop(k, None))
        self.modules = {'resources.lib.control': self.control,
                        'resources.lib.bookmarkDB': types.ModuleType('resources.lib.bookmarkDB'),
                        'xbmcgui': types.SimpleNamespace(Window=lambda _: self.win)}
        self.module = load('personal_tested', 'resources/lib/personal.py', self.modules)

    def test_subscription_toggle_and_removed_cache_not_resurrected(self):
        with patch.dict(sys.modules, self.modules):
            self.module.toggle({'tmdb_id': '123', 'title': 'Serie', 'mediatype': 'tvshow'})
            self.assertEqual(len(self.module.subscriptions()), 1)
            self.module.save_cache('123', {'episode': None})
            self.assertIn('123', self.module.cached())
            self.module.toggle({'tmdb_id': '123', 'title': 'Serie'})
            self.module.save_cache('123', {'episode': 'late worker'})
            self.assertEqual(self.module.cached(), {})
            self.module.save_cache('123', {'episode': 'history'}, from_history=True)
            self.assertEqual(self.module.cached()['123']['episode'], 'history')

    def test_play_uses_local_progress_when_sync_exchange_times_out(self):
        sync = types.ModuleType('resources.lib.sync')
        sync.storage = types.SimpleNamespace(is_enabled=lambda: True, is_logged_in=lambda: True)
        sync.engine = types.SimpleNamespace(synchronize=Mock(side_effect=TimeoutError('offline')))
        source_play = Mock(return_value='opened')
        sources = types.SimpleNamespace(sources=lambda: types.SimpleNamespace(play=source_play))
        logs = types.SimpleNamespace(log=Mock(), LOGWARNING=2)
        modules = dict(self.modules)
        modules.update({'resources.lib.sync': sync, 'resources.lib.sources': sources, 'resources.lib.log_utils': logs})
        meta = {'title': 'Movie', 'mediatype': 'movie'}
        with patch.dict(sys.modules, modules):
            self.assertEqual(self.module.play(meta), 'opened')
        self.control.infoDialog.assert_called_once()
        self.assertEqual(json.loads(source_play.call_args.args[0]['sysmeta']), meta)

    def test_finale_selects_next_season_but_never_future_or_special(self):
        episodes = [{'season_number': s, 'episode_number': e, 'air_date': date}
                    for s, e, date in [(0, 1, '2020-01-01'), (1, 9, '2020-01-01'), (2, 1, '2021-01-01'), (2, 2, '2099-01-01')]]
        self.assertEqual(self.module.next_episode(episodes, {'season': 1, 'episode': 9, 'completed': True})['season_number'], 2)
        self.assertEqual(self.module.next_episode(episodes, {'season': 1, 'episode': 9, 'completed': False})['season_number'], 1)
        self.assertEqual(self.module.next_episode(episodes, None)['season_number'], 2)
        self.assertIsNone(self.module.next_episode(episodes, {'season': 2, 'episode': 1, 'completed': True}))

    def test_imported_progress_can_be_played_without_embedded_metadata(self):
        meta = self.module.item_meta({'title': 'Serie', 'year': '1963', 'season': 1, 'episode': 2,
                                      'extra': {'tmdb_id': '123', 'imdb_id': 'tt123', 'mediatype': 'episode'}})
        self.assertEqual((meta['tmdb_id'], meta['season'], meta['episode']), ('123', 1, 2))

    def test_source_selection_entries_do_not_start_kodi_player(self):
        item = Mock()
        self.control.addonFanart = lambda: ''
        gui = types.SimpleNamespace(ListItem=Mock(return_value=item))
        plugin = types.SimpleNamespace(addDirectoryItem=Mock())
        with patch.dict(sys.modules, dict(self.modules, xbmcgui=gui, xbmcplugin=plugin)), patch.object(sys, 'argv', ['plugin://plugin.video.xvault/', '7', '']):
            for label in ('Weiterschauen', 'Nächste Folge', 'Serien-Radar'):
                self.module.add(label, 'personalPlay')
                item.setProperty.assert_called_with('IsPlayable', 'false')
                self.assertFalse(plugin.addDirectoryItem.call_args.args[3])
                self.assertIn('action=personalPlay', plugin.addDirectoryItem.call_args.args[1])
            self.module.add('Direkte Wiedergabe', 'play')
            item.setProperty.assert_called_with('IsPlayable', 'true')


    def continuation_fixture(self):
        state=types.ModuleType('resources.lib.playback_state')
        state.hidden=lambda meta: False
        state.hidden_filter=lambda: state.hidden
        self.modules['resources.lib.playback_state']=state
        movie=dict(title='Film',year='2020',position_seconds=300,duration_seconds=3600,completed=False)
        episode=dict(title='Serie',year='2020',season=2,episode=3,position_seconds=420,duration_seconds=2400,
                     completed=False,extra={'tmdb_id':'123'})
        return movie,episode

    def test_list_icon_fallback_keeps_the_independent_large_preview(self):
        item=Mock()
        self.control.addonFanart=lambda:'large-fanart.jpg'
        self.control.artPath=lambda:'/addon/resources/media'
        with patch.dict(sys.modules,dict(self.modules,xbmcgui=types.SimpleNamespace(ListItem=Mock(return_value=item)),
                                       xbmcplugin=types.SimpleNamespace(addDirectoryItem=Mock()))),\
             patch.object(sys,'argv',['plugin://plugin.video.xvault/','7','']):
            self.module.add('Filme fortsetzen','personalContinue',folder=True,icon='continue.png')
        art=item.setArt.call_args.args[0]
        self.assertEqual(art['thumb'],art['icon'])
        self.assertTrue(art['icon'].replace('\\','/').endswith('/personal/continue.png'))
        self.assertEqual(art['poster'],'DefaultTVShows.png')
        self.assertEqual(art['fanart'],'large-fanart.jpg')

    def test_film_continuations_exclude_regular_episodes_and_specials(self):
        movie,episode=self.continuation_fixture()
        with patch.dict(sys.modules,self.modules):
            special=dict(episode,season=0)
            self.assertEqual(self.module.continuing([episode,movie,special],mediatype='movie'),[movie])

    def test_unfinished_series_uses_current_episode_without_waiting_for_cache(self):
        movie,episode=self.continuation_fixture()
        with patch.dict(sys.modules,self.modules),patch.object(self.module,'cached',return_value={}):
            rows=self.module.series_continuations([episode,movie])
        self.assertEqual(len(rows),1)
        self.assertTrue(rows[0]['resume'])
        self.assertEqual((rows[0]['meta']['season'],rows[0]['meta']['episode']),(2,3))
        self.assertEqual(rows[0]['last']['position_seconds'],420)

    def test_series_cache_must_match_latest_watched_episode(self):
        _,episode=self.continuation_fixture()
        episode=dict(episode,completed=True)
        next_value=dict(last=[2,2,True],episode={'season_number':2,'episode_number':3},
                        meta={'title':'Serie','season':2,'episode':3})
        with patch.dict(sys.modules,self.modules),patch.object(self.module,'cached',return_value={'123':next_value}):
            self.assertEqual(self.module.series_continuations([episode])[0]['cache'],{})
            next_value.update(last=[2,3,True],episode={'season_number':2,'episode_number':4})
            row=self.module.series_continuations([episode])[0]
            self.assertFalse(row['resume'])
            self.assertEqual(row['cache']['episode']['episode_number'],4)

    def test_radar_hides_a_completed_candidate_until_the_new_episode_is_saved(self):
        _, episode = self.continuation_fixture()
        meta = self.module.item_meta(episode)
        candidate = {'season_number': 2, 'episode_number': 3}
        with patch.dict(sys.modules, self.modules):
            self.module.toggle(meta)
            self.module.save_cache('123', {'last': [2, 3, False], 'episode': candidate, 'meta': meta})
            with patch.object(self.module, 'progress_items', return_value=[dict(episode, completed=True)]):
                self.assertEqual(self.module.radar_rows()[0]['cache'], {})
                next_episode = dict(candidate, episode_number=4)
                self.module.save_cache('123', {'last': [2, 3, True], 'episode': next_episode, 'meta': meta})
                self.assertEqual(self.module.radar_rows()[0]['cache']['episode'], next_episode)

    def test_completed_series_takes_priority_and_refreshes_open_list(self):
        _, episode = self.continuation_fixture()
        last = dict(episode, completed=True)
        other = dict(last, title='Andere Serie', extra={'tmdb_id': '789'})
        meta = self.module.item_meta(last)
        next_episode = {'season_number': 2, 'episode_number': 4}
        monitor = types.SimpleNamespace(waitForAbort=Mock(side_effect=[False, False, True]),
                                        abortRequested=lambda: False)
        xbmc = types.SimpleNamespace(Monitor=lambda: monitor, Player=lambda: types.SimpleNamespace(isPlayingVideo=lambda: False),
                                     log=Mock(), LOGWARNING=2)
        self.control.getSetting = lambda key, default: default
        self.control.addonId = 'plugin.video.xvault'
        self.control.getInfoLabel = lambda _: self.module.url('seriesRadar')
        self.control.condVisibility = lambda _: False
        with patch.dict(sys.modules, dict(self.modules, xbmc=xbmc)), \
                patch('resources.lib.update_maintenance.requested', return_value=False), \
                patch.object(self.module, 'progress_items', return_value=[other, last]), \
                patch.object(self.module, 'refresh_one', return_value={'episode': next_episode, 'meta': meta}) as refresh:
            self.module.episode_completed(meta)
            self.module.worker()
        refresh.assert_called_once()
        self.assertEqual(refresh.call_args.args[0]['tmdb_id'], '123')
        self.assertEqual(self.module.cached()['123']['episode'], next_episode)
        self.assertNotIn('source_checked', self.module.cached()['123'])
        self.control.execute.assert_called_once_with('Container.Refresh')

    def test_background_series_checks_update_cache_without_reloading_the_open_list(self):
        _, episode = self.continuation_fixture()
        last = dict(episode, completed=True)
        other = dict(last, title='Andere Serie', extra={'tmdb_id': '789'})
        next_episode = {'season_number': 2, 'episode_number': 4}
        monitor = types.SimpleNamespace(waitForAbort=Mock(side_effect=[False, False, False, True]),
                                        abortRequested=lambda: False)
        xbmc = types.SimpleNamespace(Monitor=lambda: monitor, Player=lambda: types.SimpleNamespace(isPlayingVideo=lambda: False),
                                     log=Mock(), LOGWARNING=2)
        self.control.getSetting = lambda key, default: default
        self.control.addonId = 'plugin.video.xvault'
        self.control.getInfoLabel = lambda _: self.module.url('personalNext')
        self.control.condVisibility = lambda _: False
        with patch.dict(sys.modules, dict(self.modules, xbmc=xbmc)), \
                patch('resources.lib.update_maintenance.requested', return_value=False), \
                patch.object(self.module.time, 'monotonic', side_effect=[0, 0, 0, 31, 31, 32]), \
                patch.object(self.module, 'progress_items', return_value=[last, other]), \
                patch.object(self.module, 'refresh_one', side_effect=[
                    {'episode': next_episode, 'meta': self.module.item_meta(last)}, TimeoutError,
                ]) as refresh:
            self.module.request_refresh()
            self.module.worker()
        self.assertEqual(refresh.call_count, 2)
        cache = self.module.cached()
        self.assertEqual(cache['123']['episode'], next_episode)
        self.assertEqual(cache['789']['error'], 'TimeoutError')
        self.control.execute.assert_not_called()

    def test_source_result_cannot_replace_a_new_episode(self):
        self.module.save_cache('123', {'episode': {'episode_number': 3}}, from_history=True, checked=1)
        old = self.module.cached()['123']
        self.module.save_cache('123', {'episode': {'episode_number': 4}}, from_history=True, checked=2)
        self.assertFalse(self.module.save_source_status('123', old, 'Veraltet'))
        new = self.module.cached()['123']
        self.assertTrue(self.module.save_source_status('123', new, 'Bestätigt'))
        self.assertEqual(self.module.cached()['123']['episode']['episode_number'], 4)
        self.assertEqual(self.module.cached()['123']['checked'], 2)

    def test_list_refresh_waits_for_kodi_navigation_to_finish(self):
        self.control.addonId = 'plugin.video.xvault'
        self.control.getInfoLabel = lambda _: self.module.url('seriesRadar')
        self.control.condVisibility = lambda condition: condition == 'Window.IsActive(busydialognocancel)'
        self.assertFalse(self.module.refresh_visible_series())
        self.control.execute.assert_not_called()
        self.control.condVisibility = lambda _: False
        self.assertTrue(self.module.refresh_visible_series())
        self.control.execute.assert_called_once_with('Container.Refresh')

    def test_completed_later_simpsons_episode_is_skipped_in_cache_and_new_search(self):
        self.continuation_fixture()
        last = dict(title='Die Simpsons', year='1989', season=37, episode=14, completed=True,
                    extra={'tmdb_id': '456', 'imdb_id': 'tt0096697'})
        later = dict(last, episode=15)
        ep15 = dict(season_number=37, episode_number=15, air_date='2020-01-01')
        ep16 = dict(ep15, episode_number=16)
        cache = {'456': dict(last=[37, 14, True], episode=ep15)}
        with patch.dict(sys.modules, self.modules), patch.object(self.module, 'cached', return_value=cache):
            self.assertEqual(self.module.series_continuations([last, later])[0]['cache'], {})
        watched = self.module._watched_episodes(self.module._episode_history([last, later]), self.module.item_meta(last))
        self.assertEqual(self.module.next_episode([ep15, ep16], last, watched), ep16)

    def test_legacy_completion_and_newer_unwatch_apply_only_to_the_matching_series(self):
        self.continuation_fixture()
        last = dict(title='Serie', year='2020', season=2, episode=3, completed=True, extra={'tmdb_id': '123'})
        legacy = dict(last, year='0', episode=4, extra={})
        foreign = dict(last, episode=5, extra={'tmdb_id': '789'})
        reopened = dict(last, episode=4, completed=False, watch_state='unwatched', progress_reset=True)
        meta = self.module.item_meta(last)
        history = self.module._episode_history([reopened, last, legacy, foreign])
        self.assertEqual(self.module._watched_episodes(history, meta), {(2, 3)})
        history = self.module._episode_history([last, legacy, foreign])
        self.assertEqual(self.module._watched_episodes(history, meta), {(2, 3), (2, 4)})

    def test_recent_watched_cache_is_refreshed_and_failure_does_not_restore_it(self):
        _, episode = self.continuation_fixture()
        last = dict(episode, completed=True)
        later = dict(last, episode=4)
        cached = {'123': dict(last=[2, 3, True], checked=self.module.time.time(),
                              episode={'season_number': 2, 'episode_number': 4})}
        monitor = types.SimpleNamespace(waitForAbort=Mock(side_effect=[False, True]), abortRequested=lambda: False)
        xbmc = types.SimpleNamespace(Monitor=lambda: monitor, Player=lambda: types.SimpleNamespace(isPlayingVideo=lambda: False),
                                     log=Mock(), LOGWARNING=2)
        self.control.getSetting = lambda key, default: default
        self.props['xvault.personal.refresh'] = 'pending'
        with patch.dict(sys.modules, dict(self.modules, xbmc=xbmc)), \
             patch('resources.lib.update_maintenance.requested', return_value=False), \
             patch.object(self.module, 'progress_items', return_value=[last, later]), \
             patch.object(self.module, 'cached', return_value=cached), \
             patch.object(self.module, 'refresh_one', side_effect=TimeoutError) as refresh:
            self.module.worker()
        refresh.assert_called_once()
        failure = self.module.cached()['123']
        self.assertEqual(failure['last'], [2, 3, True])
        self.assertEqual(failure['error'], 'TimeoutError')
        self.assertNotIn('episode', failure)

    def test_caught_up_series_stays_hidden_until_background_finds_next_episode(self):
        _, episode = self.continuation_fixture()
        last = dict(episode, completed=True)
        next_episode = {'season_number': 2, 'episode_number': 4, 'air_date': '2020-01-01'}
        next_meta = dict(self.module.item_meta(last), episode=4)
        monitor = types.SimpleNamespace(waitForAbort=Mock(side_effect=[False, True, False, True]),
                                        abortRequested=lambda: False)
        xbmc = types.SimpleNamespace(Monitor=lambda: monitor, Player=lambda: types.SimpleNamespace(isPlayingVideo=lambda: False),
                                     log=Mock(), LOGWARNING=2)
        self.control.getSetting = lambda key, default: default
        with patch.dict(sys.modules, dict(self.modules, xbmc=xbmc)), \
                patch('resources.lib.update_maintenance.requested', return_value=False), \
                patch.object(self.module, 'progress_items', return_value=[last]), \
                patch.object(self.module, 'refresh_one', side_effect=[
                    TimeoutError, {'episode': next_episode, 'meta': next_meta},
                ]) as refresh:
            self.module.save_cache('123', {'last': [2, 3, True], 'episode': None},
                                   from_history=True, checked=0)
            self.assertEqual(self.module.series_continuations(), [])
            self.module.request_refresh()
            self.module.worker()
            self.assertEqual(self.module.cached()['123']['error'], 'TimeoutError')
            self.assertEqual(self.module.series_continuations(), [])
            self.module.request_refresh(force=True)
            self.assertEqual(self.module.series_continuations(), [])
            self.module.worker()
            self.assertEqual(refresh.call_count, 2)
            rows = self.module.series_continuations()
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]['cache']['episode'], next_episode)

    def test_empty_check_does_not_hide_unfinished_episode_or_unknown_result(self):
        _, episode = self.continuation_fixture()
        cache = {'123': {'last': [2, 3, False], 'episode': None}}
        with patch.dict(sys.modules, self.modules), patch.object(self.module, 'cached', return_value=cache):
            self.assertTrue(self.module.series_continuations([episode])[0]['resume'])
            finished = dict(episode, completed=True)
            self.assertEqual(self.module.series_continuations([finished])[0]['cache'], {})
            cache['123'] = {'last': [2, 3, True], 'error': 'TimeoutError'}
            self.assertFalse(self.module.series_continuations([finished])[0]['resume'])

    def test_resume_uses_cached_poster_even_when_next_episode_cache_is_stale(self):
        _, episode = self.continuation_fixture()
        poster = 'https://image.tmdb.org/t/p/w342/poster.jpg'
        cache = {'123': {'last': [2, 4, True], 'episode': {'season_number': 2, 'episode_number': 5},
                         'meta': {'season': 2, 'episode': 5, 'title': 'Cache', 'poster': poster}}}
        with patch.dict(sys.modules, self.modules), patch.object(self.module, 'cached', return_value=cache):
            row, = self.module.series_continuations([episode])
        self.assertTrue(row['resume'])
        self.assertEqual(row['last']['position_seconds'], 420)
        self.assertEqual(row['cache'], {})
        self.assertEqual((row['meta']['title'], row['meta']['episode'], row['meta']['poster']), ('Serie', 3, poster))

    def test_legacy_resolution_runs_in_worker_and_is_reused_by_menu(self):
        _, episode = self.continuation_fixture()
        last = dict(episode, completed=True, extra={}, year='0')
        monitor = types.SimpleNamespace(waitForAbort=Mock(side_effect=[False, True]), abortRequested=lambda: False)
        xbmc = types.SimpleNamespace(Monitor=lambda: monitor, Player=lambda: types.SimpleNamespace(isPlayingVideo=lambda: False),
                                     log=Mock(), LOGWARNING=2)
        self.control.getSetting = lambda key, default: default
        result = {'id': 123, 'original_name': 'Serie', 'first_air_date': '2020-01-03', 'poster_path': '/test.jpg'}
        with patch.dict(sys.modules, dict(self.modules, xbmc=xbmc)), \
                patch('resources.lib.update_maintenance.requested', return_value=False), \
                patch.object(self.module, 'progress_items', return_value=[last]), \
                patch.object(self.module, 'fetch', return_value={'results': [result]}) as fetch:
            row, = self.module.series_continuations()
            self.assertNotIn('tmdb_id', row['meta'])
            fetch.assert_not_called()
            self.module.request_refresh()
            self.module.worker()
            fetch.assert_called_once()
            self.assertEqual(fetch.call_args.args[0], 'search/tv')
            self.assertEqual(fetch.call_args.kwargs, {'query': 'Serie'})
            row, = self.module.series_continuations()
            fetch.assert_called_once()
        self.assertEqual(row['meta']['tmdb_id'], '123')
        self.assertTrue(row['meta']['poster'].endswith('/test.jpg'))
        self.assertEqual(row['meta']['episode'], 3)
        self.assertEqual(last['extra'], {})

    def test_identity_matching_rejects_ambiguous_titles_and_respects_year_or_imdb(self):
        older = {'id': 11, 'name': 'Serie', 'first_air_date': '2000-02-01'}
        newer = {'id': 12, 'original_name': 'Serie', 'first_air_date': '2020-04-04'}
        with patch.object(self.module, 'fetch', return_value={'results': [older, newer]}) as fetch:
            self.assertEqual(self.module.resolve_series_identity({'title': 'Serie'}), {})
            self.assertEqual(self.module.resolve_series_identity({'title': 'Serie', 'year': '2020'}), {'tmdb_id': '12'})
            self.assertEqual(fetch.call_args.kwargs, {'query': 'Serie', 'first_air_date_year': '2020'})
            fetch.return_value = {'total_pages': 2, 'results': [older]}
            self.assertEqual(self.module.resolve_series_identity({'title': 'Serie'}), {})
            fetch.return_value = {'tv_results': [newer]}
            self.assertEqual(self.module.resolve_series_identity({'title': 'Serie', 'imdb_id': 'tt0123456'}), {'tmdb_id': '12'})
            self.assertEqual(fetch.call_args.args[0], 'find/tt0123456')

    def test_resolved_alias_uses_same_watched_episodes_and_keeps_art_on_timeout(self):
        _, episode = self.continuation_fixture()
        last = dict(episode, completed=True, extra={}, year='0')
        seen = dict(last, title='Originaltitel', episode=4)
        poster = 'https://image.tmdb.org/t/p/w342/poster.jpg'
        cache = {self.module.IDENTITY_PREFIX + json.dumps([title, '']): {
            'identity': {'tmdb_id': '123', 'poster': poster}} for title in ('serie', 'originaltitel')}
        cache['123'] = {'last': [2, 3, True], 'episode': {'season_number': 2, 'episode_number': 4}}
        with patch.dict(sys.modules, self.modules), patch.object(self.module, 'cached', return_value=cache):
            row, = self.module.series_continuations([last, seen])
            self.assertEqual(row['cache'], {})
            cache['123'] = {'last': [2, 3, True], 'meta': {'title': 'Serie'}, 'error': 'TimeoutError'}
            row, = self.module.series_continuations([last, seen])
            self.assertEqual(row['cache']['meta']['poster'], poster)

    def test_series_list_keeps_one_latest_entry_and_supports_missing_tmdb(self):
        _,episode=self.continuation_fixture()
        earlier=dict(episode,episode=2,completed=True)
        unknown=dict(episode,title='Ohne TMDb',extra={})
        with patch.dict(sys.modules,self.modules),patch.object(self.module,'cached',return_value={}):
            rows=self.module.series_continuations([episode,earlier,unknown])
        self.assertEqual(len(rows),2)
        self.assertTrue(all(row['resume'] for row in rows))

    def test_hidden_series_and_reset_positions_are_respected(self):
        _,episode=self.continuation_fixture()
        with patch.dict(sys.modules,self.modules),patch.object(self.module,'cached',return_value={}):
            self.assertFalse(self.module.series_continuations([dict(episode,progress_reset=True)])[0]['resume'])
            self.modules['resources.lib.playback_state'].hidden=lambda meta:True
            self.assertEqual(self.module.series_continuations([episode]),[])


class SleepTests(unittest.TestCase):
    def setUp(self):
        self.props, self.audio, self.target = {}, True, 'https://radio.example/live'
        self.stop = Mock()
        owner = self
        player = types.SimpleNamespace(isPlayingAudio=lambda: owner.audio, getPlayingFile=lambda: owner.target, stop=self.stop)
        win = types.SimpleNamespace(setProperty=self.props.__setitem__, getProperty=lambda k: self.props.get(k, ''), clearProperty=lambda k: self.props.pop(k, None))
        self.module = load('radio_tools_tested', 'resources/lib/radio_tools.py',
                           {'xbmc': types.SimpleNamespace(Player=lambda: player), 'xbmcgui': types.SimpleNamespace(Window=lambda _: win)})

    def arm(self):
        self.props[self.module.PROPERTY] = json.dumps(dict(token='test', target='https://radio.example/live', until=9999999999))

    def test_stale_alarm_cannot_cancel_a_new_timer(self):
        self.arm()
        self.module.expire('old')
        self.stop.assert_not_called()
        self.assertIn(self.module.PROPERTY, self.props)

    def test_sleep_alarm_never_stops_video_or_other_audio(self):
        for audio, target in [(False, 'https://radio.example/live'), (True, 'https://other.example/live')]:
            self.audio, self.target = audio, target
            self.arm()
            self.module.expire('test')
            self.stop.assert_not_called()

    def test_sleep_alarm_stops_its_radio(self):
        self.arm()
        self.module.expire('test')
        self.stop.assert_called_once()
        self.assertNotIn(self.module.PROPERTY, self.props)


if __name__ == '__main__':
    unittest.main()
