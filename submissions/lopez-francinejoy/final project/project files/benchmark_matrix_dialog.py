"""Structured walkthrough and full-precision matrix export for small fixtures."""
import csv
from io import StringIO
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication, QComboBox, QDialog, QDialogButtonBox, QFileDialog, QHBoxLayout,
    QLabel, QMessageBox, QPushButton, QSpinBox, QTabWidget, QVBoxLayout, QWidget,
)

from inspection_tables import InspectionRows, inspection_table
from engineering_units import METRIC, display_unit, display_value
from project_workspace import check_export_destination

DOFS = ("DX", "DY", "DZ", "RX", "RY", "RZ")
MATRICES = {
    "Element local stiffness": ("element_stiffness", "Local I/J basis"),
    "Element transformed stiffness": ("element_transformed", "Global I/J basis"),
    "Full assembled stiffness": ("full_matrix", "Full global equation order"),
    "Reduced stiffness": ("reduced_matrix", "Independent global equation order"),
}


def matrix_payload(data, selection, system=METRIC):
    field, basis = MATRICES[selection]
    matrix = data[field]
    if field.startswith("element"):
        labels = [f"{end}:{dof}" for end in ("I", "J") for dof in DOFS]
        basis += f" · {data['element']}"
    elif field == "full_matrix":
        labels = [f"N{node}:{dof}" for node, dof, _ in data["dof_map"]]
    else:
        labels = [f"N{node}:{dof}" for node, dof, eq in sorted(data["dof_map"], key=lambda row: row[2]) if eq >= 0]
    if len(labels) > 24 or len(matrix) != len(labels) or any(len(row) != len(labels) for row in matrix):
        raise ValueError("Matrix dimensions do not match the small fixture DOF map.")
    if system != METRIC:
        translations = [label.rsplit(":", 1)[1].startswith("D") for label in labels]
        action_scales = [display_value(1, "kN" if translation else "kN·m", system)
                         for translation in translations]
        motion_scales = [display_value(1, "m", system) if translation else 1 for translation in translations]
        matrix = [[entry * action / motion for entry, motion in zip(row, motion_scales, strict=True)]
                  for row, action in zip(matrix, action_scales, strict=True)]
    return labels, matrix, basis


def matrix_csv(stream, labels, matrix, *, cells=None, delimiter=","):
    writer = csv.writer(stream, delimiter=delimiter)
    rows = range(len(labels)) if cells is None else sorted({i for i, _ in cells})
    columns = range(len(labels)) if cells is None else sorted({j for _, j in cells})
    writer.writerow(("DOF", *(labels[column] for column in columns)))
    for i in rows:
        writer.writerow((labels[i], *(matrix[i][j] if cells is None or (i, j) in cells else "" for j in columns)))


def vectors(tabs, data, system=METRIC):
    def action(dof):
        return "kN" if dof.startswith("D") else "kN·m"

    def shown(value, unit):
        return display_value(value, unit, system), display_unit(unit, system)

    loads = [(f"N{node}:{dof}", "Restrained" if eq < 0 else eq, *shown(value, action(dof)))
             for (node, dof, eq), value in zip(data["dof_map"], data["full_load"], strict=True)]
    tabs.addTab(inspection_table(("Global DOF", "Active equation (0-based)", "Applied action", "Unit"), loads,
                                widths=(130, 175, 145, 90)), "Loads and DOFs")
    active = sorted((eq, node, dof) for node, dof, eq in data["dof_map"] if eq >= 0)
    displacement = [(eq, f"N{node}:{dof}", *shown(data["reduced_load"][eq], action(dof)),
                     *shown(data["reduced_displacement"][eq], "m" if dof.startswith("D") else "rad"))
                    for eq, node, dof in active]
    tabs.addTab(inspection_table(("Equation", "Global DOF", "Reduced load", "Unit", "Solved value", "Unit"),
                                displacement, widths=(80, 105, 130, 70, 135, 70)), "Solution")
    responses = []
    for node, force in data["reactions"].items():
        for labels, values, unit in (("FX FY FZ", force, "kN"),
                                     ("MX MY MZ", data["reaction_moments"].get(node, []), "kN·m")):
            responses.extend((f"N{node}", "Global support", label, *shown(value, unit))
                             for label, value in zip(labels.split(), values))
    for member, values in data["end_forces"].items():
        responses.extend((member, f"Local end {end}", label, *shown(value, "kN" if j < 3 else "kN·m"))
                         for end, offset in (("I", 0), ("J", 6))
                         for j, (label, value) in enumerate(zip(("N", "Vy", "Vz", "T", "My", "Mz"), values[offset:offset+6])))
    tabs.addTab(inspection_table(("Entity", "Basis", "Component", "Signed value", "Unit"), responses,
                                widths=(85, 140, 100, 145, 90)), "Recovery")


