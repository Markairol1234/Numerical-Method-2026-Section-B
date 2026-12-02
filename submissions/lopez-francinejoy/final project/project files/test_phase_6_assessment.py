"""Verify the reference gate and compatible signed force-state boundary."""
import unittest

from steel_assessment import academic_tension_unity, assessment_reference, audit_members, compatible_demand


class TestSteelAssessment(unittest.TestCase):
    def test_academic_tension_unity_matches_hand_calculation(self):
        yielding, rupture, ratio = academic_tension_unity(150, 250, 400, 1000, 700)
        self.assertAlmostEqual(yielding, 225)
        self.assertAlmostEqual(rupture, 210)
        self.assertAlmostEqual(ratio, 5 / 7)
        self.assertAlmostEqual(academic_tension_unity(225, 250, 400, 1000, 1000)[2], 1)
        self.assertGreater(academic_tension_unity(240, 250, 400, 1000, 700)[2], 1)
        for values in ((-1, 250, 400, 1000, 700), (150, 250, 400, 1000, 1100),
                       (150, 450, 400, 1000, 700), (150, 250, 400, 1000, 0),
                       (float("nan"), 250, 400, 1000, 700)):
            with self.assertRaises(ValueError):
                academic_tension_unity(*values)

    def test_bridge_records_leave_capacity_and_utilization_unavailable(self):
        records = list(audit_members([("M1", "BridgeSteel", "DECK_CHORD")]))
        self.assertEqual(len(records), 8)
        self.assertTrue(all(r.status == "Academic reference only" and r.missing for r in records))
        self.assertIn("ASEP", assessment_reference({}, "M1")[0]["source"])
        self.assertTrue(all(r.resistance is None and r.utilization is None for r in records))

    def test_compatible_state_keeps_one_selected_side_and_rejects_stale(self):
        import numpy as np

        profile = {"stations": np.array([2., 2.]), "station_side": np.array(["left", "right"]),
                   "length": 4., "translation_magnitude_m": np.zeros(2),
                   "local_chord_relative_m": np.zeros((2, 3))}
        for index, key in enumerate(("axial", "shear_y", "shear_z", "torsion", "moment_y", "moment_z")):
            profile[key] = [float(index), -float(index + 1)]
        metadata = dict(project="Fixture", model_revision="A", analysis_revision="B",
                        scenario_type="combination", scenario_id=8, scenario_name="Fixture",
                        factors='{"1": -1}', executed=True, validity="current")
        result = compatible_demand(profile, "M1", 2., "right", metadata)
        self.assertEqual(list(result["forces"].values()), [-1., -2., -3., -4., -5., -6.])
        self.assertEqual(result["station_fraction"], .5)
        with self.assertRaises(ValueError):
            compatible_demand(profile, "M1", 2., "right", dict(metadata, validity="stale"))
        for station in (float("nan"), float("inf"), -1., 5.):
            with self.assertRaisesRegex(ValueError, "finite station"):
                compatible_demand(profile, "M1", station, "right", metadata)
        with self.assertRaisesRegex(ValueError, "positive length"):
            compatible_demand(dict(profile, length=0.), "M1", 2., "right", metadata)
        with self.assertRaisesRegex(ValueError, "nonfinite member action"):
            compatible_demand(dict(profile, axial=[0., float("nan")]), "M1", 2., "right", metadata)


    def test_reference_metadata_round_trips_without_approving_capacity(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from project_workspace import ProjectWorkspace

        draft = ProjectWorkspace.new("Academic fixture")
        with self.assertRaises(ValueError):
            draft.set_assessment_settings({"edition": 2015})
        settings = {"reference": "Candidate reference", "edition": "Example", "source": "Course notes"}
        citation, status = assessment_reference(settings, "M1")
        self.assertEqual(citation, settings)
        self.assertEqual(status, "Candidate pending bridge review")
        override = {**settings, "members": {"M1": {"reference": "Different reference"}}}
        citation, status = assessment_reference(override, "M1")
        self.assertIsNone(citation["edition"])
        self.assertIsNone(citation["source"])
        self.assertEqual(status, "Candidate citation incomplete")
        draft.set_assessment_settings(settings)
        with TemporaryDirectory() as folder:
            target = draft.save(Path(folder) / "fixture")
            self.assertEqual(ProjectWorkspace.open(target).settings["steel_assessment"], settings)
        self.assertIsNone(next(audit_members([("M1", "Steel", "Fixture")])).utilization)


    def test_member_settings_validate_lengths_and_isolate_saved_project(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from bridge_core import DATA_DIR
        from project_workspace import ProjectWorkspace, revision

        before = revision(DATA_DIR)
        with TemporaryDirectory() as folder:
            workspace = ProjectWorkspace.open(DATA_DIR)
            target = workspace.save(Path(folder) / "copy")
            files_before = dict(revision(target))
            for length in (-1, float("inf"), True, 10**400):
                with self.assertRaises(ValueError):
                    workspace.save_assessment_settings({"members":{"M1":{"effective_length_m":length}}})
            with self.assertRaises(ValueError):
                workspace.save_assessment_settings({"members":{"unknown":{"notes":"fixture"}}})
            content = {"members":{"M1":{"effective_length_m":2.0,"notes":"Candidate only"}}}
            workspace.save_assessment_settings(content)
            self.assertEqual(ProjectWorkspace.open(target).settings["steel_assessment"], content)
            self.assertEqual({k:v for k,v in revision(target) if k!="project.json"},
                             {k:v for k,v in files_before.items() if k!="project.json"})
        self.assertEqual(revision(DATA_DIR), before)


    def test_candidate_inputs_keep_reference_and_method_gates_and_csv_protection(self):
        import csv
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from steel_assessment import write_applicability_csv

        assignments = [("M1", "BridgeSteel", "Fixture"), ("M2", "BridgeSteel", "Fixture")]
        settings = {"reference": "Candidate", "members": {"M1": {"effective_length_m": 2}}}
        records = list(audit_members(assignments, settings))
        for record in records:
            self.assertEqual(record.status, "Candidate citation incomplete")
            self.assertEqual(record.method_status, "Unsupported limit state")
            self.assertEqual(record.input_status, "Provisional input" if record.member == "M1"
                             else "Insufficient information")
            self.assertIn("Applicable bridge assessment provisions", record.missing)
        with TemporaryDirectory() as folder:
            protected = Path(folder) / "nodes.csv"
            protected.write_bytes(b"original")
            with self.assertRaises(ValueError):
                write_applicability_csv(protected, records, {})
            self.assertEqual(protected.read_bytes(), b"original")
            output = protected.with_name("assessment.csv")
            write_applicability_csv(output, records, {})
            with output.open(newline="", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 16)
            self.assertTrue(all(row["resistance"] == row["utilization"] == "" for row in rows))
