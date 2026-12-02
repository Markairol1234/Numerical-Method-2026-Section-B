"""
Rev. 3 Load-Case / Load-Visualization extension for the existing cube model.

Decision: this file is intentionally a load-definition and verification layer only.
It does NOT add a stiffness solver, reaction solver, member-force solver,
member displacement results, or global equilibrium solution. Those remain out of
scope for this revision.

This file is a copy of the Rev H baseline model with an embedded Rev 3 load-case
framework layered in. The original Rev H file remains unchanged and runnable.
"""

import base64
import html
import io
import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.drawing.image import Image as ExcelImage
from openpyxl.styles import Alignment, Font, PatternFill
from mpl_toolkits.mplot3d import proj3d
from mpl_toolkits.mplot3d.art3d import Line3DCollection, Poly3DCollection

# ---------------------------------------------------------------------------
# Rev H baseline copied in full
# ---------------------------------------------------------------------------
UNIT_SYSTEMS = ("Imperial", "Metric")
VIEW_LAYERS = (("Grid", "grid"), ("Load band", "load_band"))
DISTRIBUTED_LOAD_ARROW_SPACING_M = 0.35
DISTRIBUTED_LOAD_BAND_GAP_M = 0.06
DISTRIBUTED_LOAD_BAND_HEIGHT_M = 0.48
DISTRIBUTED_LOAD_BAND_FILL_ALPHA = 0.30
SELF_WEIGHT_BAND_FILL_ALPHA = 0.18
COMBINATION_BAND_LANE_SPACING_M = 0.45
LOAD_CASE_COLORS = {
    "DEAD_SELF_WEIGHT": "#c84f0b",
    "ROOF_DEAD": "#ed5817",
    "ROOF_LIVE": "#d97706",
    "ROOF_BEAM_CENTER_LOAD": "#8238ed",
    "WIND_X": "#e32932",
    "WIND_Z": "#be3455",
    "SEISMIC_X": "#a91f45",
    "SEISMIC_Z": "#c04827",
    "TEMPERATURE": "#c85c12",
}
CONVERSION_TO_METRIC = {
    "length_ft_to_m": 0.3048,
    "length_in_to_m": 0.0254,
    "length_in_to_mm": 25.4,
    "force_kip_to_kN": 4.4482216152605,
    "force_lbf_to_N": 4.4482216152605,
    "moment_kipft_to_kNm": 1.3558179483314001,
    "stress_ksi_to_MPa": 6.894757293168361,
    "stress_psi_to_kPa": 6.894757293168361,
    "area_in2_to_mm2": 645.16,
    "inertia_in4_to_mm4": 416231.4256,
    "section_modulus_in3_to_mm3": 16387.064,
    "unit_weight_kft3_to_kNm3": 157.08746384624624,
}
UNIT_LABELS = {
    "Metric": {
        "length": "m",
        "section_dim": "mm",
        "area": "mm²",
        "inertia": "mm⁴",
        "force": "kN",
        "moment": "kN·m",
        "stress": "MPa",
        "modulus": "MPa",
        "distributed_load": "kN/m",
        "unit_weight": "kN/m³",
    },
    "Imperial": {
        "length": "ft",
        "section_dim": "in",
        "area": "in²",
        "inertia": "in⁴",
        "force": "kip",
        "moment": "kip·ft",
        "stress": "ksi",
        "modulus": "ksi",
        "distributed_load": "kip/ft",
        "unit_weight": "k/ft³",
    },
}


def validate_unit_system(name):
    if name not in UNIT_SYSTEMS:
        raise ValueError(f"Unknown unit system '{name}'. Supported: {UNIT_SYSTEMS}")
    return name


def get_unit_labels(unit_system):
    validate_unit_system(unit_system)
    return UNIT_LABELS[unit_system]


def convert_length_to_internal(value, unit_system, from_unit="ft"):
    validate_unit_system(unit_system)
    if unit_system == "Metric":
        if from_unit in ("m", "mm"):
            return value if from_unit == "m" else value / 1000.0
        return value
    if from_unit == "ft":
        return value * CONVERSION_TO_METRIC["length_ft_to_m"]
    if from_unit == "in":
        return value * CONVERSION_TO_METRIC["length_in_to_m"]
    raise ValueError(f"Unsupported length unit for conversion: {from_unit}")


MATERIAL_LIBRARY = {
    "A36": {
        "id": "A36",
        "name": "ASTM A36 Steel",
        "E_ksi": 29000.0,
        "Fy_ksi": 36.0,
        "Fu_ksi": 58.0,
        "nu": 0.30,
        "G_ksi": 11200.0,
        "unit_weight_kcf": 0.490,
        "alpha_1e5_per_F": 0.65,
    },
}


def get_material(material_id):
    if material_id not in MATERIAL_LIBRARY:
        raise ValueError(f"Unknown material '{material_id}'. Available: {list(MATERIAL_LIBRARY.keys())}")
    return MATERIAL_LIBRARY[material_id]


def material_properties_internal(material_id):
    mat = get_material(material_id)
    alpha_per_celsius = mat["alpha_1e5_per_F"] * 1e-5 * 1.8
    return {
        "name": mat["name"],
        "E_MPa": mat["E_ksi"] * CONVERSION_TO_METRIC["stress_ksi_to_MPa"],
        "Fy_MPa": mat["Fy_ksi"] * CONVERSION_TO_METRIC["stress_ksi_to_MPa"],
        "Fu_MPa": mat["Fu_ksi"] * CONVERSION_TO_METRIC["stress_ksi_to_MPa"],
        "nu": mat["nu"],
        "G_MPa": mat["G_ksi"] * CONVERSION_TO_METRIC["stress_ksi_to_MPa"],
        "unit_weight_kNm3": mat["unit_weight_kcf"] * CONVERSION_TO_METRIC["unit_weight_kft3_to_kNm3"],
        "thermal_coefficient_per_celsius": alpha_per_celsius,
        "thermal_coefficient_micro_per_celsius": alpha_per_celsius * 1_000_000.0,
    }


SECTION_LIBRARY = {
    "W8X31": {
        "id": "W8X31",
        "name": "W8×31",
        "type": "W-shape",
        "A_in2": 9.13,
        "Ix_in4": 110.0,
        "Iy_in4": 37.1,
        "Sx_in3": 27.5,
        "Sy_in3": 9.27,
        "depth_in": 8.00,
        "bf_in": 8.00,
        "tf_in": 0.435,
        "tw_in": 0.285,
    },
    "W12X26": {
        "id": "W12X26",
        "name": "W12×26",
        "type": "W-shape",
        "A_in2": 7.65,
        "Ix_in4": 204.0,
        "Iy_in4": 17.3,
        "Sx_in3": 5.34,
        "Sy_in3": 5.34,
        "depth_in": 12.22,
        "bf_in": 6.49,
        "tf_in": 0.380,
        "tw_in": 0.230,
    },
    "W10X19": {
        "id": "W10X19",
        "name": "W10×19",
        "type": "W-shape",
        "A_in2": 5.61,
        "Ix_in4": 96.3,
        "Iy_in4": 4.29,
        "Sx_in3": 18.7,
        "Sy_in3": 1.89,
        "depth_in": 10.24,
        "bf_in": 5.75,
        "tf_in": 0.395,
        "tw_in": 0.250,
    },
    "HSS6X6X1/4": {
        "id": "HSS6X6X1/4",
        "name": "HSS6×6×1/4",
        "type": "HSS",
        "A_in2": 5.24,
        "Ix_in4": 28.6,
        "Iy_in4": 28.6,
        "Sx_in3": 9.54,
        "Sy_in3": 9.54,
        "depth_in": 6.00,
        "bf_in": 6.00,
        "tf_in": 0.233,
        "tw_in": 0.233,
    },
}


def get_section(section_id):
    if section_id not in SECTION_LIBRARY:
        raise ValueError(f"Unknown section '{section_id}'. Available: {list(SECTION_LIBRARY.keys())}")
    return SECTION_LIBRARY[section_id]


def section_properties_internal(section_id):
    sec = get_section(section_id)
    return {
        "name": sec["name"],
        "type": sec["type"],
        "A_mm2": sec["A_in2"] * CONVERSION_TO_METRIC["area_in2_to_mm2"],
        "Ix_mm4": sec["Ix_in4"] * CONVERSION_TO_METRIC["inertia_in4_to_mm4"],
        "Iy_mm4": sec["Iy_in4"] * CONVERSION_TO_METRIC["inertia_in4_to_mm4"],
        "Sx_mm3": sec["Sx_in3"] * CONVERSION_TO_METRIC["section_modulus_in3_to_mm3"],
        "Sy_mm3": sec["Sy_in3"] * CONVERSION_TO_METRIC["section_modulus_in3_to_mm3"],
        "depth_mm": sec["depth_in"] * CONVERSION_TO_METRIC["length_in_to_mm"],
        "bf_mm": sec["bf_in"] * CONVERSION_TO_METRIC["length_in_to_mm"],
    }


DEFAULT_UNIT_SYSTEM = "Metric"
DEFAULT_MATERIAL = "A36"
COLUMN_SECTION = "W8X31"
ROOF_BEAM_SECTION = "W12X26"
TIE_BEAM_SECTION = "W10X19"

members_data = [
    (1, "M1", 1, 2, 6.0, "Bottom Frame Front", "tie_beam", DEFAULT_MATERIAL, TIE_BEAM_SECTION),
    (2, "M2", 2, 3, 6.0, "Bottom Frame Right", "tie_beam", DEFAULT_MATERIAL, TIE_BEAM_SECTION),
    (3, "M3", 3, 4, 6.0, "Bottom Frame Back", "tie_beam", DEFAULT_MATERIAL, TIE_BEAM_SECTION),
    (4, "M4", 4, 1, 6.0, "Bottom Frame Left", "tie_beam", DEFAULT_MATERIAL, TIE_BEAM_SECTION),
    (5, "M5", 5, 6, 6.0, "Top Frame Front", "roof_beam", DEFAULT_MATERIAL, ROOF_BEAM_SECTION),
    (6, "M6", 6, 7, 6.0, "Top Frame Right", "roof_beam", DEFAULT_MATERIAL, ROOF_BEAM_SECTION),
    (7, "M7", 7, 8, 6.0, "Top Frame Back", "roof_beam", DEFAULT_MATERIAL, ROOF_BEAM_SECTION),
    (8, "M8", 8, 5, 6.0, "Top Frame Left", "roof_beam", DEFAULT_MATERIAL, ROOF_BEAM_SECTION),
    (9, "M9", 1, 5, 6.0, "Vertical Column Front-Left", "column", DEFAULT_MATERIAL, COLUMN_SECTION),
    (10, "M10", 2, 6, 6.0, "Vertical Column Front-Right", "column", DEFAULT_MATERIAL, COLUMN_SECTION),
    (11, "M11", 3, 7, 6.0, "Vertical Column Back-Right", "column", DEFAULT_MATERIAL, COLUMN_SECTION),
    (12, "M12", 4, 8, 6.0, "Vertical Column Back-Left", "column", DEFAULT_MATERIAL, COLUMN_SECTION),
]

nodes_data = [
    (1, 0.0, 0.0, 0.0, "Bottom-Left-Front (Origin)"),
    (2, 6.0, 0.0, 0.0, "Bottom-Right-Front"),
    (3, 6.0, 0.0, 6.0, "Bottom-Right-Back"),
    (4, 0.0, 0.0, 6.0, "Bottom-Left-Back"),
    (5, 0.0, 6.0, 0.0, "Top-Left-Front"),
    (6, 6.0, 6.0, 0.0, "Top-Right-Front"),
    (7, 6.0, 6.0, 6.0, "Top-Right-Back"),
    (8, 0.0, 6.0, 6.0, "Top-Left-Back"),
]

DOF_LABELS = ("UX", "UY", "UZ", "RX", "RY", "RZ")
BOTTOM_NODES = {1, 2, 3, 4}
PINNED_MEMBERS = {"M1", "M3", "M5", "M7"}
ACTIVE_UNIT_SYSTEM = DEFAULT_UNIT_SYSTEM


def validate_member(member):
    _, name, _, _, _, _, mtype, mat_id, sec_id = member
    get_material(mat_id)
    get_section(sec_id)
    if mtype not in ("column", "roof_beam", "tie_beam"):
        raise ValueError(f"Unknown member_type '{mtype}' on {name}")
    return True


def validate_model():
    validate_unit_system(ACTIVE_UNIT_SYSTEM)
    coords = {node[0]: node[1:4] for node in nodes_data}
    for mem in members_data:
        validate_member(mem)
        start = coords[mem[2]]
        end = coords[mem[3]]
        dx = [end[i] - start[i] for i in range(3)]
        length_sq = sum(value * value for value in dx)
        if length_sq <= 0.0:
            raise ValueError(f"Zero-length member detected: {mem[1]} connects nodes {mem[2]} and {mem[3]} at identical coordinates {start} / {end}.")
    return True


def dof_numbers(node_id):
    first = (node_id - 1) * 6 + 1
    return {label: first + index for index, label in enumerate(DOF_LABELS)}


