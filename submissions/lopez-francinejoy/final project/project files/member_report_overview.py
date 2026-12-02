"""Document-style Qt presentation of the existing member report records."""
from collections import defaultdict

import numpy as np

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PyQt6.QtCore import QEvent, QObject, Qt, QTimer
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QGridLayout, QGroupBox, QLabel, QScrollArea, QSizePolicy, QToolButton,
    QVBoxLayout, QWidget,
)

from detail_exports import COMPONENT_UNITS, LABELS, envelope_description, plot_results, plotted_components
from engineering_units import METRIC, display_header, display_unit, display_value
from strux_brand import NUMERIC_FONT


def number(value):
    return "Unavailable" if value is None else f"{value:.6g}" if isinstance(value, float) else str(value)


def paragraph(text):
    label = QLabel(text)
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setWordWrap(True)
    label.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
    label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    return label


def card(title):
    box = QGroupBox(title)
    box.setObjectName("MemberReportSection")
    box.setStyleSheet("QGroupBox#MemberReportSection { margin-top: 1.2em; padding: 8px; }")
    return box, QVBoxLayout(box)


def fields(layout, rows):
    pane = QWidget()
    grid = QGridLayout(pane)
    grid.setContentsMargins(0, 0, 0, 0)
    grid.setColumnStretch(1, 1)
    for index, (key, value) in enumerate(rows):
        grid.addWidget(paragraph(key), index, 0)
        grid.addWidget(paragraph(number(value)), index, 1)
    layout.addWidget(pane)


def fold(layout, title, content):
    control = QToolButton()
    control.setText(f"Show {title}")
    control.setAccessibleName(f"Show or hide {title}")
    control.toggled.connect(lambda opened: control.setText(f"{'Hide' if opened else 'Show'} {title}"))
    control.setCheckable(True)
    control.setArrowType(Qt.ArrowType.RightArrow)
    control.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
    control.toggled.connect(content.setVisible)
    control.toggled.connect(lambda opened: control.setArrowType(
        Qt.ArrowType.DownArrow if opened else Qt.ArrowType.RightArrow))
    content.hide()
    control.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    layout.addWidget(control)
    layout.addWidget(content)
    return control


class ReportWheelFilter(QObject):
    """Route wheel input from selected report children to their overview."""

    def eventFilter(self, watched, event):
        overview = self.parent()
        if overview.isVisible() and event.type() == QEvent.Type.Wheel:
            overview.wheelEvent(event)
            return True
        return super().eventFilter(watched, event)


class OverviewScrollArea(QScrollArea):
    def __init__(self):
        super().__init__()
        self._report_wheel = ReportWheelFilter(self)

    def route_wheel(self, widget):
        widget.installEventFilter(self._report_wheel)

    def wheelEvent(self, event):
        pixels = event.pixelDelta()
        if not pixels.isNull() and pixels.y():
            bar = self.verticalScrollBar()
            bar.setValue(bar.value() - pixels.y())
            event.accept()
        else:
            super().wheelEvent(event)


class MemberPlots(FigureCanvasQTAgg):
    def __init__(self, detail, envelope, system=METRIC):
        super().__init__(Figure())
        self.detail, self.envelope = detail, envelope
        self.system = system
        self.columns = 0
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.timer = QTimer(self, interval=100, singleShot=True)
        self.timer.timeout.connect(self.arrange)
        self.arrange()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.timer.start()

    def arrange(self):
        columns = 3 if self.width() >= 870 else 2 if self.width() >= 535 else 1
        if columns == self.columns:
            return
        self.columns = columns
        height = ((len(plotted_components(self.envelope)) + columns - 1) // columns) * 152
        self.setFixedHeight(height)
        plot_results(self.figure, self.detail, self.envelope, columns=columns, callouts=True, system=self.system)
        self.draw_idle()


def axis_schematic(geometry):
    """Project the actual solver axes onto a fixed oblique global basis."""
    figure = Figure()
    axes = figure.add_axes((.11, .10, .78, .80))
    axes.set_axis_off()
    axes.set_aspect("equal")
    # Fixed projection with global Y rising on the page. Coordinates are unitless.
    projection = np.array(((.87, 0., -.50), (.19, .92, .34)))
    x, y, z = [projection @ vector for vector in geometry["local_axes_xyz"]]
    axes.plot((0, x[0]), (0, x[1]), color="#427080", lw=2)
    for vector, label, color in ((x * .73, "x", "#427080"), (y * .58, "y", "#98652d"),
                                 (z * .58, "z", "#74476f")):
        axes.annotate("", xy=vector, xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=color))
        offset = tuple(9 if component >= 0 else -9 for component in vector)
        axes.annotate(label, xy=vector, xytext=offset, textcoords="offset points",
                      ha="center", va="center", fontsize=10, color=color)
    axes.annotate(f"I · N{geometry['node_i']}", (0, 0), xytext=(-8, -12),
                 textcoords="offset points", ha="right", fontsize=9)
    axes.annotate(f"J · N{geometry['node_j']}", x, xytext=(8, 4),
                 textcoords="offset points", fontsize=9)
    points = np.array(((0, 0), x, y * .58, z * .58))
    lo, hi = points.min(axis=0) - .22, points.max(axis=0) + .22
    axes.set_xlim(lo[0], hi[0])
    axes.set_ylim(lo[1], hi[1])
    canvas = FigureCanvasQTAgg(figure)
    canvas.setMinimumSize(190, 140)
    canvas.setMaximumHeight(160)
    return canvas


