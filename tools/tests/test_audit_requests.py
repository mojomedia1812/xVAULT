"""Request lifetimes and cache data are isolated from unrelated provider calls."""

import hashlib
from http.cookiejar import Cookie, LWPCookieJar
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
from pathlib import Path
import socket
import sys
import tempfile
import threading
import types
import unittest
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[2]


class RequestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def do_GET(self):
                body = b'fresh response'
                self.send_response(200)
                self.send_header('Content-Length', str(len(body)))
                self.send_header('Set-Cookie', 'token=%s; Max-Age=3600; Path=/' % self.path.rsplit('/', 1)[-1])
                self.end_headers()
                self.wfile.write(body)

        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        cls.worker = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.worker.start()
        cls.url = 'http://127.0.0.1:%s' % cls.server.server_port

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.worker.join()

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        spec = importlib.util.spec_from_file_location('xvault_request_fixture', ROOT / 'resources/lib/requestHandler.py')
        self.module = importlib.util.module_from_spec(spec)
        def get_setting(key, default=''):
            return {'bypassDNSlock.enabled': 'false', 'requestTimeout': '2'}.get(key, default)
        modules = {
            'xbmcgui': types.ModuleType('xbmcgui'),
            'xbmc': types.ModuleType('xbmc'),
            'xbmcaddon': types.ModuleType('xbmcaddon'),
            'certifi': types.SimpleNamespace(where=lambda: None),
            'resources.lib.control': types.SimpleNamespace(dataPath=str(self.folder), addonName='xVAULT',
                                                          getSetting=get_setting, quote_plus=str),
            'resources.lib.tools': types.SimpleNamespace(logger=Mock()),
        }
        with patch.dict(sys.modules, modules):
            spec.loader.exec_module(self.module)

    def test_second_reply_updates_cookie_jar_without_global_socket_change(self):
        old_timeout = socket.getdefaulttimeout()
        self.addCleanup(socket.setdefaulttimeout, old_timeout)
        for path in ('/first', '/second'):
            handler = self.module.cRequestHandler(self.url + path, caching=False)
            self.assertEqual(socket.getdefaulttimeout(), old_timeout)
            self.assertEqual(handler.request(), 'fresh response')
        jar = LWPCookieJar(handler._cookiePath)
        jar.load()
        self.assertEqual([(cookie.name, cookie.value) for cookie in jar], [('token', 'second')])
        self.assertEqual(len(list((self.folder / 'cookies').iterdir())), 1)

    def test_corrupt_html_cache_falls_back_to_requests_and_is_replaced(self):
        handler = self.module.cRequestHandler(self.url + '/cache')
        cache_dir = self.folder / 'htmlcache'
        cache_dir.mkdir(exist_ok=True)
        name = hashlib.md5(handler.getRequestUri().encode('utf-8')).hexdigest()
        file = cache_dir / name
        file.write_bytes(b'\xff')
        self.assertEqual(handler.request(), 'fresh response')
        self.assertEqual(file.read_text(encoding='utf-8'), 'fresh response')
        self.assertEqual(list(cache_dir.iterdir()), [file])

    def test_explicit_cookie_can_create_or_repair_cookie_file(self):
        handler = self.module.cRequestHandler(self.url)
        handler.ignoreDiscard(True)
        path = Path(handler._cookiePath)
        for value in ('first', 'after-corruption'):
            cookie = Cookie(0, 'token', value, None, False, '127.0.0.1', False, False,
                            '/', True, False, None, True, None, None, {})
            handler.setCookie(cookie)
            self.assertEqual(handler.getCookie('token').value, value)
            path.write_bytes(b'not a cookie file')

    def test_tls_contexts_reused_without_sharing_verification_state(self):
        secure = self.module._tls_context(True)
        legacy = self.module._tls_context(False)
        self.assertIsNot(secure, legacy)
        self.assertTrue(secure.check_hostname)
        self.assertFalse(legacy.check_hostname)
        self.assertIs(self.module._tls_context(True), secure)
        self.assertIs(self.module._tls_context(False), legacy)
