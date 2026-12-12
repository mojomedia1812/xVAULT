"""Regressions for complete transfers and Python 3 pyLoad requests."""

import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import Mock, patch
from urllib.parse import parse_qs, quote_plus, urlsplit

ROOT = Path(__file__).resolve().parents[2]


def load(name, modules):
    spec = importlib.util.spec_from_file_location('xvault_' + Path(name).stem, ROOT / name)
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, modules):
        spec.loader.exec_module(module)
    return module


class Response(io.BytesIO):
    def __init__(self, data, status=200, **headers):
        super().__init__(data)
        self.status = status
        self.headers = headers

    def getcode(self):
        return self.status


class DownloadTests(unittest.TestCase):
    def setUp(self):
        self.monitor = types.SimpleNamespace(abortRequested=lambda: False, waitForAbort=lambda _: False)
        self.dialog = Mock()
        self.dialog.yesno.return_value = True
        self.downloader = load('resources/lib/downloader.py', {
            'xbmc': types.SimpleNamespace(Monitor=lambda: self.monitor),
            'xbmcgui': types.SimpleNamespace(Dialog=lambda: self.dialog),
            'xbmcvfs': types.SimpleNamespace(File=lambda path, _: open(path, 'wb'),
                                             exists=lambda path: Path(path).exists(),
                                             delete=lambda path: Path(path).unlink()),
        })
        self.downloader.done = Mock()

    def test_exact_range_finishes_and_closes_both_responses(self):
        initial = Response(b'abc', **{'Content-Length': '6', 'Accept-Ranges': 'bytes', 'ETag': '"media"'})
        retry = Response(b'def', 206, **{'Content-Range': 'bytes 3-5/6'})
        self.downloader.getResponse = Mock(side_effect=[initial, retry])
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder) / 'movie.mp4'
            url = 'https://fixture.invalid/movie.mp4'
            self.downloader.doDownload(quote_plus(url), quote_plus(str(dest)), 'Movie', '', quote_plus('{}'))
            self.assertEqual(dest.read_bytes(), b'abcdef')
            self.downloader.done.assert_called_once_with('Movie', str(dest), True)
            self.downloader.getResponse.assert_called_with(url, {}, 3, '"media"')
            self.assertEqual(list(Path(folder).iterdir()), [dest])
        self.assertTrue(initial.closed)
        self.assertTrue(retry.closed)

    def test_incomplete_or_conflicting_retry_preserves_previous_file(self):
        for retry in (None, Response(b'yy', 206, **{'Content-Range': 'bytes 998-999/1000'}),
                      Response(b'z', 206, **{'Content-Range': 'bytes 999-999/1000', 'ETag': '"changed"'})):
            with self.subTest(retry=retry), tempfile.TemporaryDirectory() as folder:
                self.downloader.done.reset_mock()
                initial = Response(b'x' * 999, **{'Content-Length': '1000', 'Accept-Ranges': 'bytes', 'ETag': '"media"'})
                responses = iter([initial, retry])
                self.downloader.getResponse = Mock(side_effect=lambda *_: next(responses, None))
                dest = Path(folder) / 'movie.mp4'
                dest.write_bytes(b'previous movie')
                self.downloader.doDownload('https://fixture.invalid/movie.mp4', quote_plus(str(dest)), 'Movie', '', '{}')
                self.assertEqual(dest.read_bytes(), b'previous movie')
                self.assertEqual(list(Path(folder).iterdir()), [dest])
                self.downloader.done.assert_called_once_with('Movie', str(dest), False)
                self.assertTrue(initial.closed)
                if retry is not None:
                    self.assertTrue(retry.closed)

    def test_ignored_range_or_missing_validator_restarts_without_appending(self):
        for validator, expected_offset in (({}, 0), ({'ETag': '"known"'}, 3)):
            with self.subTest(validator=validator), tempfile.TemporaryDirectory() as folder:
                self.downloader.done.reset_mock()
                initial = Response(b'old', **{'Content-Length': '6', 'Accept-Ranges': 'bytes', **validator})
                full = Response(b'newest', **{'Content-Length': '6'})
                self.downloader.getResponse = Mock(side_effect=[initial, full])
                dest = Path(folder) / 'movie.mp4'
                self.downloader.doDownload('https://fixture.invalid/movie.mp4', quote_plus(str(dest)), 'Movie', '', '{}')
                self.assertEqual(dest.read_bytes(), b'newest')
                self.assertEqual(self.downloader.getResponse.call_args.args[2], expected_offset)
                self.assertTrue(initial.closed)
                self.assertTrue(full.closed)

    def test_dialog_cancel_closes_initial_response_without_creating_file(self):
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder) / 'movie.mp4'
            self.dialog.yesno.return_value = False
            initial = Response(b'abc', **{'Content-Length': '3'})
            self.downloader.getResponse = Mock(return_value=initial)
            self.downloader.doDownload('https://fixture.invalid/movie.mp4', quote_plus(str(dest)), 'Movie', '', '{}')
            self.assertTrue(initial.closed)
            self.assertEqual(list(Path(folder).iterdir()), [])


class PyLoadTests(unittest.TestCase):
    def test_login_and_package_keep_url_and_credentials_in_their_fields(self):
        config = {'pyload_host': 'https://fixture.invalid', 'pyload_port': '8000',
                  'pyload_user': 'user', 'pyload_passwd': 'test & pass'}
        control = types.SimpleNamespace(getSetting=config.__getitem__, infoDialog=Mock())
        module = load('resources/lib/handler/pyLoadHandler.py', {
            'xbmc': types.SimpleNamespace(LOGINFO=1, log=Mock()),
            'resources.lib.control': control,
        })
        replies = [Response(b'"token"'), Response(b'3')]
        module.urlopen = Mock(side_effect=replies)
        url = 'https://fixture.invalid/m?a=1&b=2'
        module.cPyLoadHandler().sendToPyLoad('Titel', url)
        first, second = module.urlopen.call_args_list
        self.assertEqual(first.args[0].full_url, 'https://fixture.invalid:8000/api/login')
        self.assertEqual(parse_qs(first.args[0].data.decode('utf-8')),
                         {'username': ['user'], 'password': ['test & pass']})
        query = parse_qs(urlsplit(second.args[0].full_url).query)
        self.assertEqual(json.loads(query['links'][0]), [url])
        self.assertEqual(second.args[0].get_header('Cookie'), 'beaker.session.id=token')
        self.assertTrue(all(call.kwargs['timeout'] == 10 for call in (first, second)))
        self.assertTrue(all(response.closed for response in replies))
        control.infoDialog.assert_called_once_with('Link gesendet', heading='PyLoad', icon='INFO')
