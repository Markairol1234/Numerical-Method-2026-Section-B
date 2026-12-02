"""Controlled Windows replay of the Group 2 application commands."""
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import phase10_native_probe as native
from PyQt6.QtCore import QEventLoop, QProcess, Qt, QTimer
from PyQt6 import sip
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QComboBox, QDialogButtonBox, QDockWidget, QLineEdit, QMenu, QTextBrowser


def invoke(window, title, check):
    commands = window.findChild(QMenu, "WorkspaceCommandsMenu")
    menu = next(action.menu() for action in commands.actions() if action.text() == "Analysis information")
    command = next(action for action in menu.actions() if action.text() == title)
    errors = []

    def inspect():
        dialog = QApplication.activeModalWidget()
        try:
            assert dialog.windowTitle() == title
            check(dialog)
        except Exception as error:
            errors.append(error)
        finally:
            if not sip.isdeleted(dialog):
                dialog.reject()

    QTimer.singleShot(120, inspect)
    command.trigger()
    if errors:
        raise errors[0]


def workflow(window, folder):
    out = Path(os.environ["FORTH_BRIDGE_GROUP2_CAPTURE_DIR"])
    out.mkdir(parents=True, exist_ok=True)
    app = QApplication.instance()
    window.showMaximized()
    app.processEvents()
    print(f"Windows Qt display scale {window.devicePixelRatioF():g}", flush=True)
    explorer = window.findChild(QDockWidget, "StructuralExplorer")
    explorer.hide()
    window.tabs.setFocus()
    QTest.keyClick(window.tabs, Qt.Key.Key_F, Qt.KeyboardModifier.ControlModifier)
    app.processEvents()
    assert explorer.isVisible()
    find = explorer.findChild(QLineEdit)
    assert find.hasFocus()
    with patch.object(window, "_focus_renderer_on") as camera:
        find.setText("m12")
        QTest.keyClick(find, Qt.Key.Key_Return)
        assert window._selected == "M12"
        properties = window.detail.toPlainText().lower()
        assert "m12" in properties
        assert all(f"local {axis}" in properties for axis in "xyz")
        if "summary" in os.environ.get("FORTH_BRIDGE_GROUP2_PROBES", ""):
            assert window.detail.grab().save(str(out / "Group2-Member-Axes.png"))
        if "summary" not in os.environ.get("FORTH_BRIDGE_GROUP2_PROBES", ""):
            assert explorer.grab().save(str(out / "Group2-Search.png"))
        find.setText("n5")
        QTest.keyClick(find, Qt.Key.Key_Return)
        assert window._selected == 5
        camera.assert_not_called()
    print("Ctrl+F restored Explorer; M12 and N5 selected via Enter without camera motion.", flush=True)
    for renderer in window._available_renderers():
        window._set_model_renderer(renderer)
        app.processEvents()
        assert window._selected == 5 and window._active_renderer == renderer
    print("N5 stayed selected across Matplotlib and OpenGL switching.", flush=True)
    if "summary" in os.environ.get("FORTH_BRIDGE_GROUP2_PROBES", ""):
        invoke(window, "Analysis Summary", lambda d: require_text(d, "Analysis status: unsolved"))
        invoke(window, "Model Diagnostics", lambda d: require_text(d, "Saved project record validation"))

    method = "Numerical Method Information"
    def unsolved(dialog):
        details = dialog.findChild(QTextBrowser).toPlainText()
        assert "Analysis status: unsolved" in details
        assert "Reduced stiffness: Unassembled" in details

    with patch.object(window, "run_analysis", side_effect=AssertionError("Reanalysis from dialog")):
        invoke(window, method, unsolved)
    window.run_analysis()
    assert window._analysis_state() == "current"
    def solved(dialog):
        scenario = dialog.findChild(QComboBox)
        assert scenario.count() == 35
        scenario.setCurrentIndex(scenario.findData("case:1"))
        details = dialog.findChild(QTextBrowser).toPlainText()
        assert "Total: 5,166 · Support-restrained: 48 · Support-unrestrained: 5,118" in details
        assert "Reduced stiffness: CSR 5,118 × 5,118" in details
        assert "Scenario: case 1" in details
        assert f"{window.results_by_case[1].equilibrium.backward_error:.6g}" in details
        if "summary" not in os.environ.get("FORTH_BRIDGE_GROUP2_PROBES", ""):
            assert dialog.grab().save(str(out / "Group2-Numerical-Method.png"))
        print(details.split("Equation inventory")[1].split("Model and degrees of freedom")[0], flush=True)
        scenario.setCurrentIndex(34)
        assert "Scenario: combination" in dialog.findChild(QTextBrowser).toPlainText()

    invoke(window, method, solved)
    if "summary" in os.environ.get("FORTH_BRIDGE_GROUP2_PROBES", ""):
        summary_probe(window, out)
    baseline = window.param_temperature.value()
    window.param_temperature.setValue(baseline + 1)
    assert window._analysis_state() == "stale"
    def stale(dialog):
        details = dialog.findChild(QTextBrowser).toPlainText()
        assert "Analysis status: stale" in details
        assert "Reduced stiffness: Unassembled" in details
        assert "Reduced-system backward error" not in details
    invoke(window, method, stale)
    if "summary" in os.environ.get("FORTH_BRIDGE_GROUP2_PROBES", ""):
        invoke(window, "Analysis Summary", lambda d: require_text(d, "No current executed response available."))
        invoke(window, "Model Diagnostics", lambda d: require_text(d, "Warning · Analytical inputs changed."))
    window.param_temperature.setValue(baseline)
    print("Numerical Method verified for unsolved, current case, current combination and stale input.", flush=True)
    if "benchmarks" in os.environ.get("FORTH_BRIDGE_GROUP2_PROBES", ""):
        benchmark_probe(window, out, folder)


