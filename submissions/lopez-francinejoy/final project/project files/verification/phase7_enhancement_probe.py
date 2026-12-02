"""Exercise shared actions, manual-load dialogs, and native layout."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PyQt6.QtCore import QSettings, Qt, QTimer
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QToolBar, QToolButton

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge_app import SolverApp
from manual_load_sheet import ManualLoadSheet, SHEETS

app = QApplication([])
with TemporaryDirectory() as folder:
    settings = QSettings(folder + "/layout.ini", QSettings.Format.IniFormat)
    with patch("structural_workspace.QSettings", return_value=settings):
        window = SolverApp()
    window.tabs.setCurrentWidget(window.tab_model)
    window.showMaximized()
    QTest.qWait(150)
    window._workspace_actions["Zoom Extents"].trigger()
    QTest.qWait(120)
    prefix = Path(os.environ["FORTH_CAPTURE_PREFIX"])
    assert window.legacy_workspace_menu.isHidden()
    from PyQt6.QtWidgets import QMenu, QDockWidget
    overflow = window.findChild(QMenu, "WorkspaceCommandsMenu")
    assert overflow.actions()[:9] == window.legacy_workspace_menu.actions()
    before_actions = window.legacy_workspace_menu.actions()
    window.legacy_workspace_menu.show()
    QTest.qWait(100)
    old_height = window.centralWidget().height()
    assert window.grab().save(str(prefix) + "-before.png")
    window.legacy_workspace_menu.hide()
    QTest.qWait(100)
    new_height = window.centralWidget().height()
    assert new_height > old_height, (old_height, new_height)
    print(f"Central widget height with and without legacy bar: {old_height} -> {new_height} logical pixels.")
    assert window.grab().save(str(prefix) + "-workspace.png")
    view_menu = next(action.menu() for action in window.legacy_workspace_menu.actions() if action.text() == "View")
    ribbon_action = next(action for action in view_menu.actions() if action.text() == "Show Ribbon")
    ribbon_action.setChecked(True)
    buttons = 0
    for index in range(window.ribbon.count()):
        window.ribbon.setCurrentIndex(index)
        app.processEvents()
        group = [tool for tool in window.ribbon.currentWidget().widget().findChildren(QToolButton)
                 if tool.defaultAction() is not None]
        assert group
        for button in group:
            assert button.defaultAction() is window._workspace_actions[button.text()]
            assert not button.icon().pixmap(24, 24).isNull()
        buttons += len(group)
        if os.environ.get("FORTH_ALL_RIBBON"):
            assert window.grab().save(f"{prefix}-ribbon-{index+1}.png")
    ribbon_action.setChecked(False)
    toolbar = window.findChild(QToolBar, "EngineeringViewportToolbar")
    pan = next(action for action in toolbar.actions() if action.text() == "Pan mode")
    window.model_canvas.setFocus()
    app.processEvents()
    pan.trigger()
    assert window._viewer_mode == "pan" and pan.isChecked()
    QTest.keyClick(window.model_canvas, Qt.Key.Key_Q)
    assert window._viewer_mode == "rotate" and not pan.isChecked()
    if not window.quick_find_edit.isVisible():
        extra = next(action for action in view_menu.actions() if action.text() == "Show Extra Model Controls")
        extra.setChecked(True)
    window.quick_find_edit.setFocus()
    QTest.keyClicks(window.quick_find_edit, "qwr")
    QTest.keyClick(window.quick_find_edit, Qt.Key.Key_F11)
    assert window.quick_find_edit.text() == "qwr" and not window.isFullScreen()
    if os.environ.get("FORTH_ALL_RIBBON"):
        for kind in SHEETS:
            observed = []
            def check_sheet():
                dialog = app.activeModalWidget()
                if isinstance(dialog, ManualLoadSheet):
                    observed.append(dialog.windowTitle())
                    if kind == "Member Point Loads":
                        dialog.assignments.append((100, "Academic trial", "member_point", "M1", "Z-", 5.0, "kN", 0.4))
                        dialog.refresh()
                        assert dialog.grab().save(str(prefix) + "-manual.png")
                        dialog.apply()
                    else:
                        dialog.reject()
            QTimer.singleShot(0, check_sheet)
            window._workspace_actions[kind].trigger()
            assert observed == [kind]
        assert window._load_configuration["manual_cases"][0]["loads"][0]["position"] == 0.4
        window._skip_project_close_prompt = True
    if window.screen().availableGeometry().height() < 650:
        next(action for action in view_menu.actions() if action.text() == "Show Extra Model Controls").setChecked(False)
        QTest.qWait(50)
    width = window.model_scroll.viewport().width()
    height = window.model_scroll.viewport().height()
    print(f"{window.ribbon.count()} ribbon categories, {buttons} shared icon actions; viewport {width} x {height}; native Q and focused Q/W/R/F11 checks passed.")
    window.close()
    assert not window.isVisible()