def matrix_dialog(parent, key, data):
    system = getattr(parent, "unit_system", METRIC)
    dialog = QDialog(parent)
    dialog.setWindowTitle(f"Numerical Walkthrough · {key}")
    dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
    screen = dialog.screen().availableGeometry()
    dialog.resize(min(880, screen.width() - 30), min(600, screen.height() - 45))
    layout = QVBoxLayout(dialog)
    tabs = QTabWidget(dialog)
    layout.addWidget(tabs)
    page = QWidget(tabs)
    controls = QVBoxLayout(page)
    selectors = QHBoxLayout()
    selection = QComboBox(page)
    selection.addItems(MATRICES)
    selection.setAccessibleName("Stiffness matrix")
    precision = QSpinBox(page)
    precision.setRange(3, 16)
    precision.setValue(8)
    precision.setAccessibleName("Significant digits")
    notation = QComboBox(page)
    notation.addItems(("General", "Scientific"))
    notation.setAccessibleName("Numeric notation")
    for widget in (selection, QLabel("Digits"), precision, notation):
        selectors.addWidget(widget)
    selectors.addStretch()
    controls.addLayout(selectors)
    description = QLabel(page)
    description.setWordWrap(True)
    controls.addWidget(description)
    table = inspection_table((), parent=page)
    table.verticalHeader().setMinimumWidth(72)
    table.verticalHeader().show()
    controls.addWidget(table, 1)
    buttons = QHBoxLayout()
    controls.addLayout(buttons)

    def refresh():
        labels, matrix, basis = matrix_payload(data, selection.currentText(), system)
        force, moment, length = (display_unit(unit, system) for unit in ("kN", "kN·m", "m"))
        description.setText(f"{basis} · {len(labels)} × {len(labels)}. Each entry maps a displacement or rotation "
                            f"column to a force or moment row. Units by row/column: {force}/{length}, "
                            f"{force}/rad, {moment}/{length} or {moment}/rad.")
        previous = table.model()
        table.setModel(InspectionRows(labels, matrix, table, index_labels=labels,
                                      precision=precision.value(), mode=notation.currentText()))
        previous.deleteLater()
        for col in range(len(labels)):
            table.setColumnWidth(col, max(88, 55 + precision.value() * 7))

    def copy(selected_only):
        cells = {(i.row(), i.column()) for i in table.selectedIndexes()} if selected_only else None
        if cells == set():
            return
        labels, matrix, _ = matrix_payload(data, selection.currentText(), system)
        stream = StringIO()
        matrix_csv(stream, labels, matrix, cells=cells, delimiter="\t")
        QApplication.clipboard().setText(stream.getvalue())

    def export():
        file, _ = QFileDialog.getSaveFileName(dialog, "Export selected matrix", "stiffness.csv", "CSV (*.csv)")
        if file:
            try:
                check_export_destination(file)
                labels, matrix, _ = matrix_payload(data, selection.currentText(), system)
                with Path(file).open("x", encoding="utf-8-sig", newline="") as stream:
                    matrix_csv(stream, labels, matrix)
            except (OSError, ValueError) as error:
                QMessageBox.warning(dialog, "Matrix export", str(error))

    for label, action in (("Copy selected cells", lambda: copy(True)),
                          ("Copy matrix", lambda: copy(False)), ("Export matrix…", export)):
        button = QPushButton(label, page)
        button.clicked.connect(action)
        buttons.addWidget(button)
    selection.currentIndexChanged.connect(refresh)
    precision.valueChanged.connect(refresh)
    notation.currentIndexChanged.connect(refresh)
    refresh()
    tabs.addTab(page, "Stiffness")
    vectors(tabs, data, system)
    close = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, dialog)
    close.rejected.connect(dialog.reject)
    layout.addWidget(close)
    return dialog
