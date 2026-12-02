"""Coordinate-based node creation in the project database coordinate order."""
import math
from engineering_units import METRIC, base_value, display_unit, display_value

from PyQt6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFormLayout, QLabel, QLineEdit,
    QHBoxLayout, QInputDialog, QPushButton,
)


AXES = "XYZ"


def constrained_position(point, origin, spacing, plane, axis, snap=True):
    """Snap editable coordinates and constrain the others to the grid origin."""
    if any(len(vector) != 3 for vector in (point, origin, spacing)):
        raise ValueError("Enter three coordinate values per field.")
    if not all(math.isfinite(value) for vector in (point, origin, spacing) for value in vector):
        raise ValueError("Coordinates and grid settings must be finite.")
    if not all(step > 0 for step in spacing):
        raise ValueError("Grid spacing must be positive.")
    if plane not in ("XYZ", "XY", "XZ", "YZ") or axis not in ("", "X", "Y", "Z"):
        raise ValueError("Choose a supported plane and axis.")
    if axis and axis not in plane:
        raise ValueError("The selected axis must lie within the drawing plane.")
    allowed = axis or plane
    values = []
    for name, value, base, step in zip(AXES, point, origin, spacing, strict=True):
        if name not in allowed:
            value = base
        elif snap:
            cells = (value - base) / step
            if not math.isfinite(cells):
                raise ValueError("Coordinate and spacing exceed the usable grid range.")
            cells = math.copysign(math.floor(abs(cells) + 0.5), cells)
            value = base + cells * step
            if not math.isfinite(value):
                raise ValueError("Snapped coordinate exceeds the usable grid range.")
        values.append(value)
    return tuple(values)


class CoordinateNodeDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.record = None
        self.unit_system = getattr(getattr(parent, "row_model", None), "unit_system", METRIC)
        self.length_unit = display_unit("m", self.unit_system)
        self.setWindowTitle("Create Node by Coordinates")
        self.identifier = QLineEdit()
        self.position = QLineEdit("0, 0, 0")
        self.origin = QLineEdit("0, 0, 0")
        self.spacing = QLineEdit("1, 1, 1")
        self.plane = QComboBox()
        self.plane.addItems(("XYZ", "XY", "XZ", "YZ"))
        self.axis = QComboBox()
        self.axis.addItems(("None", "X", "Y", "Z"))
        self.snap = QCheckBox("Snap coordinates to the grid")
        self.snap.setChecked(True)
        self.preview = QLabel()
        self.preview.setWordWrap(True)
        form = QFormLayout(self)
        guidance = QLabel("Coordinates use the X, Y, Z order of nodes.csv. Locked axes use the grid origin.")
        guidance.setWordWrap(True)
        form.addRow(guidance)
        form.addRow("Node ID", self.identifier)
        form.addRow(f"Coordinates ({self.length_unit})", self.position)
        form.addRow(f"Grid origin ({self.length_unit})", self.origin)
        form.addRow(f"Grid spacing ({self.length_unit})", self.spacing)
        form.addRow("Drawing plane", self.plane)
        form.addRow("Axis constraint", self.axis)
        form.addRow(self.snap)
        form.addRow(self.preview)
        update = QPushButton("Preview")
        update.clicked.connect(self.update_preview)
        form.addRow(update)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Add to Draft")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)
        for field in (self.identifier, self.position, self.origin, self.spacing):
            field.textChanged.connect(self.update_preview)
        self.plane.currentIndexChanged.connect(self.update_preview)
        self.axis.currentIndexChanged.connect(self.update_preview)
        self.snap.toggled.connect(self.update_preview)
        self.update_preview()

    def update_preview(self):
        self.record = None
        try:
            position, origin, spacing = (tuple(float(part.strip()) for part in field.text().split(","))
                                         for field in (self.position, self.origin, self.spacing))
            snapped = constrained_position(position, origin, spacing, self.plane.currentText(),
                                           self.axis.currentText().replace("None", ""), self.snap.isChecked())
            identifier = int(self.identifier.text().strip())
            if identifier <= 0:
                raise ValueError("Enter a positive integer node ID.")
        except (ValueError, OverflowError) as error:
            self.preview.setText(str(error))
            return
        self.record = {"node_id": str(identifier), "geometry_status": "DRAFT",
                       **{f"{axis.lower()}_m": repr(base_value(value, "m", self.unit_system))
                          for axis, value in zip(AXES, snapped, strict=True)}}
        self.preview.setText(f"Draft coordinates ({self.length_unit})  " + ", ".join(f"{value:.12g}" for value in snapped))

    def accept(self):
        self.update_preview()
        if self.record is not None:
            super().accept()


