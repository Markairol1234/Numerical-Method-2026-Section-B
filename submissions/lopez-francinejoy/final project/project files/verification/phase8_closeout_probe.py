"""Native closeout checks against the real application widgets."""
from dataclasses import replace
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
from unittest.mock import patch

import numpy as np
from PyQt6.QtCore import QSettings, QTimer, Qt
from PyQt6.QtGui import QImage
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QFileDialog, QPushButton, QTableWidget

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bridge_app as gui
from phase8_renderer_probe import fixture_picking

CAPTURES = Path(__file__).parent / "phase8_closeout_captures"


def capture(window, name):
    assert window.grab().save(str(CAPTURES / f"{name}.png"))


def capture_performance(window, view, stage):
    original = gui.GLBridgeView.paintGL
    counts = []
    current = []
    started = perf_counter()

    def measured(widget):
        start = perf_counter()
        original(widget)
        if widget is view:
            counts.append((perf_counter() - start) * 1000)

    with patch.object(gui.GLBridgeView, "paintGL", measured):
        ids = tuple(id(item) for item in view._bridge_items)
        for index in range(36):
            step = perf_counter()
            if index < 12:
                window._rotate_view("model", 3, 1)
            elif index < 24:
                view._pan_pixels(2, -1)
            else:
                view.zoom(1.01)
            view.repaint()
            QTest.qWait(8)
            current.append((perf_counter() - step) * 1000)
        assert tuple(id(item) for item in view._bridge_items) == ids
    assert counts
    print(f"{stage}: {len(counts)} native paints in {perf_counter()-started:.3f}s; "
          f"paint p50/p95={np.percentile(counts,[50,95]).round(2)} ms; "
          f"input-to-event-drain p50/p95={np.percentile(current,[50,95]).round(2)} ms; zero scene rebuilds")


def run_reference():
    fixture_picking()
    with TemporaryDirectory() as folder:
        prefs = QSettings(folder + "/settings.ini", QSettings.Format.IniFormat)
        with patch("bridge_app.QSettings", return_value=prefs), patch("structural_workspace.QSettings", return_value=prefs):
            window = gui.SolverApp()
            window.showMaximized()
            QTest.qWait(120)
            settings = gui.ViewSettings(renderer="OpenGL", show_load_arrows=True)
            window._apply_model_view_settings(settings)
            QTest.qWait(500)
            view = window._renderer_widgets["OpenGL"]
            loads = window._load_gl_view
            scale = round(loads.devicePixelRatioF() * 100)
            assert window._active_renderer == "OpenGL" and loads.isValid()
            for index in (range(9) if scale == 125 else (1,)):
                window._on_load_selection_changed(index)
                window._draw_model()
                assert window._loads_graphics["arrows"] == window._model_load_graphics["arrows"]
                assert "Graphic scale" in window.load_view_legend.text()
                assert "Graphic scale" in window.model_load_legend.text()
                print(f"DPR {scale}: case {index+1}, matching {len(window._loads_graphics['arrows'])} scaled arrows")
            window._on_load_selection_changed(1)
            window._apply_model_view_settings(replace(settings, load_arrow_scale=1.7))
            assert window._loads_graphics["arrows"] == window._model_load_graphics["arrows"]

            def choose():
                dialog = QApplication.activeModalWidget()
                table = dialog.findChild(QTableWidget)
                table.setCurrentCell(0, 0)
                next(b for b in dialog.findChildren(QPushButton) if b.text() == "Highlight Selected Load").click()
            QTimer.singleShot(0, choose)
            window._inspect_applied_loads()
            assert "#AC2C8C" in {color for _, _, color in window._loads_graphics["arrows"]}
            assert window._loads_graphics["arrows"] == window._model_load_graphics["arrows"]
            assert "Selected contribution" in window.load_view_legend.text()
            capture(window, f"{scale}-Loads-Selected")
            destination = Path(folder) / "viewport.png"
            with patch.object(QFileDialog, "getSaveFileName", return_value=(str(destination), "PNG")):
                window.save_png()
            assert destination.exists() and not QImage(str(destination)).isNull()
            window.tabs.setCurrentWidget(window.tab_model)
            QTest.qWait(120)
            assert view.isValid()
            window.model_overview_button.click()
            assert view._overview_enabled
            window._fit_current_view()
            view.zoom(1.42)
            view._pan_pixels(13, -7)
            window._rotate_view("model", 27, -6)
            QTest.qWait(70)
            capture(window, f"{scale}-Model-Overview")
            saved = window._renderer_camera("model", "OpenGL")
            load_saved = tuple(loads.opts[key] for key in ("elevation", "azimuth", "distance"))
            window._apply_model_view_settings(replace(settings, renderer="Matplotlib"))
            deadline = perf_counter() + 6
            while perf_counter() < deadline:
                QTest.qWait(50)
                mpl_state = window._renderer_camera("model", "Matplotlib")
                if np.allclose(mpl_state[:3], saved[:3]) and np.allclose(mpl_state[3], saved[3], atol=.03):
                    break
            print("Camera saved and transferred to Matplotlib:", saved, mpl_state)
            assert np.allclose(mpl_state[:3], saved[:3])
            assert np.allclose(mpl_state[3], saved[3], atol=.03)
            capture(window, f"{scale}-Camera-Matplotlib")
            window._apply_model_view_settings(settings)
            QTest.qWait(650)
            actual = window._renderer_camera("model", "OpenGL")
            assert np.allclose(actual[:3], saved[:3])
            assert np.allclose(actual[3], saved[3], atol=.03), (actual, saved)
            assert tuple(loads.opts[key] for key in ("elevation", "azimuth", "distance")) == load_saved
            capture(window, f"{scale}-Camera-OpenGL")
            window.tabs.setCurrentWidget(window.tab_loads)
            window._on_load_selection_changed(2)
            assert window._selected_applied_record is None
            window.tabs.setCurrentWidget(window.tab_model)
            if scale == 125:
                capture_performance(window, view, "wireframe with load overlay")
                window._apply_model_view_settings(replace(settings, display_mode="Rendered"))
                capture_performance(window, view, "shaded with load overlay")
                window.run_analysis()
                window.tabs.setCurrentWidget(window.tab_model)
                window._apply_results_view_settings(replace(window.results_view_settings, diagram="Torsion Local X"))
                capture_performance(window, view, "shaded with force diagram")
                capture(window, "125-Force-Diagram")
            loads._report_failure("controlled fallback")
            QTest.qWait(120)
            assert window._active_renderer == "Matplotlib"
            window.close()
            print(f"DPR {scale}: native checks passed, including camera round trip and live PNG export.")


if __name__ == "__main__":
    CAPTURES.mkdir(exist_ok=True)
    app = QApplication([])
    run_reference()
