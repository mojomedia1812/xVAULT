"""Manual playback preserves the selected upload through failure and recovery."""
import ast
from concurrent.futures import ThreadPoolExecutor, wait
import json
from pathlib import Path
import re
import sys
import types
import unittest
from unittest.mock import Mock, patch

from resources import lib as resources_lib


ROOT = Path(__file__).resolve().parents[2]
METHODS = (
    'playItem', 'sourcesDialog', '_resolveSelectedSource', '_resolveSourceWithTimeout',
    '_recoveryResolver', '_streamDisplayText', '_mergeSelectedStreamMeta', 'errorForSources',
)


class ManualSourceSelectionTests(unittest.TestCase):
    def setUp(self):
        self.control = Mock()
        self.control.getSetting.return_value = '0'
        self.control.progressDialog.iscanceled.return_value = False
        self.control.condVisibility.return_value = False
        self.player = Mock()
        self.player.return_value.run.return_value = True
        distribution = types.SimpleNamespace(checkpoint=Mock())
        package_attr = patch.object(resources_lib, 'distribution', distribution, create=True)
        package_attr.start()
        self.addCleanup(package_attr.stop)
        modules = patch.dict(sys.modules, {
            'resources.lib.distribution': distribution,
            'resources.lib.player': types.SimpleNamespace(player=self.player),
        })
        modules.start()
        self.addCleanup(modules.stop)

        source = ROOT / 'resources/lib/sources.py'
        tree = ast.parse(source.read_text(encoding='utf-8'))
        cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'sources')
        cls.body = [node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name in METHODS]
        scope = dict(control=self.control, log_utils=Mock(),
                     xbmc=types.SimpleNamespace(Monitor=lambda: Mock(abortRequested=lambda: False)),
                     wait=wait, re=re, json=json, SOURCE_RESOLVE_TIMEOUT=30,
                     HOSTER_TIMEOUT_TTL=600, HOSTER_ERROR_TTL=300)
        exec(compile(ast.Module(body=[cls], type_ignores=[]), str(source), 'exec'), scope)
        self.sources = scope['sources']()
        self.sources.executor = ThreadPoolExecutor(max_workers=1)
        self.addCleanup(self.sources.executor.shutdown, wait=True)
        self.sources._ensureExecutor = Mock()
        self.sources._shutdownExecutor = Mock()
        self.sources._telemetryEvent = Mock()
        self.sources._sourceTelemetryPayload = Mock()
        self.sources._markHosterTemporarilyBlocked = Mock()
        self.sources._confirmMovieSource = Mock(return_value=True)
        self.sources._playbackMetaForSourceItem = Mock(return_value={
            'mediatype': 'episode', 'season': 1, 'episode': 8,
        })
        self.sources.sourcesResolve = Mock(return_value=None)
        self.alternative = dict(label='Other link', provider='serienstream', source='DoodStream',
                                url='https://fixture.invalid/alternative')
        self.selected = dict(label='Selected link', provider='serienstream', source='VOE',
                             url='https://fixture.invalid/selected')
        self.control.window.getProperty.return_value = json.dumps([self.alternative, self.selected])
        self.selected_payload = json.dumps([self.selected])

    def test_dialog_resolution_failure_reports_only_selected_upload(self):
        self.control.selectDialog.return_value = 1
        result = self.sources.sourcesDialog([self.alternative, self.selected])
        self.assertEqual(result, 'close://')
        self.sources.sourcesResolve.assert_called_once_with(self.selected, False, True, False)
        self.control.infoDialog.assert_called_once_with(
            'VOE bei SerienStream konnte nicht aufgelöst werden.', sound=False, icon='WARNING',
        )
        self.control.progressDialog.close.assert_called_once()

    def test_directory_resolution_failure_does_not_read_alternative_sources(self):
        result = self.sources.playItem('Test', self.selected_payload)
        self.assertIsNone(result)
        self.sources.sourcesResolve.assert_called_once_with(self.selected, False, True, False)
        self.control.window.getProperty.assert_not_called()
        self.player.assert_not_called()
        self.control.infoDialog.assert_called_once_with(
            'VOE bei SerienStream konnte nicht aufgelöst werden.', sound=False, icon='WARNING',
        )

    def test_directory_start_failure_and_recovery_keep_exact_upload(self):
        media_url = 'https://cdn.invalid/video.mp4'
        self.sources.sourcesResolve.return_value = media_url
        self.player.return_value.run.return_value = False
        self.sources.playItem('Test', self.selected_payload)
        self.control.window.getProperty.assert_not_called()
        self.sources.sourcesResolve.assert_called_once_with(self.selected, False, True, False)
        self.player.return_value.run.assert_called_once()
        call = self.player.return_value.run.call_args
        self.assertEqual(call.args[1], media_url)
        self.assertEqual(call.args[2]['_xvault_stream_hoster'], 'VOE')
        self.assertEqual(call.args[2]['_xvault_stream_provider'], 'SerienStream')
        self.assertEqual(call.kwargs['refresh_source'](), media_url)
        self.assertEqual(self.sources.sourcesResolve.call_args.args[0], self.selected)
        self.control.infoDialog.assert_called_once_with(
            'Die Wiedergabe mit VOE bei SerienStream konnte nicht gestartet werden.',
            sound=False, icon='WARNING',
        )

    def test_dialog_success_records_exact_selection(self):
        media_url = 'https://cdn.invalid/video.mp4'
        self.control.selectDialog.return_value = 1
        self.sources.sourcesResolve.return_value = media_url
        dialog = types.SimpleNamespace(create=Mock(), update=Mock(), close=Mock())
        self.control.getSetting.return_value = '1'
        self.control.progressDialogBG = dialog
        self.assertEqual(self.sources.sourcesDialog([self.alternative, self.selected]), media_url)
        self.assertIs(self.sources.selectedSourceItem, self.selected)
        self.sources.sourcesResolve.assert_called_once_with(self.selected, False, True, False)
        dialog.close.assert_called_once()

    def test_manual_progress_cancellation_closes_without_report_or_player(self):
        self.control.progressDialog.iscanceled.return_value = True
        executor = Mock()
        self.sources.executor = executor
        result = self.sources.playItem('Test', self.selected_payload)
        self.assertIsNone(result)
        executor.submit.return_value.cancel.assert_called_once()
        self.sources._markHosterTemporarilyBlocked.assert_not_called()
        self.control.progressDialog.close.assert_called_once()
        self.control.infoDialog.assert_not_called()
        self.player.assert_not_called()


if __name__ == '__main__':
    unittest.main()
