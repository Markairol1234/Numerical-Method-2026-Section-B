"""Controlled native smoke for Group 3 presentation and navigation."""
from pathlib import Path
import csv
import os
from tempfile import TemporaryDirectory
from unittest.mock import patch

import phase10_native_probe as native
from PyQt6 import sip
from PyQt6.QtCore import QEventLoop, QTimer, Qt
from PyQt6.QtWidgets import QApplication, QComboBox, QDialogButtonBox, QFileDialog, QMenu, QMessageBox, QTabWidget, QTableView

from analysis_summary import validate_governor
from detail_dialogs import select_report_station


def activate(command, verification):
    errors = []
    def check():
        widget = QApplication.activeModalWidget()
        try:
            assert widget is not None, command.text()
            verification(widget)
        except Exception as error:
            errors.append(error)
        finally:
            if widget is not None and not sip.isdeleted(widget):
                widget.reject()
    QTimer.singleShot(90, check)
    (command.trigger if hasattr(command, "trigger") else command.click)()
    if errors:
        raise errors[0]


def workflow(window, temporary):
    root = Path(os.environ["FORTH_G3_EVIDENCE"])
    root.mkdir(parents=True, exist_ok=True)
    window.showMaximized()
    app = QApplication.instance()
    app.processEvents()
    scale = window.devicePixelRatioF()
    print("Qt scaling", scale, "available", window.screen().availableGeometry().size(), flush=True)

    def capture(widget, key):
        app.processEvents()
        assert widget.grab().save(str(root / f"{os.environ.get('FORTH_PROBE_PREFIX', 'Group3')}-{key}.png"))

    def tab(dialog, name):
        tabs = dialog.findChild(QTabWidget)
        idx = next(i for i in range(tabs.count()) if tabs.tabText(i) == name)
        tabs.setCurrentIndex(idx)
        return tabs.currentWidget()

    def button(dialog, label):
        return next(button for button in dialog.findChild(QDialogButtonBox).buttons() if button.text() == label)

    commands = window.findChild(QMenu, "WorkspaceCommandsMenu")
    menus = {action.text(): action.menu() for action in commands.actions()}
    info = {action.text(): action for action in menus["Analysis information"].actions()}
    publish = {action.text(): action for action in menus["Publication"].actions()}
    for name in ("Calculation Report", "Structural Drawings", "Member Detail Report", "Material Take-Off", "Results CSV"):
        assert publish[name] is window._workspace_actions[name]
    assert publish["Independent Benchmarks"] is info["Independent Benchmarks"]
    assert window.save_png_action in publish.values()

    if os.environ.get("FORTH_G3_QUICK"):
        def compact(dialog):
            screen = dialog.screen().availableGeometry()
            dialog.resize(min(screen.width()-20, 780), min(screen.height()-30, 550))
            dialog.tabs.setCurrentIndex(1)
            capture(dialog, f"Benchmark-DPI-{round(scale * 100)}")
            print(f"  Checks viewport {dialog.table.viewport().width()} × {dialog.table.viewport().height()} logical pixels",
                  flush=True)
            assert dialog.height() <= screen.height() - 20
            assert dialog.table.viewport().height() >= 100
            for widget in (dialog.run, dialog.selection, dialog.pattern, dialog.export):
                assert dialog.rect().contains(widget.mapTo(dialog, widget.rect().bottomRight())), widget
            dialog.selection.setCurrentText("Portal frame")
            dialog.tabs.setCurrentIndex(0)
            app.processEvents()
            assert dialog.height() <= screen.height() - 20
            assert "Restrained DOFs:" in dialog.fixture.text()
            assert dialog.properties.model().rowCount() == 6
            if scale >= 1.99:
                capture(dialog, "Benchmark-Fixture-DPI-200")
        activate(info["Independent Benchmarks"], compact)
        return

    def unsolved(dialog):
        assert "Unassembled" in tab(dialog, "System").browser.toPlainText()

    activate(info["Numerical Method Information"], unsolved)
    window.run_analysis()
    equilibrium = window.results_by_case[1].equilibrium
    assert window._analysis_state() == "current"
    print("Current case and combination results", len(window.results_by_case), len(window.combination_analysis), flush=True)

    def method(dialog):
        text = tab(dialog, "System").browser.toPlainText()
        assert "5,166" in text and "93,318" in text and "92,606" in text
        choices = dialog.findChild(QComboBox)
        choices.setCurrentIndex(0)
        assert f"{equilibrium.backward_error:.6g}" in tab(dialog, "Numerical Checks").browser.toPlainText()
        assert "SuperLU" in tab(dialog, "Method").browser.toPlainText()
        assert tab(dialog, "Timings").model().rowCount() == 6
        tab(dialog, "System")
        capture(dialog, "Numerical-Method")

    activate(info["Numerical Method Information"], method)

    def checks(dialog):
        dialog.selection.setCurrentText("Portal frame")
        assert dialog.schematic.fixture["nodal_loads"] == [[3, 12., 0., 0., 0., 0., 0.]]
        dialog.pattern.setCurrentIndex(1)
        assert [record[2] for record in dialog.schematic.fixture["nodal_loads"]] == [-8., -8.]
        capture(dialog, "Benchmark-After")
        dialog.run.click()
        loop = QEventLoop(dialog)
        dialog.process.finished.connect(loop.quit)
        timeout = QTimer(loop)
        timeout.setSingleShot(True)
        timeout.timeout.connect(loop.quit)
        timeout.start(25_000)
        loop.exec()
        assert dialog.source == "Executed in this dialog", dialog.status.text()
        assert sum(row["passed"] == "True" for row in dialog.rows) == 404
        for family, label in (("Cantilever", "Cantilever"), ("Simply supported beam", "Simple-Beam")):
            dialog.selection.setCurrentText(family)
            capture(dialog, f"Benchmark-{label}")
        dialog.selection.setCurrentText("Portal frame")
        dialog.pattern.setCurrentIndex(0)
        capture(dialog, "Benchmark-After")
        dialog.tabs.setCurrentIndex(1)
        capture(dialog, "Benchmark-Checks")
        def walkthrough(matrix):
            table = tab(matrix, "Stiffness").findChild(QTableView)
            selector = next(widget for widget in matrix.findChildren(QComboBox)
                            if widget.accessibleName() == "Stiffness matrix")
            selector.setCurrentText("Reduced stiffness")
            model = table.model()
            assert model.rowCount() == 12
            assert model.columns[0] == "N2:DX"
            output = temporary / "Matrix-Export.csv"
            with patch.object(QFileDialog, "getSaveFileName", return_value=(str(output), "")):
                from PyQt6.QtWidgets import QPushButton
                next(w for w in matrix.findChildren(QPushButton) if w.text() == "Export matrix…").click()
            with output.open(encoding="utf-8-sig", newline="") as file:
                rows = list(csv.reader(file))
            assert rows[0][1:] == list(model.columns)
            assert float(rows[1][1]) == model.rows[0][0]
            capture(matrix, "Matrix-After")
            assert tab(matrix, "Recovery").model().rowCount() > 0
        activate(dialog.walkthrough, walkthrough)
    # activate accepts both a QAction and a button by binding the latter's click.
    activate(info["Independent Benchmarks"], checks)

    window._on_load_selection_changed(0)
    window.tabs.setCurrentWidget(window.tab_results)
    window._select_structural_entity("M12")

    def summary(dialog):
        choices = dialog.findChild(QComboBox)
        choices.setCurrentIndex(0)
        view = tab(dialog, "Governing Responses").findChild(QTableView)
        proxy = view.pages.sourceModel()
        source = proxy.sourceModel()
        rows = source.rows
        index = next(i for i, row in enumerate(rows) if row[0] == "T" and row[1] == "Absolute")
        expected = rows[index]
        assert expected[5] == "M1602"
        target = proxy.mapFromSource(source.index(index, 0))
        view.set_page(target.row() // view.pages.size)
        view.setCurrentIndex(view.pages.mapFromSource(target))
        view.scrollTo(view.currentIndex())
        capture(dialog, "Summary-After")
        button(dialog, "Inspect Governing Result").click()
        report = window._member_report
        assert report.member.currentText() == expected[5]
        assert tuple(report.scenario.currentData()) == ("case", 1)
        station_view = report.tabs.currentWidget()
        assert report.tabs.tabText(report.tabs.currentIndex()) == "Scenario Stations"
        assert abs(station_view.currentIndex().data(Qt.ItemDataRole.UserRole) - expected[2]) < 1e-6
        assert abs(station_view.model().index(station_view.currentIndex().row(), 0).data(Qt.ItemDataRole.UserRole) - expected[6]) < 1e-9
        try:
            select_report_station(report, expected[6], "not-a-side", "torsion", expected[2])
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid discontinuity side was accepted")
        capture(report, "Governing-Navigation")
        report.close()

    with patch.object(window.model, "solve_combination", side_effect=AssertionError("Unexpected solve")):
        activate(info["Analysis Summary"], summary)
    print("C1 torsion governor M1602 opened exact station and verified underlying signed value.", flush=True)

    def diagnostics(dialog):
        view = tab(dialog, "Findings")
        assert any(row[0] == "Passed numerical check" for row in view.model().rows)
        capture(dialog, "Diagnostics-After")
        tab(dialog, "Numerical Checks")
        button(dialog, "Select moment-residual joint").click()
        assert window._selected == equilibrium.joint_moment_node

    activate(info["Model Diagnostics"], diagnostics)
    def envelope(dialog):
        dialog.scope.setCurrentText("Selected scenario IDs")
        dialog.custom.setText("case:1")
        dialog.entity.setText("M1602")
        dialog.compute()
        assert dialog.results is not None, dialog.status.text()
        index = next(i for i, row in enumerate(dialog.preview_rows)
                     if row[2] == "torsion_kNm" and row[3] == "absolute")
        dialog.table.setCurrentCell(index, 4)
        dialog.inspect_button.click()
        report = window._member_report
        assert report.member.currentText() == "M1602"
        assert report.tabs.tabText(report.tabs.currentIndex()) == "Scenario Stations"
        report.close()

    activate(window._workspace_actions["Result Envelopes"], envelope)
    print("Filtered C1 envelope row opened M1602 at the same recovered torsion station.", flush=True)
    revision = window._result_provenance()
    old = window.param_temperature.value()
    window.param_temperature.setValue(old + 1)
    try:
        validate_governor(window, revision, ("case", 1), "M1602")
    except ValueError:
        print("Stale governor rejected for edited project.", flush=True)
    else:
        raise AssertionError("Stale navigation accepted")
    window.param_temperature.setValue(old)
    window.tabs.setCurrentWidget(window.tab_loads)
    window.load_filter.clear()
    window._switch_load_category("Load Case")
    case_two = next(i for i, (category, case) in enumerate(window.entries)
                    if category == "Load Case" and case.id == 2)
    window._on_load_selection_changed(case_two)
    assert window._analysis_state() == "current"
    assert window._current()[0].id == 2
    assert window._results_dirty
    menus["Publication"].popup(window.mapToGlobal(window.rect().topLeft()))
    capture(menus["Publication"], "Publication")
    menus["Publication"].close()
    output = temporary / "public-results.csv"
    companion = temporary / "public-results.stations.csv"
    companion.write_text("Existing station evidence")
    with patch.object(QFileDialog, "getSaveFileName", return_value=(str(output), "")), patch.object(
            QMessageBox, "critical") as failure, patch.object(QMessageBox, "information") as success:
        publish["Results CSV"].trigger()
        assert failure.called and not output.exists()
        assert companion.read_text() == "Existing station evidence"
        fresh = temporary / "publication-results.csv"
        with patch.object(QFileDialog, "getSaveFileName", return_value=(str(fresh), "")):
            publish["Results CSV"].trigger()
        assert success.called and fresh.is_file()
        with (temporary / "publication-results.stations.csv").open(newline="", encoding="utf-8") as stream:
            rows = csv.DictReader(stream)
            first = next(rows)
        assert first["scenario_type"] == "case" and first["scenario_id"] == "2"
        profile = window._current_member_diagrams[first["member_id"]]
        assert float(first["N_kN"]) == float(profile["axial"][0])
        assert "DECK DEAD" in first["scenario"]
        assert first["analysis_revision"] == revision["analysis_revision"]
        assert len(list(temporary.glob("publication-results*.csv"))) == 5
    print("Publication menu routes shared actions. Results CSV refused an existing companion and wrote five current C2 outputs after switching on another tab.", flush=True)


if __name__ == "__main__":
    native.workflow = workflow
    with TemporaryDirectory() as folder:
        native.run(Path(folder))
