"""Unified benchmark, deliverables, and project-archive utilities."""
from __future__ import annotations

import ast
import csv
import os
import textwrap
from pathlib import Path
from typing import Any, Iterable
from zipfile import ZIP_DEFLATED, ZipFile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import bridge_core as geometry
import bridge_core as analysis
from load_audit import write_project_load_exports
from project_workspace import LOAD_DEFAULTS, check_export_destination, project_settings
from bridge_core import run_rev3_workflow
from bridge_core import (
    BRIDGE_SITE,
    BRIDGE_SITE_COORDINATES_DEG,
    CF_WIND,
    DATA_DIR,
    CS_ILLUSTRATIVE,
    DECK_MEMBER_IDS,
    GROUP_COLORS,
    L,
    MATERIALS,
    MODEL_SCALE,
    MEMBER_GROUPS,
    MEMBERS,
    NODES,
    ROOF_ELEVATION,
    SECTIONS,
    SUPPORTS,
    VISUAL_CONTEXT,
    WIND_BASIC_PRESSURE_KPA,
    WIND_BASIC_VELOCITY_MPS,
    WIND_SITE_REFERENCE,
    WIND_X_REDUCTION_FACTOR,
    FrameModel,
    MemberDistributedLoad,
    all_combinations,
    applied_resultant,
    build_rev3_load_cases,
    element_stiffness_global,
    equivalent_nodal_forces_distributed,
    equivalent_nodal_forces_point,
    run_rev3_workflow,
    member_material_id,
    member_section_id,
    require_current_database,
    support_description,
    torsion_disclosure,
    seismic_base_shear_kN,
    self_weight_force,
    thermal_load_vector,
    validate_model,
    wind_x_total_kN,
    wind_z_total_kN,
)


# --- Analytical benchmarks ---
def _relative_error(actual: float, expected: float) -> float:
    return abs(actual - expected) / max(abs(expected), np.finfo(float).tiny)


def _report_beam_benchmark(identifier, quantity, label):
    # The closed-form references apply to the independent benchmark geometry,
    # rather than to any current bridge members with unequal sections or axes.
    from solver_benchmarks import run_benchmarks as independent_benchmarks

    row = next(item for item in independent_benchmarks()
               if item.benchmark == identifier and item.quantity == quantity)
    return {
        "benchmark": label,
        "actual_m": abs(row.actual),
        "reference_m": abs(row.expected),
        "absolute_error_m": row.absolute_error,
        "relative_error_pct": 100.0 * row.relative_error,
    }


def _benchmark_cantilever() -> dict[str, float | str]:
    return _report_beam_benchmark("cantilever-Y-1-1", "tip displacement",
                                  "Independent cantilever; 10 kN tip load")


def _benchmark_simply_supported_beam() -> dict[str, float | str]:
    return _report_beam_benchmark("simple-Y-2-2", "midspan displacement",
                                  "Independent simply supported beam; 3 kN/m UDL")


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
        analysis.MEMBER_SECTION_IDS,
        analysis.MEMBER_MATERIAL_IDS,
    )
    nodes_3d = {
        1: (0.0, 0.0, 0.0),
        2: (0.0, 4.0, 0.0),
        3: (6.0, 0.0, 0.0),
        4: (6.0, 4.0, 0.0),
    }
    members = [("P1", 1, 2), ("P2", 2, 4), ("P3", 3, 4)]
    test_group = next(iter(geometry.GROUP_TO_SECTION))
    test_section = next(iter(analysis.SECTIONS))
    test_material = next(iter(analysis.MATERIALS))
    groups = {member_id: test_group for member_id, _, _ in members}

    geometry.NODES = nodes_3d
    geometry.MEMBERS = members
    geometry.MEMBER_GROUPS = groups
    analysis.NODES = nodes_3d
    analysis.MEMBERS = members
    analysis.MEMBER_SECTION_IDS = {name: test_section for name, _, _ in members}
    analysis.MEMBER_MATERIAL_IDS = {name: test_material for name, _, _ in members}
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
            analysis.MEMBER_SECTION_IDS,
            analysis.MEMBER_MATERIAL_IDS,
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

# --- Forth Bridge deliverable generation ---
matplotlib.use("Agg")



ROOT = Path(__file__).resolve().parent
OUTPUT = (ROOT if DATA_DIR == ROOT / "model_data" else DATA_DIR) / "forth_bridge_outputs"
DOF_NAMES = ("DX", "DY", "DZ", "RX", "RY", "RZ")


def _write_csv(path: Path, header: Iterable[str], rows: Iterable[Iterable[object]]) -> None:
    check_export_destination(path)
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


def write_torsional_properties_csv(path: Path, entries) -> None:
    """Companion metadata; the legacy section export retains catalog J_m4."""
    _write_csv(
        path,
        ("section_id", "catalog_J_m4", "polar_Ip_m4", "effective_J_m4",
         "torsion_basis", "verification_status", "source"),
        ((item.section_id, item.catalog_m4, item.polar_m4, item.effective_m4,
          item.convention, item.status, item.source) for item in entries),
    )


def _member_load_vectors(model: FrameModel, factors: dict[int, float]) -> dict[str, np.ndarray]:
    cases = {case.id: case for case in model.load_cases}
    vectors = {member_id: np.zeros(12) for member_id, _, _ in MEMBERS}
    for case_id, factor in factors.items():
        if abs(factor) < 1e-12:
            continue
        case = cases[case_id]
        if case.self_weight:
            for member_id, _, _ in MEMBERS:
                equivalent, _weight = self_weight_force(member_id, case)
                vectors[member_id] += factor * equivalent
        for load in case.distributed_loads:
            vectors[load.member_id] += factor * equivalent_nodal_forces_distributed(
                load.member_id, load
            )
        for load in case.point_loads:
            vectors[load.member_id] += factor * equivalent_nodal_forces_point(
                load.member_id, load
            )
        for load in case.temperature_loads:
            for member_id in load.member_ids:
                vectors[member_id] += factor * thermal_load_vector(
                    member_id, load.temperature_change
                )
    return vectors


def _member_end_forces(
    model: FrameModel, displacements: np.ndarray, factors: dict[int, float]
) -> dict[str, np.ndarray]:
    member_loads = _member_load_vectors(model, factors)
    results: dict[str, np.ndarray] = {}
    for member_id, node_i, node_j in MEMBERS:
        stiffness, transform = element_stiffness_global(member_id)
        element_displacement = np.zeros(12)
        for offset, node_id in ((0, node_i), (6, node_j)):
            for dof_index, label in enumerate(DOF_NAMES):
                equation = model.dof_map[(node_id, label)]
                if equation >= 0:
                    element_displacement[offset + dof_index] = displacements[equation]
        local_stiffness = transform @ stiffness @ transform.T
        local_displacement = transform @ element_displacement
        local_load = transform @ member_loads[member_id]
        results[member_id] = local_stiffness @ local_displacement - local_load
    return results


