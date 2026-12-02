"""Full-bridge native Qt envelope and CSV verification."""
import csv
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
from time import perf_counter

from PyQt6.QtWidgets import QApplication

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge_app import SolverApp
from result_envelope_dialog import ResultEnvelopeDialog, write_envelope_results

app = QApplication([])
window = SolverApp()
window.run_analysis()
assert window._analysis_state() == "current"
dialog = ResultEnvelopeDialog(window)
dialog.scope.setCurrentText("All executed scenarios")
start = perf_counter()
dialog.compute()
data = dialog.results
assert data is not None, dialog.status.text()
print(f"35-scenario recovery and table preview: {perf_counter()-start:.3f}s", flush=True)
assert len(data["Member"]) == 2008
assert sum(map(len, data["Member"].values())) == 12048
assert len(data["Node"]) == 861 and len(data["Support"]) == 16
assert len(data["Deflection"]) == 2008
assert all(r["scenario"] in dialog.scenarios for group in data.values()
           for entity in group.values() for component in entity.values()
           for r in component.values())
dialog.entity.setText("M1")
assert dialog.table.rowCount() == 18
with TemporaryDirectory() as folder:
    path = Path(folder) / "env.csv"
    write_envelope_results(path, data, dialog.scenarios, dialog.provenance, dialog.computed_scope)
    with path.open(newline="", encoding="utf-8") as stream:
        rows = sum(1 for _ in csv.DictReader(stream))
    expected = 3 * (12048 + 2008 * 2 + 861 * 7 + 16 * 6)
    assert rows == expected
    print(f"{rows} CSV extrema, 12048 member/component pairs", flush=True)
dialog.scope.setCurrentText("Selected scenario IDs")
dialog.custom.setText("case:4")
dialog.station_member.setText("M1")
dialog.compute()
assert dialog.results is not None, dialog.status.text()
assert "Station" in dialog.results
assert all(r["scenario"] == ("case", 4) for group in dialog.results.values()
           for entity in group.values() for component in entity.values()
           for r in component.values())
with TemporaryDirectory() as folder:
    path = Path(folder) / "envelopes.pdf"
    with patch("result_envelope_dialog.QFileDialog.getSaveFileName", return_value=(str(path), "")):
        dialog.report()
    assert path.read_bytes().startswith(b"%PDF")
    if os.environ.get("FORTH_PDF_REVIEW"):
        Path(os.environ["FORTH_PDF_REVIEW"]).write_bytes(path.read_bytes())
    print("Selected case 4 station-wise report generated.", flush=True)
window.param_temperature.setValue(16)
assert window._analysis_state() == "stale"
try:
    window._recover_envelope_scope({("case", 1)})
except ValueError:
    print("Stale envelope computation rejected.", flush=True)
else:
    raise AssertionError("stale inputs accepted")
dialog.close()
window._skip_project_close_prompt = True
window.close()
