"""Academic section properties for supported idealized geometries."""
import json
from math import hypot, isfinite, pi

from PyQt6.QtCore import QSignalBlocker
from PyQt6.QtWidgets import QComboBox, QDialog, QDialogButtonBox, QFormLayout, QLabel, QLineEdit, QPlainTextEdit

from aisc_section_preview import SectionPreview
from engineering_units import base_value, display_unit, display_value


FAMILIES = {
    "Solid rectangular": ("Width", "Depth"),
    "Solid circular": ("Diameter",),
    "Hollow circular": ("Outside diameter", "Wall thickness"),
    "Hollow rectangular": ("Width", "Depth", "Wall thickness"),
    "Hollow square": ("Width", "Wall thickness"),
    "I-shaped": ("Flange width", "Depth", "Web thickness", "Flange thickness"),
    "T-shaped": ("Flange width", "Depth", "Web thickness", "Flange thickness"),
    "Channel": ("Flange width", "Depth", "Web thickness", "Flange thickness"),
    "Angle": ("Leg width", "Leg depth", "Thickness"),
    "Back-to-back double angle": ("Leg width", "Leg depth", "Thickness", "Clear gap between backs"),
}
MANUAL_FAMILIES = ("General section", "Equivalent analytical section", "Built-up section")
MANUAL_PROPERTIES = (
    ("area_m2", "Area A", "m²"), ("Iy_m4", "Centroidal Iy", "m⁴"),
    ("Iz_m4", "Centroidal Iz", "m⁴"), ("J_m4", "Saint-Venant J", "m⁴"),
)
DIMENSIONS_MARKER = "Source dimensions in metres: "
RECTANGLES_MARKER = "Source rectangles in metres: "
BUILT_UP = "Built-up rectangles"


def rectangle_properties(rectangles, *, principal=False):
    area = sum(b * h for b, h, _, _ in rectangles)
    y_bar = sum(b * h * y for b, h, y, _ in rectangles) / area
    z_bar = sum(b * h * z for b, h, _, z in rectangles) / area
    iy = sum(b * h**3 / 12 + b * h * (z - z_bar)**2 for b, h, y, z in rectangles)
    iz = sum(h * b**3 / 12 + b * h * (y - y_bar)**2 for b, h, y, z in rectangles)
    if principal:
        product = sum(b * h * (y - y_bar) * (z - z_bar) for b, h, y, z in rectangles)
        radius = hypot((iy - iz) / 2, product)
        iy, iz = (iy + iz) / 2 + radius, (iy + iz) / 2 - radius
    return dict(area_m2=area, Iy_m4=iy, Iz_m4=iz)


def section_properties(family, dimensions):
    """Return canonical SI properties, using principal axes for a single angle."""
    if len(dimensions) != len(FAMILIES[family]) or not all(isfinite(x) and x > 0 for x in dimensions):
        raise ValueError("Enter a positive finite value for every dimension.")
    if family.endswith("circular"):
        diameter = dimensions[0]
        inner = diameter - 2 * dimensions[1] if len(dimensions) == 2 else 0
        if inner < 0 or (len(dimensions) == 2 and inner == 0):
            raise ValueError("Wall thickness must be less than half the outside diameter.")
        inertia = pi * (diameter**4 - inner**4) / 64
        return dict(area_m2=pi * (diameter**2 - inner**2) / 4, Iy_m4=inertia,
                    Iz_m4=inertia, J_m4=2 * inertia), (
                        "round" if inner else "solid_round", diameter, diameter,
                        dimensions[1] if inner else 0, 0)

    if family in ("Angle", "Back-to-back double angle"):
        width, depth, wall = dimensions[:3]
        if wall >= min(width, depth):
            raise ValueError("Thickness must be smaller than both outside leg dimensions.")
        web_depth = depth - wall
        if family == "Angle":
            rectangles = [(width, wall, width / 2, wall / 2),
                          (wall, web_depth, wall / 2, wall + web_depth / 2)]
            return rectangle_properties(rectangles, principal=True), ("angle", width, depth, wall, 0)
        gap = dimensions[3]
        assembled_width = 2 * width + gap
        left = [(width, wall, width / 2, wall / 2),
                (wall, web_depth, width - wall / 2, wall + web_depth / 2)]
        rectangles = left + [(b, h, assembled_width - y, z) for b, h, y, z in left]
        return rectangle_properties(rectangles), ("double_angle", assembled_width, depth, wall, gap)

    if len(dimensions) == 4:
        width, depth, web, flange = dimensions
        kind = {"I-shaped": "i", "T-shaped": "tee", "Channel": "channel"}[family]
        flange_count = 1 if kind == "tee" else 2
        web_depth = depth - flange_count * flange
        if web >= width or web_depth <= 0:
            raise ValueError("The web must fit between the flange edges and within the section depth.")
        web_center = web / 2 if kind == "channel" else width / 2
        rectangles = [(width, flange, width / 2, flange / 2),
                      (web, web_depth, web_center, flange + web_depth / 2)]
        if flange_count == 2:
            rectangles.append((width, flange, width / 2, depth - flange / 2))
        return rectangle_properties(rectangles), (kind, width, depth, web, flange)

    width = dimensions[0]
    depth = width if family == "Hollow square" else dimensions[1]
    wall = dimensions[-1] if family.startswith("Hollow") else 0
    wi, di = (width - 2 * wall, depth - 2 * wall) if wall else (0, 0)
    if min(wi, di) <= 0 and wall:
        raise ValueError("Twice the wall thickness must be smaller than both outside dimensions.")
    return dict(area_m2=width * depth - wi * di,
                Iy_m4=(width * depth**3 - wi * di**3) / 12,
                Iz_m4=(depth * width**3 - di * wi**3) / 12), (
                    "box" if wall else "solid_box", width, depth, wall, 0)


