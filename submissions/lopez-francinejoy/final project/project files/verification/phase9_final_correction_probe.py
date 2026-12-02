"""Controlled Windows replay through the production application entry point."""
import csv
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PyQt6.QtCore import QPoint, QPointF, QSettings, Qt, QTimer
from PyQt6.QtGui import QWheelEvent
from PyQt6.QtPdf import QPdfDocument
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QFileDialog, QGroupBox, QLabel, QPlainTextEdit, QStyle, QStyleOptionSlider, QToolButton

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bridge_app
import member_reporting
from bridge_results import stationwise_force_envelope
from detail_exports import envelope_rows
from member_report_overview import MemberPlots

LEFT = Qt.MouseButton.LeftButton


def wheel(widget, position, *, angle=0, pixel=0):
    event = QWheelEvent(QPointF(position), QPointF(widget.mapToGlobal(position)),
                        QPoint(0, pixel), QPoint(0, angle), Qt.MouseButton.NoButton,
                        Qt.KeyboardModifier.NoModifier, Qt.ScrollPhase.ScrollUpdate, False)
    QApplication.sendEvent(widget, event)


def open_member(window, member):
    window.tabs.setCurrentWidget(window.tab_model)
    gl = window._renderer_widgets["OpenGL"]
    window._focus_renderer_on(member)
    QTest.qWait(170)
    index = gl._member_ids.index(member)
    for fraction in (.5, .4, .6, .3, .7, .2, .8):
        a, b = gl._member_points[index]
        pixels, _, _ = gl._project_points([(1-fraction)*a+fraction*b])
        pos = QPoint(*(round(value) for value in pixels[0]))
        if gl.rect().contains(pos) and gl.pick_entity(QPointF(pos)) == member:
            QTest.mouseDClick(gl, LEFT, pos=pos)
            report = window._member_report
            assert report.member.currentText() == member and report.detail
            return report
    raise AssertionError(f"No unambiguous rendered position for {member}")


