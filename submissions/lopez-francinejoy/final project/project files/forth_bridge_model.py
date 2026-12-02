"""Simplified linear-elastic 3D frame data for a Forth Bridge teaching model.

Geometry uses global X along the bridge, global Y vertical, and global Z
transverse. Units are m, kN, and MPa (material modulus). The two equal main
spans are represented at approximately half scale; side/anchor spans and
connection details are omitted.

Idealization: the full bridge is about 2.5 km long, with two principal spans
of about 521 m and a suspended portion of roughly 107 m in each. This model
keeps only those two main spans, each at approximately half scale, and omits
the anchor spans, approach spans, detailed towers, and riveted connections.
Each 260 m span is split into two 104 m cantilever arms and a centered 52 m
suspended zone. That zone is modeled continuously with lighter members rather
than as an independently supported sub-span. The deck-level truss depth is
held constant for regular panel geometry; support/tower behavior is represented
by short braced legs to fixed base nodes.

This module exports NODES, MEMBERS, member_type(), SUPPORTS, MATERIALS,
SECTIONS, load_cases, and combinations as plain Python data. Global +Y is up;
gravity and railway loads act in Y-, and transverse wind acts in Z+ or Z-.
Section properties are illustrative built-up-member equivalents, not design
properties. Combination factors are NSCP 2015-style teaching adaptations, not
validated railway-bridge load combinations.
"""

from __future__ import annotations

from math import isclose, isfinite
from typing import Any


GLOBAL_DOFS = ("DX", "DY", "DZ", "RX", "RY", "RZ")

MATERIALS = {
    "BridgeSteel": {
        "E_MPa": 200_000.0,
        "G_MPa": 76_923.0,
        "poisson": 0.30,
        "density_kg_m3": 7_850.0,
        "unit_weight_kN_m3": 77.0,
        "density_kNm3": 77.0,
        "alpha_per_C": 1.2e-5,
        "therm_1e-6_C": 12.0,
    }
}

# A, Iy, Iz, and J are in m², m⁴, m⁴, and m⁴ respectively.
# Additional A_mm2 and *_1e6mm4 fields mirror the metric section-library
# convention used by the existing frame-analysis code.
SECTIONS = {
    "Chord_Heavy": {
        "A": 0.30, "Iy": 0.12, "Iz": 0.12, "J": 0.12,
        "A_mm2": 300_000.0, "Ix_1e6mm4": 120_000.0, "Iy_1e6mm4": 120_000.0,
    },
    "Chord_Light": {
        "A": 0.18, "Iy": 0.06, "Iz": 0.06, "J": 0.06,
        "A_mm2": 180_000.0, "Ix_1e6mm4": 60_000.0, "Iy_1e6mm4": 60_000.0,
    },
    "Diagonal": {
        "A": 0.10, "Iy": 0.02, "Iz": 0.02, "J": 0.02,
        "A_mm2": 100_000.0, "Ix_1e6mm4": 20_000.0, "Iy_1e6mm4": 20_000.0,
    },
    "Vertical": {
        "A": 0.12, "Iy": 0.025, "Iz": 0.025, "J": 0.025,
        "A_mm2": 120_000.0, "Ix_1e6mm4": 25_000.0, "Iy_1e6mm4": 25_000.0,
    },
    "Lateral": {
        "A": 0.07, "Iy": 0.006, "Iz": 0.006, "J": 0.006,
        "A_mm2": 70_000.0, "Ix_1e6mm4": 6_000.0, "Iy_1e6mm4": 6_000.0,
    },
    "Tower": {
        "A": 0.40, "Iy": 0.20, "Iz": 0.20, "J": 0.20,
        "A_mm2": 400_000.0, "Ix_1e6mm4": 200_000.0, "Iy_1e6mm4": 200_000.0,
    },
}

MEMBER_GROUP_DESCRIPTIONS = {
    "Chord_Heavy": "Upper and lower longitudinal chords outside suspended zones",
    "Chord_Light": "Upper and lower longitudinal chords through suspended zones",
    "Diagonal": "Web diagonals in the two longitudinal truss planes",
    "Vertical": "Truss verticals and simplified suspended-span hangers",
    "Lateral": "Transverse floor beams and alternating upper/lower plan bracing",
    "Tower": "Braced pier legs, cross-ties, and tower X-bracing",
}


