"""Controlled Windows entry-point replay for the Phase 10.5 publication commands."""
from dataclasses import replace
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from time import perf_counter
from unittest.mock import patch
from xml.etree import ElementTree

import phase10_native_probe as prior
from PyQt6.QtCore import QBuffer, QIODevice, QTimer, Qt
from PyQt6.QtPdf import QPdfDocument
from PyQt6.QtWidgets import QApplication, QComboBox, QFileDialog, QMessageBox

from drawing_annotations import cut_at_station, representative_station
from publication_dialogs import DrawingDialog
from structural_drawings import VIEWS, current_drawing_model



def pdf_pages(path):
    document = QPdfDocument(None)
    buffer = QBuffer()
    buffer.setData(path.read_bytes())
    assert buffer.open(QIODevice.OpenModeFlag.ReadOnly)
    document.load(buffer)
    assert document.status() == QPdfDocument.Status.Ready
    return [document.getAllText(i).text() for i in range(document.pageCount())]


def workflow(window, folder):
    root = folder / "samples"
    root.mkdir()
    captures = root / "phase10_5_captures"
    drawings = root / "phase10_5_vector_drawings"
    reports = root / "phase10_5_report_samples"
    for destination in (captures, drawings, reports):
        destination.mkdir(exist_ok=True)
    app = QApplication.instance()
    window.showMaximized()
    window.run_analysis()
    model = current_drawing_model(window)
    assert model.project == "Forth Bridge" and model.analysis_revision
    assert len(model.nodes) == 861 and len(model.members) == 2008 and len(model.supports) == 16
    assert len(window.results_by_case) == 9 and all(row["ok"] for row in window._benchmark_rows)
    station = representative_station(model)
    members, crossings = cut_at_station(model, station)
    assert station == 692.6 and len(members) == 12 and len(crossings) == 34
    print(f"Native device pixel ratio {window.devicePixelRatioF():g}. "
          f"Section A-A at {station} m: {len(members)} in-plane members and {len(crossings)} crossing centerlines.", flush=True)
    for member in ("M1", "M1434"):
        dialog = prior.MemberDialog(window, member)
        dialog.include.setChecked(True)
        dialog.close()
        dialog.reload_guard.stop()

    def configure():
        modal = app.activeModalWidget()
        if modal is None or modal.windowTitle() != "Calculation Report":
            QTimer.singleShot(30, configure)
            return
        modal.findChild(QComboBox).setCurrentText("Basic cases")
        assert modal.grab().save(str(captures / "report-configuration.png"))
        modal.accept()

    report = reports / "Academic-Calculation-Report.pdf"
    errors = []
    QTimer.singleShot(40, configure)
    started = perf_counter()
    with patch.object(QFileDialog, "getSaveFileName", return_value=(str(report), "")), patch.object(
            prior.gui.QDesktopServices, "openUrl", return_value=True), patch.object(
            QMessageBox, "critical", side_effect=lambda _, title, message: errors.append((title, message))):
        window._workspace_actions["Calculation Report"].trigger()
    assert not errors, errors
    pages = pdf_pages(report)
    text = " ".join(pages)
    for phrase in ("Forth Bridge", "GEO-001", "instructor-approved NSCP 2015", "M1, M1434",
                   "Pinned idealization", "Representative analytical section", "NOT TO SCALE",
                   "Analytical material take-off", model.analysis_revision):
        assert phrase in text, phrase
    assert all((reports / name).exists() for name in prior.COMPANIONS)
    print(f"Report {len(pages)} pages in {perf_counter()-started:.3f} s. "
          "Current analysis, selected members, take-off, code limitations and embedded sheets verified.", flush=True)
    outcomes = []

    def verify_preview():
        modal = app.activeModalWidget()
        if not isinstance(modal, DrawingDialog):
            QTimer.singleShot(30, verify_preview)
            return
        try:
            for i, key in enumerate(VIEWS):
                modal.view.setCurrentIndex(i)
                app.processEvents()
                assert modal.canvas.renderer().isValid()
                assert modal.canvas.renderer().aspectRatioMode() == Qt.AspectRatioMode.KeepAspectRatio
                target = drawings / f"{VIEWS[key][0]}.svg"
                with patch.object(QFileDialog, "getSaveFileName", return_value=(str(target), "")):
                    modal.save("svg")
                xml = ElementTree.parse(target)
                ids = {element.get("id") for element in xml.iter("{http://www.w3.org/2000/svg}g")}
                assert not list(xml.iter("{http://www.w3.org/2000/svg}image"))
                expected = {m for m, _, _ in (members if key == "section" else model.members)}
                actual = {name for name in ids if name and name.startswith("M") and name[1:].isdigit()}
                assert actual == expected
                assert sum(bool(name and name.startswith("support-N")) for name in ids) == (
                    2 if key == "section" else 16)
                if key in {"elevation", "section"}:
                    assert modal.grab().save(str(captures / f"{key}-preview.png"))
            target = drawings / "Structural-Drawing-Set.pdf"
            started = perf_counter()
            with patch.object(QFileDialog, "getSaveFileName", return_value=(str(target), "")):
                modal.save("pdf", drawing_set=True)
            sheets = pdf_pages(target)
            assert len(sheets) == 5
            assert all(VIEWS[key][0] in page for key, page in zip(VIEWS, sheets, strict=True))
            assert b"/Subtype /Image" not in target.read_bytes()
            print(f"Five SVG views and their expected instance IDs verified. "
                  f"Five-page vector set in {perf_counter()-started:.3f} s.", flush=True)
            target = folder / "stale.svg"
            with patch("publication_dialogs.current_drawing_model",
                       return_value=replace(model, analysis_revision="")), patch.object(
                       QFileDialog, "getSaveFileName", return_value=(str(target), "")), patch.object(
                       QMessageBox, "critical") as message:
                modal.save("svg")
                message.assert_called_once()
                assert not target.exists()
            with patch.object(QFileDialog, "getSaveFileName", return_value=("", "")):
                modal.save("svg")
            print("Stale preview blocked and cancelled export returned safely.", flush=True)
            outcomes.append(True)
        except Exception as error:
            outcomes.append(error)
        finally:
            modal.accept()

    QTimer.singleShot(30, verify_preview)
    window._workspace_actions["Structural Drawings"].trigger()
    assert outcomes and outcomes[0] is True, outcomes
    assert current_drawing_model(window).publication_key == model.publication_key
    for sample_folder in root.iterdir():
        destination = prior.ROOT / "verification" / sample_folder.name
        destination.mkdir(exist_ok=True)
        for sample in sample_folder.iterdir():
            copyfile(sample, destination / sample.name)


if __name__ == "__main__":
    with TemporaryDirectory() as temporary:
        prior.workflow = workflow
        prior.run(Path(temporary))
