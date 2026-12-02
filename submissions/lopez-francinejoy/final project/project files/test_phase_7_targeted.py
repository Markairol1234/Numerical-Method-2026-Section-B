"""Regression tests of Phase 7 result sheets and coordinate editing."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np
from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtWidgets import QApplication

import bridge_core as core
from bridge_app import SolverApp
from coordinate_drawing import CoordinateNodeDialog, FrameDrawingDialog, constrained_position
from project_workspace import ProjectWorkspace
from result_spreadsheet import ENDS, NODAL, STATIONS, SUPPORT


class Phase7TargetedTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.folder = TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        settings = QSettings(cls.folder.name + "/layout.ini", QSettings.Format.IniFormat)
        with patch("structural_workspace.QSettings", return_value=settings):
            cls.window = SolverApp()
        cls.addClassCleanup(cls.window.close)
        cls.window._workspace_actions["Run Analysis"].trigger()

    def test_coordinate_constraints_preview_and_draft_transaction(self):
        self.assertEqual(constrained_position((3.6, -2.2, 44), (1, -1, 7), (2, 1, 3), "XY", ""),
                         (3, -2, 7))
        self.assertEqual(constrained_position((-0.8, 7, 44), (1, -1, 7), (2, 1, 3), "XZ", "X", False),
                         (-0.8, -1, 7))
        for point, spacing, plane, axis in (((float("nan"), 0, 0), (1, 1, 1), "XYZ", ""),
                                             ((1, 2, 3), (1, 0, 1), "XYZ", ""),
                                             ((1, 2, 3), (1, 1, 1), "XY", "Z")):
            with self.assertRaises(ValueError):
                constrained_position(point, (0, 0, 0), spacing, plane, axis)
        dialog = CoordinateNodeDialog(self.window)
        dialog.identifier.setText("9999")
        dialog.position.setText("2.6, -2.6, 4.2")
        dialog.origin.setText("1, -1, 7")
        dialog.spacing.setText("2, 2, 1")
        dialog.plane.setCurrentText("XY")
        self.assertEqual(tuple(float(dialog.record[field]) for field in ("x_m", "y_m", "z_m")),
                         (3, -3, 7))
        draft = ProjectWorkspace.open(core.DATA_DIR)
        dialog.reject()
        self.assertFalse(draft.dirty)
        dialog.accept()
        draft.edit("nodes.csv", None, dialog.record)
        self.assertTrue(draft.dirty)
        self.assertFalse(any(row["node_id"] == "9999"
                             for row in ProjectWorkspace.open(core.DATA_DIR).rows["nodes.csv"]))

    def test_drawing_frames_reuse_joints_and_save_selected_properties(self):
        from project_editor_dialog import ProjectEditor
        from engineering_units import ENGLISH

        source = ProjectWorkspace.open(core.DATA_DIR)
        draft = ProjectWorkspace.new("Drawing test")
        for table in ("materials.csv", "sections.csv"):
            draft.rows[table] = [row.copy() for row in source.rows[table][:2]]
        draft.rows["materials.csv"].append({**draft.rows["materials.csv"][0], "material_id": "DrawingSteel"})
        editor = ProjectEditor(draft, self.window)
        editor.row_model.unit_system = ENGLISH
        def insert(shape, coordinates):
            dialog = FrameDrawingDialog(editor, shape)
            dialog.material.setCurrentIndex(dialog.material.findData("DrawingSteel"))
            dialog.section.setCurrentIndex(dialog.section.count() - 1)
            for field, value in zip(dialog.vertices, coordinates, strict=True):
                field.setText(value)
            dialog.accept()
            self.assertTrue(dialog.result(), dialog.message.text())
            return dialog.section.currentData()

        section = insert("Rectangle", ("0,0,0", "10,6,0"))
        insert("Line", ("0,0,0", "10,6,0"))
        insert("Triangle", ("10,6,0", "12,8,0", "12,4,0"))
        self.assertEqual(len(draft.rows["nodes.csv"]), 6)
        self.assertAlmostEqual(float(draft.rows["nodes.csv"][1]["x_m"]), 3.048)
        self.assertEqual(len(draft.rows["members.csv"]), 8)
        self.assertTrue(all(row["section_id"] == section for row in draft.rows["members.csv"]))
        material = "DrawingSteel"
        self.assertTrue(all(row["material_id"] == material for row in draft.rows["members.csv"]))
        before = (draft.rows["nodes.csv"], draft.rows["members.csv"])
        with self.assertRaisesRegex(ValueError, "already connects"):
            draft.insert_frame([(3.048, 1.8288, 0), (0, 0, 0), (10, 20, 30)],
                               closed=False, material=material, section=section)
        self.assertEqual(before, (draft.rows["nodes.csv"], draft.rows["members.csv"]))
        with TemporaryDirectory() as folder:
            target = Path(folder) / "Drawn.strx"
            draft.save(target)
            self.assertEqual(ProjectWorkspace.open(target).rows["members.csv"], before[1])

    def test_draft_history_restores_multiple_tables_and_discards_redo_on_new_edit(self):
        from project_editor_dialog import ProjectEditor

        draft = ProjectWorkspace.open(core.DATA_DIR)
        editor = ProjectEditor(draft, self.window)
        before = tuple(len(draft.rows[name]) for name in ("nodes.csv", "members.csv"))
        draft.insert_frame([(-10., 0., 0.), (-20., 0., 0.)], closed=False,
                           material="BridgeSteel", section="DECK_CHORD")
        editor.refresh()
        self.assertTrue(editor.undo_button.isEnabled())
        editor.undo_button.click()
        self.assertEqual(tuple(len(draft.rows[name]) for name in ("nodes.csv", "members.csv")), before)
        self.assertFalse(draft.dirty)
        self.assertTrue(editor.redo_button.isEnabled())
        editor.redo_button.click()
        self.assertEqual(len(draft.rows["nodes.csv"]), before[0] + 2)
        self.assertEqual(len(draft.rows["members.csv"]), before[1] + 1)
        editor.undo_button.click()
        draft.insert_frame([(-30., 0., 0.), (-40., 0., 0.)], closed=False,
                           material="BridgeSteel", section="DECK_CHORD")
        editor.refresh()
        self.assertFalse(editor.redo_button.isEnabled())
        self.assertTrue(draft.dirty)

    def test_live_selection_from_table_and_viewport_pick_dispatch(self):
        w = self.window
        w._workspace_actions["Members"].trigger()
        editor = w._live_project_editor
        try:
            editor.select_entity("M1")
            index = editor.table.model().index(editor.table.selectionModel().selectedRows()[0].row(), 0)
            with patch.object(w, "_draw_model", wraps=w._draw_model) as full_draw:
                editor.table.clicked.emit(index)
                self.assertEqual(w._selected, "M1")
                self.assertIn("Member M1", w.detail.toPlainText())
                self.assertEqual(w.structural_explorer.currentItem().text(0), "M1")
                full_draw.assert_not_called()
            w.tabs.setCurrentWidget(w.tab_model)
            bounds = w.model_axes.get_window_extent()
            xy = ((bounds.x0+bounds.x1)/2, (bounds.y0+bounds.y1)/2)
            with patch.object(w, "_model_hit_positions", np.array([xy])), patch.object(
                    w, "_model_hit_items", [("member", "M2")]):
                w._on_model_click(*xy)
            self.assertEqual(w._selected, "M2")
            field = editor.workspace.headers[editor.kind][0]
            self.assertEqual(editor.workspace.rows[editor.kind][editor.selected()[0]][field], "2")
            editor.search.setText("NOT_A_MODEL_MEMBER")
            self.assertFalse(editor.selected())
            editor.search.clear()
            self.assertEqual(editor.workspace.rows[editor.kind][editor.selected()[0]][field], "2")
        finally:
            editor.reject()

    def test_result_tables_reference_values_and_read_only_provenance(self):
        w = self.window
        w._select_structural_entity("M1")
        w._workspace_actions[NODAL].trigger()
        sheet = w._result_sheet
        try:
            identity = ("case", 1)
            sheet.scenario.setCurrentIndex(sheet.scenario.findData(identity))
            self.assertEqual(sheet.metadata["scenario_id"], 1)
            self.assertEqual(sheet.metadata["analysis_revision"], w._result_provenance()["analysis_revision"])
            reference = w.results_by_case[1]
            node = next(n for n in sorted(core.NODES) if w.model.dof_map[n, "DY"] >= 0)
            cells = next(row for row in sheet.rows.rows if row[0] == f"N{node}")
            self.assertEqual(cells[2], reference.displacements[w.model.dof_map[node, "DY"]])
            self.assertFalse(sheet.rows.flags(sheet.rows.index(0, 0)) & Qt.ItemFlag.ItemIsEditable)
            sheet.kind.setCurrentText(SUPPORT)
            self.assertEqual(len(sheet.rows.rows), len(core.SUPPORTS))
            for label, *cells in sheet.rows.rows:
                node = int(label[1:])
                np.testing.assert_array_equal(cells[:3], reference.reactions[node])
                np.testing.assert_array_equal(cells[3:], reference.reaction_moments.get(node, np.zeros(3)))
            _, profiles = w._member_force_results(reference.displacements, {1: 1.0})
            w._member_force_diagram_cache.pop(((1, 1.0),), None)
            sheet.kind.setCurrentText(STATIONS)
            sheet.member.setCurrentText("M1")
            profile = profiles["M1"]
            self.assertTrue(sheet.metadata, sheet.identity.text())
            self.assertEqual(len(sheet.rows.rows), len(profile["stations"]))
            self.assertGreater(len(sheet.rows.rows), 1)
            columns = ("axial", "shear_y", "shear_z", "torsion", "moment_y", "moment_z")
            for i, row in enumerate(sheet.rows.rows):
                self.assertEqual(row[:3], ("M1", profile["stations"][i], profile["station_side"][i]))
                np.testing.assert_array_equal(row[3:9], [profile[key][i] for key in columns])
                np.testing.assert_array_equal(row[9:12], profile["global_translation_m"][i])
            sheet.kind.setCurrentText(ENDS)
            self.assertEqual(len(sheet.rows.rows), len(core.MEMBERS) * 2)
            self.assertEqual(sheet.rows.rows[0][:2], ("M1", "i"))
            np.testing.assert_array_equal(sheet.rows.rows[0][2:], profile["force_inputs"][1][:6])
        finally:
            sheet.close()

    def test_result_export_protects_inputs_and_rejects_stale_data(self):
        w = self.window
        w._workspace_actions[NODAL].trigger()
        sheet = w._result_sheet
        original_temperature = w.param_temperature.value()
        try:
            with TemporaryDirectory() as folder:
                path = Path(folder) / "nodal.csv"
                sheet.search.setText("NOT_A_NODE")
                sheet.write_csv(path)
                with path.open(newline="", encoding="utf-8") as source:
                    self.assertEqual(len(list(csv.reader(source))), 1)
                sheet.search.clear()
                with self.assertRaises(ValueError):
                    sheet.write_csv(core.DATA_DIR / "nodes.csv")
                sheet.write_csv(path)
                with path.open(newline="", encoding="utf-8") as source:
                    rows = list(csv.DictReader(source))
                self.assertEqual(len(rows), len(core.NODES))
                self.assertEqual(rows[0]["analysis_revision"], sheet.metadata["analysis_revision"])
                w.param_temperature.setValue(original_temperature + 1)
                self.assertEqual(sheet.rows.rows, ())
                self.assertFalse(sheet.export.isEnabled())
                with self.assertRaises(ValueError):
                    sheet.write_csv(path)
        finally:
            w.param_temperature.setValue(original_temperature)
            sheet.close()
