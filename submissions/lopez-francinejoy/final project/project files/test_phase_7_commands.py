"""Regression checks for engineering resources and manual load transactions."""
import os
from unittest import TestCase
from unittest.mock import patch

from PyQt6.QtCore import QEvent, Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication

import bridge_core
from engineering_icons import ROOT, engineering_icon
from manual_load_sheet import ManualLoadSheet, apply_rows, configuration_rows, paste_rows
from project_workspace import ProjectWorkspace


class Phase7CommandTests(TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.addCleanup(self._flush_window_cleanup)

    def _flush_window_cleanup(self):
        self.app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        self.app.processEvents()

    def _dispose_window(self, window):
        window.close()
        window.deleteLater()
        self.app.sendPostedEvents(window, QEvent.Type.DeferredDelete)

    def test_local_icons_render(self):
        self.assertGreaterEqual(len(list(ROOT.glob("*.svg"))), 40)
        for file in ROOT.glob("*.svg"):
            self.assertFalse(engineering_icon(file.stem).pixmap(24, 24).isNull(), file.name)

    def test_save_as_reports_unavailable_project_metadata(self):
        from bridge_app import SolverApp
        from unittest.mock import Mock

        window = Mock()
        window._defer_project_command_to_editor.return_value = False
        with (patch("bridge_app.require_current_database"),
              patch("bridge_app.project_settings", side_effect=OSError("metadata unavailable")),
              patch("project_editor_dialog.choose_new_location") as choose,
              patch("bridge_app.QMessageBox.warning") as warn):
            self.assertFalse(SolverApp._save_project_as(window))
        choose.assert_not_called()
        warn.assert_called_once_with(window, "Could not save project copy", "metadata unavailable")

    def test_transaction_uses_original_schema_and_rolls_back_invalid_paste(self):
        workspace = ProjectWorkspace.open(bridge_core.DATA_DIR)
        loads = [(100, "Trial", "nodal_force", "N1", "Z-", 12, "kN", ""),
                 (100, "Trial", "member_point", "M1", "Y+", 3, "kN", 0.25),
                 (101, "Distributed", "member_uniform", "M1", "X-", 9, "kN/m", "")]
        previous = {"user_combinations": [{"id":100, "name":"Trial combo", "factors":{"100":1.0}}],
                    "execute_combination_ids": [100]}
        apply_rows(workspace, loads, previous)
        previous = workspace.settings.copy()
        rows = configuration_rows(previous)
        self.assertEqual(rows[1][-1], 0.25)
        bad = paste_rows(rows, [1], [["100","Trial","member_point","M1","Y+","3","kN","2"]],
                         ("member_point",))
        with self.assertRaises(ValueError):
            apply_rows(workspace, bad, previous)
        self.assertEqual(workspace.settings, previous)
        self.assertEqual(workspace.settings["manual_cases"][0]["loads"][0]["direction"], "Z-")

    def test_filtered_edit_maps_to_original_identity_and_bad_bulk_paste_is_rejected(self):
        workspace = ProjectWorkspace.open(bridge_core.DATA_DIR)
        apply_rows(workspace, [(100, "A", "nodal_moment", "1", "X-", 8, "kN.m", ""),
                               (100, "A", "member_uniform", "M1", "Z+", 5, "kN/m", ""),
                               (101, "B", "nodal_force", "1", "Y+", 6, "kN", "")], {})
        dialog = ManualLoadSheet(workspace, "Manual Nodal Loads", None)
        dialog.search.setText("nodal_force")
        dialog.table.selectRow(0)
        self.assertEqual(dialog.selected(), [2])
        before = dialog.assignments.copy()
        QApplication.clipboard().setText("101\tB\tnodal_force\t1\tY+\tnan\tkN\t")
        with patch("manual_load_sheet.QMessageBox.warning") as warning:
            dialog.paste()
        self.assertTrue(warning.called)
        self.assertEqual(dialog.assignments, before)
        self.assertEqual(workspace.settings["manual_cases"][1]["loads"][0]["value"], 6)

    def test_editor_focus_suppresses_viewport_and_analysis_shortcuts(self):
        from bridge_app import SolverApp
        from PyQt6.QtCore import QSettings
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as folder:
            prefs = QSettings(folder + "/ui.ini", QSettings.Format.IniFormat)
            with patch("structural_workspace.QSettings", return_value=prefs):
                window = SolverApp()
            self.addCleanup(window.deleteLater)
            self.addCleanup(window.close)
            window.tabs.setCurrentWidget(window.tab_model)
            window.show()
            window.activateWindow()
            window.quick_find_edit.setFocus()
            self.app.processEvents()
            mode = window._viewer_mode
            with patch.object(window, "run_analysis") as run:
                QTest.keyClicks(window.quick_find_edit, "qwr")
                QTest.keyClick(window.quick_find_edit, Qt.Key.Key_F11)
                self.assertEqual(window.quick_find_edit.text(), "qwr")
                self.assertEqual(window._viewer_mode, mode)
                self.assertFalse(window.isFullScreen())
                run.assert_not_called()

    def test_run_and_fullscreen_share_keyboard_actions(self):
        from bridge_app import SolverApp
        from PyQt6.QtCore import QSettings
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as folder:
            prefs = QSettings(folder + "/ui.ini", QSettings.Format.IniFormat)
            with patch("structural_workspace.QSettings", return_value=prefs), patch.object(
                    SolverApp, "run_analysis") as run:
                window = SolverApp()
                try:
                    window.tabs.setCurrentWidget(window.tab_model)
                    window.show()
                    window.activateWindow()
                    window.model_canvas.setFocus()
                    self.app.processEvents()
                    action = window._workspace_actions["Run Analysis"]
                    self.assertIs(action, window._menu_actions["Run Analysis"])
                    self.assertIs(window._workspace_actions["Fullscreen"], window._menu_actions["Fullscreen"])
                    QTest.keyClick(window.model_canvas, Qt.Key.Key_R)
                    run.assert_called_once()
                    window.param_temperature.setFocus()
                    window.tabs.setCurrentWidget(window.tab_loads)
                    window.param_temperature.setFocus()
                    self.app.processEvents()
                    QTest.keyClick(window.param_temperature, Qt.Key.Key_R)
                    QTest.keyClick(window.param_temperature, Qt.Key.Key_F11)
                    run.assert_called_once()
                    self.assertFalse(window.isFullScreen())
                    self.assertEqual(window.param_temperature.suffix(), " \u00b0C")
                finally:
                    self._dispose_window(window)

    def test_spreadsheet_routes_and_numeric_identity(self):
        from bridge_app import SolverApp
        from tempfile import TemporaryDirectory
        from PyQt6.QtCore import QSettings

        with TemporaryDirectory() as folder:
            prefs = QSettings(folder + "/layout.ini", QSettings.Format.IniFormat)
            with patch("structural_workspace.QSettings", return_value=prefs):
                window = SolverApp()
            try:
                for label, table, count in (("Members", "members.csv", 2008),
                    ("Nodes", "nodes.csv", 861), ("Supports", "supports.csv", 16),
                    ("Materials", "materials.csv", len(bridge_core.MATERIALS)),
                    ("Sections", "sections.csv", 14)):
                    window._workspace_actions[label].trigger()
                    editor = window._live_project_editor
                    self.assertEqual(editor.kind, table)
                    self.assertEqual(editor.row_model.rowCount(), count)
                    self.assertEqual(editor.row_model.fields, editor.workspace.headers[table])
                window._workspace_actions["Nodes"].trigger()
                editor.table.sortByColumn(0, Qt.SortOrder.DescendingOrder)
                self.assertEqual(editor.table_proxy.index(0, 0).data(), "861")
                editor.select_entity(9)
                editor.copy_rows()
                self.assertEqual(self.app.clipboard().text().splitlines()[1].split("\t")[0], "9")
                editor.reject()
                window._workspace_actions["Members"].trigger()
                self.assertEqual(window._live_project_editor.kind, "members.csv")
            finally:
                editor = getattr(window, "_live_project_editor", None)
                if editor is not None:
                    editor.reject()
                self._dispose_window(window)

    def test_hidden_menu_preserves_commands_and_collapsed_ribbon_recovery(self):
        from bridge_app import SolverApp
        from tempfile import TemporaryDirectory
        from PyQt6.QtCore import QSettings
        from PyQt6.QtWidgets import QToolButton

        with TemporaryDirectory() as folder:
            prefs = QSettings(folder + "/layout.ini", QSettings.Format.IniFormat)
            with patch("structural_workspace.QSettings", return_value=prefs):
                window = SolverApp()
            try:
                self.assertTrue(window.legacy_workspace_menu.isHidden())
                button = window.findChild(QToolButton, "WorkspaceCommands")
                overflow = button.menu()
                categories = [entry.text() for entry in window.legacy_workspace_menu.actions()]
                self.assertEqual(categories, ["Model Data", "File", "Home", "Modify", "View",
                                              "Drawing", "Spreadsheets", "Advanced", "Results"])
                self.assertEqual(overflow.actions()[:len(categories)], window.legacy_workspace_menu.actions())
                reopen = next(a for a in overflow.actions()[0].menu().actions()
                              if a.text() == "Reopen Current Database")
                with patch.object(window, "_start_database") as launch:
                    reopen.trigger()
                    launch.assert_called_once_with(bridge_core.DATA_DIR)
                toggle = next(a for a in overflow.actions() if a.text() == "Show Ribbon")
                toggle.setChecked(False)
                self.assertTrue(window.ribbon.isHidden())
                self.assertTrue(button.isVisibleTo(window))
                toggle.setChecked(True)
                self.assertFalse(window.ribbon.isHidden())
                home = overflow.actions()[2].menu()
                action = next(a for a in home.actions() if a.text() == "Run Analysis")
                self.assertIs(action, window._workspace_actions["Run Analysis"])
                window._workspace_actions["Members"].trigger()
                self.assertEqual(window._live_project_editor.kind, "members.csv")
                window._live_project_editor.reject()
            finally:
                self._dispose_window(window)

    def test_load_filter_synchronizes_workspace_scenario(self):
        from bridge_app import SolverApp
        from PyQt6.QtCore import QSettings
        from PyQt6.QtWidgets import QComboBox
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as folder:
            prefs = QSettings(folder + "/layout.ini", QSettings.Format.IniFormat)
            with patch("structural_workspace.QSettings", return_value=prefs):
                window = SolverApp()
            try:
                window.tabs.setCurrentWidget(window.tab_loads)
                window.load_filter.setText("BRIDGE WIND Z")
                self.assertIn("Scenario 6: BRIDGE WIND Z", window.workspace_status.toolTip())
                scenario = next(combo for combo in window.findChildren(QComboBox)
                                if combo.accessibleName() == "Model scenario")
                self.assertEqual(scenario.currentData(), window._selected_idx)
                self.assertFalse(window.show_load_arrows_check.isChecked())
            finally:
                self._dispose_window(window)

    def test_read_only_combo_and_table_keep_keyboard_context(self):
        from bridge_app import SolverApp
        from PyQt6.QtCore import QSettings
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as folder, patch.object(SolverApp, "run_analysis") as run:
            prefs = QSettings(folder + "/ui.ini", QSettings.Format.IniFormat)
            with patch("structural_workspace.QSettings", return_value=prefs):
                window = SolverApp()
            try:
                window.show()
                window.activateWindow()
                window.tabs.setCurrentWidget(window.tab_valid)
                combo = window.validation_sort
                combo.setFocus()
                self.app.processEvents()
                self.assertIs(self.app.focusWidget(), combo)
                for key in (Qt.Key.Key_Q, Qt.Key.Key_W, Qt.Key.Key_R, Qt.Key.Key_F11):
                    QTest.keyClick(combo, key)
                self.assertFalse(window.isFullScreen())
                run.assert_not_called()
                combo.setCurrentIndex(0)
                QTest.keyClick(combo, Qt.Key.Key_Down)
                self.assertEqual(combo.currentIndex(), 1)
                table = window.validation_table
                table.setFocus()
                QTest.keyClick(table, Qt.Key.Key_R)
                run.assert_not_called()
                window._workspace_actions["Run Analysis"].trigger()
                run.assert_called_once()
            finally:
                self._dispose_window(window)
