"""Run the actual entry point with isolated preferences and inspect startup."""
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PyQt6 import QtCore
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
mode = sys.argv[1]
expected = "OpenGL" if mode == "fresh" else "Matplotlib"
sys.argv = [str(ROOT / "bridge_app.py")]
with TemporaryDirectory() as folder:
    prefs = QtCore.QSettings(folder + "/fixture.ini", QtCore.QSettings.Format.IniFormat)
    if mode == "explicit":
        prefs.setValue("model_view/renderer", "Matplotlib")
    if mode == "legacy":
        prefs.setValue("model_view/renderer", "PyVista")
    exec_app = QApplication.exec
    errors = []

    def checked_exec(_app):
        def verify():
            win = next(w for w in QApplication.topLevelWidgets() if hasattr(w, "_active_renderer"))
            try:
                assert win._active_renderer == expected, win.statusBar().currentMessage()
                if mode == "fresh":
                    root = ROOT / "verification/phase8_closeout_captures"
                    assert win.load_view_stack.currentWidget() is win._load_gl_view
                    assert win._load_gl_view.isValid()
                    assert win.grab().save(str(root / "125-Default-Loads.png"))
                    win.tabs.setCurrentWidget(win.tab_model)
                    QTest.qWait(250)
                    assert win._renderer_widgets["OpenGL"].isValid()
                    assert win.grab().save(str(root / "125-Default-Model.png"))
                    win._renderer_widgets["OpenGL"]._report_failure("controlled runtime failure")
                    QTest.qWait(300)
                    assert win._active_renderer == "Matplotlib"
                    assert "controlled runtime failure" in win.statusBar().currentMessage()
                    assert win.grab().save(str(root / "125-Fallback.png"))
                print(f"{mode}: entry point selected {expected}; DPR {win.devicePixelRatioF():g}; clean shutdown.")
            except Exception as exc:
                errors.append(exc)
            finally:
                win.close()
        QtCore.QTimer.singleShot(650, verify)
        code = exec_app()
        if errors:
            raise errors[0]
        return code

    with patch("PyQt6.QtCore.QSettings", return_value=prefs), patch.object(QApplication, "exec", checked_exec):
        runpy.run_path(str(ROOT / "bridge_app.py"), run_name="__main__")
