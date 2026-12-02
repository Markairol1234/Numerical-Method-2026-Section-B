"""Rev. 3 — Load visualization viewer (Phase 5).

Engineering-verification layer (requirement 12/17): shows HOW each load case
is applied to the model — nodal load arrows, distributed member loads as
directional quiver strips, member point loads at their conceptual locations,
self-weight direction, and optional diaphragm state. NOT proof of analysis
correctness — see the generated verification report for solver-side checks.
Visual-context lines are faint overlays and never enter the analysis.

Per load case it writes one PNG: rev3_loads_case<N>_<name>.png
Run standalone to render all cases, or import `draw_load_case` for custom views.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
import numpy as np
import sys
import textwrap
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
from mpl_toolkits.mplot3d.art3d import Line3DCollection, Poly3DCollection
from matplotlib import colors as mcolors

from cube_structure_rev4 import (
    GROUP_COLORS, L, MEMBERS, NODES, SUPPORTS, VISUAL_CONTEXT, local_axes,
    member_type,
)
from rev3_analysis import (FrameModel, equivalent_nodal_forces_distributed,
                           equivalent_nodal_forces_point, member_properties,
                           self_weight_force)
from rev3_loads import (Diaphragm, LoadCase, LoadCombination, NodalLoad,
                        MemberDistributedLoad, MemberPointLoad,
                        TemperatureLoad)

OUTPUT_DIR = Path(__file__).resolve().parent

# Direction -> arrow color, so +X / -X etc. are unmistakable (req. 12)
DIR_COLOR = {
    "X+": "#A67C52", "X-": "#6B5344",
    "Y+": "#7A8F6B", "Y-": "#4F5E3F",
    "Z+": "#C4A574", "Z-": "#8B7355",
}
DIR_GLYPH = {"X+": "→ +X", "X-": "← −X", "Y+": "↑ +Y",
             "Y-": "↓ −Y", "Z+": "↗ +Z", "Z-": "↙ −Z"}
NODE_BASE = "#6B5344"
NODE_TOP = "#C4A574"
STRUCTURE = "#4A4038"
DIAPH_COLOR = "#A67C52"
GROUND = "#EDE8DF"
PANEL_BG = "#F7F4EF"
PANEL_EDGE = "#C4B5A0"
INK = "#3D3830"
SW_COLOR = "#6B5344"
UDL_COLOR = "#4F5E3F"
POINT_COLOR = "#A67C52"
BG = "#EDE8DF"


class ConeSurface:
    """Small helper building the (xs, ys, zs) vertex arrays of a 3D cone
    centred on the origin, apex at z=h — used to draw 3D pinned supports."""
    _verts3d = None  # filled by __init__ (class attr only for pickling-free reuse)

    def __init__(self, r=0.3, h=0.55, n=24):
        ang = np.linspace(0, 2 * np.pi, n)
        xs = r * np.cos(ang)
        ys = r * np.sin(ang)
        zs = np.zeros_like(xs)
        apex = [0.0, 0.0, h]
        # base ring closed back to the apex for each facet
        self._verts3d = (
            np.concatenate([xs, xs[:1], [apex[0]]]),
            np.concatenate([ys, ys[:1], [apex[1]]]),
            np.concatenate([zs, zs[:1], [apex[2]]]),
        )


def _set_grid(ax, show_grid: bool = True):
    """Grid/pane visibility TOGGLE.

    TRAP: Axes3D.grid() forces visible=True whenever ANY keyword is passed, so
    ax.grid(False, alpha=0.3) silently does nothing. The alpha lives ONLY on the
    'on' branch; the off branch hides gridlines AND the three shaded panes.
    """
    if show_grid:
        ax.grid(True, alpha=0.3)
    else:
        ax.grid(False)
        for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
            pane.set_visible(False)


def _cone_verts(r=0.30, h=0.55, n=28):
    """Vertex arrays (xs, ys, zs) of a cone: base ring at z=0, apex at z=h.
    Used with plot_surface to draw the 3D pinned supports."""
    ang = np.linspace(0, 2 * np.pi, n)
    xs = np.vstack([r * np.cos(ang), np.zeros(n)])   # (2, n): ring + apex rows
    ys = np.vstack([r * np.sin(ang), np.zeros(n)])
    zs = np.vstack([np.zeros(n), np.full(n, h)])
    return xs, ys, zs


def _pt(p):
    """Model (x, y, z) -> display coords with model Y (gravity) screen-vertical."""
    x, y, z = p
    return (x, z, y)


def _vec(v):
    """Model vector (vx, vy, vz) -> display vector (same remap as _pt)."""
    vx, vy, vz = v
    return (vx, vz, vy)


def _fmt_kn(value: float) -> str:
    """Format a force without silently rounding 3.75 -> 3.8 (req. 12/13)."""
    return f"{value:.4f}".rstrip("0").rstrip(".")


# Keep distributed-load glyphs readable on long bridge members.
ARROW_SPACING_M = 7.0
BAND_GAP_M = 0.18
BAND_ALPHA = 0.30
SELF_WEIGHT_BAND_ALPHA = 0.18


def distributed_station_count(length_m: float) -> int:
    """Return a bounded arrow count so long members do not become cluttered."""
    return max(2, min(3, int(round(float(length_m) / ARROW_SPACING_M))))


def _member_ends(member_id: str):
    ni, nj = next((ni, nj) for m, ni, nj in MEMBERS if m == member_id)
    return np.array(NODES[ni], dtype=float), np.array(NODES[nj], dtype=float)


def load_parallel_to_member(member_id: str, direction, tol: float = 1e-3) -> bool:
    """True when a load runs along the member. A band polygon would have zero area."""
    p, q = _member_ends(member_id)
    axis = q - p
    axis = axis / (np.linalg.norm(axis) + 1e-12)
    vector = np.asarray(direction, dtype=float)
    vector = vector / (np.linalg.norm(vector) + 1e-12)
    return abs(float(np.dot(axis, vector))) > 1.0 - tol


def distributed_glyphs(member_id: str, direction: str, magnitude: float):
    """Stations and arrow vector for one line load. Independent of the band toggle."""
    p, q = _member_ends(member_id)
    length = float(np.linalg.norm(q - p))
    count = distributed_station_count(length)
    axis_name = direction[0]
    sign = -1.0 if direction.endswith("-") else 1.0
    unit = np.array({"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[axis_name], dtype=float)
    unit = unit * sign
    stations = np.linspace(0.04, 0.96, count)
    arrow = unit * min(abs(magnitude), 1.0) * 0.55
    return stations, arrow, unit, p, q


def _arrow(ax, origin, vector, color, label=None, lw=2.5, headroom=0.55,
           label_shift=(0.0, 0.0, 0.0), tip_ball=True):
    # origin/vector are in MODEL coords; remapped so gravity reads downward.
    # HEAVIER glyphs: thick shafts, bigger heads and a glossy tip ball so the
    # load end is unmistakable even in dense views.
    # NOTE: no path-effect stroke on the 3D quiver itself — outlining a 3D
    # line draws it twice and makes the arrowhead look bent/frayed.
    ar = ax.quiver(*_pt(origin), *_vec(vector), color=color, lw=lw,
                   arrow_length_ratio=0.32, pivot="tail", zorder=6,
                   capstyle="butt", gid="fb_load_arrow")
    tip = np.asarray(origin) + np.asarray(vector)
    if tip_ball:
        # glossy end-ball: reads as a 3D load point and never blends into lines
        ax.scatter(*_pt(tip), s=46, color=color, edgecolors="white",
                   linewidths=0.9, depthshade=False, zorder=7,
                   gid="fb_load_arrow")
    if label:
        unit = np.asarray(vector) / (np.linalg.norm(vector) + 1e-9)
        # nudge the label past the tip along the arrow direction so it never
        # sits on top of the node it loads, and halo it for readability
        ax.text(*_pt(tip + unit * headroom + [0, 0.28, 0] + np.asarray(label_shift)),
                label, color=color, fontsize=9.5,
                ha="center", fontweight="bold", zorder=8,
                path_effects=[pe.withStroke(linewidth=4.2, foreground="white")])
    return ar


# ----------------------------------------------------------------------
# 3D primitives — shaded solid geometry so the frame reads as real 3D
# ----------------------------------------------------------------------
def _cylinder_mesh(p0, p1, r, n_theta=18, n_s=3):
    """(X, Y, Z) plot_surface mesh of a solid cylinder between DISPLAY points."""
    p0 = np.asarray(p0, dtype=float)
    p1 = np.asarray(p1, dtype=float)
    axis = p1 - p0
    a = axis / (np.linalg.norm(axis) + 1e-12)
    ref = np.array([0.0, 0.0, 1.0]) if abs(a[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    u = np.cross(a, ref)
    u = u / (np.linalg.norm(u) + 1e-12)
    v = np.cross(a, u)
    th = np.linspace(0.0, 2.0 * np.pi, n_theta)
    s = np.linspace(0.0, 1.0, n_s)
    along = p0 + np.outer(s, axis)                     # stations along the axis
    ring = np.stack([np.cos(th), np.sin(th)], axis=1)  # (n_theta, 2)
    X = np.outer(along[:, 0], np.ones(n_theta)) + r * np.outer(np.ones(n_s), ring[:, 0] * u[0] + ring[:, 1] * v[0])
    Y = np.outer(along[:, 1], np.ones(n_theta)) + r * np.outer(np.ones(n_s), ring[:, 0] * u[1] + ring[:, 1] * v[1])
    Z = np.outer(along[:, 2], np.ones(n_theta)) + r * np.outer(np.ones(n_s), ring[:, 0] * u[2] + ring[:, 1] * v[2])
    return X, Y, Z


def _tube(ax, p0, p1, r, color, alpha=0.97, n_theta=18, n_s=3):
    """One shaded cylindrical member between DISPLAY points."""
    X, Y, Z = _cylinder_mesh(p0, p1, r, n_theta, n_s)
    ax.plot_surface(X, Y, Z, color=color, alpha=alpha, shade=True,
                    lw=0.0, antialiased=True, zorder=2)


def _sphere(ax, center, r, color, n=14):
    """A shaded glossy sphere (3D joint ball) at a DISPLAY point."""
    u = np.linspace(0.0, 2.0 * np.pi, n)
    v = np.linspace(0.0, np.pi, n)
    cx, cy, cz = center
    X = cx + r * np.outer(np.cos(u), np.sin(v))
    Y = cy + r * np.outer(np.sin(u), np.sin(v))
    Z = cz + r * np.outer(np.ones_like(u), np.cos(v))
    ax.plot_surface(X, Y, Z, color=color, shade=True, lw=0.0,
                    antialiased=True, zorder=3)


def _disc(ax, center, normal, r, color, n=18, alpha=1.0, zorder=1):
    """Flat disc polygon (support base pad) in DISPLAY coords."""
    nv = np.asarray(normal, dtype=float)
    nv = nv / (np.linalg.norm(nv) + 1e-12)
    ref = np.array([0.0, 0.0, 1.0]) if abs(nv[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    u = np.cross(nv, ref)
    u = u / (np.linalg.norm(u) + 1e-12)
    vv = np.cross(nv, u)
    th = np.linspace(0.0, 2.0 * np.pi, n)
    ring = np.stack([np.cos(th), np.sin(th)], axis=1)
    pts = np.asarray(center) + r * (np.outer(ring[:, 0], u) + np.outer(ring[:, 1], vv))
    ax.add_collection3d(Poly3DCollection([pts], facecolor=color, alpha=alpha,
                                         edgecolor="none", zorder=zorder))


# Member-group line weights so the bridge reads clearly: piers/tower legs
# thickest, main chords & diagonals medium-heavy, deck/bracing thinner.
GROUP_WEIGHTS = {
    "MAIN_TOWER_LEG": 3.4,
    "PIER": 3.0,
    "UPPER_CHORD": 2.6,
    "LOWER_CHORD": 2.6,
    "MAIN_DIAGONAL": 2.0,
    "MAIN_POST": 2.2,
    "DECK_CHORD": 1.6,
    "DECK_WEB": 1.1,
    "DECK_POST": 1.1,
    "FLOOR_BEAM": 1.1,
    "DECK_PLAN_BRACE": 0.8,
    "BOTTOM_TRANSVERSE": 0.9,
    "TOP_TRANSVERSE": 0.9,
    "TOP_LATERAL": 0.8,
}
# Primary members draw on top of the deck.
PRIMARY_GROUPS = {
    "MAIN_TOWER_LEG", "PIER", "UPPER_CHORD", "LOWER_CHORD",
    "MAIN_DIAGONAL", "MAIN_POST",
}


def _ground_plane(ax, pad=0.8):
    """Ground slab matched to the long, narrow bridge footprint (display z=0)."""
    z_lo, z_hi = -20.0, 20.0
    corners = [(-pad, z_lo, 0.0), (L + pad, z_lo, 0.0),
               (L + pad, z_hi, 0.0), (-pad, z_hi, 0.0)]
    ax.add_collection3d(Poly3DCollection([corners], facecolor="#EDE8DF",
                                         alpha=0.08, edgecolor=GROUND,
                                         linewidths=0.8, linestyles=(0, (3, 3)),
                                         zorder=1))


def _draw_structure(ax, model: FrameModel, show_ids: bool = True, show_grid: bool = True):
    model_points = np.asarray(list(NODES.values()), dtype=float)
    # whisper-light panes so loads stay the visual focus, then a translucent
    # ground slab that gives the scene depth anchors the whole frame in 3D.
    if show_grid:
        for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
            pane.set_facecolor("#EDE8DF")
            pane.set_alpha(1.0)
            pane.set_edgecolor("#EDE8DF")
    _set_grid(ax, show_grid)
    _ground_plane(ax)

    if VISUAL_CONTEXT:
        ax.add_collection3d(
            Line3DCollection(
                [(_pt(start), _pt(end)) for start, end in VISUAL_CONTEXT],
                colors="#858585",
                linewidths=0.7,
                alpha=0.16,
                zorder=0,
            )
        )

    # Draw deck/brace members first, primary members (piers, tower legs,
    # chords, diagonals) last so they render on top of the deck.
    deck_segments, deck_colors, deck_widths = [], [], []
    primary_segments, primary_colors, primary_widths = [], [], []
    for name, ni, nj in MEMBERS:
        kind = member_type(name, ni, nj)
        color = GROUP_COLORS[kind]
        weight = GROUP_WEIGHTS[kind]
        p, q = NODES[ni], NODES[nj]
        segment = (_pt(p), _pt(q))
        if kind in PRIMARY_GROUPS:
            primary_segments.append(segment)
            primary_colors.append(color)
            primary_widths.append(weight)
        else:
            deck_segments.append(segment)
            deck_colors.append(color)
            deck_widths.append(weight)
        if show_ids:
            mid = (np.array(p) + np.array(q)) / 2
            axis_vec = np.array(q) - np.array(p)
            is_vertical = abs(axis_vec[1]) > max(abs(axis_vec[0]), abs(axis_vec[2])) + 1e-9
            if is_vertical:
                cx = (model_points[:, 0].min() + model_points[:, 0].max()) / 2.0
                cz = (model_points[:, 2].min() + model_points[:, 2].max()) / 2.0
                radial = np.array([p[0] - cx, 0.0, p[2] - cz])
                rn = np.linalg.norm(radial)
                radial = radial / rn if rn > 1e-6 else np.array([1.0, 0.0, 0.0])
                label_off = radial * 0.95
            else:
                label_off = np.array([0.0, 0.62, 0.0])
            ax.text(*_pt(mid + label_off), name, color=INK, fontsize=8,
                    ha="center", fontweight="bold", zorder=5,
                    path_effects=[pe.withStroke(linewidth=3.0, foreground="white")],
                    gid="fb_id_text")
    ax.add_collection3d(
        Line3DCollection(
            deck_segments,
            colors=deck_colors,
            linewidths=deck_widths,
            alpha=0.85,
            zorder=2,
            gid="fb_members",
        )
    )
    ax.add_collection3d(
        Line3DCollection(
            primary_segments,
            colors=primary_colors,
            linewidths=primary_widths,
            alpha=0.98,
            zorder=3,
            gid="fb_members",
        )
    )

    # All joints use one scatter artist instead of one 3D surface per node.
    display_nodes = np.asarray([_pt(point) for point in NODES.values()])
    base_nodes = np.asarray([node_id in SUPPORTS for node_id in NODES])
    node_colors = np.where(base_nodes, NODE_BASE, NODE_TOP)
    node_sizes = np.where(base_nodes, 22.0, 14.0)
    ax.scatter(
        display_nodes[:, 0],
        display_nodes[:, 1],
        display_nodes[:, 2],
        c=node_colors,
        s=node_sizes,
        depthshade=False,
        linewidths=0.0,
        zorder=3,
        gid="fb_nodes",
    )
    for nid, point in NODES.items():
        if show_ids:
            base = nid in SUPPORTS
            ax.text(*_pt(np.array(point) + [0, (0.62 if base else 0.5), 0]),
                    f"N{nid}", color=INK, fontsize=9, ha="center",
                    fontweight="bold", zorder=6,
                    path_effects=[pe.withStroke(linewidth=3.0, foreground="white")],
                    gid="fb_id_text")

    support_nodes = np.asarray(
        [_pt(NODES[node_id]) for node_id in SUPPORTS],
        dtype=float,
    )
    if len(support_nodes):
        ax.scatter(
            support_nodes[:, 0],
            support_nodes[:, 1],
            support_nodes[:, 2] - 0.45,
            marker="^",
            s=55,
            color=NODE_BASE,
            edgecolors="white",
            linewidths=0.5,
            depthshade=False,
            zorder=4,
            gid="fb_supports",
        )

    # Draw one dashed perimeter around the deck diaphragm, not every tied pair.
    d = model.diaphragm
    if d.constrained_nodes:
        roof_ids = [d.master_node] + d.constrained_nodes
        roof_points = np.asarray([NODES[n] for n in roof_ids], dtype=float)
        by_x = {}
        for point in roof_points:
            key = round(float(point[0]), 8)
            bounds = by_x.setdefault(key, [point.copy(), point.copy()])
            if point[2] < bounds[0][2]:
                bounds[0] = point.copy()
            if point[2] > bounds[1][2]:
                bounds[1] = point.copy()
        lower_edge = [bounds[0] for _, bounds in sorted(by_x.items())]
        upper_edge = [bounds[1] for _, bounds in sorted(by_x.items(), reverse=True)]
        perimeter = np.asarray(
            [_pt(point) for point in lower_edge + upper_edge + lower_edge[:1]],
            dtype=float,
        )
        ax.plot(
            perimeter[:, 0],
            perimeter[:, 1],
            perimeter[:, 2],
            color=DIAPH_COLOR,
            lw=1.4,
            ls=(0, (5, 3)),
            alpha=0.7,
            zorder=3,
        )

    # global axes triad — parked in the clear front-bottom-left corner instead
    # of the model origin, where it used to collide with node N1, its support
    # pyramid, and the column self-weight arrows
    triad_base = np.array([-1.8, -1.8, -1.8])
    for vec, color, lab in (((1, 0, 0), "#C62828", "X"), ((0, 1, 0), "#2E7D32", "Y"),
                            ((0, 0, 1), "#1565C0", "Z")):
        tip = triad_base + np.array(vec) * 1.5
        ax.quiver(*_pt(triad_base), *_vec(np.array(vec) * 1.5), color=color, lw=3.0,
                  arrow_length_ratio=0.16, zorder=4)
        ax.text(*_pt(tip + np.array(vec) * 0.14), lab, color=color, fontsize=11,
                fontweight="bold", zorder=5, ha="center",
                path_effects=[pe.withStroke(linewidth=3.2, foreground="white")])
    # diaphragm legend entry (built here so draw_load_case can reuse it)
    if d.constrained_nodes:
        _draw_structure.diaph_legend = Line2D(
            [0], [0], color=DIAPH_COLOR, lw=1.8, ls="--",
            label=f"Bridge-deck diaphragm \u2014 {len(d.constrained_nodes)} tied nodes")
    else:
        _draw_structure.diaph_legend = Line2D(
            [0], [0], color="#777777", lw=0.0,
            label="none (deck is not rigid in-plane)")


def _panel_block(rows, width=48):
    """Build a neatly aligned monospace key-value panel block.

    rows: list of (key, value) or (None, text) for full-width lines.
    Column width is set by the longest key so values always line up.
    """
    keys = [k for k, _ in rows if k is not None]
    key_w = max((len(k) for k in keys), default=0) + 2
    lines = []
    for key, value in rows:
        if key is None:
            lines.append(f"  {value}")
        else:
            wrapped = textwrap.wrap(str(value), width=width - key_w - 2) or [""]
            lines.append(f"  {key.ljust(key_w)}{wrapped[0]}")
            for extra in wrapped[1:]:
                lines.append(f"  {' ' * key_w}{extra}")
    return "\n".join(lines)


def _draw_line_load(ax, member_id, direction, magnitude, color, show_band, alpha,
                    lateral=None):
    """One distributed glyph set. show_band changes the fill only, never the count."""
    if load_parallel_to_member(member_id, {"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[direction[0]]):
        return 0
    stations, arrow, unit, p0, q0 = distributed_glyphs(member_id, direction, magnitude)
    shift = np.zeros(3) if lateral is None else lateral
    p, q = p0 + shift, q0 + shift
    gap = unit * BAND_GAP_M
    if show_band:
        band = Poly3DCollection(
            [[tuple(_pt(p + (q - p) * t + gap)) for t in stations],
             [tuple(_pt(p + (q - p) * t + gap + arrow)) for t in stations]],
            closed=True, facecolor=color, alpha=alpha, edgecolor=color,
            linewidths=1.1, zorder=3, gid="fb_load_band")
        ax.add_collection3d(band)
        t0 = _pt(p + (q - p) * stations[0] + gap + arrow)
        t1 = _pt(p + (q - p) * stations[-1] + gap + arrow)
        ax.plot3D([t0[0], t1[0]], [t0[1], t1[1]], [t0[2], t1[2]],
                  color=color, lw=1.6, alpha=1.0, zorder=4, gid="fb_load_band")
    for t in stations:
        _arrow(ax, p + (q - p) * t + gap, arrow, color, lw=1.1, tip_ball=False)
    return len(stations)


def draw_load_case(model: FrameModel, case: LoadCase, save_path: Optional[Path] = None,
                   show_grid: bool = True, title_override: str = "",
                   show_band: bool = True, extra_legend: Optional[list] = None,
                   load_color: Optional[str] = None, show_ids: bool = False):
    """Render one load case; load_color optionally overrides its glyph colors."""
    fig = plt.figure(figsize=(16, 9.5), facecolor="#EDE8DF")
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], projection="3d")
    ax.set_position([0, 0, 1, 1])
    ax.set_facecolor("#EDE8DF")
    try:
        ax.patch.set_facecolor("#EDE8DF")
        ax.patch.set_alpha(1.0)
    except Exception:
        pass
    _draw_structure(ax, model, show_ids=show_ids, show_grid=show_grid)
    # force seamless background (no white 3D box)
    ax.set_facecolor("#EDE8DF")
    try:
        ax.patch.set_facecolor("#EDE8DF")
        ax.patch.set_alpha(1.0)
    except Exception:
        pass
    for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane.set_facecolor("#EDE8DF")
        pane.set_alpha(1.0)
        pane.set_edgecolor("#EDE8DF")


    legend_items = []
    color_for = lambda default: load_color or default

    # ---- self-weight: line-load glyphs. Columns are axial, so the band is skipped. ----
    if case.self_weight:
        sw_dir = "Y-" if case.self_weight.factor < 0 else "Y+"
        sw_color = color_for(SW_COLOR)
        for member_id, _ni, _nj in MEMBERS:
            p, q = _member_ends(member_id)
            if load_parallel_to_member(member_id, (0.0, case.self_weight.factor, 0.0)):
                _arrow(ax, (p + q) / 2, np.array([0.0, case.self_weight.factor, 0.0]) * 0.55,
                       sw_color, lw=1.6, tip_ball=False)
                continue
            direction = np.array([0.0, case.self_weight.factor, 0.0])
            _arrow(
                ax,
                (p + q) / 2,
                direction * 0.55,
                sw_color,
                lw=1.6,
                tip_ball=False,
            )
        total_sw = sum(self_weight_force(m, case)[1] for m, _, _ in MEMBERS)
        legend_items.append(Line2D([0], [0], color=sw_color, lw=2.4,
                                  label=f"Self-weight \u2193 \u2212Y, total {total_sw:.3f} kN"))

    # ---- distributed loads: arrows along the member (kN/m, global dir) ----
    # A combination (or any case) can stack more than one distributed load on
    # the SAME member — e.g. dead + live on a roof beam. Drawn at identical
    # positions those bands sit exactly on top of each other and become
    # unreadable, so every load past the first on a given member is nudged
    # sideways, perpendicular to both the member and its own load direction,
    # so stacked loads appear as separate parallel bands instead of one blob.
    dl_seen_on_member = {}
    dl_groups = {}
    for dl in case.distributed_loads:
        ni, nj = next((ni, nj) for m, ni, nj in MEMBERS if m == dl.member_id)
        p0, q0 = np.array(NODES[ni]), np.array(NODES[nj])
        d = np.array({"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[dl.direction[0]])
        sign = -1.0 if dl.direction.endswith("-") else 1.0
        vec = d * sign * min(dl.magnitude, 1.0) * 0.70
        stack_idx = dl_seen_on_member.get(dl.member_id, 0)
        dl_seen_on_member[dl.member_id] = stack_idx + 1
        axis = q0 - p0
        axis = axis / (np.linalg.norm(axis) + 1e-9)
        perp = np.cross(axis, d)
        perp_n = np.linalg.norm(perp)
        perp = perp / perp_n if perp_n > 1e-6 else np.array([0.0, 0.0, 1.0])
        lateral = perp * 0.30 * stack_idx
        load_glyph_color = color_for(DIR_COLOR[dl.direction])
        _draw_line_load(ax, dl.member_id, dl.direction, dl.magnitude,
                        load_glyph_color, show_band, BAND_ALPHA, lateral)
        group = (
            dl.direction,
            dl.magnitude,
            dl.unit,
            dl.distribution_type,
        )
        dl_groups.setdefault(group, []).append(dl.member_id)
    for (direction, magnitude, unit, _distribution_type), member_ids in dl_groups.items():
        legend_items.append(Line2D(
            [0], [0], color=color_for(DIR_COLOR[direction]), lw=2.4,
            label=f"{magnitude:g} {unit} UDL {DIR_GLYPH[direction]} "
                  f"({len(member_ids)} members)",
        ))

    # ---- member point loads at conceptual location (no new node) ----
    pl_seen_on_member = {}
    pl_groups = {}
    for pl in case.point_loads:
        ni, nj = next((ni, nj) for m, ni, nj in MEMBERS if m == pl.member_id)
        p, q = np.array(NODES[ni]), np.array(NODES[nj])
        d = np.array({"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[pl.direction[0]])
        sign = -1.0 if pl.direction.endswith("-") else 1.0
        origin = p + (q - p) * pl.location
        stack_idx = pl_seen_on_member.get(pl.member_id, 0)
        pl_seen_on_member[pl.member_id] = stack_idx + 1
        # stagger a second/third point load at the same spot sideways, and
        # drop its label further so stacked labels don't overlap either
        stagger = stack_idx * 0.55
        # arrow only — no floating "6 kN @ 50%" text on the model itself.
        # That text (one per load) was landing on whichever member/node
        # happened to be nearby on screen and was the biggest source of the
        # clutter around busy nodes; the exact number is in the legend
        # instead, and the arrow + tip ball still shows location/direction.
        load_glyph_color = color_for(DIR_COLOR[pl.direction])
        _arrow(ax, origin + [stagger, -0.12, 0], d * sign * min(pl.magnitude, 1.0) * 1.2,
               load_glyph_color, headroom=0.5, lw=2.7)
        group = (pl.direction, pl.magnitude, pl.unit, pl.location)
        pl_groups.setdefault(group, []).append(pl.member_id)
    for (direction, magnitude, unit, location), member_ids in pl_groups.items():
        legend_items.append(Line2D(
            [0], [0], color=color_for(DIR_COLOR[direction]), lw=2.4,
            label=f"{magnitude:g} {unit} point {DIR_GLYPH[direction]} "
                  f"@ {location:.0%} ({len(member_ids)} members)",
        ))

    # ---- temperature loads: red/blue member overlays; temperature is not force ----
    member_ends = {member_id: (node_i, node_j) for member_id, node_i, node_j in MEMBERS}
    for tl in case.temperature_loads:
        if abs(tl.temperature_change) < 1e-12:
            continue
        thermal_color = "#C62828" if tl.temperature_change > 0 else "#1565C0"
        sign = "+" if tl.temperature_change > 0 else "\u2212"
        thermal_segments = []
        for member_id in tl.member_ids:
            node_i, node_j = member_ends[member_id]
            thermal_segments.append(
                (_pt(NODES[node_i]), _pt(NODES[node_j]))
            )
        if thermal_segments:
            ax.add_collection3d(
                Line3DCollection(
                    thermal_segments,
                    colors=thermal_color,
                    linewidths=4.5,
                    alpha=0.9,
                    zorder=6,
                    gid="fb_members",
                )
            )

        arrow_length = 0.03 * L
        for member_id in tl.member_ids[::4]:
            node_i, node_j = member_ends[member_id]
            p = np.asarray(NODES[node_i], dtype=float)
            q = np.asarray(NODES[node_j], dtype=float)
            axis = (q - p) / np.linalg.norm(q - p)
            midpoint = (p + q) / 2.0
            half_arrow = axis * (arrow_length / 2.0)
            for direction in (-1.0, 1.0):
                ax.quiver(
                    *_pt(midpoint),
                    *_vec(direction * half_arrow),
                    color=thermal_color,
                    lw=2.0,
                    arrow_length_ratio=0.2,
                    pivot="middle",
                    zorder=7,
                    gid="fb_load_arrow",
                )
        legend_items.append(Line2D(
            [0], [0], color=thermal_color, lw=2.2,
            label=f"{len(tl.member_ids)} members {sign}{abs(tl.temperature_change):g} "
                  f"\u00b0C (thermal strain, NOT a force)"))

    # ---- nodal loads ----
    # A combination can put more than one nodal load on the same node in the
    # same rough direction (e.g. wind X + a live-load nodal reaction on N5) —
    # stagger each extra one so the arrows/labels fan out instead of stacking.
    nl_seen_on_node = {}
    nl_groups = {}
    max_nodal_force = max(
        (float(np.linalg.norm((nl.fx, nl.fy, nl.fz))) for nl in case.nodal_loads),
        default=0.0,
    )
    max_arrow_length = 0.06 * L
    for nl in case.nodal_loads:
        v = np.array([nl.fx, nl.fy, nl.fz])
        mag = float(np.linalg.norm(v))
        if mag <= 0.0 or max_nodal_force <= 0.0:
            continue
        axis = int(np.argmax(np.abs(v)))
        sign = "+" if v[axis] > 0 else "-"
        dname = "XYZ"[axis] + sign
        stack_idx = nl_seen_on_node.get(nl.node_id, 0)
        nl_seen_on_node[nl.node_id] = stack_idx + 1
        # push the arrow origin slightly along its own direction so the label
        # never covers the node ID text; extra loads on the same node also
        # fan out perpendicular to the load so they stay visually separate
        off = v / (mag + 1e-9) * 0.35
        if stack_idx:
            perp = np.cross(v, [0.0, 1.0, 0.0])
            perp_n = np.linalg.norm(perp)
            if perp_n > 1e-6:
                off = off + (perp / perp_n) * 0.40 * stack_idx
        arrow_length = max_arrow_length * mag / max_nodal_force
        arrow_vector = v / mag * arrow_length
        load_glyph_color = color_for(DIR_COLOR[dname])
        _arrow(
            ax,
            np.array(NODES[nl.node_id]) + off,
            arrow_vector,
            load_glyph_color,
            headroom=0.0,
            lw=2.7,
            tip_ball=False,
        )
        nl_groups.setdefault(dname, []).append((nl.node_id, mag))
    for direction, node_loads in nl_groups.items():
        direction_total = sum(magnitude for _node_id, magnitude in node_loads)
        legend_items.append(Line2D(
            [0], [0], color=color_for(DIR_COLOR[direction]), lw=2.4,
            label=f"{_fmt_kn(direction_total)} kN {DIR_GLYPH[direction]} "
                  f"({len(node_loads)} nodes; max {max_nodal_force:.3f} kN)",
        ))

    for line in extra_legend or []:
        legend_items.append(Line2D([0], [0], color=INK, lw=0.0,
                                   label=line))

    # Display axes: X = model X, Y = model Z, Z (vertical) = model Y.
    # Use each coordinate's actual span; using the bridge length on all three
    # axes made the short height and width nearly invisible.
    model_points = np.asarray(list(NODES.values()), dtype=float)
    x_min, y_min, z_min = model_points.min(axis=0)
    x_max, y_max, z_max = model_points.max(axis=0)
    x_span = max(x_max - x_min, 1.0)
    y_span = max(y_max - y_min, 1.0)
    z_span = max(z_max - z_min, 1.0)
    x_pad = max(2.6, x_span * 0.02)
    width_pad = max(1.5, z_span * 0.25)
    height_pad = max(2.6, y_span * 0.06)
    ax.set_xlim(x_min - x_pad, x_max + x_pad)
    ax.set_ylim(z_min - width_pad, z_max + width_pad)
    ax.set_zlim(y_min - height_pad, y_max + height_pad)
    for axis_obj in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis_obj.set_major_locator(MaxNLocator(nbins=4, integer=True))
    diaph_leg = getattr(_draw_structure, "diaph_legend", None)
    if diaph_leg is not None:
        legend_items.append(diaph_leg)
    # Slightly exaggerate cross-bridge depth for a legible 3D view while
    # keeping the bridge's true length and tower height proportions.
    display_width = max(z_span, x_span * 0.12)
    ax.set_box_aspect([x_span, display_width, y_span], zoom=1.0)
    ax.view_init(elev=22, azim=-50)
    ax.set_xlabel("X (m)", color=INK, fontsize=10, labelpad=12)
    ax.set_ylabel("Z (m)", color=INK, fontsize=10)
    ax.set_zlabel("Y (m) \u2191", color=INK, fontsize=10, labelpad=8)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.set_rotate_label(False)  # keep axis labels horizontal / readable
    ax.tick_params(labelsize=8, colors="#6A5A8E", pad=1)
    # Title block: bold case line with a smaller, lighter subtitle placed
    # below it via fig.text so they never overlap the 3D axes.
    # Title block: bold case line centered over the 3D axes, with a lighter
    # subtitle beneath it, and the legend below BOTH so the three blocks can
    # never collide (case 5/7 legends are wide, so they get the full width).
    title_line = title_override or f"BRIDGE LOAD CASE {case.id} — {case.name}   ({case.category})"
    title_fontsize = min(14.0, max(8.0, fig.get_figwidth() * 1.6))
    subtitle_width = max(40, int(fig.get_figwidth() * 9))
    subtitle_fontsize = min(8.5, max(6.8, fig.get_figwidth() * 0.7))
    fig.text(0.5, 0.985, title_line,
             ha="center", va="top", fontsize=title_fontsize,
             fontweight="bold", color=INK, zorder=20)
    fig.text(0.5, 0.952,
             "\n".join(textwrap.wrap(case.description, width=subtitle_width)),
             ha="center", va="top", fontsize=subtitle_fontsize,
             color="#6A5A8E", zorder=20)
    if legend_items:
        n_items = len(legend_items)
        # scale columns/font to the item count so a heavily-loaded combination
        # (even after merging) still fits inside the figure instead of
        # spilling past the top edge of the canvas
        if n_items > 9:
            ncols, leg_fs = 3, 7
        elif n_items > 4:
            ncols, leg_fs = 2, 8
        else:
            ncols, leg_fs = 1, 8
        # figure-level legend pinned below the title block, top-left:
        # clear of title, subtitle, bottom axis labels, and the right panel
        leg = fig.legend(handles=legend_items,
                         title=f"BRIDGE LOADS — CASE {case.id}", title_fontsize=9,
                         loc="upper left", bbox_to_anchor=(0.015, 0.905), fontsize=leg_fs,
                         ncol=ncols, columnspacing=1.0,
                         handlelength=1.5, handletextpad=0.6,
                         facecolor="#F7F4EF", edgecolor="#C4B5A0", framealpha=0.94,
                         labelcolor=INK, borderpad=0.8, labelspacing=0.45)
        leg.get_title().set_fontweight("bold")
        leg.get_title().set_color(INK)
        leg.set_zorder(10)
    # Full case details are shown in the Load View sidebar; keep the plot area
    # free of a duplicate panel so the bridge and load numbers can be larger.
    if save_path:
        fig.savefig(save_path, dpi=200, bbox_inches="tight", facecolor="#EDE8DF")
        print(f"Viewer figure saved: {save_path}")
    return fig


def render_combination(model: FrameModel, combo: LoadCombination,
                       save_path: Optional[Path] = None, show_grid: bool = True,
                       show_band: bool = True, show_ids: bool = False):
    """Render a combination: each referenced case's loads scaled by its factor,
    then MERGED per member/node so the picture shows one net glyph per member
    or node — not one per contributing case stacked on top of each other.

    Combining first (instead of drawing dead, live, wind, ... as separate
    overlapping arrows on the same beam) is what keeps a combination
    readable: the drawing shows the combination's actual total load, which is
    what a combination represents. A beam carrying 1.2 x 5 kN/m dead plus
    1.6 x 3 kN/m live draws and labels ONE 10.8 kN/m band, not two stacked
    bands with duplicate legend lines.

    The MAGNITUDES shown are the factored, SUMMED totals. A viewer-only
    scaled/merged copy of each case is composed; the underlying load data is
    never modified.
    """
    import copy as _copy
    from rev3_loads import MemberDistributedLoad, MemberPointLoad, NodalLoad

    view = LoadCase(id=9000 + combo.id, name=combo.name,
                    category=f"Combination ({combo.design_method})",
                    description=f"{combo.name} \u2014 {combo.source}")
    by_id = {c.id: c for c in model.load_cases}

    dl_totals = {}      # (member_id, direction) -> [magnitude, unit, distribution_type]
    pl_totals = {}      # (member_id, direction, location) -> [magnitude, unit]
    nl_totals = {}      # node_id -> [fx, fy, fz, mx, my, mz, unit]
    sw_factor, sw_ref = 0.0, None

    for case_id, factor in combo.factors.items():
        case = by_id[case_id]
        if case.self_weight:
            sw_factor += case.self_weight.factor * factor
            sw_ref = case.self_weight
        for dl in case.distributed_loads:
            entry = dl_totals.setdefault((dl.member_id, dl.direction),
                                         [0.0, dl.unit, dl.distribution_type])
            entry[0] += dl.magnitude * factor
        for pl in case.point_loads:
            entry = pl_totals.setdefault(
                (pl.member_id, pl.direction, round(pl.location, 3)), [0.0, pl.unit])
            entry[0] += pl.magnitude * factor
        for nl in case.nodal_loads:
            entry = nl_totals.setdefault(nl.node_id, [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, nl.unit])
            entry[0] += nl.fx * factor; entry[1] += nl.fy * factor; entry[2] += nl.fz * factor
            entry[3] += nl.mx * factor; entry[4] += nl.my * factor; entry[5] += nl.mz * factor
        for tl in case.temperature_loads:
            view.temperature_loads.append(TemperatureLoad(
                tl.member_ids, tl.temperature_change * factor,
                tl.reference_temperature, tl.unit, tl.load_case_id))

    if sw_ref is not None and abs(sw_factor) > 1e-9:
        sw = _copy.copy(sw_ref)
        sw.factor = sw_factor
        view.self_weight = sw
    for (member_id, direction), (mag, unit, dist_type) in dl_totals.items():
        if abs(mag) < 1e-9:
            continue
        view.distributed_loads.append(
            MemberDistributedLoad(member_id, direction, mag, dist_type, unit))
    for (member_id, direction, loc), (mag, unit) in pl_totals.items():
        if abs(mag) < 1e-9:
            continue
        view.point_loads.append(MemberPointLoad(member_id, loc, direction, mag, unit))
    for node_id, (fx, fy, fz, mx, my, mz, unit) in nl_totals.items():
        if all(abs(v) < 1e-9 for v in (fx, fy, fz, mx, my, mz)):
            continue
        view.nodal_loads.append(NodalLoad(node_id, fx, fy, fz, mx, my, mz, "", unit))

    fig = draw_load_case(
        model,
        view,
        save_path,
        show_grid=show_grid,
        title_override=f"Bridge combination \u2014 {combo.name} "
                        f"({combo.design_method})",
        show_band=show_band,
        show_ids=show_ids,
    )
    return fig

def render_all(model: FrameModel):
    """Render one PNG per load case (req. 12)."""
    paths = []
    for case in model.load_cases:
        safe = case.name.replace(" ", "_").replace("/", "-")
        path = OUTPUT_DIR / f"rev3_loads_case{case.id}_{safe}.png"
        fig = draw_load_case(model, case, path)
        plt.close(fig)
        paths.append(path)
    return paths


if __name__ == "__main__":
    from rev3_loads import build_rev3_load_cases, default_diaphragm
    from rev3_analysis import run_rev3_workflow
    import os
    os.environ.setdefault("MPLBACKEND", "Agg")
    # Windows consoles default to cp1252 and choke on the → / °C glyphs the
    # viewer uses; force UTF-8 so console output (and render_all logs) survive.
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    model, diaphragm, validation, results, combos = run_rev3_workflow(run_analysis=False)
    for line in validation:
        print(line)
    print(diaphragm.describe())
    render_all(model)
    # representative combination images: first LRFD and first ASD with temperature
    from rev3_loads import (nscp_lrfd_combinations, nscp_asd_combinations,
                            nscp_temperature_combinations)
    lrfd, asd, temp = (nscp_lrfd_combinations(), nscp_asd_combinations(),
                       nscp_temperature_combinations())
    for combo, tag in ((lrfd[0], "1"), (asd[0], "13"), (temp[0], "temp")):
        fig = render_combination(model, combo)
        fig.savefig(OUTPUT_DIR / f"rev3_combination_{tag}.png", dpi=200,
                    bbox_inches="tight", facecolor=fig.get_facecolor())
        plt.close(fig)
        print(f"Combination figure saved: rev3_combination_{tag}.png")