class FrameDrawingDialog(QDialog):
    """Enter geometry in display units and assign existing project properties."""

    def __init__(self, editor, shape, *, snapped_points=None):
        super().__init__(editor)
        self.shape = shape
        self.snapped_points = snapped_points
        self.system = editor.row_model.unit_system
        unit = display_unit("m", self.system)
        self.setWindowTitle(f"Insert {shape}")
        form = QFormLayout(self)
        note = QLabel("Adds structural frame members to the project draft. Use the model editor axes "
                      "(X longitudinal, Y transverse, Z vertical). Matching coordinates reuse existing nodes.")
        note.setWordWrap(True)
        form.addRow(note)
        self.vertices = []
        labels = (("Start", "End") if shape == "Line" else ("First Corner", "Opposite Corner")
                  if shape == "Rectangle" else ("Vertex 1", "Vertex 2", "Vertex 3"))
        for label in labels:
            field = QLineEdit()
            field.setPlaceholderText("X, Y, Z")
            self.vertices.append(field)
            form.addRow(f"{label} ({unit})", field)
        if snapped_points is not None:
            for field, point in zip(self.vertices, snapped_points, strict=True):
                field.setText(", ".join(f"{display_value(value, 'm', self.system):.12g}" for value in point))
                field.setReadOnly(True)
        self.plane = QComboBox()
        self.plane.addItems(("XY", "XZ", "YZ"))
        if shape == "Rectangle":
            form.addRow("Drawing Plane", self.plane)
        self.material, self.section = QComboBox(), QComboBox()
        for table, field, picker in (("materials.csv", "material_id", self.material),
                                     ("sections.csv", "section_id", self.section)):
            for row in editor.workspace.rows[table]:
                identity = row[field]
                name = row.get("name") or row.get("designation")
                picker.addItem(f"{identity} · {name}" if name and name != identity else identity, identity)
        from reference_library import project_presets

        catalog_error = ""
        try:
            presets = project_presets("materials.csv")
        except (OSError, ValueError) as error:
            presets = {}
            catalog_error = f"Material catalog unavailable: {error}"
        if self.material.count() and presets:
            self.material.insertSeparator(self.material.count())
        for label, preset in presets.items():
            self.material.addItem(f"RISA · {label}", preset)
        self.material.setToolTip("Project materials and provisional presets from Material.zip")
        form.addRow("Material", self.material)
        section_controls = QHBoxLayout()
        section_controls.addWidget(self.section, 1)
        section_catalog = QPushButton("Choose AISC Section…")
        section_controls.addWidget(section_catalog)
        form.addRow("Section", section_controls)
        self.message = QLabel()
        self.message.setWordWrap(True)
        form.addRow(self.message)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        submit = buttons.button(QDialogButtonBox.StandardButton.Ok)
        submit.setText("Add to Draft")
        submit.setEnabled(bool(self.material.count() and self.section.count()))
        if not self.section.count():
            self.message.setText("Choose an AISC section to add it with the draft member.")
        if catalog_error:
            self.message.setText(" ".join(filter(None, (self.message.text(), catalog_error))))
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

        def choose_section():
            try:
                sections = project_presets("sections.csv")
            except (ValueError, OSError) as error:
                self.message.setText(f"Section catalog unavailable: {error}")
                return
            label, accepted = QInputDialog.getItem(
                self, "AISC Section Catalog", "Section", sorted(sections), 0, True)
            if not accepted:
                return
            if label not in sections:
                self.message.setText("Select a complete section designation.")
                return
            caption = f"AISC · {label}"
            index = self.section.findText(caption)
            if index < 0:
                self.section.addItem(caption, sections[label])
                index = self.section.count() - 1
            self.section.setCurrentIndex(index)
            submit.setEnabled(self.material.count() > 0)
            self.message.setText(catalog_error)

        section_catalog.clicked.connect(choose_section)

    def accept(self):
        try:
            points = self.snapped_points or [
                tuple(base_value(float(part), "m", self.system) for part in field.text().split(","))
                for field in self.vertices
            ]
            if any(len(point) != 3 or not all(map(math.isfinite, point)) for point in points):
                raise ValueError("Enter three finite coordinates per vertex, in X, Y, Z order.")
            if self.shape == "Rectangle":
                start, end = points
                i, j = (AXES.index(axis) for axis in self.plane.currentText())
                k = 3 - i - j
                if not math.isclose(start[k], end[k], rel_tol=0, abs_tol=1e-9):
                    raise ValueError(f"Both corners must have the same {AXES[k]} coordinate.")
                points = [start, tuple(end[i] if axis == i else value for axis, value in enumerate(start)),
                          tuple(start[k] if axis == k else value for axis, value in enumerate(end)),
                          tuple(end[j] if axis == j else value for axis, value in enumerate(start))]
            elif self.shape == "Triangle":
                import numpy as np

                a, b, c = np.asarray(points)
                ab, ac = b - a, c - a
                if np.linalg.norm(np.cross(ab, ac)) <= 1e-12 * np.linalg.norm(ab) * np.linalg.norm(ac):
                    raise ValueError("Choose three non-collinear vertices for the triangle.")
            selected_material = self.material.currentData()
            preset = selected_material if isinstance(selected_material, dict) else None
            selected_section = self.section.currentData()
            section_preset = selected_section if isinstance(selected_section, dict) else None
            self.member_ids = self.parent().workspace.insert_frame(
                points, closed=self.shape != "Line",
                material=None if preset is not None else selected_material,
                section=None if section_preset is not None else selected_section,
                material_preset=preset, section_preset=section_preset)
        except (ValueError, OverflowError, OSError) as error:
            self.message.setText(str(error))
            return
        super().accept()
