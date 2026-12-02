import unittest
import csv
from io import StringIO

from PyQt6.QtWidgets import QApplication
from engineering_units import ENGLISH, KIP, METRIC, base_value, display_rows, display_value, write_quantities

from reference_library import (
    ReferenceLibraryDialog, ReferenceTableModel, ReferenceTableProxy,
    convert_unit_value, load_material_rows, load_shape_rows, load_unit_reference,
    material_view, shape_view,
)


class TestReferenceLibrary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.unit_factors, _, _ = load_unit_reference()
        cls.material_headers, cls.material_rows = load_material_rows()
        _, cls.shape_rows = load_shape_rows()

    def test_unit_factors_and_temperature_offset(self):
        self.assertAlmostEqual(
            convert_unit_value(1, "Length", "in", "mm", self.unit_factors),
            25.4,
        )
        self.assertAlmostEqual(
            convert_unit_value(
                32, "Temperature (offset)", "°F", "°C", self.unit_factors
            ),
            0,
        )
        self.assertAlmostEqual(
            convert_unit_value(
                0, "Temperature (offset)", "°C", "°F", self.unit_factors
            ),
            32,
        )
        with self.assertRaisesRegex(ValueError, "No supplied conversion"):
            convert_unit_value(1, "Length", "m", "in^2", self.unit_factors)

    def test_material_and_shape_catalog_views(self):
        self.assertEqual(len(self.material_rows), 41)
        imperial_headers, imperial = material_view(
            self.material_headers, self.material_rows, "Imperial"
        )
        metric_headers, metric = material_view(
            self.material_headers, self.material_rows, "Metric"
        )
        self.assertIn("E [ksi]", imperial_headers)
        self.assertIn("E [MPa]", metric_headers)
        self.assertEqual(imperial[0][1], "A36 Gr.36")
        self.assertEqual(metric[0][1], "A36 Gr.36")

        shape_headers, imperial_shapes = shape_view(self.shape_rows, "Imperial")
        metric_shape_headers, metric_shapes = shape_view(self.shape_rows, "Metric")
        self.assertGreater(len(imperial_shapes), 2000)
        self.assertIn("AISC Manual Label", shape_headers)
        self.assertEqual(imperial_shapes[0][1], "W44X408")
        self.assertIn("Ix (10^6 mm^4)", metric_shape_headers)
        self.assertEqual(metric_shapes[0][1], "W1100X607")

    def test_si_boundaries_and_english_csv(self):
        self.assertAlmostEqual(display_value(0.3048, "m", ENGLISH), 1)
        self.assertAlmostEqual(display_value(15, "Δ°C", ENGLISH), 27)
        self.assertAlmostEqual(base_value(27, "Δ°C", ENGLISH), 15)
        self.assertAlmostEqual(convert_unit_value(1, "Stress / modulus", "psi", "kPa", self.unit_factors),
                               6.89475729316836)
        self.assertAlmostEqual(convert_unit_value(15, "Temperature difference", "Δ°C", "Δ°F", self.unit_factors), 27)
        canonical = [("M1", KIP, 0.3048)]
        headers = ("Member", "N (kN)", "Station (m)")
        labels, rows = display_rows(headers, canonical, ENGLISH)
        self.assertEqual((labels, rows), (("Member", "N (kip)", "Station (ft)"), [("M1", 1.0, 1.0)]))
        self.assertEqual(display_rows(headers, canonical, METRIC), (headers, canonical))
        output = StringIO()
        write = write_quantities(csv.writer(output), ("member", "N_kN", "station_m", "T_kNm"), ENGLISH)
        write(("M1", KIP, 0.3048, ""))
        self.assertEqual(list(csv.reader(StringIO(output.getvalue()))),
                         [["member", "N_kip", "station_ft", "T_kipft"], ["M1", "1.0", "1.0", ""]])

    def test_catalog_search_and_category_filter(self):
        model = ReferenceTableModel(
            ("Category", "Label"), (("Hot Rolled", "A36 Gr.36"), ("Wood", "DF")),
        )
        proxy = ReferenceTableProxy()
        proxy.setSourceModel(model)
        proxy.set_query("a36")
        self.assertEqual(proxy.rowCount(), 1)
        proxy.set_category("Wood")
        self.assertEqual(proxy.rowCount(), 0)
        proxy.set_query("")
        self.assertEqual(proxy.rowCount(), 1)

    def test_dialog_exposes_three_read_only_catalogs(self):
        dialog = ReferenceLibraryDialog()
        dialog.show()
        self.app.processEvents()
        self.assertEqual(dialog.tabs.count(), 3)
        self.assertEqual(
            [dialog.tabs.tabText(index) for index in range(dialog.tabs.count())],
            ["Units", "Materials", "AISC Shapes"],
        )
        self.assertTrue(dialog.isVisible())
        dialog.unit_category.setCurrentText("Length")
        dialog.unit_from.setCurrentText("in")
        dialog.unit_to.setCurrentText("mm")
        dialog.unit_value.setText("2")
        self.assertIn("50.8 mm", dialog.unit_result.text())
        dialog.material_system.setCurrentText("Imperial")
        self.assertIn("E [ksi]", dialog.material_model.headers)
        dialog.shape_system.setCurrentText("Metric")
        self.assertIn("Ix (10^6 mm^4)", dialog.shape_model.headers)
        dialog.close()


if __name__ == "__main__":
    unittest.main()
