import ast
from http.cookiejar import LWPCookieJar
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import socket
import tempfile
import threading
import time
import types
import unittest
from unittest.mock import Mock
from urllib.parse import urlparse
from urllib.error import HTTPError
from urllib.request import Request, build_opener

from resources.lib.provider_urls import http_url
from resources.lib.source_failures import browser_challenge

ROOT = Path(__file__).resolve().parents[2]


class BoundedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                if self.path == '/error':
                    self.send_error(403)
                    return
                body = b'{"ok":true}' if self.path != '/big' else b'x' * 1000
                self.send_response(200)
                self.send_header('Content-Length', str(len(body)))
                self.end_headers()
                try:
                    for b in body:
                        self.wfile.write(bytes([b]))
                        self.wfile.flush()
                        if self.path == '/slow':
                            time.sleep(0.1)
                except (OSError, ConnectionError):
                    pass
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        cls.server.daemon_threads = True
        cls.worker = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.worker.start()
        cls.url = 'http://127.0.0.1:%s' % cls.server.server_port

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.worker.join()

    def request(self, path, **options):
        tree = ast.parse((ROOT / 'resources/lib/requestHandler.py').read_text(encoding='utf8'))
        cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'cRequestHandler')
        cls.body = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == 'request_bounded']
        scope = dict(time=time, LWPCookieJar=LWPCookieJar, Request=Request, urlparse=urlparse, HTTPError=HTTPError)
        exec(compile(ast.Module(body=[cls], type_ignores=[]), 'requestHandler.py', 'exec'), scope)
        req = scope['cRequestHandler']()
        with tempfile.TemporaryDirectory() as folder:
            req._cookiePath = str(Path(folder) / 'cookies')
            req._sUrl = self.url + path
            req._headerEntries = {}
            req._cRequestHandler__getDnsOverride = lambda: None
            req._cRequestHandler__getOpener = lambda *args: build_opener()
            return req.request_bounded(**options)

    def test_real_http_reply_and_http_error(self):
        self.assertEqual(json.loads(self.request('/ok')), {'ok': True})
        from urllib.error import HTTPError
        with self.assertRaises(HTTPError):
            self.request('/error')

    def test_slow_trickle_has_total_budget_not_just_idle_timeout(self):
        start = time.monotonic()
        with self.assertRaises(TimeoutError):
            self.request('/slow', budget=0.2, timeout=0.5)
        self.assertLess(time.monotonic() - start, 1.5)

    def test_cancellation_and_response_size_are_bounded(self):
        with self.assertRaises(TimeoutError):
            self.request('/ok', cancelled=lambda: True)
        with self.assertRaises(ValueError):
            self.request('/big', limit=30)

    def oha_scope(self, request):
        tree = ast.parse((ROOT / 'sites/huhu.py').read_text(encoding='utf8'))
        nodes = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.Import))]
        from urllib.error import HTTPError, URLError
        scope = dict(cRequestHandler=request, getSetting=lambda key: '', KODI_AVAILABLE=False,
                     HTTPError=HTTPError, URLError=URLError, http_url=http_url, browser_challenge=browser_challenge,
                     URL_SOURCE='https://fixture.test/%s/%s.json', URL_RESOLVE='https://fixture.test/?url=%s',
                     URL_MAIN='https://fixture.test/', DOMAIN='fixture.test', urlparse=urlparse)
        exec(compile(ast.Module(body=nodes, type_ignores=[]), 'huhu.py', 'exec'), scope)
        return scope

    def test_oha_uses_uncached_verified_bounded_api_requests(self):
        calls = []
        def request(url, **kwargs):
            calls.append(kwargs)
            return types.SimpleNamespace(addHeaderEntry=lambda *a: None, getResponseHeader=dict,
                request_bounded=lambda **kw: (calls.append(kw) or '{"sources":[]}'))
        scope = self.oha_scope(request)
        scope['_request_json']('https://fixture.test/api')
        self.assertFalse(calls[0]['caching'])
        self.assertTrue(calls[0]['ssl_verify'])
        self.assertFalse(calls[0]['follow_redirects'])
        self.assertEqual(calls[1]['budget'], 12)
        scope['getSetting'] = lambda key: 'false'
        self.assertIsNone(scope['_request_json']('https://fixture.test/api'))
        self.assertEqual(len(calls), 2)

    def test_oha_missing_title_is_not_an_index_outage(self):
        api = 'https://fixture.test/api'
        missing = HTTPError(api, 404, 'Not found', {}, None)
        missing.close()
        bounded = Mock(side_effect=missing)
        scope = self.oha_scope(Mock(return_value=types.SimpleNamespace(request_bounded=bounded)))
        self.assertIsNone(scope['_request_json'](api))
        bounded.side_effect = TimeoutError('request timed out')
        with self.assertRaises(scope['ProviderNetworkError']) as failed:
            scope['_request_json'](api)
        self.assertEqual((failed.exception.xvault_provider_reason, failed.exception.xvault_provider_ttl), ('timeout', 60))

    def test_oha_drops_malformed_links_and_preserves_a_valid_alternative(self):
        scope = self.oha_scope(Mock())
        url = 'https://hoster.test/video?query=a%20b&token=z%2Bw|User-Agent=fixture+agent'
        scope['make_request'] = lambda _: {'sources': [{'url': 'https://https//hoster.test/invalid'},
                                                       {'url': 'https://hoster.test/invalid|User-Agent=bad%0d%0a'},
                                                       {'url': url, 'name': 'VOE'}]}
        self.assertEqual([item['url'] for item in scope['source']().run([], 2026, imdb='tt0000001')], [url])
        scope['_request_json'] = lambda *a: {'url': 'https://https//hoster.test/bad'}
        self.assertEqual(scope['source']().resolve(url), url)

    def test_oha_api_never_follows_a_redirect_from_a_json_endpoint(self):
        api = 'https://fixture.test/api'
        redirect = HTTPError(api, 301, 'Moved', {'Location': 'https://different.test/'}, None)
        redirect.close()
        bounded = Mock(side_effect=redirect)
        request = Mock(return_value=types.SimpleNamespace(request_bounded=bounded))
        scope = self.oha_scope(request)
        with self.assertRaisesRegex(scope['ProviderNetworkError'], 'HTTP 301'):
            scope['_request_json'](api)
        request.assert_called_once()
        self.assertFalse(request.call_args.kwargs['follow_redirects'])

    def resolve_oha(self, instance, item, disabled=False):
        tree = ast.parse((ROOT / 'resources/lib/sources.py').read_text(encoding='utf8'))
        cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'sources')
        method = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == 'sourcesResolve')
        scope = {'control': types.SimpleNamespace(getSetting=lambda key: 'false' if disabled else 'true'),
                 'log_utils': Mock(), 'PROVIDER_ERROR_TTL': 300}
        exec(compile(ast.Module(body=[method], type_ignores=[]), 'sources.py', 'exec'), scope)
        return scope['sourcesResolve'](instance, item)

    def test_disabled_oha_cannot_be_resolved_from_an_old_source_context(self):
        item = dict(url='https://fixture.test/old', provider='huhu', direct=False)
        self.assertIsNone(self.resolve_oha(types.SimpleNamespace(), item, disabled=True))

    def test_oha_lookup_backoff_leaves_an_existing_external_hoster_playable(self):
        failure = self.oha_scope(Mock())['ProviderNetworkError']('timeout', 60)
        for backoff in ('index', 'resolve', None):
            item = dict(url='https://hoster.test/video|User-Agent=fixture+agent', provider='huhu', source='Fixture', direct=False)
            play_url = 'https://media.test/fixture.m3u8'
            call = Mock()
            call.resolve.side_effect = failure
            instance = Mock(sourceDict=[('huhu', call)])
            blocked_key = {'index': 'huhu', 'resolve': 'huhu:resolve'}.get(backoff)
            instance._readSourceCachePayload.return_value = {'provider_health': {blocked_key: {}}} if blocked_key else {}
            instance._filterTemporarilyBlockedHosters.return_value = [item]
            instance._isKnownHosterUrl.return_value = True
            instance._normalizeResolverUrl.side_effect = lambda url, _item: url
            instance._resolveVoeDirect.return_value = play_url
            instance._isUsableResolvedUrl.return_value = True
            self.assertEqual(self.resolve_oha(instance, item), play_url)
            self.assertEqual(call.resolve.call_count, int(not backoff))
            if backoff:
                instance._markProviderTemporarilyBlocked.assert_not_called()
            else:
                instance._markProviderTemporarilyBlocked.assert_called_once_with('huhu:resolve', 'timeout', 60)


if __name__ == '__main__':
    unittest.main()
