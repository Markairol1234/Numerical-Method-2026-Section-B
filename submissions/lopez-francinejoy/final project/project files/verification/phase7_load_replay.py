"""Native spreadsheet edit, save, reopen and solver replay on a disposable project."""
import csv
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
ROWS = {
    "Manual Nodal Loads": [(100, "Replay", "nodal_force", "N1", "Z-", 12, "kN", ""),
                           (100, "Replay", "nodal_moment", "N1", "X+", 4, "kN.m", "")],
    "Member Point Loads": [(100, "Replay", "member_point", "M1", "Y-", 7, "kN", 0.375)],
    "Member Distributed Loads": [(100, "Replay", "member_uniform", "M1", "Z+", 3, "kN/m", "")],
}


def stage(base, reopen):
    os.environ["FORTH_BRIDGE_MODEL_DATA"] = str(base / "project")
    import numpy as np
    from PyQt6.QtCore import QSettings, QTimer, Qt
    from PyQt6.QtTest import QTest
    from PyQt6.QtWidgets import QApplication, QFileDialog, QMessageBox, QPushButton
    import bridge_core as core
    from bridge_app import SolverApp
    from manual_load_sheet import ManualLoadSheet, configuration_rows
    from project_workspace import ProjectWorkspace
    from result_spreadsheet import NODAL, SUPPORT, STATIONS

    app = QApplication([])
    prefs = QSettings(str(base / "temp.ini"), QSettings.Format.IniFormat)
    with patch("structural_workspace.QSettings", return_value=prefs):
        window = SolverApp()
    window.show()
    window.raise_()
    window.activateWindow()
    window.model_canvas.setFocus()
    QTest.qWait(80)
    window._workspace_actions["Run Analysis"].trigger()
    assert window._analysis_state() == "current", (window._analysis_state(), window.results_status.text(),
                                                    type(app.focusWidget()).__name__)
    expected_rows = [row for rows in ROWS.values() for row in rows]
    if reopen:
        expected_rows[0] = (*expected_rows[0][:5], 19, *expected_rows[0][6:])

    for kind, records in ROWS.items():
        errors = []
        def manipulate():
            dialog = app.activeModalWidget()
            try:
                assert isinstance(dialog, ManualLoadSheet)
                if reopen:
                    assert dialog.model.rowCount(dialog.table.rootIndex()) == len(records)
                    for row in range(dialog.proxy.rowCount()):
                        dialog.table.selectRow(row)
                        if row == 0:
                            dialog.delete()
                            break
                    while dialog.proxy.rowCount():
                        dialog.table.selectRow(0)
                        dialog.delete()
                else:
                    def add_with_form(record):
                        from PyQt6.QtWidgets import QComboBox, QLineEdit, QDialogButtonBox
                        def fill():
                            form = app.activeModalWidget()
                            edits = form.findChildren(QLineEdit)
                            for field, value in zip(edits, (record[0], record[1], record[3], record[5], record[7]), strict=True):
                                field.setText(str(value))
                            combos = form.findChildren(QComboBox)
                            combos[0].setCurrentText(record[2])
                            combos[1].setCurrentText(record[4])
                            form.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Ok).click()
                        QTimer.singleShot(0, fill)
                    add_button = next(b for b in dialog.findChildren(QPushButton) if b.text() == "Add")
                    for row in records:
                        add_with_form(row)
                        add_button.click()
                    if kind == "Manual Nodal Loads":
                        dialog.search.setText("nodal_force")
                        dialog.table.selectRow(0)
                        prior = dialog.assignments.copy()
                        app.clipboard().setText("100\tReplay\tnodal_force\tN1\tZ-\tnan\tkN\t")
                        with patch.object(QMessageBox, "warning") as warning:
                            dialog.paste()
                            warning.assert_called_once()
                        assert dialog.assignments == prior
                        add_with_form((*records[0][:5], 19, *records[0][6:]))
                        next(b for b in dialog.findChildren(QPushButton) if b.text() == "Edit").click()
                        dialog.search.clear()
                    dialog.search.setFocus()
                    mode = window._viewer_mode
                    QTest.keyClicks(dialog.search, "qwr")
                    QTest.keyClick(dialog.search, Qt.Key.Key_F11)
                    assert dialog.search.text() == "qwr" and mode == window._viewer_mode and not window.isFullScreen()
                    dialog.search.clear()
                    dest = base / (kind + ".csv")
                    with patch.object(QFileDialog, "getSaveFileName", return_value=(str(base / "project" / "nodes.csv"), "")), patch.object(
                            QMessageBox, "warning") as warning:
                        dialog.export()
                        warning.assert_called_once()
                    with patch.object(QFileDialog, "getSaveFileName", return_value=(str(dest), "")):
                        dialog.export()
                    with dest.open(encoding="utf8", newline="") as stream:
                        rows = list(csv.reader(stream))[1:]
                    assert len(rows) == len(records)
                    if kind == "Member Point Loads":
                        assert rows[0][7] == "0.375"
                dialog.apply()
                assert not dialog.isVisible()
            except BaseException as error:
                errors.append(error)
                dialog.reject()
        QTimer.singleShot(0, manipulate)
        window._workspace_actions[kind].trigger()
        if errors:
            raise errors[0]
        assert window._analysis_state() == "stale"
    window._workspace_actions["Save Project"].trigger()
    saved = ProjectWorkspace.open(base / "project")
    if reopen:
        assert not saved.settings.get("manual_cases")
    else:
        expected_rows[0] = (*expected_rows[0][:5], 19, *expected_rows[0][6:])
        expected_rows = [(*row[:3], row[3].removeprefix("N"), *row[4:]) for row in expected_rows]
        assert configuration_rows(saved.settings) == expected_rows
    window.raise_()
    window.activateWindow()
    window.model_canvas.setFocus()
    QTest.qWait(80)
    window._workspace_actions["Run Analysis"].trigger()
    assert window._analysis_state() == "current", (window._analysis_state(), window.results_status.text(),
                                                    type(app.focusWidget()).__name__)
    direct, _, _, cases, _ = core.run_rev3_workflow(load_configuration=window._load_configuration, **window._current_load_params())
    identity = 1 if reopen else 100
    assert (100 in window.results_by_case) != reopen
    reference = next(case for case in cases if case.load_case_id == identity)
    actual = window.results_by_case[identity]
    np.testing.assert_array_equal(actual.displacements, reference.displacements)
    for node in actual.reactions:
        np.testing.assert_array_equal(actual.reactions[node], reference.reactions[node])
    _, profiles = window._member_force_results(reference.displacements, {identity: 1.0}, members={"M1"})
    expected = profiles["M1"]
    for sheet in (NODAL, SUPPORT, STATIONS):
        window._workspace_actions[sheet].trigger()
        results = window._result_sheet
        index = next(i for i in range(results.scenario.count())
                     if results.scenario.itemData(i) == ("case", identity))
        results.scenario.setCurrentIndex(index)
        assert results.metadata.get("scenario_id") == identity and results.rows.rows, (
            sheet, results.identity.text(), results.scenario.currentData(), len(actual.reactions))
        if sheet == STATIONS:
            results.member.setCurrentText("M1")
            np.testing.assert_array_equal(
                [row[3:9] for row in results.rows.rows],
                np.column_stack([expected[name] for name in
                                 ("axial", "shear_y", "shear_z", "torsion", "moment_y", "moment_z")]))
        capture = os.environ.get("FORTH_BOUNDED_EXTRA_CAPTURE")
        if capture and not reopen and sheet in (NODAL, STATIONS):
            app.processEvents()
            assert results.grab().save(f"{capture}-{sheet.split()[0]}.png")
    window._result_sheet.close()
    node_item = window.structural_explorer.topLevelItem(0).child(0).child(0).child(0)
    window.structural_explorer.itemClicked.emit(node_item, 0)
    assert window._selected == 1 and "NODE N1" in window.detail.toPlainText()
    assert "analysis current" in window.workspace_status.text()
    assert "861 nodes" in window.workspace_status.toolTip()
    window.close()
    assert not window.isVisible()
    print(f"{'Reopen and delete' if reopen else 'Create and edit'}: sheets, schema, exact displacement and reaction arrays, forces and provenance checked.")


def main():
    from project_workspace import ProjectWorkspace, revision
    original = ROOT / "model_data"
    before = revision(original)
    with TemporaryDirectory() as folder:
        base = Path(folder)
        ProjectWorkspace.open(original).save(base / "project")
        for flag in ("create", "reopen"):
            subprocess.run([sys.executable, "-B", __file__, folder, flag], check=True, timeout=100)
    assert revision(original) == before


if __name__ == "__main__":
    if len(sys.argv) > 1:
        stage(Path(sys.argv[1]), sys.argv[2] == "reopen")
    else:
        main()
