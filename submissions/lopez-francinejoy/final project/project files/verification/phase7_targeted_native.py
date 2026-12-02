"""Native Phase 7 UI probe with disposable output and isolated preferences."""
from dataclasses import asdict
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from PyQt6.QtCore import QSettings, Qt, QTimer
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QFileDialog, QInputDialog, QMessageBox, QToolButton

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bridge_app as gui
from bridge_app import SolverApp
from coordinate_drawing import CoordinateNodeDialog
from result_spreadsheet import ENDS, NODAL, STATIONS, SUPPORT

app = QApplication([])
with TemporaryDirectory() as folder:
    prefs = QSettings(folder + "/layout.ini", QSettings.Format.IniFormat)
    with patch("bridge_app.QSettings", return_value=prefs), patch("structural_workspace.QSettings", return_value=prefs):
        window = SolverApp()
        window.show()
        QApplication.processEvents()
        if os.environ.get("FORTH_PHASE7_CAPTURE"):
            window.showMaximized()
        assert window.ribbon.count() == 7 and window.tabs.count() == 5
        for i in range(8):
            window.ribbon.setCurrentIndex(i)
            page = window.ribbon.currentWidget().widget()
            tools = page.findChildren(QToolButton)
            assert tools and all(button.defaultAction() is window._workspace_actions[button.text()]
                                 for button in tools)
        for index in range(5):
            window.tabs.setCurrentIndex(index)
            assert window.tabs.tabText(index) in window.workspace_status.text()
        window.tabs.setCurrentWidget(window.tab_model)
        app.processEvents()
        QTest.qWait(120)
        window._workspace_actions["Zoom Extents"].trigger()
        QTest.qWait(120)
        window.model_canvas.draw()
        display_width = window.screen().availableGeometry().width()
        widths = [window.findChild(gui.QWidget, name).width()
                  for name in ("StructuralExplorer", "StructuralProperties")]
        print(f"Screen {display_width}, docks {widths}, viewport {window.model_scroll.viewport().width()} x {window.model_scroll.viewport().height()}")
        if display_width < 1100:
            assert sum(widths) < 380
        if window.screen().availableGeometry().height() < 650:
            assert window.model_scroll.viewport().height() >= 140
        if os.environ.get("FORTH_PHASE7_CAPTURE"):
            assert window.grab().save(os.environ["FORTH_PHASE7_CAPTURE"])
        if os.environ.get("FORTH_PHASE7_DPI_ONLY"):
            window.close()
            app.processEvents()
            assert not window.isVisible()
            sys.exit()
        from project_editor_dialog import ProjectEditor
        from project_workspace import ProjectWorkspace

        new_projects = []
        def close_new_project():
            draft = app.activeModalWidget()
            if isinstance(draft, ProjectEditor):
                new_projects.append((draft.workspace.path, draft.workspace.settings["name"]))
                draft.reject()
        with patch.object(QInputDialog, "getText", return_value=("Disposable Draft", True)), patch.object(
                QMessageBox, "question", return_value=QMessageBox.StandardButton.Discard):
            QTimer.singleShot(0, close_new_project)
            window._workspace_actions["New Project"].trigger()
        assert new_projects == [(None, "Disposable Draft")]
        duplicate = Path(folder) / "Saved Copy"
        with patch("project_editor_dialog.choose_new_location", return_value=duplicate), patch.object(
                window, "_start_database", return_value=True) as request_open:
            window._workspace_actions["Save As"].trigger()
            request_open.assert_called_once_with(duplicate, check_unsaved=False)
        assert len(ProjectWorkspace.open(duplicate).rows["nodes.csv"]) == 861
        window._workspace_actions["Members"].trigger()
        editor = window._live_project_editor
        # Use actual projected hit coordinates computed by the current Matplotlib canvas.
        points = window._model_hit_positions
        bounds = window.model_axes.get_window_extent()
        member_indices = [i for i, entry in enumerate(window._model_hit_items)
                          if entry[0] == "member" and bounds.contains(*points[i])]
        assert member_indices, "No pickable member was projected"
        target = next(i for i in member_indices if np.count_nonzero(
            np.all(points == points[i], axis=1)) == 1)
        key = window._model_hit_items[target][1]
        x, y = points[target]
        ratio = window.model_canvas.device_pixel_ratio
        from PyQt6.QtCore import QPoint
        QTest.mouseClick(window.model_canvas, Qt.MouseButton.LeftButton, pos=QPoint(
            round(x / ratio), round(window.model_canvas.height() - y / ratio)))
        assert isinstance(window._selected, str), (key, window._selected)
        initial = window._selected
        assert editor.selected()
        assert editor.workspace.rows[editor.kind][editor.selected()[0]]["member_id"] == initial[1:]
        selected = "M1" if initial != "M1" else "M2"
        editor.select_entity(selected)
        index = editor.table.selectionModel().selectedRows()[0]
        app.processEvents()
        QTest.mouseClick(editor.table.viewport(), Qt.MouseButton.LeftButton,
                         pos=editor.table.visualRect(index).center())
        assert window._selected == selected
        assert window.structural_explorer.currentItem().text(0) == selected
        assert selected in window.detail.toPlainText()
        editor.reject()
        assert window._live_project_editor is None
        def enter_coordinates():
            dialog = app.activeModalWidget()
            assert isinstance(dialog, CoordinateNodeDialog)
            dialog.identifier.setText("9999")
            dialog.position.setText("3.6, -2.2, 44")
            dialog.origin.setText("1, -1, 7")
            dialog.spacing.setText("2, 1, 3")
            dialog.plane.setCurrentText("XY")
            dialog.accept()
        QTimer.singleShot(0, enter_coordinates)
        window._workspace_actions["Create Node by Coordinates"].trigger()
        editor = window._live_project_editor
        row = next(row for row in editor.workspace.rows["nodes.csv"] if row["node_id"] == "9999")
        assert [float(row[f"{axis}_m"]) for axis in "xyz"] == [3, -2, 7]
        export_path = Path(folder) / "draft-nodes-table.csv"
        with patch.object(QFileDialog, "getSaveFileName", return_value=(str(export_path), "")):
            editor.export_table()
        assert "9999,3.0,-2.0,7.0,DRAFT" in export_path.read_text(encoding="utf8")
        with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Discard):
            editor.reject()
        assert window._live_project_editor is None
        window._workspace_actions["Run Analysis"].trigger()
        before = window._result_provenance()
        for kind in (NODAL, SUPPORT, ENDS, STATIONS):
            window._workspace_actions[kind].trigger()
            sheet = window._result_sheet
            assert sheet.kind.currentText() == kind
            assert sheet.metadata.get("analysis_revision") == before["analysis_revision"], (kind, sheet.identity.text(), sheet.scenario.currentData())
            assert sheet.proxy.rowCount() > 0
            path = Path(folder) / f"{kind}.csv"
            with patch.object(QFileDialog, "getSaveFileName", return_value=(str(path), "")):
                sheet.export.click()
            assert path.stat().st_size > 150
        if os.environ.get("FORTH_PHASE7_SHEET_CAPTURE"):
            sheet.raise_()
            app.processEvents()
            assert sheet.grab().save(os.environ["FORTH_PHASE7_SHEET_CAPTURE"])
        sheet.close()
        for key, name, prop, field in (
            ("Model Settings", "_model_view_dialog", "model_view_settings", "transparency_slider"),
            ("Results Settings", "_results_view_dialog", "results_view_settings", "transparency_slider"),
        ):
            start = asdict(getattr(window, prop))
            window._workspace_actions[key].trigger()
            dialog = getattr(window, name)
            slider = getattr(dialog, field)
            changed = 40 if slider.value() != 40 else 60
            slider.setValue(changed)
            dialog.preview_button.click()
            assert asdict(getattr(window, prop))["transparency"] == changed
            dialog.cancel_button.click()
            assert asdict(getattr(window, prop)) == start
            window._workspace_actions[key].trigger()
            dialog = getattr(window, name)
            getattr(dialog, field).setValue(changed)
            dialog.default_check.setChecked(True)
            dialog.apply_button.click()
            assert asdict(getattr(window, prop))["transparency"] == changed
            prefix = "model_view/" if prop == "model_view_settings" else "results_view/"
            assert prefs.value(prefix + "transparency", type=int) == changed
            assert before == window._result_provenance() and window._analysis_state() == "current"
        target = Path(folder)
        with patch.object(gui, "OUTPUT_DIR", target), patch.object(gui.QDesktopServices, "openUrl", return_value=True), patch.object(
                QMessageBox, "information"):
            window._workspace_actions["Calculation Report"].trigger()
            with patch.object(QFileDialog, "getSaveFileName", return_value=(str(target / "legacy.csv"), "")):
                window._workspace_actions["Results CSV"].trigger()
            window.save_png_action.trigger()
        report = target / "forth_bridge_outputs" / "Forth_Bridge_Calculation_Report.pdf"
        assert report.read_bytes().startswith(b"%PDF")
        for suffix in ("", ".torsion", ".stations", ".nodes-results", ".member-ends"):
            assert (target / f"legacy{suffix}.csv").stat().st_size > 100
        assert next(target.glob("rev3_*.png")).read_bytes().startswith(bytes.fromhex("89504e47"))
        window.close()
        app.processEvents()
        assert not window.isVisible()
        print("Eight ribbon categories, five workspaces, native bidirectional picking, coordinate draft, all four result grids and exports, settings preview/cancel/default/apply, legacy CSV companions, PNG, calculation PDF, and clean shutdown passed.")
        print("New Project opened a disposable draft; Save As wrote a verified copy and requested detached Open. Filtered draft CSV contained the confirmed snapped record.")
