"""Exercise application startup and review windows without writing model data."""
from pathlib import Path
import sys
from time import monotonic
from unittest.mock import patch

from PyQt6.QtCore import QPoint, QRect, Qt, QTimer
from PyQt6.QtGui import QFont
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QDialog, QInputDialog, QPushButton, QTabWidget, QTableView, QTableWidget, QToolButton

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import academic_help
import analysis_inspection
import analysis_summary
import bridge_app
import publication_dialogs
import steel_assessment_dialog
from benchmark_inspection import BenchmarkDialog
from benchmark_matrix_dialog import matrix_dialog
from benchmark_walkthrough import capture_fixture
from calculation_package import ReportOptions
from coordinate_drawing import CoordinateNodeDialog
from custom_section_designer import CustomSectionDialog
from detail_dialogs import MemberDialog, QuantityDialog
from manual_load_sheet import ManualLoadSheet, SHEETS
from project_editor_dialog import ProjectEditor, edit_project_loads
from project_workspace import ProjectWorkspace
from reference_library import ReferenceLibraryDialog
from result_envelope_dialog import ResultEnvelopeDialog
from result_spreadsheet import ResultSpreadsheet
from solver_benchmarks import run_benchmarks
from strux_ui import DARK_STYLESHEET, STYLESHEET


