"""Native Qt assessment save and export checks in an isolated project."""
import csv
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from project_workspace import ProjectWorkspace, revision
import bridge_core as core

original = core.DATA_DIR
before = revision(original)
with TemporaryDirectory() as folder:
    path = ProjectWorkspace.open(original).save(Path(folder) / "Assessment project")
    command = """
from pathlib import Path
import csv, json
from unittest.mock import patch
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication, QInputDialog, QFileDialog, QPushButton, QTableWidget, QComboBox
import bridge_core
from bridge_app import SolverApp
from project_workspace import ProjectWorkspace
from forth_bridge_calculation_report import write_calculation_report
app = QApplication([])
window = SolverApp()
window.run_analysis()
before = window._result_provenance()
target = bridge_core.DATA_DIR
data = {"reference":"Candidate", "members":{"M1":{"effective_length_m":3.5,"notes":"Fixture only"}}}
failures = []
def inspect():
    dialog = app.activeModalWidget()
    try:
        assert dialog.findChild(QTableWidget).rowCount() == 8
        combos = dialog.findChildren(QComboBox)
        scope = next(c for c in combos if c.findText("Strength (LRFD)") >= 0)
        scope.setCurrentText("Strength (LRFD)")
        assert any(c.count() == 12 and c.itemText(0).startswith("combination") for c in combos)
        scope.setCurrentText("Basic cases")
        assert any(c.count() == 9 and c.itemText(0).startswith("case") for c in combos)
        buttons = {b.text():b for b in dialog.findChildren(QPushButton)}
        with patch.object(QInputDialog,"getMultiLineText",return_value=(json.dumps(data),True)):
            buttons["Edit and save assessment metadata"].click()
        assert window._analysis_state() == "current"
        assert window._result_provenance() == before
        assert ProjectWorkspace.open(target).settings["steel_assessment"] == data
        status = next(c for c in combos if c.findText("All input statuses") >= 0)
        status.setCurrentText("Provisional input")
        assert dialog.findChild(QTableWidget).item(0,2).text() == "Provisional input"
        csv_path = target/"assessment.csv"
        with patch.object(QFileDialog,"getSaveFileName",return_value=(str(csv_path),"")):
            buttons["Export selected member applicability"].click()
        with csv_path.open(newline="",encoding="utf-8") as f:
            rows=list(csv.DictReader(f))
        assert len(rows)==8 and all(not row["utilization"] and not row["resistance"] for row in rows)
        assert all(row["analysis_revision"]==before["analysis_revision"] for row in rows)
    except Exception as error:
        failures.append(error)
    finally:
        dialog.accept()
QTimer.singleShot(0,inspect)
window._open_steel_assessment()
if failures:
    raise failures[0]
for key in ("selected","envelope"):
    folder=target/key
    out=write_calculation_report(folder/"assessment.pdf",result_summary=[key],
        result_summary_title="Selected scenario provenance" if key=="selected" else "Signed result envelope summary")
    assert out.read_bytes().startswith(b"%PDF")
window.close()
print("Native Qt assessment save, current revision, reopen, eight CSV rows and both PDF variants passed.")
"""
    import subprocess
    subprocess.run([sys.executable, "-B", "-c", command], check=True, timeout=120,
                   env={**os.environ, "FORTH_BRIDGE_MODEL_DATA": str(path)})
assert revision(original) == before