def _panel_count(length: float, panel_length: float, label: str) -> int:
    count = length / panel_length
    rounded = round(count)
    if not isclose(count, rounded, rel_tol=0.0, abs_tol=1e-9) or rounded <= 0:
        raise ValueError(f"{label} must be a positive integer multiple of panel_length")
    return int(rounded)


def build_forth_bridge_model(
    panel_length: float = 13.0,
    main_span: float = 260.0,
    suspended_span: float = 52.0,
    width: float = 15.0,
    truss_depth: float = 26.0,
    tower_height: float = 18.0,
) -> dict[str, Any]:
    """Build two cantilever main spans with a central suspended zone in each.

    The span supports are at X = 0, main_span, and 2*main_span. Within each
    span, the central suspended zone is represented as a lighter, continuous
    truss region between two cantilever arms.
    """
    dimensions = (panel_length, main_span, suspended_span, width, truss_depth, tower_height)
    if any(not isfinite(value) or value <= 0.0 for value in dimensions):
        raise ValueError("All model dimensions must be finite and greater than zero")

    panels_per_span = _panel_count(main_span, panel_length, "main_span")
    suspended_panels = _panel_count(suspended_span, panel_length, "suspended_span")
    if panels_per_span % 2 or suspended_panels % 2 or suspended_panels >= panels_per_span:
        raise ValueError(
            "main_span and suspended_span require even panel counts, with "
            "suspended_span shorter than main_span"
        )

    node_map: dict[tuple[int, str, str], int] = {}
    nodes: dict[int, tuple[float, float, float]] = {}
    next_node = 1
    half_width = width / 2.0
    total_panels = 2 * panels_per_span

    for station in range(total_panels + 1):
        x = station * panel_length
        for side in (-1, 1):
            z = side * half_width
            for chord in ("bottom", "top"):
                y = 0.0 if chord == "bottom" else truss_depth
                node_map[(station, side, chord)] = next_node
                nodes[next_node] = (x, y, z)
                next_node += 1

    support_stations = (0, panels_per_span, total_panels)
    for station in support_stations:
        x = station * panel_length
        for side in (-1, 1):
            node_map[(station, side, "base")] = next_node
            nodes[next_node] = (x, -tower_height, side * half_width)
            next_node += 1

    members: list[tuple[str, int, int]] = []
    member_groups: dict[str, str] = {}
    group_serials = {group: 0 for group in SECTIONS}

    def add_member(group: str, ni: int, nj: int) -> str:
        if ni == nj or nodes[ni] == nodes[nj]:
            raise ValueError(f"Zero-length {group} member requested")
        group_serials[group] += 1
        prefixes = {
            "Chord_Heavy": "CHH",
            "Chord_Light": "CHL",
            "Diagonal": "DIA",
            "Vertical": "VER",
            "Lateral": "LAT",
            "Tower": "TWR",
        }
        member_id = f"{prefixes[group]}_{group_serials[group]:04d}"
        members.append((member_id, ni, nj))
        member_groups[member_id] = group
        return member_id

    # Each main span has a centered suspended zone; its edges align with panels.
    light_panel_ranges: set[int] = set()
    for span_start in (0, panels_per_span):
        center = span_start + panels_per_span // 2
        first = center - suspended_panels // 2
        light_panel_ranges.update(range(first, first + suspended_panels))

    bottom_chord_members: list[str] = []
    windward_top_members: list[str] = []
    leeward_top_members: list[str] = []

    for side in (-1, 1):
        for station in range(total_panels):
            group = "Chord_Light" if station in light_panel_ranges else "Chord_Heavy"
            bottom_id = add_member(
                group,
                node_map[(station, side, "bottom")],
                node_map[(station + 1, side, "bottom")],
            )
            top_id = add_member(
                group,
                node_map[(station, side, "top")],
                node_map[(station + 1, side, "top")],
            )
            bottom_chord_members.append(bottom_id)
            (windward_top_members if side == 1 else leeward_top_members).append(top_id)

            if station % 2 == 0:
                diagonal_nodes = (
                    node_map[(station, side, "top")],
                    node_map[(station + 1, side, "bottom")],
                )
            else:
                diagonal_nodes = (
                    node_map[(station, side, "bottom")],
                    node_map[(station + 1, side, "top")],
                )
            add_member("Diagonal", *diagonal_nodes)

        for station in range(total_panels + 1):
            add_member(
                "Vertical",
                node_map[(station, side, "bottom")],
                node_map[(station, side, "top")],
            )

    for station in range(total_panels + 1):
        for chord in ("bottom", "top"):
            add_member(
                "Lateral",
                node_map[(station, -1, chord)],
                node_map[(station, 1, chord)],
            )

    # Alternating plan braces close the two chord planes into a 3D box truss.
    for station in range(total_panels):
        for chord in ("bottom", "top"):
            if station % 2 == 0:
                ni = node_map[(station, -1, chord)]
                nj = node_map[(station + 1, 1, chord)]
            else:
                ni = node_map[(station, 1, chord)]
                nj = node_map[(station + 1, -1, chord)]
            add_member("Lateral", ni, nj)

    base_nodes: list[int] = []
    for station in support_stations:
        left_base = node_map[(station, -1, "base")]
        right_base = node_map[(station, 1, "base")]
        left_bottom = node_map[(station, -1, "bottom")]
        right_bottom = node_map[(station, 1, "bottom")]
        base_nodes.extend((left_base, right_base))
        add_member("Tower", left_base, left_bottom)
        add_member("Tower", right_base, right_bottom)
        add_member("Tower", left_base, right_base)
        add_member("Tower", left_base, right_bottom)
        add_member("Tower", right_base, left_bottom)

    supports = {node_id: GLOBAL_DOFS for node_id in base_nodes}
    dead_case = {
        "id": "D",
        "name": "Dead - member self-weight",
        "description": "Steel member self-weight using the assigned section areas and unit weight",
        "type": "self_weight",
        "direction": "Y-",
        "factor": 1.0,
        "unit_weight_kN_m3": MATERIALS["BridgeSteel"]["unit_weight_kN_m3"],
    }
    sdl_case = {
        "id": "SDL",
        "name": "Superimposed dead - track and deck",
        "description": "12 kN/m total downward, split equally over the two lower chord lines",
        "type": "distributed",
        "unit": "kN/m",
        "distributed_loads": [
            {"member_id": member_id, "direction": "Y-", "magnitude": 6.0}
            for member_id in bottom_chord_members
        ],
    }
    live_case = {
        "id": "L",
        "name": "Railway live load - simplified uniform",
        "description": "80 kN/m total downward, split equally over the two lower chord lines",
        "type": "distributed",
        "unit": "kN/m",
        "distributed_loads": [
            {"member_id": member_id, "direction": "Y-", "magnitude": 40.0}
            for member_id in bottom_chord_members
        ],
    }
    wind_line_load = 1.5 * truss_depth
    wind_positive = {
        "id": "W+",
        "name": "Wind transverse +Z",
        "description": "Illustrative 1.5 kPa pressure times truss depth on the +Z face",
        "type": "distributed",
        "unit": "kN/m",
        "distributed_loads": [
            {"member_id": member_id, "direction": "Z+", "magnitude": wind_line_load}
            for member_id in windward_top_members
        ],
    }
    wind_negative = {
        "id": "W-",
        "name": "Wind transverse -Z",
        "description": "Illustrative 1.5 kPa pressure times truss depth on the -Z face",
        "type": "distributed",
        "unit": "kN/m",
        "distributed_loads": [
            {"member_id": member_id, "direction": "Z-", "magnitude": wind_line_load}
            for member_id in leeward_top_members
        ],
    }
    cases = [dead_case, sdl_case, live_case, wind_positive, wind_negative]

    def combination(name: str, method: str, factors: dict[str, float]) -> dict[str, Any]:
        return {"name": name, "method": method, "factors": factors}

    combos = [
        combination("ULS-1: 1.4D + 1.4SDL", "LRFD", {"D": 1.4, "SDL": 1.4}),
        combination("ULS-2: 1.2D + 1.2SDL + 1.6L", "LRFD",
                    {"D": 1.2, "SDL": 1.2, "L": 1.6}),
    ]
    for wind_id, sign in (("W+", "+Z"), ("W-", "-Z")):
        combos.extend([
            combination(
                f"ULS-3{sign}: 1.2D + 1.2SDL + 1.0L + 1.0W{sign}",
                "LRFD", {"D": 1.2, "SDL": 1.2, "L": 1.0, wind_id: 1.0},
            ),
            combination(
                f"ULS-4{sign}: 0.9D + 0.9SDL + 1.0W{sign}",
                "LRFD", {"D": 0.9, "SDL": 0.9, wind_id: 1.0},
            ),
            combination(
                f"SLS-2{sign}: D + SDL + 0.75L + 0.75W{sign}",
                "ASD", {"D": 1.0, "SDL": 1.0, "L": 0.75, wind_id: 0.75},
            ),
            combination(
                f"SLS-3{sign}: D + SDL + 0.6W{sign}",
                "ASD", {"D": 1.0, "SDL": 1.0, wind_id: 0.6},
            ),
        ])
    combos.append(
        combination("SLS-1: D + SDL + L", "ASD", {"D": 1.0, "SDL": 1.0, "L": 1.0})
    )

    return {
        "NODES": nodes,
        "MEMBERS": members,
        "MEMBER_GROUPS": member_groups,
        "MEMBER_GROUP_DESCRIPTIONS": MEMBER_GROUP_DESCRIPTIONS,
        "MEMBER_MATERIAL": {group: "BridgeSteel" for group in SECTIONS},
        "MEMBER_SECTION": {group: group for group in SECTIONS},
        "SUPPORTS": supports,
        "MATERIALS": MATERIALS,
        "SECTIONS": SECTIONS,
        "load_cases": cases,
        "combinations": combos,
        "geometry": {
            "approx_real_total_length_m": 2_467.0,
            "approx_real_main_span_m": 521.0,
            "approx_real_suspended_span_m": 107.0,
            "approx_real_bridge_width_m": 30.0,
            "main_span_count": 2,
            "main_span_m": main_span,
            "total_length_m": 2.0 * main_span,
            "suspended_span_m": suspended_span,
            "panel_length_m": panel_length,
            "width_m": width,
            "truss_depth_m": truss_depth,
            "tower_height_below_deck_m": tower_height,
        },
    }


