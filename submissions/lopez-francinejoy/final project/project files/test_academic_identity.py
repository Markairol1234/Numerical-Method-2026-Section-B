from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from academic_help import HELP_DOCUMENTS, open_help_document
from academic_identity import ROOT, academic_identity, credit_lines, is_reference_project, pdf_identity


class AcademicIdentityTests(unittest.TestCase):
    def test_confirmed_credits_and_pdf_metadata(self):
        identity = academic_identity()
        self.assertEqual(identity["team"], ["Roallos, Gene Lowelle", "Lopez, Francine Joy"])
        self.assertEqual(identity["subject"], "Numerical Method Solutions")
        self.assertIn("BSCE - 3D", credit_lines(identity)[2])
        metadata = pdf_identity(identity, "Sample report")
        self.assertEqual(metadata["Author"], "Roallos, Gene Lowelle; Lopez, Francine Joy")
        self.assertEqual(metadata["Subject"], "Numerical Method Solutions")

    def test_only_bundled_project_qualifies_for_reference_credits(self):
        self.assertTrue(is_reference_project(ROOT / "model_data"))
        with TemporaryDirectory() as directory:
            project = Path(directory) / "model_data"
            project.mkdir()
            self.assertFalse(is_reference_project(project))

    def test_help_destinations_exist_and_missing_file_is_reported(self):
        for relative in HELP_DOCUMENTS.values():
            self.assertTrue((ROOT / relative).is_file(), relative)
        with TemporaryDirectory() as directory, patch("academic_help.ROOT", Path(directory)), patch(
            "academic_help.QMessageBox.warning"
        ) as warning, patch("academic_help.QDesktopServices.openUrl") as opened:
            open_help_document(None, "Illustrated User Manual")
        opened.assert_not_called()
        self.assertIn("Could not open the packaged document", warning.call_args.args[2])