def member_axes(start, end, beta_degrees):
    direction = [end[i] - start[i] for i in range(3)]
    length = math.sqrt(sum(value * value for value in direction))
    if length == 0.0:
        raise ValueError(f"Cannot compute local axes for zero-length member from {start} to {end}.")
    local_x = [value / length for value in direction]
    reference = [0.0, 1.0, 0.0] if abs(local_x[1]) < 0.9 else [1.0, 0.0, 0.0]
    projection = sum(local_x[i] * reference[i] for i in range(3))
    local_y = [reference[i] - projection * local_x[i] for i in range(3)]
    local_y_length = math.sqrt(sum(value * value for value in local_y))
    local_y = [value / local_y_length for value in local_y]
    local_z = [
        local_x[1] * local_y[2] - local_x[2] * local_y[1],
        local_x[2] * local_y[0] - local_x[0] * local_y[2],
        local_x[0] * local_y[1] - local_x[1] * local_y[0],
    ]
    beta = math.radians(beta_degrees)
    beta_y = [local_y[i] * math.cos(beta) + local_z[i] * math.sin(beta) for i in range(3)]
    beta_z = [-local_y[i] * math.sin(beta) + local_z[i] * math.cos(beta) for i in range(3)]
    return length, local_x, beta_y, beta_z


def format_vector(vector):
    return "(" + ", ".join(f"{value:.3f}" for value in vector) + ")"


def draw_arrow(axis, start, vector, color, label, fontsize=9, linewidth=2):
    axis.quiver(*start, *vector, color=color, linewidth=linewidth, arrow_length_ratio=0.18)
    axis.text(start[0] + vector[0], start[1] + vector[1], start[2] + vector[2], label,
              color=color, weight="bold", fontsize=fontsize)


def plot_local_axes(axis, origin, local_x, local_y, local_z, member_name, scale=0.72):
    plot_vectors = (
        (local_x[0], local_x[2], local_x[1]),
        (local_y[0], local_y[2], local_y[1]),
        (local_z[0], local_z[2], local_z[1]),
    )
    colors = ("#dc2626", "#16a34a", "#7c3aed")
    labels = (f"x{member_name}", f"y{member_name}", f"z{member_name}")
    for vector, color, label in zip(plot_vectors, colors, labels):
        scaled = tuple(value * scale for value in vector)
        axis.quiver(*origin, *scaled, color=color, linewidth=0.9, arrow_length_ratio=0.22, alpha=0.9)
        axis.text(origin[0] + scaled[0], origin[1] + scaled[1], origin[2] + scaled[2], label,
                  color=color, fontsize=5.5)


def create_structural_diagram(output_path):
    coordinates = {node[0]: node[1:4] for node in nodes_data}
    figure = plt.figure(figsize=(14, 8))
    axis = figure.add_subplot(111, projection="3d")
    axis.set_position([0.04, 0.08, 0.63, 0.82])
    for member in members_data:
        start = coordinates[member[2]]
        end = coordinates[member[3]]
        is_column = member[6] == "column"
        color = "#14866d" if is_column else "#1554d1"
        axis.plot([start[0], end[0]], [start[2], end[2]], [start[1], end[1]], color=color, linewidth=2.5)
        midpoint = [(start[i] + end[i]) / 2 for i in range(3)]
        axis.text(midpoint[0], midpoint[2], midpoint[1] + 0.14, member[1], color=color, fontsize=8, weight="bold")
        beta = 90.0 if is_column else 0.0
        _, local_x, local_y, local_z = member_axes(start, end, beta)
        plot_local_axes(axis, (midpoint[0], midpoint[2], midpoint[1]), local_x, local_y, local_z, member[1])
        if member[1] in PINNED_MEMBERS:
            axis.scatter(midpoint[0], midpoint[2], midpoint[1], facecolors="white", edgecolors="#111827", s=58, linewidth=1.5)
            axis.text(midpoint[0] + 0.12, midpoint[2], midpoint[1], "[MZ]", color="#b91c1c", fontsize=7)
    for node_id, x, y, z, _ in nodes_data:
        supported = node_id in BOTTOM_NODES
        axis.scatter(x, z, y, color="#dc2626" if supported else "#ff5a5f", s=48, depthshade=False)
        axis.text(x + 0.08, z, y + 0.18, f"N{node_id}\nDOF {dof_numbers(node_id)['UX']}-{dof_numbers(node_id)['RZ']}", fontsize=7)
        if supported:
            axis.scatter(x, z, y - 0.25, marker="^", color="#4b5563", s=125, depthshade=False)
    global_origin = (-0.65, -0.65, -0.65)
    draw_arrow(axis, global_origin, (1.45, 0, 0), "#d97706", "GLOBAL X", fontsize=9, linewidth=2.5)
    draw_arrow(axis, global_origin, (0, 0, 1.45), "#2563eb", "GLOBAL Y", fontsize=9, linewidth=2.5)
    draw_arrow(axis, global_origin, (0, 1.45, 0), "#92400e", "GLOBAL Z", fontsize=9, linewidth=2.5)
    axis.text(global_origin[0] - 0.08, global_origin[1] - 0.12, global_origin[2], "GLOBAL ORIGIN",
              color="#111827", fontsize=7, weight="bold", ha="right")
    labels = get_unit_labels(ACTIVE_UNIT_SYSTEM)
    axis.set_xlabel(f"X ({labels['length']}) - lateral")
    axis.set_ylabel(f"Z ({labels['length']}) - lateral")
    axis.set_zlabel(f"Y ({labels['length']}) - vertical")
    axis.set_xlim(-1, 7)
    axis.set_ylim(-1, 7)
    axis.set_zlim(-1, 7)
    figure.suptitle(
        f"6m x 6m x 6m Cube - Structural Model, Rev. 3\n"
        f"Unit System: {ACTIVE_UNIT_SYSTEM} | Material: ASTM A36 | "
        f"Supports, local axes, beta angles, MZ releases",
        fontsize=12, weight="bold", y=0.98,
    )
    axis.legend(handles=[
        plt.Line2D([0], [0], color="#1554d1", lw=2, label="Beam"),
        plt.Line2D([0], [0], color="#14866d", lw=2, label="Column"),
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor="#dc2626", label="Supported node (pinned)"),
        plt.Line2D([0], [0], marker="o", color="k", markerfacecolor="white", label="Pinned member end (MZ released)"),
        plt.Line2D([0], [0], color="#dc2626", lw=1, label="Local x axis (each member)"),
        plt.Line2D([0], [0], color="#16a34a", lw=1, label="Local y axis (each member)"),
        plt.Line2D([0], [0], color="#7c3aed", lw=1, label="Local z axis (each member)"),
    ], loc="upper left", fontsize=8)
    panel = figure.add_axes([0.70, 0.12, 0.27, 0.72])
    panel.axis("off")
    mat = get_material(DEFAULT_MATERIAL)
    panel.text(0, 1, "MODEL DATA - REV. 3", family="monospace", fontsize=10, va="top", weight="bold")
    panel.text(
        0, 0.94,
        f"Unit System              {ACTIVE_UNIT_SYSTEM}\n"
        f"Material                 {mat['name']}\n"
        f"  E                      {mat['E_ksi']:.0f} ksi\n"
        f"  Fy                     {mat['Fy_ksi']:.0f} ksi\n\n"
        f"Sections (per member)\n"
        f"  Columns                {COLUMN_SECTION}\n"
        f"  Roof beams             {ROOF_BEAM_SECTION}\n"
        f"  Tie beams              {TIE_BEAM_SECTION}\n\n"
        f"Geometry\n"
        f"  Cube edge              6.0 m\n"
        f"  Nodes                  8\n"
        f"  Members                12\n\n"
        f"Global axes\n"
        f"  X                      lateral\n"
        f"  Y                      vertical (up)\n"
        f"  Z                      lateral\n\n"
        f"Supports\n"
        f"  Type                   pinned\n"
        f"  Nodes                  1, 2, 3, 4\n"
        f"  Restrained             UX, UY, UZ\n"
        f"  Released               RX, RY, RZ\n\n"
        f"DOF\n"
        f"  Per node               6\n"
        f"  Total                  48\n"
        f"  Restrained             12\n"
        f"  Active                 36\n\n"
        f"Member releases\n"
        f"  Pinned members         M1, M3, M5, M7\n"
        f"  Component              MZ\n\n"
        f"Beta angles\n"
        f"  Beams                  0 deg\n"
        f"  Columns                90 deg",
        family="monospace", fontsize=7.0, va="top",
    )
    panel.add_patch(plt.Rectangle((0, 0), 1, 1, fill=False, edgecolor="#38598a", linewidth=1.5,
                                  transform=panel.transAxes, clip_on=False))
    figure.savefig(output_path, dpi=180, facecolor="white")
    plt.close(figure)


