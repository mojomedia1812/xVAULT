"""SUB identity, strict selection, real autoplay dispatch, and disk/RAM cache."""
import ast
import copy
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
import random
from pathlib import Path
import re
import sys
import tempfile
import time
import types
import unittest
from unittest.mock import Mock, patch
from urllib.parse import urlparse, parse_qsl, urlencode
import xml.etree.ElementTree as ET

from resources.lib import movie_identity, source_quality

ROOT = Path(__file__).resolve().parents[2]


def load_sources(settings, folder, extra_methods=()):
    tree = ast.parse((ROOT / 'resources/lib/sources.py').read_text(encoding='utf-8'))
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'sources')
    names = {'_normalizeStreamLanguage', '_languageFromCodes', '_languageCodesFromText',
             '_isSubtitleOnlyLanguageText', '_normalizeSubtitleLanguage', '_applyLanguagePreference',
             '_languageLabel', '_sourceDedupeKey', '_canonicalSourceUrl', '_dedupeSources',
             '_streamDisplayText', '_autoplayLanguageCandidates', 'sourcesAutoplay',
             '_resolveAutoplayCandidates', '_autoplayPrefetchWindow', 'errorForSources',
             '_sourceCacheKey', '_sourceCacheFile', '_readSourceCache', '_writeSourceCache',
             '_readSourceCachePayload', '_writeSourceCachePayload', '_normalizeSourceCachePayload',
             '_hasVolatileSourceUrls', '_filterSourceResults', 'sourcesFilter', '_limitWithLanguageAlternatives',
             '_applyHosterExclusions'}
    cls.body = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name in names.union(extra_methods)]
    props = {}
    control = types.SimpleNamespace(getSetting=lambda k: settings.get(k, ''), addonVersion='fixture',
        dataPath=folder, window=types.SimpleNamespace(getProperty=lambda k: props.get(k, ''),
        setProperty=props.__setitem__), addonInfo=lambda _: 'xVAULT', sleep=lambda _: None,
        abortRequested=False, condVisibility=lambda _: False,
        infoDialog=Mock(), progressDialog=Mock(), progressDialogBG=Mock())
    control.progressDialog.iscanceled.return_value = False
    control.progressDialogBG.iscanceled.return_value = False
    scope = dict(re=re, random=random, movie_identity=movie_identity, source_quality=source_quality,
        json=json, os=os, time=time, hashlib=hashlib, urlparse=urlparse,
        parse_qsl=parse_qsl, urlencode=urlencode, control=control, log_utils=Mock(),
        hoster_compat=types.SimpleNamespace(is_supported_host=lambda _: False),
        py2_decode=lambda v: v, SOURCE_CACHE_TTL=1800, SOURCE_CACHE_STALE_TTL=21600,
        SOURCE_CACHE_LIMIT=60, SOURCE_RESULT_LIMIT=100, SERIES_CACHE_LIMIT=200, SOURCE_RESOLVE_TIMEOUT=30,
        AUTOPLAY_PREFETCH_LIMIT=5, HOSTER_ERROR_TTL=300)
    exec(compile(ast.Module(body=[cls], type_ignores=[]), 'sources.py', 'exec'), scope)
    q = scope['sources']()
    q.mediatype = 'tvshow'
    q.aliases = []
    q.sourceCacheProperty = 'subtitle.fixture'
    return q, control, props


def rows():
    page = 'https://aniworld.to/anime/fixture/staffel-1/episode-4'
    return [dict(provider='aniworld', source='VOE', language='unknown', subtitle_language=sub,
                 info=info, url=page+'#'+urlencode({'xvault-link': key, 'hoster': 'VOE', 'language': lid}))
            for sub, info, key, lid in [('de','Ger-Sub','de-link','3'), ('en','Eng-Sub','en-link','2')]]


class SubtitleVariantsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.settings = {'hosts.language':'0', 'hosts.language.mode':'0',
                         'hosts.language.unknown':'true', 'hosts.language.multi':'true'}
        self.q, self.control, self.props = load_sources(self.settings, self.temp.name)

    def test_existing_setting_indices_are_preserved(self):
        setting = ET.parse(ROOT/'resources/settings.xml').find(".//setting[@id='hosts.language']")
        choices = setting.get('values').split('|')
        self.assertEqual(choices[:4], ['Alle','Deutsch','Englisch','Mehrsprachig'])
        self.assertIn('GER-SUB', choices[4])
        self.assertIn('ENG-SUB', choices[5])

    def _audio_source(self, language, number, quality='1080p', hoster='Fixture'):
        return dict(language=language, source=hoster, provider='fixture', info='', quality=quality,
                    prioHoster=0, url='https://media.example.test/source/%s' % number)

    def test_german_first_reserves_best_surviving_multi_and_english(self):
        self.settings.update({'hosts.language': '6', 'hosts.limit': 'true', 'hosts.limit.num': '20',
                              'hosts.quality': '2', 'hosts.filter': 'blocked'})
        german = [self._audio_source('de', i) for i in range(30)]
        en = self._audio_source('en', 30)
        multi = self._audio_source('multi', 31)
        self.q._filterTemporarilyBlockedHosters = lambda items: items
        self.q.sources = german + [en, multi, self._audio_source('en', 32, '4K'),
                                  self._audio_source('multi', 33, hoster='Blocked')]
        results = self.q.sourcesFilter()
        self.assertEqual([item['_xvault_language'] for item in results], ['de'] * 18 + ['multi', 'en'])
        self.assertEqual([item['url'] for item in results[-2:]], [multi['url'], en['url']])
        self.assertEqual(len(self.q._autoplayLanguageCandidates(results)), 19)
        self.assertEqual(self.q._autoplayLanguageCandidates([en]), [])

    def test_german_first_reuses_slot_when_alternative_is_missing(self):
        self.settings.update({'hosts.language': '6', 'hosts.limit': 'true', 'hosts.limit.num': '5',
                              'hosts.language.unknown': 'false'})
        self.q._filterTemporarilyBlockedHosters = lambda items: items
        unknown = self._audio_source('unknown', 9)
        unknown['subtitle_language'] = 'en'
        self.q.sources = [self._audio_source('de', i) for i in range(8)] + [
            self._audio_source('multi', 10), unknown]
        self.assertEqual([item['_xvault_language'] for item in self.q.sourcesFilter()],
                         ['de'] * 4 + ['multi'])

    def test_subtitle_variants_and_distinct_uploads_are_not_duplicates(self):
        original = rows()
        for values in (original, original[::-1]):
            kept = self.q._dedupeSources(values + [copy.deepcopy(values[0])])
            self.assertEqual(len(kept), 2)
            self.assertEqual({i['subtitle_language'] for i in kept}, {'de','en'})
        second = copy.deepcopy(original[0]); second['url'] = second['url'].replace('de-link','another-link')
        self.assertEqual(len(self.q._dedupeSources([original[0], second])), 2)
        reordered = copy.deepcopy(original[0])
        base, fragment = reordered['url'].split('#')
        reordered['url'] = base+'#'+urlencode(list(reversed(parse_qsl(fragment))))
        self.assertEqual(len(self.q._dedupeSources([original[0],reordered])), 1)
        self.assertEqual(self.q._canonicalSourceUrl('https://fixture.test/a?utm_x=1#tracking'),
                         'https://fixture.test/a')

    def test_audio_and_subtitles_are_separate_and_legacy_labels_work(self):
        for row in rows():
            self.assertEqual(self.q._normalizeStreamLanguage(row), 'unknown')
            self.assertIn(self.q._languageLabel(row), ('GER-SUB','ENG-SUB'))
        for text, expected in [('Ger-Sub','de'),('ENG-SUB','en'),('German Sub','de'),
                               ('Deutsch untertitelt','de'),('Untertitel: Englisch','en'),
                               ('Deutsch',''),('Sprache unbekannt','')]:
            item = dict(language='unknown', info=text)
            self.assertEqual(self.q._normalizeSubtitleLanguage(item), expected, text)
        both = dict(language='en', subtitle_language='de')
        self.assertEqual(self.q._languageLabel(both), 'EN / GER-SUB')
        for info in ('English subtitles', 'Deutsch untertitelt'):
            self.assertEqual(self.q._normalizeStreamLanguage({'info':info}), 'unknown')

    def test_subtitle_strictness_and_preference_do_not_accept_unknown_audio(self):
        unknown = dict(provider='other',source='VOE',language='unknown',info='Sprache unbekannt',url='https://fixture/unknown')
        for setting, language in [('4','de'),('5','en')]:
            self.settings['hosts.language'] = setting
            self.settings['hosts.language.mode'] = '1'
            self.q.sources = rows()+[unknown]
            self.q._applyLanguagePreference()
            self.assertEqual([r['subtitle_language'] for r in self.q.sources], [language])
            self.settings['hosts.language.mode'] = '0'
            self.q.sources = rows()[::-1]+[unknown]
            self.q._applyLanguagePreference()
            self.assertEqual(len(self.q.sources),3)
            self.assertEqual(self.q.sources[0]['subtitle_language'], language)
        for setting, language in [('1','de'),('2','en'),('3','multi')]:
            self.settings.update({'hosts.language':setting,'hosts.language.mode':'1','hosts.language.unknown':'false'})
            self.q.sources = rows()+[dict(language=language)]
            self.q._applyLanguagePreference()
            self.assertEqual([r['_xvault_language'] for r in self.q.sources], [language])

    def test_autoplay_dispatch_and_failed_start_never_try_other_subtitle_variant(self):
        for setting, language in [('4','de'),('5','en')]:
            self.settings['hosts.language'] = setting
            attempted, resolved = [], []
            pool = ThreadPoolExecutor(max_workers=2)
            self.addCleanup(pool.shutdown)
            self.q.executor = pool
            self.q._ensureExecutor = lambda: None
            self.q._shutdownExecutor = lambda: None
            self.q._cancelFutures = lambda futures: None
            self.q._mergeSelectedStreamMeta = lambda meta,item: dict(meta,subtitle=item['subtitle_language'])
            self.q._recoveryResolver = lambda item: None
            def resolve(item, *args):
                resolved.append(item['subtitle_language']);return item['url']
            self.q.sourcesResolve = resolve
            candidates = rows()
            second = copy.deepcopy(next(i for i in candidates if i['subtitle_language']==language))
            second['url'] += '-another'
            def run(title,url,meta,**kw):
                attempted.append(meta['subtitle']);return len(attempted)==2
            player = types.SimpleNamespace(player=lambda: types.SimpleNamespace(run=run))
            with patch.dict(sys.modules, {'resources.lib.player':player}):
                self.assertTrue(self.q.sourcesAutoplay(candidates+[second], 'Fixture', {}))
            self.assertEqual(attempted,[language,language])
            self.assertTrue(resolved)
            self.assertEqual(set(resolved), {language})

    def test_missing_subtitles_never_resolve_or_start_and_report_why(self):
        for setting, opposite, word in [('4','en','deutschen'),('5','de','englischen')]:
            self.settings['hosts.language'] = setting
            self.q._resolveAutoplayCandidates = Mock()
            only_wrong = [i for i in rows() if i['subtitle_language']==opposite]
            only_wrong += [dict(language='unknown',info='Sprache unbekannt'), dict(language='de',info='Deutsch')]
            self.assertFalse(self.q.sourcesAutoplay(only_wrong,'Fixture',{}))
            self.q._resolveAutoplayCandidates.assert_not_called()
            self.assertEqual(self.q.last_source_error,'subtitle_unavailable')
            self.q._telemetryEvent = lambda *a: None
            self.q._sourceTelemetryPayload = lambda *a: {}
            self.q.errorForSources('subtitle_unavailable')
            self.assertIn(word,self.control.infoDialog.call_args.args[0])

    def test_cache_survives_disk_reload_and_changes_with_subtitle_preference(self):
        args = ('Fixture',2026,'tt123',1,4,'Fixture','','Das erste Date','2026-07-27',[])
        key = self.q._sourceCacheKey(*args)
        # Published v10 key for these exact inputs/settings, before SUB identity.
        legacy = '7688aa2cc9a67783733c930026835cd950e2b168c1a4b92bb222359aaccb2efd'
        self.q._writeSourceCache(legacy,rows()[:1])
        self.assertNotEqual(key,legacy)
        self.assertIsNone(self.q._readSourceCache(key)[0])
        self.q._writeSourceCache(key,rows())
        self.assertEqual(self.q._readSourceCache(key)[0], rows())
        self.props.clear()
        self.assertEqual(self.q._readSourceCache(key)[0], rows())
        variants = []
        for value in ('0','4','5'):
            self.settings['hosts.language']=value
            variants.append(self.q._sourceCacheKey(*args))
        self.assertEqual(len(set(variants)),3)


if __name__ == '__main__':
    unittest.main()