def geometry_sections(layout, geo, system):
    box, body = card("Geometry and Local Axes")
    unit = display_unit("m", system)
    coords = lambda key: " · ".join(
        f"{axis} {display_value(value, 'm', system):.6g}" for axis, value in zip("XYZ", geo[key]))
    geometry = QGridLayout()
    info = QVBoxLayout()
    classification = [("Member Group", geo["group"].replace("_", " ").title())]
    if geo["type"] != geo["group"]:
        classification.append(("Member Type", geo["type"].replace("_", " ").title()))
    fields(info, [*classification,
                  (f"Start · N{geo['node_i']} ({unit})", coords("global_i_m")),
                  (f"End · N{geo['node_j']} ({unit})", coords("global_j_m")),
                  (f"Length ({unit})", display_value(geo["length_m"], "m", system)),
                  ("End Releases", geo["releases"]),
                  ("Offsets", geo["offsets"])])
    geometry.addLayout(info, 0, 0)
    geometry.addWidget(axis_schematic(geo), 0, 1)
    geometry.setColumnStretch(0, 3)
    geometry.setColumnStretch(1, 2)
    body.addLayout(geometry)
    body.addWidget(paragraph("Schematic · Global X longitudinal, Y vertical, Z transverse. Station increases from I to J."))
    basis = QGridLayout()
    for column, label in enumerate(("Local Axis", "Global X", "Global Y", "Global Z")):
        heading = paragraph(label)
        font = heading.font()
        font.setBold(True)
        heading.setFont(font)
        basis.addWidget(heading, 0, column)
    for row, (axis, vector) in enumerate(zip("xyz", geo["local_axes_xyz"]), 1):
        for column, label in enumerate((axis, *(f"{value:+.4f}" for value in vector))):
            cell = paragraph(label)
            if column:
                cell.setFont(QFont(NUMERIC_FONT))
            basis.addWidget(cell, row, column)
    body.addLayout(basis)
    layout.addWidget(box)


def property_sections(layout, geo, system):
    material, section = geo["material"], geo["section"]
    for title, identifier, record, names in (
        ("Material", geo["material_id"], material, (
            ("Designation", "type"), ("Elastic modulus E (MPa)", "E_MPa"),
            ("Shear modulus G (MPa)", "G_MPa"), ("Poisson ratio ν", "Nu"),
            ("Yield strength Fy (MPa)", "Fy_MPa"), ("Ultimate strength Fu (MPa)", "Fu_MPa"),
            ("Unit weight (kN/m³)", "density_kNm3"), ("Thermal expansion α (µ/°C)", "therm_1e-6_C"),
        )),
        ("Section", geo["section_id"], section, (
            ("Designation", "label_metric"), ("Section type", "type"), ("Area A (m²)", "A"),
            ("Second moment Iy (m⁴)", "Iy"), ("Second moment Iz (m⁴)", "Iz"),
            ("Catalog J (m⁴)", "J"), ("Torsion basis", "torsion_basis"),
        )),
    ):
        box, body = card(title)
        rows = [("Identifier", identifier), *((label, record.get(key)) for label, key in names)]
        if title == "Section":
            rows.append(("Effective solver J (m⁴)", geo["J_effective_m4"]))
        rows = [
            (display_header(label, system), display_value(value, label.rsplit(" (", 1)[1][:-1], system))
            if isinstance(value, (int, float)) and " (" in label else (label, value)
            for label, value in rows
        ]
        rows.extend([("Verification", record.get("verification_status", "Unavailable").replace("_", " ").title()),
                     ("Source", record.get("source"))])
        fields(body, rows)
        if record.get("notes"):
            body.addWidget(paragraph(record["notes"]))
        layout.addWidget(box)


