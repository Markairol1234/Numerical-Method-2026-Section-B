"""Verify active-project isolation, regenerated topology and stale export gating."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def run_case(project):
    from PyQt6.QtCore import QSettings
    from PyQt6.QtPdf import QPdfDocument
    from PyQt6.QtWidgets import QApplication
    from bridge_app import SolverApp
    from calculation_package import ReportOptions, write_comprehensive_report
    from structural_drawings import current_drawing_model, drawing_figure, export_drawing

    app = QApplication([])
    prefs = QSettings(str(project / "verification.ini"), QSettings.Format.IniFormat)
    with patch("bridge_app.QSettings", return_value=prefs), patch("structural_workspace.QSettings", return_value=prefs), patch("detail_dialogs.QSettings", return_value=prefs):
        window = SolverApp()
        window.run_analysis()
        assert window._analysis_state() == "current"
        model = current_drawing_model(window)
        assert model.nodes[30] == (7.0, 3.0, 2.0)
        assert len(model.members) == len(model.supports) == 1
        pdf = QPdfDocument(None)
        for state in ("current", "stale"):
            folder = project.parent / state
            folder.mkdir()
            if state == "stale":
                window.param_temperature.setValue(window.param_temperature.value()+1)
                assert window._analysis_state() == "stale"
            target = write_comprehensive_report(window, folder / "Report.pdf",
                ReportOptions(("Model and properties", "Analysis results", "Structural drawings"),
                              drawings=("elevation",)))
            assert pdf.load(str(target)) == QPdfDocument.Error.None_
            text = " ".join(pdf.getAllText(i).text() for i in range(pdf.pageCount()))
            assert "Independent frame" in text and "2 nodes" in text and "1 members" in text
            assert model.revision in text and "M1434" not in text and "GEO-001" not in text
            assert ("Equilibrium diagnostics" in text) == (state == "current")
            if state == "stale":
                assert "contains no compatible executed results" in text
            pdf.close()
        target = project.parent / "edited.svg"
        export_drawing(target, drawing_figure(model, "elevation"))
        namespace = {"v": "http://www.w3.org/2000/svg"}
        xml = ElementTree.parse(target)
        assert xml.find(".//v:g[@id='M1']/v:path", namespace) is not None
        assert xml.find(".//v:g[@id='M1434']", namespace) is None
        assert "Independent frame" in target.read_text(encoding="utf-8")
        window._skip_project_close_prompt = True
        window.close()
    print("Edited detached project: independent 6 m frame, current versus stale PDF, local provenance and regenerated vector IDs passed.")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        run_case(Path(sys.argv[1]))
    else:
        from test_phase_3_editor import TestProjectWorkspace
        with TemporaryDirectory() as temporary:
            project = Path(temporary) / "edited-frame"
            model = TestProjectWorkspace().draft()
            model.edit("nodes.csv", 1, dict(model.rows["nodes.csv"][1], x_m=7))
            model.set_load_configuration({"manual_cases":[{"id":100,"name":"Static fixture","loads":[
                {"kind":"nodal_force","direction":"Y-","target":30,"value":5}]}]})
            model.save(project)
            subprocess.run([sys.executable, __file__, str(project)], check=True,
                           env={**os.environ, "FORTH_BRIDGE_MODEL_DATA": str(project), "QT_QPA_PLATFORM": "offscreen"})
