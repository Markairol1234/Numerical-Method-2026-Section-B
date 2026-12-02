"""Regression checks for confirmed Phase 4.5 defects."""
import unittest

import numpy as np

import bridge_core as core


class TestMutableLoadCache(unittest.TestCase):
    def test_load_edits_rebuild_both_solver_vectors_and_combinations(self):
        case = core.LoadCase(501, "Editable", "Manual",
                             nodal_loads=[core.NodalLoad(1, fy=-10)])
        model = core.FrameModel([case])
        combo = core.LoadCombination(501, "Weighted", "User", {501: 2})
        first_case, first_full, _ = model._load_vectors(case)
        first_force, first_u = model.solve_combination(combo)
        case.nodal_loads[0].fy = -20
        current_case, current_full, _ = model._load_vectors(case)
        force, u = model.solve_combination(combo)
        np.testing.assert_array_equal(current_case, first_case * 2)
        np.testing.assert_array_equal(current_full, first_full * 2)
        np.testing.assert_array_equal(force, first_force * 2)
        np.testing.assert_allclose(u, first_u * 2, rtol=1e-11, atol=1e-12)
        self.assertEqual(model.combination_equilibrium[501].status, "pass")


class TestInputOverflow(unittest.TestCase):
    def test_oversized_json_integers_raise_normal_validation_errors(self):
        from load_configuration import validate_load_configuration
        from project_workspace import validated_load_settings

        with self.assertRaisesRegex(ValueError, "temperature_change_C"):
            validated_load_settings({"temperature_change_C": 10**400})
        with self.assertRaisesRegex(ValueError, "factors must be finite"):
            validate_load_configuration({"user_combinations": [
                {"id": 100, "name": "Trial", "factors": {"1": 10**400}},
            ]})


class TestExportProtection(unittest.TestCase):
    def test_result_export_cannot_overwrite_a_project_database(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from types import SimpleNamespace
        from bridge_app import SolverApp

        state = SimpleNamespace(_current_result_label="Fixture", _current_reactions={},
                                _current_member_forces={})
        with TemporaryDirectory() as temp:
            path = Path(temp) / "nodes.csv"
            baseline = b"node_id,x_m,y_m,z_m\\n1,0,0,0\\n"
            path.write_bytes(baseline)
            with self.assertRaisesRegex(ValueError, "project database"):
                SolverApp._write_results_csv(state, str(path))
            self.assertEqual(path.read_bytes(), baseline)
            output = path.with_name("results.csv")
            SolverApp._write_results_csv(state, str(output))
            self.assertEqual(output.read_text().splitlines()[0], "Result for,Fixture")


    def test_pdf_and_csv_reject_protected_paths_and_hardlink_aliases(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from forth_bridge_calculation_report import write_calculation_report
        from bridge_results import write_envelope_csv

        with TemporaryDirectory() as temp:
            nodes = Path(temp) / "NODES.csv"
            nodes.write_bytes(b"original input bytes")
            with self.assertRaisesRegex(ValueError, "project database"):
                write_calculation_report(nodes)
            alias = nodes.with_name("results.csv")
            alias.hardlink_to(nodes)
            with self.assertRaisesRegex(ValueError, "file link"):
                write_envelope_csv(alias, {})
            self.assertEqual(nodes.read_bytes(), b"original input bytes")


    def test_distributable_zip_preserves_nested_model_paths(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from zipfile import ZipFile
        import bridge_reports

        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "model_data").mkdir()
            (root / "model_data" / "nodes.csv").write_text("synthetic node data")
            (root / "bridge_app.py").write_text("# fixture")
            archive = root / "project.zip"
            with patch.multiple(bridge_reports, ROOT=root, ARCHIVE=archive):
                bridge_reports.make_zip()
            with ZipFile(archive) as package:
                self.assertEqual(set(package.namelist()), {"bridge_app.py", "model_data/nodes.csv"})
                self.assertEqual(package.read("model_data/nodes.csv"), b"synthetic node data")


class TestResultCacheIdentity(unittest.TestCase):
    def test_same_named_scenarios_recover_independent_member_forces(self):
        import os
        from unittest.mock import patch
        from PyQt6.QtWidgets import QApplication
        from bridge_app import SolverApp

        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        app = QApplication.instance() or QApplication([])
        window = SolverApp()
        self.addCleanup(window.close)
        window._skip_project_close_prompt = True
        recovered = []
        def recover(displacements, factors):
            recovered.append(factors)
            return {}, {}
        with patch.object(window, "_analysis_state", return_value="current"), \
             patch.object(window, "_member_force_results", side_effect=recover), \
             patch.object(window, "_selected_analysis_data", side_effect=[
                 (np.zeros(1), {}, {1: 1.0}, "Same"),
                 (np.zeros(1), {}, {2: -1.0}, "Same"),
             ]):
            window._refresh_results_view()
            window._refresh_results_view()
        self.assertEqual(recovered, [{1: 1.0}, {2: -1.0}])