def create_workbook(workbook_path, diagram_path):
    labels = get_unit_labels(ACTIVE_UNIT_SYSTEM)
    wb = openpyxl.Workbook()
    ws_nodes = wb.active
    ws_nodes.title = "Nodes"
    ws_nodes.append([f"3D Structural Frame - Node Coordinates and DOF (Rev. 3) | Unit System: {ACTIVE_UNIT_SYSTEM}"])
    ws_nodes.append([])
    ws_nodes.append([
        "Node ID", f"X ({labels['length']})", f"Y ({labels['length']}) [Vertical]",
        f"Z ({labels['length']})", "Description", "UX", "UY", "UZ", "RX", "RY", "RZ",
    ])
    for n in nodes_data:
        x, y, z = n[1], n[2], n[3]
        if ACTIVE_UNIT_SYSTEM == "Imperial":
            x = x / CONVERSION_TO_METRIC["length_ft_to_m"]
            y = y / CONVERSION_TO_METRIC["length_ft_to_m"]
            z = z / CONVERSION_TO_METRIC["length_ft_to_m"]
        ws_nodes.append([n[0], round(x, 4), round(y, 4), round(z, 4), n[4]] + [dof_numbers(n[0])[label] for label in DOF_LABELS])

    ws_members = wb.create_sheet(title="Member Incidences")
    ws_members.append([f"3D Structural Frame - Member Incidences (Rev. 3) | Unit System: {ACTIVE_UNIT_SYSTEM}"])
    ws_members.append([])
    ws_members.append([
        "Member ID", "Member Name", "Start Node (i)", "End Node (j)",
        f"Length ({labels['length']})", "Description", "Member Type",
        "Material", "Section", "Beta (deg)", "Local x", "Local y", "Local z",
    ])
    for mem in members_data:
        i_val, j_val = mem[2], mem[3]
        start = nodes_data[mem[2] - 1][1:4]
        end = nodes_data[mem[3] - 1][1:4]
        beta = 90.0 if mem[6] == "column" else 0.0
        length, local_x, local_y, local_z = member_axes(start, end, beta)
        display_length = length
        if ACTIVE_UNIT_SYSTEM == "Imperial":
            display_length = length / CONVERSION_TO_METRIC["length_ft_to_m"]
        mat = get_material(mem[7])
        sec = get_section(mem[8])
        ws_members.append([
            mem[0], mem[1], mem[2], mem[3],
            round(display_length, 4), mem[5], mem[6],
            mat["name"], sec["name"], beta,
            format_vector(local_x), format_vector(local_y), format_vector(local_z),
        ])

    ws_dof = wb.create_sheet("Node DOF")
    ws_dof.append(["Global DOF numbering - six DOF per node (Rev. 3)"])
    ws_dof.append(["Node", "UX", "UY", "UZ", "RX", "RY", "RZ"])
    for node in nodes_data:
        numbers = dof_numbers(node[0])
        ws_dof.append([node[0]] + [numbers[label] for label in DOF_LABELS])

    ws_supports = wb.create_sheet("Supports")
    ws_supports.append(["Pinned supports at bottom nodes (Rev. 3)"])
    ws_supports.append(["Node", "Support Type", "UX", "UY", "UZ", "RX", "RY", "RZ", "Restrained DOF"])
    for node_id in sorted(BOTTOM_NODES):
        numbers = dof_numbers(node_id)
        ws_supports.append([
            node_id, "Pinned", "Yes", "Yes", "Yes", "No", "No", "No",
            ", ".join(str(numbers[label]) for label in ("UX", "UY", "UZ")),
        ])

    ws_releases = wb.create_sheet("Member Releases")
    ws_releases.append(["Beam pinned releases - local MZ at both ends (Rev. 3)"])
    ws_releases.append(["Member", "Start MZ", "End MZ", "Pinned in X direction", "Pinned symbol"])
    for mem in members_data:
        pinned = mem[1] in PINNED_MEMBERS
        ws_releases.append([
            mem[1],
            "Yes" if pinned else "No",
            "Yes" if pinned else "No",
            "Yes" if pinned else "No",
            "Hollow circle" if pinned else "No",
        ])

    ws_axes = wb.create_sheet("Local Axes")
    ws_axes.append(["Member local axes and beta rotation (Rev. 3)"])
    ws_axes.append(["Member", "Beta (deg)", "Local x in global", "Local y in global", "Local z in global"])
    for mem in members_data:
        beta = 90.0 if mem[6] == "column" else 0.0
        _, local_x, local_y, local_z = member_axes(nodes_data[mem[2] - 1][1:4], nodes_data[mem[3] - 1][1:4], beta)
        ws_axes.append([mem[1], beta, format_vector(local_x), format_vector(local_y), format_vector(local_z)])

    ws_global = wb.create_sheet("Global Stiffness")
    ws_global.append(["Global DOF and release assembly summary (Rev. 3)"])
    ws_global.append(["Member", f"Length ({labels['length']})", "Global translational DOFs",
                      "Released local moment", "Material", "Section", "Status"])
    for mem in members_data:
        start_dof = dof_numbers(mem[2])
        end_dof = dof_numbers(mem[3])
        length, _, _, _ = member_axes(nodes_data[mem[2] - 1][1:4], nodes_data[mem[3] - 1][1:4], 0.0)
        display_length = length
        if ACTIVE_UNIT_SYSTEM == "Imperial":
            display_length = length / CONVERSION_TO_METRIC["length_ft_to_m"]
        vector = [start_dof[label] for label in ("UX", "UY", "UZ")] + [end_dof[label] for label in ("UX", "UY", "UZ")]
        mat = get_material(mem[7])
        sec = get_section(mem[8])
        ws_global.append([
            mem[1], round(display_length, 4), str(vector),
            "MZ at both ends" if mem[1] in PINNED_MEMBERS else "None",
            mat["name"], sec["name"], "Assembled",
        ])

    ws_mat = wb.create_sheet("Materials")
    ws_mat.append([f"Material Library (Rev. 3) | Active Unit System: {ACTIVE_UNIT_SYSTEM}"])
    ws_mat.append([])
    ws_mat.append(["Material ID", "Name", "E (ksi)", "Fy (ksi)", "Fu (ksi)", "ν", "G (ksi)",
                   "Unit Weight (k/ft³)", "E (MPa)", "Fy (MPa)", "Therm. Coeff. (10⁻⁶/°C)"])
    for mid, mat in MATERIAL_LIBRARY.items():
        props = material_properties_internal(mid)
        ws_mat.append([
            mid, mat["name"], mat["E_ksi"], mat["Fy_ksi"], mat["Fu_ksi"], mat["nu"], mat["G_ksi"],
            mat["unit_weight_kcf"], round(props["E_MPa"], 1), round(props["Fy_MPa"], 1),
            round(props["thermal_coefficient_micro_per_celsius"], 3),
        ])

    ws_sec = wb.create_sheet("Sections")
    ws_sec.append([f"Section / Member-Size Library (Rev. 3) | Active Unit System: {ACTIVE_UNIT_SYSTEM}"])
    ws_sec.append([])
    ws_sec.append(["Section ID", "Name", "Type", "A (in²)", "Ix (in⁴)", "Iy (in⁴)",
                   "Sx (in³)", "Sy (in³)", "Depth (in)", "A (mm²)", "Ix (mm⁴)"])
    for sid, sec in SECTION_LIBRARY.items():
        props = section_properties_internal(sid)
        ws_sec.append([
            sid, sec["name"], sec["type"], sec["A_in2"], sec["Ix_in4"], sec["Iy_in4"],
            sec["Sx_in3"], sec["Sy_in3"], sec["depth_in"],
            round(props["A_mm2"], 1), round(props["Ix_mm4"], 0),
        ])

    ws_units = wb.create_sheet("Unit System")
    ws_units.append(["Unit System Configuration (Rev. 3)"])
    ws_units.append([])
    ws_units.append(["Active Unit System", ACTIVE_UNIT_SYSTEM])
    ws_units.append(["Supported Systems", ", ".join(UNIT_SYSTEMS)])
    ws_units.append([])
    ws_units.append(["Quantity", "Imperial", "Metric", "Solver Internal"])
    ws_units.append(["Length (geometry)", "ft", "m", "m"])
    ws_units.append(["Section dimensions", "in", "mm", "mm"])
    ws_units.append(["Force", "kip", "kN", "kN"])
    ws_units.append(["Moment", "kip·ft", "kN·m", "kN·m"])
    ws_units.append(["Stress / Modulus", "ksi", "MPa", "MPa"])
    ws_units.append(["Temperature change", "°F", "°C", "°C"])
    ws_units.append(["Thermal coefficient", "10⁻⁵/°F", "10⁻⁶/°C", "1/°C"])
    ws_units.append([])
    ws_units.append(["Key conversion factors (Imperial → Metric)"])
    for key, val in CONVERSION_TO_METRIC.items():
        ws_units.append([key, val])

    ws_diagram = wb.create_sheet("Structural Diagram")
    ws_diagram.append([f"Rev. 3 diagram - Unit System: {ACTIVE_UNIT_SYSTEM} | Material: ASTM A36 | Sections assigned per member type"])
    if diagram_path.exists():
        ws_diagram.add_image(ExcelImage(str(diagram_path)), "A3")

    for worksheet in wb.worksheets:
        worksheet.freeze_panes = "A4"
        worksheet.sheet_view.showGridLines = False
        worksheet.column_dimensions["A"].width = 28
        for cell in worksheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="164E63")
        for row in worksheet.iter_rows():
            for cell in row:
                cell.alignment = Alignment(vertical="top", wrap_text=True)

    wb.save(workbook_path)


# ---------------------------------------------------------------------------
# Rev 3 load-case framework (definitions only; no solver)
# ---------------------------------------------------------------------------
NSCP_LOAD_COMBINATION_EDITION = "NSCP 2015 (simplified demonstration; confirm final engineering basis in project manual)"
REPRESENTATIVE_COMBINATION_EXPORTS = (
    (1, "LRFD_1_4D"),
    (13, "ASD_D_L"),
)


@dataclass
class NodalLoad:
    node_id: int
    fx: float = 0.0
    fy: float = 0.0
    fz: float = 0.0
    mx: float = 0.0
    my: float = 0.0
    mz: float = 0.0
    label: str = "Nodal Load"

    @property
    def magnitude_kN(self):
        return math.sqrt(self.fx ** 2 + self.fy ** 2 + self.fz ** 2)

    def direction_label(self):
        if abs(self.fx) >= abs(self.fy) and abs(self.fx) >= abs(self.fz):
            return "+X" if self.fx >= 0 else "-X"
        if abs(self.fy) >= abs(self.fx) and abs(self.fy) >= abs(self.fz):
            return "+Y" if self.fy >= 0 else "-Y"
        return "+Z" if self.fz >= 0 else "-Z"


@dataclass
class MemberDistributedLoad:
    member_id: int
    direction: str
    magnitude_kN_per_m: float
    distribution_type: str = "uniform"
    start_fraction: float = 0.0
    end_fraction: float = 1.0

    def total_kN(self, member_length_m: float):
        if not 0.0 <= self.start_fraction < self.end_fraction <= 1.0:
            raise ValueError("Distributed-load fractions must satisfy 0 <= start < end <= 1.")
        return self.magnitude_kN_per_m * member_length_m * (self.end_fraction - self.start_fraction)


@dataclass(frozen=True)
class DistributedLoadGlyph:
    member_id: int
    loaded_start: tuple[float, float, float]
    loaded_end: tuple[float, float, float]
    loaded_length_m: float
    arrow_count: int
    force_direction: tuple[float, float, float]
    band_direction: tuple[float, float, float] | None
    arrow_offset_direction: tuple[float, float, float]
    lane_direction: tuple[float, float, float]


@dataclass
class MemberPointLoad:
    member_id: int
    location: float
    direction: str
    magnitude_kN: float


THERMAL_RESTRAINT_FREE = "free"
THERMAL_RESTRAINT_PARTIAL = "partially restrained"
THERMAL_RESTRAINT_FULL = "fully restrained"
THERMAL_RESTRAINT_INDETERMINATE = "indeterminate"
THERMAL_RESTRAINT_CONDITIONS = {
    THERMAL_RESTRAINT_FREE,
    THERMAL_RESTRAINT_PARTIAL,
    THERMAL_RESTRAINT_FULL,
    THERMAL_RESTRAINT_INDETERMINATE,
}


@dataclass
class TemperatureLoad:
    member_id: int
    delta_temperature_celsius: float
    reference_temperature_celsius: float | None = None
    unit: str = "°C"
    load_case_id: str = "TEMPERATURE"
    restraint_condition: str = THERMAL_RESTRAINT_INDETERMINATE

    def __post_init__(self):
        if self.unit != "°C":
            raise ValueError("TemperatureLoad values must use °C, never a mechanical force unit.")
        if self.restraint_condition not in THERMAL_RESTRAINT_CONDITIONS:
            raise ValueError(f"Unknown thermal restraint condition: {self.restraint_condition}")
        if not math.isfinite(self.delta_temperature_celsius):
            raise ValueError("Temperature change must be a finite value in °C.")

    @property
    def temperature_change_celsius(self):
        return self.delta_temperature_celsius


MemberTemperatureLoad = TemperatureLoad


@dataclass(frozen=True)
class TemperatureEquivalentLoadVector:
    member_id: int
    node_i: int
    node_j: int
    axial_magnitude_kN: float
    force_i_global_kN: tuple[float, float, float]
    force_j_global_kN: tuple[float, float, float]
    element_vector_local_kN: tuple[float, ...]

    @property
    def net_force_global_kN(self):
        return tuple(self.force_i_global_kN[i] + self.force_j_global_kN[i] for i in range(3))


@dataclass
class LoadCase:
    id: str
    name: str
    category: str
    description: str
    self_weight_factor: float = 0.0
    loads: list = field(default_factory=list)
    use_self_weight: bool = False


@dataclass
class Diaphragm:
    id: str
    name: str
    master_node: int
    constrained_nodes: list[int]
    constrained_dofs: tuple[str, ...]
    constraints: list[tuple[int, tuple[str, ...]]] = field(default_factory=list)


@dataclass
class LoadCombination:
    id: str
    name: str
    design_method: str
    factors: dict[str, float]


@dataclass(frozen=True)
class TemperatureMemberResponse:
    member_id: int
    material_id: str
    material_name: str
    reference_temperature_celsius: float | None
    temperature_change_celsius: float
    coefficient_per_celsius: float
    thermal_strain: float
    member_length_m: float
    free_expansion_m: float
    axial_rigidity_kN: float
    equivalent_axial_load_kN: float
    thermal_vector: TemperatureEquivalentLoadVector
    restraint_condition: str
    restrained_axial_force_kN: float | None
    actual_expansion_m: float | None
    response_status: str


@dataclass(frozen=True)
class FactoredLoadGlyph:
    source_case: LoadCase
    load: Any
    factor: float
    distributed_geometry: DistributedLoadGlyph | None
    lane_index: float


@dataclass(frozen=True)
class CombinationGlyphSet:
    glyphs: tuple[FactoredLoadGlyph, ...]
    case_lines: tuple[str, ...]


def validate_load_unit(quantity: str, value: float, unit: str):
    if quantity == "force":
        if unit not in ("kN", "N"):
            raise ValueError(f"Invalid force unit '{unit}' for load value {value}. Expected 'kN' or 'N'.")
    elif quantity == "distributed":
        if unit != "kN/m":
            raise ValueError(f"Invalid distributed-load unit '{unit}' for value {value}. Expected 'kN/m'.")
    elif quantity == "moment":
        if unit not in ("kN·m", "kN.m"):
            raise ValueError(f"Invalid moment unit '{unit}' for value {value}. Expected 'kN·m'.")
    elif quantity == "self_weight":
        if unit != "kN/m³":
            raise ValueError(f"Invalid self-weight unit '{unit}'. Expected 'kN/m³'.")
    elif quantity == "temperature":
        if unit != "°C":
            raise ValueError(f"Invalid temperature unit '{unit}'. Expected '°C'; temperature is not a force.")
    return True


def get_roof_node_ids(model):
    return [node["id"] for node in model["nodes"] if node["y_m"] == 6.0]


def get_roof_member_ids(model):
    return [member["id"] for member in model["members"] if member["member_type"] == "roof_beam"]


def _member_length_by_id(model, member_id):
    for member in model["members"]:
        if member["id"] == member_id:
            return member["length_m"]
    raise KeyError(f"Unknown member id {member_id} in model.")


def _node_coordinates(model, node_id):
    for node in model["nodes"]:
        if node["id"] == node_id:
            return (node["x_m"], node["y_m"], node["z_m"])
    raise KeyError(f"Unknown node id {node_id} in model.")


