"""Regress modeless editor closure and the main-window close guard."""
import os
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch

from PyQt6.QtTest import QSignalSpy
from PyQt6.QtWidgets import QApplication, QMessageBox

from bridge_app import SolverApp
from project_editor_dialog import ProjectEditor
from project_workspace import ProjectWorkspace


class CloseTests(TestCase):
    def test_editor_window_close_emits_finished_once(self):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        app = QApplication.instance() or QApplication([])
        editor = ProjectEditor(ProjectWorkspace.new("Close fixture"))
        editor.show()
        app.processEvents()
        finished = QSignalSpy(editor.finished)
        with patch.object(editor, "_guard", return_value=False):
            self.assertFalse(editor.close())
        self.assertEqual(len(finished), 0)
        with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Discard):
            self.assertTrue(editor.close())
        self.assertEqual(len(finished), 1)

    def test_close_requested_during_analysis_is_deferred(self):
        event = Mock()
        owner = SimpleNamespace(_analysis_in_progress=True, statusBar=Mock(), _close_project_window=Mock())
        SolverApp.closeEvent(owner, event)
        event.ignore.assert_called_once()
        owner._close_project_window.assert_not_called()
        self.assertTrue(owner._close_after_analysis)
