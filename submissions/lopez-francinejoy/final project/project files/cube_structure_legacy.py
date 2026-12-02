"""Simplified, parametric 3D frame geometry for the Forth Bridge.

This module keeps the geometry API used by the existing Rev. 3 solver:
NODES, MEMBERS, L, RELEASES, local_axes(), and member_type(). Geometry is in
metres. The model represents the two main piers, the cantilever arms and
backspans, and the central suspended span with regular centerline members.

The dimensions are reduced to 19% of approximate bridge dimensions for a
teaching model. Member properties are illustrative equivalent built-up steel
sections, not design or assessment properties.
"""

from __future__ import annotations

import math

import numpy as np


MODEL_SCALE = 0.19
PANELS_PER_CANTILEVER = 5
GLOBAL_DOFS = ("DX", "DY", "DZ", "RX", "RY", "RZ")
RESTRAINED = ("DX", "DY", "DZ")

# Equivalent built-up section properties; A in m^2 and inertias in m^4.
SECTIONS = {
    "Chord_Heavy": {
        "type": "built-up box", "A": 0.08, "Iy": 0.015, "Iz": 0.015, "J": 0.025,
    },
    "Chord_Light": {
        "type": "built-up box", "A": 0.05, "Iy": 0.008, "Iz": 0.008, "J": 0.014,
    },
    "Diagonal": {
        "type": "built-up box", "A": 0.03, "Iy": 0.003, "Iz": 0.003, "J": 0.005,
    },
    "Vertical": {
        "type": "built-up box", "A": 0.04, "Iy": 0.004, "Iz": 0.004, "J": 0.007,
    },
    "Lateral": {
        "type": "built-up box", "A": 0.02, "Iy": 0.0015, "Iz": 0.0015, "J": 0.0025,
    },
    "Tower": {
        "type": "built-up box", "A": 0.12, "Iy": 0.035, "Iz": 0.035, "J": 0.055,
    },
}

MATERIALS = {
    "BridgeSteel": {
        "type": "Steel",
        "E_MPa": 200_000.0,
        "G_MPa": 76_923.0,
        "Nu": 0.30,
        "therm_1e-6_C": 12.0,
        "density_kNm3": 77.0,
        "Fy_MPa": 250.0,
        "Fu_MPa": 400.0,
    }
}


