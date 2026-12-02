"""Exercise native picking and the member report with disposable preferences."""
from dataclasses import replace
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PyQt6.QtCore import QPoint, QPointF, QSettings, Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QFileDialog, QGroupBox, QToolButton
from PyQt6.QtPdf import QPdfDocument

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from bridge_app import SolverApp
from member_report_overview import MemberPlots

LEFT = Qt.MouseButton.LeftButton


def run(folder):
    app = QApplication([])
    app.setStyle("Fusion")
    settings = QSettings(str(folder / "prefs.ini"), QSettings.Format.IniFormat)
    with patch("bridge_app.QSettings", return_value=settings), patch("structural_workspace.QSettings", return_value=settings), patch("detail_dialogs.QSettings", return_value=settings):
        window = SolverApp()
        try:
            window.showMaximized()
            window.tabs.setCurrentWidget(window.tab_model)
            QTest.qWait(175)
            gl = window._renderer_widgets["OpenGL"]
            assert gl.isValid()
            pixels, _, _ = gl._project_points(gl._member_points.mean(axis=1))
            picks = {}
            for x, y in pixels:
                point = QPoint(round(x), round(y))
                if not gl.rect().contains(point):
                    continue
                member = gl.pick_entity(QPointF(point))
                if isinstance(member, str):
                    picks[member] = point
                if len(picks) == 2:
                    break
            assert len(picks) == 2
            scale = round(gl.devicePixelRatioF() * 100)
            capture_dir = ROOT / "verification/phase9_closeout_captures"
            capture_dir.mkdir(exist_ok=True)

            def capture(name):
                QTest.qWait(175)
                assert report.grab().save(str(capture_dir / f"{scale}-{name}.png"))

            for member, point in picks.items():
                QTest.mouseClick(gl, LEFT, pos=point)
                assert window._selected == member
                distance = gl.opts["distance"]
                with patch.object(gl, "fit_all", wraps=gl.fit_all) as fit:
                    QTest.mouseDClick(gl, LEFT, pos=point)
                    fit.assert_not_called()
                report = window._member_report
                assert report.isVisible() and report.member.currentText() == member
                assert report.member.currentIndex() == report.member.findText(member)
                assert window._selected == gl._selected_id == member and gl.opts["distance"] == distance
                assert member in window.detail.toPlainText()
                report.close()
            empty = next(QPoint(x,y) for x,y in ((2,2),(gl.width()-2,2),(2,gl.height()-2))
                         if gl.pick_entity(QPointF(x,y)) is None)
            with patch.object(gl, "fit_all", wraps=gl.fit_all) as fit:
                QTest.mouseDClick(gl, LEFT, pos=empty)
                fit.assert_called_once()
            assert not report.isVisible()
            drag_start = QPoint(gl.width()//2,gl.height()//2)
            before_angle = gl.opts["azimuth"]
            QTest.mousePress(gl, LEFT, pos=drag_start)
            QTest.mouseMove(gl, drag_start + QPoint(22,14))
            QTest.mouseRelease(gl, LEFT, pos=drag_start+QPoint(22,14))
            assert gl.opts["azimuth"] != before_angle and not report.isVisible()
            print(f"DPR {scale/100:g}: OpenGL picks {list(picks)}, modeless reuse, empty-space fit and drag passed.", flush=True)

            window.run_analysis()
            window.tabs.setCurrentWidget(window.tab_model)
            window._apply_results_view_settings(replace(window.results_view_settings, diagram="Axial"))
            window._apply_model_view_settings(replace(window.model_view_settings, renderer="Matplotlib"))
            canvas = window.model_canvas
            canvas.draw()
            ratio = canvas.device_pixel_ratio
            for (kind, member), (x, y) in zip(window._model_hit_items, window._model_hit_positions):
                if kind != "member":
                    continue
                point = QPoint(round(x/ratio), round(canvas.height()-y/ratio))
                if canvas.rect().contains(point) and window._pick_model_entity(point.x()*ratio,(canvas.height()-point.y())*ratio)==member:
                    break
            assert window._display_force_diagram_segments
            QTest.mouseDClick(canvas, LEFT, pos=point)
            assert window._member_report is report and report.detail["metadata"]["member"]==member, report.status.text()
            assert report.member.currentIndex() == report.member.findText(member)
            assert report.tabs.currentIndex()==0 and report.tabs.tabText(0)=="Overview"
            capture("Overview")
            response_tab = next(i for i in range(report.tabs.count()) if report.tabs.tabText(i) == "Response")
            report.tabs.setCurrentIndex(response_tab)
            plot = report.tabs.widget(response_tab).findChild(MemberPlots)
            assert len(plot.figure.axes)==8
            overview = report.tabs.widget(response_tab)
            overview.verticalScrollBar().setValue(plot.mapTo(overview.widget(), QPoint()).y())
            capture("Diagrams")
            if scale == 200:
                assert plot.grab().save(str(capture_dir / "200-Eight-plots.png"))
            for toggle in report.findChildren(QToolButton):
                if toggle.text()=="Expand all":
                    toggle.setChecked(True)
                    overview.verticalScrollBar().setValue(toggle.mapTo(overview.widget(), QPoint()).y()-35)
            if scale == 125:
                capture("Assessment")
                loads = next(box for box in overview.findChildren(QGroupBox) if box.title().startswith("Applied loads"))
                overview.verticalScrollBar().setValue(loads.mapTo(overview.widget(), QPoint()).y()-70)
                capture("Loads-and-extrema")
                report.scope.setCurrentText("Basic cases")
                assert report.envelope
                report.tabs.setCurrentIndex(response_tab)
                plot = report.tabs.widget(response_tab).findChild(MemberPlots)
                envelope_overview = report.tabs.widget(response_tab)
                QTest.qWait(130)
                envelope_overview.verticalScrollBar().setValue(plot.mapTo(envelope_overview.widget(), QPoint()).y())
                capture("Envelope")
                report.tabs.setCurrentIndex(next(i for i in range(report.tabs.count())
                                                 if report.tabs.tabText(i) == "Stations"))
                capture("Stations")
                for kind, name in (("Individual PDF", "Member-closeout.pdf"),
                                   ("Station CSV", "stations.csv"), ("Extrema CSV", "extrema.csv"),
                                   ("Envelope CSV", "envelope.csv")):
                    target = folder / name
                    report.export_kind.setCurrentText(kind)
                    with patch.object(QFileDialog, "getSaveFileName", return_value=(str(target), "")):
                        report.export()
                    assert target.stat().st_size > 100
                    if target.suffix == ".pdf":
                        import shutil
                        pdf = QPdfDocument(None)
                        assert pdf.load(str(target)) == QPdfDocument.Error.None_
                        contents = " ".join(pdf.getAllText(page).text() for page in range(pdf.pageCount()))
                        assert "BRIDGE SELF-WEIGHT" in contents and "Governing force envelopes" in contents
                        shutil.copyfile(target, capture_dir.parent / "phase9_report_samples" / name)
                    else:
                        import csv
                        with target.open(encoding="utf-8-sig") as stream:
                            exported = list(csv.DictReader(stream))
                        if kind == "Station CSV":
                            assert float(exported[-1]["Dy_mm"]) == report.detail["stations"][-1]["Dy_mm"]
                        elif kind == "Extrema CSV":
                            assert float(exported[-1]["signed_value"]) == report.detail["extrema"][-1]["signed_value"]
                        else:
                            assert float(exported[-1]["min"]) == report.envelope[-1]["min"]
                print("PDF provenance, pages and three full-precision member CSV values verified.", flush=True)
            temperature = window.param_temperature.value()
            window.param_temperature.setValue(temperature+1)
            report.guard()
            assert report.detail is None and report.tabs.tabText(0)=="Overview"
            assert not report.export_button.isEnabled()
            window.param_temperature.setValue(temperature)
            print(f"DPR {scale/100:g}: Matplotlib Model with Results axial overlay opened {member}; eight plots, {plot.columns} columns, stale clearing passed.",flush=True)
            report.close()
        finally:
            window.close()


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        run(Path(folder))
