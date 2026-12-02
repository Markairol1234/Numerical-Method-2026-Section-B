"""Behavioral replay for settings, batch PNG, and the Windows clipboard."""
from dataclasses import asdict
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QFileDialog, QLineEdit, QMessageBox

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bridge_app as gui

app = QApplication([])
original_clipboard = app.clipboard().text()
with TemporaryDirectory() as d:
    target = Path(d)
    prefs = QSettings(str(target / "ui.ini"), QSettings.Format.IniFormat)
    with patch("bridge_app.QSettings", return_value=prefs), patch("structural_workspace.QSettings", return_value=prefs), patch.object(gui, "OUTPUT_DIR", target):
        window = gui.SolverApp()
        window.tabs.setCurrentWidget(window.tab_model)
        window.model_canvas.setFocus()
        QTest.qWait(100)
        for action, dialog_attr, state_attr, group in (
            ("Model Settings", "_model_view_dialog", "model_view_settings", "model_view/"),
            ("Results Settings", "_results_view_dialog", "results_view_settings", "results_view/"),
        ):
            original = asdict(getattr(window, state_attr))
            window._workspace_actions[action].trigger()
            dialog = getattr(window, dialog_attr)
            assert dialog.values().transparency == original["transparency"]
            new = 42 if original["transparency"] != 42 else 43
            dialog.transparency_slider.setValue(new)
            dialog.preview_button.click()
            assert getattr(window, state_attr).transparency == new
            dialog.cancel_button.click()
            assert asdict(getattr(window, state_attr)) == original
            window._workspace_actions[action].trigger()
            dialog = getattr(window, dialog_attr)
            dialog.transparency_slider.setValue(new)
            dialog.default_check.setChecked(True)
            dialog.apply_button.click()
            assert getattr(window, state_attr).transparency == new
            assert prefs.value(group + "transparency", type=int) == new
        # Both branches of the real batch export, with a bounded scenario set.
        case = next(item for item in window.entries if item[0] == "Load Case")
        combo = next(item for item in window.entries if item[0] != "Load Case")
        with patch.object(window, "entries", [case, combo]), patch.object(QMessageBox, "information"):
            window.save_all_pngs_action.trigger()
        pngs = list(target.glob("*.png"))
        assert len(pngs) == 2 and all(p.read_bytes().startswith(bytes.fromhex("89504e47")) for p in pngs)
        with patch.object(QFileDialog, "getSaveFileName", return_value=("", "")):
            window.validation_export_button.click()
        assert not list(target.glob("*.csv"))
        with patch.object(QFileDialog, "getSaveFileName", return_value=(str(target / "nodes.csv"), "")), patch.object(QMessageBox, "critical") as blocked:
            window.validation_export_button.click()
        assert blocked.called and not (target / "nodes.csv").exists()
        window.param_temperature.setValue(window.param_temperature.value() + 1)
        with patch.object(QMessageBox, "information") as notice:
            window.save_all_pngs_action.trigger()
        assert "refresh" in notice.call_args.args[2] and list(target.glob("*.png")) == pngs
        window.param_temperature.setValue(window.param_temperature.value() - 1)
        window._workspace_actions["Members"].trigger()
        editor = window._live_project_editor
        editor.select_entity("M1")
        editor.copy_rows()
        QTest.qWait(100)
        text = app.clipboard().text()
        assert text.splitlines()[1].startswith("1" + chr(9))
        editor.search.setFocus()
        QTest.keyClick(editor.search, Qt.Key.Key_A, Qt.KeyboardModifier.ControlModifier)
        QTest.keyClick(editor.search, Qt.Key.Key_V, Qt.KeyboardModifier.ControlModifier)
        assert "member_id" in editor.search.text()
        if app.clipboard().text() == text:
            app.clipboard().setText(original_clipboard)
        editor.reject()
        from coordinate_drawing import CoordinateNodeDialog
        from manual_load_sheet import ManualLoadSheet
        from project_workspace import ProjectWorkspace
        from PyQt6.QtCore import QTimer
        coord = CoordinateNodeDialog(window)
        def accept_coordinates():
            coord.identifier.setText("99001")
            coord.identifier.setFocus()
            QTest.keyClick(coord.identifier, Qt.Key.Key_Return)
        QTimer.singleShot(0, accept_coordinates)
        assert coord.exec() and coord.record["node_id"] == "99001"
        manual = ManualLoadSheet(ProjectWorkspace.open(gui.DATA_DIR), "Manual Nodal Loads", window)
        def cancel_manual():
            manual.search.setFocus()
            QTest.keyClicks(manual.search, "qwr")
            assert manual.search.text() == "qwr"
            QTest.keyClick(manual.search, Qt.Key.Key_Escape)
        QTimer.singleShot(0, cancel_manual)
        assert not manual.exec()
        from PyQt6.QtWidgets import QTextEdit
        outcome = []
        def cancel_combinations():
            dialog = app.activeModalWidget()
            editor = dialog.findChild(QTextEdit)
            editor.setFocus()
            QTest.keyClick(editor, Qt.Key.Key_A, Qt.KeyboardModifier.ControlModifier)
            assert editor.textCursor().hasSelection()
            QTest.keyClick(editor, Qt.Key.Key_Escape)
            outcome.append(True)
        QTimer.singleShot(0, cancel_combinations)
        window._workspace_actions["Edit Loads and Combinations"].trigger()
        assert outcome and not window._project_loads_dirty()
        print("Modal coordinate Enter accepted, manual-load Escape cancelled, and combination editor Ctrl+A/Escape preserved configuration.")
        window.close()
print("Model/Results settings display, preview, cancel, apply and persistence; PNG batch case/combination, stale blocking; validation export cancel/protection; Windows clipboard paste passed.")
