"""Small analytical benchmarks for the Rev. 3 3D frame element.

Run from this directory with ``python rev3_benchmarks.py``. The portal
benchmark compares the 3D element assembly with a separately assembled 2D
Euler-Bernoulli frame model of the same small pinned-base portal.
"""

from __future__ import annotations

from typing import Any

import numpy as np

import cube_structure_rev4 as geometry
import rev3_analysis as analysis
from rev3_loads import MemberDistributedLoad


def _relative_error(actual: float, expected: float) -> float:
    return abs(actual - expected) / max(abs(expected), np.finfo(float).tiny)


def _benchmark_cantilever() -> dict[str, float | str]:
    member_id = next(
        member_id for member_id, _, _ in geometry.MEMBERS
        if geometry.MEMBER_GROUPS[member_id] == "DECK_CHORD"
    )
    node_i, node_j = next(
        (ni, nj) for mid, ni, nj in geometry.MEMBERS if mid == member_id
    )
    stiffness, _ = analysis.element_stiffness_global(member_id)
    load = np.zeros(12)
    load[7] = -1.0
    free = np.arange(6, 12)
    displacement = np.zeros(12)
    displacement[free] = np.linalg.solve(
        stiffness[np.ix_(free, free)], load[free]
    )

    length = geometry.local_axes(node_i, node_j)[0]
    inertia = analysis.member_properties(member_id)["Ix"]
    modulus = analysis.member_properties(member_id)["E"]
    expected = length**3 / (3.0 * modulus * inertia)
    actual = abs(float(displacement[7]))
    return {
        "benchmark": "1-element cantilever; 1 kN tip load",
        "actual_m": actual,
        "reference_m": expected,
        "absolute_error_m": abs(actual - expected),
        "relative_error_pct": 100.0 * _relative_error(actual, expected),
    }


def _benchmark_simply_supported_beam() -> dict[str, float | str]:
    deck_chords = [
        (member_id, ni, nj)
        for member_id, ni, nj in geometry.MEMBERS
        if geometry.MEMBER_GROUPS[member_id] == "DECK_CHORD"
    ]
    first = deck_chords[0]
    second = next(
        member for member in deck_chords
        if member[0] != first[0] and member[1] == first[2]
    )
    member_ids = (first[0], second[0])
    member_ends = [
        next((ni, nj) for mid, ni, nj in geometry.MEMBERS if mid == member_id)
        for member_id in member_ids
    ]
    node_ids = sorted({node for ends in member_ends for node in ends})
    node_index = {node_id: index for index, node_id in enumerate(node_ids)}
    stiffness = np.zeros((6 * len(node_ids), 6 * len(node_ids)))
    load = np.zeros(6 * len(node_ids))

    for member_id, (node_i, node_j) in zip(member_ids, member_ends):
        element_stiffness, _ = analysis.element_stiffness_global(member_id)
        dofs = (
            [node_index[node_i] * 6 + dof for dof in range(6)]
            + [node_index[node_j] * 6 + dof for dof in range(6)]
        )
        stiffness[np.ix_(dofs, dofs)] += element_stiffness
        element_load = analysis.equivalent_nodal_forces_distributed(
            member_id, MemberDistributedLoad(member_id, "Y-", 1.0)
        )
        load[dofs] += element_load

    fixed = []
    for node_id in (member_ends[0][0], member_ends[-1][1]):
        fixed.extend(
            node_index[node_id] * 6 + dof for dof in (0, 1, 2, 3, 4)
        )
    free = np.array([dof for dof in range(len(load)) if dof not in set(fixed)])
    displacement = np.zeros_like(load)
    displacement[free] = np.linalg.solve(
        stiffness[np.ix_(free, free)], load[free]
    )

    center_node = member_ends[0][1]
    actual = abs(float(displacement[node_index[center_node] * 6 + 1]))
    element_length = geometry.local_axes(*member_ends[0])[0]
    span = 2.0 * element_length
    properties = analysis.member_properties(member_ids[0])
    expected = (
        5.0 * span**4
        / (384.0 * properties["E"] * properties["Ix"])
    )
    return {
        "benchmark": "2-element simply supported beam; 1 kN/m UDL",
        "actual_m": actual,
        "reference_m": expected,
        "absolute_error_m": abs(actual - expected),
        "relative_error_pct": 100.0 * _relative_error(actual, expected),
    }


