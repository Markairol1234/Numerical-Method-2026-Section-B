"""Controlled Windows Qt startup, draft editing, and renderer checks."""
import json
import os
from pathlib import Path
import sys

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication, QPushButton, QTextEdit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge_app import SolverApp
from test_phase4_configuration import configuration


def main():
    app = QApplication([])
    window = SolverApp()
    app.processEvents()
    assert window.param_temperature.value() == 15
    assert window.combination_table.rowCount() == 30

    def enter_draft():
        dialog = app.activeModalWidget()
        assert dialog is not None
        dialog.findChild(QTextEdit).setPlainText(json.dumps(configuration()))
        next(button for button in dialog.findChildren(QPushButton)
             if button.text() == "Validate and apply").click()

    QTimer.singleShot(0, enter_draft)
    window._edit_load_configuration()
    assert window._project_loads_dirty()
    window.run_analysis()
    assert window._analysis_state() == "current"
    assert window.combination_table.rowCount() == 31
    assert [combo.id for combo, *_ in window.combination_analysis] == [101]
    assert len(window.results_by_case) == 10
    window.param_temperature.setValue(-3)
    assert window._analysis_state() == "stale"
    window._reset_parameters()
    assert window._analysis_state() == "current"
    print("Qt draft validation, pending save, signed custom selection and stale guard passed.",
          flush=True)

    window.tabs.setCurrentWidget(window.tab_model)
    window.model_view_settings.show_load_arrows = True
    window.model_view_settings.load_selection = "User:101"
    expected = window._model_arrow_segments()
    window._draw_model()
    app.processEvents()
    print(f"Matplotlib Model canvas initialized, arrow segments: {len(expected)}", flush=True)
    assert expected
    if os.environ.get("QT_QPA_PLATFORM") != "offscreen":
        assert "OpenGL" in window._available_renderers()
        window.model_view_settings.renderer = "OpenGL"
        window._set_model_renderer("OpenGL")
        window._draw_model()
        def check_context():
            widget = window._renderer_widgets["OpenGL"]
            assert widget.isValid()
            widget.makeCurrent()
            assert widget.context().isValid()
            assert len(widget._bridge_items) >= len(expected)
            assert window._model_arrow_segments() == expected
            widget.grabFramebuffer()
            print("OpenGL context and framebuffer valid; shared Model overlay geometry verified.",
                  flush=True)
            app.quit()
        QTimer.singleShot(1000, check_context)
        window._skip_project_close_prompt = True
        sys.exit(app.exec())
    window._skip_project_close_prompt = True
    window.close()


if __name__ == "__main__":
    main()
