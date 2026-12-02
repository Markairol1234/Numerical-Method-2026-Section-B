"""Check Phase 12.5 identity and publish a reference report with private Qt settings."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from unittest.mock import patch

import phase10_native_probe as native
from phase10_5_native_probe import pdf_pages
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication, QMenu, QTextBrowser, QDialogButtonBox

from academic_help import HELP_DOCUMENTS, QDesktopServices
from academic_identity import academic_identity, credit_lines
from calculation_package import COMPANIONS, ReportOptions, write_comprehensive_report
from detail_dialogs import MemberDialog

ROOT = native.ROOT


def check_help(window, output):
    commands = window.findChild(QMenu, "WorkspaceCommandsMenu")
    help_menu = next(action.menu() for action in commands.actions() if action.text() == "Help")
    actions = {action.text(): action for action in help_menu.actions()}
    visited = []
    with patch.object(QDesktopServices, "openUrl", side_effect=lambda url: visited.append(url.toLocalFile()) or True):
        for name in HELP_DOCUMENTS:
            actions[name].trigger()
        assert [Path(path) for path in visited] == [ROOT / path for path in HELP_DOCUMENTS.values()]
    assert actions["Controls and Shortcuts"] is window._workspace_actions["Controls and Shortcuts"]
    captured = []

    def about():
        dialog = QApplication.activeModalWidget()
        try:
            details = dialog.findChild(QTextBrowser).toPlainText()
            assert all(line in details for line in credit_lines(academic_identity()))
            assert all(value in details for value in ("26673c0", "OpenGL", "Matplotlib", "PyQt6 6.10.2"))
            assert dialog.grab().save(str(output / "About.png"))
            buttons = dialog.findChild(QDialogButtonBox)
            manual = next(button for button in buttons.buttons() if button.text() == "User Manual")
            with patch.object(QDesktopServices, "openUrl", return_value=True) as opened:
                manual.click()
                assert Path(opened.call_args.args[0].toLocalFile()) == ROOT / HELP_DOCUMENTS["Illustrated User Manual"]
            captured.append(True)
        finally:
            dialog.reject()

    QTimer.singleShot(75, about)
    actions["About"].trigger()
    assert captured == [True]
    print("Windows Commands > Help: 5 packaged paths, shared shortcuts, About contents and manual button.")


def check_report(output, pages):
    reference = ROOT / "verification/phase10_5_report_samples"
    legacy = pdf_pages(reference / "Academic-Calculation-Report.pdf")
    appendix = pdf_pages(ROOT / "verification/phase10_5_label_correction/Calculation-Drawing-Appendix.pdf")
    assert len(pages) == len(legacy) == 52
    assert pages[1:51] == legacy[1:51]
    section = ("M333", "M1922", "M1873", "M1487", "M1874", "M1921", "37.920 m", "X = 692.600 m")
    assert all(value in pages[-1] and value in appendix[-1] for value in section)
    for name in COMPANIONS:
        assert (output / name).read_bytes() == (reference / name).read_bytes(), name
    print("Report text p.2-51 matches accepted sample exactly. S-05 callouts, station and span match DWG-005 appendix.")
    print("All 3 companion CSVs byte-identical to the accepted sample.")


def workflow(window, _temporary):
    output = Path(os.environ["FORTH_BRIDGE_IDENTITY_PROBE_OUTPUT"]).resolve()
    output.mkdir(parents=True, exist_ok=False)
    window.showMaximized()
    app = QApplication.instance()
    app.processEvents()
    print(f"Qt window scale {window.devicePixelRatioF():g}", flush=True)
    fingerprint = native.core.fingerprint(native.core.DATA_DIR)
    check_help(window, output)
    window.run_analysis()
    assert window._analysis_state() == "current"
    revision = window._result_provenance()["analysis_revision"]
    assert (len(window.results_by_case), sum(key[0] == "combination" for key in window._result_scenarios())) == (9, 26)
    for member in ("M1", "M1434"):
        dialog = MemberDialog(window, member)
        dialog.include.setChecked(True)
        dialog.reload_guard.stop()
        dialog.close()
    report = output / "Academic-Calculation-Report.pdf"
    started = perf_counter()
    write_comprehensive_report(window, report, ReportOptions(scope="Basic cases"))
    pages = pdf_pages(report)
    cover = " ".join(pages[0].split())
    assert all(line in cover for line in credit_lines(academic_identity()))
    assert "Executive summary" in pages[1]
    check_report(output, pages)
    assert native.core.fingerprint(native.core.DATA_DIR) == fingerprint
    assert window._analysis_state() == "current"
    assert window._result_provenance()["analysis_revision"] == revision
    print(f"Reference solve: 9 cases, 26 combinations. Report: {len(pages)} pages and 3 CSVs in {perf_counter()-started:.2f}s.")
    print(f"Database fingerprint and current analysis revision preserved: {revision}")
    for filename in (
        "documentation/poster/Forth_Bridge_A1_Poster.pdf",
        "documentation/user_manual/Forth_Bridge_User_Manual.pdf",
        "documentation/validation/Forth_Bridge_Validation_Report.pdf",
    ):
        cover = " ".join(pdf_pages(ROOT / filename)[0].split())
        assert all(line in cover for line in credit_lines(academic_identity())), filename
        print("All academic credit lines found on cover:", filename)


if __name__ == "__main__":
    native.workflow = workflow
    with TemporaryDirectory() as temporary:
        native.run(Path(temporary))
