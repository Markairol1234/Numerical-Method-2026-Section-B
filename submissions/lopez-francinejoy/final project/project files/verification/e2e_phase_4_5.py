"""Disposable project workflow using actual Qt analysis and save callbacks."""
import csv
import hashlib
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def child(folder, edit):
    os.environ["FORTH_BRIDGE_MODEL_DATA"] = str(folder)
    from PyQt6.QtWidgets import QApplication
    from bridge_app import SolverApp
    from forth_bridge_calculation_report import write_calculation_report
    from project_workspace import ProjectWorkspace
    from test_phase4_configuration import configuration

    app = QApplication([])
    window = SolverApp()
    app.processEvents()
    if edit:
        window.param_temperature.setValue(21)
        window._load_configuration = configuration()
        assert window._project_loads_dirty()
    window.run_analysis()
    candidates = [i for i, (_, entry) in enumerate(window.entries)
                  if getattr(entry, "design_method", None) == "User" and entry.id == 101]
    window._selected_idx = candidates[0] if candidates else 0
    window._refresh_results_view()
    u, reactions, factors, label = window._selected_analysis_data()
    assert label and reactions and factors and window._current_member_forces
    digest = hashlib.sha256(u.tobytes()).hexdigest()
    if edit:
        window._write_results_csv(str(folder / "result.csv"))
        with (folder / "result.csv").open(newline="", encoding="utf-8") as f:
            assert len(list(csv.reader(f))) == 2026
        path = write_calculation_report(folder / "audit.pdf",
            load_parameters=window._current_load_params(),
            load_configuration=window._load_configuration)
        assert path.read_bytes().startswith(b"%PDF")
        assert window._save_project()
        assert not window._project_loads_dirty()
        assert ProjectWorkspace.open(folder).settings["load_parameters"]["temperature_change_C"] == 21
        print("Qt edited load, solved custom combination, inspected, exported, generated PDF and saved.")
    window._skip_project_close_prompt = True
    window.close()
    app.processEvents()
    assert not window.isVisible()
    print(f"DISPLACEMENT_SHA256 {digest}", flush=True)


def main():
    from project_workspace import ProjectWorkspace, revision

    original = ROOT / "model_data"
    initial = revision(original)
    with TemporaryDirectory() as temp:
        workspace = ProjectWorkspace.open(original)
        section = dict(workspace.rows["sections.csv"][0])
        section["area_m2"] = str(float(section["area_m2"]) * 1.01)
        workspace.edit("sections.csv", 0, section)
        target = workspace.save(Path(temp) / "Edited bridge")
        print("Edited temporary section through project model editor backend.", flush=True)
        def launch(path, mode):
            run = subprocess.run([sys.executable, "-B", __file__, str(path), mode],
                                 check=True, text=True, capture_output=True, timeout=110)
            print(run.stdout, end="", flush=True)
            return next(line for line in run.stdout.splitlines()
                        if line.startswith("DISPLACEMENT_SHA256"))
        before = launch(target, "edit")
        after = launch(target, "reopen")
        assert before == after
        original_response = launch(original, "restore")
        assert original_response != after
        assert revision(original) == initial
        print("Fresh Qt reopen matched edited displacement bytes. Original project restored and unchanged.",
              flush=True)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        child(Path(sys.argv[1]), sys.argv[2] == "edit")
    else:
        main()