def calculate_temperature_member_response(load, model):
    validate_load_unit("temperature", load.delta_temperature_celsius, load.unit)
    member = next((member for member in model["members"] if member["id"] == load.member_id), None)
    if member is None:
        raise KeyError(f"Unknown temperature-loaded member id {load.member_id}.")

    material = get_material(member["material_id"])
    material_properties = material_properties_internal(member["material_id"])
    section_properties = section_properties_internal(member["section_id"])
    start = _node_coordinates(model, member["start_node"])
    end = _node_coordinates(model, member["end_node"])
    axis = tuple(end[i] - start[i] for i in range(3))
    length = math.sqrt(sum(component * component for component in axis))
    if length <= 0.0:
        raise ValueError(f"Temperature-loaded member {load.member_id} has zero length.")
    axis = tuple(component / length for component in axis)

    alpha = material_properties["thermal_coefficient_per_celsius"]
    strain = alpha * load.delta_temperature_celsius
    free_expansion = strain * length
    area_m2 = section_properties["A_mm2"] * 1e-6
    axial_rigidity = material_properties["E_MPa"] * 1000.0 * area_m2
    equivalent_axial_load = axial_rigidity * strain
    force_i = tuple(-equivalent_axial_load * component for component in axis)
    force_j = tuple(equivalent_axial_load * component for component in axis)
    thermal_vector = TemperatureEquivalentLoadVector(
        member_id=load.member_id,
        node_i=member["start_node"],
        node_j=member["end_node"],
        axial_magnitude_kN=equivalent_axial_load,
        force_i_global_kN=force_i,
        force_j_global_kN=force_j,
        element_vector_local_kN=(-equivalent_axial_load, 0.0, 0.0, 0.0, 0.0, 0.0,
                     equivalent_axial_load, 0.0, 0.0, 0.0, 0.0, 0.0),
    )

    if load.restraint_condition == THERMAL_RESTRAINT_FREE:
        restrained_force = 0.0
        actual_expansion = free_expansion
        response_status = "Analytical free-member response; no restraint force."
    elif load.restraint_condition == THERMAL_RESTRAINT_FULL:
        restrained_force = -equivalent_axial_load
        actual_expansion = 0.0
        response_status = "Analytical fully restrained axial-member benchmark (compression for heating)."
    else:
        restrained_force = None
        actual_expansion = None
        response_status = "Indeterminate without the global stiffness solver; no restraint force or displacement is guessed."

    return TemperatureMemberResponse(
        member_id=load.member_id,
        material_id=member["material_id"],
        material_name=material["name"],
        reference_temperature_celsius=load.reference_temperature_celsius,
        temperature_change_celsius=load.delta_temperature_celsius,
        coefficient_per_celsius=alpha,
        thermal_strain=strain,
        member_length_m=length,
        free_expansion_m=free_expansion,
        axial_rigidity_kN=axial_rigidity,
        equivalent_axial_load_kN=equivalent_axial_load,
        thermal_vector=thermal_vector,
        restraint_condition=load.restraint_condition,
        restrained_axial_force_kN=restrained_force,
        actual_expansion_m=actual_expansion,
        response_status=response_status,
    )


def assemble_temperature_load_vector(load, model):
    return calculate_temperature_member_response(load, model).thermal_vector


def _plot_coordinates(coordinates):
    return coordinates[0], coordinates[2], coordinates[1]


def _build_distributed_load_glyph(model, load):
    member = next(member for member in model["members"] if member["id"] == load.member_id)
    member_start = _node_coordinates(model, member["start_node"])
    member_end = _node_coordinates(model, member["end_node"])
    member_vector = tuple(member_end[i] - member_start[i] for i in range(3))
    member_length = math.sqrt(sum(value * value for value in member_vector))
    load.total_kN(member_length)
    member_unit = tuple(value / member_length for value in member_vector)
    loaded_start = tuple(member_start[i] + member_vector[i] * load.start_fraction for i in range(3))
    loaded_end = tuple(member_start[i] + member_vector[i] * load.end_fraction for i in range(3))
    loaded_length = member_length * (load.end_fraction - load.start_fraction)
    arrow_count = max(1, math.ceil(loaded_length / DISTRIBUTED_LOAD_ARROW_SPACING_M))

    direction_vectors = {
        "+X": (1.0, 0.0, 0.0), "-X": (-1.0, 0.0, 0.0),
        "+Y": (0.0, 1.0, 0.0), "-Y": (0.0, -1.0, 0.0),
        "+Z": (0.0, 0.0, 1.0), "-Z": (0.0, 0.0, -1.0),
    }
    force_direction = direction_vectors[load.direction]
    axial_component = sum(member_unit[i] * force_direction[i] for i in range(3))
    perpendicular_force = tuple(force_direction[i] - axial_component * member_unit[i] for i in range(3))
    perpendicular_length = math.sqrt(sum(value * value for value in perpendicular_force))
    band_direction = None
    if perpendicular_length > 1e-9:
        band_direction = tuple(-value / perpendicular_length for value in perpendicular_force)

    reference = (1.0, 0.0, 0.0) if abs(member_unit[0]) < 0.9 else (0.0, 0.0, 1.0)
    arrow_offset = (
        member_unit[1] * reference[2] - member_unit[2] * reference[1],
        member_unit[2] * reference[0] - member_unit[0] * reference[2],
        member_unit[0] * reference[1] - member_unit[1] * reference[0],
    )
    arrow_offset_length = math.sqrt(sum(value * value for value in arrow_offset))
    arrow_offset_direction = tuple(value / arrow_offset_length for value in arrow_offset)
    if band_direction is None:
        lane_direction = arrow_offset_direction
    else:
        lane_vector = (
            member_unit[1] * band_direction[2] - member_unit[2] * band_direction[1],
            member_unit[2] * band_direction[0] - member_unit[0] * band_direction[2],
            member_unit[0] * band_direction[1] - member_unit[1] * band_direction[0],
        )
        lane_length = math.sqrt(sum(value * value for value in lane_vector))
        lane_direction = tuple(value / lane_length for value in lane_vector)
    return DistributedLoadGlyph(
        member_id=load.member_id,
        loaded_start=loaded_start,
        loaded_end=loaded_end,
        loaded_length_m=loaded_length,
        arrow_count=arrow_count,
        force_direction=force_direction,
        band_direction=band_direction,
        arrow_offset_direction=arrow_offset_direction,
        lane_direction=lane_direction,
    )


def set_grid_visibility(axis, visible):
    if visible:
        axis.grid(True, alpha=0.3)
    else:
        axis.grid(False)
    for coordinate_axis in (axis.xaxis, axis.yaxis, axis.zaxis):
        coordinate_axis.pane.fill = visible


def _place_projected_labels(axis, label_specs):
    figure = axis.figure
    renderer = figure.canvas.get_renderer()
    axes_bounds = axis.get_window_extent(renderer)
    reserved_bounds = []
    legend = axis.get_legend()
    if legend is not None:
        bounds = legend.get_window_extent(renderer).expanded(1.05, 1.1)
        reserved_bounds.append((bounds.x0, bounds.y0, bounds.x1, bounds.y1))
    title = axis.title.get_window_extent(renderer)
    if title.width and title.height:
        bounds = title.expanded(1.05, 1.1)
        reserved_bounds.append((bounds.x0, bounds.y0, bounds.x1, bounds.y1))
    for text in axis.texts:
        if not hasattr(text, "get_position_3d"):
            continue
        projected = proj3d.proj_transform(*text.get_position_3d(), axis.get_proj())
        pixel_x, pixel_y = axis.transData.transform(projected[:2])
        width, height, descent = renderer.get_text_width_height_descent(
            text.get_text(), text.get_fontproperties(), ismath=False
        )
        padding = 4.0
        reserved_bounds.append((pixel_x - width / 2 - padding,
                                pixel_y - (height + descent) / 2 - padding,
                                pixel_x + width / 2 + padding,
                                pixel_y + (height + descent) / 2 + padding))

    dpi_scale = figure.dpi / 72.0
    placed_bounds = []
    member_segments = []
    for line in axis.lines:
        x_values, y_values, z_values = line.get_data_3d()
        points = []
        for point in zip(x_values, y_values, z_values):
            projected = proj3d.proj_transform(*point, axis.get_proj())
            points.append(axis.transData.transform(projected[:2]))
        member_segments.extend((*first, *second) for first, second in zip(points, points[1:]))
    for collection in axis.collections:
        if not isinstance(collection, Line3DCollection):
            continue
        for segment in getattr(collection, "_segments3d", ()):
            projected_segment = []
            for point in segment:
                projected = proj3d.proj_transform(*point, axis.get_proj())
                projected_segment.append(axis.transData.transform(projected[:2]))
            member_segments.extend((*first, *second)
                                   for first, second in zip(projected_segment, projected_segment[1:]))

    def intersects_segment(bounds, segment):
        left, bottom, right, top = bounds
        x_start, y_start, x_end, y_end = segment
        dx, dy = x_end - x_start, y_end - y_start
        lower, upper = 0.0, 1.0
        for p_value, q_value in ((-dx, x_start - left), (dx, right - x_start),
                                 (-dy, y_start - bottom), (dy, top - y_start)):
            if p_value == 0:
                if q_value < 0:
                    return False
                continue
            ratio = q_value / p_value
            if p_value < 0:
                lower = max(lower, ratio)
            else:
                upper = min(upper, ratio)
            if lower > upper:
                return False
        return True

    for label, position, color, fontweight, label_type, member_ends in label_specs:
        projected = proj3d.proj_transform(*position, axis.get_proj())
        anchor_x, anchor_y = axis.transData.transform(projected[:2])
        font_size = 8
        label_width = (len(label) * font_size * 0.64 + 4) * dpi_scale
        label_height = (font_size * 1.4 + 4) * dpi_scale
        gap = 7 * dpi_scale

        if label_type == "member":
            projected_ends = [proj3d.proj_transform(*point, axis.get_proj()) for point in member_ends]
            pixel_ends = [axis.transData.transform(point[:2]) for point in projected_ends]
            line_dx = pixel_ends[1][0] - pixel_ends[0][0]
            line_dy = pixel_ends[1][1] - pixel_ends[0][1]
            line_length = math.hypot(line_dx, line_dy) or 1.0
            normal = (-line_dy / line_length, line_dx / line_length)
            tangent = (line_dx / line_length, line_dy / line_length)
            normal_radius = (abs(normal[0]) * label_width + abs(normal[1]) * label_height) / 2
            candidate_centers = []
            for side in (1, -1):
                for tangent_shift in (0, 12 * dpi_scale, -12 * dpi_scale, 26 * dpi_scale,
                                      -26 * dpi_scale, 42 * dpi_scale, -42 * dpi_scale,
                                      60 * dpi_scale, -60 * dpi_scale):
                    distance = normal_radius + gap
                    candidate_centers.append((anchor_x + side * normal[0] * distance + tangent[0] * tangent_shift,
                                              anchor_y + side * normal[1] * distance + tangent[1] * tangent_shift))
        else:
            candidate_centers = []
            for distance_addition in (0, 12 * dpi_scale, 26 * dpi_scale,
                                      42 * dpi_scale, 60 * dpi_scale):
                for direction_x, direction_y in ((1, 1), (-1, 1), (1, -1), (-1, -1), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    direction_length = math.hypot(direction_x, direction_y)
                    direction_x /= direction_length
                    direction_y /= direction_length
                    radius = ((abs(direction_x) * label_width + abs(direction_y) * label_height) / 2
                              + gap + distance_addition)
                    candidate_centers.append((anchor_x + direction_x * radius, anchor_y + direction_y * radius))

        best_choice = None
        best_bounds = None
        best_score = float("inf")
        for center_x, center_y in candidate_centers:
            bounds = (center_x - label_width / 2 - 2, center_y - label_height / 2 - 2,
                      center_x + label_width / 2 + 2, center_y + label_height / 2 + 2)
            if (bounds[0] < axes_bounds.x0 or bounds[1] < axes_bounds.y0 or
                    bounds[2] > axes_bounds.x1 or bounds[3] > axes_bounds.y1):
                continue
            line_overlap = any(intersects_segment(bounds, segment) for segment in member_segments)
            overlap_area = 0.0
            for obstacle in reserved_bounds + placed_bounds:
                overlap_width = max(0.0, min(bounds[2], obstacle[2]) - max(bounds[0], obstacle[0]))
                overlap_height = max(0.0, min(bounds[3], obstacle[3]) - max(bounds[1], obstacle[1]))
                overlap_area += overlap_width * overlap_height
            score = overlap_area + (label_width * label_height if line_overlap else 0.0)
            if score < best_score:
                best_choice, best_bounds, best_score = (center_x, center_y), bounds, score
            if score == 0:
                break
        if best_choice is None:
            continue

        center_x, center_y = best_choice
        projected_x, projected_y = axis.transData.inverted().transform((center_x, center_y))
        inverse_position = proj3d.inv_transform(
            projected_x, projected_y, projected[2], np.linalg.inv(axis.get_proj())
        )
        label_position = tuple(float(coordinate[0]) for coordinate in inverse_position)
        axis.text(*label_position, label, ha="center", va="center", color=color,
                  fontsize=font_size, fontweight=fontweight,
                  bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.88, "pad": 0.5},
                  zorder=20, clip_on=False)
        placed_bounds.append(best_bounds)


def _build_self_weight_load(model, member):
    section_props = section_properties_internal(member["section_id"])
    material_props = material_properties_internal(member["material_id"])
    area_m2 = section_props["A_mm2"] / 1_000_000.0
    load_per_length = material_props["unit_weight_kNm3"] * area_m2
    validate_load_unit("distributed", load_per_length, "kN/m")
    return MemberDistributedLoad(member_id=member["id"], direction="-Y",
                                  magnitude_kN_per_m=load_per_length, distribution_type="uniform")


