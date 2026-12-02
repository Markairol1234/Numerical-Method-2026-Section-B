"""Native Qt poster, navigation and close replay with private settings."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import phase10_native_probe as prior
from PyQt6.QtCore import QEvent, QPoint, QPointF, QSettings, QTimer, Qt
from PyQt6.QtGui import QPalette, QWheelEvent
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QFileDialog, QMessageBox, QTableView, QToolButton

import poster_publication as poster
from detail_dialogs import open_member


LEFT = Qt.MouseButton.LeftButton
MIDDLE = Qt.MouseButton.MiddleButton
NONE = Qt.KeyboardModifier.NoModifier
SHIFT = Qt.KeyboardModifier.ShiftModifier


def exercise_view(window, renderer, which):
    area = window.tab_model if which == "model" else window.tab_loads
    window.tabs.setCurrentWidget(area)
    QTest.qWait(180)
    view = (window._renderer_widgets["OpenGL"] if which == "model" else window._load_gl_view
            ) if renderer == "OpenGL" else (window.model_canvas if which == "model" else window.canvas)
    if renderer == "OpenGL":
        assert view.isValid()

    def camera():
        return window._renderer_camera(which, renderer)

    def drag(button, modifier=NONE):
        start = view.visibleRegion().boundingRect().center()
        end = start + QPoint(42, 17)
        QTest.mousePress(view, button, modifier, start)
        QTest.mouseMove(view, start + QPoint(20, 8), 45)
        QTest.mouseMove(view, end, 45)
        QTest.mouseRelease(view, button, modifier, end)

    def scroll(angle, pixel):
        center = view.visibleRegion().boundingRect().center()
        event = QWheelEvent(QPointF(center), QPointF(view.mapToGlobal(center)),
                            QPoint(0, pixel), QPoint(0, angle), Qt.MouseButton.NoButton,
                            NONE, Qt.ScrollPhase.ScrollUpdate, False)
        QApplication.sendEvent(view, event)

    window._fit_current_view()
    QTest.qWait(90)
    if renderer == "Matplotlib":
        # At fit the scrollbar extent may be zero on either axis.
        for _ in range(3):
            scroll(120, 0)
            QTest.qWait(70)
    selected = window._selected
    report = getattr(window, "_member_report", None)
    start = camera()
    drag(LEFT)
    rotated = camera()
    assert rotated[:2] != start[:2], (renderer, which, start, rotated)
    drag(MIDDLE if renderer == "OpenGL" else LEFT, NONE if renderer == "OpenGL" else SHIFT)
    panned = camera()
    assert panned[:3] == rotated[:3] and panned[3] != rotated[3], (renderer, which, rotated, panned)


    scroll(120, 0)
    QTest.qWait(70)
    wheeled = camera()
    scroll(0, 30)
    QTest.qWait(70)
    highres = camera()
    assert panned[2] < wheeled[2] < highres[2], (renderer, which, panned, wheeled, highres)
    assert window._selected == selected and getattr(window, "_member_report", None) is report
    assert report is None or not report.isVisible()
    point = view.visibleRegion().boundingRect().center()
    QTest.mousePress(view, LEFT, pos=point)
    QApplication.sendEvent(view, QEvent(QEvent.Type.WindowDeactivate))
    assert getattr(view, "_gesture_button", None) is None
    assert getattr(view, "_left_press_pos", None) is None
    QTest.mouseRelease(view, LEFT, pos=point + QPoint(30, 10))
    assert camera() == highres
    window._fit_current_view()
    QTest.qWait(90)
    print(f"{renderer} {which} state={window._analysis_state()} rotation {start[:2]}->{rotated[:2]}, "
          f"pan {rotated[3]}->{panned[3]}, wheel/pixel zoom {panned[2]:.3f}->{wheeled[2]:.3f}->{highres[2]:.3f}, "
          "selection preserved, deactivation reset and Fit All passed", flush=True)


def workflow(window, folder, captures):
    app = QApplication.instance()
    window.showMaximized()
    window.activateWindow()
    QTest.qWait(300)
    root = prior.ROOT
    assert poster.ROOT == root
    command = window.findChild(QToolButton, "WorkspaceCommands").menu()
    publication = next(item.menu() for item in command.actions() if item.text() == "Publication")
    menu = next(item.menu() for item in publication.actions() if item.text() == "A1 Academic Poster")
    menu.popup(command.parentWidget().mapToGlobal(QPoint(410, 70)))
    QTest.qWait(100)
    if captures:
        assert menu.grab().save(str(captures / "Group4B1-Poster-Menu.png"))
    menu.hide()
    actions = menu.actions()

    def poster_commands(label, launch=False):
        props = (window._analysis_state(), window._selected, window._active_renderer, window.isWindowModified(),
                 prior.core.fingerprint(prior.core.DATA_DIR), window._current_load_params())
        original = poster.QDesktopServices.openUrl
        with patch.object(poster.QDesktopServices, "openUrl", side_effect=original if launch else None,
                          return_value=True) as route:
            with patch.object(QMessageBox, "warning") as warning:
                for action, suffix in zip(actions, (".pdf", ".png")):
                    action.trigger()
                    assert Path(route.call_args.args[0].toLocalFile()) == (root / poster.POSTER).with_suffix(suffix)
                warning.assert_not_called()
        for selected, suffix in poster.FORMATS.items():
            target = folder / f"Poster 参考 {label}{suffix}"
            with patch.object(QFileDialog, "getSaveFileName", return_value=(str(target), selected)):
                actions[2].trigger()
            assert target.read_bytes() == (root / poster.POSTER).with_suffix(suffix).read_bytes()
        assert props == (window._analysis_state(), window._selected, window._active_renderer, window.isWindowModified(),
                         prior.core.fingerprint(prior.core.DATA_DIR), window._current_load_params())
        print(f"Poster PDF/PNG {label}: {'OS accepted Qt desktop requests' if launch else 'captured Qt local URLs'}, "
              "byte-identical copies and untouched project state", flush=True)

    poster_commands("before")
    if os.environ.get("FORTH_4B1_DISPOSABLE") == "1":
        assert prior.core.DATA_DIR != root / "model_data"
        assert window.param_temperature.value() == 21.0
        poster_commands("different project")
        assert window.close()
        return
    for renderer in ("OpenGL", "Matplotlib"):
        window._set_model_renderer(renderer)
        for which in ("model", "loads"):
            exercise_view(window, renderer, which)
    window.run_analysis()
    checks = [item.equilibrium for item in window.results_by_case.values()]
    checks.extend(window.model.combination_equilibrium.values())
    assert len(checks) == 35 and all(row.status == "pass" for row in checks)
    print("35 reference equilibrium checks passed", flush=True)
    poster_commands("solved", launch=os.environ.get("FORTH_4B1_OPEN_VIEWERS") == "1")
    window._on_load_selection_changed(1)
    window._workspace_actions["Nodes"].trigger()
    editor = window._live_project_editor
    for name, count in (("Nodes", 861), ("Members", 2008), ("Supports", 16), ("Materials", 1), ("Sections", 14)):
        editor.table_choice.setCurrentText(name)
        QTest.qWait(70)
        assert editor.table.model().rowCount() == count and editor.table.alternatingRowColors()
    columns = editor.row_model.fields
    for field in ("section_id", "name"):
        width = editor.table.columnWidth(columns.index(field))
        metrics = editor.table.fontMetrics()
        assert all(metrics.horizontalAdvance(row[field]) < width for row in editor.row_model.records)
    print("Five editor databases opened; full reference section identifiers and names visible", flush=True)
    if captures:
        assert editor.grab().save(str(captures / "Group4B1-Editor.png"))
    editor.close()
    assert window._live_project_editor is None
    open_member(window, member="M1", identity=("case", 1))
    assert window._member_report is not None
    window._member_report.close()
    assert not window._member_report.isVisible()
    # Member reports are retained as hidden windows for reuse.
    for renderer in ("Matplotlib", "OpenGL"):
        window._set_model_renderer(renderer)
        for which in ("model", "loads"):
            exercise_view(window, renderer, which)
    window.tabs.setCurrentWidget(window.tab_model)
    QTest.qWait(180)
    gl = window._renderer_widgets["OpenGL"]
    projected, _, visible = gl._project_points(gl._member_points.mean(axis=1))
    for xy, shown in zip(projected, visible, strict=True):
        if shown:
            point = QPoint(int(xy[0]), int(xy[1]))
            member = gl.pick_entity(point)
            if isinstance(member, str):
                QTest.mouseClick(gl, LEFT, pos=point)
                assert window._selected == member
                QTest.mouseDClick(gl, LEFT, pos=point)
                assert window._member_report.isVisible() and window._member_report.member.currentText() == member
                window._member_report.close()
                print(f"OpenGL click and double-click preserved member picking ({member})", flush=True)
                break
    else:
        raise AssertionError("No pickable OpenGL member in the fitted model")
    if os.environ.get("FORTH_4B1_TABLES") == "1":
        audit_tables(window)
    from result_spreadsheet import NODAL
    window.tabs.setCurrentWidget(window.tab_results)
    window._open_result_spreadsheet(NODAL)
    result_sheet = window._result_sheet
    assert result_sheet.isVisible() and result_sheet.table.model().rowCount() == 861
    window.param_temperature.setValue(window.param_temperature.value() + 1)
    assert window._analysis_state() == "stale"
    poster_commands("edited")
    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Cancel):
        assert not window.close()
    with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Discard):
        assert window.close()


def audit_tables(window):
    from analysis_summary import show_analysis_summary, show_model_diagnostics
    from benchmark_inspection import BenchmarkDialog
    from detail_dialogs import QuantityDialog

    def check(label, tables):
        assert tables and all(table.model() is not None for table in tables)
        for table in tables:
            palette = table.viewport().palette()
            group = QPalette.ColorGroup.Active
            role = QPalette.ColorRole
            colors = tuple(palette.color(group, item).name()
                           for item in (role.Text, role.Base, role.AlternateBase, role.Highlight, role.HighlightedText))
            print(f"{label}: {table.model().rowCount()} rows; Qt palette {colors}", flush=True)
            assert colors[0] not in colors[1:3] and colors[3] != colors[4]

    for table, label in ((window.validation_table, "Load validation"), (window.combination_table, "Combinations"),
                         (window.reaction_table, "Reactions"), (window.member_force_table, "Member forces")):
        check(label, [table])
    from result_spreadsheet import NODAL
    window._open_result_spreadsheet(NODAL)
    check("Result spreadsheet", [window._result_sheet.table])
    window._result_sheet.close()

    open_member(window, member="M1", identity=("case", 1))
    report = window._member_report
    check("Member Detail station and extrema", report.findChildren(QTableView))
    report.close()

    def close_modal(label):
        dialog = QApplication.activeModalWidget()
        try:
            check(label, dialog.findChildren(QTableView))
        finally:
            dialog.accept()

    for label, command in (("Governing response", show_analysis_summary), ("Model Diagnostics", show_model_diagnostics)):
        QTimer.singleShot(0, lambda current=label: close_modal(current))
        command(window)
    quantity = QuantityDialog(window)
    quantity.show()
    check("Material Take-Off", quantity.findChildren(QTableView))
    quantity.close()
    benchmark = BenchmarkDialog(window)
    benchmark.show()
    check("Independent benchmark", benchmark.findChildren(QTableView))
    benchmark.run.click()
    for _ in range(180):
        if benchmark.output is None:
            break
        QTest.qWait(100)
    assert benchmark.walkthrough.isEnabled()
    QTimer.singleShot(0, lambda: close_modal("Numerical matrix"))
    benchmark.walkthrough.click()
    benchmark.close()


def run():
    app = QApplication([])
    app.setStyle("Fusion")
    errors = []
    captures = os.environ.get("FORTH_4B1_CAPTURES")
    with TemporaryDirectory(prefix="Forth 参考 ") as temporary:
        folder = Path(temporary)
        settings = QSettings(str(folder / "settings.ini"), QSettings.Format.IniFormat)
        with patch("bridge_app.QSettings", return_value=settings), patch(
            "structural_workspace.QSettings", return_value=settings
        ), patch("detail_dialogs.QSettings", return_value=settings):
            window = prior.gui.SolverApp()

            def exercise():
                try:
                    workflow(window, folder, Path(captures) if captures else None)
                    def watch_close():
                        errors.append(AssertionError("The Qt loop did not exit after the normal close request"))
                        app.exit(1)
                    QTimer.singleShot(3000, watch_close)
                except BaseException as error:
                    errors.append(error)
                    app.exit(1)

            QTimer.singleShot(0, exercise)
            code = app.exec()
        if errors:
            raise errors[0]
        assert not window.isVisible()
        print(f"pid={os.getpid()} normal shutdown exit={code}", flush=True)
        return code


if __name__ == "__main__":
    raise SystemExit(run())