def build_forth_bridge(
    scale: float = MODEL_SCALE,
    panels_per_cantilever: int = PANELS_PER_CANTILEVER,
):
    """Generate a three-span cantilever bridge with two tall main towers.

    The approximate real proportions used are 207 m back/cantilever arms,
    a 107 m central suspended span, a 30 m bridge width, a 100 m truss depth,
    and a 60 m pier height. Every length is multiplied by ``scale``. The
    centerline idealization omits approach spans, riveted joints, cables, and
    detailed cross-sections. The two tower lines are the only supported
    locations; their bases are pinned (translations restrained, rotations free).

    Returns ``(nodes, members, supports, member_groups)``.
    """
    if not math.isfinite(scale) or scale <= 0.0:
        raise ValueError("scale must be a finite number greater than zero")
    if isinstance(panels_per_cantilever, bool) or not isinstance(
        panels_per_cantilever, int
    ):
        raise TypeError("panels_per_cantilever must be an integer")
    if panels_per_cantilever < 2:
        raise ValueError("panels_per_cantilever must be at least 2")

    cantilever_length = 207.0 * scale
    suspended_length = 107.0 * scale
    bridge_width = 30.0 * scale
    truss_depth = 100.0 * scale
    pier_height = 60.0 * scale
    tower_crown_rise = 180.0 * scale
    tower_cap_height = 80.0 * scale
    suspended_panels = max(
        1,
        round(panels_per_cantilever * suspended_length / cantilever_length),
    )

    # From left to right: backspan, left cantilever, suspended span,
    # right cantilever, and backspan. The main piers are stations 1 and 4.
    segments = (
        (cantilever_length, panels_per_cantilever),
        (cantilever_length, panels_per_cantilever),
        (suspended_length, suspended_panels),
        (cantilever_length, panels_per_cantilever),
        (cantilever_length, panels_per_cantilever),
    )
    x_stations = [0.0]
    for segment_length, panel_count in segments:
        segment_start = x_stations[-1]
        x_stations.extend(
            segment_start + segment_length * panel / panel_count
            for panel in range(1, panel_count + 1)
        )

    # Locate the two pier lines and vary the top-chord height to form the
    # characteristic high-at-towers, low-at-cantilever-tips silhouette.
    left_pier_station = panels_per_cantilever
    right_pier_station = 3 * panels_per_cantilever + suspended_panels
    tower_stations = (left_pier_station, right_pier_station)
    tower_x = tuple(x_stations[index] for index in tower_stations)
    deck_elevation = pier_height
    half_width = bridge_width / 2.0

    nodes: dict[int, tuple[float, float, float]] = {}
    chord_nodes: dict[tuple[int, int, str], int] = {}
    node_id = 1
    for station, x in enumerate(x_stations):
        nearest_tower_distance = min(abs(x - pier_x) for pier_x in tower_x)
        taper = max(0.0, 1.0 - nearest_tower_distance / cantilever_length)
        top_elevation = deck_elevation + truss_depth + tower_crown_rise * taper
        for side in (-1, 1):
            for chord, y in (
                ("bottom", deck_elevation),
                ("top", top_elevation),
            ):
                nodes[node_id] = (x, y, side * half_width)
                chord_nodes[(station, side, chord)] = node_id
                node_id += 1

    members: list[tuple[str, int, int]] = []
    member_groups: dict[str, str] = {}
    member_number = 1

    def add_member(group: str, node_i: int, node_j: int) -> None:
        nonlocal member_number
        if node_i == node_j:
            raise ValueError(f"Cannot create zero-length member in {group}")
        member_id = f"M{member_number}"
        member_number += 1
        members.append((member_id, node_i, node_j))
        member_groups[member_id] = group

    suspended_start = 2 * panels_per_cantilever
    suspended_end = suspended_start + suspended_panels

    # Longitudinal bottom chords come first to preserve the solver's M5-M8
    # sample member-load references; top chords and web diagonals follow.
    for station in range(len(x_stations) - 1):
        for side in (-1, 1):
            add_member(
                "Chord_Heavy",
                chord_nodes[(station, side, "bottom")],
                chord_nodes[(station + 1, side, "bottom")],
            )

    for station in range(len(x_stations) - 1):
        top_group = (
            "Chord_Light"
            if suspended_start <= station < suspended_end
            else "Chord_Heavy"
        )
        for side in (-1, 1):
            add_member(
                top_group,
                chord_nodes[(station, side, "top")],
                chord_nodes[(station + 1, side, "top")],
            )
            diagonal_ends = (
                ("top", "bottom") if station % 2 == 0 else ("bottom", "top")
            )
            add_member(
                "Diagonal",
                chord_nodes[(station, side, diagonal_ends[0])],
                chord_nodes[(station + 1, side, diagonal_ends[1])],
            )

    # Truss verticals connect the deck-level and upper chord at each panel.
    for station in range(len(x_stations)):
        for side in (-1, 1):
            add_member(
                "Vertical",
                chord_nodes[(station, side, "bottom")],
                chord_nodes[(station, side, "top")],
            )

    # Floor beams and alternating plan diagonals brace the two truss planes.
    for station in range(len(x_stations)):
        for chord in ("bottom", "top"):
            add_member(
                "Lateral",
                chord_nodes[(station, -1, chord)],
                chord_nodes[(station, 1, chord)],
            )
    for station in range(len(x_stations) - 1):
        for chord in ("bottom", "top"):
            sides = (-1, 1) if station % 2 == 0 else (1, -1)
            add_member(
                "Lateral",
                chord_nodes[(station, sides[0], chord)],
                chord_nodes[(station + 1, sides[1], chord)],
            )

    supports: dict[int, tuple[int, int, int, int, int, int]] = {}
    for station in tower_stations:
        x = x_stations[station]
        base_nodes = []
        crown_nodes = []

        # Tower legs rise from the only support nodes up to the deck chord.
        for side in (-1, 1):
            base_node = node_id
            node_id += 1
            nodes[base_node] = (x, 0.0, side * half_width)
            supports[base_node] = (1, 1, 1, 0, 0, 0)
            base_nodes.append(base_node)
            add_member(
                "Tower",
                base_node,
                chord_nodes[(station, side, "bottom")],
            )

            # Tower tops extend above the high cantilever chord.
            crown_node = node_id
            node_id += 1
            top_y = nodes[chord_nodes[(station, side, "top")]][1]
            nodes[crown_node] = (x, top_y + tower_cap_height, side * half_width)
            crown_nodes.append(crown_node)
            add_member(
                "Tower",
                chord_nodes[(station, side, "top")],
                crown_node,
            )

        # Cross-ties and diagonals triangulate each tower in the transverse view.
        add_member("Tower", base_nodes[0], base_nodes[1])
        add_member(
            "Tower", base_nodes[0], chord_nodes[(station, 1, "bottom")]
        )
        add_member(
            "Tower", base_nodes[1], chord_nodes[(station, -1, "bottom")]
        )
        add_member("Tower", crown_nodes[0], crown_nodes[1])
        add_member(
            "Tower", chord_nodes[(station, -1, "top")], crown_nodes[1]
        )
        add_member(
            "Tower", chord_nodes[(station, 1, "top")], crown_nodes[0]
        )

    return nodes, members, supports, member_groups


