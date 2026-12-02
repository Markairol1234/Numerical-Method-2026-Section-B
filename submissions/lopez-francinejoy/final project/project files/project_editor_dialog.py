"""Small table-based editor attached to the existing Model Data menu."""
from copy import deepcopy
import csv
from pathlib import Path

from PyQt6.QtCore import QAbstractTableModel, QSignalBlocker, QSortFilterProxyModel, Qt, pyqtSignal
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QAbstractItemView, QComboBox, QDialog, QDialogButtonBox, QFileDialog,
    QFormLayout, QHBoxLayout, QHeaderView, QInputDialog, QLabel, QLineEdit, QMessageBox,
    QPushButton, QSplitter, QToolButton, QMenu, QApplication, QTableView, QVBoxLayout,
    QDoubleSpinBox, QWidget,
)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure

from bridge_core import GROUP_TO_SECTION, DatabaseError
from model_database import DRAWN_FRAME
from engineering_units import ENGLISH, METRIC, MODEL_FIELD_UNITS, base_value, display_unit, display_value
from inspection_tables import apply_spreadsheet_font, spreadsheet_numeric_font
from project_workspace import (
    FLAGS, HEADERS, PROJECT_FILTER, PROJECT_SUFFIX, ProjectWorkspace, check_export_destination,
    project_location,
)
from strux_brand import (
    CAFE_NOIR, MOSS_GREEN, remember_project,
)


TABLES = {
    "Nodes":"nodes.csv", "Members":"members.csv", "Supports":"supports.csv",
    "Sections":"sections.csv", "Materials":"materials.csv",
}


def choose_new_location(parent, directory, name="Untitled"):
    name = "".join("_" if char in '<>:"/\\|?*' or ord(char) < 32 else char for char in name)
    suggestion = Path(directory) / f"{name.strip(' .') or 'Untitled'}{PROJECT_SUFFIX}"
    filename, _ = QFileDialog.getSaveFileName(
        parent, "Save STRUX Project", str(suggestion), PROJECT_FILTER,
        options=QFileDialog.Option.DontConfirmOverwrite,
    )
    if filename:
        path = Path(filename)
        return path if path.suffix.lower() == PROJECT_SUFFIX else path.with_name(path.name + PROJECT_SUFFIX)


def edit_project_loads(workspace, parent):
    """Apply changes to the supplied draft only after validating the whole configuration."""
    from load_editor_dialog import LoadEditorDialog

    return LoadEditorDialog(workspace, parent).exec() == QDialog.DialogCode.Accepted


NUMERIC_FIELDS = {
    "node_id", "member_id", "start_node", "end_node", "x_m", "y_m", "z_m",
    "UX", "UY", "UZ", "RX", "RY", "RZ", "area_m2", "Iy_m4", "Iz_m4", "J_m4",
    "E_MPa", "G_MPa", "poisson_ratio", "Fy_MPa", "Fu_MPa", "unit_weight_kN_m3",
    "alpha_micro_per_C",
}

FIELD_LABELS = {
    "area_m2": "Area", "Iy_m4": "Iy", "Iz_m4": "Iz", "J_m4": "J",
    "E_MPa": "E", "G_MPa": "G", "Fy_MPa": "Fy", "Fu_MPa": "Fu",
    "unit_weight_kN_m3": "Unit Weight", "alpha_micro_per_C": "Thermal Expansion",
}


def field_label(field, system):
    if field in FLAGS:
        return f"{field} (0/1)"
    unit = MODEL_FIELD_UNITS.get(field)
    name = FIELD_LABELS.get(field, field.removesuffix("_m") if unit == "m" else field)
    label = " ".join(word.upper() if word.lower() == "id" else word[0].upper() + word[1:]
                     for word in name.split("_") if word)
    return f"{label} ({display_unit(unit, system)})" if unit else label


class StructuralRows(QAbstractTableModel):
    def __init__(self, parent):
        super().__init__(parent)
        self.fields = ()
        self.records = []
        self.unit_system = METRIC

    def replace(self, fields, records):
        self.beginResetModel()
        self.fields = tuple(fields)
        self.records = records
        self.endResetModel()

    def rowCount(self, parent=None):
        return 0 if parent is not None and parent.isValid() else len(self.records)

    def columnCount(self, parent=None):
        return 0 if parent is not None and parent.isValid() else len(self.fields)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        field = self.fields[index.column()]
        value = str(self.records[index.row()].get(field, ""))
        if role in (Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.ToolTipRole):
            if value and self.unit_system == ENGLISH and field in MODEL_FIELD_UNITS:
                return format(display_value(float(value), MODEL_FIELD_UNITS[field], self.unit_system), ".12g")
            return value
        if role == Qt.ItemDataRole.UserRole and field in NUMERIC_FIELDS:
            try:
                return float(value)
            except ValueError:
                return float("-inf")
        if role == Qt.ItemDataRole.UserRole:
            return value.casefold()
        if role == Qt.ItemDataRole.TextAlignmentRole and field in NUMERIC_FIELDS:
            return int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        if role == Qt.ItemDataRole.FontRole and field in NUMERIC_FIELDS:
            return spreadsheet_numeric_font()
        return None

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            return field_label(self.fields[section], self.unit_system)
        return super().headerData(section, orientation, role)