def build_rev3_model():
    model = {"unit_system": ACTIVE_UNIT_SYSTEM, "nodes": [], "members": [], "load_cases": {},
             "diaphragm": None, "load_combinations": {}}
    for node in nodes_data:
        model["nodes"].append({"id": node[0], "x_m": node[1], "y_m": node[2], "z_m": node[3], "description": node[4]})
    for member in members_data:
        model["members"].append({"id": member[0], "name": member[1], "start_node": member[2], "end_node": member[3],
                                 "length_m": member[4], "description": member[5], "member_type": member[6],
                                 "material_id": member[7], "section_id": member[8]})

    model["roof_nodes"] = [5, 6, 7, 8]
    model["roof_member_ids"] = [5, 6, 7, 8]
    model["wind_nodes"] = [5, 6, 7, 8]

    dead_self_weight = LoadCase(id="DEAD_SELF_WEIGHT", name="DEAD / SELF WEIGHT", category="Dead Load",
                                description="Self weight generated from member area and material weight density (γ·A·L).",
                                self_weight_factor=1.0, use_self_weight=True)
    for member in model["members"]:
        dead_self_weight.loads.append(_build_self_weight_load(model, member))

    roof_dead = LoadCase(id="ROOF_DEAD", name="ROOF DEAD", category="Dead Load",
                         description="Uniform distributed roof-beam dead load, 5 kN/m downward in global -Y.")
    roof_live = LoadCase(id="ROOF_LIVE", name="ROOF LIVE", category="Live Load",
                         description="Uniform distributed roof-beam live load, 3 kN/m downward in global -Y.")
    for member_id in model["roof_member_ids"]:
        roof_dead.loads.append(MemberDistributedLoad(member_id, "-Y", 5.0))
        roof_live.loads.append(MemberDistributedLoad(member_id, "-Y", 3.0))

    center_load = LoadCase(id="ROOF_BEAM_CENTER_LOAD", name="ROOF BEAM CENTER LOAD", category="Member Point Load",
                           description="Center-point downward load of 5 kN on each roof beam.")
    for member_id in model["roof_member_ids"]:
        center_load.loads.append(MemberPointLoad(member_id, 0.5, "-Y", 5.0))

    wind_x = LoadCase(id="WIND_X", name="WIND X", category="Wind",
                      description="Total 10 kN lateral wind global +X, distributed equally to 4 roof nodes.")
    wind_z = LoadCase(id="WIND_Z", name="WIND Z", category="Wind",
                      description="Total 10 kN lateral wind global +Z, distributed equally to 4 roof nodes.")
    seismic_x = LoadCase(id="SEISMIC_X", name="SEISMIC X", category="Seismic",
                         description="Total 15 kN seismic global +X, distributed equally to 4 roof nodes.")
    seismic_z = LoadCase(id="SEISMIC_Z", name="SEISMIC Z", category="Seismic",
                         description="Total 15 kN seismic global +Z, distributed equally to 4 roof nodes.")
    for node_id in model["wind_nodes"]:
        wind_x.loads.append(NodalLoad(node_id, fx=2.5))
        wind_z.loads.append(NodalLoad(node_id, fz=2.5))
        seismic_x.loads.append(NodalLoad(node_id, fx=3.75))
        seismic_z.loads.append(NodalLoad(node_id, fz=3.75))

    temperature = LoadCase(id="TEMPERATURE", name="TEMPERATURE +15C", category="Temperature",
                           description="Uniform +15°C thermal strain applied to members in global FE assembly; frame restraint response requires a stiffness solver.")
    for member in model["members"]:
        temperature.loads.append(TemperatureLoad(
            member_id=member["id"],
            delta_temperature_celsius=15.0,
            reference_temperature_celsius=None,
            unit="°C",
            load_case_id="TEMPERATURE",
            restraint_condition=THERMAL_RESTRAINT_INDETERMINATE,
        ))

    model["load_cases"] = {case.id: case for case in
                           (dead_self_weight, roof_dead, roof_live, center_load, wind_x, wind_z, seismic_x, seismic_z, temperature)}
    diaphragm = Diaphragm(id="ROOF_DIAPHRAGM", name="Roof diaphragm", master_node=5,
                          constrained_nodes=[6, 7, 8], constrained_dofs=("UX", "UZ", "RY"))
    diaphragm.constraints = [(node_id, diaphragm.constrained_dofs) for node_id in diaphragm.constrained_nodes]
    model["diaphragm"] = diaphragm
    model["load_combinations"] = {
        "LRFD_1_4D": LoadCombination("LRFD_1_4D", "1.4D", "LRFD", {"DEAD_SELF_WEIGHT": 1.4, "ROOF_DEAD": 1.4}),
        "LRFD_1_2D_1_6L": LoadCombination("LRFD_1_2D_1_6L", "1.2D + 1.6L", "LRFD", {"DEAD_SELF_WEIGHT": 1.2, "ROOF_DEAD": 1.2, "ROOF_LIVE": 1.6}),
        "LRFD_1_2D_1_0W_1_0L": LoadCombination("LRFD_1_2D_1_0W_1_0L", "1.2D + 1.0W + 1.0L", "LRFD", {"DEAD_SELF_WEIGHT": 1.2, "ROOF_DEAD": 1.2, "WIND_X": 1.0, "ROOF_LIVE": 1.0}),
        "LRFD_1_2D_1_0E_1_0L": LoadCombination("LRFD_1_2D_1_0E_1_0L", "1.2D + 1.0E + 1.0L", "LRFD", {"DEAD_SELF_WEIGHT": 1.2, "ROOF_DEAD": 1.2, "SEISMIC_X": 1.0, "ROOF_LIVE": 1.0}),
        "LRFD_0_9D_1_0W": LoadCombination("LRFD_0_9D_1_0W", "0.9D + 1.0W", "LRFD", {"DEAD_SELF_WEIGHT": 0.9, "ROOF_DEAD": 0.9, "WIND_X": 1.0}),
        "LRFD_0_9D_1_0E": LoadCombination("LRFD_0_9D_1_0E", "0.9D + 1.0E", "LRFD", {"DEAD_SELF_WEIGHT": 0.9, "ROOF_DEAD": 0.9, "SEISMIC_X": 1.0}),
        "ASD_D_L": LoadCombination("ASD_D_L", "D + L", "ASD", {"DEAD_SELF_WEIGHT": 1.0, "ROOF_DEAD": 1.0, "ROOF_LIVE": 1.0}),
        "ASD_D_W": LoadCombination("ASD_D_W", "D + W", "ASD", {"DEAD_SELF_WEIGHT": 1.0, "ROOF_DEAD": 1.0, "WIND_X": 1.0}),
        "ASD_D_E": LoadCombination("ASD_D_E", "D + E", "ASD", {"DEAD_SELF_WEIGHT": 1.0, "ROOF_DEAD": 1.0, "SEISMIC_X": 1.0}),
        "THERMAL_T_VERIFICATION": LoadCombination(
            "THERMAL_T_VERIFICATION", "T only - thermal verification", "Thermal verification only; not an NSCP design combination",
            {"TEMPERATURE": 1.0},
        ),
    }
    return model


def calculate_load_case_total(case, model):
    total = 0.0
    loaded_nodes = []
    loaded_members = []
    dominant = None
    for load in case.loads:
        if isinstance(load, NodalLoad):
            total += abs(load.magnitude_kN)
            loaded_nodes.append(load.node_id)
            dominant = dominant or load.direction_label()
        elif isinstance(load, MemberDistributedLoad):
            member_length = _member_length_by_id(model, load.member_id)
            total += abs(load.total_kN(member_length))
            loaded_members.append(load.member_id)
            dominant = dominant or ("-Y" if load.direction == "-Y" else load.direction)
        elif isinstance(load, MemberPointLoad):
            total += abs(load.magnitude_kN)
            loaded_members.append(load.member_id)
            dominant = dominant or ("-Y" if load.direction == "-Y" else load.direction)
        elif isinstance(load, MemberTemperatureLoad):
            loaded_members.append(load.member_id)
            dominant = "temperature"
    return {"total_kN": total, "magnitude_kN": total, "direction": dominant or "-Y", "loaded_nodes": sorted(set(loaded_nodes)), "loaded_members": sorted(set(loaded_members))}


def validate_load_case(case, model):
    result = calculate_load_case_total(case, model)
    temperature_loads = [load for load in case.loads if isinstance(load, MemberTemperatureLoad)]
    if temperature_loads:
        temperature_values = sorted({load.delta_temperature_celsius for load in temperature_loads})
        temperature_text = ", ".join(f"{value:+g} °C" for value in temperature_values)
        summary = (f"Load Case {case.id} / Temperature change: {temperature_text} / "
               f"Assigned members: {len(result['loaded_members'])} / Mechanical resultant: 0.000 kN / "
               "Thermal strain and self-equilibrating element vectors computed; global frame restraint response is not solved.")
        return {"summary": summary, **result}
    summary = (f"Load Case {case.id} / Sum of absolute applied load magnitudes: {result['total_kN']:.3f} kN / "
               f"Loaded nodes: {len(result['loaded_nodes'])} / Loaded members: {len(result['loaded_members'])} / "
               "No equilibrium analysis performed.")
    return {"summary": summary, **result}


def assemble_combination_load_vector(combo, model):
    result = {"combo_id": combo.id, "name": combo.name, "total_kN": 0.0, "components": {}, "thermal_components": []}
    for case_id, factor in combo.factors.items():
        if case_id not in model["load_cases"]:
            raise KeyError(f"Load case '{case_id}' does not exist in model.")
        case = model["load_cases"][case_id]
        case_total = calculate_load_case_total(case, model)["total_kN"]
        result["components"][case_id] = factor * case_total
        result["total_kN"] += factor * case_total
        for load in case.loads:
            if isinstance(load, MemberTemperatureLoad):
                scaled_load = _scale_load_for_combination(load, factor)
                result["thermal_components"].append({
                    "load_case_id": case_id,
                    "factor": factor,
                    "response": calculate_temperature_member_response(scaled_load, model),
                })
    return result


def _scale_load_for_combination(load, factor):
    reverse_direction = {"+X": "-X", "-X": "+X", "+Y": "-Y", "-Y": "+Y", "+Z": "-Z", "-Z": "+Z"}
    direction_factor = factor < 0
    if isinstance(load, NodalLoad):
        return NodalLoad(load.node_id, load.fx * factor, load.fy * factor, load.fz * factor,
                         load.mx * factor, load.my * factor, load.mz * factor, load.label)
    if isinstance(load, MemberDistributedLoad):
        return MemberDistributedLoad(
            load.member_id,
            reverse_direction[load.direction] if direction_factor else load.direction,
            abs(factor) * load.magnitude_kN_per_m,
            load.distribution_type,
            load.start_fraction,
            load.end_fraction,
        )
    if isinstance(load, MemberPointLoad):
        return MemberPointLoad(
            load.member_id,
            load.location,
            reverse_direction[load.direction] if direction_factor else load.direction,
            abs(factor) * load.magnitude_kN,
        )
    if isinstance(load, MemberTemperatureLoad):
        return TemperatureLoad(
            member_id=load.member_id,
            delta_temperature_celsius=factor * load.delta_temperature_celsius,
            reference_temperature_celsius=load.reference_temperature_celsius,
            unit=load.unit,
            load_case_id=load.load_case_id,
            restraint_condition=load.restraint_condition,
        )
    raise TypeError(f"Unsupported load glyph type: {type(load).__name__}")


def build_combination_glyphs(combo, model):
    referenced_cases = []
    case_lines = []
    for case_id, factor in combo.factors.items():
        if case_id not in model["load_cases"]:
            raise KeyError(f"Load case '{case_id}' does not exist in model.")
        case = model["load_cases"][case_id]
        referenced_cases.append((case, factor))
        case_lines.append(f"{factor:g} × {case.name}")

    distributed_cases = [case.id for case, _ in referenced_cases
                         if any(isinstance(load, MemberDistributedLoad) for load in case.loads)]
    lane_indices = {
        case_id: index - (len(distributed_cases) - 1) / 2
        for index, case_id in enumerate(distributed_cases)
    }
    glyphs = []
    for case, factor in referenced_cases:
        for load in case.loads:
            scaled_load = _scale_load_for_combination(load, factor)
            geometry = _build_distributed_load_glyph(model, scaled_load) if isinstance(scaled_load, MemberDistributedLoad) else None
            glyphs.append(FactoredLoadGlyph(
                source_case=case,
                load=scaled_load,
                factor=factor,
                distributed_geometry=geometry,
                lane_index=lane_indices.get(case.id, 0.0),
            ))
    return CombinationGlyphSet(tuple(glyphs), tuple(case_lines))


