"""Domain discovery belongs to the provider search and not URL resolution."""
import ast
from pathlib import Path
import types
import unittest
from urllib.parse import quote_plus


class KinoxStartupTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[2] / 'sites/kinox.py'
        tree = ast.parse(path.read_text(encoding='utf-8'))
        definition = next(node for node in tree.body if isinstance(node, ast.ClassDef))
        self.requests = []

        def request(url, **kwargs):
            self.requests.append(url)
            return types.SimpleNamespace(request=lambda: '')

        namespace = dict(getSetting=lambda key: '', cRequestHandler=request, quote_plus=quote_plus,
                         cleantitle=types.SimpleNamespace(get=str.lower))
        exec(compile(ast.Module(body=[definition], type_ignores=[]), str(path), 'exec'), namespace)
        self.provider = namespace['source']()

    def test_creation_and_direct_resolve_do_not_make_http_requests(self):
        link = 'https://fixture.invalid/media.mp4'
        self.assertEqual(self.provider.resolve(link), link)
        self.assertEqual(self.requests, [])

    def test_search_retry_uses_the_refreshed_domain(self):
        calls = []

        def discover(check=False):
            calls.append(check)
            host = 'new.invalid' if check else 'old.invalid'
            return [host], 'https://' + host

        self.provider.getdomain = discover
        self.provider._parseSearchResults = lambda *args: []
        self.provider.run(['Audit'], 2026)
        self.assertEqual(calls, [False, True])
        self.assertEqual(self.requests, ['https://old.invalid/Search.html?q=Audit',
                                         'https://new.invalid/Search.html?q=Audit'])
