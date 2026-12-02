"""Regression checks for custom angle properties and exact editor reopen."""
from math import isclose
from unittest import TestCase

import numpy as np
from PyQt6.QtWidgets import QApplication, QWidget

from aisc_section_preview import profile_path
from custom_section_designer import BUILT_UP, CustomSectionDialog, built_up_properties, section_properties
from engineering_units import ENGLISH, METRIC
from rendered_sections import custom_outlines


class CustomSectionTests(TestCase):
    def test_custom_extrusion_uses_centroid_and_principal_axes(self):
        fixtures = (
            ("Angle", [.2, .25, .015], "Source dimensions in metres: ", section_properties),
            ("Back-to-back double angle", [.2, .25, .015, .03], "Source dimensions in metres: ", section_properties),
            (BUILT_UP, [[0, 0, .2, .03], [.05, .03, .03, .3]], "Source rectangles in metres: ",
             lambda _, dimensions: built_up_properties(dimensions)),
        )
        for family, dimensions, marker, properties in fixtures:
            with self.subTest(family=family):
                record, _ = properties(family, dimensions)
                area, iy, iz = (record[key] for key in ("area_m2", "Iy_m4", "Iz_m4"))
                loops = custom_outlines(f"{marker}{dimensions}.", area, iy, iz, 1e-7, family)
                self.assertTrue(loops)
                values = np.zeros(6)
                for loop in loops:
                    y, z = loop.T
                    yn, zn = np.roll(y, -1), np.roll(z, -1)
                    cross = -(y * zn - yn * z)
                    values += (
                        np.sum(cross) / 2,
                        np.sum((y + yn) * cross) / 6,
                        np.sum((z + zn) * cross) / 6,
                        np.sum((z*z + z*zn + zn*zn) * cross) / 12,
                        np.sum((y*y + y*yn + yn*yn) * cross) / 12,
                        np.sum((2*y*z + y*zn + yn*z + 2*yn*zn) * cross) / 24,
                    )
                np.testing.assert_allclose(values, (area, 0, 0, iy, iz, 0), atol=1e-12, rtol=1e-9)
                self.assertFalse(custom_outlines(f"{marker}{dimensions}.", area * 2, iy, iz, 1e-7, family))

    def test_built_up_rectangles_match_an_independent_box_subtraction(self):
        rectangles = [(0, 0, .2, .03), (0, .27, .2, .03), (.09, .03, .02, .24)]
        properties, outline = built_up_properties(rectangles)
        self.assertTrue(isclose(properties["area_m2"], .2 * .3 - .18 * .24))
        self.assertTrue(isclose(properties["Iy_m4"], (.2 * .3**3 - .18 * .24**3) / 12))
        self.assertTrue(isclose(properties["Iz_m4"], (.3 * .2**3 - .24 * (.2**3 - .02**3)) / 12))
        self.assertTrue(isclose(profile_path(outline).boundingRect().height(), .3))
        with self.assertRaisesRegex(ValueError, "interiors"):
            built_up_properties([(0, 0, .2, .2), (.05, .05, .2, .2)])

    def test_equal_angle_principal_inertias_and_back_to_back_outline(self):
        b, t, gap = .2, .02, .025
        inner = b - t
        area = b**2 - inner**2
        centroid = (b**3 / 2 - inner**2 * (t + inner / 2)) / area
        inertia = b**4 / 3 - (b**3 - t**3) * inner / 3 - area * centroid**2
        product = b**4 / 4 - ((b**2 - t**2) / 2)**2 - area * centroid**2

        angle, _ = section_properties("Angle", (b, b, t))
        pair, outline = section_properties("Back-to-back double angle", (b, b, t, gap))
        self.assertTrue(isclose(angle["area_m2"], area))
        self.assertTrue(isclose(angle["Iy_m4"], inertia + abs(product)))
        self.assertTrue(isclose(angle["Iz_m4"], inertia - abs(product)))
        self.assertTrue(isclose(pair["area_m2"], 2 * area))
        path = profile_path(outline)
        self.assertTrue(isclose(path.boundingRect().width(), 2 * b + gap))
        self.assertEqual(len(path.toSubpathPolygons()), 2)
        self.assertNotIn("J_m4", angle)
        self.assertNotIn("J_m4", pair)

    def test_reopen_preserves_si_and_geometry_edit_requires_new_torsion(self):
        app = QApplication.instance() or QApplication([])
        parent = QWidget()
        first = CustomSectionDialog(parent, METRIC)
        first.family.setCurrentText("Angle")
        for field, value in zip(first.inputs, ("200", "220", "20")):
            field.setText(value)
        saved = first.record | {"J_m4": "1e-6", "section_id": "Custom-L", "name": "Custom angle"}

        reopened = CustomSectionDialog(parent, ENGLISH, saved)
        self.assertEqual(reopened.record, saved)
        reopened.inputs[0].setText("9")
        self.assertNotIn("J_m4", reopened.record)
        self.assertNotEqual(reopened.record["notes"], saved["notes"])
        parent.close()
        app.processEvents()

    def test_built_up_geometry_reopens_without_round_trip_drift(self):
        app = QApplication.instance() or QApplication([])
        parent = QWidget()
        designer = CustomSectionDialog(parent, METRIC)
        designer.family.setCurrentText(BUILT_UP)
        designer.rectangle_input.setPlainText("0,0,40,10\n0,10,10,40")
        self.assertIsNotNone(designer.record)
        source = designer.record | {"J_m4": "1e-7"}
        reopened = CustomSectionDialog(parent, ENGLISH, source)
        self.assertEqual(reopened.record, source)
        self.assertEqual(reopened.preview.profile[0], "built_up")
        parent.close()
        app.processEvents()