def _build_combination_distributed_resultants(render_glyphs, model):
    direction_vectors = {
        "+X": (1.0, 0.0, 0.0), "-X": (-1.0, 0.0, 0.0),
        "+Y": (0.0, 1.0, 0.0), "-Y": (0.0, -1.0, 0.0),
        "+Z": (0.0, 0.0, 1.0), "-Z": (0.0, 0.0, -1.0),
    }
    grouped = {}
    for item in render_glyphs:
        load = item.load
        if isinstance(load, MemberDistributedLoad):
            key = (load.member_id, load.start_fraction, load.end_fraction)
            grouped.setdefault(key, []).append(item)

    resultants = {}
    for key, items in grouped.items():
        source_geometry = items[0].distributed_geometry
        force_per_length = [0.0, 0.0, 0.0]
        for item in items:
            load_direction = direction_vectors[item.load.direction]
            for index in range(3):
                force_per_length[index] += item.load.magnitude_kN_per_m * load_direction[index]
        resultant = math.sqrt(sum(value * value for value in force_per_length))
        if resultant <= 1e-12:
            resultants[key] = None
            continue

        force_direction = tuple(value / resultant for value in force_per_length)
        member = next(member for member in model["members"] if member["id"] == key[0])
        member_start = _node_coordinates(model, member["start_node"])
        member_end = _node_coordinates(model, member["end_node"])
        member_vector = tuple(member_end[i] - member_start[i] for i in range(3))
        member_length = math.sqrt(sum(value * value for value in member_vector))
        member_unit = tuple(value / member_length for value in member_vector)
        axial_component = sum(member_unit[i] * force_direction[i] for i in range(3))
        perpendicular = tuple(force_direction[i] - axial_component * member_unit[i] for i in range(3))
        perpendicular_length = math.sqrt(sum(value * value for value in perpendicular))
        band_direction = (tuple(-value / perpendicular_length for value in perpendicular)
                          if perpendicular_length > 1e-9 else None)
        if band_direction is None:
            lane_direction = source_geometry.arrow_offset_direction
        else:
            lane = (
                member_unit[1] * band_direction[2] - member_unit[2] * band_direction[1],
                member_unit[2] * band_direction[0] - member_unit[0] * band_direction[2],
                member_unit[0] * band_direction[1] - member_unit[1] * band_direction[0],
            )
            lane_length = math.sqrt(sum(value * value for value in lane))
            lane_direction = tuple(value / lane_length for value in lane)
        geometry = DistributedLoadGlyph(
            member_id=source_geometry.member_id,
            loaded_start=source_geometry.loaded_start,
            loaded_end=source_geometry.loaded_end,
            loaded_length_m=source_geometry.loaded_length_m,
            arrow_count=source_geometry.arrow_count,
            force_direction=force_direction,
            band_direction=band_direction,
            arrow_offset_direction=source_geometry.arrow_offset_direction,
            lane_direction=lane_direction,
        )
        dominant_source = max(items, key=lambda item: item.load.magnitude_kN_per_m).source_case.id
        resultants[key] = {"geometry": geometry, "magnitude_kN_per_m": resultant,
                   "source_glyphs": tuple(items),
                   "dominant_source_case_id": dominant_source}
    return resultants


def _render_load_figure(model, case, render_glyphs, output_path=None, show_grid=True,
                        show_load_bands=False, case_number=None, case_lines=()):
    fig = plt.figure(figsize=(16, 10))
    fig.patch.set_facecolor("white")
    ax = fig.add_subplot(111, projection="3d")
    ax.computed_zorder = False
    ax.disable_mouse_rotation()
    ax.set_facecolor("white")
    ax.set_position([0.01, 0.045, 0.76, 0.91])
    title = f"Load Case {case_number} - {case.name}" if case_number is not None else f"Load Combination - {case.name}"
    ax.set_title(title, fontsize=15, fontweight="bold", pad=14)
    node_by_id = {node["id"]: node for node in model["nodes"]}
    member_by_id = {member["id"]: member for member in model["members"]}
    legend_handles = []
    label_specs = []

    for member in model["members"]:
        start = _node_coordinates(model, member["start_node"])
        end = _node_coordinates(model, member["end_node"])
        plot_start = _plot_coordinates(start)
        plot_end = _plot_coordinates(end)
        color = "#158b78" if member["member_type"] == "column" else "#3169e8"
        ax.plot([plot_start[0], plot_end[0]], [plot_start[1], plot_end[1]], [plot_start[2], plot_end[2]], color=color, linewidth=2.4, zorder=2)
        midpoint = tuple((plot_start[i] + plot_end[i]) / 2 for i in range(3))
        label_specs.append((member["name"], midpoint, "#16478f", "bold", "member", (plot_start, plot_end)))

    for node in model["nodes"]:
        x, y, z = _plot_coordinates((node["x_m"], node["y_m"], node["z_m"]))
        ax.scatter(x, y, z, color="#f46f72", edgecolors="#27364b", linewidths=0.7, s=55, depthshade=False, zorder=4)
        is_master = node["id"] == model["diaphragm"].master_node
        node_label = f"ROOF DIAPHRAGM MASTER N{node['id']}" if is_master else f"N{node['id']}"
        node_color = "#174db5" if is_master else "#8f3439"
        label_specs.append((node_label, (x, y, z), node_color, "bold", "node", None))

    diaphragm = model["diaphragm"]
    diaphragm_nodes = [diaphragm.master_node, *diaphragm.constrained_nodes]
    for node_id in diaphragm_nodes:
        x, y, z = _plot_coordinates(_node_coordinates(model, node_id))
        ax.scatter(x, y, z, marker="s", facecolors="none", edgecolors="#2166f3", linewidths=2.0,
                   s=185, depthshade=False, zorder=5)
    master = node_by_id[diaphragm.master_node]
    master_plot = _plot_coordinates((master["x_m"], master["y_m"], master["z_m"]))
    legend_handles.append(plt.Line2D([0], [0], color="#2166f3", linewidth=2.2,
                                     label=f"Diaphragm nodes ({len(diaphragm_nodes)})"))

    direction_vectors = {
        "+X": (1.0, 0.0, 0.0), "-X": (-1.0, 0.0, 0.0),
        "+Y": (0.0, 1.0, 0.0), "-Y": (0.0, -1.0, 0.0),
        "+Z": (0.0, 0.0, 1.0), "-Z": (0.0, 0.0, -1.0),
    }
    plot_direction_vectors = {direction: _plot_coordinates(vector) for direction, vector in direction_vectors.items()}
    seen_load_legends = set()
    combination_resultants = _build_combination_distributed_resultants(render_glyphs, model) if case_lines else {}
    drawn_combination_resultants = set()
    for render_glyph in render_glyphs:
        load = render_glyph.load
        source_case = render_glyph.source_case
        color = LOAD_CASE_COLORS.get(source_case.id, "#ed5817")
        if isinstance(load, NodalLoad):
            position = _plot_coordinates(_node_coordinates(model, load.node_id))
            vector = (load.fx, load.fy, load.fz)
            magnitude = math.sqrt(sum(value * value for value in vector))
            if magnitude:
                plot_vector = _plot_coordinates(vector)
                scaled = tuple(value / magnitude * 0.8 for value in plot_vector)
                arrows = ax.quiver(*position, *scaled, color=color, arrow_length_ratio=0.2, linewidth=2.0)
                arrows.set_zorder(10)
                if not case_lines:
                    label_position = tuple(position[i] + scaled[i] for i in range(3))
                    label_specs.append((f"{magnitude:.3f} kN {load.direction_label()}",
                                        label_position, color, "bold", "load", None))
                legend_key = ("nodal", source_case.id, load.direction_label(), magnitude)
                if legend_key not in seen_load_legends:
                    prefix = f"{render_glyph.factor:g} × {source_case.name}: " if case_lines else ""
                    legend_handles.append(plt.Line2D([0], [0], color=color, linewidth=2.4,
                                                     label=f"{prefix}nodal {magnitude:g} kN {load.direction_label()}"))
                    seen_load_legends.add(legend_key)
        elif isinstance(load, MemberDistributedLoad):
            glyph = render_glyph.distributed_geometry
            visual_key = (load.member_id, load.start_fraction, load.end_fraction)
            visual_magnitude = load.magnitude_kN_per_m
            visual_color = color
            if case_lines:
                resultant = combination_resultants.get(visual_key)
                should_draw = visual_key not in drawn_combination_resultants
                drawn_combination_resultants.add(visual_key)
                if resultant is None:
                    should_draw = False
                elif should_draw:
                    glyph = resultant["geometry"]
                    visual_magnitude = resultant["magnitude_kN_per_m"]
                    visual_color = LOAD_CASE_COLORS.get(resultant["dominant_source_case_id"], color)
            else:
                should_draw = True

            if should_draw:
                start_plot = _plot_coordinates(glyph.loaded_start)
                end_plot = _plot_coordinates(glyph.loaded_end)
                force_plot = _plot_coordinates(glyph.force_direction)
                offset_direction = glyph.band_direction or glyph.arrow_offset_direction
                offset_plot = _plot_coordinates(offset_direction)
                draw_band = show_load_bands and glyph.band_direction is not None

                if draw_band:
                    near_start = tuple(start_plot[i] + offset_plot[i] * DISTRIBUTED_LOAD_BAND_GAP_M for i in range(3))
                    near_end = tuple(end_plot[i] + offset_plot[i] * DISTRIBUTED_LOAD_BAND_GAP_M for i in range(3))
                    far_start = tuple(near_start[i] + offset_plot[i] * DISTRIBUTED_LOAD_BAND_HEIGHT_M for i in range(3))
                    far_end = tuple(near_end[i] + offset_plot[i] * DISTRIBUTED_LOAD_BAND_HEIGHT_M for i in range(3))
                    fill_alpha = SELF_WEIGHT_BAND_FILL_ALPHA if source_case.use_self_weight and not case_lines else DISTRIBUTED_LOAD_BAND_FILL_ALPHA
                    band = Poly3DCollection(
                        [[near_start, near_end, far_end, far_start]],
                        facecolors=(242 / 255, 169 / 255, 130 / 255, fill_alpha),
                        edgecolors=visual_color, linewidths=0.9,
                        zorder=1,
                    )
                    ax.add_collection3d(band)
                    ax.plot([far_start[0], far_end[0]], [far_start[1], far_end[1]], [far_start[2], far_end[2]],
                            color=visual_color, linewidth=2.0, zorder=3)

                arrow_origins = []
                arrow_vectors = []
                arrow_length = DISTRIBUTED_LOAD_BAND_HEIGHT_M if draw_band else 0.28
                for index in range(glyph.arrow_count):
                    fraction = (index + 0.5) / glyph.arrow_count
                    member_point = tuple(start_plot[i] + (end_plot[i] - start_plot[i]) * fraction for i in range(3))
                    if glyph.band_direction is not None:
                        if draw_band:
                            origin_distance = DISTRIBUTED_LOAD_BAND_GAP_M + arrow_length
                            vector_length = arrow_length
                        else:
                            origin_distance = arrow_length
                            vector_length = arrow_length - 0.02
                        origin = tuple(member_point[i] + offset_plot[i] * origin_distance for i in range(3))
                        vector = tuple(force_plot[i] * vector_length for i in range(3))
                    else:
                        origin = tuple(member_point[i] + offset_plot[i] * 0.18 + force_plot[i] * 0.10 for i in range(3))
                        vector = tuple(force_plot[i] * (0.18 if draw_band else 0.20) for i in range(3))
                    arrow_origins.append(origin)
                    arrow_vectors.append(vector)
                origin_components = tuple(zip(*arrow_origins))
                vector_components = tuple(zip(*arrow_vectors))
                arrows = ax.quiver(*origin_components, *vector_components, color=visual_color,
                                   arrow_length_ratio=0.20 if draw_band else 0.22,
                                   linewidth=0.85 if draw_band else 0.9)
                arrows.set_zorder(10)

            legend_key = ("self_weight", source_case.id) if source_case.use_self_weight else (
                "distributed", source_case.id, load.magnitude_kN_per_m, load.direction
            )
            if legend_key not in seen_load_legends:
                if source_case.use_self_weight:
                    values = sorted({item.load.magnitude_kN_per_m for item in render_glyphs
                                     if item.source_case.id == source_case.id and isinstance(item.load, MemberDistributedLoad)})
                    value_text = ", ".join(f"{value:.3f}" for value in values)
                    prefix = f"{render_glyph.factor:g} × {source_case.name}: " if case_lines else "self weight: "
                    label = f"{prefix}{value_text} kN/m {load.direction}"
                else:
                    prefix = f"{render_glyph.factor:g} × {source_case.name}: " if case_lines else "distributed: "
                    label = f"{prefix}{load.magnitude_kN_per_m:g} kN/m {load.direction}"
                legend_handles.append(plt.Line2D([0], [0], color=color, linewidth=2.5, label=label))
                seen_load_legends.add(legend_key)
        elif isinstance(load, MemberPointLoad):
            member = member_by_id[load.member_id]
            start = _node_coordinates(model, member["start_node"])
            end = _node_coordinates(model, member["end_node"])
            x = start[0] + (end[0] - start[0]) * load.location
            y = start[1] + (end[1] - start[1]) * load.location
            z = start[2] + (end[2] - start[2]) * load.location
            force_plot = plot_direction_vectors.get(load.direction, (0.0, 0.0, -1.0))
            member_point = _plot_coordinates((x, y, z))
            vector = tuple(value * 0.78 for value in force_plot)
            position = tuple(member_point[i] - force_plot[i] * 0.80 for i in range(3))
            arrows = ax.quiver(*position, *vector, color=color, arrow_length_ratio=0.2, linewidth=2.0)
            arrows.set_zorder(10)
            if not case_lines:
                label_position = tuple(position[i] + vector[i] for i in range(3))
                label_specs.append((f"{load.magnitude_kN:.3f} kN {load.direction}",
                                    label_position, color, "bold", "load", None))
            point_key = ("point", source_case.id, load.location, load.magnitude_kN, load.direction)
            if point_key not in seen_load_legends:
                same_source_loads = [item.load for item in render_glyphs
                                     if item.source_case.id == source_case.id
                                     and isinstance(item.load, MemberPointLoad)
                                     and item.load.location == load.location
                                     and item.load.magnitude_kN == load.magnitude_kN
                                     and item.load.direction == load.direction]
                prefix = f"{render_glyph.factor:g} × {source_case.name}: " if case_lines else "point: "
                legend_handles.append(plt.Line2D([0], [0], color=color, linewidth=2.4,
                                                 label=f"{prefix}{load.magnitude_kN:g} kN {load.direction} on {len(same_source_loads)} members"))
                seen_load_legends.add(point_key)
        elif isinstance(load, MemberTemperatureLoad):
            member = member_by_id[load.member_id]
            start = _node_coordinates(model, member["start_node"])
            end = _node_coordinates(model, member["end_node"])
            direction = tuple(end[i] - start[i] for i in range(3))
            length = math.sqrt(sum(value * value for value in direction))
            unit_direction = tuple(value / length for value in direction)
            midpoint = tuple((start[i] + end[i]) / 2 for i in range(3))
            expansion_sign = 1.0 if load.delta_temperature_celsius >= 0.0 else -1.0
            arrow_origins = []
            arrow_vectors = []
            for end_sign in (-1.0, 1.0):
                origin = tuple(midpoint[i] + unit_direction[i] * end_sign * 0.04 for i in range(3))
                vector = tuple(unit_direction[i] * end_sign * expansion_sign * 0.28 for i in range(3))
                arrow_origins.append(_plot_coordinates(origin))
                arrow_vectors.append(_plot_coordinates(vector))
            origin_components = tuple(zip(*arrow_origins))
            vector_components = tuple(zip(*arrow_vectors))
            arrows = ax.quiver(*origin_components, *vector_components, color=color,
                               arrow_length_ratio=0.28, linewidth=1.6)
            arrows.set_zorder(10)
            x, y, z = midpoint
            label_position = _plot_coordinates((x, y + 0.13, z + 0.1))
            temperature_label = ax.text(*label_position, f"+{load.delta_temperature_celsius:g} °C",
                                        color=color, fontsize=8, fontweight="bold")
            temperature_label.set_zorder(12)
            legend_key = ("temperature", source_case.id, load.delta_temperature_celsius)
            if legend_key not in seen_load_legends:
                prefix = f"{render_glyph.factor:g} × {source_case.name}: " if case_lines else "temperature: "
                material_properties = material_properties_internal(member["material_id"])
                affected_members = sorted({
                    member_by_id[item.load.member_id]["name"]
                    for item in render_glyphs
                    if item.source_case.id == source_case.id and isinstance(item.load, MemberTemperatureLoad)
                })
                reference_label = (f"Tref {load.reference_temperature_celsius:g} °C"
                                   if load.reference_temperature_celsius is not None else "Tref unspecified")
                legend_handles.append(plt.Line2D([0], [0], color=color, linewidth=2.5,
                                                 label=(f"{prefix}{load.delta_temperature_celsius:+g} °C; "
                                                        f"α={material_properties['thermal_coefficient_micro_per_celsius']:.1f}×10⁻⁶/°C; "
                                                        f"{reference_label}; members {', '.join(affected_members)}")))
                seen_load_legends.add(legend_key)

    legend_title = "\n".join(case_lines) if case_lines else None
    ax.legend(handles=legend_handles, loc="upper left", bbox_to_anchor=(1.04, 1.0),
              borderaxespad=0, frameon=True, framealpha=0.98, fontsize=9,
              title=legend_title, title_fontsize=8)
    ax.set_xlabel("X (m)")
    ax.set_ylabel("Z (m)")
    ax.set_zlabel("Y (m) - vertical")
    ax.set_xlim(-1, 7)
    ax.set_ylim(-1, 7)
    ax.set_zlim(-1, 7)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=22, azim=-60)
    set_grid_visibility(ax, show_grid)
    fig.canvas.draw()
    _place_projected_labels(ax, label_specs)
    if output_path is not None:
        fig.savefig(output_path, dpi=180)
    return fig


