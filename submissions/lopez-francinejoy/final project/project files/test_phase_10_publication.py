"""Independent checks for published academic report and drawing contracts."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree

from calculation_package import check_destinations, governing_rows, scenario_scope
from structural_drawings import DrawingModel, DrawingOptions, drawing_figure, export_drawing, extent, project_point


class DrawingTests(unittest.TestCase):
    def setUp(self):
        self.model = DrawingModel("Fixture", "edited-geometry", {4: (2, -1, 3), 7: (10, 5, -2)},
                                  (("M19", 4, 7),), {4: (1,1,1,0,0,0)}, {"M19":"DECK_CHORD"})

    def test_projection_and_edited_model_incidence(self):
        self.assertEqual(extent(self.model.nodes), ((2,10),(-1,5),(-2,3)))
        for view, expected in (("elevation", ((2,10),(-1,5))), ("plan", ((2,10),(3,-2))),
                               ("transverse", ((3,-2),(-1,5)))):
            figure = drawing_figure(self.model, view)
            members = {line.get_gid(): line for line in figure.axes[0].lines}
            self.assertEqual(set(members), {"M19", "support-N4"})
            self.assertEqual(tuple(map(tuple, members["M19"].get_data())), expected)
            self.assertEqual(tuple(map(tuple, members["support-N4"].get_data())), ((expected[0][0],),(expected[1][0],)))
        self.assertAlmostEqual(project_point("isometric", (2, 3, 2))[0], 0)
        self.assertAlmostEqual(project_point("isometric", (2, 3, 2))[1], 2 / 6**.5)

    def test_svg_keeps_vector_ids_and_respects_hide_and_destination(self):
        with TemporaryDirectory() as folder:
            target = Path(folder) / "drawing.svg"
            export_drawing(target, drawing_figure(self.model, "plan"))
            root = ElementTree.parse(target).getroot()
            ns = {"svg":"http://www.w3.org/2000/svg"}
            self.assertFalse(root.findall(".//svg:image", ns))
            self.assertIsNotNone(root.find(".//svg:g[@id='M19']/svg:path", ns))
            with self.assertRaises(FileExistsError):
                export_drawing(target, drawing_figure(self.model, "plan", DrawingOptions(members=False)))
            self.assertNotIn("M19", {line.get_gid() for line in drawing_figure(
                self.model, "plan", DrawingOptions(members=False)).axes[0].lines})

    def test_empty_geometry_rejected(self):
        with self.assertRaisesRegex(ValueError, "nodes"):
            drawing_figure(DrawingModel("Empty", "zero", {}, (), {}, {}), "plan")


class ReportTests(unittest.TestCase):
    def test_scope_and_signed_governing_members(self):
        scenarios = {("case", 7): ("same","Basic",{7:1}), ("combination", 7): ("same","LRFD",{7:-2}),
                     ("combination", 8): ("different","ASD",{6:1})}
        self.assertEqual(scenario_scope(scenarios, ("case",7), "LRFD"), (("combination",7),))
        self.assertEqual(scenario_scope(scenarios, ("case",7), "Thermal", (7,)), (("case",7),("combination",7)))
        self.assertEqual(scenario_scope(scenarios, ("case",8), "Current executed scenario"), ())
        def record(value, scenario):
            return {"value":value, "scenario":scenario, "station_m":3, "side":"left"}
        rows = governing_rows({"M4":{"axial_kN":{"min":record(-8,("case",7)), "max":record(3,("case",7)),
            "absolute":record(-8,("case",7))}}, "M7":{"axial_kN":{"min":record(2,("combination",7)),
            "max":record(6,("combination",7)), "absolute":record(6,("combination",7))}}})
        self.assertEqual([(row[1],row[2],row[3],row[-1]) for row in rows],
                         [("min","-8","M4","case 7"),("max","6","M7","combination 7"),("absolute","-8","M4","case 7")])

    def test_report_preflight_protects_companion_and_inputs(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            self.assertEqual(check_destinations(path/"report.pdf"),path/"report.pdf")
            (path/"applied_loads.csv").write_text("protected")
            with self.assertRaises(FileExistsError):
                check_destinations(path/"report.pdf")
            with self.assertRaises(ValueError):
                check_destinations(path/"nodes.csv")
            self.assertEqual((path/"applied_loads.csv").read_text(),"protected")
