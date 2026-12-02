"""Focused evidence for projection-safe symbols and Phase 10.5 publication."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from PyQt6.QtCore import QBuffer, QIODevice
from PyQt6.QtPdf import QPdfDocument

from drawing_annotations import cut_at_station, representative_station, support_glyph
from structural_drawings import DrawingModel, drawing_figure, drawing_project_title, export_drawing, export_drawing_set


class CorrectivePublicationTests(unittest.TestCase):
    def setUp(self):
        self.model = DrawingModel("Independent project", "model123",
            {1:(2,0,-4), 2:(2,5,3), 3:(0,2,-5), 4:(4,4,-1), 5:(6,5,0), 6:(7,5,0)},
            (("M1",1,2), ("M2",3,4), ("M3",5,6)), {1:(1,1,1,0,0,0)},
            {"M1":"LEG", "M2":"DECK", "M3":"DECK"}, section_ids={"M1":"LegacyA"},
            analysis_revision="run123")

    def test_restraints_drive_upright_and_generic_support_symbols(self):
        pinned = (1,1,1,0,0,0)
        label, path = support_glyph(pinned, "elevation")
        self.assertEqual(label, "Pinned idealization (UX UY UZ)")
        self.assertEqual(tuple(path.vertices[0]), (0,0))
        self.assertTrue(all(y <= 0 for _,y in path.vertices))
        self.assertEqual(support_glyph(pinned, "plan"), ("Support node (UX UY UZ)", "s"))
        self.assertEqual(support_glyph((1,1,1,1,1,1), "section")[0], "Fixed (all 6 DOFs)")
        self.assertEqual(support_glyph((0,1,1,0,0,0), "elevation")[0], "Roller idealization (UY UZ)")
        self.assertEqual(support_glyph((0,1,1,0,0,0), "section"), ("Support node (UY UZ)", "s"))
        self.assertEqual(support_glyph((0,1,0,0,1,0), "elevation"), ("Support node (UY RY)", "s"))

    def test_section_uses_real_intersections_and_members(self):
        self.assertEqual(representative_station(self.model), 2)
        lines, crossings = cut_at_station(self.model, 2)
        self.assertEqual(lines, (("M1",1,2),))
        self.assertEqual(crossings, {"M2":(-3,3)})
        figure = drawing_figure(self.model, "section")
        lines = {line.get_gid(): line for line in figure.axes[0].lines}
        self.assertEqual(tuple(map(tuple, lines["M1"].get_data())), ((-4,3),(0,5)))
        self.assertIn("support-N1", lines)
        self.assertNotIn("M2", lines)
        self.assertNotIn("M3", lines)
        self.assertTrue(any("M1" in text.get_text() and "LegacyA" in text.get_text() for text in figure.texts))

    def test_longitudinal_annotation_and_scale(self):
        figure = drawing_figure(self.model, "elevation")
        labels = [text.get_text() for text in figure.texts + list(figure.axes[0].texts)]
        self.assertIn("Overall X 7.000 m", labels)
        self.assertTrue(any("NOT TO SCALE" in label for label in labels))
        self.assertTrue(any("Analysis run123" in label for label in labels))
        self.assertEqual(figure.axes[0].get_aspect(), 1)

    def test_existing_metadata_and_detached_title(self):
        with TemporaryDirectory() as folder:
            project = Path(folder) / "model_data"
            project.mkdir()
            self.assertEqual(drawing_project_title(project), "model_data")
            (project/"project.json").write_text(
                '{"schema_version":1,"name":"Offsite project","load_profile":"model_only"}', encoding="utf-8")
            self.assertEqual(drawing_project_title(project), "Offsite project")

    def test_drawing_set_is_vector_and_preflight_protects_existing(self):
        with TemporaryDirectory() as folder:
            destination = Path(folder)/"set.pdf"
            export_drawing_set(destination, self.model)
            payload = destination.read_bytes()
            document = QPdfDocument(None)
            buffer = QBuffer()
            buffer.setData(payload)
            self.assertTrue(buffer.open(QIODevice.OpenModeFlag.ReadOnly))
            document.load(buffer)
            self.assertEqual(document.status(), QPdfDocument.Status.Ready)
            self.assertEqual(document.pageCount(), 5)
            self.assertIn("Representative analytical section", document.getAllText(4).text())
            self.assertNotIn(b"/Subtype /Image", payload)
            document.close()
            with self.assertRaises(FileExistsError):
                export_drawing_set(destination, self.model)
            self.assertEqual(destination.read_bytes(), payload)

    def test_failed_draw_leaves_destination_available(self):
        def fail(stream, **kwargs):
            stream.write(b"partial output")
            raise OSError("fixture failure")
        with TemporaryDirectory() as folder:
            target = Path(folder)/"sheet.svg"
            drawing = SimpleNamespace(savefig=fail)
            with self.assertRaisesRegex(OSError, "fixture"):
                export_drawing(target, drawing)
            self.assertFalse(target.exists())
            with patch("structural_drawings.drawing_figure", side_effect=ValueError("fixture failure")):
                target = target.with_suffix(".pdf")
                with self.assertRaisesRegex(ValueError, "fixture"):
                    export_drawing_set(target, self.model)
                self.assertFalse(target.exists())
