"""Controlled Windows entry-point replay of the representative label correction."""
from pathlib import Path
import re
from shutil import copyfile
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
from xml.etree import ElementTree

import phase10_native_probe as harness
from phase10_5_native_probe import pdf_pages
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication, QCheckBox, QFileDialog, QMessageBox
from publication_dialogs import DrawingDialog
from structural_drawings import VIEWS

DEST = harness.ROOT / "verification/phase10_5_label_correction"


def capture(dialog, name):
    QApplication.processEvents()
    assert dialog.canvas.renderer().isValid()
    assert dialog.grab().save(str(DEST / name))


def set_flags(dialog, **flags):
    for name, value in flags.items():
        item = dialog.flags[name]
        item.blockSignals(True)
        item.setChecked(value)
        item.blockSignals(False)
    dialog.refresh()


def configure_drawing(dialog):
    set_flags(dialog, members=True, supports=True, nodes=True, context=True,
              dimensions=True, axes=True, group_labels=True, label_selected=False)


def before(window, folder):
    window.showMaximized()
    dialog = DrawingDialog(window)
    dialog.show()
    configure_drawing(dialog)
    capture(dialog, "S-01-before.png")
    dialog.close()
    print(f"Baseline S-01 captured at DPR {window.devicePixelRatioF():g}.", flush=True)


def after(window, folder):
    window.showMaximized()
    window._select_structural_entity("M1")
    dialog = DrawingDialog(window)
    dialog.show()
    configure_drawing(dialog)
    labels_per_view = []
    for i, (key, (number, _, _)) in enumerate(VIEWS.items()):
        dialog.view.setCurrentIndex(i)
        capture(dialog, f"{number}-after.png")
        path = folder / f"{number}.svg"
        with patch.object(QFileDialog, "getSaveFileName", return_value=(str(path), "")):
            dialog.save("svg")
        xml = ElementTree.parse(path)
        ids = {item.get("id") for item in xml.iter() if item.get("id")}
        labels = {item.removeprefix("representative-id-") for item in ids if item.startswith("representative-id-")}
        assert labels and labels <= ids
        assert all(dialog.canvas.renderer().elementExists(f"representative-id-{member}") for member in labels)
        labels_per_view.append(f"{number}={len(labels)}")
        assert not list(xml.iter("{http://www.w3.org/2000/svg}image"))
        if key == "elevation":
            copyfile(path, DEST / path.name)
    print(f"DPR {window.devicePixelRatioF():g}. Preview and SVG matching representative IDs: "
          + ", ".join(labels_per_view), flush=True)

    dialog.view.setCurrentIndex(0)
    set_flags(dialog, label_selected=True)
    assert dialog.canvas.renderer().elementExists("selected-id-M1")
    assert not dialog.canvas.renderer().elementExists("representative-id-M1")
    capture(dialog, "S-01-selected.png")

    dialog.group.setCurrentIndex(dialog.group.findData("MAIN_TOWER_LEG"))
    assert not dialog.canvas.renderer().elementExists("selected-id-M1")
    label_path = folder / "filtered.svg"
    with patch.object(QFileDialog, "getSaveFileName", return_value=(str(label_path), "")):
        dialog.save("svg")
    xml = ElementTree.parse(label_path)
    labels = [item.get("id").removeprefix("representative-id-") for item in xml.iter()
              if (item.get("id") or "").startswith("representative-id-")]
    assert len(labels) == 1 and dialog.model.groups[labels[0]] == "MAIN_TOWER_LEG"
    capture(dialog, "S-01-filtered.png")

    dialog.group.setCurrentIndex(0)
    set_flags(dialog, nodes=False, context=False)
    pdf = folder / "S-01.pdf"
    drawing_set = folder / "Drawing-Set.pdf"
    for path, is_set in ((pdf, False), (drawing_set, True)):
        with patch.object(QFileDialog, "getSaveFileName", return_value=(str(path), "")):
            dialog.save("pdf", drawing_set=is_set)
        assert b"/Subtype /Image" not in path.read_bytes()
    page = pdf_pages(pdf)[0]
    sheets = pdf_pages(drawing_set)
    assert len(sheets) == len(VIEWS)
    label_ids = lambda contents: re.findall(r"\bM\d+\b", contents)
    assert label_ids(page) == label_ids(sheets[0])
    assert label_ids(page).count("M1") == 1
    assert all(label_ids(sheet) for sheet in sheets)
    for path in (pdf, drawing_set):
        copyfile(path, DEST / path.name)
    dialog.close()

    report = folder / "Calculation-Drawing-Appendix.pdf"

    def report_options():
        modal = QApplication.activeModalWidget()
        if modal is None or modal.windowTitle() != "Calculation Report":
            QTimer.singleShot(20, report_options)
            return
        for control in modal.findChildren(QCheckBox):
            control.setChecked(control.text() in {"Structural Drawings", "Representative IDs on Drawings",
                                                 "Selected ID on Drawings"} or
                               any(control.text().startswith(number) for number, _, _ in VIEWS.values()))
        modal.accept()

    errors = []
    QTimer.singleShot(40, report_options)
    with patch.object(QFileDialog, "getSaveFileName", return_value=(str(report), "")), patch.object(
            harness.gui.QDesktopServices, "openUrl", return_value=True), patch.object(
            QMessageBox, "critical", side_effect=lambda _, title, content: errors.append((title, content))):
        window._workspace_actions["Calculation Report"].trigger()
    assert not errors, errors
    appendix = pdf_pages(report)[-len(VIEWS):]
    assert [label_ids(sheet) for sheet in appendix] == [label_ids(sheet) for sheet in sheets]
    assert b"/Subtype /Image" not in report.read_bytes()
    copyfile(report, DEST / report.name)
    print("Selected label appeared once; group filtering excluded it; individual PDF, vector set "
          "and five embedded sheets carried matching ID lists under matching visibility.", flush=True)


if __name__ == "__main__":
    DEST.mkdir(exist_ok=True)
    with TemporaryDirectory() as temporary:
        harness.workflow = before if "--before" in sys.argv else after
        harness.run(Path(temporary))
