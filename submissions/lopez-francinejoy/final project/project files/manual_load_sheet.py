"""Validated spreadsheet editing of the existing manual load configuration."""
import csv
from io import StringIO

from PyQt6.QtCore import Qt, QSortFilterProxyModel
from PyQt6.QtWidgets import (
    QApplication, QComboBox, QDialog, QDialogButtonBox, QFileDialog, QHBoxLayout,
    QLabel, QLineEdit, QMessageBox, QPushButton, QTableView, QVBoxLayout,
)

from load_configuration import CONFIG_KEYS, LOAD_KINDS
from engineering_units import ENGLISH, METRIC, base_value, display_unit, display_value
from project_workspace import check_export_destination
from result_spreadsheet import ResultRows
from inspection_tables import PagedTableView


SHEETS = {"Manual Nodal Loads": ("nodal_force", "nodal_moment"),
          "Member Point Loads": ("member_point",),
          "Member Distributed Loads": ("member_uniform",)}
COLUMNS = ("Case ID", "Case Name", "Kind", "Target", "Direction", "Magnitude", "Unit", "Station (0–1)")


def configuration_rows(settings):
    return [(case["id"], case["name"], load["kind"], str(load["target"]), load["direction"],
             load["value"], LOAD_KINDS[load["kind"]], load.get("position", ""))
            for case in settings.get("manual_cases", ()) for load in case["loads"]]


def configuration_from_rows(rows, previous):
    cases = {}
    for identifier, name, kind, target, direction, value, unit, position in rows:
        identifier = int(identifier)
        if kind not in LOAD_KINDS or unit != LOAD_KINDS[kind]:
            raise ValueError("Check load kind and its required unit.")
        case = cases.setdefault(identifier, {"id": identifier, "name": name, "loads": []})
        if name != case["name"]:
            raise ValueError(f"Case {identifier} has conflicting names.")
        load = {"kind": kind, "target": int(str(target).removeprefix("N")) if kind.startswith("nodal") else target,
                "value": float(value), "direction": direction}
        if kind == "member_point":
            load["position"] = float(position)
        elif position != "":
            raise ValueError("Only a point load has a station fraction.")
        case["loads"].append(load)
    return {**previous, "manual_cases": list(cases.values())}


def apply_rows(workspace, rows, previous):
    workspace.set_load_configuration(configuration_from_rows(rows, previous))


def paste_rows(existing, positions, pasted, kinds):
    if pasted and tuple(pasted[0]) == COLUMNS:
        pasted = pasted[1:]
    if not pasted or (positions and len(positions) != len(pasted)):
        raise ValueError("Paste one row per selected row, or clear selection to append rows.")
    for row in pasted:
        if len(row) != len(COLUMNS) or row[2] not in kinds:
            raise ValueError("Paste the eight spreadsheet columns with a load kind supported by this sheet.")
    result = list(existing)
    if positions:
        for index, row in zip(positions, pasted, strict=True):
            result[index] = tuple(row)
    else:
        result.extend(map(tuple, pasted))
    return result


