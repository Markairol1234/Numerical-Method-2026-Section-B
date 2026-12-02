"""Exercise real Qt window closure without directly exiting QApplication."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
from unittest.mock import patch

import phase10_native_probe as prior
from PyQt6.QtCore import QPoint, QProcess, QSettings, QTimer
from PyQt6.QtWidgets import QApplication, QGroupBox, QMessageBox, QToolButton
import bridge_core as core


def run(mode, folder):
    app = QApplication([])
    app.setStyle("Fusion")
    settings = QSettings(str(folder / "settings.ini"), QSettings.Format.IniFormat)
    start = None
    errors = []

    def verify():
        nonlocal start
        try:
            window.showMaximized()
            app.processEvents()
            if mode in {"solved", "editor", "repeat"}:
                window.run_analysis()
                assert window._analysis_state() == "current"
                checks = [item.equilibrium for item in window.results_by_case.values()]
                checks.extend(window.model.combination_equilibrium.values())
                assert len(checks) == 35 and all(item.status == "pass" for item in checks)
                print("35 equilibrium passes", flush=True)
            if mode == "repeat":
                window.run_analysis()
                assert window._analysis_state() == "current"
                window.param_temperature.setValue(window.param_temperature.value() + 1)
                with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Cancel):
                    assert not window.close()
                with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Discard):
                    start = perf_counter()
                    assert window.close()
                return
            if mode == "cancel-job":
                from benchmark_inspection import BenchmarkDialog
                from PyQt6.QtTest import QTest
                benchmark = BenchmarkDialog(window)
                benchmark.show()
                benchmark.run.click()
                assert benchmark.process.state() != QProcess.ProcessState.NotRunning
                benchmark.reject()
                for _ in range(80):
                    if benchmark.output is None:
                        break
                    QTest.qWait(100)
                assert benchmark.output is None and benchmark.cancelled
                assert benchmark.process.state() == QProcess.ProcessState.NotRunning
                benchmark.reject()
                print("Benchmark cancellation reaped the child process before normal app close", flush=True)
            if mode == "failed":
                with patch("bridge_app.run_rev3_workflow", side_effect=ValueError("controlled failure")), patch.object(
                    QMessageBox, "critical"
                ):
                    window.run_analysis()
                assert window._analysis_activity == "failed"
            if mode == "editor":
                from detail_dialogs import open_member
                open_member(window, member="M1", identity=("case", 1))
                window._workspace_actions["Nodes"].trigger()
                editor = window._live_project_editor
                assert editor is not None
                for category in ("Nodes", "Members", "Supports"):
                    editor.table_choice.setCurrentText(category)
                    app.processEvents()
                    assert editor.table.model().rowCount() == {"Nodes": 861, "Members": 2008, "Supports": 16}[category]
                out = os.environ.get("FORTH_4B_CAPTURES")
                if out:
                    assert editor.grab().save(str(Path(out) / "Group4B-Model-Editor.png"))
                    editor.close()
                    assert window._live_project_editor is None
                    window._workspace_actions["Nodes"].trigger()
            if mode == "pending":
                start = perf_counter()
                QTimer.singleShot(0, window.close)
                window.run_analysis()
                assert window._analysis_state() == "current"
                return
            if mode == "solved" and os.environ.get("FORTH_4B_CAPTURES"):
                from analysis_inspection import show_numerical_method
                from analysis_summary import show_analysis_summary
                from academic_help import HELP_DOCUMENTS, ROOT, open_help_document
                from PyQt6.QtGui import QDesktopServices
                from benchmark_inspection import BenchmarkDialog
                from PyQt6.QtTest import QTest
                from detail_dialogs import QuantityDialog, open_member
                from publication_dialogs import DrawingDialog
                window.tabs.setCurrentWidget(window.tab_model)
                window._set_model_renderer("OpenGL")
                QTest.qWait(100)
                gl = window._renderer_widgets["OpenGL"]
                assert gl.isValid()
                window._select_structural_entity("M1")
                QTest.qWait(250)
                out = Path(os.environ["FORTH_4B_CAPTURES"])
                # Capture the composited native window, including the OpenGL framebuffer.
                assert window.screen().grabWindow(int(window.winId())).save(str(out / "Group4B-Model-Viewport.png"))
                gl._report_failure("controlled release fallback")
                QTest.qWait(150)
                assert window._active_renderer == "Matplotlib"
                open_member(window, member="M1", identity=("case", 1))
                detail = window._member_report.detail
                for component in ("moment_y_kNm", "moment_z_kNm"):
                    row = next(row for row in detail["extrema"] if row["component"] == component and row["extremum"] == "max")
                    print(f"M1 C1 {component}: {row['signed_value']:.12g} at {row['station_m']:.12g} m")
                from member_report_overview import OverviewScrollArea
                member_report = window._member_report
                scroll = member_report.findChild(OverviewScrollArea)
                assessment = next(group for group in scroll.findChildren(QGroupBox) if group.title() == "Academic assessment")
                flexure = next(button for button in assessment.findChildren(QToolButton)
                               if "local z-axis" in button.text())
                assert flexure.text().startswith("Show")
                flexure.click()
                assert flexure.isChecked() and flexure.text().startswith("Hide")
                app.processEvents()
                scroll.verticalScrollBar().setValue(flexure.mapTo(scroll.widget(), QPoint()).y() - 75)
                app.processEvents()
                assert member_report.grab().save(str(out / "Group4B-Assessment.png"))
                member_report.close()
                benchmark = BenchmarkDialog(window)
                assert len(benchmark.rows) == 404
                benchmark.show()
                benchmark.run.click()
                for _ in range(240):
                    if benchmark.output is None:
                        break
                    QTest.qWait(100)
                assert benchmark.output is None and benchmark.expanded_total == 548
                assert benchmark.walkthrough.isEnabled()
                QTimer.singleShot(0, lambda: QApplication.activeModalWidget().accept())
                benchmark.walkthrough.click()
                benchmark.close()
                for action in (show_numerical_method, show_analysis_summary):
                    QTimer.singleShot(0, lambda: QApplication.activeModalWidget().accept())
                    action(window)
                quantity = QuantityDialog(window)
                assert len(quantity.visible) == 2008
                quantity.close()
                drawing = DrawingDialog(window)
                drawing.close()
                assert ROOT / "model_data" == core.DATA_DIR
                assert all((ROOT / path).exists() for path in HELP_DOCUMENTS.values())
                with patch.object(QDesktopServices, "openUrl", return_value=True) as opened:
                    open_help_document(window, "Illustrated User Manual")
                    assert Path(opened.call_args.args[0].toLocalFile()).is_file()
                print("OpenGL and fallback; method, benchmark walkthrough, summary, take-off, drawings and offline Help", flush=True)
                if os.environ.get("FORTH_4B_REPORT"):
                    from calculation_package import COMPANIONS, ReportOptions, write_comprehensive_report
                    from detail_dialogs import MemberDialog
                    from phase10_5_native_probe import pdf_pages
                    smoke = os.environ.get("FORTH_4B_REPORT") == "smoke"
                    options = ReportOptions(scope="Basic cases")
                    if smoke:
                        options = ReportOptions(sections=("Validation and benchmarks", "Structural drawings"),
                                                scope="Basic cases")
                    else:
                        for member in ("M1", "M1434"):
                            dialog = MemberDialog(window, member)
                            dialog.include.setChecked(True)
                            dialog.reload_guard.stop()
                            dialog.close()
                    target = out / "Group4B-Report"
                    target.mkdir(exist_ok=False)
                    pdf = target / "Academic-Calculation-Report.pdf"
                    write_comprehensive_report(window, pdf, options)
                    saved = {file: (target / file).read_bytes() for file in COMPANIONS}
                    try:
                        write_comprehensive_report(window, pdf, options)
                    except FileExistsError:
                        assert all((target / file).read_bytes() == data for file, data in saved.items())
                    else:
                        raise AssertionError("The report must protect existing destinations")
                    pages = pdf_pages(pdf)
                    assert (len(pages) >= 8 if smoke else len(pages) == 54)
                    assert "Professor: Mark Airol B. Escranda" in " ".join(pages[0].split())
                    assert str(core.DATA_DIR) in pages[0]
                    predecessor = prior.ROOT / "verification/phase12_5/Group4A-Report"
                    for file in COMPANIONS:
                        published = (target / file).read_bytes()
                        reference = (predecessor / file).read_bytes()
                        assert published.replace(b"\r\n", b"\n") == reference.replace(b"\r\n", b"\n")
                    print(f"{len(pages)}-page report with confirmed professor; three canonical CSV matches and protected re-export", flush=True)
            start = perf_counter()
            assert window.close()
        except Exception as error:
            errors.append(error)
            app.exit(1)

    with patch("bridge_app.QSettings", return_value=settings), patch(
        "structural_workspace.QSettings", return_value=settings
    ), patch("detail_dialogs.QSettings", return_value=settings):
        window = prior.gui.SolverApp()
        QTimer.singleShot(0, verify)
        code = app.exec()
    if errors:
        raise errors[0]
    assert not window.isVisible()
    print(f"pid={os.getpid()} state={mode} exit={code} close_elapsed={perf_counter()-start:.4f}s", flush=True)
    return code


if __name__ == "__main__":
    with TemporaryDirectory() as temporary:
        raise SystemExit(run(sys.argv[1], Path(temporary)))
