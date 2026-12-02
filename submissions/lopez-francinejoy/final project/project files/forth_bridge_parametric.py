"""Parametric, simplified 3D frame geometry for a Forth Bridge teaching model.

The bridge is idealized as two tower-supported cantilever trusses, a central
suspended truss between their inner tips, and short outer anchor arms. Member
centerlines are used throughout; riveted connections, detailed tower geometry,
approach spans, and nonlinear/cable behavior are omitted.
"""

from __future__ import annotations

from math import isfinite


# Built-up equivalent properties for a linear-elastic frame model.
# A is m^2; Iy, Iz, and J are m^4. Values are teaching-model estimates.
SECTIONS = {
    "chord_top": {"A": 0.30, "Iy": 0.12, "Iz": 0.12, "J": 0.12},
    "chord_bot": {"A": 0.30, "Iy": 0.12, "Iz": 0.12, "J": 0.12},
    "diagonal": {"A": 0.10, "Iy": 0.02, "Iz": 0.02, "J": 0.02},
    "vertical": {"A": 0.12, "Iy": 0.025, "Iz": 0.025, "J": 0.025},
    "lateral": {"A": 0.07, "Iy": 0.006, "Iz": 0.006, "J": 0.006},
    "tower": {"A": 0.40, "Iy": 0.20, "Iz": 0.20, "J": 0.20},
}

MATERIAL = {
    "name": "Structural steel",
    "E_MPa": 200_000.0,
    "G_MPa": 76_923.0,
    "density_kg_m3": 7_850.0,
    "unit_weight_kN_m3": 77.0,
    "poisson": 0.30,
    "alpha_per_C": 1.2e-5,
}

GLOBAL_DOFS = ("DX", "DY", "DZ", "RX", "RY", "RZ")
FIXED_SUPPORT = (1, 1, 1, 1, 1, 1)