def extrema_summary(detail, envelope):
    result = defaultdict(dict)
    meta = detail["metadata"]
    scenario = f"{meta['scenario_type']} {meta['scenario_id']}"
    for row in detail["extrema"]:
        result[row["component"]][row["extremum"]] = (row["signed_value"], row["station_m"], row["side"], scenario)
    if envelope:
        candidates = defaultdict(list)
        for row in envelope:
            candidates[row["component"]].append(row)
        for component, rows in candidates.items():
            for which, select in (("min", min), ("max", max)):
                record = select(rows, key=lambda row: row[which])
                result[component][which] = (record[which], record["station_m"], record["side"],
                    f"{record[which+'_scenario_type']} {record[which+'_scenario_id']}")
    return result


def response_text(record, component, system):
    value, station, side, scenario = record
    value = display_value(value, COMPONENT_UNITS[component], system)
    station = display_value(station, "m", system)
    return f"{value:+.5g} at {station:.5g} {display_unit('m', system)} {side} · {scenario}"


def loads_section(layout, detail, system):
    box, body = card("Applied Loads and Local End Actions")
    names = ("Fx", "Fy", "Fz", "Mx", "My", "Mz")
    units = ("kN", "kN", "kN", "kN·m", "kN·m", "kN·m")

    def signed(value, unit):
        return f"{display_value(value, unit, system):+.6g} {display_unit(unit, system)}"

    fields(body, [("Combination factors", ", ".join(f"C{k} × {v:g}" for k,v in detail["metadata"]["factors"].items()))])
    for record in detail["loads"]:
        kind = record["kind"]
        factor = f"C{record['case']} × {record['combination_factor']:g}"
        if kind == "self_weight":
            label = f"Self-weight · {factor}"
            value = f"Global {record['direction']}, generator factor {record['factor']:g}"
        elif kind == "temperature_loads":
            label = f"Temperature · {factor}"
            value = f"Uniform change {signed(record['temperature_change'], 'Δ°C')}"
            actions = record.get("equivalent_global_end_actions_kN_kNm")
            if actions:
                for end, offset in (("I", 0), ("J", 6)):
                    parts = [f"{name} {signed(v, unit)}" for name, v, unit in
                             zip(names, actions[offset:offset+6], units) if v]
                    if parts:
                        value += f"\n{end} equivalent global actions · " + " · ".join(parts)
        elif kind == "nodal_loads":
            label = f"Connected node N{record['node_id']} · {factor}"
            value = "Global " + " · ".join(
                f"{name} {signed(record[name.lower()], unit)}"
                for name, unit in zip(names, units) if record[name.lower()])
        else:
            label = f"{'Point' if kind == 'point_loads' else 'Uniform'} member load · {factor}"
            value = f"Global {record['direction']} · {signed(record['magnitude'], record['unit'])}"
            if "location" in record:
                station = display_value(record["location"] * detail["geometry"]["length_m"], "m", system)
                value += f" at {station:.6g} {display_unit('m', system)}"
        fields(body, [(label, value)])
    if not detail["loads"]:
        body.addWidget(paragraph("No applied-load records for this member and scenario."))
    body.addWidget(paragraph("Local element end actions · I and J signs follow the solver convention."))
    for index, (name, unit) in enumerate(zip(names, units)):
        end_i = display_value(detail["end_actions"][index], unit, system)
        end_j = display_value(detail["end_actions"][index + 6], unit, system)
        fields(body, [(f"{name} ({display_unit(unit, system)})", f"I  {end_i:+.6g}    ·    J  {end_j:+.6g}")])
    layout.addWidget(box)


