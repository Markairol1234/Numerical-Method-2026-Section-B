"""Verify the corrected Windows workflow and record source data for publication."""
from dataclasses import replace
import csv
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import phase12_5_group3_probe as corrective
from phase10_5_native_probe import pdf_pages
from PyQt6.QtCore import Qt
from PyQt6.QtTest import QSignalSpy, QTest
from PyQt6.QtWidgets import QApplication, QDockWidget, QFileDialog, QLineEdit, QMessageBox

import bridge_core as core
from calculation_package import COMPANIONS, ReportOptions, write_comprehensive_report
from detail_dialogs import MemberDialog, QuantityDialog
from member_reporting import member_detail, takeoff
from project_workspace import ProjectWorkspace, revision
from publication_dialogs import DrawingDialog
from structural_drawings import current_drawing_model

ROOT = corrective.native.ROOT


def workflow(window, folder):
    before = revision(core.DATA_DIR)
    corrective.workflow(window, folder)
    if os.environ.get("FORTH_G3_QUICK"):
        return
    dest = Path(os.environ["FORTH_G3_EVIDENCE"])
    report_dir = dest / "Group4A-Report"
    report_dir.mkdir(exist_ok=False)
    candidates = window._result_scenarios()
    checks = [result.equilibrium for result in window.results_by_case.values()]
    checks.extend(window.model.combination_equilibrium.values())
    assert (len(core.NODES), len(core.MEMBERS), len(core.SUPPORTS), len(core.MATERIALS), len(core.SECTIONS)) == (
        861, 2008, 16, 1, 14)
    assert len(candidates) == 35 and len(window.model.defined_combinations) == 30
    assert len(checks) == 35 and all(item.status == "pass" for item in checks)
    provenance = window._result_provenance()
    current = window.results_by_case[1]
    eq = current.equilibrium
    model = window.model
    full, reduced = model._K_full_cache, model._Kred_cache[0]

    window.tabs.setCurrentWidget(window.tab_loads)
    window._on_load_selection_changed(next(i for i, (category, case) in enumerate(window.entries)
                                           if category == "Load Case" and case.id == 1))
    window.tabs.setCurrentWidget(window.tab_model)
    window._set_model_renderer("OpenGL")
    QTest.qWait(160)
    gl = window._renderer_widgets["OpenGL"]
    assert gl.isValid()
    window._workspace_actions["Find Entity"].trigger()
    explorer = window.findChild(QDockWidget, "StructuralExplorer")
    search = explorer.findChild(QLineEdit)
    camera = window._renderer_camera("model", "OpenGL")
    search.setText("M1")
    QTest.keyClick(search, Qt.Key.Key_Return)
    assert window._selected == "M1" and "local z" in window.detail.toPlainText()
    assert str(window._renderer_camera("model", "OpenGL")) == str(camera)
    search.setText("DECK_CHORD")
    assert search.text() == "DECK_CHORD"
    search.clear()
    window._focus_renderer_on("M1")
    window._fit_model_renderer()
    window._set_model_view_preset("Elevation")
    window._rotate_view("model", 13, -9)
    window._draw_model()
    QTest.qWait(180)
    assert window.grab().save(str(dest / "Group4A-Model-Viewport.png"))
    window._apply_results_view_settings(replace(window.results_view_settings, diagram="Torsion Local X"))
    assert any(window._display_force_diagram_segments.values())
    window.deflected_shape_check.setChecked(True)
    window._draw_model()
    assert window._display_deflected_segments
    image = folder / "live-loads.png"
    with patch.object(QFileDialog, "getSaveFileName", return_value=(str(image), "")):
        window.save_png()
    assert image.is_file()
    gl._report_failure("Controlled fallback validation")
    QTest.qWait(200)
    assert window._active_renderer == "Matplotlib" and window._selected == "M1"
    assert window._display_deflected_segments
    print("Reference search, local axes, OpenGL camera, deformation and Matplotlib fallback verified.", flush=True)

    window.tabs.setFocus()
    QApplication.processEvents()
    save = QSignalSpy(window._workspace_actions["Save Project"].triggered)
    png = QSignalSpy(window.save_png_action.triggered)
    with patch.object(ProjectWorkspace, "save", return_value=None), patch.object(
        QFileDialog, "getSaveFileName", return_value=("", "")
    ):
        QTest.keyClick(window.tabs, Qt.Key.Key_S, Qt.KeyboardModifier.ControlModifier)
    assert len(save) == 1 and len(png) == 0
    assert window.save_png_action.shortcut().toString() == "Ctrl+Alt+P"
    print("Ctrl+S invoked only Save Project; load image has a distinct shortcut.", flush=True)

    for member in ("M1", "M1434"):
        dialog = MemberDialog(window, member)
        dialog.include.setChecked(True)
        dialog.reload_guard.stop()
        dialog.close()
    def component(detail, key, bound):
        return next(row for row in detail["extrema"] if row["component"] == key and row["extremum"] == bound)
    m1 = member_detail(window, "M1", ("case", 1))
    m1602 = member_detail(window, "M1602", ("case", 1))
    assert abs(component(m1602, "torsion_kNm", "min")["signed_value"] + 1343.4385) < 0.001
    from detail_dialogs import open_member
    bending = component(m1, "moment_z_kNm", "max")
    open_member(window, member="M1", identity=("case", 1),
                station=(bending["station_m"], bending["side"], "moment_z_kNm", bending["signed_value"]))
    report = window._member_report
    assert "Mz" in report.status.text()
    report.export_kind.setCurrentText("Individual PDF")
    with patch.object(QFileDialog, "getSaveFileName", return_value=(str(folder / "Current-M1.pdf"), "")):
        report.export()
    assert (folder / "Current-M1.pdf").is_file()
    report.close()
    quantity = QuantityDialog(window)
    assert len(quantity.visible) == 2008
    quantity.export_kind.setCurrentText("Detailed CSV")
    with patch.object(QFileDialog, "getSaveFileName", return_value=(str(folder / "Take-Off.csv"), "")):
        quantity.export()
    assert (folder / "Take-Off.csv").is_file()
    quantity.close()

    drawing = DrawingDialog(window)
    with patch.object(QFileDialog, "getSaveFileName", return_value=(str(folder / "Drawings.pdf"), "")):
        drawing.save("pdf", drawing_set=True)
    assert len(pdf_pages(folder / "Drawings.pdf")) == 5
    drawing.close()
    print("Published live load PNG, M1 PDF, material CSV and five-sheet drawing PDF to temporary destinations.", flush=True)

    path = report_dir / "Academic-Calculation-Report.pdf"
    write_comprehensive_report(window, path, ReportOptions(scope="Basic cases"))
    pages = pdf_pages(path)
    assert "SuperLU" in " ".join(pages)
    assert all((report_dir / file).is_file() for file in COMPANIONS)
    original = ROOT / "verification/phase12_5"
    assert all((report_dir / file).read_bytes() == (original / file).read_bytes() for file in COMPANIONS)
    page_map = {title: next(i for i, page in enumerate(pages, 1) if title in page)
                for title in ("Method, limitations and references", "Validation and diagnostics",
                              "Governing member force envelopes", "S-05 Representative analytical section")}
    accepted = pdf_pages(original / path.name)
    import re
    def without_date(text):
        return re.sub(r"\b20[0-9]{2}-[0-9]{2}-[0-9]{2}\b", "<date>", text)
    changed_pages = [i for i, (old, new) in enumerate(zip(accepted, pages, strict=True), 1)
                     if without_date(old) != without_date(new)]
    print("Report", len(pages), "pages. Changed extracted text pages", changed_pages, page_map,
          "All three companion CSVs byte-identical.", flush=True)

    rows = list(csv.DictReader((ROOT / "verification/phase12/C1-nodal-and-reactions.csv").open(encoding="utf-8")))
    n143 = next(row for row in rows if row["node_id"] == "143")
    n860 = next(row for row in rows if row["node_id"] == "860")
    assert float(n143["UY_m"]) == current.displacements[model.dof_map[143, "DY"]]
    assert float(n860["FY_kN"]) == current.reactions[860][1]
    sample = {
        "reference": provenance, "inventory": [len(core.NODES), len(core.MEMBERS), len(core.SUPPORTS),
                                                len(core.MATERIALS), len(core.SECTIONS)],
        "cases": len(window.results_by_case), "defined_combinations": len(model.defined_combinations),
        "executed_combinations": len(window.combination_analysis), "equilibrium_passed": len(checks),
        "dofs": [len(model.dof_map), sum(eq < 0 for eq in model.dof_map.values()), reduced.shape[0]],
        "full": [list(full.shape), int(full.nnz), int(full.count_nonzero())],
        "reduced": [list(reduced.shape), int(reduced.nnz), int(reduced.count_nonzero())],
        "c1": {"backward": eq.backward_error, "force": eq.force_norm, "moment": eq.moment_norm,
               "origin": eq.reference, "uy_n143": float(n143["UY_m"]), "fy_n860": float(n860["FY_kN"]),
               "m1_mz": bending, "m1_vy": component(m1, "shear_y_kN", "min"),
               "m1602_t": component(m1602, "torsion_kNm", "min")},
        "peak": [max(q.backward_error for q in checks), max(q.force_norm for q in checks),
                 max(q.moment_norm for q in checks)],
        "takeoff": takeoff(window)["total"]["weight_kN"],
        "report_pages": page_map, "report_page_count": len(pages), "changed_pages": changed_pages,
    }
    print("Reference verification:", json.dumps(sample), flush=True)
    assert window._result_provenance() == provenance and revision(core.DATA_DIR) == before
    (dest / "Group4A-Reference.json").write_text(json.dumps(sample, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    corrective.native.workflow = workflow
    with TemporaryDirectory() as temporary:
        corrective.native.run(Path(temporary))
