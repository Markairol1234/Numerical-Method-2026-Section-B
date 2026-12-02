"""Timed native Windows renderer switches with resize and camera controls."""
from pathlib import Path
from statistics import median
import sys
from time import perf_counter

from PyQt6.QtWidgets import QApplication

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge_app import SolverApp


def main():
    app = QApplication([])
    start = perf_counter()
    window = SolverApp()
    app.processEvents()
    print(f"Window construction and first event processing: {perf_counter()-start:.3f} s")
    window.tabs.setCurrentWidget(window.tab_model)
    assert "OpenGL" in window._available_renderers()
    times = {"Matplotlib": [], "OpenGL": []}
    for n in range(3):
        for renderer in times:
            start = perf_counter()
            window.model_view_settings.renderer = renderer
            window._set_model_renderer(renderer)
            window.showNormal()
            window.resize(920 + n*25, 690 + n*20)
            window._reset_model_camera()
            app.processEvents()
            assert window._active_renderer == renderer
            if renderer == "OpenGL":
                widget = window._renderer_widgets[renderer]
                assert widget.isValid()
                assert not widget.grabFramebuffer().isNull()
            times[renderer].append(perf_counter() - start)
    for renderer, values in times.items():
        print(f"{renderer} switch/resize/reset 3 runs, seconds min/median/max: "
              f"{min(values):.3f}/{median(values):.3f}/{max(values):.3f}")
    window._skip_project_close_prompt = True
    window.close()
    app.processEvents()
    assert not window.isVisible()
    print("Window closed cleanly.")


if __name__ == "__main__":
    main()
