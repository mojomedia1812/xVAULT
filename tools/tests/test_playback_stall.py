"""Exercise the full playback watchdog with forward, rewind and stalled traces."""
import ast
from pathlib import Path
import types
import unittest
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[2]


class PlaybackStallTests(unittest.TestCase):
    def run_trace(self, positions):
        tree = ast.parse((ROOT / 'resources/lib/player.py').read_text(encoding='utf8'))
        cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'player')
        method = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == 'keepPlaybackAlive')
        tick = [0]
        def wait(_):
            tick[0] += 1
        monitor = types.SimpleNamespace(abortRequested=lambda: tick[0] >= len(positions), waitForAbort=wait)
        scope = dict(time=types.SimpleNamespace(time=lambda: tick[0], monotonic=lambda: tick[0]),
                     xbmc=types.SimpleNamespace(Monitor=lambda: monitor),
                     control=Mock(), log_utils=Mock(), playcountDB=Mock(),
                     watch_progress=types.SimpleNamespace(is_completed_position=lambda *a: False),
                     PLAYBACK_START_TIMEOUT=1, PLAYBACK_STALL_TIMEOUT=90)
        exec(compile(ast.Module(body=[method], type_ignores=[]), 'player.py', 'exec'), scope)
        p = Mock()
        p.isdebug = False
        p.streamFinished = False
        p.playback_failed = False
        p.playback_started = True
        p._recovery_pending = None
        p._sync_checkpoint_at = 100000
        p.totalTime = 5000
        p.currentTime = 0
        p._hasPlaybackOwnership.return_value = True
        p._ownsRecoveryPlayback.return_value = True
        p.isPlayingVideo.return_value = True
        p._isPlaybackPaused.return_value = False
        p._requestRecovery.return_value = False
        p._safePlayerTime.side_effect = lambda: setattr(p, 'currentTime', positions[tick[0]])
        scope['keepPlaybackAlive'](p)
        return p, tick[0]

    def test_playback_after_rewind_is_progress_even_below_old_position(self):
        p, tick = self.run_trace([1000] + list(range(100, 220)))
        self.assertEqual(tick, 121)
        p._requestRecovery.assert_not_called()
        p._stopFailedPlayback.assert_not_called()
        self.assertFalse(p.playback_failed)

    def test_actual_stall_after_rewind_still_recovers_after_full_timeout(self):
        p, tick = self.run_trace([1000] + [100] * 120)
        self.assertEqual(tick, 91)
        p._requestRecovery.assert_called_once_with('stall')
        p._stopFailedPlayback.assert_called_once()

    def test_continuous_reverse_playback_does_not_trigger_stall(self):
        p, tick = self.run_trace(list(range(1000, 880, -1)))
        self.assertEqual(tick, 120)
        p._requestRecovery.assert_not_called()

    def test_real_freeze_at_unchanged_position_is_still_detected(self):
        p, tick = self.run_trace([1000] * 120)
        self.assertEqual(tick, 90)
        p._requestRecovery.assert_called_once_with('stall')
