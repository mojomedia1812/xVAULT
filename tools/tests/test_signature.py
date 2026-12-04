"""Signature plays once per Kodi process, only in the visible xVAULT root."""
import ast
import os
from pathlib import Path
import uuid
from urllib.parse import parse_qs, urlsplit
import time
import types
import unittest
from unittest.mock import Mock
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]


class SignatureTests(unittest.TestCase):
    def setUp(self):
        self.properties = {}
        self.path = 'plugin://plugin.video.xvault/'
        self.window = 'videos'
        self.target = ''
        self.enabled = 'true'
        self.active = False
        self.plays = []
        owner = self
        class Player:
            def isPlaying(self): return owner.active
            def play(self, path, item):
                owner.plays.append(path)
                self.onPlayBackEnded()
        control = types.SimpleNamespace(
            window=types.SimpleNamespace(getProperty=lambda k: self.properties.get(k, ''),
                                         setProperty=self.properties.__setitem__,
                                         clearProperty=lambda k: self.properties.pop(k, None)),
            infoLabel=lambda label: self.path if label == 'Container.FolderPath' else self.target,
            condVisibility=lambda query: query == 'Window.IsActive(%s)' % self.window,
            getSetting=lambda *a: self.enabled, addonPath=str(ROOT), item=Mock())
        tree = ast.parse((ROOT / 'resources/lib/signature.py').read_text(encoding='utf8'))
        tree.body = [node for node in tree.body if not isinstance(node, (ast.Import, ast.ImportFrom))]
        scope = dict(os=os, uuid=uuid, parse_qs=parse_qs, urlsplit=urlsplit, time=time, control=control, log_utils=Mock(),
                     xbmc=types.SimpleNamespace(Player=Player, Monitor=lambda: Mock()))
        exec(compile(tree, 'signature.py', 'exec'), scope)
        self.module = types.SimpleNamespace(**scope)

    def test_setting_is_in_quickstart_enabled_by_default_and_video_is_bundled(self):
        root = ET.parse(ROOT / 'resources/settings.xml').getroot()
        setting = root.find("category[@label='Schnellstart']/setting[@id='signature.enabled']")
        self.assertEqual(setting.get('label'), 'Signature')
        self.assertEqual(setting.get('default'), 'true')
        self.assertTrue((ROOT / 'resources/media/signature.mp4').is_file())

    def arm(self, folder='addons://sources/video/', target='plugin://plugin.video.xvault/', window='videos'):
        self.path, self.target, self.window = folder, target, window
        return self.module.capture_start()

    def play_request(self):
        request = self.arm()
        self.path, self.window = 'plugin://plugin.video.xvault/', 'videos'
        return self.module.play_on_start(request)

    def test_deliberate_launch_plays_once_and_same_request_is_consumed(self):
        request = self.arm()
        self.assertTrue(request)
        self.path = 'plugin://plugin.video.xvault/'
        self.assertTrue(self.module.play_on_start(request))
        self.assertFalse(self.module.play_on_start(request))
        self.assertFalse(self.module.play_on_start())
        self.assertEqual(len(self.plays), 1)

    def test_favourites_return_and_empty_containers_never_authorize_intro(self):
        self.assertTrue(self.play_request())
        for window, path, target in [
            ('favouritesbrowser', 'favourites://', 'plugin://plugin.video.xvault/'),
            ('videos', 'favourites://', 'plugin://plugin.video.xvault/'),
            ('videos', '', ''),
            ('videos', 'plugin://plugin.video.xvault/', 'plugin://plugin.video.xvault/'),
            ('home', 'plugin://plugin.video.xvault/', 'plugin://plugin.video.xvault/'),
            ('videos', 'plugin://other.addon/', 'plugin://plugin.video.xvault/')]:
            with self.subTest(window=window, path=path):
                request = self.arm(path, target, window)
                self.assertEqual(request, '')
                self.assertFalse(self.module.play_on_start(request))
        self.assertEqual(len(self.plays), 1)

    def test_close_and_reopen_stays_silent_until_kodi_restarts(self):
        self.assertTrue(self.play_request())
        self.assertFalse(self.play_request())
        self.assertEqual(len(self.plays), 1)
        # Kodi's window properties disappear with its process, not on add-on exit.
        self.properties.clear()
        self.assertTrue(self.play_request())
        self.assertEqual(len(self.plays), 2)

    def test_subfolder_favourites_and_other_addons_are_not_launch_targets(self):
        for target in ['plugin://plugin.video.xvault/?action=seasons',
                       'plugin://plugin.video.xvault/?action=root&sysmeta=data',
                       'plugin://plugin.video.xvault.fake/',
                       'favourites://ActivateWindow(...)', '', 'addons://sources/video/other.addon']:
            request = self.arm(target=target)
            self.path = target
            self.assertFalse(self.module.play_on_start(request))

    def test_addon_browser_and_home_root_targets(self):
        self.assertTrue(self.arm(target='plugin://plugin.video.xvault/?content_type=video'))
        self.assertTrue(self.arm(target='addons://user/plugin.video.xvault', window='addonbrowser'))
        self.assertTrue(self.arm(folder='', target='plugin://plugin.video.xvault/?action=root', window='home'))
        self.assertTrue(self.arm(folder='', target='addons://user/plugin.video.xvault', window='home'))

    def test_launcher_labels_are_not_required_for_first_visible_root(self):
        request = self.arm(folder='', target='', window='videos')
        self.assertTrue(request)
        self.path = 'plugin://plugin.video.xvault/?content_type=video'
        self.assertTrue(self.module.play_on_start(request))

    def test_background_directory_does_not_consume_first_visible_open(self):
        request = self.arm()
        self.assertFalse(self.module.play_on_start(request))
        self.assertNotIn(self.module.SESSION, self.properties)
        self.assertTrue(self.play_request())

    def test_disabled_or_existing_player_is_never_replaced(self):
        self.enabled = 'false'
        self.assertFalse(self.play_request())
        self.assertNotIn(self.module.SESSION, self.properties)
        self.enabled, self.active = 'true', True
        self.assertFalse(self.play_request())
        self.assertNotIn(self.module.SESSION, self.properties)
        self.assertEqual(self.plays, [])

    def test_overlapping_requests_still_play_only_once(self):
        first = self.arm()
        latest = self.arm()
        self.path = 'plugin://plugin.video.xvault/'
        self.assertFalse(self.module.play_on_start(first))
        self.assertTrue(self.module.play_on_start(latest))
        self.assertFalse(self.play_request())
        self.assertEqual(len(self.plays), 1)

    def test_background_request_without_authorized_launch_does_not_play(self):
        self.window = 'home'
        self.assertFalse(self.module.play_on_start())
        self.assertEqual(self.properties, {})
        request = self.arm()
        self.window = 'home'
        self.assertFalse(self.module.play_on_start(request))
        self.assertNotIn(self.module.REQUEST, self.properties)

    def test_running_fullscreen_and_visualisation_never_arm(self):
        self.properties[self.module.RUNNING] = 'true'
        self.assertFalse(self.arm())
        self.properties.clear()
        for window in ('fullscreenvideo', 'visualisation', 'favouritesbrowser'):
            request = self.arm(window=window)
            self.assertFalse(self.module.play_on_start(request))
            self.assertNotIn(self.module.SESSION, self.properties)

    def test_capture_is_before_root_build_and_play_uses_request(self):
        source = (ROOT / 'default.py').read_text(encoding='utf8')
        self.assertLess(source.index('signature.capture_start()'), source.index('navigator.navigator().root()'))
        self.assertIn('signature.play_on_start(_signature_request)', source)
        self.assertNotIn('signature.start_monitor()', (ROOT / 'service.py').read_text(encoding='utf8'))

    def test_stop_callback_and_failure_are_local_to_intro(self):
        player = self.module.SignaturePlayer()
        player.onPlayBackStopped()
        self.assertTrue(player.finished)
        self.module.control.item.side_effect = OSError('fixture')
        self.assertFalse(self.play_request())
        self.assertNotIn(self.module.RUNNING, self.properties)
        self.assertNotIn(self.module.SESSION, self.properties)


if __name__ == '__main__':
    unittest.main()
