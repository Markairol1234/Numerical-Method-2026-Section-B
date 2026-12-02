"""Native detached A/B/A verification. Supply FORTH_PHASE6_PROBE_DIR."""
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic, sleep
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
base = Path(os.environ["FORTH_PHASE6_PROBE_DIR"])


def metadata(label):
    return {"reference": f"Candidate {label}", "edition": "Fixture",
            "source": "Disposable verification fixture",
            "members": {"M1": {"notes": f"Member {label}", "effective_length_m": 3 if label == "A" else 4}}}


def child(stage):
    label = "B" if stage == 1 else "A"
    target = base / label
    os.environ["FORTH_BRIDGE_MODEL_DATA"] = str(target)
    import bridge_app as gui
    import bridge_core as core
    from PyQt6.QtCore import QEventLoop, QProcess, QTimer
    from PyQt6.QtWidgets import (QApplication, QFileDialog, QInputDialog,
                                 QMessageBox, QPushButton, QTableWidget)
    from project_workspace import ProjectWorkspace
    from result_envelope_dialog import ResultEnvelopeDialog

    app = QApplication([])
    window = gui.SolverApp()
    window.run_analysis()
    identity = window._result_provenance()
    folder = base / f"outputs-{stage}"
    folder.mkdir()
    errors = []
    def inspect():
        dialog = app.activeModalWidget()
        try:
            table = dialog.findChild(QTableWidget)
            assert table.rowCount() == 8
            assert all(table.item(0, col).text() == value for col, value in (
                (1, "Candidate pending bridge review"), (2, "Provisional input"), (3, "Unsupported limit state")))
            buttons = {button.text(): button for button in dialog.findChildren(QPushButton)}
            if stage == 0:
                edited = metadata("A")
                edited["members"]["M1"]["notes"] += " saved"
                with patch.object(QInputDialog, "getMultiLineText",
                                  return_value=(json.dumps(edited), True)):
                    buttons["Edit Assessment Reference"].click()
            assert window._analysis_state() == "current" and identity == window._result_provenance()
            with patch.object(QFileDialog, "getSaveFileName", return_value=(str(folder/"design.csv"), "")):
                buttons["Export Member Applicability"].click()
        except Exception as error:
            errors.append(error)
        finally:
            dialog.accept()

    with patch.object(QMessageBox, "warning", side_effect=AssertionError("Unexpected warning")):
        QTimer.singleShot(0, inspect)
        window._open_steel_assessment()
    if errors:
        raise errors[0]
    with (folder/"design.csv").open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 8
    for row in rows:
        assert row["member"] == "M1" and row["project"] == str(target)
        assert not row["utilization"] and not row["resistance"]
        assert row["analysis_revision"] == identity["analysis_revision"]
        assert row["scenario_id"] == "1" and json.loads(row["factors"]) == {"1": 1}
        assert len(json.loads(row["compatible_demand"])["forces"]) == 6
        assert json.loads(row["assessment_inputs"]) == ProjectWorkspace.open(target).settings["steel_assessment"]
    with patch.object(gui, "OUTPUT_DIR", folder), patch.object(gui.QDesktopServices, "openUrl", return_value=True):
        window.export_calculation_report_button.click()
    envelope = ResultEnvelopeDialog(window)
    envelope.scope.setCurrentText("Selected scenario IDs")
    envelope.custom.setText("case:1")
    envelope.start_compute()
    loop = QEventLoop()
    envelope.job.finished.connect(loop.quit)
    deadline = QTimer()
    deadline.setSingleShot(True)
    deadline.timeout.connect(loop.quit)
    deadline.start(30000)
    loop.exec()
    assert envelope.results is not None, envelope.status.text()
    with patch.object(QFileDialog, "getSaveFileName", return_value=(str(folder/"envelope.pdf"), "")):
        envelope.report()
    envelope.close()
    window.param_temperature.setValue(window.param_temperature.value() + 1)
    assert window._analysis_state() == "stale"
    window.param_temperature.setValue(window.param_temperature.value() - 1)
    (base/f"result-{stage}.json").write_text(json.dumps({"pid":os.getpid(), "rows":rows}), encoding="utf-8")
    if stage < 2:
        next_path = base / ("B" if stage == 0 else "A")
        def launch(program, args):
            assert args[-2:] == ["--model-data", str(next_path)]
            return QProcess.startDetached(program, ["-B", __file__, str(stage+1)])
        action = next(action for menu in window.legacy_workspace_menu.actions() if menu.menu()
                      for action in menu.menu().actions() if action.text() == "Open Database Folder...")
        with patch.object(QFileDialog,"getExistingDirectory",return_value=str(next_path)), patch.object(
                gui, "QProcess", SimpleNamespace(startDetached=launch)):
            action.trigger()
    else:
        window._skip_project_close_prompt = True
        window.close()
    app.processEvents()
    assert not window.isVisible()
    (base/f"closed-{stage}").touch()


def main():
    from project_workspace import ProjectWorkspace, revision
    original = ROOT/"model_data"
    before = revision(original)
    base.mkdir()
    for label in ("A", "B"):
        draft = ProjectWorkspace.open(original)
        draft.set_assessment_settings(metadata(label))
        if label == "B":
            draft.set_load_parameters({"self_weight_factor": -0.5})
        draft.save(base/label)
    subprocess.run([sys.executable,"-B",__file__,"0"],check=True,timeout=100)
    until = monotonic()+160
    while not (base/"closed-2").exists() and monotonic()<until:
        sleep(.2)
    assert all((base/f"closed-{i}").exists() for i in range(3))
    a,b,repeat = [json.loads((base/f"result-{i}.json").read_text(encoding="utf-8")) for i in range(3)]
    assert a["rows"] == repeat["rows"] and a["rows"] != b["rows"]
    assert revision(original) == before
    print("A/B/A matching full assessment CSV replay, distinct B metadata/analysis, original intact.")
    print("Tracked native process IDs:",[r["pid"] for r in (a,b,repeat)])


if __name__ == "__main__":
    child(int(sys.argv[1])) if len(sys.argv)>1 else main()
