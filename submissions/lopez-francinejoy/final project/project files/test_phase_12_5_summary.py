"""Signed extrema and genuine saved-project validation findings."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np

from analysis_summary import COMPONENTS, member_summary, saved_findings
from project_workspace import ProjectWorkspace


class SummaryTests(TestCase):
    def test_signed_member_extrema_use_correct_station_and_side(self):
        fields = {key: np.array([-9.0, 3.0]) for key, *_ in COMPONENTS}
        fields.update(stations=[2.0, 2.0], station_side=["L", "R"],
                      local_translation_m=np.array([[0, -.002, 0], [0, .003, 0]]))
        lines = "\n".join(member_summary({"M7": fields}, "M7"))
        self.assertIn("Vy (kN): min -9 at M7, s=2 m from I L", lines)
        self.assertIn("max +3 at M7, s=2 m from I R", lines)
        self.assertIn("|max| 9 (-9)", lines)
        self.assertIn("M7 sampled Local Y total translation (mm): min -2", lines)

    def test_saved_validation_flags_draft_and_interrupted_save(self):
        with TemporaryDirectory() as folder:
            project = Path(folder) / "empty"
            ProjectWorkspace.new("Empty test draft").save(project)
            self.assertTrue(any("Error · No complete analytical frame" in row for row in saved_findings(project)))
            (project / ".forth-save").mkdir()
            self.assertTrue(any("Error" in row and "interrupted save" in row for row in saved_findings(project)))
