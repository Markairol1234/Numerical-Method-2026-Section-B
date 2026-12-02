"""Checks for keyboard search and selection without camera motion."""
import os
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QDockWidget, QLineEdit

from bridge_app import SolverApp


class UsabilityTests(TestCase):
    def test_project_search_routes_through_shared_selection(self):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        app = QApplication.instance() or QApplication([])
        with TemporaryDirectory() as folder:
            prefs = QSettings(folder + "/ui.ini", QSettings.Format.IniFormat)
            with patch("structural_workspace.QSettings", return_value=prefs), patch(
                "bridge_app.QSettings", return_value=prefs
            ):
                window = SolverApp()
                try:
                    explorer = window.findChild(QDockWidget, "StructuralExplorer")
                    explorer.hide()
                    window._workspace_actions["Find Entity"].trigger()
                    app.processEvents()
                    self.assertTrue(explorer.isVisible())
                    find = explorer.findChild(QLineEdit)
                    with patch.object(window, "_focus_renderer_on") as focus:
                        for query, key in (("m12", "M12"), ("n5", 5)):
                            find.setText(query)
                            QTest.keyClick(find, Qt.Key.Key_Return)
                            self.assertEqual(window._selected, key)
                        window.quick_find_edit.setText("M1")
                        window._quick_find()
                        self.assertEqual(window._selected, "M1")
                        text = window.detail.toPlainText()
                        self.assertIn("Local Axes in Global X/Y/Z", text)
                        self.assertIn("Local z", text)
                        focus.assert_not_called()
                finally:
                    window.close()
