import base64
import codecs
import json
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from resources.lib import voe_resolution as voe
from resources.lib.source_failures import SourceFailure


PAGE = 'https://player.example/e/item'
LOADER = 'https://player.example/js/loader.abc123.js'
HLS = 'https://media.example/original.m3u8'
MP4 = 'https://media.example/original.mp4'


def _encoded_config(data):
    reversed_config = base64.b64encode(json.dumps(data).encode()).decode()[::-1]
    shifted = ''.join(chr(ord(char) + 3) for char in reversed_config)
    return codecs.encode(base64.b64encode(shifted.encode()).decode(), 'rot_13')


def _embed(data):
    packed = json.dumps([_encoded_config(data)])
    return (f'<script type="application/json">{packed}</script>\n'
            '<script>window.playerReady = false;</script>\n'
            '<script src="https://elsewhere.example/ad.js"></script>\n'
            '<script defer src="/js/loader.abc123.js"></script>')


class _Response:
    headers = {}
    status_code = 200

    def __init__(self, url, body):
        self.url = url
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def raise_for_status(self):
        pass

    def iter_content(self, chunk_size):
        yield self.body.encode()


class _Session:
    def __init__(self, responses):
        self.responses = responses
        self.requests = []

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def get(self, url, **kwargs):
        self.requests.append(url)
        return _Response(url, self.responses[url])


class VoeResolutionTests(unittest.TestCase):
    def test_extracts_the_player_data_across_intervening_scripts(self):
        data = {'source': HLS}
        packed, loader = voe._player_config(_embed(data), PAGE)
        self.assertEqual(loader, LOADER)
        self.assertEqual(voe._decode(packed, "['!!']"), data)

    def test_previous_adjacent_decoder_script_is_still_supported(self):
        packed = json.dumps([_encoded_config({'source': HLS})])
        html = f"""<script type='application/json'>{packed}</script><script src="/js/dec.123.js"></script>"""
        self.assertEqual(voe._player_config(html, PAGE)[1], 'https://player.example/js/dec.123.js')

    def test_follows_embed_redirect_and_uses_player_source_not_disallowed_download(self):
        redirect = 'https://voe.example/e/item'
        session = _Session({
            redirect: f'<script>window.location.href = "{PAGE}";</script>',
            PAGE: _embed({'source': HLS, 'direct_access_url': MP4, 'direct_access_allowed': False}),
            LOADER: "var markers=['!!'];",
        })
        with patch.dict(sys.modules, requests=SimpleNamespace(Session=lambda: session)), \
                patch.object(voe, 'is_media_stream', return_value=True) as verify:
            stream = voe.resolve(redirect, check_stream=True)
        self.assertEqual(session.requests, [redirect, PAGE, LOADER])
        self.assertEqual(stream.split('|')[0], HLS)
        self.assertIn('Referer=https%3A%2F%2Fplayer.example%2Fe%2Fitem', stream)
        verify.assert_called_once()

    def test_tries_another_public_representation_of_the_same_upload(self):
        session = _Session({PAGE: _embed({'source': HLS, 'file': MP4}), LOADER: "var markers=['!!'];"})
        with patch.dict(sys.modules, requests=SimpleNamespace(Session=lambda: session)), \
                patch.object(voe, 'is_media_stream', side_effect=[False, True]) as verify:
            stream = voe.resolve(PAGE, check_stream=True)
        self.assertEqual(stream.split('|')[0], MP4)
        self.assertEqual(verify.call_count, 2)

    def test_does_not_attempt_to_solve_a_browser_verification(self):
        session = _Session({PAGE: '<altcha-widget challenge="/test"></altcha-widget>'})
        with patch.dict(sys.modules, requests=SimpleNamespace(Session=lambda: session)):
            with self.assertRaises(SourceFailure) as error:
                voe.resolve(PAGE, check_stream=True)
        self.assertEqual(error.exception.reason, 'access')
        self.assertEqual(session.requests, [PAGE])
