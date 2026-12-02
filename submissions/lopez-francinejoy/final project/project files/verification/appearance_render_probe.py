"""Replay the architectural camera and saved theme in the Windows UI."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from matplotlib.backend_bases import MouseEvent
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from mpl_toolkits.mplot3d import proj3d
import numpy as np
from PyQt6.QtCore import QPoint, QSettings, Qt
from PyQt6.QtGui import QPalette
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QToolBar, QToolButton

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge_app import SolverApp
import bridge_core as core
from strux_ui import DARK_BG, DARK_STYLESHEET, STYLESHEET, apply_application_style


def run():
    app = QApplication([])
    app.setStyle("Fusion")
    apply_application_style(app)
    with TemporaryDirectory() as folder:
        settings_path = str(Path(folder) / "appearance.ini")
        settings = QSettings(settings_path, QSettings.Format.IniFormat)
        with patch("strux_ui.appearance_settings", return_value=settings):
            window = SolverApp()
        window.resize(1024, 768)
        window.show()
        app.processEvents()
        appearance_button = window.findChild(QToolButton, "AppearanceButton")
        assert appearance_button.isVisible()
        appearance = appearance_button.menu()
        light, dark = appearance.actions()
        assert window.ribbon.count() == 7
        quick = window.findChild(QToolBar, "QuickAccess")
        assert window._workspace_actions["Save Project"] in quick.actions()
        assert window._workspace_actions["Save As"] not in quick.actions()
        assert len(window._workspace_actions["Result Tables"].menu().actions()) == 4
        icon = window._workspace_actions["Architectural Render"].icon().cacheKey()
        dark.trigger()
        app.processEvents()
        assert dark.isChecked() and not light.isChecked()
        assert app.styleSheet() == DARK_STYLESHEET
        assert app.palette().color(QPalette.ColorRole.Window).name().upper() == DARK_BG
        assert window._workspace_actions["Architectural Render"].icon().cacheKey() != icon
        settings.sync()
        reopened = QSettings(settings_path, QSettings.Format.IniFormat)
        assert reopened.value("appearance/theme") == "Dark"
        if "--capture" in sys.argv:
            assert window.grab().save(str(Path(__file__).with_name("strux_dark_mode_neutral.png")))
        window._workspace_actions["Architectural Render"].trigger()
        app.processEvents()
        render = window._architectural_render
        canvas = render.findChild(FigureCanvasQTAgg)
        canvas.draw()
        axes = canvas.figure.axes[0]
        controls = {tool.text(): tool for tool in render.findChildren(QToolButton)}
        nodes = np.array(list(core.NODES.values()))[:, (0, 2, 1)]

        def check_framing():
            x, y, _ = proj3d.proj_transform(*nodes.T, axes.get_proj())
            pixels = canvas.figure.transFigure.inverted().transform(
                axes.transData.transform(np.column_stack((x, y))))
            assert np.max(np.abs(pixels - .5)) < .48

        assert axes.name == "3d" and len(axes.collections) >= 2
        check_framing()
        camera = axes.elev, axes.azim
        start = QPoint(canvas.width() // 8, canvas.height() // 2)
        QTest.mousePress(canvas, Qt.MouseButton.LeftButton, pos=start)
        QTest.mouseMove(canvas, start + QPoint(90, -42), 25)
        QTest.mouseRelease(canvas, Qt.MouseButton.LeftButton, pos=start + QPoint(90, -42))
        assert (axes.elev, axes.azim) != camera
        check_framing()
        for elev, azim in ((10, 23), (68, 35), (-25, 139), (88, -112)):
            axes.view_init(elev=elev, azim=azim)
            controls["Fit All"].click()
            check_framing()
        start_limits = axes.get_xlim()
        ratio = canvas.device_pixel_ratio
        wheel = MouseEvent("scroll_event", canvas, start.x() * ratio,
                           (canvas.height() - start.y()) * ratio, button="up", step=1)
        canvas.callbacks.process("scroll_event", wheel)
        assert axes.get_xlim() != start_limits
        before_pan = axes.get_xlim()
        QTest.mousePress(canvas, Qt.MouseButton.MiddleButton, pos=start)
        QTest.mouseMove(canvas, start + QPoint(45, 15), 25)
        QTest.mouseRelease(canvas, Qt.MouseButton.MiddleButton, pos=start + QPoint(45, 15))
        assert axes.get_xlim() != before_pan
        controls["Reset Camera"].click()
        assert (axes.elev, axes.azim) == camera
        if "--capture" in sys.argv:
            assert render.grab().save(str(Path(__file__).with_name("architecture_fitted_controls.png")))
        render.close()
        light.trigger()
        assert app.styleSheet() == STYLESHEET and settings.value("appearance/theme") == "Light"
        assert window._workspace_actions["Architectural Render"].icon().cacheKey() == icon
        window._skip_project_close_prompt = True
        window.close()
    print("Windows 3D orbit, pan, wheel zoom, camera reset, and persistent Light/Dark switching passed.")


if __name__ == "__main__":
    run()