def _build_load_case_glyphs(case, model):
    glyphs = []
    for load in case.loads:
        geometry = _build_distributed_load_glyph(model, load) if isinstance(load, MemberDistributedLoad) else None
        glyphs.append(FactoredLoadGlyph(case, load, 1.0, geometry, 0.0))
    return tuple(glyphs)


def plot_load_case(model, case_id, output_path=None, show_grid=True, show_load_bands=True):
    case = model["load_cases"][case_id]
    case_number = list(model["load_cases"]).index(case_id) + 1
    return _render_load_figure(
        model,
        case,
        _build_load_case_glyphs(case, model),
        output_path=output_path,
        show_grid=show_grid,
        show_load_bands=show_load_bands,
        case_number=case_number,
    )


def render_combination_figure(model, combination_id, output_path=None, show_grid=True, show_load_bands=False):
    combo = model["load_combinations"][combination_id]
    glyph_set = build_combination_glyphs(combo, model)
    combination_case = LoadCase(
        id=combo.id,
        name=combo.name,
        category="Load Combination",
        description=f"{combo.design_method} combination; glyphs are factored load inputs, not analysis results.",
    )
    return _render_load_figure(
        model,
        combination_case,
        glyph_set.glyphs,
        output_path=output_path,
        show_grid=show_grid,
        show_load_bands=show_load_bands,
        case_lines=glyph_set.case_lines,
    )