def inspect(app):
    window = next(w for w in app.topLevelWidgets() if isinstance(w, bridge_app.SolverApp))
    assert app.styleSheet() == (DARK_STYLESHEET if app.property("struxTheme") == "Dark" else STYLESHEET)
    assert app.font().family() == "Segoe UI" and app.font().pointSize() == 10
    viewport_sizes = ((1440, 900), (1024, 768))
    window.show()
    for width, height in viewport_sizes:
        window.resize(width, height)
        for index in range(window.tabs.count()):
            window.tabs.setCurrentIndex(index)
            app.processEvents()
            assert window.tabs.currentWidget().isVisible()
        print(f"Workspace: requested {width}x{height}, actual {window.width()}x{window.height()}", flush=True)

    ribbon = window.findChild(QTabWidget, "StructuralRibbon")
    for width in (1440, 1024, 760):
        window.resize(width, 900)
        heights = set()
        tile_sizes = set()
        for index in range(ribbon.count()):
            ribbon.setCurrentIndex(index)
            app.processEvents()
            tabs = ribbon.tabBar()
            assert tabs.rect().contains(tabs.tabRect(index)), ribbon.tabText(index)
            page = ribbon.currentWidget()
            heights.add(page.height())
            for command in page.findChildren(QToolButton):
                tile_sizes.add((command.width(), command.height()))
                assert page.rect().contains(command.geometry()), (
                    ribbon.tabText(index), command.text(), command.geometry().getRect(), page.width())
                assert command.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonTextUnderIcon
                assert not command.icon().isNull() and command.accessibleDescription()
                assert max(map(command.fontMetrics().horizontalAdvance, command.text().splitlines())) <= 88
        assert len(heights) == len(tile_sizes) == 1
        print(f"All {ribbon.count()} ribbon tabs fit at {window.width()}px with uniform tiles {tile_sizes.pop()}.",
              flush=True)
    window.resize(1024, 768)
    drawing_index = next(i for i in range(ribbon.count()) if ribbon.tabText(i) == "Drawing")
    ribbon.setCurrentIndex(drawing_index)
    window.tabs.setCurrentWidget(window.tab_model)
    app.processEvents()
    for label in ("Draw Line on Model", "Insert Shape"):
        action = window._workspace_actions[label]
        assert any(tool.isVisible() and tool.defaultAction() is action
                   for tool in ribbon.currentWidget().findChildren(QToolButton))
        assert any(tool.isVisible() and tool.defaultAction() is action
                   for tool in window.tab_model.findChildren(QToolButton))
    with patch.object(QInputDialog, "getItem", return_value=("Triangle", True)), patch.object(window, "_edit_project") as edit:
        window._workspace_actions["Insert Shape"].trigger()
        edit.assert_called_once_with(table="Draw Triangle")
    if "--capture-member" in sys.argv:
        assert window.menuWidget().grab().save(str(Path(__file__).with_name("drawing_commands_visible.png")))
    if "--capture-ribbon" in sys.argv:
        ribbon.setCurrentIndex(next(i for i in range(ribbon.count()) if ribbon.tabText(i) == "Spreadsheets"))
        app.processEvents()
        assert window.menuWidget().grab().save(str(Path(__file__).with_name("ribbon_uniform_tiles_1024.png")))
    window.tabs.setCurrentWidget(window.tab_results)
    ribbon.setCurrentIndex(next(i for i in range(ribbon.count()) if ribbon.tabText(i) == "View"))
    app.processEvents()
    from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
    render_button = next(tool for tool in ribbon.currentWidget().findChildren(QToolButton)
                         if tool.accessibleName() == "Architectural Render")
    presentation = window._model_presentation
    render_button.click()
    app.processEvents()
    render = window._architectural_render
    assert render.isVisible()
    axes = render.findChild(FigureCanvasQTAgg).figure.axes[0]
    assert axes.name == "3d" and len(axes.collections) >= 2
    axes.view_init(elev=60, azim=20)
    controls = {tool.text(): tool for tool in render.findChildren(QToolButton)}
    controls["Zoom In"].click()
    controls["Pan"].click()
    assert controls["Pan"].isChecked()
    controls["Rotate"].click()
    controls["Reset Camera"].click()
    assert (axes.elev, axes.azim) == (14, -72)
    render_button.click()
    assert window._architectural_render is render
    render.close()
    assert window._architectural_render is None
    assert presentation == window._model_presentation and window.tabs.currentWidget() is window.tab_results
    print("Architectural Render opened from the View ribbon; zoom and pan activated.", flush=True)
    popout = next(tool for tool in ribbon.currentWidget().findChildren(QToolButton)
                  if tool.accessibleName() == "Pop Out Model")
    assert popout.isVisible()
    model_view = window.model_view_stack
    splitter = model_view.parentWidget()
    popout.click()
    app.processEvents()
    assert window._model_popup.isVisible() and model_view.parentWidget() is window._model_popup
    assert window.tabs.currentWidget() is window.tab_results
    window._model_popup.close()
    app.processEvents()
    assert model_view.parentWidget() is splitter
    for table in (window.member_force_table, window.reaction_table, window.selected_member_table):
        assert table.verticalScrollBarPolicy() == Qt.ScrollBarPolicy.ScrollBarAsNeeded
        assert table.horizontalScrollBarPolicy() == Qt.ScrollBarPolicy.ScrollBarAsNeeded
    window.results_pages.show()
    window.results_pages.setCurrentIndex(1)
    window.member_force_table.setRowCount(100)
    app.processEvents()
    window.member_force_table.scrollToBottom()
    bar = window.member_force_table.verticalScrollBar()
    assert bar.isVisible() and bar.value() == bar.maximum() > 0
    window.member_force_table.setRowCount(0)
    window.results_pages.hide()
    print("Model pop-out and redock and Results scrolling passed.", flush=True)

    if "--capture" in sys.argv:
        window.resize(*viewport_sizes[0])
        window.tabs.setCurrentIndex(0)
        app.processEvents()
        assert window.grab().save(str(Path(__file__).with_name("global_ui_after.png")))

    verified = []

    def check(dialog):
        dialog.show()
        from member_report_overview import OverviewScrollArea
        title = dialog.windowTitle()
        member_report = title.startswith("Member Detail Report")
        compact = member_report or title in {"Academic Steel Assessment", "Structural Drawings"}
        sizes = viewport_sizes + (((760, 540),) if compact else ())
        for width, height in sizes:
            dialog.resize(width, height)
            app.processEvents()
            assert dialog.isVisible()
            assert dialog.width() <= width and dialog.height() <= height, (
                dialog.windowTitle(), dialog.size(), width, height)
            assert dialog.font().family() == "Segoe UI"
            for table in dialog.findChildren(QTableView):
                header = table.horizontalHeader().font()
                assert header.pointSize() == 10 and header.weight() == QFont.Weight.DemiBold, dialog.windowTitle()
            if compact:
                for button in dialog.findChildren(QPushButton):
                    if button.isVisible():
                        assert dialog.rect().contains(QRect(button.mapTo(dialog, QPoint()), button.size())), button.text()
                table = dialog.findChild(QTableWidget)
                if table is not None:
                    table.scrollToBottom()
                    row = table.visualItemRect(table.item(table.rowCount() - 1, 0))
                    assert 0 <= row.top() <= row.bottom() < table.viewport().height()
                    table.scrollToTop()
                if member_report:
                    assert dialog.tabs.tabText(1) == "Properties"
                    for index in range(dialog.tabs.count()):
                        overview = dialog.tabs.widget(index)
                        if not isinstance(overview, OverviewScrollArea):
                            continue
                        dialog.tabs.setCurrentIndex(index)
                        app.processEvents()
                        bar = overview.verticalScrollBar()
                        assert bar.maximum() == 0 or bar.isVisible()
                        bar.setValue(bar.maximum())
                        app.processEvents()
                        bottom = overview.widget().layout().itemAt(overview.widget().layout().count() - 2).widget()
                        assert bottom.mapTo(overview.viewport(), QPoint()).y() + bottom.height() <= overview.viewport().height()
                        bar.setValue(0)
                    dialog.tabs.setCurrentIndex(0)
        if (compact and "--capture-dialogs" in sys.argv) or (member_report and "--capture-member" in sys.argv):
            target = ("member_detail_tabs_760.png" if member_report else
                      "assessment_layout_760.png" if title.startswith("Academic") else "drawing_layout_760.png")
            app.processEvents()
            assert dialog.grab().save(str(Path(__file__).with_name(target)))
        print(f"Opened: {title}; minimum observed size {dialog.width()}x{dialog.height()}", flush=True)
        verified.append(title)
        dialog.hide()
        return QDialog.DialogCode.Rejected

    import bridge_core as core
    workspace = ProjectWorkspace.open(core.DATA_DIR)
    with patch.object(QDialog, "exec", check):
        for callback in (
            window._show_welcome, window._show_controls_dialog,
            window._inspect_applied_loads,
            lambda: edit_project_loads(workspace, window),
            window._open_model_view_settings, window._open_results_view_settings,
            lambda: academic_help.about_dialog(window).exec(),
            lambda: analysis_inspection.show_numerical_method(window),
            lambda: analysis_summary.show_analysis_summary(window),
            lambda: analysis_summary.show_model_diagnostics(window),
            lambda: publication_dialogs.configure_report(window),
            lambda: steel_assessment_dialog.show_assessment(window),
        ):
            callback()
            for dialog in app.topLevelWidgets():
                if isinstance(dialog, QDialog) and dialog.isVisible():
                    check(dialog)
        for build in (
            lambda: BenchmarkDialog(window),
            lambda: CoordinateNodeDialog(window),
            lambda: CustomSectionDialog(window, window.unit_system),
            lambda: ResultEnvelopeDialog(window),
            lambda: ResultSpreadsheet(window),
            lambda: QuantityDialog(window),
            lambda: publication_dialogs.DrawingDialog(window),
        ):
            check(build())
        editor = ProjectEditor(workspace, window)
        check(editor)
        editor._edit_form(workspace.rows[editor.kind][0], 0)
        reference = ReferenceLibraryDialog(window)
        check(reference)
        reference._browse_source_sheets()
        reference.shape_table.setCurrentIndex(reference.shape_table.model().index(0, 0))
        with patch.object(QInputDialog, "getItem", side_effect=lambda *args: (args[3][0], True)):
            reference._compare_shapes()
        member = MemberDialog(window, next(iter(core.MEMBER_GROUPS)))
        check(member)
        member.scope.setCurrentText("Choose Scenarios…")
        for sheet in SHEETS:
            dialog = ManualLoadSheet(workspace, sheet, window)
            check(dialog)
            dialog.form(None)
    print(f"Dialog checks: {len(verified)}", flush=True)
    if "--solved" in sys.argv:
        fixtures = {}
        benchmarks = run_benchmarks(lambda name, *args: fixtures.update({name: capture_fixture(*args)}))
        assert all(row.passed for row in benchmarks)
        check(matrix_dialog(window, "portal-lateral", fixtures["portal-lateral"]))
        window.run_analysis()
        assert window._analysis_state() == "current"
        ribbon.setCurrentIndex(next(i for i in range(ribbon.count()) if ribbon.tabText(i) == "Results"))
        result_tables = next(tool for tool in ribbon.currentWidget().findChildren(QToolButton)
                             if tool.accessibleName() == "Result Tables")
        sheets_menu = result_tables.menu()
        sheet_choices = sheets_menu.actions()
        assert result_tables.isVisible() and len(sheet_choices) == 4
        for choice in sheet_choices:
            QTimer.singleShot(0, lambda action=choice: QTest.mouseClick(
                sheets_menu, Qt.MouseButton.LeftButton,
                pos=sheets_menu.actionGeometry(action).center()))
            result_tables.click()
            app.processEvents()
            assert window._result_sheet.isVisible() and window._result_sheet.kind.currentText() == choice.text()
            window._result_sheet.close()
        print("All four Result Tables menu entries opened the matching spreadsheet.", flush=True)
        window.tabs.setCurrentWidget(window.tab_results)
        window.results_pages.setCurrentIndex(1)
        window._pop_out_model()
        app.processEvents()
        table = window.member_force_table
        assert table.rowCount() == len(core.MEMBERS)
        table.scrollToBottom()
        assert table.verticalScrollBar().value() == table.verticalScrollBar().maximum() > 0
        member = table.item(table.rowCount() - 1, 0).text()
        table.cellClicked.emit(table.rowCount() - 1, 0)
        assert window._selected == member and window._model_popup.isVisible()
        check(MemberDialog(window, member))
        window._model_popup.close()
        options = ReportOptions(sections=("Governing force envelopes",))
        assert publication_dialogs.recover_report_envelopes(window, options)
        print(f"Solved Results, {len(benchmarks)} benchmark checks, and report envelope recovery passed.", flush=True)
    if "--native-renderer" in sys.argv:
        window.tabs.setCurrentWidget(window.tab_model)
        window._set_model_renderer("OpenGL")
        window._draw_model()
        app.processEvents()
        assert window._active_renderer == "OpenGL"
        gl = window._renderer_widgets["OpenGL"]

        def check_framebuffer(stage):
            # Native window exposure after reparenting is asynchronous on Windows.
            deadline = monotonic() + 3
            while monotonic() < deadline:
                app.processEvents()
                if gl.isVisible() and gl.isValid() and not gl.grabFramebuffer().isNull():
                    return
                QTest.qWait(20)
            raise AssertionError(f"{stage}: OpenGL framebuffer unavailable "
                                 f"(visible={gl.isVisible()}, valid={gl.isValid()}, size={gl.size()})")

        check_framebuffer("Docked on Model")
        for _ in range(3):
            window.tabs.setCurrentWidget(window.tab_results)
            window._pop_out_model()
            check_framebuffer("Popped out from Results")
            window._model_popup.close()
            window.tabs.setCurrentWidget(window.tab_model)
            check_framebuffer("Returned to Model")
        print("Native OpenGL framebuffer passed through three pop-out and redock cycles.", flush=True)
    window._skip_project_close_prompt = True
    window.close()
    return 0


if __name__ == "__main__":
    with patch.object(bridge_app, "_install_exception_hook"), patch.object(QApplication, "exec", inspect):
        bridge_app.main()