class ProjectEditor(QDialog):
    """Edit saved or incomplete projects without mutating the active solver."""

    entity_selected = pyqtSignal(object)

    def __init__(self, workspace, parent=None):
        super().__init__(parent)
        self.workspace = workspace
        self._history = []
        self._history_index = 0
        self.launch_path = None
        self.resize(1120, 690)
        self.table_choice = QComboBox()
        self.table_choice.addItems(TABLES)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Filter by identifier or field")
        self.table = QTableView()
        apply_spreadsheet_font(self.table)
        self.row_model = StructuralRows(self)
        self.row_model.unit_system = getattr(parent, "unit_system", METRIC)
        self.table_proxy = QSortFilterProxyModel(self)
        self.table_proxy.setSourceModel(self.row_model)
        self.table_proxy.setSortRole(Qt.ItemDataRole.UserRole)
        self.table_proxy.setFilterKeyColumn(-1)
        self.table_proxy.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.table.setModel(self.table_proxy)
        self.table.setSortingEnabled(True)
        self.table.sortByColumn(0, Qt.SortOrder.AscendingOrder)
        self.table.horizontalHeader().setTextElideMode(Qt.TextElideMode.ElideNone)
        self.table.horizontalHeader().setMinimumSectionSize(85)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.summary = QLabel()
        self.summary.setWordWrap(True)
        self.figure = Figure(figsize=(4,4))
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.canvas.setMinimumWidth(0)
        self.axes = self.figure.add_subplot(projection="3d")
        self.sketch_axes = self.figure.add_subplot()
        self.sketch_start = None
        self.sketch_limits = None
        self.view_mode = QComboBox()
        self.view_mode.addItems(("3D Model", "2D XY Plan", "2D XZ Elevation", "2D YZ Elevation"))
        self.view_mode.setCurrentIndex(1 if workspace.path is None else 0)
        self.sketch_shape = QComboBox()
        self.sketch_shape.addItems(("Draw Line", "Draw Rectangle", "Inspect"))
        self.sketch_height = QDoubleSpinBox()
        self.sketch_height.setDecimals(6)
        self.sketch_height.setRange(-1e8, 1e8)
        self.sketch_height.setPrefix("Offset ")
        self.sketch_height.setToolTip("Coordinate along the axis perpendicular to the drawing plane")
        self.sketch_grid = QDoubleSpinBox()
        self.sketch_grid.setDecimals(6)
        self.sketch_grid.setRange(0.000001, 1e8)
        self.sketch_grid.setValue(1.0)
        self.sketch_grid.setPrefix("Grid ")
        self.sketch_grid.setToolTip("Snap spacing in the current display units")
        self.sketch_hint = QLabel()
        self.sketch_hint.setWordWrap(True)
        sketch_controls = QHBoxLayout()
        for control in (self.sketch_shape, self.sketch_height, self.sketch_grid):
            sketch_controls.addWidget(control)
        sketch_fit = QPushButton("Fit")
        sketch_fit.clicked.connect(self._reset_sketch_view)
        sketch_controls.addWidget(sketch_fit)
        self.sketch_controls = QWidget()
        self.sketch_controls.setLayout(sketch_controls)
        self.view_mode.currentIndexChanged.connect(self._reset_sketch_view)
        self.sketch_height.valueChanged.connect(self._reset_sketch_view)
        self.sketch_grid.valueChanged.connect(self.preview)
        self.canvas.mpl_connect("button_press_event", self._start_sketch)
        self.canvas.mpl_connect("button_release_event", self._finish_sketch)
        self.canvas.mpl_connect("motion_notify_event", self._preview_sketch_drag)
        self.canvas.mpl_connect("scroll_event", self._zoom_sketch)
        coordinates = QToolButton()
        coordinates.setText("Draw by Coordinates")
        coordinates.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        coordinate_menu = QMenu(coordinates)
        coordinates.setMenu(coordinate_menu)
        coordinate_menu.addAction("Add Node…", self.draw_node)
        for shape in ("Line", "Rectangle", "Triangle"):
            coordinate_menu.addAction(f"Insert {shape}…", lambda checked=False, kind=shape: self.draw_frame(kind))
        properties = QToolButton()
        properties.setText("Add Properties")
        properties.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        property_menu = QMenu(properties)
        properties.setMenu(property_menu)
        for table in ("Materials", "Sections"):
            property_menu.addAction(f"{table} Preset…", lambda checked=False, name=table: self._add_sketch_property(name))
        property_menu.addAction("Design Custom Section…", self.design_custom_section)
        self.drafting_controls = QWidget()
        drafting_layout = QHBoxLayout(self.drafting_controls)
        drafting_layout.setContentsMargins(0, 0, 0, 0)
        drafting_layout.addWidget(coordinates)
        drafting_layout.addWidget(properties)
        drafting_layout.addStretch()
        header = QHBoxLayout()
        header.addWidget(self.table_choice)
        header.addWidget(self.search,1)
        header.addWidget(self.view_mode)
        actions = QHBoxLayout()
        self.undo_button = QPushButton("Undo")
        self.redo_button = QPushButton("Redo")
        for button, step, key, description in (
            (self.undo_button, -1, "Ctrl+Z", "Undo the last draft edit"),
            (self.redo_button, 1, "Ctrl+Y", "Redo the last undone draft edit"),
        ):
            button.setToolTip(f"{description} ({key})")
            button.clicked.connect(lambda checked=False, step=step: self._move_history(step))
            shortcut = QShortcut(QKeySequence(key), self)
            shortcut.activated.connect(lambda step=step: self._move_history(step))
            actions.addWidget(button)
        operations = QToolButton()
        operations.setText("Operations")
        operations.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        operation_menu = QMenu(operations)
        operations.setMenu(operation_menu)
        for label, callback in (
            ("Add", self.add), ("Edit", self.edit), ("Duplicate", self.duplicate),
            ("Delete", self.delete), ("Assign selected members", self.assign),
            ("Inspect", self.inspect), ("Copy rows", self.copy_rows), ("Paste rows", self.paste_rows), ("Replace field values", self.replace_field), ("Manual loads and combinations", self.edit_loads),
            ("Add reference preset…", self.add_reference_preset),
            ("Design custom section…", self.design_custom_section),
            *((f"Insert {shape}…", lambda checked=False, kind=shape: self.draw_frame(kind))
              for shape in ("Line", "Rectangle", "Triangle")),
            ("Redesign selected custom section…", self.redesign_custom_section),
        ):
            if label in {"Add", "Edit", "Delete", "Copy rows", "Paste rows"}:
                button = QPushButton(label)
                button.clicked.connect(callback)
                actions.addWidget(button)
            else:
                operation_menu.addAction(label, callback)
        actions.addWidget(operations)
        actions.addStretch()
        footer = QHBoxLayout()
        project = QToolButton()
        project.setText("Project")
        project.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        project_menu = QMenu(project)
        project.setMenu(project_menu)
        for label, callback in (
            ("Save As", self.save_as), ("Validate", self.show_validation),
            ("Export table CSV", self.export_table),
            ("Open project", self.open_project), ("Open in analysis window", self.activate),
        ):
            project_menu.addAction(label, callback)
        footer.addWidget(project)
        footer.addStretch()
        for label, callback in (("Save", self.save), ("Close", self.reject)):
            button = QPushButton(label)
            button.clicked.connect(callback)
            footer.addWidget(button)
        split = QSplitter(Qt.Orientation.Horizontal)
        split.addWidget(self.table)
        split.addWidget(self.canvas)
        split.setSizes([380, 700] if workspace.path is None else [700, 380])
        split.setStretchFactor(0, 1 if workspace.path is None else 2)
        split.setStretchFactor(1, 2 if workspace.path is None else 1)
        layout = QVBoxLayout(self)
        layout.addLayout(header)
        layout.addLayout(actions)
        layout.addWidget(self.drafting_controls)
        layout.addWidget(self.sketch_controls)
        layout.addWidget(self.sketch_hint)
        layout.addWidget(split,1)
        layout.addWidget(self.summary)
        layout.addLayout(footer)
        self.table_choice.currentTextChanged.connect(self.refresh)
        self.search.textChanged.connect(self.table_proxy.setFilterFixedString)
        self.table.selectionModel().selectionChanged.connect(self.preview)
        self.table.clicked.connect(self.publish_entity)
        self._linked_entity = None
        self.search.textChanged.connect(lambda: self.select_entity(self._linked_entity))
        self.table_choice.currentTextChanged.connect(lambda: self.select_entity(self._linked_entity))
        self.table.doubleClicked.connect(lambda _: self.edit())
        self.refresh()

    def edit_loads(self):
        if edit_project_loads(self.workspace, self):
            self.update_status()

    @property
    def kind(self):
        return TABLES[self.table_choice.currentText()]

    def selected(self):
        return sorted({self.table_proxy.mapToSource(index).row()
                       for index in self.table.selectionModel().selectedRows()})

    def publish_entity(self):
        indices = self.selected()
        if len(indices) == 1 and self.kind in {"nodes.csv", "members.csv", "supports.csv"}:
            field = self.workspace.headers[self.kind][0]
            identifier = self.workspace.rows[self.kind][indices[0]][field]
            entity = f"M{identifier}" if self.kind == "members.csv" else int(identifier)
            self._linked_entity = entity
            self.entity_selected.emit(entity)

    def select_entity(self, key):
        """Select a committed entity by ID in the current proxy view."""
        self._linked_entity = key
        if key is None:
            self.table.clearSelection()
            return
        if self.kind not in {"nodes.csv", "supports.csv", "members.csv"}:
            return
        if (self.kind == "members.csv") != isinstance(key, str):
            return
        identifier = str(key).removeprefix("M")
        field = self.workspace.headers[self.kind][0]
        for row, record in enumerate(self.row_model.records):
            if str(record.get(field)) == identifier:
                index = self.table_proxy.mapFromSource(self.row_model.index(row, 0))
                if index.isValid():
                    self.table.selectRow(index.row())
                    self.table.scrollTo(index)
                break

    def copy_rows(self):
        import csv
        from io import StringIO

        stream = StringIO()
        writer = csv.writer(stream, delimiter="\t")
        writer.writerow(self.row_model.fields)
        for index in self.clipboard_indices():
            writer.writerow(self.row_model.records[index].get(field, "")
                            for field in self.row_model.fields)
        QApplication.clipboard().setText(stream.getvalue())

    def clipboard_indices(self):
        return [self.table_proxy.mapToSource(index).row() for index in sorted(
            self.table.selectionModel().selectedRows(), key=lambda index: index.row()
        )]

    def paste_rows(self):
        if self._perform(lambda: self.paste_selected_records(QApplication.clipboard().text())):
            self.refresh()

    def paste_selected_records(self, text):
        """Replace explicitly selected draft rows as one validated transaction."""
        import csv
        from io import StringIO

        fields = self.workspace.headers[self.kind]
        indices = self.clipboard_indices()
        incoming = list(csv.reader(StringIO(text), delimiter="\t"))
        if incoming and tuple(incoming[0]) == fields:
            incoming.pop(0)
        if not indices or len(incoming) != len(indices):
            raise ValueError("Select one destination row per clipboard row.")
        rows = list(self.workspace.rows[self.kind])
        for index, values in zip(indices, incoming, strict=True):
            if len(values) != len(fields):
                raise ValueError(f"Draft row {index + 1} requires {len(fields)} columns.")
            record = dict(zip(fields, values, strict=True))
            if record[fields[0]] != rows[index][fields[0]]:
                raise ValueError(f"Draft row {index + 1} must preserve its identifier.")
            rows[index] = record
        self.workspace._apply(self.kind, rows)

    def replace_field(self):
        """Replace exact values in one non-identifier column of selected rows."""
        indices = self.selected()
        if not indices:
            QMessageBox.information(self, "Replace field values", "Select the rows to edit.")
            return
        fields = self.workspace.headers[self.kind]
        field, accepted = QInputDialog.getItem(self, "Replace field values", "Column",
                                                fields[1:], editable=False)
        if not accepted:
            return
        old, accepted = QInputDialog.getText(self, "Replace field values", "Value to find")
        if not accepted:
            return
        new, accepted = QInputDialog.getText(self, "Replace field values", "Replacement value")
        if not accepted:
            return
        rows = list(self.workspace.rows[self.kind])
        changed = 0
        for index in indices:
            if rows[index].get(field, "") == old:
                rows[index] = {**rows[index], field: new}
                changed += 1
        if not changed:
            QMessageBox.information(self, "Replace field values", "No matching values in selected rows.")
        elif self._perform(lambda: self.workspace._apply(self.kind, rows)):
            self.refresh()

    def refresh(self):
        fields = self.workspace.headers[self.kind]
        records = self.workspace.rows[self.kind]
        previous = self.row_model.unit_system
        system = getattr(self.parent(), "unit_system", METRIC)
        if system != previous:
            for field in (self.sketch_height, self.sketch_grid):
                with QSignalBlocker(field):
                    field.setValue(display_value(base_value(field.value(), "m", previous), "m", system))
            self.sketch_limits = self.sketch_start = None
        self.row_model.unit_system = system
        self.row_model.replace(fields, records)
        header = self.table.horizontalHeader()
        metrics = header.fontMetrics()
        cells = self.table.fontMetrics()
        for index, field in enumerate(fields):
            label = self.row_model.headerData(index, Qt.Orientation.Horizontal)
            minimum = metrics.horizontalAdvance(str(label)) + 36
            width = max(minimum, 115 if field not in FLAGS else 90)
            if field in {"section_id", "material_id", "group", "name"}:
                values = {str(row.get(field, "")) for row in records}
                content_width = max(map(cells.horizontalAdvance, values), default=0) + 24
                width = max(width, min(content_width, 320))
            if field in {"notes", "source", "verification_status", "geometry_status"}:
                width = max(width, 160)
            header.resizeSection(index, width)
        self.update_status()
        self.preview()

    def update_status(self):
        snapshot = (self.workspace.rows, self.workspace.settings, self.workspace.dirty)
        if not self._history or snapshot != self._history[self._history_index]:
            del self._history[self._history_index + 1:]
            self._history.append(deepcopy(snapshot))
            self._history = self._history[-31:]
            self._history_index = len(self._history) - 1
        self.undo_button.setEnabled(self._history_index > 0)
        self.redo_button.setEnabled(self._history_index + 1 < len(self._history))
        name = self.workspace.settings["name"]
        marker = " *" if self.workspace.dirty else ""
        self.setWindowTitle(f"Model Editor - {name}{marker}")
        location = project_location(self.workspace.path) if self.workspace.path else "Unsaved project"
        self.summary.setText(f'{location}  |  '
                             f'{self.workspace.settings["load_profile"]}  |  '
                             f'{len(self.workspace.rows[self.kind])} {self.table_choice.currentText().lower()}')

    def _move_history(self, step):
        target = self._history_index + step
        if not 0 <= target < len(self._history):
            return
        self._history_index = target
        self.workspace.rows, self.workspace.settings, self.workspace.dirty = deepcopy(self._history[target])
        self.refresh()
        self.select_entity(self._linked_entity)

    def _reset_history(self):
        self._history.clear()
        self._history_index = 0

    def preview(self):
        sketch = self.view_mode.currentIndex() != 0
        self.axes.set_visible(not sketch)
        self.sketch_axes.set_visible(sketch)
        self.sketch_controls.setVisible(sketch)
        self.sketch_hint.setVisible(sketch)
        if sketch:
            self._draw_sketch()
            return
        # The editor and CSV use (longitudinal, transverse, vertical).
        nodes = {int(r["node_id"]): [float(r[key]) for key in ("x_m","y_m","z_m")]
                 for r in self.workspace.rows["nodes.csv"]}
        from mpl_toolkits.mplot3d.art3d import Line3DCollection
        a = self.axes
        elevation, azimuth = a.elev, a.azim
        a.clear()
        a.view_init(elev=elevation,azim=azimuth)
        segments = [(nodes[int(r["start_node"])],nodes[int(r["end_node"])])
                    for r in self.workspace.rows["members.csv"]]
        if segments:
            a.add_collection3d(Line3DCollection(segments, colors=CAFE_NOIR, linewidths=.7))
        if nodes:
            a.scatter(*zip(*nodes.values()), s=3, color=MOSS_GREEN)
            highlighted = [self.workspace.rows[self.kind][i] for i in self.selected()]
            if self.kind in {"nodes.csv","supports.csv"} and highlighted:
                a.scatter(*zip(*(nodes[int(r["node_id"])] for r in highlighted)),
                          s=32, color=MOSS_GREEN, edgecolors=CAFE_NOIR)
            elif self.kind=="members.csv" and highlighted:
                a.add_collection3d(Line3DCollection([(nodes[int(r["start_node"])],nodes[int(r["end_node"])])
                        for r in highlighted], colors=MOSS_GREEN, linewidths=2))
            pinned = [nodes[int(r["node_id"])] for r in self.workspace.rows["supports.csv"]]
            if pinned:
                a.scatter(*zip(*pinned),marker="^",s=13,color="#168a78")
        if nodes:
            from numpy import ptp
            a.set_box_aspect(tuple(max(float(span), 1.0) for span in ptp(list(nodes.values()), axis=0)))
        from matplotlib.ticker import MaxNLocator
        for axis in (a.xaxis, a.yaxis, a.zaxis):
            axis.set_major_locator(MaxNLocator(nbins=3 if axis is a.xaxis else 1))
        a.set_proj_type("ortho")
        a.set_position((.04, .07, .92, .80))
        # The projected transverse and vertical labels overlap on slender spans.
        # Use the caption for axis names and keep the longitudinal tick scale.
        a.set_yticklabels([])
        a.set_zticklabels([])
        a.tick_params(labelsize=8, pad=2)
        a.set_title("CSV coordinates (m)\nX longitudinal · Y transverse · Z vertical", fontsize=8)
        a.set_box_aspect(a.get_box_aspect(), zoom=1.08)
        self.canvas.draw_idle()

    def _sketch_plane(self):
        return self.view_mode.currentText().split()[1]

    def _reset_sketch_view(self):
        self.sketch_limits = self.sketch_start = None
        self.preview()

    def _add_sketch_property(self, table):
        self.table_choice.setCurrentText(table)
        self.add_reference_preset()

    def _draw_sketch(self):
        from matplotlib.ticker import MaxNLocator

        axes = self.sketch_axes
        plane = self._sketch_plane()
        system = self.row_model.unit_system
        unit = display_unit("m", system)
        self.sketch_height.setSuffix(f" {unit}")
        self.sketch_grid.setSuffix(f" {unit}")
        perpendicular = next(axis for axis in "XYZ" if axis not in plane)
        offset = base_value(self.sketch_height.value(), "m", system)
        hint = (
            f"Drag to draw on the {plane} plane at {perpendicular} = {self.sketch_height.value():g} {unit}. "
            "Only nodes and members on this drafting plane are shown. Scroll to zoom. Use 3D Model to orbit the draft."
        )
        if not self.workspace.rows["sections.csv"]:
            hint += " Use Add Properties to add a section before drawing. Material presets are available when you draw."
        self.sketch_hint.setText(hint)
        self.sketch_nodes = {
            int(row["node_id"]): tuple(display_value(float(row[f"{axis}_m"]), "m", system) for axis in "xyz")
            for row in self.workspace.rows["nodes.csv"]
            if abs(float(row[f"{perpendicular.lower()}_m"]) - offset) <= 1e-9
        }
        i, j = ("XYZ".index(axis) for axis in plane)
        points = {node: (point[i], point[j]) for node, point in self.sketch_nodes.items()}
        self.sketch_points = points
        axes.clear()
        from matplotlib.collections import LineCollection

        segments = [(points[i], points[j]) for row in self.workspace.rows["members.csv"]
                    if (i := int(row["start_node"])) in points and (j := int(row["end_node"])) in points]
        if segments:
            axes.add_collection(LineCollection(segments, colors=CAFE_NOIR, linewidths=1.4))
        if points:
            axes.scatter(*zip(*points.values()), s=14, color=MOSS_GREEN, zorder=4)
        if self.sketch_limits is not None:
            axes.set_xlim(self.sketch_limits[0])
            axes.set_ylim(self.sketch_limits[1])
        elif points:
            axes.autoscale_view()
            for dimension, get_limit, set_limit in (
                (0, axes.get_xlim, axes.set_xlim),
                (1, axes.get_ylim, axes.set_ylim),
            ):
                values = [point[dimension] for point in points.values()]
                if max(values) - min(values) < self.sketch_grid.value() * 4:
                    low, high = get_limit()
                    midpoint = (low + high) / 2
                    half = self.sketch_grid.value() * 2
                    set_limit(midpoint - half, midpoint + half)
        else:
            axes.set_xlim(-5, 5)
            axes.set_ylim(-5, 5)
        for axis in (axes.xaxis, axes.yaxis):
            # Tick density controls labels only. The drawing grid value still controls snapping.
            axis.set_major_locator(MaxNLocator(nbins=5, min_n_ticks=3))
        axes.set(xlabel=f"{plane[0]} ({unit})", ylabel=f"{plane[1]} ({unit})", aspect="equal")
        axes.set_position((.17, .14, .77, .78))
        axes.grid(alpha=.3)
        self.sketch_guide, = axes.plot([], [], linestyle="--", color=MOSS_GREEN, zorder=5)
        self.canvas.draw_idle()

    def _sketch_point(self, event):
        from coordinate_drawing import constrained_position

        plane = self._sketch_plane()
        if self.sketch_points:
            import numpy as np

            pixels = self.sketch_axes.transData.transform(list(self.sketch_points.values()))
            distances = ((pixels - (event.x, event.y)) ** 2).sum(axis=1)
            index = int(np.argmin(distances))
            if distances[index] <= (8 * self.canvas.device_pixel_ratio) ** 2:
                return self.sketch_nodes[tuple(self.sketch_points)[index]]
        offset = self.sketch_height.value()
        origin = tuple(0 if axis in plane else offset for axis in "XYZ")
        values = dict(zip(plane, (event.xdata, event.ydata), strict=True))
        position = tuple(values.get(axis, offset) for axis in "XYZ")
        return constrained_position(position, origin, (self.sketch_grid.value(),) * 3, plane, "")

    def _start_sketch(self, event):
        if event.inaxes is self.sketch_axes and event.button == 1 and self.sketch_shape.currentIndex() != 2:
            self.sketch_start = self._sketch_point(event)

    def _preview_sketch_drag(self, event):
        if self.sketch_start is None or event.inaxes is not self.sketch_axes:
            return
        i, j = ("XYZ".index(axis) for axis in self._sketch_plane())
        start, end = self.sketch_start, self._sketch_point(event)
        x1, y1, x2, y2 = start[i], start[j], end[i], end[j]
        if self.sketch_shape.currentIndex() == 1:
            self.sketch_guide.set_data((x1, x2, x2, x1, x1), (y1, y1, y2, y2, y1))
        else:
            self.sketch_guide.set_data((x1, x2), (y1, y2))
        self.canvas.draw_idle()

    def _finish_sketch(self, event):
        if event.button != 1 or self.sketch_start is None:
            return
        start, self.sketch_start = self.sketch_start, None
        self.sketch_guide.set_data([], [])
        self.canvas.draw_idle()
        if event.inaxes is not self.sketch_axes:
            return
        end = self._sketch_point(event)
        if start == end:
            return
        plane = self._sketch_plane()
        shape = "Rectangle" if self.sketch_shape.currentIndex() == 1 else "Line"
        if shape == "Rectangle" and any(start["XYZ".index(axis)] == end["XYZ".index(axis)] for axis in plane):
            self.sketch_hint.setText("Drag diagonally to draw a rectangle with nonzero width and height.")
            return
        system = self.row_model.unit_system
        points = tuple(tuple(base_value(value, "m", system) for value in point) for point in (start, end))
        self.sketch_limits = self.sketch_axes.get_xlim(), self.sketch_axes.get_ylim()
        self.draw_frame(shape, snapped_points=points, plane=plane)

    def _zoom_sketch(self, event):
        if self.sketch_start is not None or event.inaxes is not self.sketch_axes:
            return
        scale = 0.8 if event.step > 0 else 1.25
        axes = self.sketch_axes
        width = (axes.get_xlim()[1] - axes.get_xlim()[0]) * scale
        if not 1e-6 <= width <= 1e9:
            return
        self.sketch_limits = tuple(
            tuple(center + (bound - center) * scale for bound in bounds)
            for center, bounds in ((event.xdata, axes.get_xlim()), (event.ydata, axes.get_ylim()))
        )
        self._draw_sketch()

    def _choices(self, field):
        if field in ("start_node","end_node") or (field=="node_id" and self.kind=="supports.csv"):
            return [row["node_id"] for row in self.workspace.rows["nodes.csv"]]
        if field=="group":
            return [*GROUP_TO_SECTION, DRAWN_FRAME]
        if field=="section_id" and self.kind=="members.csv":
            return [r[field] for r in self.workspace.rows["sections.csv"]]
        if field=="material_id" and self.kind=="members.csv":
            return [r[field] for r in self.workspace.rows["materials.csv"]]
        if field=="torsion_basis":
            return ["legacy_polar","catalog_J"]
        if field in ("UX","UY","UZ","RX","RY","RZ"):
            return ["0","1"]
        return None

    def _edit_form(self, record, index):
        dialog = QDialog(self)
        dialog.setWindowTitle(self.table_choice.currentText())
        form = QFormLayout(dialog)
        widgets = {}
        presented = {}
        system = self.row_model.unit_system
        for field in self.workspace.headers[self.kind]:
            options = self._choices(field)
            value = record.get(field,"")
            unit = MODEL_FIELD_UNITS.get(field)
            if system == ENGLISH and unit and value:
                value = repr(display_value(float(value), unit, system))
            presented[field] = value
            if options is None:
                widget = QLineEdit(value)
            else:
                widget = QComboBox()
                widget.addItem("")
                widget.addItems(options)
                widget.setCurrentText(value)
            widgets[field] = widget
            form.addRow(field_label(field, system), widget)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok|QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        form.addRow(buttons)
        while dialog.exec():
            values = {field: widget.currentText() if isinstance(widget,QComboBox) else widget.text()
                      for field,widget in widgets.items()}
            def save():
                if system == ENGLISH:
                    for field, unit in MODEL_FIELD_UNITS.items():
                        if field in values and values[field].strip():
                            values[field] = (
                                record[field] if values[field] == presented[field]
                                else repr(base_value(float(values[field]), unit, system))
                            )
                self.workspace.edit(self.kind, index, values)

            if self._perform(save):
                self.refresh()
                return

    def _perform(self, action):
        try:
            action()
        except (OSError, ValueError) as error:
            QMessageBox.warning(self,"Project operation",str(error))
            return False
        return True

    def draw_node(self):
        from coordinate_drawing import CoordinateNodeDialog

        dialog = CoordinateNodeDialog(self)
        next_id = max((int(row["node_id"]) for row in self.workspace.rows["nodes.csv"]), default=0) + 1
        dialog.identifier.setText(str(next_id))
        while dialog.exec():
            if self._perform(lambda: self.workspace.edit("nodes.csv", None, dialog.record)):
                self.search.clear()
                self.table_choice.setCurrentText("Nodes")
                self.refresh()
                self.select_entity(int(dialog.record["node_id"]))
                return

    def draw_frame(self, shape, *, snapped_points=None, plane=None):
        from coordinate_drawing import FrameDrawingDialog

        dialog = FrameDrawingDialog(self, shape, snapped_points=snapped_points)
        if plane is not None:
            dialog.plane.setCurrentText(plane)
            dialog.plane.setEnabled(False)
        if dialog.exec():
            self.search.clear()
            self.table_choice.setCurrentText("Members")
            self.refresh()
            self.select_entity(f"M{dialog.member_ids[0]}")
            return dialog.member_ids
        return ()

    def add(self):
        self._edit_form({"status":"DRAFT","geometry_status":"DRAFT",
                         "verification_status":"PROVISIONAL_ACADEMIC",
                         "torsion_basis":"legacy_polar"},None)

    def add_reference_preset(self):
        from reference_library import project_presets

        if self.kind not in ("materials.csv", "sections.csv"):
            QMessageBox.information(self, "Reference presets", "Open the Materials or Sections table first.")
            return
        try:
            presets = project_presets(self.kind)
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Reference presets", str(error))
            return
        label, accepted = QInputDialog.getItem(
            self, "Add reference preset", "Catalog record", sorted(presets), 0, True,
        )
        if accepted:
            if label not in presets:
                QMessageBox.warning(self, "Reference presets", "Select a complete record from the catalog list.")
                return
            self._edit_form(presets[label], None)

    def design_custom_section(self):
        from custom_section_designer import CustomSectionDialog

        self.table_choice.setCurrentText("Sections")
        designer = CustomSectionDialog(self, self.row_model.unit_system)
        if designer.exec() and designer.record:
            self._edit_form(designer.record, None)

    def redesign_custom_section(self):
        from custom_section_designer import CustomSectionDialog

        selection = self.selected()
        if self.kind != "sections.csv" or len(selection) != 1:
            QMessageBox.information(self, "Custom section designer", "Select one custom section in the Sections table.")
            return
        index = selection[0]
        record = self.workspace.rows[self.kind][index]
        if record.get("source") != "STRUX Custom Section Designer":
            QMessageBox.information(self, "Custom section designer", "The selection was entered outside the designer.")
            return
        try:
            designer = CustomSectionDialog(self, self.row_model.unit_system, record)
        except (KeyError, TypeError, ValueError) as error:
            QMessageBox.warning(self, "Custom section designer", str(error))
            return
        if designer.exec() and designer.record:
            updated = dict(record)
            if designer.record["notes"] != record.get("notes"):
                # A different geometry requires a new confirmed torsion value.
                updated.pop("J_m4", None)
            self._edit_form(updated | designer.record, index)
    def edit(self):
        indices = self.selected()
        if len(indices)==1:
            self._edit_form(self.workspace.rows[self.kind][indices[0]],indices[0])

    def duplicate(self):
        indices = self.selected()
        if len(indices)==1:
            item = dict(self.workspace.rows[self.kind][indices[0]])
            item[HEADERS[self.kind][0]] = ""
            self._edit_form(item,None)

    def delete(self):
        indices = self.selected()
        if len(indices)!=1:
            return
        if QMessageBox.question(self,"Delete record","Delete the selected record from the draft?") != QMessageBox.StandardButton.Yes:
            return
        deleted = self.row_model.records[indices[0]][self.workspace.headers[self.kind][0]]
        if self._perform(lambda:self.workspace.delete(self.kind,indices[0])):
            self.refresh()
            if self.kind in {"nodes.csv", "members.csv", "supports.csv"}:
                key = f"M{deleted}" if self.kind == "members.csv" else int(deleted)
                if key == self._linked_entity:
                    self._linked_entity = None
                    self.entity_selected.emit(None)

    def assign(self):
        indices = self.selected()
        if self.kind!="members.csv" or not indices:
            QMessageBox.information(self,"Member assignments","Select one or more rows in Members.")
            return
        field, accepted = QInputDialog.getItem(self,"Member assignments","Field",
                         ["section_id","material_id","group"],editable=False)
        if not accepted:
            return
        choice, accepted = QInputDialog.getItem(self,"Member assignments","Value",
                                                self._choices(field),editable=False)
        if not accepted:
            return
        if len(indices)>1 and QMessageBox.question(
                self,"Confirm bulk assignment",f"Change {field} for {len(indices)} selected members?"
                ) != QMessageBox.StandardButton.Yes:
            return
        if self._perform(lambda:self.workspace.assign(indices,**{field:choice})):
            self.refresh()

    def inspect(self):
        indices = self.selected()
        if len(indices)!=1:
            return
        row = self.workspace.rows[self.kind][indices[0]]
        key = row[HEADERS[self.kind][0]]
        if self.kind=="members.csv":
            import numpy as np
            from bridge_core import local_axes
            model, _, _ = self.workspace.validate()
            ni,nj = int(row["start_node"]),int(row["end_node"])
            length,*axes=local_axes(ni,nj,nodes=model.nodes)
            axes_text = "\n".join(f"Local {i}: {np.array2string(axis,precision=4)}"
                                  for i,axis in zip("xyz",axes))
            message=f"Member M{key}\nLength: {length:g} m\n{axes_text}"
        else:
            references=self.workspace.references(self.kind,key)
            message=f"{key}\n"+("\n".join(references[:100]) or "No dependent records.")
        QMessageBox.information(self,"Inspect record",message)

    def show_validation(self):
        def run():
            _, warnings, blockers = self.workspace.validate()
            QMessageBox.information(self,"Project validation","\n".join([
                "Records validated.",
                *(f"Analysis blocked: {message}" for message in blockers),
                *(f"Warning: {message}" for message in warnings),
            ]))
        return self._perform(run)

    def write_table_csv(self, path):
        check_export_destination(path)
        with open(path, "w", newline="", encoding="utf-8") as output:
            fields = self.workspace.headers[self.kind]
            metric = self.row_model.unit_system != ENGLISH
            writer = csv.writer(output)
            writer.writerow(fields if metric else [
                field if field not in MODEL_FIELD_UNITS else
                f"{field} ({display_unit(MODEL_FIELD_UNITS[field], ENGLISH)})" for field in fields
            ])
            for row in range(self.table_proxy.rowCount()):
                source = self.table_proxy.mapToSource(self.table_proxy.index(row, 0))
                record = self.row_model.records[source.row()]
                writer.writerow(record[field] if metric or field not in MODEL_FIELD_UNITS or not record[field]
                                else display_value(float(record[field]), MODEL_FIELD_UNITS[field], ENGLISH)
                                for field in fields)

    def export_table(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export visible draft rows",
                                              f"{Path(self.kind).stem}_table.csv", "CSV (*.csv)")
        if path:
            self._perform(lambda: self.write_table_csv(path))

    def save(self):
        if self.workspace.path is None:
            return self.save_as()
        if self._perform(self.workspace.save):
            self._reset_history()
            self.update_status()
            return True
        return False

    def save_as(self):
        directory = project_location(self.workspace.path).parent if self.workspace.path else Path.home()
        target = choose_new_location(self, directory, self.workspace.settings["name"])
        if target is None:
            return False
        if self._perform(lambda:self.workspace.save(target)):
            self._reset_history()
            remember_project(project_location(self.workspace.path))
            self.update_status()
            return True
        return False

    def _guard(self):
        if not self.workspace.dirty:
            return True
        reply = QMessageBox.question(self,"Unsaved project","Save changes to the project draft?",
                QMessageBox.StandardButton.Save|QMessageBox.StandardButton.Discard|QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.Cancel)
        return reply==QMessageBox.StandardButton.Discard or (
               reply==QMessageBox.StandardButton.Save and self.save())

    def open_project(self):
        filename, _ = QFileDialog.getOpenFileName(self, "Open STRUX Project", "", PROJECT_FILTER)
        if not filename:
            return
        try:
            candidate = ProjectWorkspace.open(filename)
        except (OSError, ValueError) as error:
            QMessageBox.warning(self,"Could not open project",str(error))
            return
        if self._guard():
            self.workspace=candidate
            self._reset_history()
            remember_project(project_location(candidate.path))
            self.refresh()

    def activate(self):
        if not self._guard() or not self.workspace.path:
            return
        self.launch_path = project_location(self.workspace.path)
        self.accept()

    def reject(self):
        if self._guard():
            super().reject()

    def closeEvent(self,event):
        if self._guard():
            # A modeless QDialog must emit finished so its owner releases it.
            self.done(QDialog.DialogCode.Rejected)
            event.accept()
        else:
            event.ignore()
