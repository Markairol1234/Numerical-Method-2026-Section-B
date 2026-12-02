"""Exercise away-and-back detached project dispatch with disposable projects."""
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic, sleep
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def child(base, stage):
    active = "B" if stage == 1 else "A"
    project = base / active
    os.environ["FORTH_BRIDGE_MODEL_DATA"] = str(project)
    import bridge_app as gui
    from project_workspace import ProjectWorkspace
    from result_spreadsheet import NODAL
    from PyQt6.QtCore import QProcess, QSettings
    from PyQt6.QtWidgets import QApplication, QFileDialog

    app = QApplication([])
    prefs = QSettings(str(base / "layout.ini"), QSettings.Format.IniFormat)
    with patch("structural_workspace.QSettings", return_value=prefs), patch("bridge_app.QSettings", return_value=prefs):
        window = gui.SolverApp()
        window.show()
        if os.getenv("FORTH_PROJECT_REPLAY_OPENGL"):
            from PyQt6.QtTest import QTest
            window._apply_model_view_settings(gui.ViewSettings(renderer="OpenGL", show_nodes=True))
            window.tabs.setCurrentWidget(window.tab_model)
            QTest.qWait(350)
            view = window._renderer_widgets["OpenGL"]
            assert view.isValid() and window._active_renderer == "OpenGL"
            assert Path(view._project_key) == project
            assert view._selected_id is None
            assert len(view._node_ids) == 861 and len(view._member_ids) == 2008
        assert window._selected is None
        assert window._analysis_state() == "none"
        assert ProjectWorkspace.open(project).settings["steel_assessment"]["reference"] == f"Candidate {active}"
        if stage == 0:
            window._workspace_actions["Nodes"].trigger()
            editor = window._live_project_editor
            assert editor.workspace.path == project
            editor.select_entity(1)
            editor.reject()
            assert window._live_project_editor is None
            window._workspace_actions["Save Project"].trigger()
        window._workspace_actions["Run Analysis"].trigger()
        assert window._analysis_state() == "current"
        window._workspace_actions[NODAL].trigger()
        sheet = window._result_sheet
        sheet.scenario.setCurrentIndex(sheet.scenario.findData(("case", 1)))
        assert sheet.metadata["project"] == str(project)
        path = base / f"nodal-{stage}.csv"
        with patch.object(QFileDialog, "getSaveFileName", return_value=(str(path), "CSV")):
            sheet.export.click()
        sheet.close()
        with path.open(encoding="utf-8", newline="") as stream:
            records = list(csv.DictReader(stream))
        assert len(records) == 861
        assert all(r["project"] == str(project) and r["scenario_id"] == "1" for r in records)
        assert all(r["analysis_revision"] == sheet.metadata["analysis_revision"] for r in records)
        if stage < 2:
            next_path = base / ("B" if stage == 0 else "A")
            def launch(program, args):
                assert args[-2:] == ["--model-data", str(next_path)]
                return QProcess.startDetached(program, ["-B", __file__, str(base), str(stage+1)])

            with patch.object(QFileDialog, "getExistingDirectory", return_value=str(next_path)), patch.object(
                    gui, "QProcess", SimpleNamespace(startDetached=launch)):
                window._workspace_actions["Open Project"].trigger()
        else:
            window.close()
        app.processEvents()
        assert not window.isVisible()
        (base / f"closed-{stage}.json").write_text(json.dumps({"pid": os.getpid()}), encoding="utf8")


def main():
    from project_workspace import ProjectWorkspace, revision

    original = ROOT / "model_data"
    before = revision(original)
    with TemporaryDirectory() as folder:
        base = Path(folder)
        for label in ("A", "B"):
            draft = ProjectWorkspace.open(original)
            draft.set_assessment_settings({"reference": f"Candidate {label}"})
            if label == "B":
                draft.set_load_parameters({"self_weight_factor": -0.5})
            draft.save(base / label)
        subprocess.run([sys.executable, "-B", __file__, folder, "0"], check=True, timeout=55)
        until = monotonic() + 90
        while not (base / "closed-2.json").exists() and monotonic() < until:
            sleep(.2)
        assert all((base / f"closed-{i}.json").is_file() for i in range(3))
        pids = [json.loads((base / f"closed-{i}.json").read_text())["pid"] for i in range(3)]
        assert len(set(pids)) == 3
        a, b, repeat = [(base / f"nodal-{i}.csv").read_bytes() for i in range(3)]
        assert a == repeat and a != b
        assert revision(original) == before
        print(f"Ribbon Open Project performed detached A/B/A dispatch with PIDs {pids}.")
        print("Three 861-row exports had scoped project, case, and analysis identities and identical A replay; original inputs matched.")
        if os.getenv("FORTH_PROJECT_REPLAY_OPENGL"):
            print("Each detached app used a valid OpenGL Model viewport and its own project geometry and empty initial selection.")


if __name__ == "__main__":
    child(Path(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 1 else main()