def _combine_reactions(case_results, factors: dict[int, float], *, moments=False) -> dict[int, np.ndarray]:
    reactions: dict[int, np.ndarray] = {}
    for case_id, factor in factors.items():
        case = case_results[case_id]
        actions = case.reaction_moments if moments else case.reactions
        for node_id, reaction in actions.items():
            reactions.setdefault(node_id, np.zeros(3))
            reactions[node_id] += factor * reaction
    return reactions


def _node_displacement(model: FrameModel, values: np.ndarray, node_id: int) -> np.ndarray:
    displacement = np.zeros(6)
    for dof, name in enumerate(DOF_NAMES):
        equation = model.dof_map[(node_id, name)]
        if equation >= 0:
            displacement[dof] = values[equation]
    return displacement


def _svg_framing_sheet(path: Path) -> None:
    width, height = 2200, 1500
    views = (
        ("LONGITUDINAL ELEVATION", lambda p: (p[0], p[1])),
        ("DECK PLAN", lambda p: (p[0], p[2])),
        ("END SECTION", lambda p: (p[2], p[1])),
    )
    positions = ((85, 112, 2030, 618), (85, 766, 1270, 544), (1410, 766, 705, 544))
    chunks = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<style>text{font-family:Arial,sans-serif;fill:#172b4d}.title{font-size:34px;font-weight:bold}'
        '.label{font-size:21px;font-weight:bold}.small{font-size:17px}.line{stroke-width:3;fill:none}'
        '.dim{stroke:#555;stroke-width:2;fill:none}</style>',
        '<text x="85" y="65" class="title">S-01  FORTH BRIDGE — FRAMING ELEVATION, PLAN &amp; SECTION</text>',
    ]
    for (title, project), (left, top, box_width, box_height) in zip(views, positions):
        projected = {
            member_id: (project(NODES[node_i]), project(NODES[node_j]))
            for member_id, node_i, node_j in MEMBERS
        }
        x_values = [p[0] for pair in projected.values() for p in pair]
        y_values = [p[1] for pair in projected.values() for p in pair]
        xmin, xmax = min(x_values), max(x_values)
        ymin, ymax = min(y_values), max(y_values)
        margin = 30
        header_height = 46
        note_height = 78 if title == "LONGITUDINAL ELEVATION" else 0
        drawing_height = box_height - header_height - note_height
        sx = (box_width - 2 * margin) / max(xmax - xmin, 1e-9)
        sy = (drawing_height - 2 * margin) / max(ymax - ymin, 1e-9)
        factor = min(sx, sy)
        draw_width, draw_height = (xmax - xmin) * factor, (ymax - ymin) * factor
        x0 = left + (box_width - draw_width) / 2
        y0 = top + header_height + (drawing_height - draw_height) / 2

        def screen(point):
            return (
                x0 + (point[0] - xmin) * factor,
                y0 + draw_height - (point[1] - ymin) * factor,
            )

        chunks.append(
            f'<rect x="{left}" y="{top}" width="{box_width}" height="{box_height}" '
            'fill="none" stroke="#b7c2cc" stroke-width="2"/>'
        )
        chunks.append(
            f'<rect x="{left + 1}" y="{top + 1}" width="{box_width - 2}" '
            f'height="{header_height - 1}" fill="#eef3f7"/>'
            f'<text x="{left + 19}" y="{top + 30}" class="label">{title}</text>'
        )
        for start, end in VISUAL_CONTEXT:
            p1, p2 = project(start), project(end)
            x1, y1 = screen(p1)
            x2, y2 = screen(p2)
            chunks.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                'stroke="#858585" stroke-width="2" opacity="0.16"/>'
            )
        if title in ("LONGITUDINAL ELEVATION", "DECK PLAN"):
            stations = sorted({round(NODES[node_id][0], 3) for node_id in SUPPORTS})
            for index, station in enumerate(stations, start=1):
                x_top, y_top_pt = screen((station, ymax))
                x_bot, y_bot_pt = screen((station, ymin))
                label_y = y_top_pt - (88 if title == "LONGITUDINAL ELEVATION" else 34)
                chunks.append(
                    f'<line x1="{x_top:.1f}" y1="{label_y + 7:.1f}" '
                    f'x2="{x_bot:.1f}" y2="{y_bot_pt:.1f}" '
                    'stroke="#8ea0b0" stroke-width="1" stroke-dasharray="7 5"/>'
                )
                chunks.append(
                    f'<text x="{x_top:.1f}" y="{label_y:.1f}" text-anchor="middle" class="small">'
                    f"G{index}</text>"
                )
        group_label = {}
        for member_id, (start, end) in projected.items():
            x1, y1 = screen(start)
            x2, y2 = screen(end)
            group = MEMBER_GROUPS[member_id]
            color = GROUP_COLORS[group]
            chunks.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{color}" class="line"/>'
            )
            length_px = float(np.hypot(x2 - x1, y2 - y1))
            current = group_label.get(group)
            if current is None or length_px > current[0]:
                group_label[group] = (length_px, member_id, (x1 + x2) / 2, (y1 + y2) / 2)
        if title == "LONGITUDINAL ELEVATION":
            labels = sorted(group_label.values(), key=lambda item: (item[2], item[1]))
            label_y = y0 - 42
            next_x = left + 44
            for index, (_length_px, member_id, mid_x, mid_y) in enumerate(labels):
                last_x = left + box_width - 44 - 68 * (len(labels) - index - 1)
                label_x = max(next_x, min(mid_x, last_x))
                next_x = label_x + 68
                chunks.append(
                    f'<line x1="{label_x:.1f}" y1="{label_y + 5:.1f}" '
                    f'x2="{mid_x:.1f}" y2="{mid_y:.1f}" stroke="#627b90" stroke-width="1"/>'
                    f'<rect x="{label_x - 31:.1f}" y="{label_y - 16:.1f}" width="62" height="20" fill="white"/>'
                    f'<text x="{label_x:.1f}" y="{label_y:.1f}" text-anchor="middle" class="small">'
                    f"{member_id}</text>"
                )
            support_positions = {}
            for node_id in SUPPORTS:
                pos = screen(project(NODES[node_id]))
                support_positions.setdefault(pos, []).append(node_id)
            for (support_x, support_y), node_ids in sorted(support_positions.items()):
                label_y = y0 + draw_height + 35
                chunks.append(
                    f'<line x1="{support_x:.1f}" y1="{support_y:.1f}" '
                    f'x2="{support_x:.1f}" y2="{label_y - 19:.1f}" stroke="#627b90" stroke-width="1"/>'
                    f'<circle cx="{support_x:.1f}" cy="{support_y:.1f}" r="7" '
                    'fill="white" stroke="#333" stroke-width="2"/>'
                )
                for index, node_id in enumerate(sorted(node_ids)):
                    chunks.append(
                        f'<text x="{support_x:.1f}" y="{label_y + 20 * index:.1f}" '
                        f'text-anchor="middle" class="small">N{node_id}</text>'
                    )
            chunks.append(
                f'<rect x="{left + 1}" y="{top + box_height - note_height}" width="{box_width - 2}" '
                f'height="{note_height - 1}" fill="#f5f8fa"/>'
            )
            chunks.extend(
                (
                    f'<text x="{left + 20}" y="{top + box_height - 54}" class="small">'
                    f'Bridge length = {L:.2f} m</text>',
                    f'<text x="{left + 360}" y="{top + box_height - 54}" class="small">'
                    f'Top elevation = {max(y for _, y, _ in NODES.values()):.2f} m; '
                    f'{len(SUPPORTS)} analytical supports</text>',
                )
            )
            x_dimension = left + box_width - 24
            y_min = min(y for _, y, _ in NODES.values())
            y_max = max(y for _, y, _ in NODES.values())
            y_bottom = screen(project((0.0, y_min, 0.0)))
            y_top = screen(project((0.0, y_max, 0.0)))
            level_y = top + box_height - 24
            chunks.extend(
                (
                    f'<line x1="{x_dimension}" y1="{y_bottom[1]:.1f}" '
                    f'x2="{x_dimension}" y2="{y_top[1]:.1f}" class="dim"/>',
                    f'<text x="{x_dimension}" y="{level_y}" text-anchor="end" '
                    f'class="small">{y_max - y_min:.2f} m overall height</text>',
                    f'<text x="{left + 20}" y="{level_y}" class="small">'
                    f'Y={y_min:.2f} m minimum elevation</text>',
                    f'<text x="{left + 360}" y="{level_y}" class="small">Y={ROOF_ELEVATION:.2f} m deck</text>',
                )
            )
    def _xml(text: str) -> str:
        return (
            text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        )

    sheet_title = _xml(os.getenv(
        "FORTH_BRIDGE_PROJECT_TITLE", "FORTH BRIDGE — LINEAR-ELASTIC MODEL"
    ))
    sheet_team = _xml(os.getenv("FORTH_BRIDGE_TEAM", "[ADD TEAM / AUTHORS]"))
    overall_height = max(point[1] for point in NODES.values()) - min(
        point[1] for point in NODES.values()
    )
    overall_width = max(point[2] for point in NODES.values()) - min(
        point[2] for point in NODES.values()
    )
    chunks.append(
        '<rect x="85" y="1348" width="2030" height="122" fill="#f2f5f8" stroke="#8190a0"/>'
        '<text x="105" y="1378" class="label">S-01  FRAMING PLAN, ELEVATION AND SECTION</text>'
        f'<text x="105" y="1408" class="small">Project: {sheet_title}    Team: {sheet_team}</text>'
        f'<text x="105" y="1436" class="small">Span {L:.2f} m    Height {overall_height:.2f} m    '
        f'Width {overall_width:.2f} m    Nodes {len(NODES)}    Members {len(MEMBERS)}    '
        f'Supports {len(SUPPORTS)}</text>'
        '<text x="105" y="1462" class="small">Grid G1–Gn at support stations. '
        'Elevation labels are one member ID per section group. Units: m. Scale: NTS. '
        'Not for construction.</text>'
        '<text x="1560" y="1378" class="small">TITLE BLOCK</text>'
        '<text x="1560" y="1408" class="small">Sheet 1 of 1    Units m, kN, MPa</text>'
        '<text x="1560" y="1436" class="small">Analysis geometry only. Faint gray lines</text>'
        '<text x="1560" y="1462" class="small">are visual context and are not analyzed.</text>'
        '</svg>'
    )
    path.write_text("\n".join(chunks), encoding="utf-8")


