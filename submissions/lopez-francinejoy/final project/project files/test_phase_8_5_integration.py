"""Regression checks for Phase 8.5 integration boundaries."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import QApplication, QFileDialog, QMessageBox

import bridge_app as gui


class Phase85IntegrationTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        folder = cls.enterClassContext(TemporaryDirectory())
        prefs = QSettings(folder + "/layout.ini", QSettings.Format.IniFormat)
        prefs.setValue("model_view/renderer", "Matplotlib")
        with patch("bridge_app.QSettings", return_value=prefs), patch("structural_workspace.QSettings", return_value=prefs):
            cls.window = gui.SolverApp()
        cls.addClassCleanup(cls.window.close)

    def test_failed_rerun_clears_active_model_result_artists(self):
        window = self.window
        window.run_analysis()
        window.tabs.setCurrentWidget(window.tab_model)
        window._apply_results_view_settings(replace(window.results_view_settings, diagram="Axial"))
        window.deflected_shape_check.trigger()
        window._select_structural_entity("M1")
        self.assertIn("Max M", window.detail.toPlainText())
        self.assertTrue(window._display_force_diagram_segments)
        self.assertTrue(window._display_deflected_segments)
        with patch("bridge_app.run_rev3_workflow", side_effect=RuntimeError("controlled test")), patch.object(
                QMessageBox, "critical") as error:
            window.run_analysis()
        error.assert_called_once()
        self.assertEqual(window._analysis_state(), "none")
        self.assertFalse(window._display_force_diagram_segments)
        self.assertFalse(window._display_deflected_segments)
        self.assertFalse(window._display_reaction_moments)
        self.assertFalse(window._result_scenarios())
        self.assertIn("Member M1", window.detail.toPlainText())
        self.assertNotIn("Max M", window.detail.toPlainText())
        self.assertTrue(window._run_analysis_action.isEnabled())

    def test_report_refuses_existing_companion_destination(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            out = root / "forth_bridge_outputs"
            out.mkdir()
            preserved = out / "applied_loads.csv"
            preserved.write_bytes(b"existing artifact")
            with patch("bridge_app.OUTPUT_DIR", root), patch.object(
                    QFileDialog, "getSaveFileName", return_value=(str(out / "new.pdf"), "")), patch.object(
                    QMessageBox, "critical") as error, patch(
                    "forth_bridge_calculation_report.write_calculation_report") as write:
                self.window._export_calculation_report()
                write.assert_not_called()
                error.assert_called_once()
            self.assertEqual(preserved.read_bytes(), b"existing artifact")
