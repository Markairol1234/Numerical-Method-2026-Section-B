"""Extend the established disposable deck-load replay with exact point-load sides."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import phase12_edit_probe as baseline
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QMessageBox
from detail_dialogs import open_member
from manual_load_sheet import apply_rows
from member_reporting import member_detail
from project_workspace import ProjectWorkspace, revision


def workflow(window, folder):
    if baseline.STAGE == "change":
        baseline.workflow(window, folder)
        with patch.object(QMessageBox, "information") as message:
            window._export_results_csv()
            assert message.called
        print("Stale export rejected without a destination picker.", flush=True)
        return
    baseline.workflow(window, folder)
    identity = ("case", 100)
    detail = member_detail(window, "M1", identity)
    candidates = [row for row in detail["stations"] if row["side"]]
    left, right = next((a, b) for i, a in enumerate(candidates) for b in candidates[i + 1:]
                       if a["station_m"] == b["station_m"] and a["side"] != b["side"])
    assert left["shear_y_kN"] != right["shear_y_kN"]
    for record in (left, right):
        open_member(window, member="M1", identity=identity,
                    station=(record["station_m"], record["side"], "shear_y_kN", record["shear_y_kN"]))
        dialog = window._member_report
        assert tuple(dialog.scenario.currentData()) == identity
        assert dialog.tabs.currentWidget().currentIndex().data(Qt.ItemDataRole.UserRole) == record["shear_y_kN"]
        assert record["side"] in dialog.status.text()
    print("Verified M1 shear on both sides of an actual disposable member point load:",
          left["station_m"], left["side"], left["shear_y_kN"], right["side"], right["shear_y_kN"], flush=True)
    window._member_report.close()


if __name__ == "__main__":
    if baseline.STAGE:
        with TemporaryDirectory() as temp:
            baseline.harness.workflow = workflow
            baseline.harness.run(Path(temp))
    else:
        bundled = baseline.harness.ROOT / "model_data"
        before = revision(bundled)
        with TemporaryDirectory(prefix="Phase 12.5 editor verification ") as temp:
            root = Path(temp)
            copy = root / "Group 4A disposable"
            workspace = ProjectWorkspace.open(bundled)
            apply_rows(workspace, [(100, "Disposable point", "member_point", "M1", "Y+", 10, "kN", 0.5)], {})
            workspace.save(copy)
            for step in ("change", "reopen"):
                subprocess.run([sys.executable, __file__, step, str(root)], timeout=200, check=True,
                               env={**os.environ, "FORTH_BRIDGE_MODEL_DATA": str(copy)})
        assert revision(bundled) == before
        print("Reference model unchanged across disposable edit, save and reopen.", flush=True)