def _poster(path_pdf: Path, path_png: Path, report_data: dict) -> None:
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    from mpl_toolkits.mplot3d.art3d import Line3DCollection

    plt.rcParams.update({"font.family": "DejaVu Sans"})
    fig = plt.figure(figsize=(33.1, 23.4), facecolor="#f4f7fa")
    fig.text(
        0.5, 0.965, os.getenv("FORTH_BRIDGE_PROJECT_TITLE", "FORTH BRIDGE — LINEAR-ELASTIC MODEL"),
        ha="center", va="top", fontsize=30, fontweight="bold", color="#17324d",
    )
    fig.text(
        0.5, 0.932, f"University Structural Analysis Project  |  Team: "
        f"{os.getenv('FORTH_BRIDGE_TEAM', '[ADD TEAM / AUTHORS]')}",
        ha="center", fontsize=16, color="#37556e",
    )

    ax3d = fig.add_axes((0.035, 0.37, 0.48, 0.52), projection="3d")
    if VISUAL_CONTEXT:
        ax3d.add_collection3d(
            Line3DCollection(
                [
                    ((start[0], start[2], start[1]), (end[0], end[2], end[1]))
                    for start, end in VISUAL_CONTEXT
                ],
                colors="#858585",
                linewidths=0.7,
                alpha=0.16,
            )
        )
    ax3d.add_collection3d(
        Line3DCollection(
            [
                ((NODES[ni][0], NODES[ni][2], NODES[ni][1]),
                 (NODES[nj][0], NODES[nj][2], NODES[nj][1]))
                for _member_id, ni, nj in MEMBERS
            ],
            colors=[GROUP_COLORS[MEMBER_GROUPS[mid]] for mid, _, _ in MEMBERS],
            linewidths=0.9,
            alpha=0.82,
        )
    )
    ax3d.set_xlabel("X (m)")
    ax3d.set_ylabel("Z (m)")
    ax3d.set_zlabel("Y (m)")
    ax3d.set_title("3D centerline frame model", fontsize=18, pad=18)
    ax3d.set_xlim(min(p[0] for p in NODES.values()), max(p[0] for p in NODES.values()))
    ax3d.set_ylim(min(p[2] for p in NODES.values()), max(p[2] for p in NODES.values()))
    ax3d.set_zlim(min(p[1] for p in NODES.values()), max(p[1] for p in NODES.values()))
    ax3d.view_init(elev=18, azim=-58)

    def panel(x, y, w, h, title, body, fontsize=14):
        axis = fig.add_axes((x, y, w, h))
        axis.set_axis_off()
        axis.set_facecolor("white")
        axis.text(
            0.025, 0.98, title, ha="left", va="top", fontsize=18,
            fontweight="bold", color="#17324d",
            bbox={"boxstyle": "round,pad=0.35", "facecolor": "#dfe9f1", "edgecolor": "none"},
        )
        axis.text(0.03, 0.82, body, ha="left", va="top", fontsize=fontsize,
                  color="#233746", linespacing=1.5, wrap=True)
        return axis

    panel(
        0.55, 0.70, 0.41, 0.20, "MODEL SNAPSHOT",
        f"Geometry: {len(NODES)} nodes, {len(MEMBERS)} members, {len(SUPPORTS)} analytical supports\n"
        f"Span {report_data['length']:.2f} m    Height {report_data['height']:.2f} m\n"
        "Material: ASTM A709; nominal Grade 50 strengths (Fy 345, Fu 450 MPa)\n"
        "Verify product thickness and mill certificate; sections remain assumed.\n"
        "Units: m, kN, kN.m, MPa. Sign: +X along bridge, +Y up, +Z across.\n"
        "Loads: Dead (self-weight, deck, point), Live (railway), Wind X/Z\n"
        "Diaphragm: none. Deck is not rigid in-plane.",
        fontsize=13,
    )
    benchmark_lines = "\n".join(
        f"{item['benchmark']}: abs {float(item['absolute_error_m']):.3e} m, "
        f"rel {float(item['relative_error_pct']):.3e}%"
        for item in report_data.get("benchmarks", [])
    ) or "Benchmarks were not supplied."
    panel(
        0.55, 0.50, 0.41, 0.18, "NUMERICAL METHODS",
        "6-DOF frame element, global stiffness assembly, sparse LU of active DOFs.\n"
        "UDL and point loads become equivalent nodal forces. No extra nodes.\n"
        "Wind is applied as tributary nodal forces on deck nodes.\n"
        "Equilibrium check: max |sum R + sum F| < 1e-6 kN.\n"
        "Workflow: geometry, units, assemble K, solve cases, check balance, export.",
        fontsize=12,
    )
    panel(
        0.55, 0.30, 0.41, 0.18, "BENCHMARK VERIFICATION",
        f"Equilibrium residual: {report_data['max_equilibrium']:.3e} kN "
        f"(required < 1e-6 kN)\n"
        f"Peak displacement: {report_data['max_displacement']:.5g} m "
        f"({report_data['max_disp_case']})\n"
        f"{benchmark_lines}\n"
        "Tolerance: relative error <= 1e-6 %. These check the element, not the bridge.",
        fontsize=11,
    )

    ax_force = fig.add_axes((0.055, 0.22, 0.40, 0.09))
    group_names = list(GROUP_COLORS)
    peak_axial = report_data["peak_axial_by_group"]
    ax_force.bar(group_names, [peak_axial[name] for name in group_names],
                 color=[GROUP_COLORS[name] for name in group_names])
    ax_force.set_ylabel("Peak |axial end force| (kN)")
    ax_force.set_title("Peak |axial end force| by section group", fontsize=15)
    ax_force.tick_params(axis="x", rotation=20, labelsize=8)
    ax_force.grid(axis="y", alpha=0.25)

    ax_deflected = fig.add_axes((0.055, 0.085, 0.40, 0.10))
    deflection = report_data["combo2_displacements"]
    displacement_scale = 100.0
    combo_forces = _member_end_forces(
        report_data["model"], deflection, report_data["combo2_factors"]
    )
    axial_values = {
        member_id: max(abs(float(vector[0])), abs(float(vector[6])))
        for member_id, vector in combo_forces.items()
    }
    axial_max = max(axial_values.values()) if axial_values else 1.0
    for member_id, node_i, node_j in MEMBERS:
        original_x = (NODES[node_i][0], NODES[node_j][0])
        original_y = (NODES[node_i][1], NODES[node_j][1])
        deformed_y = tuple(
            NODES[node_id][1]
            + displacement_scale
            * _node_displacement(report_data["model"], deflection, node_id)[1]
            for node_id in (node_i, node_j)
        )
        ratio = axial_values[member_id] / axial_max
        force_color = (0.15 + 0.8 * ratio, 0.25 * (1.0 - ratio), 0.55 * (1.0 - ratio))
        ax_deflected.plot(original_x, original_y, color="#c5ced6", linewidth=0.3)
        ax_deflected.plot(original_x, deformed_y, color=force_color, linewidth=0.6)
    ax_deflected.set_title(
        f"{report_data.get('poster_scenario_name', 'Combo 2')} force diagram and deformed elevation "
        f"(displacement ×{displacement_scale:g}; red = higher |N|)",
        fontsize=11,
        pad=5,
    )
    ax_deflected.set_xlabel("X (m)")
    ax_deflected.set_ylabel("Y (m)")
    ax_deflected.tick_params(labelsize=8)
    ax_deflected.grid(alpha=0.2)

    panel(
        0.50, 0.08, 0.46, 0.20, "FEATURES AND LIMITATIONS",
        "Features kept: Results tab, force coloring, deflected shape, zoom, load cases,\n"
        "CSV export, calculation PDF, S-01 framing sheet, and this A1 poster.\n"
        "Limitations: teaching centerline model; 14 assumed sections; no diaphragm;\n"
        "no cables, rivets, construction stages, geometric nonlinearity, or fatigue.\n"
        f"Wind reference v_b ≈ {WIND_BASIC_VELOCITY_MPS:.1f} m/s with assumed CF_WIND. "
        "Seismic Cs is illustrative.\n"
        "NSCP-style factors are a classroom exercise, not a verified UK/Eurocode design.",
        fontsize=12,
    )
    fig.text(
        0.04, 0.055,
        "Workflow: define geometry → validate units/references → assemble frame stiffness → "
        "solve load cases/combinations → check reactions and equilibrium → export tables/drawings",
        fontsize=13, color="#17324d",
    )
    fig.text(
        0.04, 0.025,
        "Teaching / academic model only — not a real-bridge assessment or construction design. "
        "Generated by bridge_reports.py",
        fontsize=10, color="#526575",
    )
    fig.savefig(path_pdf)
    fig.savefig(path_png, dpi=150)
    plt.close(fig)


