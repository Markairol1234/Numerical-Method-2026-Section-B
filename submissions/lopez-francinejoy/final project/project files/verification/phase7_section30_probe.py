"""Native Windows evidence for the Section 30 ribbon and workspace."""
from pathlib import Path
import os
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PyQt6.QtCore import QPoint, QRect, QSettings, QTimer, Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QDockWidget, QFrame, QLabel, QToolBar, QToolButton

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge_app import SolverApp

app = QApplication([])
stage = sys.argv[1]
scale = os.environ["QT_SCALE_FACTOR"]
folder = Path(__file__).resolve().parent / "phase7_section30_captures"
with TemporaryDirectory() as temp:
    prefs = QSettings(temp + "/layout.ini", QSettings.Format.IniFormat)
    with patch("structural_workspace.QSettings", return_value=prefs):
        window = SolverApp()
        window.showMaximized()
        ribbon = window.ribbon
        ribbon.show()
        QTest.qWait(200)
        quick = window.findChild(QToolBar, "QuickAccess")
        file = window.findChild(QToolButton, "WorkspaceFile")
        props = window.findChild(QDockWidget, "StructuralProperties")
        explorer = window.findChild(QDockWidget, "StructuralExplorer")
        run = next(button for button in ribbon.findChildren(QToolButton)
                   if button.defaultAction() is window._workspace_actions["Run Analysis"])
        def bounds(widget):
            return QRect(widget.mapTo(window, QPoint()), widget.size())
        print(f"scale={scale} stage={stage} window={window.size()} quick={quick.height()} "
              f"ribbon={ribbon.height()} nav={ribbon.tabBar().tabRect(0).height()} "
              f"workspace={window.centralWidget().size()} file={bounds(file)} run={bounds(run)} tabBar={bounds(ribbon.tabBar())}")
        assert window.grab().save(str(folder / f"{scale}-{stage}-Window.png"))
        assert window.menuWidget().grab().save(str(folder / f"{scale}-{stage}-Home.png"))
        if stage == "After":
            assert bounds(file).bottom() < bounds(run).top()
            assert abs(bounds(file).top() - bounds(ribbon.tabBar()).top()) <= 3
            assert ribbon.width() == window.width()
            assert window.findChild(QFrame, "WorkspaceSeparator").width() == window.width()
            assert window.centralWidget().objectName() == "CentralWorkspace"
            for dock in (props, explorer):
                outline = dock.findChild(QFrame, "WorkspaceDockOutline")
                assert outline.isVisible() and outline.geometry() == dock.rect()
            assert props.y() == explorer.y() == window.centralWidget().y()
            assert ribbon.count() == 7
            opened = []
            def close_file_menu():
                opened.append(file.menu().isVisible())
                file.menu().close()
            QTimer.singleShot(80, close_file_menu)
            QTest.mouseClick(file, Qt.MouseButton.LeftButton)
            QTest.qWait(100)
            assert opened == [True] and ribbon.currentIndex() == 0
            for index in range(ribbon.count()):
                tab_bar = ribbon.tabBar()
                QTest.mouseClick(tab_bar, Qt.MouseButton.LeftButton, pos=tab_bar.tabRect(index).center())
                assert ribbon.currentIndex() == index
                QTest.qWait(20)
                page = ribbon.currentWidget()
                assert bounds(file).bottom() < bounds(page).top()
                dividers = page.findChildren(QFrame, "RibbonGroupSeparator")
                captions = page.findChildren(QLabel, "RibbonGroupCaption")
                buttons = page.findChildren(QToolButton)
                assert len(dividers) == len(captions) - 1
                assert len({button.height() for button in buttons}) == 1
                assert len({caption.y() for caption in captions}) == 1
                assert all(not divider.geometry().intersects(button.geometry())
                           for divider in dividers for button in buttons)
                bar = page.horizontalScrollBar()
                for value in (bar.minimum(), bar.maximum()):
                    bar.setValue(value)
                    QTest.qWait(10)
                    visible_button = buttons[0] if value == bar.minimum() else buttons[-1]
                    assert page.viewport().rect().contains(
                        QRect(visible_button.mapTo(page.viewport(), QPoint()), visible_button.size()))
                assert page.widget().height() <= page.viewport().height()
                if ribbon.tabText(index) == "Spreadsheets":
                    assert window.menuWidget().grab().save(str(folder / f"{scale}-After-Spreadsheets.png"))
            fold = next(action for action in window.findChild(
                QToolButton, "WorkspaceCommands").menu().actions() if action.text() == "Show Ribbon")
            fold.setChecked(True)
            fold.setChecked(False)
            QTest.qWait(30)
            assert ribbon.isHidden() and props.y() == explorer.y()
            fold.setChecked(True)
            ribbon.setCurrentIndex(0)
            window.resizeDocks([props, explorer], [173, 185], Qt.Orientation.Horizontal)
            for dock in (props, explorer):
                dock.setFloating(True)
                QTest.qWait(30)
                assert dock.isFloating() and dock.isVisible()
                dock.close()
                dock.toggleViewAction().trigger()
                assert dock.isVisible()
            window._workspace_actions["Reset Workspace Layout"].trigger()
            assert props.isVisible() and explorer.isVisible()
            assert not props.isFloating() and not explorer.isFloating()
            for index in range(window.tabs.count()):
                tabs = window.tabs.tabBar()
                if tabs.rect().contains(tabs.tabRect(index).center()):
                    QTest.mouseClick(tabs, Qt.MouseButton.LeftButton, pos=tabs.tabRect(index).center())
                else:
                    window.tabs.setCurrentIndex(index)
                assert window.tabs.currentIndex() == index
                QTest.qWait(25)
                assert props.isVisible() and explorer.isVisible()
            window.tabs.setCurrentWidget(window.tab_loads)
            window.showNormal()
            window.resize(min(850, window.screen().availableGeometry().width()),
                          min(620, window.screen().availableGeometry().height()))
            ribbon.show()
            QTest.qWait(70)
            assert bounds(file).bottom() < bounds(run).top()
            window._on_load_selection_changed(1)
            QTest.qWait(50)
            labels = (window.load_view_title, window.load_view_description, window.load_view_legend)
            before = [(label.geometry(), label.text()) for label in labels]
            window._apply_load_zoom(1.5)
            window._pan_view_pixels("loads", 12, 6)
            window._rotate_view("loads", 15, 5)
            QTest.qWait(80)
            assert [(label.geometry(), label.text()) for label in labels] == before
            assert window.grab().save(str(folder / f"{scale}-{stage}-Constrained.png"))
        window.close()