def replay(window, folder, baseline):
    window.showMaximized()
    QTest.qWait(150)
    window.run_analysis()
    report = open_member(window, "M1658")
    assert "SELF-WEIGHT" in report.scenario.currentText()
    dpr = report.devicePixelRatioF()
    scroll = report.tabs.widget(0)
    bar = scroll.verticalScrollBar()
    canvas = scroll.findChild(MemberPlots)
    QTest.qWait(180)
    y = canvas.mapTo(scroll.widget(), QPoint()).y()
    bar.setValue(y)
    pos = QPoint(canvas.width()//3, 90)
    before = bar.value()
    wheel(canvas, pos, angle=-120)
    after_angle = bar.value()
    wheel(canvas, pos, pixel=-7)
    after_pixel = bar.value()
    print(f"M1658 C1 DPR {dpr:g}, canvas wheel positions {before}, {after_angle}, {after_pixel}", flush=True)
    if baseline:
        assert before == after_angle == after_pixel
        report.close()
        return

    assert after_angle > before and after_pixel - after_angle == 7
    wheel(canvas, pos, pixel=7)
    assert bar.value() == after_angle
    wheel(canvas, pos, angle=120)
    assert bar.value() == before
    capture_dir = ROOT / "verification/phase9_final_correction_captures"
    capture_dir.mkdir(exist_ok=True)
    scale = round(dpr * 100)
    for width, height in [(995, 725), (650, 500)]:
        report.resize(width, height)
        QTest.qWait(175)
        bar.setValue(canvas.mapTo(scroll.widget(), QPoint()).y() + 30)
        start = bar.value()
        for delta in (-1, -2, -3, -4):
            wheel(canvas, QPoint(3, 1), pixel=delta)
        assert bar.value() == start + 10
        wheel(report.heading, report.heading.rect().center(), pixel=5)
        assert bar.value() == start + 5
        QTest.keyClick(scroll, Qt.Key.Key_PageDown)
        assert bar.value() > start
    assert report.grab().save(str(capture_dir / f"{scale}-M1658-overview-scroll.png"))
    option = QStyleOptionSlider()
    bar.initStyleOption(option)
    thumb = bar.style().subControlRect(QStyle.ComplexControl.CC_ScrollBar, option,
                                       QStyle.SubControl.SC_ScrollBarSlider, bar).center()
    previous = bar.value()
    QTest.mousePress(bar, LEFT, pos=thumb)
    QTest.mouseMove(bar, thumb + QPoint(0, 15))
    QTest.mouseRelease(bar, LEFT, pos=thumb + QPoint(0, 15))
    assert bar.value() > previous
    for title in ("Geometry and local axes", "Signed extrema", "Applied loads and local end actions",
                  "Academic assessment"):
        box = next(box for box in scroll.findChildren(QGroupBox) if box.title() == title)
        label = next(label for label in box.findChildren(QLabel) if label.isVisible())
        bar.setValue(min(box.mapTo(scroll.widget(), QPoint()).y(), bar.maximum()-20))
        # Labels use the standard Qt viewport path when the wheel bubbles.
        before = bar.value()
        wheel(scroll.viewport(), label.mapTo(scroll.viewport(), label.rect().center()), pixel=-5)
        assert bar.value() == before + 5
    tech = next(button for button in scroll.findChildren(QToolButton) if button.text()=="Technical details")
    tech.setChecked(True)
    field = scroll.findChild(QPlainTextEdit)
    bar.setValue(bar.maximum()-15)
    before = bar.value()
    wheel(field.viewport(), field.viewport().rect().center(), pixel=-3)
    assert bar.value() == before + 3
    gl = window._renderer_widgets["OpenGL"]
    zoom = gl.opts["distance"]
    wheel(gl, gl.rect().center(), angle=120)
    assert gl.opts["distance"] != zoom
    print("Header, canvas margins, ordinary sections, technical details, scrollbar drag, PageDown and viewport zoom passed.")
    report.tabs.setCurrentIndex(1)
    assert report.tabs.currentWidget().model().rowCount() > 0
    report.tabs.setCurrentIndex(2)
    assert report.tabs.currentWidget().model().rowCount() > 0
    assert window._member_report is report
    report.close()

    report = open_member(window, "M1")
    report.scope.setCurrentText("Basic cases")
    get_rows = lambda names: [row for row in report.envelope if row["component"] in names]
    translations = get_rows(("Dy_mm", "Dz_mm"))
    assert translations and report is window._member_report
    identities = [("case", c) for c in range(1, 10)]
    scenarios = [member_reporting.recover(window, "M1", identity)[1] for identity in identities]
    prior_forces = envelope_rows(stationwise_force_envelope(
        {identity: profile["force_inputs"] for identity, profile in zip(identities, scenarios)}))
    assert get_rows(member_reporting.MEMBER_FORCE_COMPONENTS) == prior_forces
    print(f"Exact agreement with all {len(prior_forces)} existing force-envelope rows.")
    for row in translations:
        column = 1 if row["component"] == "Dy_mm" else 2
        station = row["station_m"]
        values = [float(next(value for x, value in zip(p["stations"], p["local_translation_m"][:, column])
                             if x == station) * 1000) for p in scenarios]
        assert row["min"] == min(values) and row["max"] == max(values)
        assert row["min_scenario_id"] == identities[values.index(min(values))][1]
        assert row["max_scenario_id"] == identities[values.index(max(values))][1]
    print(f"Independently checked {len(translations)} M1 local-translation rows and both case governors against nine executed cases.")
    scroll = report.tabs.widget(0)
    canvas = scroll.findChild(MemberPlots)
    QTest.qWait(180)
    scroll.verticalScrollBar().setValue(canvas.mapTo(scroll.widget(), QPoint()).y())
    assert report.grab().save(str(capture_dir / f"{scale}-M1-Basic-cases.png"))
    assert canvas.grab().save(str(capture_dir / f"{scale}-M1-envelope-bands.png"))
    if scale == 125:
        for label, filename in (("Individual PDF", "Member-M1-Final-Correction.pdf"),
                                ("Envelope CSV", "force.csv"), ("Translation Envelope CSV", "translation.csv")):
            target = folder / filename
            report.export_kind.setCurrentText(label)
            assert report.export_kind.currentText() == label
            with patch.object(QFileDialog, "getSaveFileName", return_value=(str(target), "")):
                report.export()
            if label == "Individual PDF":
                import shutil
                pdf = QPdfDocument(None)
                assert pdf.load(str(target)) == QPdfDocument.Error.None_
                pages = [pdf.getAllText(i).text() for i in range(pdf.pageCount())]
                assert any("Basic cases" in page and "Dy (mm)" in page and "Dz (mm)" in page for page in pages)
                assert "Local translation envelope unavailable" not in "".join(pages)
                pdf.close()
                shutil.copyfile(target, ROOT / "verification/phase9_report_samples" / filename)
                print(f"Generated {len(pages)} PDF pages.")
            else:
                with target.open(encoding="utf-8-sig") as stream:
                    exported = list(csv.DictReader(stream))
                expected = translations if label.startswith("Translation") else get_rows(member_reporting.MEMBER_FORCE_COMPONENTS)
                assert len(exported) == len(expected)
                assert all(float(actual["min"]) == row["min"] and float(actual["max"]) == row["max"]
                           for actual, row in zip(exported, expected))
                print(f"{label}: {len(exported)} full-precision rows.")
    temperature = window.param_temperature.value()
    window.param_temperature.setValue(temperature+1)
    report.guard()
    assert not report.export_button.isEnabled()
    window.param_temperature.setValue(temperature)
    report.close()
    print("Report reuse, detailed tabs, stale-result protection and native scale passed.", flush=True)


def run(folder, baseline):
    def create_window():
        window = original()
        def inspect():
            code = 0
            try:
                replay(window, folder, baseline)
            except Exception:
                import traceback
                traceback.print_exc()
                code = 1
            finally:
                window.close()
                QApplication.instance().exit(code)
        QTimer.singleShot(0, inspect)
        return window
    original = bridge_app.SolverApp
    settings = QSettings(str(folder / "prefs.ini"), QSettings.Format.IniFormat)
    with patch("bridge_app.SolverApp", create_window), patch("bridge_app.QSettings", return_value=settings), patch("structural_workspace.QSettings", return_value=settings), patch("detail_dialogs.QSettings", return_value=settings):
        bridge_app.main()


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        run(Path(folder), "--baseline" in sys.argv)
