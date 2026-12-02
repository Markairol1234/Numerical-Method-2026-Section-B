"""Rehearse an edited reference copy using the clean release environment."""
from pathlib import Path
import csv
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import phase10_native_probe as harness
from phase10_5_native_probe import pdf_pages
from project_workspace import ProjectWorkspace, project_settings, revision
from load_audit import case_resultants
from calculation_package import ReportOptions, write_comprehensive_report

STAGE = sys.argv[1] if len(sys.argv) > 1 else ""


def workflow(window, folder):
    gui = harness.gui
    if STAGE == "change":
        assert window.param_deck_dead.value() == 5
        window.run_analysis()
        assert window._analysis_state() == "current"
        window.param_deck_dead.setValue(6)
        assert window._analysis_state() == "stale"
        assert window._save_project()
        assert project_settings(gui.DATA_DIR)["load_parameters"]["deck_dead_kNm"] == 6
        print("Saved 6 kN/m on disposable copy, with stale results before reanalysis.",flush=True)
    else:
        assert window.param_deck_dead.value() == 6
        window.run_analysis()
        assert window._analysis_state() == "current"
        case = next(case for case in window.model.load_cases if case.id == 2)
        assert abs(case_resultants(window.model,case)["physical_Fy_kN"] + 53406) < 1e-6
        window._on_load_selection_changed(1)
        output = Path(sys.argv[2])/"Changed-load-report.pdf"
        write_comprehensive_report(window,output,ReportOptions(sections=("Loads and combinations","Analysis results")))
        assert window._result_provenance()["analysis_revision"] in " ".join(pdf_pages(output))
        with (output.parent/"load_resultants.csv").open(encoding="utf-8") as file:
            rows = {row["case_id"]:row for row in csv.DictReader(file)}
        assert abs(float(rows["2"]["physical_Fy_kN"])+53406)<1e-6
        print("Reopened copy, reran and regenerated current results. C2 global FY: -53,406 kN.",flush=True)


if __name__ == "__main__":
    if STAGE:
        with TemporaryDirectory() as folder:
            harness.workflow = workflow
            harness.run(Path(folder))
    else:
        baseline = harness.ROOT/"model_data"
        original = revision(baseline)
        with TemporaryDirectory(prefix="Phase 12 edited bridge ") as folder:
            root = Path(folder)
            copy = root/"Disposable project"
            ProjectWorkspace.open(baseline).save(copy)
            for step in ("change","reopen"):
                subprocess.run([sys.executable,__file__,step,str(root)],check=True,timeout=130,
                               env={**os.environ,"FORTH_BRIDGE_MODEL_DATA":str(copy)})
            assert revision(baseline)==original
        print("Original bundled inputs match their pre-demo revision.",flush=True)
