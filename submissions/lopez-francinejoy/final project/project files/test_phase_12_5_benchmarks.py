"""Presentation preserves near-zero rules and file destination safeguards."""
import csv

import numpy as np
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from benchmark_inspection import HISTORICAL, export_records, read_records
from benchmark_walkthrough import capture_fixture
from solver_benchmarks import run_benchmarks


class BenchmarkPresentationTests(TestCase):
    def test_verified_rows_and_export_precision(self):
        rows = read_records(HISTORICAL)
        exact = next(row for row in rows if row["benchmark"] == "simple-Y-2-1"
                     and row["quantity"] == "midspan rotation")
        self.assertEqual(exact["expected"], "0.0")
        self.assertEqual(exact["relative_error"], "")
        self.assertEqual(exact["absolute_tolerance"], "1e-11")
        self.assertEqual(exact["relative_tolerance"], "1e-09")
        with TemporaryDirectory() as folder:
            output = Path(folder) / "results.csv"
            export_records(output, [exact], "historical", "verified test revision")
            with output.open(newline="", encoding="utf-8") as stream:
                record, = csv.DictReader(stream)
            self.assertEqual(record["relative_error"], "")
            self.assertEqual(record["actual"], exact["actual"])
            self.assertEqual(record["software_revision"], "verified test revision")
            self.assertIn("10 kN", record["fixture_parameters"])
            with self.assertRaises(FileExistsError):
                export_records(output, [exact], "source", "revision")
            with self.assertRaises(ValueError):
                export_records(Path(folder) / "nodes.csv", [exact], "source", "revision")

    def test_walkthrough_uses_production_matrices_and_accepted_references(self):
        captured = {}
        rows = run_benchmarks(lambda name, *result: captured.update({name: capture_fixture(*result)}))
        self.assertEqual(len(rows), 548)
        self.assertTrue(all(row.passed for row in rows))
        self.assertEqual(set(captured), {"cantilever-Y-2-1", "cantilever-Y-2-2", "cantilever-Y-2-3",
                                        "simple-Y-2-1", "simple-Y-2-2", "portal-lateral", "portal-gravity"})
        for fixture in captured.values():
            stiffness = np.asarray(fixture["reduced_matrix"])
            computed = stiffness @ fixture["reduced_displacement"]
            np.testing.assert_allclose(computed, fixture["reduced_load"], atol=1e-8, rtol=1e-9)
            self.assertLessEqual(len(fixture["full_matrix"]), 24)
        beam = captured["cantilever-Y-2-1"]
        tip = next(eq for node, dof, eq in beam["dof_map"] if (node, dof) == (3, "DY"))
        self.assertAlmostEqual(beam["reduced_displacement"][tip], 0.008888888888888889, places=13)
        self.assertAlmostEqual(beam["reactions"][1][1], -10, places=10)
