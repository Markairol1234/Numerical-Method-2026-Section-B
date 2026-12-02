"""CSV-backed Forth Bridge model used by the solver and viewer.

The analytical geometry is loaded from ``model_data``. CSV coordinates are
remapped from file (X, Y, Z) to solver (X, Z, Y), so solver Y is vertical.
The separate visual-context CSV is exposed only for faint viewer overlays.
"""

from __future__ import annotations

import csv
import math
from pathlib import Path
from statistics import median

import numpy as np


MODEL_SCALE = 1.0
GLOBAL_DOFS = ("DX", "DY", "DZ", "RX", "RY", "RZ")
RESTRAINED = ("DX", "DY", "DZ")
DATA_DIR = Path(__file__).resolve().parent / "model_data"


def _read_csv(name: str) -> list[dict[str, str]]:
    path = DATA_DIR / name
    with path.open("r", newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


_node_rows = _read_csv("nodes.csv")
_member_rows = _read_csv("members.csv")
_support_rows = _read_csv("supports.csv")
_visual_rows = _read_csv("visual_context.csv")

NODES = {
    int(row["node_id"]): (
        float(row["x_m"]),
        float(row["z_m"]),
        float(row["y_m"]),
    )
    for row in _node_rows
}
MEMBERS = [
    (f"M{int(row['member_id'])}", int(row["start_node"]), int(row["end_node"]))
    for row in _member_rows
]
MEMBER_GROUPS = {
    f"M{int(row['member_id'])}": row["group"]
    for row in _member_rows
}
SUPPORTS = {
    int(row["node_id"]): (1, 1, 1, 0, 0, 0)
    for row in _support_rows
}
VISUAL_CONTEXT = [
    (
        (float(row["x1_m"]), float(row["z1_m"]), float(row["y1_m"])),
        (float(row["x2_m"]), float(row["z2_m"]), float(row["y2_m"])),
    )
    for row in _visual_rows
]

L = max(x for x, _, _ in NODES.values())
DECK_MEMBER_IDS = [
    member_id
    for member_id, _, _ in MEMBERS
    if MEMBER_GROUPS[member_id] in {"DECK_CHORD", "FLOOR_BEAM"}
]
_deck_member_id_set = set(DECK_MEMBER_IDS)
DECK_NODE_IDS = sorted({
    node_id
    for member_id, node_i, node_j in MEMBERS
    if member_id in _deck_member_id_set
    for node_id in (node_i, node_j)
})
ROOF_ELEVATION = median(NODES[node_id][1] for node_id in DECK_NODE_IDS)
RELEASES: dict[str, tuple[str, str]] = {}

_SECTION_DATA = {
    "MAIN_TOWER_LEG": (0.60, 0.80, 0.80, 1.00),
    "PIER": (1.00, 2.00, 2.00, 3.00),
    "UPPER_CHORD": (0.35, 0.30, 0.30, 0.40),
    "LOWER_CHORD": (0.30, 0.25, 0.25, 0.35),
    "MAIN_DIAGONAL": (0.15, 0.05, 0.05, 0.08),
    "MAIN_POST": (0.30, 0.10, 0.10, 0.15),
    "DECK_CHORD": (0.08, 0.02, 0.02, 0.03),
    "DECK_WEB": (0.04, 0.005, 0.005, 0.008),
    "DECK_POST": (0.04, 0.005, 0.005, 0.008),
    "FLOOR_BEAM": (0.05, 0.01, 0.01, 0.015),
    "DECK_PLAN_BRACE": (0.02, 0.002, 0.002, 0.003),
    "BOTTOM_TRANSVERSE": (0.05, 0.01, 0.01, 0.015),
    "TOP_TRANSVERSE": (0.05, 0.01, 0.01, 0.015),
    "TOP_LATERAL": (0.03, 0.004, 0.004, 0.006),
}
GROUP_TO_SECTION = {group: group for group in _SECTION_DATA}
SECTIONS = {
    group: {
        "type": "assumed built-up steel",
        "A": area,
        "Iy": iy,
        "Iz": iz,
        "J": torsion,
        "A_mm2": area * 1e6,
        "Ix_1e6mm4": iz * 1e6,
        "Iy_1e6mm4": iy * 1e6,
        "A_in2": area / (0.0254**2),
        "Ix_in4": iz / (0.0254**4),
        "label_metric": f"Assumed-{group}",
        "W_kgm": None,
    }
    for group, (area, iy, iz, torsion) in _SECTION_DATA.items()
}
MATERIALS = {
    "BridgeSteel": {
        "type": "Steel (assumed)",
        "E_MPa": 200_000.0,
        "G_MPa": 76_923.0,
        "Nu": 0.30,
        "therm_1e-6_C": 12.0,
        "density_kNm3": 77.0,
        "Fy_MPa": 250.0,
        "Fu_MPa": 400.0,
    }
}
MEMBER_SECTION = dict(GROUP_TO_SECTION)
MEMBER_MATERIAL = {group: "BridgeSteel" for group in GROUP_TO_SECTION}
MEMBER_SECTION_METRIC = {
    group: f"Assumed-{group}" for group in GROUP_TO_SECTION
}
GROUP_COLORS = {
    "MAIN_TOWER_LEG": "#6c5b7b",
    "PIER": "#5b6573",
    "UPPER_CHORD": "#247ba0",
    "LOWER_CHORD": "#19324f",
    "MAIN_DIAGONAL": "#e76f51",
    "MAIN_POST": "#f4a261",
    "DECK_CHORD": "#2a9d8f",
    "DECK_WEB": "#61a5c2",
    "DECK_POST": "#e9c46a",
    "FLOOR_BEAM": "#90be6d",
    "DECK_PLAN_BRACE": "#577590",
    "BOTTOM_TRANSVERSE": "#8d99ae",
    "TOP_TRANSVERSE": "#bc6c25",
    "TOP_LATERAL": "#6d597a",
}


def member_type(name: str, ni: int, nj: int) -> str:
    """Return the CSV member group through the solver callback API."""
    del ni, nj
    try:
        return MEMBER_GROUPS[name]
    except KeyError:
        raise KeyError(f"Unknown bridge member ID: {name!r}") from None


def local_axes(ni: int, nj: int, beta: float = 0.0):
    """Return member length and three local unit axes in global coordinates."""
    start = np.asarray(NODES[ni], dtype=float)
    end = np.asarray(NODES[nj], dtype=float)
    direction = end - start
    length = float(np.linalg.norm(direction))
    if length == 0.0:
        raise ValueError(f"Member between nodes {ni} and {nj} has zero length")

    axis_1 = direction / length
    reference = np.array([0.0, 1.0, 0.0])
    if abs(float(np.dot(axis_1, reference))) > 0.999:
        reference = np.array([0.0, 0.0, 1.0])
    axis_3 = np.cross(axis_1, reference)
    axis_3 /= np.linalg.norm(axis_3)
    axis_2 = np.cross(axis_3, axis_1)

    angle = math.radians(beta)
    cosine, sine = math.cos(angle), math.sin(angle)
    return (
        length,
        axis_1,
        axis_2 * cosine + axis_3 * sine,
        -axis_2 * sine + axis_3 * cosine,
    )


def validate_model() -> None:
    """Raise ValueError if CSV geometry, supports, or section maps are invalid."""
    if not NODES or not MEMBERS or not SUPPORTS:
        raise ValueError("Bridge geometry, members, and supports must be nonempty")
    for node_id in SUPPORTS:
        if node_id not in NODES:
            raise ValueError(f"Support node {node_id} does not exist")
    for member_id, node_i, node_j in MEMBERS:
        if node_i not in NODES or node_j not in NODES or node_i == node_j:
            raise ValueError(f"Member {member_id} has invalid node references")
        group = MEMBER_GROUPS.get(member_id)
        if group not in SECTIONS or group not in MEMBER_MATERIAL:
            raise ValueError(f"Member {member_id} has no valid section or material")
    if set(GROUP_TO_SECTION) != set(_SECTION_DATA):
        raise ValueError("Section mapping does not cover the configured CSV groups")


validate_model()