def build_forth_bridge(scale: float = 0.5, panels_per_cantilever: int = 6):
    """Generate nodes, frame members, fixed supports, and section groups.

    Dimensions are based on approximate real proportions: two 207 m cantilever
    arms per main assembly, a 107 m central suspended span, a 30 m bridge width,
    a 100 m truss depth, and 60 m simplified pier height. `scale` applies to all
    dimensions. `panels_per_cantilever` sets the panel count in each arm; the
    suspended span gets a proportional, rounded panel count.

    The model has two tower lines supporting the inward cantilevers and equal
    outer anchor arms for balance. All fixed supports are at tower-leg bases.
    """
    if not isfinite(scale) or scale <= 0.0:
        raise ValueError("scale must be a finite number greater than zero")
    if isinstance(panels_per_cantilever, bool) or not isinstance(panels_per_cantilever, int):
        raise TypeError("panels_per_cantilever must be an integer")
    if panels_per_cantilever < 2:
        raise ValueError("panels_per_cantilever must be at least 2")

    cantilever_length = 207.0 * scale
    suspended_length = 107.0 * scale
    width = 30.0 * scale
    truss_depth = 100.0 * scale
    tower_height = 60.0 * scale
    suspended_panels = max(
        1,
        round(panels_per_cantilever * suspended_length / cantilever_length),
    )

    # Divide the bridge into outer arm, inward cantilever, suspended span,
    # inward cantilever, and outer arm stations.
    x_stations = [0.0]
    for span_length, panel_count in (
        (cantilever_length, panels_per_cantilever),
        (cantilever_length, panels_per_cantilever),
        (suspended_length, suspended_panels),
        (cantilever_length, panels_per_cantilever),
        (cantilever_length, panels_per_cantilever),
    ):
        start = x_stations[-1]
        x_stations.extend(
            start + span_length * panel / panel_count
            for panel in range(1, panel_count + 1)
        )

    nodes: dict[int, tuple[float, float, float]] = {}
    station_nodes: dict[tuple[int, int, str], int] = {}
    next_node_id = 1
    half_width = width / 2.0

    # Two parallel longitudinal truss planes, each with top and bottom chords.
    for station, x in enumerate(x_stations):
        for side in (-1, 1):
            for chord, y in (("bot", 0.0), ("top", truss_depth)):
                node_id = next_node_id
                next_node_id += 1
                nodes[node_id] = (x, y, side * half_width)
                station_nodes[(station, side, chord)] = node_id

    members: list[tuple[str, int, int]] = []
    member_groups: dict[str, str] = {}
    next_member_number = 1

    def add_member(group: str, node_i: int, node_j: int) -> None:
        nonlocal next_member_number
        member_id = f"M{next_member_number}"
        next_member_number += 1
        members.append((member_id, node_i, node_j))
        member_groups[member_id] = group

    # Main top/bottom chords, web diagonals, and verticals.
    for station in range(len(x_stations) - 1):
        for side in (-1, 1):
            for chord, group in (("top", "chord_top"), ("bot", "chord_bot")):
                add_member(
                    group,
                    station_nodes[(station, side, chord)],
                    station_nodes[(station + 1, side, chord)],
                )

            if station % 2 == 0:
                diagonal = ("top", "bot")
            else:
                diagonal = ("bot", "top")
            add_member(
                "diagonal",
                station_nodes[(station, side, diagonal[0])],
                station_nodes[(station + 1, side, diagonal[1])],
            )

        for side in (-1, 1):
            add_member(
                "vertical",
                station_nodes[(station, side, "bot")],
                station_nodes[(station, side, "top")],
            )

    # Floor beams and alternating plan bracing make the truss spatial.
    for station in range(len(x_stations)):
        for chord in ("top", "bot"):
            add_member(
                "lateral",
                station_nodes[(station, -1, chord)],
                station_nodes[(station, 1, chord)],
            )

    for station in range(len(x_stations) - 1):
        for chord in ("top", "bot"):
            if station % 2 == 0:
                ends = (
                    station_nodes[(station, -1, chord)],
                    station_nodes[(station + 1, 1, chord)],
                )
            else:
                ends = (
                    station_nodes[(station, 1, chord)],
                    station_nodes[(station + 1, -1, chord)],
                )
            add_member("lateral", *ends)

    # Towers sit under the junctions of the outer and inward cantilever arms.
    left_tower_station = panels_per_cantilever
    right_tower_station = 3 * panels_per_cantilever + suspended_panels
    supports: dict[int, tuple[int, ...]] = {}

    for station in (left_tower_station, right_tower_station):
        x = x_stations[station]
        base_nodes = []
        for side in (-1, 1):
            base_node = next_node_id
            next_node_id += 1
            nodes[base_node] = (x, -tower_height, side * half_width)
            base_nodes.append(base_node)
            supports[base_node] = FIXED_SUPPORT
            add_member(
                "tower",
                base_node,
                station_nodes[(station, side, "bot")],
            )

        # A braced transverse tower frame transfers loads between the two legs.
        add_member("tower", base_nodes[0], base_nodes[1])
        add_member(
            "tower",
            base_nodes[0],
            station_nodes[(station, 1, "bot")],
        )
        add_member(
            "tower",
            base_nodes[1],
            station_nodes[(station, -1, "bot")],
        )

    print(
        f"Forth Bridge teaching model: {len(nodes)} nodes, {len(members)} members; "
        f"cantilever arms={cantilever_length:.2f} m, "
        f"suspended span={suspended_length:.2f} m, "
        f"total length={x_stations[-1]:.2f} m (scale={scale:g})"
    )
    return nodes, members, supports, member_groups


def build_load_cases(members, member_groups):
    """Return simple global-axis load-case stubs for later solver integration.

    Self-weight requires the solver to calculate each member's weight from its
    section area and MATERIAL['unit_weight_kN_m3'].
    """
    bottom_chords = [
        member_id
        for member_id, _, _ in members
        if member_groups[member_id] == "chord_bot"
    ]
    top_chords = [
        member_id
        for member_id, _, _ in members
        if member_groups[member_id] == "chord_top"
    ]
    return {
        "Dead": {
            "type": "self_weight",
            "direction": "Y-",
            "unit_weight_kN_m3": MATERIAL["unit_weight_kN_m3"],
        },
        "Live": {
            "type": "uniform_member_load",
            "direction": "Y-",
            "unit": "kN/m",
            "magnitude": 20.0,
            "member_ids": bottom_chords,
        },
        "Wind": {
            "type": "uniform_member_load",
            "direction": "Z+",
            "unit": "kN/m",
            "magnitude": 10.0,
            "member_ids": top_chords,
        },
    }


if __name__ == "__main__":
    nodes, members, supports, groups = build_forth_bridge()
    print(len(nodes), len(members))
