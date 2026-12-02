"""Native closeout for editable and computed spreadsheet operations."""
import csv
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from project_workspace import ProjectWorkspace, revision


def main():
    from PyQt6.QtCore import QItemSelectionModel, QSettings, QTimer, Qt
    from PyQt6.QtTest import QTest
    from PyQt6.QtWidgets import (QApplication, QComboBox, QDialogButtonBox, QFileDialog,
                                 QFormLayout, QLineEdit, QMessageBox, QToolButton)
    from bridge_app import SolverApp
    from manual_load_sheet import ManualLoadSheet, SHEETS
    from project_editor_dialog import ProjectEditor
    from result_spreadsheet import NODAL, SUPPORT, ENDS, STATIONS

    app = QApplication([])
    project = Path(os.environ["FORTH_BRIDGE_MODEL_DATA"])
    output = project.parent
    prefs = QSettings(str(output / "ui.ini"), QSettings.Format.IniFormat)
    with patch("structural_workspace.QSettings", return_value=prefs):
        window = SolverApp()
    window.showMaximized()
    app.processEvents()
    window.tabs.setCurrentWidget(window.tab_model)

    workbook = ProjectWorkspace.open(project)
    editor = ProjectEditor(workbook, window)
    editor.show()
    fixtures = (
        ("Nodes", "1", "99001", "geometry_status", "Audit Node"),
        ("Members", "1", "99001", "group", "DECK_CHORD"),
        ("Supports", "638", "1", "notes", "Audit Support"),
        ("Materials", "BridgeSteel", "AuditMaterial", "notes", "Audit Material"),
        ("Sections", "MAIN_TOWER_LEG", "AuditSection", "notes", "Audit Section"),
    )
    def select_id(identifier):
        model = editor.table_proxy
        index = next(i for i in range(model.rowCount()) if model.index(i, 0).data() == identifier)
        editor.table.selectRow(index)

    def fill_form(values):
        dialog = app.activeModalWidget()
        if dialog is None:
            raise AssertionError("No active record editor")
        form = dialog.findChild(QFormLayout)
        assert form is not None
        fields = {form.itemAt(i, QFormLayout.ItemRole.LabelRole).widget().text():
                  form.itemAt(i, QFormLayout.ItemRole.FieldRole).widget()
                  for i in range(form.rowCount() - 1)}
        first = next(iter(values))
        fields[first].setFocus()
        for label, value in values.items():
            widget = fields[label]
            if isinstance(widget, QComboBox):
                widget.setCurrentText(value)
            else:
                widget.setText(value)
        start = window._viewer_mode
        for key in (Qt.Key.Key_Q, Qt.Key.Key_W, Qt.Key.Key_R, Qt.Key.Key_E, Qt.Key.Key_F11):
            # Use a line edit for keys, then restore the intended value.
            line = next(widget for widget in fields.values() if isinstance(widget, QLineEdit))
            line.setFocus()
            QTest.keyClick(line, key)
        assert window._viewer_mode == start and not window.isFullScreen()
        for label, value in values.items():
            if isinstance(fields[label], QLineEdit):
                fields[label].setText(value)
        for label, widget in fields.items():
            if label not in values and isinstance(widget, QLineEdit):
                widget.setText(original.get(label, ""))
        dialog.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Ok).click()

    for label, source, identifier, editable_field, value in fixtures:
        editor.table_choice.setCurrentText(label)
        kind = editor.kind
        key = workbook.headers[kind][0]
        original = next(row.copy() for row in workbook.rows[kind] if row[key] == source)
        editor.search.setText(source)
        select_id(source)
        with patch.object(QApplication, "clipboard") as clipboard:
            editor.copy_rows()
        copied = list(csv.reader(clipboard.return_value.setText.call_args.args[0].splitlines(), delimiter="\t"))
        assert copied[0][0] == key and copied[1][0] == source
        with patch.object(QMessageBox, "information") as message:
            editor.inspect()
        assert source in message.call_args.args[2]
        target = output / f"{label}-export.csv"
        with patch.object(QFileDialog, "getSaveFileName", return_value=(str(target), "")):
            editor.export_table()
        with target.open(newline="", encoding="utf-8") as stream:
            assert next(row for row in csv.DictReader(stream) if row[key] == source) == original
        invalid = copied[1].copy()
        invalid[0] = "different-id"
        before = list(workbook.rows[kind])
        with patch.object(QMessageBox, "warning") as warning, patch.object(QApplication, "clipboard") as clipboard:
            clipboard.return_value.text.return_value = "\t".join(invalid)
            editor.paste_rows()
            warning.assert_called_once()
        assert workbook.rows[kind] == before
        editor.search.clear()
        select_id(source)
        def complete():
            try:
                fill_form({key: identifier})
            except BaseException as error:
                errors.append(error)
                app.activeModalWidget().reject()
        errors = []
        QTimer.singleShot(0, complete)
        editor.duplicate()
        if errors:
            raise errors[0]
        assert any(row[key] == identifier for row in workbook.rows[kind])
        select_id(identifier)
        data = next(row.copy() for row in workbook.rows[kind] if row[key] == identifier)
        data[editable_field] = value
        from io import StringIO
        payload = StringIO()
        csv.writer(payload, delimiter="\t").writerow([data[field] for field in workbook.headers[kind]])
        with patch.object(QApplication, "clipboard") as clipboard:
            clipboard.return_value.text.return_value = payload.getvalue()
            editor.paste_rows()
        select_id(identifier)
        with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Yes):
            editor.delete()
        assert all(row[key] != identifier for row in workbook.rows[kind])
        assert workbook.rows[kind] == before
        print(f"{label}: filtered copy/CSV, inspect, invalid paste rollback, Duplicate form, valid Paste and Delete.", flush=True)
    assert editor.save()
    assert ProjectWorkspace.open(project).rows == workbook.rows
    editor.reject()

    for name in SHEETS:
        dialog = ManualLoadSheet(ProjectWorkspace.open(project), name, window)
        assert dialog.proxy.rowCount() == 0 and not dialog.assignments
    print("All three manual load sheets preserve the empty original configuration.", flush=True)
    window.tabs.setCurrentWidget(window.tab_model)
    window.model_canvas.setFocus()
    window._workspace_actions["Run Analysis"].trigger()
    assert window._analysis_state() == "current"
    before = window._result_provenance()
    for name in (NODAL, SUPPORT, ENDS, STATIONS):
        window._workspace_actions[name].trigger()
        sheet = window._result_sheet
        assert sheet.metadata["analysis_revision"] == before["analysis_revision"]
        assert sheet.metadata["project"] == str(project)
        view = sheet.proxy
        sheet.table.sortByColumn(1, Qt.SortOrder.AscendingOrder)
        entity = view.index(0, 0).data()
        sheet.search.setText(entity)
        assert view.rowCount() > 0
        sheet.table.selectionModel().select(view.index(0, 0),
            QItemSelectionModel.SelectionFlag.ClearAndSelect | QItemSelectionModel.SelectionFlag.Rows)
        assert sheet.table.selectionModel().selectedRows(), name
        with patch.object(QApplication, "clipboard") as clipboard:
            sheet.copy.click()
        payload = clipboard.return_value.setText.call_args.args[0]
        source = sheet.rows.rows[view.mapToSource(view.index(0, 0)).row()]
        assert next(csv.reader(payload.splitlines()[1:], delimiter="\t"))[0] == source[0]
        sheet.select_row(view.index(0, 0))
        assert window._selected == (int(source[0][1:]) if name in (NODAL, SUPPORT) else source[0])
        dest = output / f"{name}-results.csv"
        sheet.write_csv(dest)
        with dest.open(encoding="utf8", newline="") as stream:
            header, first, *_ = list(csv.reader(stream))
        assert first[:len(source)] == list(map(str, source))
        assert header[-len(sheet.metadata):] == list(sheet.metadata)
        assert not sheet.rows.flags(sheet.rows.index(0, 0)) & Qt.ItemFlag.ItemIsEditable
        sheet.search.clear()
        print(f"{name}: filter, sort, selection, full-precision copy/CSV, provenance and read-only flags.", flush=True)
    sheet.close()
    window.tabs.setCurrentWidget(window.tab_combo)
    assert window.combination_table.rowCount() == 30
    assert "C" in window.combination_table.item(0, 3).text()
    window.tabs.setCurrentWidget(window.tab_valid)
    destination = output / "validation-audit.csv"
    with patch.object(QFileDialog, "getSaveFileName", return_value=(str(destination), "")), patch.object(
            QMessageBox, "information"):
        window.validation_export_button.click()
    assert len(list(csv.reader(destination.open(encoding="utf8")))) == 10
    print("Combination definitions and factors, plus nine validation CSV rows verified.", flush=True)
    assert window._result_provenance() == before
    window.close()


if __name__ == "__main__":
    if os.environ.get("FORTH_PHASE7_CLOSEOUT_CHILD"):
        main()
    else:
        import subprocess
        original = ROOT / "model_data"
        before = revision(original)
        with TemporaryDirectory() as folder:
            project = Path(folder) / "disposable"
            ProjectWorkspace.open(original).save(project)
            subprocess.run([sys.executable, "-B", __file__], check=True, timeout=145,
                env={**os.environ, "FORTH_BRIDGE_MODEL_DATA": str(project), "FORTH_PHASE7_CLOSEOUT_CHILD": "1"})
        assert revision(original) == before
