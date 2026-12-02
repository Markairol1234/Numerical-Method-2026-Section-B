"""Closeout tests for torsional metadata, isolation and stale analysis."""
import csv
import io
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch

import numpy as np

import bridge_core as core
import bridge_reports as reports
from solver_benchmarks import FIXED, G, isolated_frame, frame_model, displacement


class TestTorsionCloseout(TestCase):
    def test_original_catalog_and_effective_values_are_distinct(self):
        self.assertEqual(len(core.SECTIONS), 14)
        for key, section in core.SECTIONS.items():
            with self.subTest(section=key):
                torsion = core.resolve_torsion(key)
                self.assertEqual(torsion.convention, "legacy_polar")
                self.assertAlmostEqual(torsion.effective_m4, section["Iy"]+section["Iz"])
                self.assertEqual(torsion.catalog_m4, section["J"])
                self.assertNotEqual(torsion.effective_m4, torsion.catalog_m4)
                self.assertEqual(torsion.status, "PROVISIONAL_ACADEMIC")

    def test_individual_assignment_reaches_gj_over_length(self):
        nodes = {1:(0,0,0), 2:(2,0,0), 3:(5,0,0)}
        members = [("M1",1,2), ("M2",2,3)]
        with isolated_frame(nodes, members, {1:FIXED}):
            core.SECTIONS["Other"] = dict(core.SECTIONS["Synthetic"], J=.0011)
            core.MEMBER_SECTION_IDS["M2"] = "Other"
            section = core.SECTIONS["Synthetic"]
            for name, j, length in (("M1", section["J"], 2), ("M2", .0011, 3)):
                k, _ = core.element_stiffness_global(name)
                self.assertAlmostEqual(k[3,3], G*j/length)
                self.assertAlmostEqual(k[3,9], -G*j/length)

    def test_cache_and_results_are_separate_across_conventions(self):
        nodes = {1:(0,0,0), 2:(4,0,0)}
        section = {"Iy":.001,"Iz":.003,"J":.002,"torsion_basis":"legacy_polar"}
        with isolated_frame(nodes, [("M1",1,2)], {1:FIXED}, section=section):
            case = core.LoadCase(1, "torque", "test", nodal_loads=[core.NodalLoad(2,mx=9)])
            baseline = frame_model([case])
            original = baseline.solve_case(case)
            active = core.SECTIONS["Synthetic"]
            with patch.dict(active, {"torsion_basis":"catalog_J"}):
                experimental = frame_model([case])
                candidate = experimental.solve_case(case)
                self.assertAlmostEqual(displacement(experimental, candidate, 2, "RX"), 9*4/(G*.002))
                self.assertEqual(experimental.torsion_sections[0].convention, "catalog_J")
                with self.assertRaisesRegex(core.DatabaseError, "Torsional properties changed"):
                    baseline.solve_case(case)
            self.assertAlmostEqual(displacement(baseline, original, 2, "RX"), 9*4/(G*.004))
            np.testing.assert_array_equal(baseline.solve_case(case).displacements, original.displacements)
            self.assertEqual(baseline.torsion_sections[0].convention, "legacy_polar")

    def test_invalid_basis_or_required_property_is_diagnostic(self):
        with isolated_frame({1:(0,0,0),2:(4,0,0)}, [("M1",1,2)], {1:FIXED}):
            section = core.SECTIONS["Synthetic"]
            for name, value, message in (("J",float("nan"),"J_m4"),
                                         ("Iy",-1,"Iy_m4"),
                                         ("torsion_basis","unknown","torsion_basis")):
                with patch.dict(section,{name:value}), self.assertRaisesRegex(core.DatabaseError,message):
                    core.element_stiffness_global("M1")
            with patch.dict(core.SECTIONS,{"Incomplete":{"Iz":1,"J":1}}):
                with self.assertRaisesRegex(core.DatabaseError,"missing .*Iy"):
                    core.resolve_torsion("Incomplete")

    def test_companion_csv_distinguishes_effective_and_catalog(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/"torsional_properties.csv"
            reports.write_torsional_properties_csv(path, [core.resolve_torsion("DECK_CHORD")])
            row = next(csv.DictReader(io.StringIO(path.read_text(encoding="utf-8-sig"))))
            self.assertEqual(float(row["catalog_J_m4"]), .03)
            self.assertEqual(float(row["effective_J_m4"]), .04)
            self.assertEqual(row["torsion_basis"], "legacy_polar")
            self.assertEqual(row["verification_status"], "PROVISIONAL_ACADEMIC")

    def test_gui_detail_and_failed_results_invalidation(self):
        import bridge_app as app

        stub = SimpleNamespace(detail=Mock(), _current_member_forces=None)
        app.SolverApp._show_detail(stub, "M1")
        detail = stub.detail.setPlainText.call_args.args[0]
        self.assertIn("catalog J: 0.03 m^4", detail)
        self.assertIn("effective J: 0.04 m^4 (legacy_polar)", detail)
        self.assertIn("PROVISIONAL_ACADEMIC", detail)
        window = Mock()
        window._current_load_params.return_value = {}
        window.results_by_case = {1: object()}
        window.analysis_results = [object()]
        window.combination_analysis = [object()]
        window._member_force_envelope_cache = {"old": 0}
        window._member_force_diagram_cache = {"old": 0}
        with patch.object(app, "QApplication"), patch.object(app, "QCursor"), \
             patch.object(app, "run_rev3_workflow", side_effect=RuntimeError("Unstable example")), \
             patch.object(app.QMessageBox, "critical") as critical:
            app.SolverApp.run_analysis(window)
        self.assertIsNone(window.analysis_results)
        self.assertFalse(window.results_by_case)
        self.assertFalse(window.combination_analysis)
        window._refresh_results_view.assert_called_once()
        critical.assert_called_once_with(window, "Analysis failed", "Unstable example")
        window._current_member_forces = window._current_reactions = None
        with patch.object(app.QMessageBox, "information") as info, \
             patch.object(app.QFileDialog, "getSaveFileName") as chooser:
            app.SolverApp._export_results_csv(window)
        info.assert_called_once()
        chooser.assert_not_called()