def _independent_2d_portal_displacement(
    nodes: dict[int, tuple[float, float]],
    members: list[tuple[str, int, int]],
    modulus: float,
    area: float,
    inertia: float,
) -> float:
    """Assemble a planar frame independently using 2D local element matrices."""
    stiffness = np.zeros((3 * len(nodes), 3 * len(nodes)))
    for _member_id, node_i, node_j in members:
        x_i, y_i = nodes[node_i]
        x_j, y_j = nodes[node_j]
        dx, dy = x_j - x_i, y_j - y_i
        length = float(np.hypot(dx, dy))
        cosine, sine = dx / length, dy / length

        local = np.zeros((6, 6))
        axial = modulus * area / length
        local[np.ix_((0, 3), (0, 3))] = axial * np.array(
            ((1.0, -1.0), (-1.0, 1.0))
        )
        beam = modulus * inertia / length**3 * np.array(
            (
                (12.0, 6.0 * length, -12.0, 6.0 * length),
                (6.0 * length, 4.0 * length**2, -6.0 * length, 2.0 * length**2),
                (-12.0, -6.0 * length, 12.0, -6.0 * length),
                (6.0 * length, 2.0 * length**2, -6.0 * length, 4.0 * length**2),
            )
        )
        local[np.ix_((1, 2, 4, 5), (1, 2, 4, 5))] = beam

        rotation = np.array(
            (
                (cosine, sine, 0.0),
                (-sine, cosine, 0.0),
                (0.0, 0.0, 1.0),
            )
        )
        transform = np.zeros((6, 6))
        transform[:3, :3] = rotation
        transform[3:, 3:] = rotation
        global_element = transform.T @ local @ transform
        dofs = (
            [3 * (node_i - 1) + dof for dof in range(3)]
            + [3 * (node_j - 1) + dof for dof in range(3)]
        )
        stiffness[np.ix_(dofs, dofs)] += global_element

    fixed = (0, 1, 6, 7)
    free = np.array([dof for dof in range(stiffness.shape[0]) if dof not in fixed])
    load = np.zeros(stiffness.shape[0])
    load[9] = 1.0
    displacement = np.zeros_like(load)
    displacement[free] = np.linalg.solve(
        stiffness[np.ix_(free, free)], load[free]
    )
    return float(displacement[9])


def _benchmark_portal_frame() -> dict[str, float | str]:
    """Compare a 3D portal solution with an independent planar frame assembly."""
    original: tuple[Any, ...] = (
        geometry.NODES,
        geometry.MEMBERS,
        geometry.MEMBER_GROUPS,
        analysis.NODES,
        analysis.MEMBERS,
        analysis._MEMBER_NODE_MAP,
    )
    nodes_3d = {
        1: (0.0, 0.0, 0.0),
        2: (0.0, 4.0, 0.0),
        3: (6.0, 0.0, 0.0),
        4: (6.0, 4.0, 0.0),
    }
    members = [("P1", 1, 2), ("P2", 2, 4), ("P3", 3, 4)]
    test_group = next(iter(geometry.SECTIONS))
    groups = {member_id: test_group for member_id, _, _ in members}

    geometry.NODES = nodes_3d
    geometry.MEMBERS = members
    geometry.MEMBER_GROUPS = groups
    analysis.NODES = nodes_3d
    analysis.MEMBERS = members
    analysis._MEMBER_NODE_MAP = {
        member_id: (node_i, node_j) for member_id, node_i, node_j in members
    }
    analysis.element_stiffness_global.cache_clear()
    analysis._rotation_matrix.cache_clear()
    analysis.member_properties.cache_clear()

    try:
        node_index = {node_id: index for index, node_id in enumerate(nodes_3d)}
        stiffness_3d = np.zeros((24, 24))
        for member_id, node_i, node_j in members:
            element_stiffness, _ = analysis.element_stiffness_global(member_id)
            dofs = (
                [node_index[node_i] * 6 + dof for dof in range(6)]
                + [node_index[node_j] * 6 + dof for dof in range(6)]
            )
            stiffness_3d[np.ix_(dofs, dofs)] += element_stiffness

        fixed_3d = []
        for node_id in nodes_3d:
            base = node_index[node_id] * 6
            fixed_3d.extend((base + 2, base + 3, base + 4))
        for node_id in (1, 3):
            base = node_index[node_id] * 6
            fixed_3d.extend((base, base + 1))
        free_3d = np.array(
            [dof for dof in range(24) if dof not in set(fixed_3d)]
        )
        load_3d = np.zeros(24)
        load_3d[node_index[4] * 6] = 1.0
        displacement_3d = np.zeros_like(load_3d)
        displacement_3d[free_3d] = np.linalg.solve(
            stiffness_3d[np.ix_(free_3d, free_3d)], load_3d[free_3d]
        )
        actual = float(displacement_3d[node_index[4] * 6])

        properties = analysis.member_properties("P1")
        expected = _independent_2d_portal_displacement(
            {node_id: point[:2] for node_id, point in nodes_3d.items()},
            members,
            properties["E"],
            properties["A"],
            properties["Ix"],
        )
    finally:
        (
            geometry.NODES,
            geometry.MEMBERS,
            geometry.MEMBER_GROUPS,
            analysis.NODES,
            analysis.MEMBERS,
            analysis._MEMBER_NODE_MAP,
        ) = original
        analysis.element_stiffness_global.cache_clear()
        analysis._rotation_matrix.cache_clear()
        analysis.member_properties.cache_clear()

    return {
        "benchmark": "3-member pinned-base portal; 1 kN lateral top load",
        "actual_m": actual,
        "reference_m": expected,
        "absolute_error_m": abs(actual - expected),
        "relative_error_pct": 100.0 * _relative_error(actual, expected),
    }


def run_benchmarks() -> list[dict[str, float | str]]:
    """Run all independent reference comparisons and enforce a strict tolerance."""
    results = [
        _benchmark_cantilever(),
        _benchmark_simply_supported_beam(),
        _benchmark_portal_frame(),
    ]
    for result in results:
        if float(result["relative_error_pct"]) > 1e-6:
            raise AssertionError(f"Benchmark failed: {result}")
    return results


if __name__ == "__main__":
    for benchmark in run_benchmarks():
        print(
            f"{benchmark['benchmark']}: actual={benchmark['actual_m']:.12g} m, "
            f"reference={benchmark['reference_m']:.12g} m, "
            f"absolute error={benchmark['absolute_error_m']:.3e} m, "
            f"relative error={benchmark['relative_error_pct']:.3e}%"
        )