MODEL = build_forth_bridge_model()
NODES = MODEL["NODES"]
MEMBERS = MODEL["MEMBERS"]
MEMBER_GROUPS = MODEL["MEMBER_GROUPS"]
MEMBER_GROUP_DESCRIPTIONS = MODEL["MEMBER_GROUP_DESCRIPTIONS"]
SUPPORTS = MODEL["SUPPORTS"]
MEMBER_MATERIAL = MODEL["MEMBER_MATERIAL"]
MEMBER_SECTION = MODEL["MEMBER_SECTION"]
load_cases = MODEL["load_cases"]
combinations = MODEL["combinations"]


def member_type(name: str, ni: int, nj: int) -> str:
    """Return the assigned section group using the cube-style callback shape."""
    del ni, nj
    try:
        return MEMBER_GROUPS[name]
    except KeyError:
        prefix = name.split("_", 1)[0]
        prefix_groups = {
            "CHH": "Chord_Heavy",
            "CHL": "Chord_Light",
            "DIA": "Diagonal",
            "VER": "Vertical",
            "LAT": "Lateral",
            "TWR": "Tower",
        }
        if prefix in prefix_groups:
            return prefix_groups[prefix]
        raise KeyError(f"Unknown bridge member ID: {name!r}") from None


def validate_model(model: dict[str, Any] | None = None) -> None:
    """Check references, nonzero lengths, positive properties, and support coverage."""
    data = MODEL if model is None else model
    nodes = data["NODES"]
    members = data["MEMBERS"]
    groups = data["MEMBER_GROUPS"]
    supports = data["SUPPORTS"]
    if not supports:
        raise ValueError("The model requires at least one fully restrained support")
    for node_id, dofs in supports.items():
        if node_id not in nodes or set(dofs) != set(GLOBAL_DOFS):
            raise ValueError(f"Support {node_id!r} must restrain all six global DOFs")
    for member_id, ni, nj in members:
        if ni not in nodes or nj not in nodes:
            raise ValueError(f"Member {member_id!r} refers to an unknown node")
        if nodes[ni] == nodes[nj]:
            raise ValueError(f"Member {member_id!r} has zero length")
        if member_id not in groups or groups[member_id] not in data["SECTIONS"]:
            raise ValueError(f"Member {member_id!r} lacks a valid section-group assignment")
    for name, properties in data["SECTIONS"].items():
        if any(not isfinite(value) or value <= 0.0 for value in properties.values()):
            raise ValueError(f"Section {name!r} must have positive finite properties")
    member_ids = {member_id for member_id, _, _ in members}
    for case in data["load_cases"]:
        for load in case.get("distributed_loads", []):
            if load["member_id"] not in member_ids:
                raise ValueError(f"Load case {case['id']!r} refers to an unknown member")
    case_ids = {case["id"] for case in data["load_cases"]}
    for combo in data["combinations"]:
        if not set(combo["factors"]).issubset(case_ids):
            raise ValueError(f"Combination {combo['name']!r} refers to an unknown load case")


validate_model()
