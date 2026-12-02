"""Regression checks for camera-only markers and staged load configuration."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from matplotlib.figure import Figure
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication, QWidget

import bridge_core as core
from bridge_app import DEFAULT_NODE_COLOR, SELECTED_MEMBER_COLOR, node_marker_diameter, scale_node_artists
from load_editor_dialog import LoadEditorDialog
from project_workspace import ProjectWorkspace


class InterfaceRefinementTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_marker_size_tracks_camera_with_bounded_sizes(self):
        self.assertEqual(DEFAULT_NODE_COLOR, "#64849A")
        self.assertEqual(SELECTED_MEMBER_COLOR, "#D98A40")
        self.assertEqual(node_marker_diameter(.001, 460), 1.5)
        self.assertEqual(node_marker_diameter(100, 460), 8)
        self.assertLess(node_marker_diameter(.5, 460), node_marker_diameter(1, 460))
        self.assertLess(node_marker_diameter(1, 460), node_marker_diameter(2, 460))
        ax = Figure().add_subplot(projection="3d")
        marker = ax.scatter([1], [2], [3], gid="fb_nodes")
        special = ax.scatter([1], [2], [3], s=99)
        selected, = ax.plot([1], [2], [3], marker="o", gid="fb_selected_node")
        scale_node_artists(ax, .5, 460)
        selected_far = selected.get_markersize()
        far = marker.get_sizes().item()
        scale_node_artists(ax, 3, 460)
        self.assertGreater(marker.get_sizes().item(), far)
        self.assertEqual(special.get_sizes().item(), 99)
        self.assertGreater(selected.get_markersize(), selected_far)

    def test_load_draft_validation_cancel_apply_and_reopen(self):
        source = ProjectWorkspace.open(core.DATA_DIR)
        with TemporaryDirectory() as directory:
            path = source.save(Path(directory) / "Disposable")
            workspace = ProjectWorkspace.open(path)
            window = QWidget()
            dialog = LoadEditorDialog(workspace, window)
            self.assertEqual(dialog.configuration(), {})
            self.assertEqual(dialog.cases.rowCount(), len(dialog.generated_cases))
            self.assertEqual(dialog.generated.rowCount(), len(dialog.generated_combos))
            original = workspace.settings.copy()
            self.assertEqual(dialog.defaults.isChecked(), True)
            dialog.loads.assignments = [
                (100, "Trial", "nodal_force", "N1", "Y-", 3., "kN", ""),
                (100, "Trial", "nodal_moment", "N1", "X+", 4., "kN.m", ""),
                (100, "Trial", "member_uniform", "M1", "Z+", 5., "kN/m", ""),
                (100, "Trial", "member_point", "M1", "Y-", 6., "kN", .4),
            ]
            dialog.append(dialog.factors, (101, "Trial combination", 100, "-0.8"))
            dialog.defaults.setChecked(False)
            for index in range(dialog.selection.count()):
                item = dialog.selection.item(index)
                item.setCheckState(Qt.CheckState.Checked if item.data(Qt.ItemDataRole.UserRole) == 101
                                   else Qt.CheckState.Unchecked)
            dialog.reject()
            self.assertEqual(workspace.settings, original)
            with patch.object(dialog, "accept") as accepted, patch("load_editor_dialog.QMessageBox.warning") as warning:
                dialog.factors.item(0, 3).setText("nan")
                dialog.apply()
                warning.assert_called_once()
                accepted.assert_not_called()
                self.assertEqual(workspace.settings, original)
                dialog.factors.item(0, 3).setText("-0.8")
                dialog.apply()
                accepted.assert_called_once()
            workspace.save()
            reopened = ProjectWorkspace.open(path)
            self.assertEqual(reopened.settings["execute_combination_ids"], [101])
            self.assertEqual(reopened.settings["user_combinations"][0]["factors"], {"100": -.8})
            self.assertEqual([row["value"] for row in reopened.settings["manual_cases"][0]["loads"]],
                             [3., 4., 5., 6.])