def require_text(dialog, expected):
    assert expected in dialog.findChild(QTextBrowser).toPlainText(), expected


def summary_probe(window, out):
    window._on_load_selection_changed(0)
    window.tabs.setCurrentWidget(window.tab_results)
    window._select_structural_entity("M12")

    def verify_summary(dialog):
        choices = dialog.findChild(QComboBox)
        choices.setCurrentIndex(choices.findData("case:1"))
        require_text(dialog, "Executed: 9 cases and 26 combinations.")
        require_text(dialog, "Support FY (kN):")
        require_text(dialog, "+44928 at N860")
        require_text(dialog, "M12 sampled Local Y total translation (mm)")
        print(dialog.findChild(QTextBrowser).toPlainText().split("Signed extrema")[1].split("Academic limitation")[0],
              flush=True)
        assert dialog.grab().save(str(out / "Group2-Analysis-Summary.png"))

    with patch.object(window.model, "solve_combination", side_effect=AssertionError("Unexpected solve")), patch.object(
        window, "_member_force_results", side_effect=AssertionError("Unexpected recovery")
    ):
        invoke(window, "Analysis Summary", verify_summary)

    def verify_diagnostics(dialog):
        require_text(dialog, "Numerical equilibrium is pass")
        require_text(dialog, "Academic limitation")
        require_text(dialog, "Instructor-dependent")
        assert dialog.grab().save(str(out / "Group2-Model-Diagnostics.png"))
        button = next(button for button in dialog.findChild(QDialogButtonBox).buttons()
                      if button.text() == "Select largest joint force residual")
        assert button.isEnabled()
        button.click()

    invoke(window, "Model Diagnostics", verify_diagnostics)
    assert window._selected == window.results_by_case[1].equilibrium.joint_force_node
    print("Summary matched authoritative C1 data. Diagnostics navigated to the actual joint force residual governor.",
          flush=True)


def alternate_project(window, folder):
    from PyQt6.QtWidgets import QMessageBox
    mode = os.environ["FORTH_BRIDGE_GROUP2_ALTERNATE"]
    assert native.core.DATA_DIR.name == "Disposable-Bridge"
    assert window._analysis_state() == "none"
    invoke(window, "Numerical Method Information", lambda d: require_text(d, "Project: Group 2 alternate bridge"))
    invoke(window, "Analysis Summary", lambda d: require_text(d, "No current executed response"))
    window.run_analysis()
    assert len(window.results_by_case) == 9
    if mode == "change":
        workspace = native.gui.ProjectWorkspace.open(native.core.DATA_DIR)
        workspace.set_load_parameters({**window._current_load_params(), "deck_dead_kNm": 6.0})
        workspace.save()
        invoke(window, "Numerical Method Information", lambda d: require_text(d, "Analysis status: stale"))
        with patch.object(QMessageBox, "critical") as message:
            window.run_analysis()
        assert message.called
        invoke(window, "Model Diagnostics", lambda d: require_text(d, "Error · Analysis failed."))
        invoke(window, "Analysis Summary", lambda d: require_text(d, "No current executed response"))
        print("Disposable saved edit: stale, real rejected rerun, failure and stale-result suppression verified.", flush=True)
    else:
        assert window.param_deck_dead.value() == 6
        invoke(window, "Analysis Summary", lambda d: require_text(d, "Project: Group 2 alternate bridge"))
        invoke(window, "Model Diagnostics", lambda d: require_text(d, "Analysis status: current"))
        print("Reopened alternate project with saved edit, solved and verified its own identity and results.", flush=True)