def generate() -> Path:
    require_current_database()
    validate_model()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    settings = project_settings(DATA_DIR)
    if settings["load_profile"] != "bridge":
        from forth_bridge_calculation_report import write_calculation_report
        write_calculation_report(OUTPUT / "Forth_Bridge_Calculation_Report.pdf")
        return OUTPUT
    load_parameters = {**LOAD_DEFAULTS, **settings["load_parameters"]}
    model, _, _, _, _ = run_rev3_workflow(False)
    cases = model.load_cases
    defined_combinations = model.defined_combinations
    combinations = [combo for combo in defined_combinations
                    if combo.id in model.selected_combination_ids]
    case_results = {case.id: model.solve_case(case) for case in cases}
    scenarios = []
    for case in cases:
        result = case_results[case.id]
        scenarios.append((f"CASE {case.id}: {case.name}", result.displacements,
                          result.reactions, {case.id: 1.0}))
    for combo in combinations:
        _load_vector, displacement = model.solve_combination(combo)
        scenarios.append(
            (f"COMBO {combo.id}: {combo.name}", displacement,
             _combine_reactions(case_results, combo.factors), combo.factors)
        )

    valid_case_ids = {case.id for case in cases}
    invalid_references = [
        (combo.id, case_id)
        for combo in combinations
        for case_id in combo.factors
        if case_id not in valid_case_ids
    ]
    if invalid_references:
        raise ValueError(f"Combinations reference missing load cases: {invalid_references}")
    if max(result.equilibrium_error for result in case_results.values()) >= 1e-6:
        raise AssertionError("A basic load case exceeds the 1e-6 kN equilibrium tolerance.")

    # Check combinations are factor-superpositions of case vectors, not duplicated loads.
    max_combo_vector_error = 0.0
    cases_by_id = {case.id: case for case in cases}
    for combo in combinations:
        actual = model.combination_load_vector(combo)
        expected = sum(
            (
                factor * model.load_vector(cases_by_id[case_id])[0]
                for case_id, factor in combo.factors.items()
            ),
            start=np.zeros_like(actual),
        )
        max_combo_vector_error = max(
            max_combo_vector_error, float(np.max(np.abs(actual - expected)))
        )
    if max_combo_vector_error > 1e-8:
        raise AssertionError(f"Combination superposition mismatch: {max_combo_vector_error}")

    _write_csv(
        OUTPUT / "geometry_nodes.csv",
        ("node_id", "x_m", "y_m", "z_m", "is_support"),
        ((node_id, *point, int(node_id in SUPPORTS)) for node_id, point in NODES.items()),
    )
    _write_csv(
        OUTPUT / "geometry_members.csv",
        ("member_id", "node_i", "node_j", "member_group", "section_group",
         "material", "length_m"),
        (
            (
                member_id, node_i, node_j, MEMBER_GROUPS[member_id],
                member_section_id(member_id),
                member_material_id(member_id),
                float(np.linalg.norm(np.asarray(NODES[node_j]) - np.asarray(NODES[node_i]))),
            )
            for member_id, node_i, node_j in MEMBERS
        ),
    )
    _write_csv(
        OUTPUT / "section_properties.csv",
        ("section_group", "area_m2", "Iy_m4", "Iz_m4", "J_m4", "member_count"),
        (
            (
                group,
                SECTIONS[group]["A"],
                SECTIONS[group]["Iy"],
                SECTIONS[group]["Iz"],
                SECTIONS[group]["J"],
                sum(member_section_id(mid) == group for mid, _, _ in MEMBERS),
            )
            for group in SECTIONS
        ),
    )
    write_torsional_properties_csv(OUTPUT / "torsional_properties.csv", model.torsion_sections)
    write_project_load_exports(OUTPUT, model, {combo.id for combo in combinations})
    _write_csv(
        OUTPUT / "load_cases.csv",
        ("case_id", "name", "category", "symbol", "applied_fx_kN", "applied_fy_kN",
         "applied_fz_kN", "self_weight_kN", "distributed_kN", "point_kN",
         "nodal_kN", "thermal_kN", "equilibrium_error_kN"),
        (
            (
                case.id, case.name, case.category, case.symbol,
                *applied_resultant(case).tolist(),
                *[case_results[case.id].totals.get(key, 0.0)
                  for key in ("self_weight", "distributed", "point", "nodal", "thermal")],
                case_results[case.id].equilibrium_error,
            )
            for case in cases
        ),
    )
    _write_csv(
        OUTPUT / "combination_factors.csv",
        ("combination_id", "name", "design_method", "load_case_id", "factor", "source"),
        (
            (combo.id, combo.name, combo.design_method, case_id, factor, combo.source)
            for combo in defined_combinations
            for case_id, factor in combo.factors.items()
        ),
    )

    _write_csv(
        OUTPUT / "nodal_displacements.csv",
        ("scenario", "node_id", "dx_m", "dy_m", "dz_m", "rx_rad", "ry_rad", "rz_rad"),
        (
            (label, node_id, *_node_displacement(model, displacement, node_id).tolist())
            for label, displacement, _reactions, _factors in scenarios
            for node_id in NODES
        ),
    )
    _write_csv(
        OUTPUT / "support_reactions.csv",
        ("scenario", "node_id", "rx_kN", "ry_kN", "rz_kN"),
        (
            (label, node_id, *reactions.get(node_id, np.zeros(3)).tolist())
            for label, _displacement, reactions, _factors in scenarios
            for node_id in SUPPORTS
        ),
    )

    if any(any(flags[3:]) for flags in SUPPORTS.values()):
        _write_csv(
            OUTPUT / "support_reaction_moments.csv",
            ("scenario", "node_id", "Mx_kNm", "My_kNm", "Mz_kNm"),
            ((label, node, *moment.tolist())
             for label, _, _, factors in scenarios
             for node, moment in _combine_reactions(case_results, factors, moments=True).items()),
        )
    force_rows = []
    axial_peaks = dict.fromkeys(MEMBER_GROUPS.values(), 0.0)
    max_force = {
        "axial": (0.0, "", ""),
        "shear": (0.0, "", ""),
        "moment": (0.0, "", ""),
        "torsion": (0.0, "", ""),
    }
    for label, displacement, _reactions, factors in scenarios:
        member_forces = _member_end_forces(model, displacement, factors)
        for member_id, end_forces in member_forces.items():
            group = MEMBER_GROUPS[member_id]
            axial = max(abs(float(end_forces[0])), abs(float(end_forces[6])))
            shear = max(abs(float(end_forces[1])), abs(float(end_forces[2])),
                        abs(float(end_forces[7])), abs(float(end_forces[8])))
            torsion = max(abs(float(end_forces[3])), abs(float(end_forces[9])))
            moment = max(
                abs(float(end_forces[4])), abs(float(end_forces[5])),
                abs(float(end_forces[10])), abs(float(end_forces[11])),
            )
            axial_peaks[group] = max(axial_peaks[group], axial)
            for key, value in (
                ("axial", axial), ("shear", shear),
                ("moment", moment), ("torsion", torsion),
            ):
                if value > max_force[key][0]:
                    max_force[key] = (value, member_id, label)
            force_rows.append(
                (label, member_id, group, *[float(value) for value in end_forces])
            )
    _write_csv(
        OUTPUT / "member_end_forces.csv",
        ("scenario", "member_id", "member_group",
         "N_i_kN", "Vy_i_kN", "Vz_i_kN", "T_i_kNm", "My_i_kNm", "Mz_i_kNm",
         "N_j_kN", "Vy_j_kN", "Vz_j_kN", "T_j_kNm", "My_j_kNm", "Mz_j_kNm"),
        force_rows,
    )

    max_case_equilibrium = max(
        result.equilibrium_error for result in case_results.values()
    )
    max_combo_equilibrium = 0.0
    for label, _displacement, reactions, factors in scenarios:
        if not label.startswith("COMBO "):
            continue
        applied = sum(
            (
                factor * applied_resultant(cases_by_id[case_id])
                for case_id, factor in factors.items()
            ),
            start=np.zeros(3),
        )
        reaction = sum(reactions.values(), start=np.zeros(3))
        max_combo_equilibrium = max(
            max_combo_equilibrium, float(np.max(np.abs(applied + reaction)))
        )
    max_equilibrium = max(max_case_equilibrium, max_combo_equilibrium)
    if max_combo_equilibrium >= 1e-6:
        raise AssertionError(
            "A load combination exceeds the 1e-6 kN equilibrium tolerance."
        )
    max_displacement = 0.0
    max_disp_case = ""
    max_drift_ratio = 0.0
    for label, displacement, _reactions, _factors in scenarios:
        for node_id in NODES:
            vector = _node_displacement(model, displacement, node_id)
            magnitude = float(np.linalg.norm(vector[:3]))
            if magnitude > max_displacement:
                max_displacement, max_disp_case = magnitude, label
        for node_id in NODES:
            if abs(NODES[node_id][1] - ROOF_ELEVATION) < 1e-8:
                vector = _node_displacement(model, displacement, node_id)
                ratio = float(np.hypot(vector[0], vector[2])) / ROOF_ELEVATION
                max_drift_ratio = max(max_drift_ratio, ratio)

    benchmark_results = run_benchmarks()
    x_min, x_max = min(p[0] for p in NODES.values()), max(p[0] for p in NODES.values())
    y_min, y_max = min(p[1] for p in NODES.values()), max(p[1] for p in NODES.values())
    z_min, z_max = min(p[2] for p in NODES.values()), max(p[2] for p in NODES.values())
    height = y_max - y_min
    length = x_max - x_min
    case1_max_displacement = max(
        float(np.linalg.norm(_node_displacement(model, case_results[1].displacements, node_id)[:3]))
        for node_id in NODES
    )
    case_lines = [
        f"{case.id:>2}  {case.name:<30}  "
        f"{case_results[case.id].equilibrium_error:.3e} kN  "
        + ", ".join(
            f"{name}={case_results[case.id].totals.get(key, 0.0):.3f} kN"
            for name, key in (
                ("self-weight", "self_weight"), ("distributed", "distributed"),
                ("point", "point"), ("nodal", "nodal"),
                ("thermal axial-pair sum (diagnostic, not a resultant)", "thermal"),
            )
            if case_results[case.id].totals.get(key, 0.0)
        )
        for case in cases
    ]
    reaction_lines = [
        f"Case {case.id:>2} {case.name:<29} "
        + " | ".join(
            f"N{node_id}: ({reaction[0]:+.3f}, {reaction[1]:+.3f}, {reaction[2]:+.3f}) kN"
            for node_id, reaction in sorted(case_results[case.id].reactions.items())
        )
        for case in cases
    ]
    benchmark_lines = [
        f"{item['benchmark']}: actual {item['actual_m']:.12g} m; "
        f"reference {item['reference_m']:.12g} m; "
        f"absolute error {item['absolute_error_m']:.3e} m; "
        f"relative error {item['relative_error_pct']:.3e}%"
        for item in benchmark_results
    ]
    materials_summary = "\n".join(
        f"{key}: {m['type']}, E={m['E_MPa']:g} MPa, G={m['G_MPa']:g} MPa, "
        f"Fy={m['Fy_MPa']:g} MPa, Fu={m['Fu_MPa']:g} MPa, unit weight={m['density_kNm3']:g} kN/m^3"
        for key, m in MATERIALS.items()
    )
    supports_summary = "; ".join(f"N{node}: {support_description(node)}" for node in SUPPORTS)
    report = f"""FORTH BRIDGE — STRUCTURAL ANALYSIS VERIFICATION REPORT
Generated by bridge_reports.py

PROJECT / MODEL
Project: {settings['name']}
Model directory: {DATA_DIR}
Load settings: {load_parameters}
Model: simplified Forth Bridge main cantilevers and suspended span
Analysis: linear-elastic 3D frame, first-order stiffness method
Units: length m; force kN; moment kN.m; stress MPa; temperature degC
Sign convention: global +X along bridge, +Y upward, +Z across bridge; gravity and downward deck loads act -Y.
Geometry: {len(NODES)} nodes; {len(MEMBERS)} members; {len(SUPPORTS)} analytical supports
Bounds in solver axes: X {x_min:.3f} to {x_max:.3f} m; Y {y_min:.3f} to {y_max:.3f} m; Z {z_min:.3f} to {z_max:.3f} m
Source coordinates are in metres; model scale field: {MODEL_SCALE:.2f}; bridge span length {length:.3f} m
Materials:
{materials_summary}
Support restraints:
{supports_summary}

IDEALIZATION AND ASSUMPTIONS
The CSV geometry is conceptual/interpolated and its source warning says stability is unchecked. The case 1 self-weight sparse smoke solve passed; a failed/near-singular factorization reports candidate node IDs as a mechanism warning. BridgeSteel is labeled ASTM A709 and currently uses nominal Grade 50 yield and tensile strengths; actual properties must be verified for the applicable standard edition, product form, thickness, supplementary requirements, and mill certificate. Catalog properties are academic assumptions. Physical plate thicknesses are unavailable. Riveted details, approach spans, cables, construction stages, geometric nonlinearity, fatigue, and member design checks are excluded. The restraint flags above are loaded from the active support database. Diaphragm: none (deck is not rigid in-plane). The deck loads extend over the full model using geometry-derived tributary lengths; CF_WIND and Cs remain assumptions, not a bridge assessment.

SITE-SPECIFIC HAZARD REFERENCE
Location: {BRIDGE_SITE}, approximately {BRIDGE_SITE_COORDINATES_DEG[0]:.4f}° N, {abs(BRIDGE_SITE_COORDINATES_DEG[1]):.4f}° W.
Preliminary wind climate: basic wind velocity v_b ≈ {WIND_BASIC_VELOCITY_MPS:.1f} m/s; basic velocity pressure q_b = 0.5ρv_b² ≈ {WIND_BASIC_PRESSURE_KPA:.3f} kN/m² (ρ = 1.25 kg/m³). Reference: {WIND_SITE_REFERENCE}. This map-level value is only a site reference, not a bridge wind action.
Wind cases 5 and 6 are assigned to deck nodes with assumed CF_WIND={load_parameters["cf_wind"]:g}, and transverse pressure times station tributary area, using local top-chord height above deck. Longitudinal X wind uses station length shares and is assumed to be {WIND_X_REDUCTION_FACTOR:g} of transverse Z wind. Seismic cases 7 and 8 use an assumed Cs={load_parameters["cs"]:g} applied to structural self-weight plus deck dead load and are distributed by tributary length. Both wind and seismic parameters are illustrative; terrain/exposure, bridge dynamics, and site-specific response are not fully represented. NSCP 2015-style combination factors are retained as requested for classroom comparison; they are not a UK/Eurocode design basis and have not been verified against an authoritative code copy.

LOAD TRANSFER / DOUBLE-COUNTING AUDIT
Self-weight is generated once for each of the {len(MEMBERS)} members using unit weight × area × length.
Deck dead load is {load_parameters["deck_dead_kNm"]:g} kN/m on {len(cases[1].distributed_loads)} deck members; transferred resultant = {case_results[2].totals['distributed']:.6f} kN.
Railway live load is {load_parameters["railway_live_kNm"]:g} kN/m on {len(cases[2].distributed_loads)} deck members; transferred resultant = {case_results[3].totals['distributed']:.6f} kN.
The {load_parameters["point_total_kN"]:g} kN point-load case is distributed at member midspans across all {len(cases[3].point_loads)} deck members by member length. Self-weight, deck dead load and point load are separate case vectors; combinations refer to case IDs and scale those vectors, they do not append duplicate load definitions.
Wind: X resultant={cases[4].intended_total_kN:.3f} kN; Z resultant={cases[5].intended_total_kN:.3f} kN. Both are distributed over all {len(cases[4].target_nodes)} deck nodes; assumed CF_WIND={load_parameters["cf_wind"]:g} and X reduction factor={WIND_X_REDUCTION_FACTOR:g}.
Seismic teaching force: X/Z resultant={cases[6].intended_total_kN:.3f} kN each, distributed over all {len(cases[6].target_nodes)} deck nodes using tributary-length weights and assumed Cs={load_parameters["cs"]:g}; not site-specific.
Combination-vector superposition max component error: {max_combo_vector_error:.3e} kN.

LOAD-CASE CHECKS
ID  NAME                            EQUILIBRIUM ERROR  LOAD TOTALS
{chr(10).join(case_lines)}
Maximum basic-case residual: {max_case_equilibrium:.3e} kN.
Maximum combination reaction/resultant residual: {max_combo_equilibrium:.3e} kN.
Maximum force-equilibrium residual across cases and combinations: {max_equilibrium:.3e} kN (required < 1e-6 kN: {'PASS' if max_equilibrium < 1e-6 else 'FAIL'}).

SUPPORT REACTIONS BY LOAD CASE (Rx, Ry, Rz; kN)
{chr(10).join(reaction_lines)}

LOAD COMBINATIONS
Defined {len(defined_combinations)} combinations and solved {len(combinations)}.
Executed IDs: {[combo.id for combo in combinations]}.
Unexecuted IDs: {[combo.id for combo in defined_combinations if combo.id not in model.selected_combination_ids]}.
Manual cases: {[case.id for case in cases if case.category == "Manual"]}.
See applied_loads.csv, load_resultants.csv and combination_execution.csv for application records, resultants and execution status.
Every referenced load-case ID exists: PASS.
Factors are transcribed in bridge_core.py as NSCP 2015-style patterns; the source clauses and omitted branches are annotated there. They have NOT been checked against an authoritative printed code. Confirm clauses, live-load classification, and temperature treatment before any design use.

RESULTS SUMMARY
Case 1 self-weight total: {case_results[1].totals['self_weight']:.6f} kN.
Case 1 maximum translational displacement: {case1_max_displacement:.9g} m.
Maximum translational displacement magnitude across all cases/combinations: {max_displacement:.6g} m ({max_disp_case}).
Maximum deck horizontal displacement / model pier height (drift proxy, not building story drift): {max_drift_ratio:.6g}.
Peak absolute member end axial force: {max_force['axial'][0]:.6g} kN, member {max_force['axial'][1]}, {max_force['axial'][2]}.
Peak absolute member end shear: {max_force['shear'][0]:.6g} kN, member {max_force['shear'][1]}, {max_force['shear'][2]}.
Peak absolute member end bending moment: {max_force['moment'][0]:.6g} kN.m, member {max_force['moment'][1]}, {max_force['moment'][2]}.
Peak absolute member end torsion: {max_force['torsion'][0]:.6g} kN.m, member {max_force['torsion'][1]}, {max_force['torsion'][2]}.
Detailed node displacements, support reactions and member end forces are in the CSV tables in this output folder.

INDEPENDENT REFERENCE BENCHMARKS
{chr(10).join(benchmark_lines)}
The portal reference is a separately assembled 2D Euler-Bernoulli frame model. All comparisons are numerical implementation checks, not validation against a physical bridge.

AUTOMATED SUITE
Run test_bridge.py separately for the current automated test result.

LIMITATIONS
The visual_context.csv lines are faint visual-only overlays and are excluded from analysis. Assumed sections and bridge loads are teaching inputs. The Forth-site wind velocity/pressure are preliminary map references and the applied wind totals are not derived actions; no site-specific seismic design spectrum is used. The NSCP-style combinations are retained as a classroom factor exercise, not local UK/Eurocode compliance, and require source verification. The deck drift ratio is a reporting proxy. The linear frame results do not address nonlinear response, fatigue, local behavior, connection design, or real Forth Bridge capacity.
"""
    checks = [(f"case {key}", case.equilibrium) for key, case in case_results.items()]
    checks += [(f"combination {key}", check) for key, check in model.combination_equilibrium.items()]
    lines = [
        "SOLVER DIAGNOSTICS",
        "Linear elastic 3D Euler-Bernoulli frame; global moment reference (0,0,0) m.",
        torsion_disclosure(model.torsion_sections),
        "Independent circular and elliptical benchmarks verify the GJ/L formulation.",
        "Section export J_m4 is catalog data; effective values are in torsional_properties.csv.",
        f"Scaled one-norm condition estimate: {model.scaled_condition:.6g}",
        "Equilibrium advisory tolerance: 1e-6 absolute + 1e-9 times action scale.",
        *model.diagnostic_warnings,
    ]
    for label, check in checks:
        lines.append(
            f"{label}: force {check.force_residual} kN; moment {check.moment_residual} kN.m; "
            f"joint force {check.joint_force_max:.4g} kN at N{check.joint_force_node}; "
            f"joint moment {check.joint_moment_max:.4g} kN.m at N{check.joint_moment_node}; "
            f"backward error {check.backward_error:.4g}; {check.status}"
        )
    (OUTPUT / "analysis_report.txt").write_text(report + "\n" + "\n".join(lines) + "\n",
                                                 encoding="utf-8")
    (OUTPUT / "cube_rev3_verification_report.txt").write_text(
        report, encoding="utf-8"
    )

    _svg_framing_sheet(OUTPUT / "S-01_framing_views.svg")
    poster_scenario = next((scenario for scenario in scenarios
                            if scenario[0].startswith("COMBO 2:")), scenarios[0])
    report_data = {
        "length": length,
        "height": height,
        "max_equilibrium": max_equilibrium,
        "max_displacement": max_displacement,
        "max_disp_case": max_disp_case,
        "peak_axial_by_group": axial_peaks,
        "model": model,
        "combo2_displacements": poster_scenario[1],
        "combo2_factors": poster_scenario[3],
        "poster_scenario_name": poster_scenario[0],
        "benchmarks": benchmark_results,
    }
    _poster(
        OUTPUT / "A1_forth_bridge_poster.pdf",
        OUTPUT / "A1_forth_bridge_poster.png",
        report_data,
    )
    guide = """# Forth Bridge Solver — User and Demonstration Guide

## Scope

This is a teaching model for a simplified three-dimensional, linear-elastic
Forth Bridge frame. It is not a bridge assessment or a design tool.

## Installation

Use Python 3.10 or later in a virtual environment. Install the dependencies
listed in `requirements.txt`; SciPy is required for sparse matrix assembly and
factorization.

The analysis model loads `model_data/nodes.csv`, `members.csv`, and
`supports.csv`. CSV coordinates are in metres and are remapped from file
(X, Y, Z) to solver (X, Z, Y), with solver Y vertical. Geometry, loads, and
analysis are implemented together in `bridge_core.py`.

## Run the application

From the project folder (the folder containing the Python scripts), run
`python bridge_app.py` or double-click `run_app.bat` on Windows. Use the
Model tab to inspect the bridge and the Loads tab to choose a bridge load case.
In Model View Settings, enable **Show Member Numbers** and choose **Material**
under Labeling to display assigned material designations; choose **By Material**
under Color Coding to color members by their assigned material.
Run the analysis before opening result tables or exporting case/combination
results. The current application export button saves result CSV data for the
selected analysis view.

## Regenerate deliverables

Run `python bridge_reports.py`. It validates the geometry,
solves all basic cases and combinations, checks equilibrium and vector
superposition, then writes reports, CSVs, an S-01 SVG drawing, an A1 PDF/PNG
poster, and `Forth_Bridge_Calculation_Report.pdf` to `forth_bridge_outputs`.

To refresh only the calculation PDF, run
`python forth_bridge_calculation_report.py`.

Set `FORTH_BRIDGE_PROJECT_TITLE` and `FORTH_BRIDGE_TEAM` before running the
generator to replace the poster title and team placeholder.

## Live demonstration workflow

1. Open the model and inspect the 861-node, 2008-member geometry and its 16
   pinned supports.
2. Select a bridge dead/live load case in the Loads tab and run analysis.
3. Change a load magnitude or assumed coefficient in `bridge_core.py` (for
   example the 5 kN/m deck dead load, CF_WIND, or illustrative Cs), keeping
   units and case intent clear.
4. Rerun analysis; inspect reactions, member forces, and deflected shape.
5. Export current result CSV from the application, or rerun the generator to
   refresh all documented reports and sheets.

## Limitations to disclose

The model labels its material ASTM A709 and uses nominal Grade 50 strengths
(Fy = 345 MPa, Fu = 450 MPa) as a material basis only; verify the applicable
standard edition, product form, thickness-specific requirements, supplementary
requirements, and mill certificates before use. The 14 section groups, plate
thicknesses, other material constants, and teaching loads remain illustrative
assumptions. The
deck has no rigid in-plane diaphragm. A case 1 self-weight smoke solve checks
model stability at startup and reports candidate node IDs if a mechanism is
detected. The CSV geometry itself is conceptual/interpolated and is not a
verified bridge model. NSCP 2015-style factors have not been verified against
the printed code.
Approach spans, cables, staged construction, geometric nonlinearity, fatigue,
connections, member design checks, and real-bridge assessment are outside
scope. The drift value in the report is a deck horizontal-displacement ratio
proxy, not a building story drift check.
"""
    guide_path = ROOT / "FORTH_BRIDGE_USER_GUIDE.md"
    if not guide_path.exists():
        guide_path.write_text(guide, encoding="utf-8")
    print(
        f"Nodes/members/supports: {len(NODES)}/{len(MEMBERS)}/{len(SUPPORTS)}"
    )
    print(
        "Solver-axis bounds: "
        f"X [{x_min:.3f}, {x_max:.3f}] m; "
        f"Y [{y_min:.3f}, {y_max:.3f}] m; "
        f"Z [{z_min:.3f}, {z_max:.3f}] m"
    )
    print(f"Self-weight total: {case_results[1].totals['self_weight']:.6f} kN")
    print(f"Case 1 max displacement: {case1_max_displacement:.9g} m")
    print("Equilibrium errors (kN), cases 1-9:")
    for case in cases:
        print(
            f"  {case.id}: {case_results[case.id].equilibrium_error:.9g}"
        )
    from forth_bridge_calculation_report import write_calculation_report

    calc_pdf = write_calculation_report(
        OUTPUT / "Forth_Bridge_Calculation_Report.pdf"
    )
    print(f"Calculation report: {calc_pdf}")
    return OUTPUT

# --- Project archive utility ---
ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "Forth_Bridge_Project.zip"
INCLUDED_SUFFIXES = {".py", ".md", ".txt", ".bat", ".sh", ".json", ".csv"}
EXCLUDED_NAMES = {"__pycache__", ".venv", "forth_bridge_outputs"}


def project_files() -> list[Path]:
    """Return distributable source and nested model and documentation files."""
    files = []
    for directory in (ROOT, ROOT / "model_data", ROOT / "documentation", ROOT / "verification"):
        candidates = directory.iterdir() if directory == ROOT else directory.rglob("*")
        files.extend(path for path in candidates
                     if path.is_file() and not path.is_symlink()
                     and path.suffix.lower() in INCLUDED_SUFFIXES
                     and not set(path.relative_to(ROOT).parts) & EXCLUDED_NAMES)
    return sorted(files)


def make_zip() -> Path:
    """Create the distributable ZIP and return its path."""
    files = project_files()
    check_export_destination(ARCHIVE)
    with ZipFile(ARCHIVE, "w", compression=ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, arcname=path.relative_to(ROOT).as_posix())
    return ARCHIVE


if __name__ == "__main__":
    print(f"Generated deliverables in: {generate()}")