def built_up_properties(rectangles):
    if len(rectangles) < 2:
        raise ValueError("Enter at least two rectangles.")
    for index, row in enumerate(rectangles):
        if len(row) != 4 or not all(isfinite(value) for value in row):
            raise ValueError(f"Rectangle {index + 1} requires four finite values.")
        y, z, width, depth = row
        if min(width, depth) <= 0:
            raise ValueError(f"Rectangle {index + 1} requires positive width and depth.")
        for other_y, other_z, other_width, other_depth in rectangles[:index]:
            if (min(y + width, other_y + other_width) > max(y, other_y)
                    and min(z + depth, other_z + other_depth) > max(z, other_z)):
                raise ValueError("Rectangles may meet at an edge. Their interiors must be separate.")
    min_y = min(y for y, _, _, _ in rectangles)
    min_z = min(z for _, z, _, _ in rectangles)
    width = max(y + b for y, _, b, _ in rectangles) - min_y
    depth = max(z + h for _, z, _, h in rectangles) - min_z
    profile = ("built_up", width, depth, 0, [(y - min_y, z - min_z, b, h) for y, z, b, h in rectangles])
    properties = rectangle_properties([(b, h, y + b / 2 - min_y, z + h / 2 - min_z)
                                       for y, z, b, h in rectangles], principal=True)
    return properties, profile


