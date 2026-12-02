"""Interaction regression checks for the modeless member report."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PyQt6.QtCore import QPoint, QSettings, Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication

import detail_dialogs
from bridge_app import SolverApp


class MemberCloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_matplotlib_double_click_targets_member_and_empty_space_fits(self):
        with TemporaryDirectory() as folder:
            settings = QSettings(str(Path(folder) / "test.ini"), QSettings.Format.IniFormat)
            with patch("bridge_app.QSettings", return_value=settings), \
                 patch("structural_workspace.QSettings", return_value=settings), \
                 patch("detail_dialogs.QSettings", return_value=settings):
                window = SolverApp()
                try:
                    window.tabs.setCurrentWidget(window.tab_model)
                    self.app.processEvents()
                    canvas = window.model_canvas
                    canvas.draw()
                    ratio = canvas.device_pixel_ratio
                    targets = {}
                    for (kind, member), (x, y) in zip(window._model_hit_items, window._model_hit_positions):
                        if kind != "member" or member in targets:
                            continue
                        point = QPoint(round(x / ratio), round(canvas.height() - y / ratio))
                        fx, fy = point.x() * ratio, (canvas.height() - point.y()) * ratio
                        if window._pick_model_entity(fx, fy) == member:
                            targets[member] = point
                        if len(targets) == 2:
                            break
                    self.assertEqual(len(targets), 2)
                    for ordinal, (member, point) in enumerate(targets.items()):
                        with patch.object(canvas, "on_reset") as fit:
                            QTest.mouseClick(canvas, Qt.MouseButton.LeftButton, pos=point)
                            self.assertEqual(window._selected, member)
                            QTest.mouseDClick(canvas, Qt.MouseButton.LeftButton, pos=point)
                            fit.assert_not_called()
                        report = window._member_report
                        self.assertEqual(report.member.currentText(), member)
                        self.assertEqual(report.member.currentIndex(), report.member.findText(member))
                        self.assertEqual(report.tabs.tabText(0), "Overview")
                        self.assertEqual(window._selected, member)
                        if ordinal == 0:
                            first = report
                            first.member.setCurrentIndex(0)
                            first.refresh()
                            self.assertFalse(report.previous.isEnabled())
                            report.include.setChecked(True)
                            report.close()
                    self.assertIs(first, report)
                    report.close()
                    with patch.object(canvas, "on_reset") as fit:
                        QTest.mouseDClick(canvas, Qt.MouseButton.LeftButton, pos=QPoint(2, 2))
                        fit.assert_called_once()
                    self.assertFalse(report.isVisible())
                    self.assertFalse(report.export_button.isEnabled())
                finally:
                    window.close()

    def test_plot_callouts_fit_the_canvas_at_every_column_count(self):
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        from matplotlib.figure import Figure
        from detail_exports import plot_results
        from member_reporting import COMPONENTS
        detail = {
            "geometry": {"length_m": 10.0, "node_i": 1, "node_j": 4},
            "stations": [
                {"station_m": 0.0, "side": "", **dict.fromkeys(COMPONENTS, -12.5)},
                {"station_m": 10.0, "side": "left", **dict.fromkeys(COMPONENTS, 5.25)},
            ],
        }
        for columns, width in ((1, 480), (2, 670), (3, 900)):
            row_count = (len(COMPONENTS) + columns - 1) // columns
            figure = Figure(figsize=(width / 100, row_count * 1.52))
            canvas = FigureCanvasAgg(figure)
            plot_results(figure, detail, columns=columns, callouts=True)
            canvas.draw()
            self.assertEqual(len(figure.axes), len(COMPONENTS))
            for axes in figure.axes:
                label = axes.xaxis.label
                self.assertIn("left", label.get_text())
                self.assertGreaterEqual(label.get_window_extent().y0, 0)

    def test_saved_report_selection_prunes_deleted_members_and_isolates_projects(self):
        with TemporaryDirectory() as folder:
            settings = QSettings(str(Path(folder) / "test.ini"), QSettings.Format.IniFormat)
            project = Path(folder) / "A"
            key = detail_dialogs.report_selection_key(project)
            settings.setValue(key, ["M2", "M8"])
            self.assertEqual(detail_dialogs.included_report_members(project, {"M8"}, settings=settings), ("M8",))
            self.assertEqual(settings.value(key), ["M8"])
            self.assertEqual(detail_dialogs.included_report_members(Path(folder) / "B", {"M8"}, settings=settings), ())
