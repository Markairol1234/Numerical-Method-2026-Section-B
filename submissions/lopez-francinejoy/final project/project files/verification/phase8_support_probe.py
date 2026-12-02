"""Solve a disposable fixed-support fixture and verify the displayed actions."""
from dataclasses import replace
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from PyQt6.QtCore import QSettings
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
FORCES = (13.0, -17.0, 19.0)
MOMENTS = (-23.0, 29.0, -31.0)


def child(project, node):
    os.environ["FORTH_BRIDGE_MODEL_DATA"] = str(project)
    import bridge_app as gui
    app = QApplication([])
    prefs = QSettings(str(project.parent / "settings.ini"), QSettings.Format.IniFormat)
    with patch("bridge_app.QSettings", return_value=prefs), patch("structural_workspace.QSettings", return_value=prefs):
        window = gui.SolverApp()
        window.showMaximized()
        window._apply_model_view_settings(gui.ViewSettings(renderer="OpenGL", show_reaction_arrows=True))
        window._on_load_selection_changed(next(i for i, (_, item) in enumerate(window.entries) if item.id == 100))
        window.run_analysis()
        assert window._analysis_state() == "current"
        window.tabs.setCurrentWidget(window.tab_model)
        view = window._renderer_widgets["OpenGL"]
        QTest.qWait(250)
        assert view.isValid()
        result = window.results_by_case[100]
        expected = -np.array(FORCES + MOMENTS)
        observed = np.r_[result.reactions[node], result.reaction_moments[node]]
        np.testing.assert_allclose(observed, expected, rtol=0, atol=1e-9)
        for index, (axis, value) in enumerate(zip(("Fx", "Fy", "Fz", "Mx", "My", "Mz"), expected)):
            window._apply_results_view_settings(replace(window.results_view_settings,
                                                       reaction_component=axis, decimal_places=3))
            unit = "kN" if index < 3 else "kN.m"
            assert any(label == f"N{node} {axis} {value:+.3f} {unit}"
                       for _, label in window._model_text_labels)
            if index < 3:
                arrows = window._model_arrow_segments(include_loads=False)
                assert len(arrows) == 1
                start, end, _ = arrows[0]
                np.testing.assert_allclose(start, gui._pt(gui.NODES[node]), rtol=0, atol=1e-9)
                displacement = np.subtract(end, start)
                axis_index = (0, 2, 1)[index]
                assert displacement[axis_index] * value > 0
                np.testing.assert_allclose(np.delete(displacement, axis_index), 0, atol=1e-9)
            else:
                segments, color = window._display_reaction_moments[0]
                model_segment = segments[0][:, (0, 2, 1)] - np.asarray(gui.NODES[node])
                normal = np.cross(*model_segment)[index - 3]
                assert normal * value > 0
            if index == 5 and os.environ.get("STRUX_CAPTURE_SUPPORT_PROBE") == "1":
                window._focus_renderer_on(node)
                QTest.qWait(90)
                assert window.grab().save(str(ROOT / "verification/phase8_closeout_captures/125-Support-Mz.png"))
        for renderer in ("Matplotlib", "OpenGL"):
            window._set_model_renderer(renderer)
            window._apply_results_view_settings(replace(
                window.results_view_settings, reaction_component="Fy,Mz", decimal_places=3))
            QTest.qWait(100)
            assert window._active_renderer == renderer
            arrows = window._model_arrow_segments(include_loads=False)
            assert len(arrows) == 1
            displacement = np.subtract(arrows[0][1], arrows[0][0])
            np.testing.assert_allclose(displacement[:2], 0, atol=1e-9)
            assert displacement[2] * expected[1] > 0
            assert len(window._display_reaction_moments) == 1
            segments, _ = window._display_reaction_moments[0]
            segment = segments[0][:, (0, 2, 1)] - np.asarray(gui.NODES[node])
            assert np.cross(*segment)[2] * expected[5] > 0
            labels = {label for _, label in window._model_text_labels}
            assert f"N{node} Fy {expected[1]:+.3f} kN · Mz {expected[5]:+.3f} kN.m" in labels
            print(f"{renderer}: simultaneous Fy arrow and Mz glyph passed.", flush=True)
        window.param_temperature.setValue(17)
        assert window._analysis_state() == "stale" and not window._display_reaction_moments
        assert not window._model_arrow_segments(include_loads=False)
        window._skip_project_close_prompt = True
        window.close()
        print(f"N{node}: six computed reactions {observed.tolist()} in kN, kN.m. "
              "Independent fixed-DOF result, labels, positions, signs and stale clearing verified.")


def main():
    from project_workspace import ProjectWorkspace, revision

    original = ROOT / "model_data"
    before = revision(original)
    with TemporaryDirectory() as folder:
        target = Path(folder) / "fixed-support"
        draft = ProjectWorkspace.open(original)
        support = draft.rows["supports.csv"][0]
        node = int(support["node_id"])
        support.update(dict.fromkeys(("RX", "RY", "RZ"), "1"))
        loads = []
        for kind, values in (("nodal_force", FORCES), ("nodal_moment", MOMENTS)):
            for axis, value in zip("XYZ", values):
                loads.append({"kind": kind, "direction": axis + ("+" if value > 0 else "-"),
                              "target": node, "value": abs(value)})
        draft.set_load_configuration({"manual_cases": [{"id": 100, "name": "Fixed-support verification",
                                                        "loads": loads}]})
        draft.save(target)
        subprocess.run([sys.executable, "-u", __file__, str(target), str(node)], check=True, timeout=120)
    assert revision(original) == before


if __name__ == "__main__":
    child(Path(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 1 else main()
