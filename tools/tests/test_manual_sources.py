"""One-title manual playback, cache isolation, and explicit source choice."""

from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
import json
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from resources.lib import provider_scope
from tools.tests.test_collection_source_selection import load_class
from tools.tests.test_subtitle_variants import load_sources


def source(link, language, quality, hoster='Fixture'):
    return {'url': 'https://media.example.test/' + link, 'language': language,
            'quality': quality, 'provider': 'fixture', 'source': hoster, 'info': ''}


class ManualSourcesTests(unittest.TestCase):
    def setUp(self):
        profile = tempfile.TemporaryDirectory()
        self.addCleanup(profile.cleanup)
        self.settings = {'hosts.language': '1', 'hosts.language.mode': '1', 'hosts.quality': '3',
                         'hosts.limit': 'true', 'hosts.limit.num': '1', 'hosts.filter': 'blocked'}
        self.picker, self.control, _ = load_sources(self.settings, profile.name, (
            'get', 'getSources', 'manual', '_manualLanguageLabel', '_manualResolutionLabel',
            '_mergeSelectedStreamMeta', '_recoveryResolver',
        ))
        self.control.idle = Mock()
        self.picker._filterTemporarilyBlockedHosters = lambda items: items
        self.picker._seriesCacheKey = Mock(return_value='series')
        self.picker._getHostDict = Mock(return_value={})
        self.picker._filterTemporarilyBlockedProviders = lambda providers: providers
        self.picker._promoteSeriesProviders = lambda providers, _: providers
        self.picker._ensureExecutor = Mock()
        self.picker._shutdownExecutor = Mock()
        self.picker._cancelFutures = Mock()
        self.picker._scheduleSourceCacheRefresh = Mock()
        self.picker._updateSeriesCache = Mock()
        self.picker.sourceDict = [('fixture', SimpleNamespace(priority=10))]
        self.picker.getSources.__func__.__globals__.update(
            provider_scope=provider_scope, wait=wait, FIRST_COMPLETED=FIRST_COMPLETED,
            xbmc=SimpleNamespace(Monitor=lambda: SimpleNamespace(abortRequested=lambda: False)),
            utils=SimpleNamespace(getAliases=lambda *_: ([], ''), get_titles_for_search=lambda *_: ['Test']),
            py2_encode=lambda value: value,
            playback_settings=SimpleNamespace(normalize_mode=lambda _mode, default: default),
        )

    def test_expansion_reads_and_preserves_autoplay_cache_for_same_special(self):
        args = ('Test', 2025, 'tt123', 0, 3, 'Test', None)
        episode = {'episode_title': 'Special', 'episode_premiered': '2025-01-03'}
        base_key = self.picker._sourceCacheKey(
            *args, *episode.values(), [('fixture', self.picker.sourceDict[0][1], 10)],
        )
        de = source('de', 'de', '720p')
        en = source('en', 'en', '1080p')
        blocked = source('blocked', 'en', '1080p', hoster='Blocked')
        self.picker._writeSourceCache(base_key, [de])
        settings_before = dict(self.settings)

        def find_sources(*_):
            self.assertTrue(provider_scope.manual_search_active())
            return [en, blocked], False, None

        self.picker._getSource = Mock(side_effect=find_sources)
        with ThreadPoolExecutor(max_workers=1) as self.picker.executor:
            initial = self.picker.getSources(*args, **episode, manual=True, quiet=True)
            self.picker._getSource.assert_not_called()
            self.assertEqual([item['language'] for item in initial], ['de'])
            extended = self.picker.getSources(*args, **episode, manual=True, quiet=True, force_refresh=True)
            self.picker._getSource.assert_called_once()
            self.assertEqual([item['language'] for item in extended], ['en'])
            cached = self.picker.getSources(*args, **episode, manual=True, quiet=True)
            self.assertEqual([item['quality'] for item in cached], ['1080p', '720p'])
            autoplay = self.picker.getSources(*args, **episode, quiet=True)
            self.assertEqual([item['url'] for item in autoplay], [de['url']])
            self.picker._getSource.assert_called_once()

        self.assertEqual(self.picker._readSourceCache(base_key)[0], [de])
        self.assertEqual(self.settings, settings_before)
        self.picker._scheduleSourceCacheRefresh.assert_not_called()
        self.assertFalse(provider_scope.manual_search_active())

    def test_filters_and_failed_selection_leave_exact_source_choice_open(self):
        self.picker.sources = [source('de', 'de', '720p'), source('en', 'en', '1080p')]
        english, german = self.picker.sourcesFilter(manual=True)
        self.picker.getSources = Mock(side_effect=[[german], [english]])
        self.picker._confirmMovieSource = Mock(return_value=True)
        self.picker._resolveSelectedSource = Mock(side_effect=[None, english['url']])
        self.picker.errorForSources = Mock()
        self.picker.sourcesResolve = Mock(return_value='https://media.example.test/fresh-en')
        self.control.selectDialog = Mock(side_effect=[0, 1, 2, 2, 1, 3, 3])
        playback = SimpleNamespace(run=Mock(return_value=True), playback_failed=False)
        params = {'sysmeta': json.dumps({'title': 'Test', 'mediatype': 'episode', 'season': 0, 'episode': 3}),
                  '_xvault_personal_section': 'seriesRadar'}
        with patch.dict(sys.modules, {'resources.lib.player': SimpleNamespace(player=lambda: playback)}):
            self.picker.manual(params)

        menus = self.control.selectDialog.call_args_list
        self.assertEqual(menus[0].args[0][0], 'Weitere Quellen suchen')
        self.assertEqual(menus[2].args, (['Alle', 'DE', 'EN'], 'Sprache'))
        self.assertEqual(menus[4].args, (['Alle', '1080p', '720p'], 'Auflösung'))
        self.assertEqual(menus[5], menus[6])
        self.assertNotIn('720P', menus[6].args[0][-1])
        self.assertEqual([call.args[0]['url'] for call in self.picker._resolveSelectedSource.call_args_list],
                         [english['url'], english['url']])
        self.picker.errorForSources.assert_called_once()
        self.assertEqual(self.picker.errorForSources.call_args.args[0], 'resolve_failed')
        playback.run.assert_called_once()
        self.assertEqual(playback.run.call_args.args[1], english['url'])
        meta = playback.run.call_args.args[2]
        self.assertEqual((meta['season'], meta['episode'], meta['_xvault_personal_section']), (0, 3, 'seriesRadar'))
        self.assertTrue(meta['_xvault_manual_stream'])
        self.assertEqual(playback.run.call_args.kwargs['refresh_source'](), 'https://media.example.test/fresh-en')
        self.assertEqual(self.picker.sourcesResolve.call_args.args[0]['url'], english['url'])

    def test_modal_playback_does_not_wait_for_a_source_directory(self):
        control = Mock()
        player_class = load_class('resources/lib/player.py', 'player', dict(
            xbmc=SimpleNamespace(Player=object), control=control,
            playback_settings=SimpleNamespace(get_mode=lambda: '1'),
        ), methods=('parentDir',))
        player = player_class()
        player.meta = {'_xvault_manual_stream': True}
        player._hasPlaybackOwnership = lambda: True
        player.playcount = 1
        player.parentDir()
        control.sleep.assert_called_once_with(2)
        control.getInfoLabel.assert_not_called()
