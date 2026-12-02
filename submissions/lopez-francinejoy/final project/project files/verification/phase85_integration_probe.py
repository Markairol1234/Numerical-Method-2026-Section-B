"""Integrated Windows audit with a disposable model and actual detached reopen."""
from dataclasses import replace
import csv
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def session(base, which):
    project = base / "copy"
    os.environ["FORTH_BRIDGE_MODEL_DATA"] = str(project)
    import numpy as np
    from PyQt6.QtCore import QEventLoop, QProcess, QSettings, QTimer
    from PyQt6.QtTest import QTest
    from PyQt6.QtWidgets import QApplication, QFileDialog, QMessageBox
    import bridge_app as gui
    import bridge_core as core
    from forth_bridge_calculation_report import write_calculation_report
    from project_workspace import ProjectWorkspace, revision
    from result_spreadsheet import NODAL, SUPPORT, STATIONS
    from result_envelope_dialog import ResultEnvelopeDialog

    app = QApplication([])
    prefs = QSettings(str(base / "settings.ini"), QSettings.Format.IniFormat)
    with patch("bridge_app.QSettings", return_value=prefs), patch("structural_workspace.QSettings", return_value=prefs):
        window = gui.SolverApp()
        window.showMaximized()
        window.tabs.setCurrentWidget(window.tab_loads)
        QTest.qWait(400)
        dpr = window.devicePixelRatioF()
        assert window._active_renderer == "OpenGL" and window._load_gl_view.isValid()
        window.tabs.setCurrentWidget(window.tab_model)
        view = window._renderer_widgets["OpenGL"]
        QTest.qWait(140)
        assert view.isValid() and Path(view._project_key) == project
        stop = ROOT / "verification/phase8_5_integration_captures"
        stop.mkdir(exist_ok=True)
        if which == "edit":
            window.run_analysis()
            assert window._analysis_state() == "current"
            window._workspace_actions["Nodes"].trigger()
            editor = window._live_project_editor
            original = revision(project)
            record = dict(editor.workspace.rows["nodes.csv"][0])
            first = int(record["node_id"])
            try:
                editor.workspace.edit("nodes.csv", None, record)
            except ValueError:
                pass
            else:
                raise AssertionError("Accepted a duplicate node")
            assert revision(project) == original and window._analysis_state() == "current"
            editor.select_entity(first)
            index = editor.table.model().index(editor.table.selectionModel().selectedRows()[0].row(), 0)
            editor.table.clicked.emit(index)
            assert view._selected_id == first and f"NODE N{first}" in window.detail.toPlainText()
            record["z_m"] = str(float(record["z_m"]) + 0.05)
            editor.workspace.edit("nodes.csv", 0, record)
            assert editor.save()
            assert window._analysis_state() == "stale"
            assert revision(project) != original
            print(f"DPR {dpr:g}: duplicate rejected, live node selection synchronized, saved coordinate edit invalidated analysis.")
            def launch(program, args):
                assert args[-2:] == ["--model-data", str(project)]
                result = QProcess.startDetached(program, ["-u", __file__, str(base), "reopened"])
                print("Detached reopen dispatched:", result)
                return result
            with patch("bridge_app.QProcess", SimpleNamespace(startDetached=launch)), patch.object(
                    QMessageBox, "warning", side_effect=lambda _parent, title, detail: print(title, detail)):
                editor.activate()
            app.processEvents()
            assert not window.isVisible(), (editor.launch_path, window._live_project_editor)
            return

        draft = ProjectWorkspace.open(project)
        row = draft.rows["nodes.csv"][0]
        node = int(row["node_id"])
        assert core.NODES[node][1] == float(row["z_m"])
        index = view._node_ids.index(node)
        np.testing.assert_array_equal(view._node_points[index], gui._pt(core.NODES[node]))
        assert window._selected is None and window._analysis_state() == "none"
        window._apply_model_view_settings(replace(window.model_view_settings, renderer="Matplotlib"))
        QTest.qWait(100)
        assert window.model_view_stack.currentWidget() is window.model_scroll
        window._apply_model_view_settings(replace(window.model_view_settings, renderer="OpenGL"))
        QTest.qWait(100)
        assert window._active_renderer == "OpenGL"
        # Edit the same validated draft format used by the load editing dialog.
        from test_phase4_configuration import configuration
        cfg = configuration()
        def apply_loads(workspace, _parent):
            workspace.set_load_configuration(cfg)
            return True
        with patch("project_editor_dialog.edit_project_loads", side_effect=apply_loads):
            window._edit_load_configuration()
        assert window._project_loads_dirty()
        assert window._save_project()
        assert ProjectWorkspace.open(project).settings["user_combinations"] == cfg["user_combinations"]
        window._workspace_actions["Run Analysis"].trigger()
        assert window._analysis_state() == "current"
        assert sorted(window.results_by_case) == [*range(1, 10), 100]
        assert [combo.id for combo, *_ in window.combination_analysis] == [101]
        provenance = window._result_provenance()
        assert provenance["project"] == str(project)
        assert len(window._benchmark_rows) == 3 and all(row["ok"] for row in window._benchmark_rows)
        window.tabs.setCurrentWidget(window.tab_loads)
        window._switch_load_category("User")
        selected = next(i for i in window._visible_entries if window.entries[i][1].id == 101)
        window._on_load_selection_changed(selected)
        assert window._current()[1].id == 101
        assert window._loads_graphics["arrows"]
        out = base / "outputs"
        out.mkdir()
        image = out / "viewport.png"
        with patch.object(QFileDialog, "getSaveFileName", return_value=(str(image), "PNG")):
            window.save_png()
        assert image.read_bytes().startswith(b"\x89PNG")
        window.tabs.setCurrentWidget(window.tab_model)
        window._select_structural_entity("M1")
        for component in ("Axial", "Shear Local Y", "Shear Local Z",
                          "Torsion Local X", "Moment Local Y", "Moment Local Z"):
            window._apply_results_view_settings(replace(window.results_view_settings, diagram=component))
            assert sum(map(len, window._display_force_diagram_segments.values())) > 0
        window.deflected_shape_check.trigger()
        assert window._display_deflected_segments
        QTest.qWait(110)
        assert window.grab().save(str(stop / "125-Edited-Model-Results.png"))
        assert provenance == window._result_provenance()
        window._workspace_actions[NODAL].trigger()
        sheet = window._result_sheet
        for kind, target in ((NODAL, "nodal.csv"), (SUPPORT, "reactions.csv"), (STATIONS, "member.csv")):
            sheet.kind.setCurrentText(kind)
            if kind == STATIONS:
                sheet.member.setCurrentText("M1")
            sheet.scenario.setCurrentIndex(sheet.scenario.findData(("combination", 101)))
            assert sheet.metadata["analysis_revision"] == provenance["analysis_revision"]
            sheet.write_csv(out / target)
            with (out / target).open(newline="", encoding="utf-8") as file:
                rows = list(csv.DictReader(file))
            assert rows and all(row["scenario_id"] == "101" for row in rows)
        sheet.close()

        envelope = ResultEnvelopeDialog(window)
        envelope.scope.setCurrentText("Selected scenario IDs")
        envelope.custom.setText("case:100, combination:101")
        envelope.start_compute()
        event = QEventLoop()
        envelope.job.finished.connect(event.quit)
        timer = QTimer()
        timer.setSingleShot(True)
        timer.timeout.connect(event.quit)
        timer.start(45000)
        event.exec()
        assert envelope.results is not None, envelope.status.text()
        envelope.close()
        with patch.object(gui, "OUTPUT_DIR", out), patch.object(
                gui.QDesktopServices, "openUrl", return_value=True), patch(
                "forth_bridge_calculation_report.write_calculation_report", wraps=write_calculation_report) as write:
            window._workspace_actions["Calculation Report"].trigger()
        pdf = out / "forth_bridge_outputs" / "Forth_Bridge_Calculation_Report.pdf"
        assert pdf.read_bytes().startswith(b"%PDF")
        assert any(provenance["analysis_revision"] in line for line in write.call_args.kwargs["result_summary"])
        assert all((pdf.parent / name).exists() for name in
                   ("load_resultants.csv", "applied_loads.csv", "combination_execution.csv"))
        window.tabs.setCurrentWidget(window.tab_model)
        with patch("bridge_app.run_rev3_workflow", side_effect=RuntimeError("Controlled failed rerun")), patch.object(
                QMessageBox, "critical") as warning:
            window._workspace_actions["Run Analysis"].trigger()
        assert warning.called and window._analysis_state() == "none"
        assert not window._display_deflected_segments and not window._display_force_diagram_segments
        assert not window._result_scenarios()
        assert "MEMBER M1" in window.detail.toPlainText() and "max M" not in window.detail.toPlainText()
        assert window.grab().save(str(stop / "125-Failed-Rerun-Cleared.png"))
        window.close()
        print(f"DPR {dpr:g}: reopened geometry, both renderers, signed combination, six results, "
              "three CSVs, envelope, report, benchmarks, live PNG, and failed-result viewport and Properties clearing passed.")
        (base / "success").touch()


def main():
    import time
    from project_workspace import ProjectWorkspace, revision
    original = ROOT / "model_data"
    before = revision(original)
    with TemporaryDirectory() as folder:
        base = Path(folder)
        ProjectWorkspace.open(original).save(base / "copy")
        subprocess.run([sys.executable, "-u", __file__, folder, "edit"], check=True, timeout=120)
        deadline = time.monotonic() + 180
        while not any((base / name).exists() for name in ("success", "failure")) and time.monotonic() < deadline:
            time.sleep(.2)
        assert (base / "success").exists(), "Reopened application did not complete"
    assert revision(original) == before
    print("Original model revision preserved.")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        try:
            session(Path(sys.argv[1]), sys.argv[2])
        except Exception:
            (Path(sys.argv[1]) / "failure").touch()
            raise
    else:
        main()
