"""Controlled Windows Qt renderer replay with disposable preferences."""
from dataclasses import replace
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter
from unittest.mock import patch
import sys

import numpy as np
from OpenGL.GL import GL_RENDERER, GL_VERSION, glGetString
from PyQt6.QtCore import QPoint, QSettings, Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QDockWidget

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge_app import GLBridgeView, SolverApp, ViewSettings, _pt

CAPTURES = Path(__file__).parent / "phase8_renderer_captures"


def camera(view):
    center = view.opts["center"]
    return (center.x(), center.y(), center.z()), view.opts["distance"], view.opts["elevation"], view.opts["azimuth"]


def capture(window, name, scale):
    assert window.grab().save(str(CAPTURES / f"{scale}-{name}.png"))


def fixture_picking():
    view = GLBridgeView()
    view.resize(430, 270)
    view.show()
    points = {11: (-7, 0, -2), 12: (7, 0, -2), 21: (5, -4, -2), 22: (5, 4, 2)}
    settings = ViewSettings(show_nodes=True, grid=False, show_global_axes=False)
    bounds = ((-8, 8), (-4, 4), (-5, 5))
    view.set_model(nodes=points, members=[("M11", 11, 12), ("M21", 21, 22)],
                   member_colors=[(0.3, 0.4, 0.5), (0.3, 0.4, 0.5)], members_visible=True,
                   deflected_segments=(), arrows=(), show_node_numbers=False, labels=(),
                   bounds=bounds, background="#F4EFE7", settings=settings)
    selected = []
    view.entity_selected.connect(selected.append)
    for projection in (False, True):
        view._orthographic = projection
        view.setCameraPosition(elevation=0, azimuth=-90)
        for width in (430, 360):
            view.resize(width, 270)
            view.fit_all(bounds)
            QTest.qWait(40)
            transform = view.projectionMatrix() * view.viewMatrix()
            from PyQt6.QtGui import QVector3D
            positions = [_pt(points[11]), _pt(points[12]), (-1, -2, 0), (5, 1, 2)]
            for point in positions:
                ndc = transform.map(QVector3D(*point))
                pixel = QPoint(round((ndc.x() + 1) * width / 2),
                               round((1 - ndc.y()) * view.height() / 2))
                QTest.mouseClick(view, Qt.MouseButton.LeftButton, pos=pixel)
    assert selected == [11, 12, "M11", "M21"] * 4, selected
    original_distance = view.opts["distance"]
    view.set_zoom_box_mode(True)
    QTest.mousePress(view, Qt.MouseButton.LeftButton, pos=QPoint(80, 75))
    QTest.mouseMove(view, QPoint(290, 180))
    QTest.mouseRelease(view, Qt.MouseButton.LeftButton, pos=QPoint(290, 180))
    assert view.opts["distance"] < original_distance
    QTest.mouseDClick(view, Qt.MouseButton.LeftButton, pos=view.rect().center())
    assert abs(view.opts["distance"] - original_distance) < 1e-6
    assert view.isValid()
    view.close()