class CustomSectionDialog(QDialog):
    def __init__(self, parent, system, record=None):
        super().__init__(parent)
        self.setWindowTitle("Custom Section Designer")
        self.system = system
        self.original = None
        form = QFormLayout(self)
        self.family = QComboBox()
        self.family.addItems((*FAMILIES, BUILT_UP, *MANUAL_FAMILIES))
        form.addRow("Section Family", self.family)
        self.labels = [QLabel() for _ in range(max(map(len, FAMILIES.values())))]
        self.inputs = [QLineEdit() for _ in self.labels]
        for label, field in zip(self.labels, self.inputs, strict=True):
            form.addRow(label, field)
            field.textChanged.connect(self.refresh)
        self.rectangle_label = QLabel()
        self.rectangle_input = QPlainTextEdit()
        self.rectangle_input.setPlaceholderText("0, 0, 40, 10\n0, 10, 10, 40")
        self.rectangle_input.setFixedHeight(75)
        self.rectangle_input.textChanged.connect(self.refresh)
        form.addRow(self.rectangle_label, self.rectangle_input)
        self.preview = SectionPreview()
        form.addRow(self.preview)
        self.properties = QLabel()
        self.properties.setWordWrap(True)
        form.addRow("Calculated Properties", self.properties)
        self.status = QLabel()
        self.status.setWordWrap(True)
        form.addRow(self.status)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        form.addRow(self.buttons)
        self.family.currentTextChanged.connect(self.clear_dimensions)
        if record:
            self.load_record(record)
        self.refresh()

    def load_record(self, record):
        family = record["shape_classification"]
        if self.family.findText(family) < 0:
            raise ValueError("This section family cannot be reopened in the designer.")
        self.family.setCurrentText(family)
        if family == BUILT_UP:
            _, marker, dimensions = record.get("notes", "").partition(RECTANGLES_MARKER)
            if not marker:
                raise ValueError("The stored section has no designer rectangles.")
            lines = [", ".join(repr(display_value(value * 1000, "mm", self.system)) for value in row)
                     for row in json.loads(dimensions.removesuffix("."))]
            with QSignalBlocker(self.rectangle_input):
                self.rectangle_input.setPlainText("\n".join(lines))
            values = []
        elif family in MANUAL_FAMILIES:
            values = [display_value(float(record[key]), unit, self.system) for key, _, unit in MANUAL_PROPERTIES]
        else:
            _, marker, dimensions = record.get("notes", "").partition(DIMENSIONS_MARKER)
            if not marker:
                raise ValueError("The stored section has no designer dimensions.")
            values = [display_value(value * 1000, "mm", self.system)
                      for value in json.loads(dimensions.removesuffix("."))]
        for field, value in zip(self.inputs, values):
            with QSignalBlocker(field):
                field.setText(repr(value))
        self.original = self.input_identity(), record

    def input_identity(self):
        return self.family.currentText(), tuple(field.text() for field in self.inputs), self.rectangle_input.toPlainText()

    def clear_dimensions(self, *_):
        for field in self.inputs:
            with QSignalBlocker(field):
                field.clear()
        with QSignalBlocker(self.rectangle_input):
            self.rectangle_input.clear()
        self.refresh()

    def refresh(self, *_):
        family = self.family.currentText()
        manual = family in MANUAL_FAMILIES
        assembly = family == BUILT_UP
        fields = tuple(label for _, label, _ in MANUAL_PROPERTIES) if manual else FAMILIES.get(family, ())
        self.rectangle_label.setText(f"y, z, width, depth ({display_unit('mm', self.system)})")
        self.rectangle_label.setVisible(assembly)
        self.rectangle_input.setVisible(assembly)
        for index, (label, field) in enumerate(zip(self.labels, self.inputs, strict=True)):
            visible = index < len(fields)
            label.setVisible(visible)
            field.setVisible(visible)
            if visible:
                unit = MANUAL_PROPERTIES[index][2] if manual else "mm"
                label.setText(f"{fields[index]} ({display_unit(unit, self.system)})")
        self.record = None
        self.properties.clear()
        self.preview.profile = None
        self.preview.caption = "Geometry unavailable for a property-only section" if manual else "Enter dimensions for the preview"
        try:
            if assembly:
                rectangles = [
                    [base_value(float(value), "mm", self.system) / 1000 for value in line.split(",")]
                    for line in self.rectangle_input.toPlainText().splitlines() if line.strip()
                ]
                properties, profile = built_up_properties(rectangles)
                description = ("Idealized composite area and principal bending properties. Verify full composite "
                               f"action and the local axes before assignment. {RECTANGLES_MARKER}{rectangles}.")
            elif manual:
                properties = {
                    key: base_value(float(field.text()), unit, self.system)
                    for (key, _, unit), field in zip(MANUAL_PROPERTIES, self.inputs, strict=True)
                }
                description = "User-supplied analytical properties. Verify the section, local axes and torsion basis before assignment."
            else:
                dimensions = [base_value(float(field.text()), "mm", self.system) / 1000
                              for field in self.inputs[:len(fields)]]
                properties, profile = section_properties(family, dimensions)
                description = ("Idealized geometry. For a single angle, local y and z are the principal axes "
                               "(Iy major, Iz minor); verify member orientation before assignment."
                               if family == "Angle" else
                               "Idealized geometry. Width follows local y and depth follows local z.")
                description += f" {DIMENSIONS_MARKER}{dimensions}."
            if not all(isfinite(value) and value > 0 for value in properties.values()):
                raise ValueError("Section properties must be finite and positive.")
            if not manual:
                self.preview.profile = profile
                self.preview.caption = family
            self.properties.setText(" · ".join(
                f"{label} {display_value(properties[key], base, self.system):.6g} {display_unit(base, self.system)}"
                for key, label, base in (("area_m2", "A", "m²"), ("Iy_m4", "Iy", "m⁴"),
                                         ("Iz_m4", "Iz", "m⁴"), ("J_m4", "J", "m⁴"))
                if key in properties
            ))
            self.record = {key: str(value) for key, value in properties.items()} | {
                "shape_classification": family, "torsion_basis": "catalog_J",
                "verification_status": "PROVISIONAL_ACADEMIC",
                "source": "STRUX Custom Section Designer",
                "notes": description,
            }
            if self.original and self.original[0] == self.input_identity():
                self.record.update(self.original[1])
            self.status.setText("Confirm the name and properties in the section form." if self.record.get("J_m4") else
                                "Enter a verified Saint-Venant torsion constant J in the section form.")
        except (ValueError, OverflowError) as error:
            self.status.setText(str(error) if all(field.text() for field in self.inputs[:len(fields)]) else
                                "Enter each required value." if manual else "Enter each required dimension.")
        self.preview.update()
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(self.record is not None)
