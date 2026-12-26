"""Resolution filters and a one-search manual override for cached sources."""

import json
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
from urllib.parse import quote_plus

from resources.lib import source_quality
from tools.tests.test_collection_source_selection import load_class
from tools.tests.test_subtitle_variants import load_sources


class QualitySelectionTests(unittest.TestCase):
    def setUp(self):
        self.settings = {}
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = temporary.name
        self.sources, _, _ = load_sources(self.settings, self.folder)
        self.sources._filterTemporarilyBlockedHosters = lambda items: items

    def select_qualities(self, *qualities):
        self.settings['hosts.quality.custom'] = 'true'
        for quality in source_quality.RESOLUTIONS:
            self.settings['hosts.quality.' + quality.lower()] = 'true' if quality in qualities else 'false'

    def quality_selection(self):
        return source_quality.selection(lambda key, default='': self.settings.get(key, default))

    def row(self, quality, link, language='de', hoster='Fixture', priority=0):
        return dict(quality=quality, provider='fixture', source=hoster, info='', language=language,
                    prioHoster=priority, url='https://media.example.test/' + link)

    def test_quality_buckets_do_not_infer_exact_resolution_from_generic_labels(self):
        for label, expected in (
            ('4k', '4K'), ('2160p', '4K'), ('1440p', '1440p'), ('1080p', '1080p'),
            ('720p', '720p'), ('480p', 'SD'), ('360p', 'SD'), ('SD', 'SD'),
            ('HD', 'unknown'), ('CAM', 'unknown'), ('TS', 'unknown'), ('', 'unknown'),
        ):
            with self.subTest(label=label):
                self.assertEqual(source_quality.bucket(label), expected)
        self.assertEqual(source_quality.bucket('HD', legacy=True), '720p')

    def test_keeps_legacy_maximum_and_supports_nonadjacent_quality_choices(self):
        self.settings['hosts.quality'] = '2'
        self.assertEqual(self.quality_selection(), (False, ('1080p', '720p', 'SD', 'unknown')))
        self.settings['hosts.quality.custom'] = 'true'
        self.assertEqual(self.quality_selection(), (True, source_quality.RESOLUTIONS))
        self.select_qualities('4K', '720p')
        self.assertEqual(self.quality_selection(), (True, ('4K', '720p')))
        self.select_qualities()
        self.assertEqual(self.quality_selection(), (True, ()))

    def test_filters_before_deduplication_and_the_hit_limit(self):
        self.select_qualities('720p')
        self.settings.update({'hosts.limit': 'true', 'hosts.limit.num': '1'})
        raw = [self.row('4K', 'same-upload'), self.row('1080p', 'other-upload'),
               self.row('720p', 'same-upload', priority=1)]
        self.sources.sources = raw
        results = self.sources.sourcesFilter()
        self.assertEqual([item['quality'] for item in results], ['720p'])
        self.assertNotIn('label', raw[-1])
        self.assertEqual(raw[0]['quality'], '4K')

    def test_unknown_selection_keeps_generic_hd_without_relabelling_it_720p(self):
        self.select_qualities('unknown')
        self.sources.sources = [self.row('HD', 'unknown'), self.row('720p', 'known')]
        result, = self.sources.sourcesFilter()
        self.assertEqual(result['quality'], 'HD')
        self.assertIn('AUFLÖSUNG UNBEKANNT (HD)', result['label'])
        self.assertNotIn('720P', result['label'])

    def test_quality_change_uses_same_disk_cache_and_reprojects_results(self):
        args = ('Quality Test', '2026', None, 1, 1, 'Quality Test', None, None, None, [])
        self.select_qualities('1080p')
        key = self.sources._sourceCacheKey(*args)
        initial = [self.row('1080p', 'full-hd'), self.row('720p', 'hd')]
        self.sources._writeSourceCache(key, initial)

        self.select_qualities('720p')
        reader, _, _ = load_sources(self.settings, self.folder)
        reader._filterTemporarilyBlockedHosters = lambda items: items
        self.assertEqual(reader._sourceCacheKey(*args), key)
        cached, stale = reader._readSourceCache(key)
        self.assertFalse(stale)
        self.assertEqual(cached, initial)
        reader.sources = cached
        self.assertEqual([item['quality'] for item in reader.sourcesFilter()], ['720p'])

    def test_candidate_budget_evicts_older_titles_whole(self):
        scope = self.sources._writeSourceCache.__func__.__globals__
        candidates = [self.row('1080p', 'first'), self.row('720p', 'second')]
        with patch.dict(scope, SOURCE_CACHE_LIMIT=2, SOURCE_RESULT_LIMIT=1):
            self.sources._writeSourceCache('older', [self.row('4K', 'older')])
            self.sources._writeSourceCache('current', candidates)
            self.assertEqual(self.sources._readSourceCache('older'), (None, False))
            self.assertEqual(self.sources._readSourceCache('current'), (candidates, False))

    def test_autoplay_no_match_override_keeps_language_and_hoster_filters(self):
        self.select_qualities('4K')
        self.settings.update({'hosts.language': '1', 'hosts.language.mode': '1',
                              'hosts.language.unknown': 'false', 'hosts.filter': 'blocked'})
        self.sources.sources = [self.row('720p', 'available'), self.row('1080p', 'english', 'en'),
                                self.row('4K', 'blocked', hoster='Blocked')]
        visible = self.sources._filterSourceResults(self.quality_selection())
        self.assertEqual(visible, [])
        alternate, = self.sources._quality_fallback
        self.assertEqual(alternate['url'], 'https://media.example.test/available')

        for response in (0, 1, -1):
            with self.subTest(response=response):
                obj, control = self.play_fixture(response, visible, self.sources._quality_fallback)
                obj.play({'sysmeta': json.dumps({'title': 'Quality Test', 'mediatype': 'episode'})})
                obj.getSources.assert_called_once()
                obj.sourcesAutoplay.assert_not_called()
                control.setSetting.assert_not_called()
                control.selectDialog.assert_called_once_with(
                    ['Alle Qualitäten für diese Suche anzeigen', 'Abbrechen'],
                    'Keine Treffer in den gewählten Auflösungen',
                )
                if response == 0:
                    obj.sourcesDialog.assert_called_once_with([alternate])
                else:
                    obj.sourcesDialog.assert_not_called()

    def test_autoplay_receives_only_selected_quality_and_does_not_prompt(self):
        self.select_qualities('1080p')
        self.sources.sources = [self.row('4K', 'excluded'), self.row('1080p', 'allowed')]
        visible = self.sources._filterSourceResults(self.quality_selection())
        obj, control = self.play_fixture(-1, visible, self.sources._quality_fallback)
        obj.play({'sysmeta': json.dumps({'title': 'Quality Test', 'mediatype': 'episode'})})
        control.selectDialog.assert_not_called()
        obj.sourcesDialog.assert_not_called()
        obj.sourcesAutoplay.assert_called_once()
        self.assertEqual([item['quality'] for item in obj.sourcesAutoplay.call_args.args[0]], ['1080p'])

    def test_quality_override_is_unavailable_without_eligible_alternatives(self):
        self.select_qualities('1080p')
        self.settings['hosts.filter'] = 'blocked'
        self.sources.sources = [self.row('720p', 'blocked', hoster='Blocked')]
        self.assertEqual(self.sources._filterSourceResults(self.quality_selection()), [])
        self.assertFalse(self.sources._quality_fallback)

    def play_fixture(self, response, visible, alternatives):
        control = Mock()
        control.getSetting.side_effect = lambda key: self.settings.get(key, '')
        control.infoLabel.return_value = ''
        control.selectDialog.return_value = response
        cls = load_class('resources/lib/sources.py', 'sources', dict(
            control=control, json=json, sys=SimpleNamespace(argv=['plugin://plugin.video.xvault/', '7', '']),
            quote_plus=quote_plus, py2_encode=lambda value: value,
            playback_settings=SimpleNamespace(get_mode=lambda: '2', normalize_mode=lambda value, default=None: value),
            log_utils=Mock()), methods=('get', 'play'))
        obj = cls()
        obj._enforceStreamLanguageSelectionMode = lambda mode: mode
        obj._telemetryEvent = Mock()
        obj._sourceTelemetryPayload = Mock()
        obj._shutdownExecutor = Mock()
        obj.sourcesAutoplay = Mock(return_value=True)
        obj.sourcesDialog = Mock(return_value='close://')
        obj.errorForSources = Mock()

        def collect(*args, **kwargs):
            obj._quality_fallback = alternatives
            return visible

        obj.getSources = Mock(side_effect=collect)
        return obj, control


if __name__ == '__main__':
    unittest.main()
