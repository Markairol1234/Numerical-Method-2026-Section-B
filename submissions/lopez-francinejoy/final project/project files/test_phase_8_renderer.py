"""Phase 8 shared graphics regressions independent of the native GL context."""
from dataclasses import replace
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

import numpy as np
from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import QApplication

from bridge_app import SolverApp, ViewSettings, draw_load_case, plt
from bridge_core import LoadCase, NodalLoad, NODES
from engineering_units import ENGLISH, METRIC


class Phase8RendererTests(TestCase):
    def test_load_redraw_passes_units_to_opengl(self):
        app = QApplication.instance() or QApplication([])
        with TemporaryDirectory() as folder:
            prefs = QSettings(folder + "/view.ini", QSettings.Format.IniFormat)
            prefs.setValue("model_view/renderer", "Matplotlib")
            with patch("bridge_app.QSettings", return_value=prefs), patch("structural_workspace.QSettings", return_value=prefs):
                window = SolverApp()
                try:
                    with patch.object(window, "_load_gl_view", Mock(), create=True), \
                            patch.object(window, "_active_renderer", "OpenGL"), \
                            patch.object(window, "_fall_back_to_matplotlib") as fallback:
                        for system in (METRIC, ENGLISH):
                            if window.unit_system == system:
                                window.redraw()
                            else:
                                window._set_unit_system(system)
                            self.assertEqual(window._load_gl_view.set_model.call_args.kwargs["unit_system"], system)
                        fallback.assert_not_called()
                finally:
                    window._skip_project_close_prompt = True
                    window.close()
                    app.processEvents()

    def test_signed_load_geometry_uses_existing_axis_mapping(self):
        from bridge_core import run_rev3_workflow

        model, *_ = run_rev3_workflow(run_analysis=False)
        for sign in (-1.0, 1.0):
            with self.subTest(sign=sign):
                case = LoadCase(id=90, name="Signed fixture", category="User")
                node = next(iter(NODES))
                case.nodal_loads.append(NodalLoad(node, 0, 0, sign * 20))
                graphics = {key: [] for key in ("arrows", "bands", "lines", "labels")}
                fig = draw_load_case(model, case, graphics=graphics)
                try:
                    self.assertEqual(len(graphics["arrows"]), 1)
                    start, tip, _ = graphics["arrows"][0]
                    x, y, z = NODES[node]
                    np.testing.assert_allclose(start, (x, z + sign * 0.35, y))
                    delta = np.subtract(tip, start)
                    self.assertGreater(sign * delta[1], 0.0)
                    np.testing.assert_array_equal(delta[[0, 2]], (0.0, 0.0))
                finally:
                    plt.close(fig)

    def test_legacy_renderer_resolution_and_creation_failure(self):
        app = QApplication.instance() or QApplication([])
        with TemporaryDirectory() as folder:
            prefs = QSettings(folder + "/view.ini", QSettings.Format.IniFormat)
            prefs.setValue("model_view/renderer", "PyVista")
            with patch("bridge_app.QSettings", return_value=prefs), patch("structural_workspace.QSettings", return_value=prefs):
                window = SolverApp()
                try:
                    self.assertEqual(window._active_renderer, "Matplotlib")
                    self.assertNotIn("PyVista", window._available_renderers())
                    with patch("bridge_app.GLBridgeView", side_effect=RuntimeError("fixture")):
                        window._apply_model_view_settings(replace(ViewSettings(), renderer="OpenGL"))
                    self.assertEqual(window._active_renderer, "Matplotlib")
                    self.assertIn("fixture", window.statusBar().currentMessage())
                    self.assertIs(window.load_view_stack.currentWidget(), window.load_scroll)
                    self.assertIs(window.model_view_stack.currentWidget(), window.model_scroll)
                finally:
                    window.close()
                    app.processEvents()

    def test_moment_marker_winding_is_signed_on_each_axis(self):
        from bridge_render import moment_glyph

        center = np.array([12.0, -7.0, 21.0])
        for axis in np.eye(3):
            for sign in (-1, 1):
                with self.subTest(axis=axis, sign=sign):
                    segments = moment_glyph(center, axis, sign, 2.0)
                    a, b = segments[0] - center
                    self.assertGreater(sign * np.dot(np.cross(a, b), axis), 0)
                    self.assertAlmostEqual(np.linalg.norm(a), 2.0)
                    np.testing.assert_allclose((segments - center) @ axis, 0.0, atol=1e-12)


    def test_shared_scale_and_signed_member_glyphs(self):
        from bridge_app import distributed_glyphs, render_combination
        from bridge_core import MEMBERS, LoadCombination, MemberPointLoad, run_rev3_workflow

        model, *_ = run_rev3_workflow(run_analysis=False)
        member, node_i, node_j = MEMBERS[0]
        case = LoadCase(id=98, name="Point verification", category="Manual")
        case.point_loads.append(MemberPointLoad(member, 0.28673123, "Z+", 7))
        model.load_cases.append(case)
        combo = LoadCombination(id=99, name="Reverse point", design_method="User", factors={98: -1})
        payload = lambda: {key: [] for key in ("arrows", "bands", "lines", "labels")}
        normal, reverse = payload(), payload()
        figures = [draw_load_case(model, case, graphics=normal, arrow_scale=0.5),
                   render_combination(model, combo, graphics=reverse, arrow_scale=1.0)]
        try:
            start, end, _ = normal["arrows"][0]
            reversed_start, reversed_end, _ = reverse["arrows"][0]
            location = np.asarray(NODES[node_i]) + 0.28673123 * (
                np.asarray(NODES[node_j]) - NODES[node_i])
            np.testing.assert_allclose(start, (location[0], location[2], location[1] - 0.12))
            np.testing.assert_array_equal(start, reversed_start)
            np.testing.assert_allclose(np.subtract(reversed_end, start), -2 * np.subtract(end, start))
            stations, direction, *_ = distributed_glyphs(member, "Y-", -4)
            assert direction[1] > 0 and 0 < stations[0] < stations[-1] < 1
        finally:
            for figure in figures:
                plt.close(figure)
