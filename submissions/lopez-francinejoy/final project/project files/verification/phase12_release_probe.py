"""Run bounded release checks with clean, extracted application modules."""
from dataclasses import replace
from pathlib import Path
import csv
import os
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import phase10_native_probe as harness
import phase10_5_native_probe as publication
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QFileDialog, QMessageBox
from detail_dialogs import QuantityDialog
from project_workspace import revision

DEST = Path(sys.argv[1]).resolve()


def workflow(window, folder):
    gui, core = harness.gui, harness.core
    window.showMaximized()
    before = revision(core.DATA_DIR)
    assert Path(core.DATA_DIR).parent == harness.ROOT
    for tab in (window.tab_loads, window.tab_valid, window.tab_combo, window.tab_results, window.tab_model):
        window.tabs.setCurrentWidget(tab)
        QTest.qWait(15)
        assert window.tabs.currentWidget() is tab
    assert window._workspace_actions and window.detail
    assert sum(not window._workspace_actions[label].icon().isNull()
               for label in ("Run Analysis", "Zoom Extents", "Calculation Report")) == 3
    settings = gui.ViewSettings(renderer="OpenGL", show_load_arrows=True)
    window._apply_model_view_settings(settings)
    QTest.qWait(750)
    gl = window._renderer_widgets["OpenGL"]
    assert gl.isValid() and window._active_renderer == "OpenGL"
    window._workspace_actions["Zoom Extents"].trigger()
    window._set_model_view_preset("Elevation")
    window._rotate_view("model", 17, -8)
    window._on_load_selection_changed(1)
    window._draw_model()
    assert window._loads_graphics["arrows"] and window._model_load_graphics["arrows"]
    window._select_structural_entity("M1")
    assert window._selected == "M1"
    assert window.grab().save(str(DEST / "Windows-OpenGL.png"))
    if os.environ.get("FORTH_PHASE12_RESUME"):
        window.run_analysis()
    else:
        publication.workflow(window, folder)
    checks = [item.equilibrium for item in window.analysis_results] + list(window.model.combination_equilibrium.values())
    assert len(core.MATERIALS)==1 and len(core.SECTIONS)==14
    assert len(window.model.load_cases)==9 and len(window.model.defined_combinations)==30
    assert len(checks)==35 and all(item.status=="pass" for item in checks), [q.status for q in checks]
    print(f"35 scenarios passed equilibrium: peak global force {max(q.force_norm for q in checks):.9g} kN; "
          f"peak global moment {max(q.moment_norm for q in checks):.9g} kN.m.", flush=True)
    print("Model per-axis bounds:",[(min(axis),max(axis)) for axis in zip(*core.NODES.values(),strict=True)],flush=True)
    window.tabs.setCurrentWidget(window.tab_model)
    window._select_structural_entity("M1")
    for component in ("Axial","Shear Local Y","Shear Local Z","Torsion Local X","Moment Local Y","Moment Local Z"):
        window._apply_results_view_settings(replace(window.results_view_settings,diagram=component))
        assert any(window._display_force_diagram_segments.values()), component
    window.deflected_shape_check.trigger()
    assert window._display_deflected_segments
    gl._report_failure("Controlled release fallback")
    QTest.qWait(180)
    assert window._active_renderer=="Matplotlib"
    assert window._selected=="M1"
    assert window.grab().save(str(DEST/"Windows-Matplotlib.png"))
    # Exercise the native double-click dispatch independently of pixel picking.
    with patch.object(window,"_pick_model_entity",return_value="M1"):
        assert window._on_model_double_click(0,0)
    detail = window._member_report
    assert detail.member.currentText()=="M1"
    case_index = next(i for i in range(detail.scenario.count()) if detail.scenario.itemData(i) == ("case", 1))
    detail.scenario.setCurrentIndex(case_index)
    detail.scope.setCurrentText("Basic cases")
    assert detail.detail and detail.envelope, detail.status.text()
    for kind, filename in (("Individual PDF","M1.pdf"),("Station CSV","M1-stations.csv"),
                           ("Envelope CSV","M1-envelope.csv")):
        detail.export_kind.setCurrentText(kind)
        target = DEST/filename
        with patch.object(QFileDialog,"getSaveFileName",return_value=(str(target),"")):
            detail.export()
        assert target.is_file()
    assert "M1" in " ".join(publication.pdf_pages(DEST/"M1.pdf"))
    assert window.grab().save(str(DEST/"Windows-results.png"))
    detail.close()
    quantity=QuantityDialog(window)
    assert len(quantity.visible)==2008
    assert abs(quantity.snapshot["total"]["weight_kN"]-427546.6197201505)<1e-6
    quantity.section.setCurrentIndex(1)
    assert 0<len(quantity.visible)<2008
    quantity.clear()
    quantity.export_kind.setCurrentText("Detailed CSV")
    target=DEST/"Material-Take-Off.csv"
    with patch.object(QFileDialog,"getSaveFileName",return_value=(str(target),"")):
        quantity.export()
    with target.open(encoding="utf-8",newline="") as stream:
        assert len(list(csv.DictReader(stream)))==2008
    quantity.close()
    window.tabs.setCurrentWidget(window.tab_results)
    window._on_load_selection_changed(0)
    window._refresh_results_view()
    window._write_nodal_results_csv(DEST/"C1-nodal-and-reactions.csv")
    window._write_member_end_actions_csv(DEST/"C1-member-end-actions.csv")
    occupied = folder/"forth_bridge_outputs/applied_loads.csv"
    assert occupied.read_text()=="protected fixture"
    assert revision(core.DATA_DIR)==before
    print("Windows startup, ribbon/workspaces, OpenGL, Matplotlib fallback, overlays, shared M1, member PDF/CSVs and take-off verified.",flush=True)


if __name__ == "__main__":
    DEST.mkdir(exist_ok=True)
    with TemporaryDirectory() as folder:
        harness.workflow = workflow
        harness.run(Path(folder))
