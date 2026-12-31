"""Regression tests for OHA's October 2026 switch to the manifest v2 API."""
import ast
import calendar
from functools import lru_cache
import gzip
import io
import json
import os
from pathlib import Path
import re
import tempfile
import time
import types
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import Mock
from urllib.parse import urlparse, urlunparse


SOURCE = Path(__file__).resolve().parents[2] / 'resources/lib/linear_tv.py'


class HTTPError(Exception):
    def __init__(self, response):
        self.response = response


class Reply:
    def __init__(self, data=None, status=200):
        self.data, self.status_code, self.closed = data, status, False

    def raise_for_status(self):
        if self.status_code >= 400:
            raise HTTPError(self)

    def json(self):
        return self.data

    def close(self):
        self.closed = True


class OhaProtocolTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix='xvault-oha-')
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        tree = ast.parse(SOURCE.read_text(encoding='utf-8-sig'))
        self.calls, self.replies = [], []
        def get(url, **kwargs):
            self.calls.append((url, kwargs))
            reply = self.replies.pop(0)
            if isinstance(reply, Exception):
                raise reply
            return reply
        progress = types.SimpleNamespace(create=lambda *a: None, update=lambda *a: None, close=lambda: None, iscanceled=lambda: False)
        scope = dict(calendar=calendar, lru_cache=lru_cache, gzip=gzip, io=io, ET=ET, tempfile=tempfile, re=re, os=os, json=json, time=time, urlparse=urlparse, urlunparse=urlunparse,
                     control=types.SimpleNamespace(addonProfilePath=folder.name, getSetting=lambda key, default='': default,
                                                  infoDialog=lambda *a, **k: None, progressDialog=progress, addonName='xVAULT'),
                     log_utils=types.SimpleNamespace(log=lambda *a: None, LOGINFO=1, LOGWARNING=2),
                     requests=types.SimpleNamespace(get=get))
        for node in tree.body:
            if isinstance(node, ast.Assign):
                try:
                    value = ast.literal_eval(node.value)
                except (ValueError, TypeError):
                    continue
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        scope[target.id] = value
        required = {'LOGO_COUNTRY_SUFFIXES', '_XMLTV_TIME_RE', '_EPG_DROP_RE'}
        expressions = [node for node in tree.body if isinstance(node, ast.Assign)
                       and any(isinstance(target, ast.Name) and target.id in required for target in node.targets)]
        exec(compile(ast.Module(body=expressions, type_ignores=[]), str(SOURCE), 'exec'), scope)
        defs = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))]
        exec(compile(ast.Module(body=defs, type_ignores=[]), str(SOURCE), 'exec'), scope)
        scope['CATALOG_FILE'] = str(self.folder / 'catalog.json')
        scope['_visible_channels'] = lambda channels: channels
        self.scope = scope

    def test_catalog_uses_get_country_filter_and_cursor(self):
        self.replies.append(Reply({'items': [], 'nextCursor': None}))
        self.scope['_catalog_page']('Germany', '300')
        url, options = self.calls[0]
        self.assertEqual(url, 'https://oha.to/live/catalog/live/channels.json')
        self.assertEqual(options['params'], {'filter[group]': 'Germany', 'cursor': '300'})

    def test_live_items_preserve_new_id_group_and_epg_identity(self):
        items = [{'type': 'live', 'id': '12345', 'name': 'ARD HD (1)', 'url': 'https://oha.to/live/play/12345', 'tags': ['Germany'], 'ids': {'tvg': 'DasErste.de'}},
                 {'type': 'iptv', 'id': 'old', 'url': 'https://oha.to/oha-iptv/play/old'}]
        channels = self.scope['_parse_catalog_items'](items)
        self.assertEqual(len(channels), 1)
        self.assertEqual(channels[0]['id'], '12345')
        self.assertEqual(channels[0]['group'], 'Germany')
        self.assertEqual(channels[0]['epg_id'], 'DasErste.de')

    def test_resolve_uses_new_endpoint_without_signature_ping(self):
        self.replies.append(Reply({'url': 'https://stream.example/live.m3u8', 'format': 'hls'}))
        self.assertEqual(self.scope['_resolve']('https://oha.to/live/play/12345'), 'https://stream.example/live.m3u8')
        self.assertEqual(self.calls[0][0], 'https://oha.to/live/resolve')
        self.assertEqual(self.calls[0][1]['params'], {'url': 'https://oha.to/live/play/12345'})
        self.assertEqual(len(self.calls), 1)

    def test_obsolete_play_urls_are_not_sent_to_new_resolver(self):
        self.assertEqual(self.scope['_resolve']('https://oha.to/oha-iptv/play/old'), '')
        self.assertFalse(self.calls)

    def test_404_switches_to_alternate_domain_and_closes_responses(self):
        first, second = Reply(status=404), Reply({'items': []})
        self.replies.extend([first, second])
        self.scope['_catalog_page']('Germany', None)
        self.assertTrue(self.calls[1][0].startswith('https://huhu.to/'))
        self.assertTrue(first.closed and second.closed)

    def test_authentication_error_does_not_loop_over_domains(self):
        response = Reply(status=401)
        self.replies.append(response)
        with self.assertRaises(HTTPError):
            self.scope['_catalog_page']('Germany', None)
        self.assertEqual(len(self.calls), 1)
        self.assertTrue(response.closed)

    def test_old_cache_is_invalid_even_when_recent(self):
        cache = {'source': 'oha.to', 'updated_at': time.time(), 'channels': [{'id': '123', 'url': 'https://oha.to/live/play/123'}]}
        self.assertFalse(self.scope['_cache_valid'](cache))
        cache['schema_version'] = 2
        self.assertTrue(self.scope['_cache_valid'](cache))
        cache['channels'][0]['url'] = 'https://oha.to/oha-iptv/play/123'
        self.assertFalse(self.scope['_cache_valid'](cache))

    def test_refresh_backs_up_legacy_cache_and_stores_protocol_version(self):
        path = Path(self.scope['CATALOG_FILE'])
        old = {'source': 'oha.to', 'channels': [{'id': 'old', 'name': 'ARD HD', 'url': 'https://oha.to/oha-iptv/play/old'}]}
        path.write_text(json.dumps(old), encoding='utf-8')
        self.scope['_download_catalog'] = lambda: [{'id': 'new', 'name': 'ARD HD', 'url': 'https://oha.to/live/play/new'}]
        channels = self.scope['_catalog'](force=True)
        self.assertEqual(json.loads(Path(str(path) + '.legacy-backup').read_text()), old)
        self.assertEqual(json.loads(path.read_text())['schema_version'], 2)
        self.assertEqual(self.scope['_channel_by_id'](channels, 'old')['id'], 'new')

    def test_download_failure_does_not_reuse_incompatible_legacy_cache(self):
        path = Path(self.scope['CATALOG_FILE'])
        path.write_text(json.dumps({'source': 'oha.to', 'channels': [{'id': 'old'}]}))
        self.scope['_download_catalog'] = lambda: []
        self.assertEqual(self.scope['_catalog'](force=True), [])

    def test_compatible_expired_cache_remains_available_when_offline(self):
        path = Path(self.scope['CATALOG_FILE'])
        channels = [{'id': '1', 'name': 'ARD', 'url': 'https://oha.to/live/play/1'}]
        path.write_text(json.dumps({'source': 'oha.to', 'schema_version': 2, 'updated_at': 0, 'channels': channels}))
        self.scope['_download_catalog'] = lambda: []
        result = self.scope['_catalog'](force=True)
        self.assertEqual(result[0]['id'], '1')

    def test_repeated_pagination_cursor_rejects_partial_catalog(self):
        self.scope['_catalog_page'] = lambda *a, **k: {'items': [], 'nextCursor': '300'}
        self.assertEqual(self.scope['_download_catalog'](), [])

    def test_primary_timeout_downloads_and_caches_complete_huhu_catalog(self):
        self.replies.extend([
            TimeoutError(),
            Reply({'items': [{'type': 'live', 'id': 'first', 'name': 'Das Erste',
                              'url': 'https://huhu.to/live/play/first', 'tags': ['Germany'],
                              'ids': {'tvg': 'DasErste.de'}}], 'nextCursor': 'huhu-page-2'}),
            Reply({'items': [{'type': 'live', 'id': 'second', 'name': 'ZDF',
                              'url': 'https://huhu.to/live/play/second', 'tags': ['Germany']}]}),
        ])
        channels = self.scope['_catalog']()
        self.assertEqual([row['id'] for row in channels], ['first', 'second'])
        self.assertEqual(channels[0]['epg_id'], 'DasErste.de')
        self.assertEqual(channels[0]['url'], 'https://huhu.to/live/play/first')
        self.assertEqual([url.split('/live/')[0] for url, _ in self.calls],
                         ['https://oha.to', 'https://huhu.to', 'https://huhu.to'])
        self.assertEqual(self.calls[2][1]['params'], {'filter[group]': 'Germany', 'cursor': 'huhu-page-2'})
        self.assertTrue(all(not options['allow_redirects'] and options['timeout'] <= 5 for _, options in self.calls))
        self.assertEqual(self.scope['_catalog'](), channels)
        self.assertEqual(len(self.calls), 3)

    def test_primary_cursor_is_never_reused_after_switch_to_huhu(self):
        self.replies.extend([
            Reply({'items': [{'type': 'live', 'id': 'incomplete', 'url': 'https://oha.to/live/play/incomplete'}],
                   'nextCursor': 'oha-page-2'}),
            Reply(status=503),
            Reply({'items': [{'type': 'live', 'id': 'complete', 'url': 'https://huhu.to/live/play/complete'}]}),
        ])
        channels = self.scope['_download_catalog']()
        self.assertEqual([row['id'] for row in channels], ['complete'])
        self.assertEqual(self.calls[1][1]['params']['cursor'], 'oha-page-2')
        self.assertEqual(self.calls[2][1]['params'], {'filter[group]': 'Germany'})

    def test_huhu_channel_uses_same_origin_resolver_and_rejects_unknown_origins(self):
        self.replies.append(Reply({'url': 'https://fixture.invalid/live.m3u8'}))
        huhu_url = 'https://huhu.to/live/play/first'
        self.assertEqual(self.scope['_resolve'](huhu_url), 'https://fixture.invalid/live.m3u8')
        self.assertEqual(self.calls[0][0], 'https://huhu.to/live/resolve')
        self.assertEqual(self.calls[0][1]['params'], {'url': huhu_url})
        for unsafe in ('https://unrelated.invalid/live/play/first', 'https://huhu.to/huhu-iptv/play/old',
                       'https://user@huhu.to/live/play/first', 'http://huhu.to/live/play/first'):
            self.assertEqual(self.scope['_resolve'](unsafe), '')
        self.assertEqual(len(self.calls), 1)

    def test_access_denial_does_not_fetch_the_huhu_catalog(self):
        for status in (403, 429, 451):
            with self.subTest(status=status):
                self.calls.clear()
                self.replies.append(Reply(status=status))
                self.assertEqual(self.scope['_download_catalog'](), [])
                self.assertEqual(len(self.calls), 1)

    def test_expired_catalog_budget_does_not_start_a_late_page_or_save_partial_data(self):
        clock = Mock(side_effect=[0, 0, 0, 36, 36])
        self.scope['time'] = types.SimpleNamespace(monotonic=clock)
        self.replies.append(Reply({'items': [{'type': 'live', 'id': 'first',
                                              'url': 'https://oha.to/live/play/first'}], 'nextCursor': '300'}))
        self.assertEqual(self.scope['_download_catalog'](), [])
        self.assertEqual(len(self.calls), 1)

    def test_ambiguous_names_do_not_remap_old_channel_ids(self):
        channels = [{'id': '1', 'name': 'ARD'}, {'id': '2', 'name': 'ARD'}]
        self.scope['_retain_channel_aliases'](channels, [{'id': 'old', 'name': 'ARD'}])
        self.assertIsNone(self.scope['_channel_by_id'](channels, 'old'))


    def test_epg_accepts_plain_and_compressed_xml_with_namespaces(self):
        now = int(time.time())
        start = time.strftime('%Y%m%d%H%M%S +0000', time.gmtime(now - 300))
        stop = time.strftime('%Y%m%d%H%M%S +0000', time.gmtime(now + 600))
        xml = f'''<tv xmlns="urn:xmltv">
        <channel id="ARD.de"><display-name>Das Erste</display-name>
          <icon src="https://example.test/ard.png"/></channel>
        <programme channel="ARD.de" start="{start}" stop="{stop}">
          <title>Nachrichten</title><sub-title>Abendausgabe</sub-title><desc>Deutschland</desc></programme>
        <programme channel="ARD.de" start="20200101000000 +0000" stop="20200101003000 +0000">
          <title>Alt</title></programme>
        </tv>'''.encode()
        for raw in (xml, gzip.compress(xml)):
            data = self.scope['_parse_epg'](raw)
            self.assertEqual(data['alias_to_id']['daserste'], 'ARD.de')
            self.assertEqual(data['channels']['ARD.de']['logos'], ['https://example.test/ard.png'])
            self.assertEqual(data['programmes']['ARD.de'], [
                dict(title='Nachrichten', subtitle='Abendausgabe', desc='Deutschland',
                     start=now - 300, stop=now + 600)])

    def test_channel_listing_uses_one_logo_lookup_even_when_unavailable(self):
        channels = [{'name': 'Das Erste', 'id': 'a'}, {'name': 'Zweites', 'id': 'b'}]
        self.scope.update(_handle=lambda: 1, _epg_enabled=lambda: False, _add_folder=Mock(), _end=Mock(),
                          _logo_data=Mock(return_value={}), _url=Mock(return_value='plugin://test'),
                          _load_favorites=Mock(return_value=[{'id': 'old', 'legacy_ids': ['a']}]))
        added = []
        self.scope['control'].item = Mock(side_effect=lambda *a, **k: Mock())
        self.scope['control'].addItem = lambda handle, url, item, folder: added.append(item)
        self.scope['control'].sortLabel = Mock()
        self.scope['_show_channels'](channels, 'Test')
        self.scope['_logo_data'].assert_called_once_with()
        self.scope['_load_favorites'].assert_called_once_with()
        self.assertIn('entfernen', added[0].addContextMenuItems.call_args.args[0][0][0])
        self.assertIn('hinzufügen', added[1].addContextMenuItems.call_args.args[0][0][0])
        for item in added:
            item.setArt.assert_not_called()

    def test_failed_json_write_preserves_previous_cache(self):
        path = self.folder / 'existing.json'
        old = '{"channels": ["existing"]}'
        path.write_text(old)
        with self.assertRaises(TypeError):
            self.scope['_write_json'](str(path), {'channels': ['new', object()]})
        self.assertEqual(path.read_text(), old)
        self.assertFalse(list(self.folder.glob('*.tmp')))


if __name__ == '__main__':
    unittest.main()
