"""Native Windows dock restoration and representative keyboard checks."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QDockWidget, QToolButton

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge_app import SolverApp

app = QApplication([])
key = Qt.Key
with TemporaryDirectory() as folder:
    settings = QSettings(folder + "/ui.ini", QSettings.Format.IniFormat)
    with patch("structural_workspace.QSettings", return_value=settings):
        window = SolverApp()
        explorer = window.findChild(QDockWidget, "StructuralExplorer")
        properties = window.findChild(QDockWidget, "StructuralProperties")
        assert explorer.isVisible() and properties.isVisible()
        assert window.dockWidgetArea(explorer) == Qt.DockWidgetArea.RightDockWidgetArea
        assert window.dockWidgetArea(properties) == Qt.DockWidgetArea.LeftDockWidgetArea
        for tab in range(window.tabs.count()):
            window.tabs.setCurrentIndex(tab)
            assert explorer.isVisible()
        tree = window.structural_explorer
        labels = {tree.topLevelItem(0).child(i).child(j).text(0)
                  for i in range(tree.topLevelItem(0).childCount())
                  for j in range(tree.topLevelItem(0).child(i).childCount())}
        assert {"Nodes (861)", "Members (2008)", "Supports (16)", "Materials (1)", "Sections (14)",
                "Load cases (9)"} <= labels
        window.ribbon.hide()
        explorer.close()
        overflow = window.findChild(QToolButton, "WorkspaceCommands").menu()
        assert explorer.toggleViewAction() in overflow.actions()
        explorer.toggleViewAction().trigger()
        assert explorer.isVisible() and explorer.toggleViewAction().isChecked()
        explorer.setFloating(True)
        explorer.move(-20000, -20000)
        window.close()
        window = SolverApp()
        explorer = window.findChild(QDockWidget, "StructuralExplorer")
        assert explorer.isFloating() and explorer.isVisible()
        assert any(s.availableGeometry().contains(explorer.frameGeometry().topLeft()) for s in app.screens())
        window._workspace_actions["Reset Workspace Layout"].trigger()
        assert explorer.isVisible() and not explorer.isFloating()
        assert window.dockWidgetArea(explorer) == Qt.DockWidgetArea.RightDockWidgetArea
        window.showMaximized()
        window.tabs.setCurrentWidget(window.tab_model)
        window._select_structural_entity(1)
        assert "NODE N1" in window.detail.toPlainText()
        assert window.structural_explorer.currentItem().text(0) == "N1"
        QTest.qWait(150)
        window._workspace_actions["Zoom Extents"].trigger()
        QTest.qWait(100)
        dest = os.environ["FORTH_DOCK_CAPTURE"]
        assert window.grab().save(dest + "-Model.png")
        window.tabs.setCurrentWidget(window.tab_valid)
        QTest.qWait(70)
        assert window.grab().save(dest + "-Validation.png")
        if os.environ.get("FORTH_DOCK_KEYBOARD"):
            window.tabs.setCurrentWidget(window.tab_model)
            window.raise_()
            window.activateWindow()
            window.model_canvas.setFocus()
            QTest.qWait(80)
            QTest.keyClick(window.model_canvas, key.Key_F1)
            assert window._controls_dialog and window._controls_dialog.isVisible()
            QTest.qWait(100)
            QTest.keyClick(window._controls_dialog, key.Key_Escape)
            QTest.qWait(50)
            assert not window._controls_dialog.isVisible()
            window._workspace_actions["Members"].trigger()
            editor = window._live_project_editor
            editor.search.setFocus()
            QTest.keyClicks(editor.search, "abc")
            QTest.keyClick(editor.search, key.Key_Left)
            QTest.keyClick(editor.search, key.Key_Backspace)
            QTest.keyClick(editor.search, key.Key_Delete)
            assert editor.search.text() == "a"
            QTest.keyClick(editor.search, key.Key_Tab)
            assert app.focusWidget() is not editor.search
            QTest.keyClick(app.focusWidget(), key.Key_Tab, Qt.KeyboardModifier.ShiftModifier)
            assert app.focusWidget() is editor.search
            QTest.keyClick(editor.search, key.Key_Escape)
            assert window._live_project_editor is None
            print("F1 and Escape, editor arrow/Backspace/Delete, Tab and Shift+Tab passed.")
        window.close()
    print("Fresh docks, five tabs, counts, collapsed ribbon restore, selection, offscreen floating recovery and reset passed.")