def benchmark_probe(window, out, folder):
    from benchmark_inspection import HISTORICAL, read_records
    from PyQt6.QtWidgets import QFileDialog

    fingerprint = native.core.fingerprint(native.core.DATA_DIR)
    revision = window._result_provenance()["analysis_revision"]
    def verify(dialog):
        assert dialog.source.startswith("Historical")
        path = folder / "Group2-Benchmark-Export.csv"
        dialog.run.click()
        assert dialog.process.state() != QProcess.ProcessState.NotRunning
        loop = QEventLoop()
        timer = QTimer(loop)
        timer.setSingleShot(True)
        timer.timeout.connect(loop.quit)
        dialog.process.finished.connect(loop.quit)
        timer.start(30000)
        loop.exec()
        assert dialog.source == "Executed in this dialog", dialog.status.text()
        assert dialog.rows == read_records(HISTORICAL)
        for family, benchmark, quantity in (
            ("Cantilever", "cantilever-Y-2-1", "tip displacement"),
            ("Simply supported beam", "simple-Y-2-1", "midspan displacement"),
            ("Portal frame", "portal-lateral", "N3 DX"),
        ):
            dialog.selection.setCurrentText(family)
            rows = dialog._visible_rows()
            target = next(row for row in rows if row["benchmark"] == benchmark and row["quantity"] == quantity)
            assert all(row["passed"] == "True" for row in rows)
            row_index = rows.index(target)
            assert dialog.table.item(row_index, 5).text() == f"{float(target['actual']):.10g}"
            print(family, len(rows), target, flush=True)
        QApplication.processEvents()
        assert dialog.fixture.height() >= dialog.fixture.heightForWidth(dialog.fixture.width())
        assert dialog.grab().save(str(out / "Group2-Independent-Benchmarks.png"))
        assert dialog.walkthrough.isEnabled()
        nested = []

        def check_walkthrough():
            from PyQt6.QtWidgets import QTabWidget
            modal = QApplication.activeModalWidget()
            try:
                tabs = modal.findChild(QTabWidget)
                assert tabs.count() == 3
                assert "N3:" in tabs.widget(0).toPlainText()
                assert "Reduced stiffness" in tabs.widget(1).toPlainText()
                assert "Local member end actions" in tabs.widget(2).toPlainText()
                tabs.setCurrentIndex(1)
                assert modal.grab().save(str(out / "Group2-Benchmark-Walkthrough.png"))
                nested.append(True)
            finally:
                modal.reject()

        QTimer.singleShot(100, check_walkthrough)
        dialog.walkthrough.click()
        assert nested == [True]
        with patch.object(QFileDialog, "getSaveFileName", return_value=(str(path), "")):
            dialog.export.click()
        assert path.is_file()
        (out / path.name).write_bytes(path.read_bytes())
    invoke(window, "Independent Benchmarks", verify)
    assert native.core.fingerprint(native.core.DATA_DIR) == fingerprint
    assert window._result_provenance()["analysis_revision"] == revision
    print("Benchmark child process completed. Active project fingerprint and analysis revision preserved.", flush=True)


if __name__ == "__main__":
    from tempfile import TemporaryDirectory
    if os.environ.get("FORTH_BRIDGE_GROUP2_PROBES") == "alternate":
        from project_workspace import ProjectWorkspace
        with TemporaryDirectory() as temporary:
            copy = Path(temporary) / "Disposable-Bridge"
            workspace = ProjectWorkspace.open(native.core.DATA_DIR)
            workspace.settings["name"] = "Group 2 alternate bridge"
            workspace.save(copy)
            for mode in ("change", "reopen"):
                subprocess.run([sys.executable, __file__], timeout=120, check=True,
                               env={**os.environ, "FORTH_BRIDGE_MODEL_DATA": str(copy),
                                    "FORTH_BRIDGE_GROUP2_PROBES": "", "FORTH_BRIDGE_GROUP2_ALTERNATE": mode})
    else:
        native.workflow = alternate_project if os.environ.get("FORTH_BRIDGE_GROUP2_ALTERNATE") else workflow
        with TemporaryDirectory() as temporary:
            native.run(Path(temporary))
