"""Closeout regressions for previously uncovered Phase 0.5 paths."""
import unittest

import numpy as np

import bridge_core


class TestPhase05Closeout(unittest.TestCase):
    def test_workflow_forwards_all_six_editable_inputs(self):
        model, _, _, _, _ = bridge_core.run_rev3_workflow(
            run_analysis=False, deck_dead_kNm=8.0, railway_live_kNm=4.5,
            point_total_kN=30.0, cf_wind=1.5, cs=0.2, self_weight_factor=-0.5,
        )
        cases = {case.id: case for case in model.load_cases}
        self.assertEqual(cases[1].self_weight.factor, -0.5)
        self.assertEqual({load.magnitude for load in cases[2].distributed_loads}, {8.0})
        self.assertEqual({load.magnitude for load in cases[3].distributed_loads}, {4.5})
        self.assertAlmostEqual(sum(load.magnitude for load in cases[4].point_loads), 30.0)
        self.assertAlmostEqual(sum(load.fz for load in cases[6].nodal_loads),
                               bridge_core.wind_z_total_kN(1.5))
        self.assertAlmostEqual(sum(load.fx for load in cases[7].nodal_loads),
                               0.2 * bridge_core.seismic_weight_kN(deck_dead_load_kN_per_m=8.0))

    def test_opengl_projection_accepts_tuple_and_qrect(self):
        from types import SimpleNamespace
        from PyQt6.QtCore import QRect
        from bridge_app import GLBridgeView

        if GLBridgeView is None:
            self.skipTest("Optional OpenGL renderer dependencies are unavailable")
        viewport = (0, 0, 800, 600)
        view = SimpleNamespace(
            opts={"distance": 50.0, "fov": 35.0},
            _bounds_diagonal=120.0,
            getViewport=lambda: viewport,
        )
        project = GLBridgeView.projectionMatrix
        matrix = project(view, viewport=viewport)
        np.testing.assert_array_equal(matrix.data(), project(view, viewport=QRect(*viewport)).data())
        np.testing.assert_array_equal(matrix.data(), project(view).data())
        self.assertAlmostEqual(matrix.data()[5] / matrix.data()[0], 800 / 600, places=6)
