"""Phase 7 display and isolated project draft regressions."""
import os
from tempfile import TemporaryDirectory
from unittest import TestCase

from PyQt6.QtCore import QCoreApplication, QEvent, QSettings, Qt
from PyQt6.QtWidgets import QApplication, QComboBox, QToolBar, QToolButton

from bridge_app import SolverApp
from bridge_core import DATA_DIR
from project_editor_dialog import ProjectEditor
from project_workspace import ProjectWorkspace


class Phase7WorkspaceTests(TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls.app = QApplication.instance() or QApplication([])

    def _dispose_window(self, window):
        window.close()
        window.deleteLater()
        QCoreApplication.sendPostedEvents(window, QEvent.Type.DeferredDelete)

    def test_workspace_layout_round_trip_and_reset(self):
        from unittest.mock import patch

        with TemporaryDirectory() as folder:
            settings = QSettings(folder + "/layout.ini", QSettings.Format.IniFormat)
            with patch("structural_workspace.QSettings", return_value=settings):
                first = SolverApp()
                try:
                    toolbar = first.findChild(QToolBar, "QuickAccess")
                    self.assertEqual([action.text() for action in toolbar.actions()[:-2]],
                        ["New Project", "Open Project", "Save Project",
                         "Run Analysis", "Zoom Extents", "Fullscreen", "Calculation Report"])
                    self.assertEqual(
                        [toolbar.widgetForAction(action).objectName() for action in toolbar.actions()[-2:]],
                        ["WorkspaceCommands", "EngineeringUnits"],
                    )
                    self.assertIsNone(first.statusBar().findChild(QComboBox, "EngineeringUnits"))
                    units = first.findChild(QComboBox, "EngineeringUnits")
                    commands = first.findChild(QToolButton, "WorkspaceCommands")
                    self.assertEqual(units.size(), commands.size())
                    from engineering_units import ENGLISH
                    units.setCurrentText(ENGLISH)
                    self.assertEqual(first.unit_system, ENGLISH)
                    self.assertIs(toolbar.actions()[3], first._workspace_actions["Run Analysis"])
                    file_button = first.findChild(QToolButton, "WorkspaceFile")
                    self.assertIn(first._workspace_actions["Save As"], file_button.menu().actions())
                    first.ribbon.hide()
                    first.tabs.setCurrentWidget(first.tab_combo)
                finally:
                    self._dispose_window(first)
                second = SolverApp()
                try:
                    self.assertEqual(second.unit_system, ENGLISH)
                    self.assertTrue(second.ribbon.isHidden())
                    self.assertIs(second.tabs.currentWidget(), second.tab_combo)
                    second._workspace_actions["Reset Workspace Layout"].trigger()
                    self.assertFalse(second.ribbon.isHidden())
                    self.assertFalse(settings.contains("phase7Workspace/state"))
                finally:
                    self._dispose_window(second)

    def test_visible_sorted_copy_and_paste_preserve_identity(self):
        editor = ProjectEditor(ProjectWorkspace.open(DATA_DIR))
        self.addCleanup(editor.deleteLater)
        editor.table.sortByColumn(0, Qt.SortOrder.DescendingOrder)
        from PyQt6.QtCore import QItemSelection, QItemSelectionModel
        model = editor.table.model()
        editor.table.selectionModel().select(
            QItemSelection(model.index(0, 0), model.index(1, model.columnCount()-1)),
            QItemSelectionModel.SelectionFlag.Select | QItemSelectionModel.SelectionFlag.Rows)
        editor.copy_rows()
        payload = self.app.clipboard().text()
        self.assertEqual(payload.splitlines()[1].split("\t")[0], model.index(0, 0).data())
        before = list(editor.workspace.rows["nodes.csv"])
        editor.paste_selected_records(payload)
        self.assertEqual(editor.workspace.rows["nodes.csv"], before)
        fields = editor.workspace.headers["nodes.csv"]
        broken = [line.split("\t") for line in payload.splitlines()]
        broken[1][fields.index("x_m")] = "4.25"
        broken[2][fields.index("x_m")] = "nan"
        with self.assertRaises(ValueError):
            editor.paste_selected_records("\n".join("\t".join(row) for row in broken))
        self.assertEqual(editor.workspace.rows["nodes.csv"], before)

    def test_blank_project_draws_plan_and_elevation_and_saves(self):
        from pathlib import Path
        from unittest.mock import patch

        from matplotlib.backend_bases import MouseEvent
        from PyQt6.QtCore import QTimer
        from PyQt6.QtWidgets import QWidget
        from coordinate_drawing import FrameDrawingDialog
        from engineering_units import ENGLISH

        source = ProjectWorkspace.open(DATA_DIR)
        draft = ProjectWorkspace.new("Scratch Frame")
        self.assertEqual(draft.rows["nodes.csv"], [])
        self.assertEqual(draft.rows["members.csv"], [])
        draft.rows["sections.csv"] = [source.rows["sections.csv"][0].copy()]
        parent = QWidget()
        parent.unit_system = ENGLISH
        self.addCleanup(parent.deleteLater)
        editor = ProjectEditor(draft, parent)
        editor.show()
        self.app.processEvents()
        self.assertEqual(editor.view_mode.currentText(), "2D XY Plan")
        editor.preview()

        def drag(start, end, catalog_label="RISA · Hot Rolled · A992"):
            errors = []
            editor.canvas.draw()

            def accept():
                dialog = self.app.activeModalWidget()
                if isinstance(dialog, FrameDrawingDialog):
                    dialog.material.setCurrentText(catalog_label)
                    dialog.accept()
                    if not dialog.result():
                        errors.append(dialog.message.text())
                        dialog.reject()

            for name, point in (("button_press_event", start), ("motion_notify_event", end),
                                ("button_release_event", end)):
                x, y = editor.sketch_axes.transData.transform(point)
                if name == "button_release_event":
                    QTimer.singleShot(0, accept)
                event = MouseEvent(name, editor.canvas, x, y, button=1)
                editor.canvas.callbacks.process(name, event)
            return errors

        drag((0, 0), (4, 0))
        self.assertEqual(len(draft.rows["materials.csv"]), 1)
        self.assertEqual(draft.rows["materials.csv"][0]["designation"], "A992")
        self.assertEqual(draft.rows["materials.csv"][0]["verification_status"], "PROVISIONAL_ACADEMIC")
        editor.view_mode.setCurrentText("2D XZ Elevation")
        editor.sketch_shape.setCurrentText("Draw Rectangle")
        editor.sketch_limits = ((-5, 5), (-5, 5))
        editor.preview()
        drag((0, 0), (4, 4), "RISA · Aluminum · 6061-T6")
        self.assertEqual(len(draft.rows["members.csv"]), 1, "The existing bottom edge must block a duplicate rectangle")
        self.assertEqual(len(draft.rows["materials.csv"]), 1, "A rejected rectangle must not import its material")
        errors = drag((0, 2), (4, 4))
        self.assertEqual(len(draft.rows["members.csv"]), 5, errors or editor.sketch_hint.text())
        self.assertEqual(len(draft.rows["materials.csv"]), 1, "Repeated use must reuse the catalog material")
        self.assertTrue(all(float(row["y_m"]) == 0 for row in draft.rows["nodes.csv"]))
        self.assertAlmostEqual(float(draft.rows["nodes.csv"][1]["x_m"]), 1.2192)
        editor.view_mode.setCurrentText("3D Model")
        self.assertTrue(editor.axes.get_visible())
        self.assertFalse(editor.sketch_axes.get_visible())
        editor.undo_button.click()
        self.assertEqual(len(draft.rows["members.csv"]), 1)
        editor.undo_button.click()
        self.assertFalse(draft.rows["materials.csv"])
        editor.redo_button.click()
        editor.redo_button.click()
        with TemporaryDirectory() as folder:
            target = Path(folder) / "Scratch Frame.strx"
            with patch("project_editor_dialog.choose_new_location", return_value=target):
                self.assertTrue(editor.save())
            reopened = ProjectWorkspace.open(target)
            self.assertEqual(reopened.rows["members.csv"], draft.rows["members.csv"])
            self.assertEqual(reopened.rows["materials.csv"], draft.rows["materials.csv"])

    def test_explorer_visibility_restoration_and_offscreen_recovery(self):
        from unittest.mock import patch
        from PyQt6.QtWidgets import QDockWidget, QToolButton

        with TemporaryDirectory() as folder:
            settings = QSettings(folder + "/layout.ini", QSettings.Format.IniFormat)
            with patch("structural_workspace.QSettings", return_value=settings):
                first = SolverApp()
                explorer = first.findChild(QDockWidget, "StructuralExplorer")
                self.assertTrue(explorer.isVisible())
                explorer.close()
                first.close()
                second = SolverApp()
                try:
                    explorer = second.findChild(QDockWidget, "StructuralExplorer")
                    properties = second.findChild(QDockWidget, "StructuralProperties")
                    button = second.findChild(QToolButton, "WorkspaceCommands")
                    self.assertTrue(explorer.isHidden())
                    self.assertFalse(explorer.toggleViewAction().isChecked())
                    second.ribbon.hide()
                    self.assertIn(explorer.toggleViewAction(), button.menu().actions())
                    explorer.toggleViewAction().trigger()
                    self.assertTrue(explorer.isVisible())
                    self.assertTrue(explorer.toggleViewAction().isChecked())
                    explorer.setFloating(True)
                    explorer.move(-20000, -20000)
                    second.close()
                    third = SolverApp()
                    try:
                        recovered = third.findChild(QDockWidget, "StructuralExplorer")
                        self.assertFalse(recovered.isFloating())
                        third._workspace_actions["Reset Workspace Layout"].trigger()
                        self.assertEqual(third.dockWidgetArea(recovered), Qt.DockWidgetArea.RightDockWidgetArea)
                        self.assertEqual(third.dockWidgetArea(third.findChild(QDockWidget, "StructuralProperties")),
                                         Qt.DockWidgetArea.RightDockWidgetArea)
                        self.assertTrue(recovered.isVisible())
                    finally:
                        third.close()
                finally:
                    second.close()

    def test_file_menu_alignment_and_migration(self):
        from unittest.mock import patch
        from PyQt6.QtWidgets import QDockWidget, QToolButton

        with TemporaryDirectory() as folder:
            settings = QSettings(folder + "/layout.ini", QSettings.Format.IniFormat)
            with patch("structural_workspace.QSettings", return_value=settings):
                first = SolverApp()
                dock = first.findChild(QDockWidget, "StructuralExplorer")
                dock.close()
                first.close()
                settings.setValue("phase7Workspace/alignedDocks", False)
                state = settings.value("phase7Workspace/state")
                window = SolverApp()
                try:
                    self.app.processEvents()
                    dock = window.findChild(QDockWidget, "StructuralExplorer")
                    self.assertTrue(dock.isVisible())
                    self.assertEqual(settings.value("phase7WorkspaceBackup/state"), state)
                    self.assertEqual(window.ribbon.count(), 7)
                    self.assertEqual(window.ribbon.width(), window.width())
                    self.assertGreaterEqual(dock.y(), window.menuWidget().geometry().bottom())
                    file_button = window.findChild(QToolButton, "WorkspaceFile")
                    report = window._workspace_actions["Calculation Report"]
                    self.assertIn(report, file_button.menu().actions())
                    self.assertIn(report, window.findChild(QToolBar, "QuickAccess").actions())
                    self.assertTrue(all(button.defaultAction() is not report
                                        for button in window.ribbon.findChildren(QToolButton)))
                finally:
                    window.close()

    def test_compact_ribbon_keeps_file_clear_and_groups_aligned(self):
        from unittest.mock import patch
        from PyQt6.QtCore import QPoint, QRect
        from PyQt6.QtWidgets import QFrame, QLabel, QScrollArea, QToolButton

        with TemporaryDirectory() as folder:
            settings = QSettings(folder + "/layout.ini", QSettings.Format.IniFormat)
            with patch("structural_workspace.QSettings", return_value=settings):
                window = SolverApp()
                self.addCleanup(window.close)
                ribbon = window.ribbon
                window.resize(760, 680)
                ribbon.show()
                self.app.processEvents()
                file = ribbon.findChild(QToolButton, "WorkspaceFile")

                def bounds(widget):
                    return QRect(widget.mapTo(window, QPoint()), widget.size())

                expected_groups = (2, 2, 3, 2, 2, 1, 2)
                heights = set()
                for index, group_count in enumerate(expected_groups):
                    with self.subTest(category=ribbon.tabText(index)):
                        ribbon.setCurrentIndex(index)
                        self.app.processEvents()
                        page = ribbon.currentWidget()
                        heights.add(page.height())
                        self.assertIsInstance(page, QScrollArea)
                        contents = page.widget()
                        buttons = contents.findChildren(QToolButton)
                        self.assertEqual(len({bounds(button).top() for button in buttons}), 1)
                        captions = page.findChildren(QLabel, "RibbonGroupCaption")
                        lines = page.findChildren(QFrame, "RibbonGroupSeparator")
                        self.assertEqual(len(captions), group_count)
                        self.assertEqual(len(lines), group_count - 1)
                        self.assertEqual(len({button.height() for button in buttons}), 1)
                        self.assertEqual(len({caption.y() for caption in captions}), 1)
                        self.assertLess(bounds(file).bottom(), min(bounds(button).top() for button in buttons))
                        self.assertTrue(all(bounds(contents).contains(bounds(button)) for button in buttons))
                        if contents.width() > page.viewport().width():
                            self.assertGreater(page.horizontalScrollBar().maximum(), 0)
                            page.ensureWidgetVisible(buttons[-1], 0, 0)
                            self.assertTrue(bounds(page.viewport()).contains(bounds(buttons[-1])))
                        for line in lines:
                            self.assertTrue(all(not bounds(line).intersects(bounds(button)) for button in buttons))
                self.assertEqual(len(heights), 1)
                self.assertFalse(ribbon.tabBar().usesScrollButtons())
                divider = window.findChild(QFrame, "WorkspaceSeparator")
                self.assertEqual(divider.width(), window.width())
                self.assertLess(bounds(divider).bottom(), bounds(window.centralWidget()).top())

    def test_model_presentations_preserve_camera_and_selection(self):
        from dataclasses import replace
        from unittest.mock import patch
        import numpy as np

        with TemporaryDirectory() as folder:
            settings = QSettings(folder + "/layout.ini", QSettings.Format.IniFormat)
            with patch("structural_workspace.QSettings", return_value=settings):
                window = SolverApp()
                self.addCleanup(self._dispose_window, window)
                window._show_model_presentation("Structural")
                window._select_structural_entity("M1")
                metadata_role = int(Qt.ItemDataRole.UserRole) + 1
                tree = window.structural_explorer
                member, = tree.findItems("M1", Qt.MatchFlag.MatchExactly | Qt.MatchFlag.MatchRecursive)
                context, = tree.findItems("Visual context", Qt.MatchFlag.MatchStartsWith | Qt.MatchFlag.MatchRecursive)
                self.assertEqual(member.data(0, metadata_role)["layer"], "analytical")
                self.assertTrue(member.data(0, metadata_role)["load_eligible"])
                self.assertEqual(context.data(0, metadata_role)["layer"], "non-structural")
                self.assertFalse(context.data(0, metadata_role)["stiffness"])
                window.model_axes.view_init(elev=15, azim=42)
                window._model_pan[:] = (12, 6, -3)
                window._apply_model_zoom(1.3)
                zoom = window._model_zoom_factor
                limits = window.model_axes.get_xlim3d()

                def context_visible():
                    return any(artist.get_gid() == "fb_visual_context" for artist in window.model_axes.collections)

                self.assertFalse(context_visible())
                window._show_model_presentation("Architectural")
                self.assertEqual(window._presentation_settings().display_mode, "Rendered")
                self.assertTrue(context_visible())
                window._open_model_view_settings()
                dialog = window._model_view_dialog
                self.assertTrue(dialog.rendered_radio.isChecked())
                dialog.wireframe_radio.setChecked(True)
                dialog.preview_button.click()
                self.assertEqual(window._presentation_settings().display_mode, "Wireframe")
                self.assertFalse(window._gl_member_radii())
                self.assertTrue(window._gl_member_radii(replace(window.model_view_settings, display_mode="Rendered")))
                dialog.close()
                self.assertEqual(window._presentation_settings().display_mode, "Rendered")
                original = window.model_view_settings
                window._apply_model_view_settings(replace(original, members_visible=False))
                self.assertIsNone(window._model_selection_artist)
                self.assertEqual(window._selected, "M1")
                window._apply_model_view_settings(original)
                self.assertIsNotNone(window._model_selection_artist)
                window._set_visual_context_visible(False)
                self.assertFalse(context_visible())
                window._show_model_presentation("Structural")
                self.assertEqual(window._selected, "M1")
                self.assertEqual((window.model_axes.elev, window.model_axes.azim), (15, 42))
                self.assertEqual(window._model_zoom_factor, zoom)
                np.testing.assert_allclose(window._model_pan, (12, 6, -3))
                np.testing.assert_allclose(window.model_axes.get_xlim3d(), limits)

    def test_closing_results_settings_rolls_back_preview(self):
        from bridge_app import ResultsViewSettings, ResultsViewSettingsDialog

        original = ResultsViewSettings()
        previewed = []
        dialog = ResultsViewSettingsDialog(original, previewed.append, lambda _: None, lambda _: None)
        self.addCleanup(dialog.deleteLater)
        dialog.show()
        dialog.diagram_combo.setCurrentText("Shear Local Y")
        dialog.preview_button.click()
        dialog.close()
        self.assertEqual([settings.diagram for settings in previewed], ["Shear Local Y", original.diagram])

    def test_viewport_callback_is_discarded_with_its_widget(self):
        from PyQt6 import sip
        from PyQt6.QtWidgets import QScrollArea
        from bridge_app import _defer_viewport_callback

        area = QScrollArea()
        observed = []
        _defer_viewport_callback(area, lambda: observed.append("layout"))
        self.app.processEvents()
        self.assertEqual(observed, ["layout"])
        _defer_viewport_callback(area, lambda: observed.append("after deletion"))
        sip.delete(area)
        self.app.processEvents()
        self.assertEqual(observed, ["layout"])
