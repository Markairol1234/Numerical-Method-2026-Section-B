"""Run the Phase 10 workflow in the native application with private preferences."""
import csv
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
from unittest.mock import patch
from xml.etree import ElementTree

from PyQt6.QtCore import QSettings, QTimer
from PyQt6.QtPdf import QPdfDocument
from PyQt6.QtWidgets import QApplication, QComboBox, QDialog, QFileDialog, QMessageBox

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bridge_app as gui
import bridge_core as core
from calculation_package import COMPANIONS
from detail_dialogs import MemberDialog
from publication_dialogs import DrawingDialog
from structural_drawings import VIEWS


def workflow(window, folder):
    out = ROOT / "verification/phase10_report_samples"
    out.mkdir(exist_ok=True)
    vector_output = ROOT / "verification/phase10_vector_drawings"
    vector_output.mkdir(exist_ok=True)
    capture = ROOT / "verification/phase10_captures"
    capture.mkdir(exist_ok=True)
    app = QApplication.instance()
    window.showMaximized()
    revision = core.fingerprint(core.DATA_DIR)
    window.run_analysis()
    assert window._analysis_state() == "current"
    for member in ("M1", "M1434"):
        dialog = MemberDialog(window, member)
        dialog.include.setChecked(True)
        dialog.close()
        dialog.reload_guard.stop()
    pdf_file = folder / "Academic-Calculation-Report.pdf"

    def select_options():
        modal = app.activeModalWidget()
        if isinstance(modal, QDialog) and modal.windowTitle() == "Calculation Report":
            modal.findChild(QComboBox).setCurrentText("Basic cases")
            assert modal.grab().save(str(capture / "report-configuration.png"))
            modal.accept()
        else:
            QTimer.singleShot(30, select_options)

    QTimer.singleShot(50, select_options)
    started = perf_counter()
    with patch.object(QFileDialog, "getSaveFileName", return_value=(str(pdf_file), "")), patch.object(
            gui.QDesktopServices, "openUrl", return_value=True), patch.object(
            QMessageBox, "critical", side_effect=lambda _, title, message: print(title, message, flush=True)):
        window._workspace_actions["Calculation Report"].trigger()
    pdf = QPdfDocument(None)
    error = pdf.load(str(pdf_file))
    assert error == QPdfDocument.Error.None_, (error, list(folder.iterdir()))
    pages = [pdf.getAllText(i).text() for i in range(pdf.pageCount())]
    combined = " ".join(pages)
    for phrase in ("GEO-001", "N426", "N511", "M1434", "M1868", "Equilibrium diagnostics",
                   "Governing member force envelopes", "Independent benchmark comparisons",
                   "Included member details", "Governing member envelopes", "Analytical material take-off",
                   "Longitudinal elevation", "Structural plan", "Transverse projection", "Isometric framing"):
        assert phrase in combined, phrase
    assert "M1, M1434" in combined
    assert "2,008" in combined
    from member_reporting import member_envelope, takeoff
    ids = tuple(("case", key) for key in sorted(window.results_by_case))
    individual = member_envelope(window, "M1", ids, include_translations=True)
    for component in ("Dy_mm", "Dz_mm", "axial_kN"):
        low = min(row[component]["min"]["value"] for row in individual.values() if component in row)
        assert f"{low:.10g}" in combined, (component, low)
    quantity = takeoff(window)
    assert f"{quantity['total']['weight_kN']:,.3f}" in combined
    assert all(row["ok"] for row in window._benchmark_rows)
    print("PDF values match M1 recovered bounds, Material Take-Off and three session benchmarks.", flush=True)
    assert all((folder / name).is_file() for name in COMPANIONS)
    with (folder / "combination_execution.csv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert len({row["id"] for row in rows if row["executed"]=="True"}) == 26
    print("Report",len(pages),"pages, seconds",round(perf_counter()-started,3), flush=True)
    print("Report pagination:", [(i+1,page.splitlines()[0]) for i,page in enumerate(pages) if page.splitlines()], flush=True)
    pdf.close()
    shutil.copyfile(pdf_file, out / pdf_file.name)

    def preview():
        modal = app.activeModalWidget()
        if not isinstance(modal, DrawingDialog):
            QTimer.singleShot(30, preview)
            return
        try:
            for i, key in enumerate(VIEWS):
                started = perf_counter()
                modal.view.setCurrentIndex(i)
                app.processEvents()
                number = VIEWS[key][0]
                target = folder / (number + ".svg")
                with patch.object(QFileDialog, "getSaveFileName", return_value=(str(target), "")):
                    modal.save("svg")
                root = ElementTree.parse(target).getroot()
                ns = {"svg":"http://www.w3.org/2000/svg"}
                drawn = {element.get("id") for element in root.findall(".//svg:g", ns)}
                assert {m for m,_,_ in core.MEMBERS} <= drawn
                assert {"support-N426","support-N510","support-N644","support-N728"} <= drawn
                assert not root.findall(".//svg:image", ns)
                shutil.copyfile(target, vector_output / target.name)
                if i == 0:
                    assert modal.grab().save(str(capture / "drawing-preview.png"))
                    vector = folder / "S-01.pdf"
                    with patch.object(QFileDialog, "getSaveFileName", return_value=(str(vector), "")):
                        modal.save("pdf")
                    shutil.copyfile(vector, vector_output / vector.name)
                print(number, key, "2,008 stable vector groups · seconds", round(perf_counter()-started,3), flush=True)
            assert core.fingerprint(core.DATA_DIR) == revision
        finally:
            modal.accept()

    QTimer.singleShot(30, preview)
    window._workspace_actions["Structural Drawings"].trigger()
    assert all((folder / f"{info[0]}.svg").is_file() for info in VIEWS.values())
    print("Native report configuration, project-scoped member details, vector preview and export passed.",flush=True)


def run(folder):
    class ProbeApp(gui.SolverApp):
        def __init__(self):
            super().__init__()
            QTimer.singleShot(0, self.inspect)

        def inspect(self):
            code = 0
            try:
                workflow(self, folder)
            except Exception:
                import traceback
                traceback.print_exc()
                code = 1
            finally:
                self.close()
                QApplication.instance().exit(code)
    settings = QSettings(str(folder / "prefs.ini"), QSettings.Format.IniFormat)
    with patch("bridge_app.OUTPUT_DIR", folder), patch("bridge_app.SolverApp", ProbeApp), patch(
            "bridge_app.QSettings",return_value=settings), patch("structural_workspace.QSettings",return_value=settings), patch(
            "detail_dialogs.QSettings",return_value=settings):
        # Give the existing command a conflicting default to exercise its safe picker.
        (folder / "forth_bridge_outputs").mkdir()
        (folder / "forth_bridge_outputs" / "applied_loads.csv").write_text("protected fixture")
        gui.main()


if __name__ == "__main__":
    with TemporaryDirectory() as temporary:
        run(Path(temporary))