NODES, MEMBERS, SUPPORTS, MEMBER_GROUPS = build_forth_bridge()
L = max(x for x, _, _ in NODES.values())
ROOF_ELEVATION = MODEL_SCALE * 60.0
DECK_NODE_IDS = [
    node_id for node_id, point in NODES.items()
    if math.isclose(point[1], ROOF_ELEVATION, abs_tol=1e-9)
]
DECK_MEMBER_IDS = [
    member_id for member_id, node_i, node_j in MEMBERS
    if math.isclose(NODES[node_i][1], ROOF_ELEVATION, abs_tol=1e-9)
    and math.isclose(NODES[node_j][1], ROOF_ELEVATION, abs_tol=1e-9)
]
RELEASES: dict[str, tuple[str, str]] = {}

# The existing analysis code reads these per-member-type maps and SI fields.
MEMBER_MATERIAL = {group: "BridgeSteel" for group in SECTIONS}
MEMBER_SECTION = {group: group for group in SECTIONS}
MEMBER_SECTION_METRIC = {
    group: f"Equivalent-{group}" for group in SECTIONS
}

# Compatibility fields for the existing Rev. 3 report/analysis helpers.
for _group, _section in SECTIONS.items():
    _section["A_mm2"] = _section["A"] * 1e6
    _section["Ix_1e6mm4"] = _section["Iz"] * 1e6
    _section["Iy_1e6mm4"] = _section["Iy"] * 1e6
    _section["A_in2"] = _section["A"] / (0.0254**2)
    _section["Ix_in4"] = _section["Iz"] / (0.0254**4)
    _section["label_metric"] = MEMBER_SECTION_METRIC[_group]
    _section["W_kgm"] = None


def member_type(name: str, ni: int, nj: int) -> str:
    """Return the section-group name for the solver's member callback API."""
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
    """Raise ValueError if generated member references or section mappings fail."""
    if not NODES or not MEMBERS or not SUPPORTS:
        raise ValueError("Bridge geometry, members, and supports must be nonempty")
    for node_id in SUPPORTS:
        if node_id not in NODES:
            raise ValueError(f"Support node {node_id} does not exist")
    for member_id, node_i, node_j in MEMBERS:
        if node_i not in NODES or node_j not in NODES or node_i == node_j:
            raise ValueError(f"Member {member_id} has invalid node references")
        if member_id not in MEMBER_GROUPS or MEMBER_GROUPS[member_id] not in SECTIONS:
            raise ValueError(f"Member {member_id} has no valid section group")


validate_model()
