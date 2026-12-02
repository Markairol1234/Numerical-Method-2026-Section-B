"""Small solved fixture and stale-state checks for the teaching view."""
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock

from scipy.sparse import csr_matrix

import bridge_core as core
from analysis_inspection import matrix_statistics, method_lines
from solver_benchmarks import FIXED, frame_model, isolated_frame


class InspectionTests(TestCase):
    def test_explicit_zero_is_stored_but_not_numerically_nonzero(self):
        matrix = csr_matrix(([2.0, 0.0], ([0, 1], [0, 1])), shape=(2, 2))
        self.assertEqual(matrix_statistics(matrix), "CSR 2 × 2 · stored 2 · nonzero 1 · density 25.0000%")
        self.assertIn("unavailable", matrix_statistics(None))

    def test_two_node_frame_equation_inventory_and_stale_filter(self):
        with isolated_frame({1:(0., 0., 0.), 2:(4., 0., 0.)}, [("M1", 1, 2)], {1:FIXED}):
            case = core.LoadCase(1, "Tip", "test", nodal_loads=[core.NodalLoad(2, fy=10)])
            model = frame_model([case])
            window = SimpleNamespace(model=model, entries=[], results_by_case={},
                                     _result_scenarios=Mock(return_value={("case", 1): ("Tip", "Basic", {1: 1})}))
            unsolved = "\n".join(method_lines(window, "none", {}, None))
            self.assertIn("Total: 12 · Support-restrained: 6 · Support-unrestrained: 6", unsolved)
            self.assertIn("Full stiffness: Unassembled", unsolved)
            self.assertIsNone(model._K_cache)
            result = model.solve_case(case)
            window.results_by_case[1] = result
            provenance = {"model_revision": "model", "analysis_revision": "solve"}
            with self.subTest("current"):
                current = "\n".join(method_lines(window, "current", provenance, ("case", 1)))
                self.assertIn("Full stiffness: CSR 12 × 12", current)
                self.assertIn("Reduced stiffness: CSR 6 × 6", current)
                self.assertIn("Scenario: case 1 · Tip", current)
                self.assertIn(f"{result.equilibrium.backward_error:.6g}", current)
            for state in ("stale", "failed"):
                withheld = "\n".join(method_lines(window, state, provenance, None))
                self.assertIn("Reduced stiffness: Unassembled", withheld)
                self.assertNotIn("Reduced-system backward error:", withheld)
                self.assertNotIn("Analysis revision: solve", withheld)