def assessment_section(layout, detail, summary, system):
    box, body = card("Academic Assessment")
    body.addWidget(paragraph("Numerical resistance and utilization are unavailable pending verified inputs and an instructor-approved method."))
    components = ("axial_kN", "axial_kN", "moment_z_kNm", "moment_y_kNm",
                  "shear_y_kN", "shear_z_kN", "torsion_kNm", None)
    toggles = []
    for index, (record, component) in enumerate(zip(detail["assessment"], components)):
        content = QWidget()
        rows = QVBoxLayout(content)
        demand = summary.get(component)
        if demand:
            governing = (demand["max"] if index == 0 else demand["min"] if index == 1
                         else max((demand["max"], demand["min"]), key=lambda r: abs(r[0])))
            if (index == 0 and governing[0] <= 0) or (index == 1 and governing[0] >= 0):
                response = "No demand of this sign in the selected results."
            else:
                response = display_header(LABELS[component], system) + " · " + response_text(governing, component, system)
        else:
            response = "Inspect the simultaneous force states in the station or envelope records."
        fields(rows, [("Analytical demand", response), ("Assigned inputs", f"{record['material']} · {record['section']}"),
                      ("Assessment", "Not evaluated"),
                      ("Reference", record["status"]),
                      ("Evidence", ("Candidate properties are provisional." if record["input_status"] == "Provisional input"
                                    else "Verified engineering inputs are incomplete.")),
                      ("Method", record["method_status"]),
                      ("Required inputs", record["missing"])])
        toggles.append(fold(body, record["category"], content))
    expand = QToolButton(text="Expand all", checkable=True)
    expand.toggled.connect(lambda checked: expand.setText("Collapse all" if checked else "Expand all"))
    expand.toggled.connect(lambda checked: [toggle.setChecked(checked) for toggle in toggles])
    body.insertWidget(1, expand, alignment=Qt.AlignmentFlag.AlignLeft)
    layout.addWidget(box)


def overview(geo, detail, envelope, scope, state, *, section="geometry", scope_metadata=None, system=METRIC):
    scroll = OverviewScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    document = QWidget()
    layout = QVBoxLayout(document)
    layout.setSpacing(12)
    scroll.setWidget(document)
    if section == "geometry":
        geometry_sections(layout, geo, system)
    elif section == "properties":
        property_sections(layout, geo, system)
    elif detail:
        box, body = card("Result Diagrams")
        body.addWidget(paragraph(scope if envelope else detail["metadata"]["scenario_name"]))
        if envelope:
            body.addWidget(paragraph(envelope_description(envelope, system)))
        body.addWidget(MemberPlots(detail, envelope, system))
        layout.addWidget(box)
        summary = extrema_summary(detail, envelope)
        box, body = card("Signed Extrema")
        if envelope:
            body.addWidget(paragraph("The signed bounds can govern in different executed scenarios."))
        for component, records in summary.items():
            high = response_text(records["max"], component, system)
            low = response_text(records["min"], component, system)
            fields(body, [(display_header(LABELS[component], system), f"Max {high}\nMin {low}")])
        body.addWidget(paragraph("Translations use sampled stations. Force extrema include critical stations and applicable one-sided limits."))
        layout.addWidget(box)
        loads_section(layout, detail, system)
        assessment_section(layout, detail, summary, system)
        layout.addWidget(paragraph("Dx, Dy and Dz are sampled total local translations. Chord-relative deflection and visual deformation use different measures. This report provides no serviceability ratio."))
        provenance = "\n".join(f"{key.replace('_', ' ').capitalize()}  {value}"
                               for key,value in detail["metadata"].items())
        if envelope and scope_metadata:
            provenance += "\nEnvelope scope  " + scope + "\nExecuted scenarios included:\n"
            provenance += "\n".join(f"{row['type']} {row['id']} · {row['name']}"
                                    for row in scope_metadata.get("included_scenarios", ()))
        technical = paragraph(provenance)
        scroll.route_wheel(technical)
        fold(layout, "Technical Details", technical)
    if section == "geometry" and not detail:
        layout.addWidget(paragraph(f"Results unavailable · analysis {state}."))
    for canvas in document.findChildren(FigureCanvasQTAgg):
        scroll.route_wheel(canvas)
    layout.addStretch()
    return scroll
