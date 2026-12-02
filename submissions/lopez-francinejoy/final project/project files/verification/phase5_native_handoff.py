"""Instrument the production project-open action without reloading live solver globals."""
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic, sleep
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def child(base, stage):
    target = base / ("B" if stage == 1 else "A")
    os.environ["FORTH_BRIDGE_MODEL_DATA"] = str(target)
    import numpy as np
    from PyQt6.QtCore import QEventLoop, QProcess, QTimer
    from PyQt6.QtWidgets import QApplication, QFileDialog, QMessageBox
    import bridge_app as gui
    import bridge_core as core
    from result_envelope_dialog import ResultEnvelopeDialog

    app = QApplication([])
    window = gui.SolverApp()
    app.processEvents()
    window.run_analysis()
    assert window._analysis_state() == "current"
    window.tabs.setCurrentWidget(window.tab_results)

    def select(kind, identifier):
        group = "Load Case" if kind == "case" else "User"
        window._switch_load_category(group)
        index = next(i for i, (category, value) in enumerate(window.entries)
                     if value.id == identifier and category == group)
        window._on_load_selection_changed(index)
        window._refresh_results_view()
        return window._selected_result_metadata()

    select("case", 4)
    first = select("combination", 101)
    first_response = window._current_displacements.copy()
    meta = select("combination", 102)
    np.testing.assert_allclose(window._current_displacements, -1.5 * first_response,
                               rtol=1e-11, atol=1e-12)
    assert first["scenario_name"] == meta["scenario_name"]
    assert first["scenario_id"] != meta["scenario_id"] and first["factors"] != meta["factors"]
    window.selected_member_combo.setCurrentText("M1")
    window._show_detail("M1")
    detail = window.detail.toPlainText()
    assert "MEMBER M1" in detail and core.member_section_id("M1") in detail
    assert core.member_material_id("M1") in detail
    assert window.selected_member_table.rowCount() == 2 and window.selected_member_table.columnCount() == 7
    profile = window._current_member_diagrams["M1"]
    assert all(len(profile[key]) == len(profile["stations"])
               for key in ("axial", "shear_y", "shear_z", "torsion", "moment_y", "moment_z"))
    assert np.isclose(np.dot(profile["local_y"], profile["local_z"]), 0)
    np.testing.assert_allclose(profile["local_chord_relative_m"][[0, -1]], 0, atol=1e-12)
    assert len(window.selected_member_figure.axes) == 4

    dialog = ResultEnvelopeDialog(window)
    dialog.scope.setCurrentText("All combinations")
    dialog.station_member.setText("M1")
    progress = []
    def wait(job):
        loop = QEventLoop()
        timer = QTimer()
        timer.setSingleShot(True)
        timer.timeout.connect(loop.quit)
        job.finished.connect(loop.quit)
        timer.start(30000)
        loop.exec()
        assert dialog.job is None, dialog.status.text()

    dialog.start_compute()
    job = dialog.job
    assert job is not None, dialog.status.text()
    job.progress.connect(progress.append)
    dialog.start_compute()
    assert dialog.job is job
    wait(job)
    assert dialog.results and progress, dialog.status.text()
    assert dialog.provenance["analysis_revision"] == meta["analysis_revision"]
    dialog.start_compute()
    assert dialog.job is None and "cached" in dialog.status.text()
    m1 = dialog.results["Member"]["M1"]
    assert all(record["scenario"][1] in {101, 102} and len(record["state"]) == 6
               for quantities in m1.values() for record in quantities.values())
    folder = base / f"outputs-{stage}"
    folder.mkdir()
    def read_first(path):
        with path.open(newline="", encoding="utf-8") as f:
            return next(csv.DictReader(f))
    with patch.object(QMessageBox, "information"), patch.object(QMessageBox, "critical",
             side_effect=AssertionError("Qt export error")), patch.object(
             QFileDialog, "getSaveFileName", return_value=(str(folder/"results.csv"), "")):
        window.export_results_button.click()
    for suffix in ("stations", "nodes-results", "member-ends"):
        row = read_first(folder / f"results.{suffix}.csv")
        assert row["analysis_revision"] == meta["analysis_revision"] and row["scenario_id"] == "102"
        assert row["factors"] == meta["factors"], row
    with patch.object(QFileDialog, "getSaveFileName", return_value=(str(folder/"envelope.csv"), "")):
        dialog.export()
    assert read_first(folder/"envelope.csv")["analysis_revision"] == meta["analysis_revision"]
    with patch.object(gui, "OUTPUT_DIR", folder), patch.object(gui.QDesktopServices, "openUrl", return_value=True):
        window.export_calculation_report_button.click()
    with patch.object(QFileDialog, "getSaveFileName", return_value=(str(folder/"envelope.pdf"), "")):
        dialog.report()
    pdfs = [folder/"forth_bridge_outputs"/"Forth_Bridge_Calculation_Report.pdf", folder/"envelope.pdf"]
    assert all(path.read_bytes().startswith(b"%PDF") for path in pdfs)
    # Bundled PDF renderer is separate from the application venv.
    for i, pdf in enumerate(pdfs):
        code = ("import pypdfium2 as p,sys; "
                "d=p.PdfDocument(sys.argv[1]); print(' '.join("
                "page.get_textpage().get_text_range() for page in d))")
        text = subprocess.check_output([os.environ["FORTH_PDF_PYTHON"], "-c", code, str(pdf)],
                                       encoding="utf-8", errors="replace")
        text = " ".join(text.split())
        assert meta["analysis_revision"] in text and meta["model_revision"] in text
        assert str(target) in text and "kN" in text
        assert ("scenario_id: 102" if i == 0 else "All combinations") in text
    digest = hashlib.sha256(window._current_displacements.tobytes()).hexdigest()
    if stage == 1:
        window.param_temperature.setValue(16)
        assert window._analysis_state() == "stale"
        dialog.export()
        assert "current analysis" in dialog.status.text()
        window.run_analysis()
        assert window._result_provenance()["analysis_revision"] != meta["analysis_revision"]
        window.param_temperature.setValue(15)
        window.run_analysis()
    dialog.close()
    pid = os.getpid()
    result = {"pid": pid, "metadata": meta, "displacement": digest, "envelope": m1,
              "progress": len(progress)}
    (base/f"result-{stage}.json").write_text(json.dumps(result), encoding="utf-8")
    if stage < 2:
        next_path = base / ("B" if stage == 0 else "A")
        def launch(program, args):
            assert Path(args[1]).resolve() == ROOT/"bridge_app.py"
            assert args[-2:] == ["--model-data", str(next_path)]
            # Delegate to real Qt detached launch with the instrumented entry point.
            return QProcess.startDetached(program, ["-B", __file__, str(base), str(stage+1)])
        action = next(action for menu in window.legacy_workspace_menu.actions() if menu.menu()
                      for action in menu.menu().actions() if action.text() == "Open Database Folder...")
        from types import SimpleNamespace
        with patch.object(QFileDialog, "getExistingDirectory", return_value=str(next_path)), patch.object(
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
    from test_phase4_configuration import configuration
    original = ROOT / "model_data"
    before = revision(original)
    with TemporaryDirectory(prefix="forth-native-handoff-") as folder:
        base = Path(folder)
        for label, force in (("A", 11), ("B", 33)):
            workspace = ProjectWorkspace.open(original)
            config = configuration()
            config["manual_cases"][0]["loads"][0]["value"] = force
            config["user_combinations"].append({"id": 102, "name": "Reverse", "factors": {"100": 3}})
            config["execute_combination_ids"] += [102]
            workspace.set_load_configuration(config)
            workspace.save(base / label)
        subprocess.run([sys.executable, "-B", __file__, str(base), "0"], check=True, timeout=120)
        deadline = monotonic() + 180
        while not (base/"closed-2").exists() and monotonic() < deadline:
            sleep(.2)
        assert all((base/f"closed-{i}").exists() for i in range(3))
        a, b, again = [json.loads((base/f"result-{i}.json").read_text()) for i in range(3)]
        assert len({result["pid"] for result in (a,b,again)}) == 3
        for field in ("metadata", "displacement", "envelope"):
            assert a[field] == again[field] and a[field] != b[field], field
        assert revision(original) == before
        print("Open action A -> B -> A, distinct PIDs:", [r["pid"] for r in (a,b,again)])
        print("Native member/worker/exports and both PDF provenance variants checked on each project.")
        print("A replay exact; B distinct; stale export rejected; all windows closed; original unchanged.")


if __name__ == "__main__":
    if len(sys.argv) == 3:
        child(Path(sys.argv[1]), int(sys.argv[2]))
    else:
        main()
