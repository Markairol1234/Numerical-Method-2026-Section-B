"""Native verification of Section 29 navigation, alignment and fixed load text."""
from pathlib import Path
import os
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PyQt6.QtCore import QSettings, Qt, QPoint
from PyQt6.QtTest import QTest
from mpl_toolkits.mplot3d import proj3d
import numpy as np

from PyQt6.QtWidgets import QApplication, QDockWidget, QToolBar, QToolButton

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge_app import SolverApp, NODES

app = QApplication([])
with TemporaryDirectory() as folder:
    prefs = QSettings(folder + "/layout.ini", QSettings.Format.IniFormat)
    with patch("structural_workspace.QSettings", return_value=prefs):
        w = SolverApp()
        w.showMaximized()
        QTest.qWait(150)
        w.ribbon.show()
        QTest.qWait(100)
        dock = w.findChild(QDockWidget, "StructuralExplorer")
        props = w.findChild(QDockWidget, "StructuralProperties")
        assert dock.isVisible() and props.isVisible()
        assert w.ribbon.width() == w.width()
        assert dock.y() >= w.menuWidget().geometry().bottom()
        assert dock.y() == props.y()
        file = w.findChild(QToolButton, "WorkspaceFile")
        report = w._workspace_actions["Calculation Report"]
        assert report in file.menu().actions() and report in w.findChild(QToolBar, "QuickAccess").actions()
        assert w.ribbon.count() == 7
        assert abs(file.height() - w.ribbon.tabBar().tabRect(0).height()) <= 2
        assert abs(file.mapTo(w.ribbon, QPoint()).y() - w.ribbon.tabBar().y()) <= 2, (file.geometry(), w.ribbon.tabBar().geometry(), w.ribbon.tabBar().tabRect(0))
        active = w.ribbon.currentIndex()
        file.menu().popup(file.mapToGlobal(QPoint(0, file.height())))
        QTest.qWait(50)
        assert file.menu().isVisible() and w.ribbon.currentIndex() == active
        prefix = os.environ["FORTH_LAYOUT_CAPTURE"]
        assert w.grab().save(prefix + "-File.png")
        QTest.keyClick(file.menu(), Qt.Key.Key_Escape)
        w.tabs.setCurrentWidget(w.tab_loads)
        QTest.qWait(100)
        w._on_load_selection_changed(1)
        QTest.qWait(80)
        labels = (w.load_view_title, w.load_view_description, w.load_view_legend)
        before = [(label.geometry().getRect(), label.text(), label.styleSheet()) for label in labels]
        size = w.canvas.size()
        assert w.grab().save(prefix + "-BeforeZoom.png")
        w._apply_load_zoom(1.5)
        QTest.qWait(100)
        assert w.canvas.size() != size
        assert [(label.geometry().getRect(), label.text(), label.styleSheet()) for label in labels] == before
        assert w.grab().save(prefix + "-AfterZoom.png")
        w._pan_view_pixels("loads", 12, 6)
        w._rotate_view("loads", 15, 5)
        QTest.qWait(80)
        assert [(label.geometry().getRect(), label.text(), label.styleSheet()) for label in labels] == before
        for tab in range(w.tabs.count()):
            w.tabs.setCurrentIndex(tab)
            QTest.qWait(70)
            assert dock.isVisible() and props.isVisible()
            assert w.grab().save(prefix + f"-Tab{tab}.png")
        w.showNormal()
        w.resize(min(1180, w.screen().availableGeometry().width()),
                 min(770, w.screen().availableGeometry().height()))
        w.ribbon.hide()
        QTest.qWait(80)
        assert dock.y() == props.y()
        w.tabs.setCurrentWidget(w.tab_loads)
        w._fit_view("loads")
        QTest.qWait(60)
        assert w._load_zoom_factor == 1.0
        assert w.canvas.size() == w.load_scroll.viewport().size()
        assert w.grab().save(prefix + "-Constrained.png")
        def assert_fit():
            w._fit_view("loads")
            QTest.qWait(70)
            w.canvas.draw()
            axes = w.fig.axes[0]
            x, y, z = np.asarray(list(NODES.values())).T
            px, py, _ = proj3d.proj_transform(x, z, y, axes.get_proj())
            points = axes.transData.transform(np.column_stack((px, py)))
            bounds = w.canvas.figure.bbox
            assert np.all(points >= -2) and np.all(points <= (bounds.width + 2, bounds.height + 2)), points.min(axis=0)
        assert_fit()
        w.resizeDocks([props, dock], [170, 190], Qt.Orientation.Horizontal)
        w._on_load_selection_changed(2)
        QTest.qWait(60)
        assert "RAILWAY" in w.load_view_title.text()
        if not w._load_viewer_expanded:
            w._toggle_load_viewer_expanded()
        assert w.load_sidebar.isHidden()
        w._toggle_fullscreen()
        QTest.qWait(80)
        assert w.isFullScreen()
        assert_fit()
        w._toggle_fullscreen()
        QTest.qWait(80)
        assert not w.isFullScreen()

        w.tabs.setCurrentWidget(w.tab_model)
        QTest.qWait(80)
        assert w.grab().save(prefix + "-Model.png")
        if os.environ.get("QT_SCALE_FACTOR") in ("1", "2"):
            w._workspace_actions["Members"].trigger()
            editor = w._live_project_editor
            QTest.qWait(70)
            assert editor.grab().save(prefix + "-Members.png")
            editor.reject()
            w._workspace_actions["Model Settings"].trigger()
            settings = w._model_view_dialog
            QTest.qWait(60)
            assert settings.grab().save(prefix + "-Settings.png")
            settings.close()
        dock.close()
        w._workspace_actions["Reset Workspace Layout"].trigger()
        assert dock.isVisible()
        assert w.dockWidgetArea(dock) == Qt.DockWidgetArea.RightDockWidgetArea
        w.close()
print("Seven ribbon pages plus independent File menu, report action identity, full width, aligned docks, reset, five workspaces, constrained fit canvas sizing, and fixed text through zoom, pan and rotation passed.")
