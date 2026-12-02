"""Compare matched viewport updates in native Qt at DPR 1.25."""
from dataclasses import replace
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
from unittest.mock import patch

import numpy as np
from PyQt6.QtCore import QSettings
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge_app import SolverApp, ViewSettings


def measure(window, stagespec, how):
    selected = window._active_renderer
    canvas = window.model_canvas if selected == "Matplotlib" else window._renderer_widgets["OpenGL"]
    model_items = tuple(canvas._bridge_items) if selected == "OpenGL" else tuple(window.model_axes.collections)
    samples = []
    for index in range(24):
        start = perf_counter()
        if index < 8:
            window._rotate_view("model", 3, 1)
        elif index < 16:
            window._pan_view_pixels("model", 2, -1)
        else:
            window._apply_zoom(1.015, "model")
        if selected == "Matplotlib":
            canvas.draw()
        else:
            canvas.repaint()
        QTest.qWait(8)
        samples.append((perf_counter() - start) * 1000)
    assert tuple(canvas._bridge_items if selected == "OpenGL" else window.model_axes.collections) == model_items
    print(f"{selected} | {stagespec} | {how} | DPR {canvas.devicePixelRatioF():g} | "
          f"viewport {window.model_view_stack.width()}x{window.model_view_stack.height()} logical px | "
          f"24 updates p50/p95 {np.percentile(samples, [50, 95]).round(2)} ms | no rebuilds")


app = QApplication([])
with TemporaryDirectory() as folder:
    prefs = QSettings(folder + "/views.ini", QSettings.Format.IniFormat)
    prefs.setValue("model_view/renderer", "Matplotlib")
    with patch("bridge_app.QSettings", return_value=prefs), patch("structural_workspace.QSettings", return_value=prefs):
        window = SolverApp()
        window.showMaximized()
        window.tabs.setCurrentWidget(window.tab_model)
        window._on_load_selection_changed(1)
        base = ViewSettings(color_coding="By Member Type", show_load_arrows=True)
        for mode in ("Wireframe", "Rendered"):
            for renderer in ("Matplotlib", "OpenGL"):
                window._apply_model_view_settings(replace(base, renderer=renderer, display_mode=mode))
                QTest.qWait(550)
                assert window._active_renderer == renderer
                window._set_model_view_preset("3D")
                window._fit_view("model")
                QTest.qWait(280)
                measure(window, mode, "C2")
        window.close()