def bridge_workflow(scale):
    settings = ViewSettings(renderer="OpenGL", show_nodes=True)
    with TemporaryDirectory() as folder:
        prefs = QSettings(folder + "/views.ini", QSettings.Format.IniFormat)
        prefs.setValue("model_view/renderer", "PyVista")
        with patch("bridge_app.QSettings", return_value=prefs), patch("structural_workspace.QSettings", return_value=prefs):
            window = SolverApp()
            assert window.model_view_settings.renderer == "Matplotlib"
            assert window._available_renderers() == ["Matplotlib", "OpenGL"]
            window.showMaximized()
            QTest.qWait(150)
            window.tabs.setCurrentWidget(window.tab_model)
            QTest.qWait(150)
            if scale == "1":
                capture(window, "Matplotlib", scale)
                times = []
                for _ in range(3):
                    start = perf_counter()
                    window.model_canvas.draw()
                    times.append((perf_counter() - start) * 1000)
                print("Three Matplotlib canvas draw timings, ms (min/median/max):",
                      *(round(t, 2) for t in (min(times), median(times), max(times))))
            load_tab = window.tab_loads
            window._apply_model_view_settings(settings)
            QTest.qWait(400)
            assert window._active_renderer == "OpenGL", window.statusBar().currentMessage()
            view = window._renderer_widgets["OpenGL"]
            assert view.isValid()
            view.makeCurrent()
            print(f"GL version={glGetString(GL_VERSION)} hardware={glGetString(GL_RENDERER)} DPR={view.devicePixelRatioF()}")
            view.doneCurrent()
            window._fit_current_view()
            coords, _, visible = view._project_points(view._node_points)
            assert visible.all() and (coords >= 0).all() and (coords <= (view.width(), view.height())).all()
            capture(window, "Wireframe", scale)
            for target, dataset in ((int, view._node_points), (str, view._member_points.mean(axis=1))):
                projected, _, visible = view._project_points(dataset)
                for index in np.flatnonzero(visible):
                    point = QPoint(*map(int, projected[index]))
                    entity = view.pick_entity(point)
                    if isinstance(entity, target):
                        QTest.mouseClick(view, Qt.MouseButton.LeftButton, pos=point)
                        assert window._selected == entity and view._selected_id == entity
                        assert str(entity) in window.detail.toPlainText()
                        if scale in ("1", "1.6"):
                            capture(window, f"Selected-{target.__name__}", scale)
                        break
                else:
                    raise AssertionError(f"No visible {target.__name__} pick")
            before = camera(view)
            QTest.mousePress(view, Qt.MouseButton.MiddleButton, pos=QPoint(80, 80))
            QTest.mouseMove(view, QPoint(115, 90))
            QTest.mouseRelease(view, Qt.MouseButton.MiddleButton, pos=QPoint(115, 90))
            assert camera(view)[0] != before[0] and camera(view)[1:] == before[1:]
            window._rotate_view("model", 15, 8)
            assert np.allclose(camera(view)[2:], (before[2] + 3.2, before[3] - 6))
            before = camera(view)
            for dock in window.findChildren(QDockWidget):
                window.resizeDocks([dock], [195], Qt.Orientation.Horizontal)
            window._apply_model_view_settings(replace(settings, display_mode="Rendered", projection="Perspective"))
            QTest.qWait(100)
            assert camera(view) == before
            window._fit_current_view()
            capture(window, "Shaded", scale)
            timings = []
            for _ in range(3):
                start = perf_counter()
                assert not view.grabFramebuffer().isNull()
                timings.append((perf_counter() - start) * 1000)
            print("Three shaded framebuffer timings, ms (min/median/max):",
                  *(round(t, 2) for t in (min(timings), median(timings), max(timings))))
            window.tabs.setCurrentWidget(load_tab)
            QTest.qWait(120)
            load_view = window._load_gl_view
            assert load_view.isValid()
            before = camera(load_view)
            indices = range(9) if scale == "1" else [1]
            for index in indices:
                window._on_load_selection_changed(index)
                QTest.qWait(25)
                assert window._active_renderer == "OpenGL", window.statusBar().currentMessage()
                assert camera(load_view) == before
                capture(window, f"Load-{index + 1}", scale)
            labels = (window.load_view_title, window.load_view_description, window.load_view_legend)
            captions = [(widget.text(), widget.geometry()) for widget in labels]
            window._apply_zoom(1.4, "loads")
            window._pan_view_pixels("loads", 14, 7)
            window._rotate_view("loads", 11, 5)
            QTest.qWait(120)
            assert [(widget.text(), widget.geometry()) for widget in labels] == captions
            capture(window, "Load-AfterNavigation", scale)
            navigated = camera(load_view)
            originally_expanded = window._load_viewer_expanded
            if not originally_expanded:
                window._toggle_load_viewer_expanded()
            QTest.qWait(50)
            assert window._load_viewer_expanded
            window._toggle_fullscreen()
            QTest.qWait(50)
            assert window.isFullScreen() and camera(load_view) == navigated
            window._toggle_fullscreen()
            if not originally_expanded:
                window._toggle_load_viewer_expanded()
            if scale == "1":
                from bridge_core import LoadCase, MEMBERS, MemberDistributedLoad, MemberPointLoad, NodalLoad
                fixture = LoadCase(id=98, name="Manual loads verification", category="User")
                member, node_i, _ = MEMBERS[0]
                fixture.nodal_loads.append(NodalLoad(node_i, fx=-12, my=5))
                fixture.distributed_loads.append(MemberDistributedLoad(member, "Y-", 4))
                fixture.point_loads.append(MemberPointLoad(member, 0.28, "Z+", 7))
                window.model.load_cases.append(fixture)
                window._rebuild_load_entries()
                window._populate_load_buttons()
                fixture_index = next(i for i, (_, entry) in enumerate(window.entries) if entry is fixture)
                window.show_load_bands_check.setChecked(True)
                window._on_load_selection_changed(fixture_index)
                assert window._current()[0] is fixture
                assert "Nodal couples" in window.load_view_legend.text()
                assert any("kN.m" in label for _, label, _ in load_view._labels)
                capture(window, "Manual", scale)
                from PyQt6.QtWidgets import QFileDialog
                exported = Path(folder) / "opengl-case-98.png"
                with patch.object(QFileDialog, "getSaveFileName", return_value=(str(exported), "PNG")):
                    window.save_png()
                from PyQt6.QtGui import QImage
                assert not QImage(str(exported)).isNull()
                print("Manual nodal force and couple, member point and distributed overlays and established PNG export passed.")
                window._on_load_selection_changed(1)
                window.model.load_cases.remove(fixture)
                window._rebuild_load_entries()
                window._populate_load_buttons()
                window.show_load_bands_check.setChecked(False)
                category = next(kind for kind, _ in window.entries if kind != "Load Case")
                before_switch = camera(load_view)
                window._switch_load_category(category)
                window._on_load_selection_changed(window._visible_entries[0])
                assert window._current()[1] is not None and camera(load_view) == before_switch
                capture(window, "Combination", scale)
                window._switch_load_category("Load Case")
                window._on_load_selection_changed(1)
                window.tabs.setCurrentWidget(window.tab_model)
                window._set_model_view_preset("Elevation")
                window._open_model_view_settings()
                dialog = window._model_view_dialog
                dialog.color_coding_combo.setCurrentText("By Section")
                dialog.preview_button.click()
                assert window.model_view_settings.color_coding == "By Section"
                QTest.qWait(60)
                capture(window, "Model-Settings", scale)
                dialog.cancel_button.click()
                assert window.model_view_settings.color_coding == "None"
                start = perf_counter()
                window._workspace_actions["Run Analysis"].trigger()
                assert window._analysis_state() == "current"
                assert len(window.results_by_case) == 9 and len(window.combination_analysis) == 26
                window.tabs.setCurrentWidget(window.tab_model)
                print(f"UI analysis and initial result refresh: {perf_counter() - start:.3f} s")
                window._apply_model_view_settings(replace(settings, show_reaction_arrows=True))
                timings = []
                for component in ("Axial", "Shear Local Y", "Shear Local Z",
                                  "Torsion Local X", "Moment Local Y", "Moment Local Z"):
                    start = perf_counter()
                    window._apply_results_view_settings(replace(window.results_view_settings, diagram=component))
                    segments = window._display_force_diagram_segments
                    assert sum(map(len, segments.values())) > 0, component
                    assert not view.grabFramebuffer().isNull()
                    timings.append((perf_counter() - start) * 1000)
                    capture(window, "Diagram-" + component.replace(" ", "-"), scale)
                    print(component, sum(map(len, segments.values())), "display segments")
                print("Six component scene update timings, ms (min/median/max):",
                      *(round(t, 2) for t in (min(timings), median(timings), max(timings))))
                window.deflected_shape_check.trigger()
                assert window._display_deflected_segments
                capture(window, "Deformed", scale)
                window._open_results_view_settings()
                result_dialog = window._results_view_dialog
                QTest.qWait(50)
                capture(window, "Results-Settings", scale)
                for component in ("Fx", "Fy", "Fz", "Mx", "My", "Mz"):
                    result_dialog.reaction_component_combo.setCurrentText(component)
                    result_dialog.preview_button.click()
                    assert component in window.model_view_summary.text()
                    if component.startswith("M"):
                        assert not window._model_arrow_segments()
                    else:
                        allowed = {"Fx": 0, "Fy": 2, "Fz": 1}[component]
                        for tail, tip, _ in window._model_arrow_segments():
                            mask = np.arange(3) != allowed
                            np.testing.assert_array_equal(np.subtract(tip, tail)[mask], (0.0, 0.0))
                result_dialog.cancel_button.click()
                assert window.results_view_settings.reaction_component == "All"
                window.param_temperature.setValue(16)
                assert window._analysis_state() == "stale"
                window.tabs.setCurrentWidget(window.tab_results)
                assert window._current_reactions is None
                window.tabs.setCurrentWidget(load_tab)
                window._skip_project_close_prompt = True
            scenario = window._current()
            load_view._report_failure("controlled rendering error")
            QTest.qWait(150)
            assert window._active_renderer == "Matplotlib"
            assert window._current() == scenario
            assert window.load_view_stack.currentWidget() is window.load_scroll
            assert "controlled rendering error" in window.statusBar().currentMessage()
            if scale == "1":
                capture(window, "Fallback", scale)
            window.close()


if __name__ == "__main__":
    import os
    scale = os.environ.get("QT_SCALE_FACTOR", "1")
    CAPTURES.mkdir(exist_ok=True)
    app = QApplication([])
    fixture_picking()
    bridge_workflow(scale)
    print(f"Scale {scale}: 16 fixture clicks, wireframe, shading, pan, camera, load overlays and fallback passed.")
