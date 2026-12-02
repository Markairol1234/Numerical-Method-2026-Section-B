"""Native Qt project replay using isolated disposable project copies."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def child(folder, edited):
    os.environ["FORTH_BRIDGE_MODEL_DATA"] = str(folder)
    from PyQt6.QtCore import QEventLoop, QTimer
    from PyQt6.QtWidgets import QApplication
    from bridge_app import SolverApp
    from result_envelope_dialog import ResultEnvelopeDialog

    app = QApplication([])
    window = SolverApp()
    window.run_analysis()
    data = {}
    for identifier in (101, 102):
        window._selected_idx = next(i for i, (_, entry) in enumerate(window.entries)
                                    if entry.id == identifier)
        window._refresh_results_view()
        meta = window._selected_result_metadata()
        data[str(identifier)] = (meta["scenario_name"], meta["factors"],
                                 sha256(window._current_displacements.tobytes()).hexdigest())
    assert data["101"][0] == data["102"][0]
    assert data["101"][1:] != data["102"][1:]
    dialog = ResultEnvelopeDialog(window)
    dialog.scope.setCurrentText("All combinations")
    dialog.start_compute()
    loop = QEventLoop()
    dialog.job.finished.connect(loop.quit)
    QTimer.singleShot(30000, loop.quit)
    loop.exec()
    assert dialog.results is not None, dialog.status.text()
    data["envelope"] = dialog.results["Member"]["M1"]["shear_z_kN"]
    data["revision"] = window._result_provenance()["analysis_revision"]
    if edited:
        window.param_temperature.setValue(16)
        assert window._analysis_state() == "stale"
        try:
            window._selected_result_metadata()
        except ValueError:
            pass
        else:
            raise AssertionError("stale results export allowed")
        window.run_analysis()
        assert window._analysis_state() == "current"
        assert window._result_provenance()["analysis_revision"] != data["revision"]
    print(json.dumps(data))
    dialog.close()
    window._skip_project_close_prompt = True
    window.close()
    app.processEvents()
    assert not window.isVisible()


def main():
    from project_workspace import ProjectWorkspace, revision
    from test_phase4_configuration import configuration

    original = ROOT / "model_data"
    fingerprint = revision(original)
    with TemporaryDirectory() as folder:
        paths = []
        for index, force in enumerate((11, 33)):
            workspace = ProjectWorkspace.open(original)
            load = configuration()
            load["manual_cases"][0]["loads"][0]["value"] = force
            load["user_combinations"].append({"id":102,"name":"Reverse","factors":{"100":3}})
            load["execute_combination_ids"].append(102)
            workspace.set_load_configuration(load)
            paths.append(workspace.save(Path(folder) / f"Project {index}"))
        def run(path, edited):
            process = subprocess.run([sys.executable,"-B",__file__,str(path),str(edited)],
                                     capture_output=True,text=True,timeout=80)
            if process.returncode:
                raise RuntimeError(process.stdout + process.stderr)
            return json.loads(process.stdout.splitlines()[-1])
        a = run(paths[0],False)
        b = run(paths[1],True)
        replay = run(paths[0],False)
        assert a == replay
        assert a["revision"] != b["revision"] and a["101"][2] != b["101"][2]
        assert revision(original) == fingerprint
        print("Native project A -> B -> A replay matched hashes. Same names preserved distinct "
              "factors/results, stale export rejected, reanalysis changed revision, source unchanged.")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        child(Path(sys.argv[1]), sys.argv[2] == "True")
    else:
        main()
