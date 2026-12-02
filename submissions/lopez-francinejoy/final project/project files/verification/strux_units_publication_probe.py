"""Exercise native Qt calculation publication against the reference model."""
import csv
from math import isclose
from os import environ
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PyQt6.QtCore import QBuffer, QByteArray, QIODevice, QSettings, QSize
from PyQt6.QtPdf import QPdfDocument
from PyQt6.QtWidgets import QApplication

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bridge_app import SolverApp
from calculation_package import ReportOptions, write_comprehensive_report
from engineering_units import ENGLISH, FOOT, KIP
from load_audit import applied_records, case_resultants


def main():
    app = QApplication([])
    with TemporaryDirectory() as folder:
        root = Path(folder)
        prefs = QSettings(str(root / "verification.ini"), QSettings.Format.IniFormat)
        with (
            patch("bridge_app.QSettings", return_value=prefs),
            patch("structural_workspace.QSettings", return_value=prefs),
            patch("detail_dialogs.QSettings", return_value=prefs),
        ):
            window = SolverApp()
            try:
                window.run_analysis()
                assert window._analysis_state() == "current"
                params = window._current_load_params()
                window._set_unit_system(ENGLISH)
                assert window._analysis_state() == "current"
                assert window._current_load_params() == params
                path = write_comprehensive_report(window, root / "English.pdf", ReportOptions(
                    sections=("Model and properties", "Loads and combinations", "Analysis results",
                              "Validation and benchmarks", "Structural drawings", "Result diagrams", "Material Take-Off"),
                    drawings=("elevation",),
                ))
                source = QBuffer()
                source.setData(QByteArray(path.read_bytes()))
                source.open(QIODevice.OpenModeFlag.ReadOnly)
                document = QPdfDocument(None)
                document.load(source)
                text = " ".join(document.getAllText(i).text() for i in range(document.pageCount()))
                for label in ("English (Imperial)", "X (ft)", "E (ksi)", "Fy (kip)", "Ref (ft)", "dimensions in ft"):
                    assert label in text, label
                assert "STRUX" in document.getAllText(0).text()
                assert all("Academic calculation report" in document.getAllText(i).text()
                           for i in range(document.pageCount()))
                plate = document.render(document.pageCount() - 1, QSize(330, 233))
                cover = document.render(0, QSize(330, 233))
                assert plate.pixelColor(5, 5).name() == "#ffffff"
                assert cover.pixelColor(5, 5).name() == "#354024"
                if preview := environ.get("STRUX_REPORT_PREVIEW"):
                    with Path(preview).open("xb") as stream:
                        stream.write(path.read_bytes())
                document.close()
                case = next(case for case in window.model.load_cases if case.id == 2)
                expected = case_resultants(window.model, case)["physical_Fy_kN"] / KIP
                with (root / "load_resultants.csv").open(encoding="utf-8") as stream:
                    row = next(row for row in csv.DictReader(stream) if row["case_id"] == "2")
                    assert isclose(float(row["physical_Fy_kip"]), expected, rel_tol=1e-12)
                _, _, _, axis, value, _, _ = next(applied_records(case))
                with (root / "applied_loads.csv").open(encoding="utf-8") as stream:
                    row = next(row for row in csv.DictReader(stream) if row["case_id"] == "2")
                    assert row["axis"] == axis and row["unit"] == "kip/ft", row
                    assert isclose(float(row["signed_value"]), value * FOOT / KIP, rel_tol=1e-12), row
            finally:
                window._skip_project_close_prompt = True
                window.close()
                app.processEvents()
    print("Native English report, PDF text, drawing dimensions, companion CSVs and SI input preservation passed.")


if __name__ == "__main__":
    main()
