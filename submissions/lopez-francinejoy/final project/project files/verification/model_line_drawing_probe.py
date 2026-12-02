"""Exercise direct viewport drawing in both Windows renderers."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PyQt6.QtCore import QPoint, QPointF, QSettings, QTimer, Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QToolButton

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bridge_core as core
from bridge_app import SolverApp
from coordinate_drawing import FrameDrawingDialog
from strux_ui import apply_application_style


def run():
    app = QApplication([])
    apply_application_style(app)
    with TemporaryDirectory() as folder:
        prefs = QSettings(str(Path(folder) / "test.ini"), QSettings.Format.IniFormat)
        with patch("structural_workspace.QSettings", return_value=prefs):
            window = SolverApp()
        window.show()
        window.tabs.setCurrentWidget(window.tab_model)
        app.processEvents()
        draw_button = next(button for button in window.tab_model.findChildren(QToolButton)
                           if button.accessibleName() == "Draw Line on Model")
        assert draw_button.isVisible()
        used = {frozenset((a, b)) for _, a, b in core.MEMBERS}
        for renderer in ("Matplotlib", "OpenGL"):
            window._set_model_renderer(renderer)
            draw_button.click()
            QTest.qWait(650)
            tool = window._model_line_drawing
            assert window._active_renderer == renderer and tool is not None
            points, valid = tool.project(tuple(core.NODES))
            reachable = {}
            for (x, y), visible in zip(points, valid, strict=True):
                if not visible:
                    continue
                position = QPoint(round(x), round(y))
                if tool.viewport.visibleRegion().contains(position):
                    node, _ = tool.snap_joint(QPointF(position))
                    if node is not None:
                        reachable[node] = position
            a, b = next((a, b) for a in reachable for b in reachable
                        if a != b and frozenset((a, b)) not in used
                        and (reachable[a] - reachable[b]).manhattanLength() > 30)
            used.add(frozenset((a, b)))
            results = []

            def accept():
                dialog = app.activeModalWidget()
                if not isinstance(dialog, FrameDrawingDialog):
                    results.append(("Unexpected dialog", str(dialog)))
                    if dialog:
                        dialog.reject()
                    return
                dialog.section.setCurrentIndex(1)
                dialog.accept()
                results.append((dialog.result(), dialog.message.text()))
                if not dialog.result():
                    dialog.reject()

            QTest.mousePress(tool.viewport, Qt.MouseButton.LeftButton, pos=reachable[a])
            assert tool.start == a
            QTest.mouseMove(tool.viewport, reachable[b], 30)
            assert tool.snap == b
            QTimer.singleShot(0, accept)
            QTest.mouseRelease(tool.viewport, Qt.MouseButton.LeftButton, pos=reachable[b])
            assert results == [(1, "")], results
            assert tool.lines == [(a, b)]
            editor = tool.editor
            record = editor.workspace.rows["members.csv"][-1]
            assert (record["start_node"], record["end_node"]) == (str(a), str(b)), record
            QTest.keyClick(tool.viewport, Qt.Key.Key_Escape)
            app.processEvents()
            assert window._model_line_drawing is None and editor.isVisible(), (
                window._model_line_drawing, editor.isVisible())
            print(f"{renderer}: drag added member M{record['member_id']} between {a} and {b}; Esc opened the draft.",
                  flush=True)
        editor.workspace.dirty = False  # Discard this disposable verification draft.
        window._skip_project_close_prompt = True
        window.close()


if __name__ == "__main__":
    run()
