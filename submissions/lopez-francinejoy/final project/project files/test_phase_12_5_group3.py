"""Verify matrix formatting/export and governor identity across model revisions."""
import csv
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from analysis_summary import validate_governor
from benchmark_matrix_dialog import matrix_csv, matrix_payload
from result_publication import publish_result_files, publish_staged_file


class Group3Tests(TestCase):
    def test_reduced_matrix_labels_follow_actual_equation_numbers(self):
        data = {"dof_map": [(3, "DY", 1), (2, "RX", 0), (1, "DZ", -1)],
                "reduced_matrix": [[1.25, 1.1275702593849246e-17], [0., 3.5]]}
        labels, matrix, _ = matrix_payload(data, "Reduced stiffness")
        self.assertEqual(labels, ["N2:RX", "N3:DY"])
        stream = StringIO()
        matrix_csv(stream, labels, matrix)
        rows = list(csv.reader(StringIO(stream.getvalue())))
        self.assertEqual(rows[0], ["DOF", *labels])
        self.assertEqual(float(rows[1][2]), matrix[0][1])

    def test_stale_wrong_scenario_and_deleted_governors_are_rejected(self):
        provenance = {"project": "A", "model_revision": "m1", "analysis_revision": "r1"}
        case, combo = ("case", 1), ("combination", 1)
        window = SimpleNamespace(_analysis_state=lambda: "current",
                                 _result_provenance=lambda: provenance,
                                 _result_scenarios=lambda: {case: ("same", "Basic", {1: 1})})
        with patch("analysis_summary.core.MEMBER_GROUPS", {"M1": "group"}):
            validate_governor(window, dict(provenance), case, "M1")
            with self.assertRaisesRegex(ValueError, "scenario"):
                validate_governor(window, provenance, combo, "M1")
            with self.assertRaisesRegex(ValueError, "entity"):
                validate_governor(window, provenance, case, "M2")
            with self.assertRaisesRegex(ValueError, "revision"):
                validate_governor(window, {**provenance, "project": "B"}, case, "M1")
            window._analysis_state = lambda: "stale"
            with self.assertRaisesRegex(ValueError, "revision"):
                validate_governor(window, provenance, case, "M1")


    def test_result_bundle_protects_existing_companion_and_rejects_stale_publication(self):
        with TemporaryDirectory() as directory:
            primary = Path(directory) / "result.csv"
            second = Path(directory) / "result.stations.csv"
            def save(path):
                path.write_text("new output")
            second.write_text("existing")
            with self.assertRaises(FileExistsError):
                publish_result_files({primary: save, second: save}, ensure_current=lambda: True)
            self.assertEqual(second.read_text(), "existing")
            self.assertFalse(primary.exists())
            second.unlink()
            with self.assertRaisesRegex(ValueError, "scope changed"):
                publish_result_files({primary: save, second: save}, ensure_current=lambda: False)
            self.assertEqual(list(Path(directory).iterdir()), [])
            publish_result_files({primary: save, second: save}, ensure_current=lambda: True)
            self.assertEqual(primary.read_text(), "new output")
            self.assertEqual(second.read_text(), "new output")

    def test_staged_worker_export_cannot_replace_existing_path(self):
        with TemporaryDirectory() as directory:
            staged = Path(directory) / "worker.tmp"
            target = Path(directory) / "envelope.csv"
            staged.write_text("new evidence")
            target.write_text("existing evidence")
            with self.assertRaises(FileExistsError):
                publish_staged_file(staged, target)
            self.assertEqual(target.read_text(), "existing evidence")

    def test_result_bundle_stages_before_final_publish(self):
        with TemporaryDirectory() as directory:
            primary = Path(directory) / "result.csv"
            second = Path(directory) / "result.stations.csv"
            def fail(path):
                raise OSError("write failure")
            with self.assertRaisesRegex(OSError, "write failure"):
                publish_result_files({primary: lambda target: target.write_text("temporary"), second: fail},
                                     ensure_current=lambda: True)
            self.assertEqual(list(Path(directory).iterdir()), [])