class ManualLoadSheet(QDialog):
    def __init__(self, workspace, kind, parent, *, embedded=False):
        super().__init__(parent)
        self.workspace = workspace
        self.unit_system = getattr(parent, "unit_system", METRIC)
        self.previous = {key: workspace.settings[key] for key in CONFIG_KEYS if key in workspace.settings}
        self.assignments = configuration_rows(self.previous)
        self.kinds = tuple(LOAD_KINDS) if embedded else SHEETS[kind]
        self.embedded = embedded
        if embedded:
            self.setWindowFlags(Qt.WindowType.Widget)
        self.setWindowTitle(kind)
        self.resize(950, 540)
        layout = QVBoxLayout(self)
        label = QLabel("Use case IDs of 100 or greater. Direction supplies the sign. Position is measured from member end i. Apply validates all sheets and combinations.")
        label.setWordWrap(True)
        layout.addWidget(label)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Filter by Case or Target")
        layout.addWidget(self.search)
        self.model = ResultRows(self)
        self.proxy = QSortFilterProxyModel(self)
        self.proxy.setSourceModel(self.model)
        self.proxy.setFilterKeyColumn(-1)
        self.proxy.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.proxy.setSortRole(Qt.ItemDataRole.UserRole)
        self.table = PagedTableView(self.proxy, layout, 0, select_first=False)
        self.table.horizontalHeader().setTextElideMode(Qt.TextElideMode.ElideNone)
        self.table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self.table.setSortingEnabled(True)
        self.table.setSelectionMode(QTableView.SelectionMode.ExtendedSelection)
        self.search.textChanged.connect(self.proxy.setFilterFixedString)
        self.search.textChanged.connect(lambda: self.table.set_page(0))
        self.table.doubleClicked.connect(self.edit)
        buttons = QHBoxLayout()
        for name, command in (("Add", self.add), ("Edit", self.edit), ("Delete", self.delete), ("Duplicate", self.duplicate),
                              ("Copy", self.copy), ("Paste", self.paste), ("Export CSV", self.export)):
            button = QPushButton(name)
            button.clicked.connect(command)
            buttons.addWidget(button)
        layout.addLayout(buttons)
        if not embedded:
            footer = QDialogButtonBox(QDialogButtonBox.StandardButton.Apply | QDialogButtonBox.StandardButton.Cancel)
            footer.button(QDialogButtonBox.StandardButton.Apply).clicked.connect(self.apply)
            footer.rejected.connect(self.reject)
            layout.addWidget(footer)
        self.refresh()

    def refresh(self):
        self.indices = [i for i, row in enumerate(self.assignments) if row[2] in self.kinds]
        headings = ("Case ID", "Case Name", *COLUMNS[2:])
        self.model.replace(headings, tuple(self.display_assignment(self.assignments[i]) for i in self.indices))

    def display_assignment(self, row):
        unit = row[6]
        return (*row[:5], display_value(row[5], unit, self.unit_system),
                display_unit(unit, self.unit_system), row[7])

    def selected(self):
        return [self.indices[self.table.pages.original_row(index)]
                for index in sorted(self.table.selectionModel().selectedRows(), key=lambda index: index.row())]

    def add(self):
        self.form(None)

    def edit(self):
        selected = self.selected()
        if len(selected) == 1:
            self.form(selected[0])

    def duplicate(self):
        selected = self.selected()
        if len(selected) == 1:
            self.form(None, template=self.assignments[selected[0]])

    def form(self, index, *, template=None):
        from PyQt6.QtWidgets import QFormLayout

        dialog = QDialog(self)
        dialog.setWindowTitle(f"{'Add' if index is None else 'Edit'} Load Assignment")
        layout = QFormLayout(dialog)
        original = self.assignments[index] if index is not None else (template or (100, "", self.kinds[0], "", "Y-", "", "", ""))
        presented = self.display_assignment(original) if index is not None or template is not None else original
        fields = []
        for i, (label, value) in enumerate(zip(COLUMNS, presented, strict=True)):
            if i == 6:
                field = QLabel()
            elif i in (2, 4):
                field = QComboBox()
                field.addItems(self.kinds if i == 2 else [axis+sign for axis in "XYZ" for sign in "+-"])
                field.setCurrentText(value)
            else:
                field = QLineEdit(str(value))
            fields.append(field)
            layout.addRow(label, field)
        def update_unit():
            kind = fields[2].currentText()
            fields[6].setText(display_unit(LOAD_KINDS[kind], self.unit_system))
            fields[7].setEnabled(kind == "member_point")
        fields[2].currentTextChanged.connect(update_unit)
        update_unit()
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        def accept_form():
            try:
                int(fields[0].text())
                float(fields[5].text())
                if fields[7].isEnabled():
                    float(fields[7].text())
            except ValueError:
                QMessageBox.warning(dialog, "Manual load", "Enter a valid case ID, magnitude and applicable position.")
                return
            dialog.accept()
        buttons.accepted.connect(accept_form)
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)
        if dialog.exec():
            row = tuple(field.currentText() if isinstance(field, QComboBox) else field.text() for field in fields)
            if index is None:
                self.assignments.append(row)
            else:
                self.assignments[index] = row
            added = len(self.assignments) - 1 if index is None else index
            unit = LOAD_KINDS[row[2]]
            value = (original[5] if (index is not None or template is not None) and row[2] == original[2] and row[5] == str(presented[5])
                     else base_value(float(row[5]), unit, self.unit_system))
            self.assignments[added] = (int(row[0]), *row[1:5], value, unit,
                                       float(row[7]) if row[2] == "member_point" else "")
            self.refresh()

    def delete(self):
        selected = set(self.selected())
        self.assignments = [row for i, row in enumerate(self.assignments) if i not in selected]
        self.refresh()

    def copy(self):
        out = StringIO()
        csv.writer(out, delimiter="\t").writerows(
            [COLUMNS, *(self.display_assignment(self.assignments[i]) for i in self.selected())])
        QApplication.clipboard().setText(out.getvalue())

    def paste(self):
        try:
            pasted = list(csv.reader(StringIO(QApplication.clipboard().text()), delimiter="\t"))
            from copy import deepcopy
            proposed = paste_rows(self.assignments, self.selected(), pasted, self.kinds)
            if self.unit_system == ENGLISH:
                proposed = [
                    (*row[:5], base_value(float(row[5]), LOAD_KINDS[row[2]], self.unit_system),
                     LOAD_KINDS[row[2]], row[7])
                    if row[6] != LOAD_KINDS[row[2]] and row[6] == display_unit(LOAD_KINDS[row[2]], self.unit_system)
                    else row for row in proposed
                ]
            previous = {} if self.embedded else self.previous
            apply_rows(deepcopy(self.workspace), proposed, previous)
            self.assignments = [(int(row[0]), *row[1:5], float(row[5]), row[6],
                                 float(row[7]) if row[7] != "" else "") for row in proposed]
        except (ValueError, OverflowError, csv.Error) as error:
            QMessageBox.warning(self, self.windowTitle(), str(error))
            return
        self.refresh()

    def export(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export visible draft loads", "manual_loads.csv", "CSV (*.csv)")
        if path:
            try:
                check_export_destination(path)
                with open(path, "w", newline="", encoding="utf-8") as output:
                    csv.writer(output).writerows([COLUMNS, *(self.model.rows[self.proxy.mapToSource(
                        self.proxy.index(row, 0)).row()] for row in range(self.proxy.rowCount()))])
            except (OSError, ValueError) as error:
                QMessageBox.warning(self, self.windowTitle(), str(error))

    def apply(self):
        try:
            apply_rows(self.workspace, self.assignments, self.previous)
        except (ValueError, OverflowError) as error:
            QMessageBox.warning(self, self.windowTitle(), str(error))
            return
        self.accept()
