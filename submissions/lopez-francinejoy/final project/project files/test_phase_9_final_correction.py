"""Focused checks for continuous report scrolling and sampled translations."""
import unittest
from unittest.mock import patch

from matplotlib.figure import Figure
import numpy as np
from PyQt6.QtCore import QPoint, QPointF, Qt
from PyQt6.QtGui import QWheelEvent
from PyQt6.QtWidgets import QApplication, QVBoxLayout, QWidget

from bridge_results import station_forces_for_member, stationwise_force_envelope
from detail_exports import envelope_description, envelope_rows, plot_results
from member_report_overview import MemberPlots, OverviewScrollArea
from member_reporting import COMPONENTS, MEMBER_FORCE_COMPONENTS, member_envelope


class FinalCorrectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    @staticmethod
    def detail():
        return {
            "geometry": {"length_m": 4., "node_i": 1, "node_j": 2},
            "stations": [
                {"station_m": float(x), "side": "", **dict.fromkeys(COMPONENTS, x)}
                for x in (0., 4.)
            ],
        }

    def test_canvas_wheel_uses_one_parent_scroll_with_both_delta_types(self):
        scroll = OverviewScrollArea()
        self.addCleanup(scroll.close)
        scroll.resize(650, 350)
        scroll.setWidgetResizable(True)
        body = QWidget()
        contents = QVBoxLayout(body)
        canvas = MemberPlots(self.detail(), ())
        contents.addWidget(canvas)
        contents.addWidget(QWidget(minimumHeight=500))
        scroll.setWidget(body)
        scroll.route_wheel(canvas)
        scroll.show()
        self.app.processEvents()
        bar = scroll.verticalScrollBar()

        def wheel(target, angle=0, pixel=0):
            point = QPoint(20, 30)
            event = QWheelEvent(QPointF(point), QPointF(target.mapToGlobal(point)),
                                QPoint(0, pixel), QPoint(0, angle),
                                Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier,
                                Qt.ScrollPhase.ScrollUpdate, False)
            self.app.sendEvent(target, event)

        bar.setValue(100)
        wheel(scroll.viewport(), angle=-120)
        native_step = bar.value() - 100
        self.assertGreater(native_step, 0)
        bar.setValue(100)
        wheel(canvas, angle=-120)
        self.assertEqual(bar.value(), 100 + native_step)
        wheel(canvas, pixel=-2)
        wheel(canvas, pixel=-5)
        self.assertEqual(bar.value(), 107 + native_step)
        wheel(canvas, pixel=7)
        self.assertEqual(bar.value(), 100 + native_step)
        wheel(canvas, angle=120)
        self.assertEqual(bar.value(), 100)

    def test_sampled_bounds_use_shared_intermediate_stations_and_keep_force_records(self):
        cases = [("case", 1), ("combination", 1), ("case", 3)]
        profiles = {}
        for identity, shift, extra in zip(cases, (1, -2, 3), (0.7, 1.1, 1.7)):
            forces = ("M1", np.arange(12.) * shift, 4., np.zeros(3),
                      [(extra, np.array([0., shift, 0.]))])
            result = station_forces_for_member(*forces, critical=True, exact_sides=True)
            x = result["stations_m"]
            dy = shift * (x - 2) / 1000
            dz = (x * x - shift * x + shift) / 1000
            profiles[identity] = {"stations": x, "length": 4., "force_inputs": forces,
                                  "local_translation_m": np.column_stack((x * 0, dy, dz))}
        with patch("member_reporting.recover", side_effect=lambda w, m, identity: ({}, profiles[identity])):
            records = member_envelope(None, "M1", cases, include_translations=True)
        saved_forces = stationwise_force_envelope({key: p["force_inputs"] for key,p in profiles.items()})
        actual_forces = {station: {key: group[key] for key in MEMBER_FORCE_COMPONENTS} for station, group in
                         records.items() if MEMBER_FORCE_COMPONENTS[0] in group}
        self.assertEqual(actual_forces, saved_forces)
        rows = [r for r in envelope_rows(records) if r["component"] in ("Dy_mm", "Dz_mm")]
        self.assertEqual(len(rows), 42)
        for row in rows:
            x = row["station_m"]
            shift_value = lambda shift: (shift * (x - 2) if row["component"] == "Dy_mm"
                                         else x * x - shift * x + shift)
            expected = [(shift_value(shift), identity) for identity, shift in zip(cases, (1, -2, 3))]
            for label, choose in (("min", min), ("max", max)):
                value, identity = choose(sorted(expected, key=lambda pair: pair[1]), key=lambda pair: pair[0])
                self.assertAlmostEqual(row[label], value, places=12)
                self.assertEqual((row[label+"_scenario_type"], row[label+"_scenario_id"]), identity)
            self.assertEqual(row["side"], "")

    def test_force_only_fallback_has_six_real_panels_and_displays_availability(self):
        inputs = ("M1", np.zeros(12), 4., np.zeros(3), [])
        rows = envelope_rows(stationwise_force_envelope({("case", 1): inputs}))
        plot = Figure()
        plot_results(plot, self.detail(), rows, callouts=True)
        self.assertEqual(len(plot.axes), 6)
        self.assertIn("Dy (mm) and Dz (mm)", envelope_description(rows))
