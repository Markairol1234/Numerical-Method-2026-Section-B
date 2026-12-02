"""Controlled Qt worker responsiveness, staged station export and provenance."""
import csv
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

from PyQt6.QtCore import QEventLoop, QTimer
from PyQt6.QtWidgets import QApplication

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge_app import SolverApp
from result_envelope_dialog import ResultEnvelopeDialog

app = QApplication([])
window = SolverApp()
window.run_analysis()
dialog = ResultEnvelopeDialog(window)
dialog.scope.setCurrentText("Selected scenario IDs")
dialog.custom.setText("case:1,case:4")
ticks = []
timer = QTimer()
timer.timeout.connect(lambda: ticks.append(perf_counter()))
timer.start(20)


def wait():
    job = dialog.job
    assert job is not None, dialog.status.text()
    loop = QEventLoop()
    job.finished.connect(loop.quit)
    QTimer.singleShot(150000, loop.quit)
    loop.exec()
    assert dialog.job is None, dialog.status.text()


start = perf_counter()
dialog.start_compute()
wait()
assert dialog.results is not None, dialog.status.text()
assert len(ticks) > 5
print(f"Two scenarios: {perf_counter()-start:.3f}s, {len(ticks)} Qt ticks", flush=True)
dialog.start_compute()
assert dialog.job is None and "cached" in dialog.status.text()

dialog.custom.setText("case:4")
dialog.start_compute()
window.param_temperature.setValue(16)
wait()
assert dialog.results is None and "Discarded" in dialog.status.text()
window.param_temperature.setValue(15)
window.run_analysis()
window_revision = window._result_provenance()["analysis_revision"]
with TemporaryDirectory() as tmp:
    folder = Path(tmp)
    path = folder / "stationwise.csv"
    start = perf_counter()
    dialog._start_job(str(path))
    wait()
    assert path.exists(), dialog.status.text()
    members = set()
    sides = set()
    count = 0
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            count += 1
            members.add(row["Entity"])
            if row["Side"]:
                sides.add(row["Side"])
            assert row["Scenario type"] == "case" and row["Scenario ID"] == "4"
            assert row["analysis_revision"] == window_revision
    expected = 18 * (2008 * 21 + 590)
    assert len(members) == 2008 and sides == {"left", "right"} and count == expected, count
    print(f"Full C4 station export: {count} rows, {len(members)} members in {perf_counter()-start:.3f}s", flush=True)
    cancelled = folder / "cancelled.csv"
    dialog._start_job(str(cancelled))
    dialog.cancel()
    wait()
    assert not cancelled.exists() and not list(folder.glob("*.tmp"))
    print("Cancelled station export left no staged or published file.", flush=True)
    if __import__("os").environ.get("FORTH_VERIFY_MULTI_STATION"):
        dialog.custom.setText("case:4,combination:2")
        multi = folder / "multi.csv"
        start = perf_counter()
        dialog._start_job(str(multi))
        wait()
        assert multi.exists(), dialog.status.text()
        with multi.open(newline="", encoding="utf-8") as f:
            rows = csv.DictReader(f)
            count, members, scenarios = 0, set(), set()
            for row in rows:
                count += 1
                members.add(row["Entity"])
                scenarios.add((row["Scenario type"], row["Scenario ID"]))
        assert count >= expected and len(members) == 2008
        assert scenarios == {("case", "4"), ("combination", "2")}
        print(f"Full two-scenario station export: {count} rows in {perf_counter()-start:.3f}s",
              flush=True)
    station = folder / "selected-stations.csv"
    nodes = folder / "selected-nodes.csv"
    window._write_station_results_csv(station)
    window._write_nodal_results_csv(nodes)
    ends = folder / "ends.csv"
    window._write_member_end_actions_csv(ends)
    with ends.open(newline="", encoding="utf-8") as f:
        records = list(csv.DictReader(f))
    assert len(records) == 4016 and records[0]["analysis_revision"] == window_revision
    with station.open(newline="", encoding="utf-8") as f:
        assert next(csv.DictReader(f))["analysis_revision"] == window_revision
    with nodes.open(newline="", encoding="utf-8") as f:
        assert next(csv.DictReader(f))["analysis_revision"] == window_revision
    print("Selected station/nodal provenance agrees with envelope revision.", flush=True)
dialog.close()
window._skip_project_close_prompt = True
window.close()
