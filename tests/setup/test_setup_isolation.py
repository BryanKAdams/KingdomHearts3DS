# SPDX-License-Identifier: MIT
"""Offline checks: no Tk window, discovery, or real media is accessed."""
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'setup'))
import kh1_setup as app


def window(preview):
    w = object.__new__(app.Window)
    w.preview = preview
    w.drive = Mock()
    w.dialog = Mock()
    w.start = Mock()
    w.found = Mock()
    return w


class SetupIsolation(unittest.TestCase):
    def test_preview_controls_disabled_even_with_selection(self):
        w = window(True)
        w.job = None
        w.cards = ['synthetic']
        w.disc = object()
        w.drive.current.return_value = 0
        w.pick, w.rescan, w.browse, w.to_folder, w.go, w.cancel = (Mock() for _ in range(6))
        w.controls()
        for control in (w.pick, w.rescan, w.browse, w.to_folder, w.drive, w.go):
            control.configure.assert_called_with(state='disabled')

    def test_preview_handlers_never_open_or_discover(self):
        w = window(True)
        with patch.object(app.media, 'discover_cards') as discover:
            w.choose()
            w.scan()
            w.browse_for_card()
            w.browse_for_folder()
            w.review()
        discover.assert_not_called()
        w.dialog.assert_not_called()
        w.dialog.askopenfilename.assert_not_called()
        w.dialog.askdirectory.assert_not_called()
        w.start.assert_not_called()

    def test_scan_cancel_after_blocking_discovery(self):
        w = window(False)
        w.scan()
        operation = w.start.call_args.args[1]
        j = app.Job(operation)
        def discovery():
            j.stop.set()
            return ['synthetic']
        with patch.object(app.media, 'discover_cards', side_effect=discovery):
            j.worker.start()
            j.worker.join(5)
        self.assertFalse(j.worker.is_alive())
        self.assertEqual(j.events.get_nowait()[0], 'progress')
        self.assertEqual(j.events.get_nowait(), ('cancel', None))

    def test_scan_cancel_before_start_skips_discovery(self):
        w = window(False)
        w.scan()
        j = app.Job(w.start.call_args.args[1])
        j.stop.set()
        with patch.object(app.media, 'discover_cards') as discover:
            j.worker.start()
            j.worker.join(5)
        self.assertFalse(j.worker.is_alive())
        discover.assert_not_called()
        self.assertEqual(j.events.get_nowait(), ('cancel', None))

    def test_browse_cancel_after_blocking_identity(self):
        w = window(False)
        w.root = Mock()
        w.dialog.askdirectory.return_value = 'synthetic-card'
        w.browse_for_card()
        operation = w.start.call_args.args[1]
        j = app.Job(operation)
        def identity(root):
            j.stop.set()
        with patch.object(app.media, 'card_identity', side_effect=identity):
            j.worker.start()
            j.worker.join(5)
        self.assertFalse(j.worker.is_alive())
        self.assertEqual(j.events.get_nowait()[0], 'progress')
        self.assertEqual(j.events.get_nowait(), ('cancel', None))

    def test_late_cancel_keeps_completed_operation_success(self):
        j = None
        def completed(progress):
            progress('scan', 1, 1)
            j.stop.set()
            return 'committed'
        j = app.Job(completed)
        j.worker.start()
        j.worker.join(5)
        self.assertFalse(j.worker.is_alive())
        self.assertEqual(j.events.get_nowait()[0], 'progress')
        self.assertEqual(j.events.get_nowait(), ('ok', 'committed'))


if __name__ == '__main__':
    unittest.main()