def create_load_case_viewer_html(model, output_directory=None):
    directory = Path(output_directory) if output_directory else Path(__file__).resolve().parent
    directory.mkdir(parents=True, exist_ok=True)
    figures = {}
    case_options = []
    combination_options = []
    layer_bar_buttons = "".join(
        f'<button type="button" class="layer-toggle" data-view-layer="{html.escape(key, quote=True)}" aria-pressed="true">{html.escape(label)}</button>'
        for label, key in VIEW_LAYERS
    )
    view_ribbon_buttons = "".join(
        f'<button type="button" class="layer-toggle" data-view-layer="{html.escape(key, quote=True)}" aria-pressed="true">{html.escape(label)}</button>'
        for label, key in VIEW_LAYERS
    )

    def add_figure_variants(viewer_key, title, render_figure):
        variants = {}
        for grid_on in (True, False):
            for bands_on in (True, False):
                figure = render_figure(show_grid=grid_on, show_load_bands=bands_on)
                buffer = io.BytesIO()
                figure.savefig(buffer, format="png", dpi=150)
                plt.close(figure)
                variant_key = f"{'grid' if grid_on else 'plain'}_{'bands' if bands_on else 'arrows'}"
                variants[variant_key] = "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")
        figures[viewer_key] = {"variants": variants, "title": title}

    for case_id, case in model["load_cases"].items():
        viewer_key = f"case:{case_id}"
        add_figure_variants(
            viewer_key,
            case.name,
            lambda show_grid, show_load_bands, case_id=case_id: plot_load_case(
                model, case_id, show_grid=show_grid, show_load_bands=show_load_bands
            ),
        )
        case_options.append(f'<option value="{html.escape(viewer_key, quote=True)}">{html.escape(case.name)}</option>')

    for combination_id, combo in model["load_combinations"].items():
        viewer_key = f"combination:{combination_id}"
        add_figure_variants(
            viewer_key,
            combo.name,
            lambda show_grid, show_load_bands, combination_id=combination_id: render_combination_figure(
                model, combination_id, show_grid=show_grid, show_load_bands=show_load_bands
            ),
        )
        combination_options.append(f'<option value="{html.escape(viewer_key, quote=True)}">{html.escape(combo.name)}</option>')

    options_html = (f'<optgroup label="Load cases">{"".join(case_options)}</optgroup>'
                    f'<optgroup label="Load combinations">{"".join(combination_options)}</optgroup>')

    figure_data = json.dumps(figures, ensure_ascii=True).replace("</", "<\\/")
    page = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Rev. 3 Load Case Viewer</title>
    <style>
        :root {{ font-family: "Segoe UI", sans-serif; color: #202a35; background: #f4f6f8; }}
        * {{ box-sizing: border-box; }}
        body {{ margin: 0; min-height: 100vh; }}
        header {{ min-height: 64px; display: flex; align-items: center; gap: 18px; padding: 12px 20px; background: #fff; border-bottom: 1px solid #d6dde5; }}
        h1 {{ margin: 0 auto 0 0; font-size: 18px; font-weight: 650; }}
        label {{ display: flex; align-items: center; gap: 8px; font-size: 14px; }}
        select, button {{ min-height: 38px; border: 1px solid #aeb9c5; border-radius: 4px; padding: 0 12px; background: #fff; color: inherit; font: inherit; }}
        button {{ border-color: #245bd6; background: #245bd6; color: #fff; cursor: pointer; }}
        button:hover {{ background: #1748b4; }}
        .view-tools {{ display: flex; gap: 14px; align-items: center; }}
        .view-tools nav {{ display: flex; align-items: center; gap: 6px; }}
        .view-tools nav span {{ color: #536274; font-size: 12px; font-weight: 600; }}
        .layer-toggle {{ min-height: 34px; padding: 0 10px; }}
        .layer-toggle[aria-pressed="false"] {{ color: #245bd6; background: #fff; }}
        button:focus-visible, select:focus-visible {{ outline: 3px solid #90b4ff; outline-offset: 2px; }}
        main {{ display: grid; place-items: center; min-height: calc(100vh - 64px); padding: 12px; }}
        img {{ display: block; max-width: 100%; max-height: calc(100vh - 88px); object-fit: contain; }}
        @media (max-width: 800px) {{ header {{ flex-wrap: wrap; gap: 10px; }} h1 {{ flex-basis: 100%; }} label {{ flex: 1; }} select {{ min-width: 0; max-width: 100%; }} .view-tools {{ flex-wrap: wrap; }} main {{ min-height: calc(100vh - 112px); }} img {{ max-height: calc(100vh - 136px); }} }}
    </style>
</head>
<body>
    <header>
        <h1>Rev. 3 Load Cases</h1>
        <label for="caseSelect">View <select id="caseSelect">{options_html}</select></label>
        <div class="view-tools">
            <nav class="layer-bar" aria-label="View layers"><span>Layers</span>{layer_bar_buttons}</nav>
            <nav class="view-ribbon" aria-label="View"><span>View</span>{view_ribbon_buttons}</nav>
        </div>
    </header>
    <main><img id="loadPlot" alt="Structural load case plot"></main>
    <script>
        const figures = {figure_data};
        const caseSelect = document.getElementById("caseSelect");
        const layerButtons = document.querySelectorAll("[data-view-layer]");
        const loadPlot = document.getElementById("loadPlot");
        let gridShown = true;
        let bandsShown = true;
        function updatePlot() {{
            const figure = figures[caseSelect.value];
            const gridKey = gridShown ? "grid" : "plain";
            const bandKey = bandsShown ? "bands" : "arrows";
            loadPlot.src = figure.variants[`${{gridKey}}_${{bandKey}}`];
            loadPlot.alt = `${{figure.title}}; grid ${{gridShown ? "on" : "off"}}; load bands ${{bandsShown ? "on" : "off"}}`;
        }}
        caseSelect.addEventListener("change", updatePlot);
        layerButtons.forEach(button => button.addEventListener("click", () => {{
            const layerName = button.dataset.viewLayer;
            const visible = button.getAttribute("aria-pressed") !== "true";
            if (layerName === "grid") {{
                gridShown = visible;
            }} else if (layerName === "load_band") {{
                bandsShown = visible;
            }}
            if (layerName === "grid" || layerName === "load_band") {{
                layerButtons.forEach(layerButton => {{
                    if (layerButton.dataset.viewLayer === layerName) {{
                        layerButton.setAttribute("aria-pressed", String(visible));
                    }}
                }});
            }}
            updatePlot();
        }}));
        updatePlot();
    </script>
</body>
</html>
"""
    viewer_path = directory / "rev3_load_case_viewer.html"
    viewer_path.write_text(page, encoding="utf-8")
    return viewer_path


def save_load_case_views(model, output_dir=None):
    directory = Path(output_dir) if output_dir else Path(__file__).resolve().parent
    directory.mkdir(parents=True, exist_ok=True)
    paths = []
    for case_number, case_id in enumerate(model["load_cases"], start=1):
        output_path = directory / f"rev3_load_case_{case_number}.png"
        plot_load_case(model, case_id, output_path=output_path, show_load_bands=True)
        paths.append(output_path)
    for export_number, combination_id in REPRESENTATIVE_COMBINATION_EXPORTS:
        output_path = directory / f"rev3_combination_{export_number}.png"
        figure = render_combination_figure(model, combination_id, output_path=output_path,
                                           show_load_bands=False)
        plt.close(figure)
    return paths


def build_temperature_load_verification(model):
    temperature_case = model["load_cases"]["TEMPERATURE"]
    members_by_id = {member["id"]: member for member in model["members"]}
    lines = [
        "Temperature Load Verification",
        "=============================",
        "Thermal deformation and the FE element load vector are separate from mechanical load totals.",
        "Rev. 3 has no global stiffness solver; frame restraint reactions and moments are not available.",
        "A36 alpha source: existing material entry alpha_1e5_per_F=0.65; conversion = 0.65 × 10^-5/°F × 1.8 = 11.7 × 10^-6/°C.",
        "NSCP T-combination coefficients are not adopted: the governing provision was not verifiable from an authoritative source in this workspace.",
        "THERMAL_T_VERIFICATION is an un-factored thermal verification view, not an NSCP strength-design combination.",
        "",
    ]
    for load in temperature_case.loads:
        response = calculate_temperature_member_response(load, model)
        member = members_by_id[load.member_id]
        vector = response.thermal_vector
        reference = (f"{response.reference_temperature_celsius:g} °C"
                     if response.reference_temperature_celsius is not None else "not specified")
        restrained_force = (f"{response.restrained_axial_force_kN:+.3f} kN"
                            if response.restrained_axial_force_kN is not None else "indeterminate")
        actual_expansion = (f"{response.actual_expansion_m * 1000:.3f} mm"
                            if response.actual_expansion_m is not None else "indeterminate")
        lines.extend([
            f"Member {member['name']} (ID {response.member_id})",
            f"  Reference temperature: {reference}; temperature change: {response.temperature_change_celsius:+g} °C",
            f"  Material: {response.material_name} ({response.material_id}); alpha = {response.coefficient_per_celsius * 1e6:.3f} × 10^-6/°C",
            f"  Thermal strain eps_T = alpha × dT = {response.thermal_strain:.8g} (dimensionless)",
            f"  Length: {response.member_length_m:.3f} m; free thermal expansion dL = eps_T × L = {response.free_expansion_m * 1000:.3f} mm",
            f"  Axial rigidity EA: {response.axial_rigidity_kN:.3f} kN; FE thermal pair magnitude EA × eps_T: {response.equivalent_axial_load_kN:.3f} kN",
            f"  Local 12-DOF thermal vector: N_i={vector.element_vector_local_kN[0]:+.3f} kN, N_j={vector.element_vector_local_kN[6]:+.3f} kN; net global force={vector.net_force_global_kN}",
            f"  Restraint: {response.restraint_condition}; frame restrained force/moment: {restrained_force} / indeterminate without solver; actual expansion: {actual_expansion}",
            "  Uniform temperature gives no direct element thermal moment; any frame moment requires structural solution.",
            f"  Solver result: NOT AVAILABLE. {response.response_status}",
        ])

    benchmark = calculate_temperature_member_response(
        TemperatureLoad(member_id=5, delta_temperature_celsius=15.0,
                        restraint_condition=THERMAL_RESTRAINT_FULL),
        model,
    )
    lines.extend([
        "",
        "Analytical benchmark - M5, W12X26, 6 m, idealized fully restrained axial bar (not a frame solver result)",
        f"  eps_T = 11.7 × 10^-6/°C × 15 °C = {benchmark.thermal_strain:.8g}.",
        f"  Free: dL = {benchmark.free_expansion_m * 1000:.3f} mm; axial restraint force = 0 kN.",
        f"  Fully restrained: N = -EA × eps_T = {benchmark.restrained_axial_force_kN:+.3f} kN (compression); expansion = 0 mm.",
        f"  Element FE vector is ±{benchmark.equivalent_axial_load_kN:.3f} kN and has zero net force.",
        "  Partially restrained frame response remains indeterminate; no force or moment is guessed.",
    ])
    return "\n".join(lines)


def build_verification_report(model):
    node_by_id = {node["id"]: node for node in model["nodes"]}
    member_by_id = {member["id"]: member for member in model["members"]}
    gamma = material_properties_internal(DEFAULT_MATERIAL)["unit_weight_kNm3"]
    section_mass_kg_m = {"W8X31": 31 * 0.45359237 / 0.3048,
                         "W12X26": 26 * 0.45359237 / 0.3048,
                         "W10X19": 19 * 0.45359237 / 0.3048}
    shape_weight_kN = sum(section_mass_kg_m[member["section_id"]] * member["length_m"] * 9.80665 / 1000
                          for member in model["members"])
    self_weight_kN = calculate_load_case_total(model["load_cases"]["DEAD_SELF_WEIGHT"], model)["total_kN"]
    lines = [
        "CUBE REV 3 VERIFICATION REPORT - TEN-SECTION AUDIT",
        "====================================================",
        "",
        "01. MODEL AND SCOPE",
        f"    Nodes: {len(model['nodes'])}; members: {len(model['members'])}; units: {model['unit_system']}; load cases: {len(model['load_cases'])}.",
        "    This module defines loads, combinations, element thermal vectors, reports, and visualizations. It does not solve the global frame stiffness system.",
        "",
        "02. GEOMETRY AND MEMBER ASSIGNMENTS",
        f"    Base nodes at Y=0: {sorted(node['id'] for node in model['nodes'] if node['y_m'] == 0.0)}.",
        f"    Roof nodes at Y=6: {sorted(node['id'] for node in model['nodes'] if node['y_m'] == 6.0)}.",
        f"    Roof beams: {[member['name'] for member in model['members'] if member['member_type'] == 'roof_beam']}.",
        f"    Actual materials: {sorted({member['material_id'] for member in model['members']})}; actual sections by type: "
        f"columns={COLUMN_SECTION}, roof beams={ROOF_BEAM_SECTION}, tie beams={TIE_BEAM_SECTION}.",
        "    These are not the requested A992 / W310X38.7 / W250X49.1 assignments.",
        "",
        "03. SUPPORTS AND DIAPHRAGM",
        f"    Base supports: pinned nodes {sorted(BOTTOM_NODES)} at Y=0; translations restrained, rotations free by the model support convention.",
        f"    Roof diaphragm master: N{model['diaphragm'].master_node}; constrained nodes {model['diaphragm'].constrained_nodes}; DOFs {', '.join(model['diaphragm'].constrained_dofs)}.",
        "",
        "04. MATERIAL AND THERMAL COEFFICIENT",
        f"    Active material: {get_material(DEFAULT_MATERIAL)['name']} ({DEFAULT_MATERIAL}); E={material_properties_internal(DEFAULT_MATERIAL)['E_MPa']:.1f} MPa.",
        f"    Stored A36 field alpha_1e5_per_F={get_material(DEFAULT_MATERIAL)['alpha_1e5_per_F']}; converted alpha={material_properties_internal(DEFAULT_MATERIAL)['thermal_coefficient_per_celsius'] * 1e6:.3f} × 10^-6/°C.",
        "    No RISA material workbook/sheet was found in the workspace; the coefficient is converted from the existing A36 source field.",
        "",
        "05. MECHANICAL LOAD CASE TOTALS",
    ]
    expected_case_totals = {
        "ROOF_DEAD": 120.0, "ROOF_LIVE": 72.0, "ROOF_BEAM_CENTER_LOAD": 20.0,
        "WIND_X": 10.0, "WIND_Z": 10.0, "SEISMIC_X": 15.0, "SEISMIC_Z": 15.0,
    }
    for case_id, expected in expected_case_totals.items():
        actual = calculate_load_case_total(model["load_cases"][case_id], model)["total_kN"]
        lines.append(f"    {case_id}: {actual:.3f} kN; checklist target {expected:.3f} kN; {'MATCH' if math.isclose(actual, expected, abs_tol=1e-9) else 'MISMATCH'}.")
    lines.extend([
        "    Wind/seismic per roof node: 2.500 kN / 3.750 kN respectively.",
        "    Temperature has a zero mechanical scalar total by design; its non-empty thermal vectors are detailed in Section 08.",
        "",
        "06. SELF-WEIGHT CROSS-CHECK",
        f"    gamma*A*L using current section areas: {self_weight_kN:.3f} kN (checklist target 29.815 kN).",
        f"    Nominal current shape masses times g: {shape_weight_kN:.3f} kN (checklist target 29.773 kN).",
        "    Both totals differ from the checklist because this model uses W8X31/W12X26/W10X19 rather than the specified shapes.",
        "",
        "07. COMBINATIONS AND REPRESENTATIVE EXPORTS",
        f"    Registered combinations: {len(model['load_combinations'])}; this is not the checklist target of 30.",
        "    Export rev3_combination_1.png: LRFD_1_4D. Export rev3_combination_13.png: ASD_D_L (representative file index, not registry ordinal).",
        "    THERMAL_T_VERIFICATION is a T-only verification view, not a claimed NSCP design combination.",
        "    NSCP temperature factors were not verified from an authoritative provision and are not invented here.",
        "",
        "08. TEMPERATURE LOAD VERIFICATION",
        build_temperature_load_verification(model),
        "",
        "09. EQUILIBRIUM AND SOLVER VALIDATION",
        "    Equilibrium error: NOT COMPUTED for every case. A zero value cannot be claimed without an equilibrium/stiffness solver.",
        "    The thermal element vectors are self-equilibrating pairs with zero net applied force; this is not a global frame equilibrium solution.",
        "",
        "10. TESTS AND DELIVERABLES",
        "    Run: python test_cube_solver_rev3.py (95 automated regression checks).",
        "    Deliverables: cube_solver_rev3.py; test_cube_solver_rev3.py; cube_rev3_verification_report.txt; rev3_load_case_1.png through rev3_load_case_9.png; rev3_combination_1.png and rev3_combination_13.png.",
        "    Rev H files are left untouched as fallback. Images visualize defined loads, not proof of structural analysis.",
    ])
    return "\n".join(lines)


def run_self_tests():
    print("Running Rev. 3 self-tests ...")
    assert validate_unit_system("Metric") == "Metric"
    assert validate_unit_system("Imperial") == "Imperial"
    try:
        validate_unit_system("Invalid")
        assert False, "Should have raised"
    except ValueError:
        pass
    mat = get_material("A36")
    assert mat["name"] == "ASTM A36 Steel"
    assert mat["E_ksi"] == 29000.0
    try:
        get_material("UnknownSteel")
        assert False, "Should have raised"
    except ValueError:
        pass
    props = material_properties_internal("A36")
    assert abs(props["E_MPa"] - 199948.0) < 50
    sec = get_section("W12X26")
    assert sec["A_in2"] == 7.65
    validate_model()
    model = build_rev3_model()
    assert abs(calculate_load_case_total(model["load_cases"]["ROOF_DEAD"], model)["magnitude_kN"] - 120.0) < 1e-6
    assert abs(calculate_load_case_total(model["load_cases"]["ROOF_LIVE"], model)["magnitude_kN"] - 72.0) < 1e-6
    assert abs(calculate_load_case_total(model["load_cases"]["WIND_X"], model)["magnitude_kN"] - 10.0) < 1e-6
    self_weight = calculate_load_case_total(model["load_cases"]["DEAD_SELF_WEIGHT"], model)
    assert abs(self_weight["total_kN"] - 26.685194752397464) < 1e-6
    partial_load = MemberDistributedLoad(member_id=5, direction="-Y", magnitude_kN_per_m=5.0,
                                         start_fraction=0.25, end_fraction=0.75)
    assert abs(partial_load.total_kN(_member_length_by_id(model, 5)) - 15.0) < 1e-6
    partial_case = LoadCase(id="PARTIAL", name="Partial distributed load", category="Test", description="", loads=[partial_load])
    assert abs(calculate_load_case_total(partial_case, model)["total_kN"] - 15.0) < 1e-6
    roof_glyph = _build_distributed_load_glyph(model, model["load_cases"]["ROOF_DEAD"].loads[0])
    assert abs(roof_glyph.loaded_length_m - 6.0) < 1e-9
    assert roof_glyph.arrow_count == 18
    partial_glyph = _build_distributed_load_glyph(model, partial_load)
    assert abs(partial_glyph.loaded_length_m - 3.0) < 1e-9
    assert partial_glyph.arrow_count == 9
    column_self_weight = next(load for load in model["load_cases"]["DEAD_SELF_WEIGHT"].loads if load.member_id == 9)
    assert _build_distributed_load_glyph(model, column_self_weight).band_direction is None
    assert model["diaphragm"].master_node == 5
    temperature = model["load_cases"]["TEMPERATURE"]
    assert len(temperature.loads) == len(model["members"]) == 12
    assert "+15 °C" in validate_load_case(temperature, model)["summary"]
    test_combo = model["load_combinations"]["LRFD_1_2D_1_6L"]
    assert abs(assemble_combination_load_vector(test_combo, model)["total_kN"] - 291.22223370287696) < 1e-6
    combo_glyphs = build_combination_glyphs(test_combo, model)
    factored_roof_dead = [glyph for glyph in combo_glyphs.glyphs if glyph.source_case.id == "ROOF_DEAD"]
    assert len(factored_roof_dead) == 4
    assert {glyph.load.magnitude_kN_per_m for glyph in factored_roof_dead} == {6.0}
    assert "1.2 × ROOF DEAD" in combo_glyphs.case_lines
    combo_arrow_count = sum(glyph.distributed_geometry.arrow_count for glyph in combo_glyphs.glyphs
                            if glyph.distributed_geometry is not None)
    assert combo_arrow_count > 0
    print("[OK] All Rev. 3 load-case self-tests passed.")
    print("[NOTE] Rev. 3 does not solve stiffness, reactions, member forces, or displacements.")


if __name__ == "__main__":
    from cube_solver_rev3_app import main as run_desktop_app

    run_desktop_app(solver_module=sys.modules[__name__])
