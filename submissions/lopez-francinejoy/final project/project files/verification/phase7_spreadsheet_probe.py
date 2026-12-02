"""Verify native spreadsheet routes and capture actual window layouts."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QDockWidget
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge_app import SolverApp
import bridge_core as core
from result_spreadsheet import NODAL, SUPPORT, ENDS, STATIONS

app = QApplication([])
prefix = os.environ["FORTH_SPREADSHEET_CAPTURE"]
with TemporaryDirectory() as folder:
    prefs = QSettings(folder + "/layout.ini", QSettings.Format.IniFormat)
    with patch("structural_workspace.QSettings", return_value=prefs):
        window = SolverApp()
    window.showMaximized()
    app.processEvents()
    for label, count in (("Members", 2008), ("Nodes", 861), ("Supports", 16),
                         ("Materials", len(core.MATERIALS)), ("Sections", 14)):
        window._workspace_actions[label].trigger()
        editor = window._live_project_editor
        assert editor.table_choice.currentText() == label
        assert editor.table_proxy.rowCount() == count
        assert editor.minimumSizeHint().width() <= editor.screen().availableGeometry().width()
        editor.table.sortByColumn(0, Qt.SortOrder.DescendingOrder)
        if label in ("Members", "Nodes"):
            assert int(editor.table_proxy.index(0, 0).data()) == count
        QTest.qWait(80)
        assert editor.grab().save(prefix + "-" + label + ".png")
        print(f"{label}: {count} rows, headers {editor.row_model.fields}", flush=True)
    editor.reject()
    for label, widget in (("Load Cases", window.tab_loads), ("Load Combinations", window.tab_combo)):
        window._workspace_actions[label].trigger()
        assert window.tabs.currentWidget() is widget
    window.tabs.setCurrentWidget(window.tab_valid)
    window.validation_category_filter.setCurrentIndex(1)
    assert 0 < window.validation_table.rowCount() < 9
    window.validation_category_filter.setCurrentIndex(0)
    window.validation_sort.setCurrentText("Case order")
    assert window.validation_table.rowCount() == 9 and window.validation_table.item(0, 0).text() == "1"
    window.validation_copy_button.click()
    assert "Residual" in app.clipboard().text()
    window.benchmark_rerun_button.click()
    assert window.benchmark_table.rowCount() == 3
    QTest.qWait(80)
    assert window.grab().save(prefix + "-Validation.png")
    if os.environ.get("FORTH_FULL_SPREADSHEET"):
        window.tabs.setCurrentWidget(window.tab_model)
        window.model_canvas.setFocus()
        app.processEvents()
        window._workspace_actions["Run Analysis"].trigger()
        for label, count in ((NODAL, 861), (SUPPORT, 16), (ENDS, 4016), (STATIONS, None)):
            window._workspace_actions[label].trigger()
            dialog = window._result_sheet
            assert dialog.kind.currentText() == label and dialog.metadata["validity"] == "current"
            assert dialog.rows.rows and (count is None or len(dialog.rows.rows) == count)
            assert not dialog.rows.flags(dialog.rows.index(0, 0)) & Qt.ItemFlag.ItemIsEditable
            print(f"{label}: {len(dialog.rows.rows)} read-only rows", flush=True)
        dialog.close()
        window.tabs.setCurrentWidget(window.tab_results)
        window._select_structural_entity("M1")
        assert window.selected_member_table.rowCount() == 2
        assert "MEMBER M1" in window.detail.toPlainText()
        window._copy_model_detail()
        assert "MEMBER M1" in app.clipboard().text()
        QTest.qWait(80)
        assert window.grab().save(prefix + "-Results.png")
    explorer = window.findChild(QDockWidget, "StructuralExplorer")
    explorer.hide()
    window._workspace_actions["Reset Workspace Layout"].trigger()
    assert not explorer.isHidden()
    window.close()
    print("Load and combination dispatch, validation filter/sort/copy/rerun and dock reset passed.")
