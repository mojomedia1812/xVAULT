"""Verify that returning from personal playback preserves Kodi's menu history."""

import ast
import sys
import types
import unittest
from unittest.mock import Mock, patch

from resources import lib as resources_lib
from tools.tests.test_personal import ROOT, load


ADDON_URL = 'plugin://plugin.video.xvault/'
SERIES_SECTIONS = ('seriesRadar', 'personalNext')


class PersonalNavigationTests(unittest.TestCase):
    def setUp(self):
        self.control = Mock()
        self.control.addonId = 'plugin.video.xvault'
        self.personal = load('personal_navigation_test', 'resources/lib/personal.py', {
            'resources.lib.control': self.control,
            'resources.lib.watch_progress': types.ModuleType('resources.lib.watch_progress'),
        })
        methods = {'_restorePersonalSeriesContainer', '_runDeferredNavigationRestore'}
        source = ROOT / 'resources/lib/player.py'
        tree = ast.parse(source.read_text(encoding='utf-8'))
        cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'player')
        cls.bases = []
        cls.body = [node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name in methods]
        scope = {'control': self.control, 'personal': self.personal, 'log_utils': Mock(),
                 'ANDROID_NAVIGATION_RESTORE_DELAY': 8, 'CONTAINER_IDLE_TIMEOUT': 18}
        exec(compile(ast.Module(body=[cls], type_ignores=[]), str(source), 'exec'), scope)
        self.player = scope['player']()
        self.player._hasPlaybackOwnership = Mock(return_value=True)
        self.player._isAndroidPlatform = Mock(return_value=False)
        self.player._waitForContainerNavigationIdle = Mock(return_value=True)
        self.player.parentDir = Mock()
        self.player.isdebug = False
        self.player.restore_position_pending = False
        patcher = patch.dict(sys.modules, {'resources.lib.personal': self.personal})
        patcher.start()
        self.addCleanup(patcher.stop)
        patcher = patch.object(resources_lib, 'personal', self.personal, create=True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def playback(self, section, path):
        self.player.meta = {'_xvault_personal_section': section}
        self.player.container_path = ADDON_URL + '?action=' + section
        self.player.restore_navigation_pending = True
        self.control.getInfoLabel.return_value = path
        self.control.infoLabel.return_value = path
        self.control.execute.reset_mock()
        self.player.parentDir.reset_mock()
        self.player._runDeferredNavigationRestore()

    def test_source_list_returns_through_kodis_parent_history(self):
        for section in SERIES_SECTIONS:
            for action in ('personalPlay', 'addItem'):
                with self.subTest(section=section, action=action):
                    path = ADDON_URL + f'?action={action}&section={section}'
                    self.playback(section, path)
                    self.player.parentDir.assert_not_called()
                    self.control.execute.assert_called_once_with('Action(ParentDir)')

    def test_same_list_refreshes_in_place_after_manual_return(self):
        for section in SERIES_SECTIONS:
            with self.subTest(section=section):
                self.playback(section, ADDON_URL + '?action=' + section)
                self.player.parentDir.assert_not_called()
                self.control.execute.assert_called_once_with('Container.Refresh')

    def test_navigation_stays_put_if_user_left_the_section(self):
        for path in (ADDON_URL + '?action=personalHome',
                     ADDON_URL + '?action=personalPlay&section=personalNext',
                     'plugin://other.plugin/?action=seriesRadar'):
            with self.subTest(path=path):
                self.playback('seriesRadar', path)
                self.player.parentDir.assert_not_called()
                self.control.execute.assert_not_called()

    def test_regular_playback_keeps_standard_navigation(self):
        self.playback('', ADDON_URL + '?action=episodes')
        self.player.parentDir.assert_called_once_with()
        self.control.execute.assert_not_called()
