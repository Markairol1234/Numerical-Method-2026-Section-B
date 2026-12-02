"""Render the Forth Bridge 3D centerline model to a PNG (no GUI needed).

Run: python render_bridge.py
Output: forth_bridge_outputs/bridge_render.png (and _ortho variant)
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Line3DCollection

from cube_structure_rev4 import (
    GROUP_COLORS,
    MEMBER_GROUPS,
    MEMBERS,
    NODES,
    SUPPORTS,
    VISUAL_CONTEXT,
)

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "forth_bridge_outputs"

GROUP_WEIGHTS = {
    "MAIN_TOWER_LEG": 2.4,
    "PIER": 2.0,
    "UPPER_CHORD": 1.6,
    "LOWER_CHORD": 1.6,
    "MAIN_DIAGONAL": 1.2,
    "MAIN_POST": 1.4,
    "DECK_CHORD": 1.0,
    "DECK_WEB": 0.7,
    "DECK_POST": 0.7,
    "FLOOR_BEAM": 0.7,
    "DECK_PLAN_BRACE": 0.5,
    "BOTTOM_TRANSVERSE": 0.6,
    "TOP_TRANSVERSE": 0.6,
    "TOP_LATERAL": 0.5,
}


def render(elev: float, azim: float, name: str, perspective: bool = True) -> Path:
    fig = plt.figure(figsize=(16, 8), facecolor="#eef3f7")
    ax = fig.add_axes([0.02, 0.03, 0.96, 0.9], projection="3d")
    ax.set_facecolor("#eef3f7")

    if VISUAL_CONTEXT:
        ax.add_collection3d(
            Line3DCollection(
                [
                    ((s[0], s[2], s[1]), (e[0], e[2], e[1]))
                    for s, e in VISUAL_CONTEXT
                ],
                colors="#8a9098",
                linewidths=0.5,
                alpha=0.15,
                zorder=1,
            )
        )

    # Draw deck/brace members first, primary members (piers, tower legs,
    # chords, diagonals) last so they render on top of the deck.
    PRIMARY = {
        "MAIN_TOWER_LEG", "PIER", "UPPER_CHORD", "LOWER_CHORD",
        "MAIN_DIAGONAL", "MAIN_POST",
    }
    deck_items, primary_items = [], []
    for member_id, ni, nj in MEMBERS:
        p, q = NODES[ni], NODES[nj]
        group = MEMBER_GROUPS[member_id]
        item = (
            ((p[0], p[2], p[1]), (q[0], q[2], p[1] * 0 + q[1])),
            GROUP_COLORS[group],
            GROUP_WEIGHTS[group],
        )
        (primary_items if group in PRIMARY else deck_items).append(item)
    for items, zorder, alpha in (
        (deck_items, 3, 0.85),
        (primary_items, 4, 0.98),
    ):
        ax.add_collection3d(
            Line3DCollection(
                [seg for seg, _c, _w in items],
                colors=[c for _seg, c, _w in items],
                linewidths=[w for _seg, _c, w in items],
                alpha=alpha,
                zorder=zorder,
            )
        )

    support_points = [(NODES[n][0], NODES[n][2], NODES[n][1]) for n in SUPPORTS]
    ax.scatter(
        *zip(*support_points),
        color="#222222",
        s=45,
        depthshade=False,
        label="Pinned supports",
        zorder=6,
    )

    xs = [p[0] for p in NODES.values()]
    ys = [p[1] for p in NODES.values()]
    zs = [p[2] for p in NODES.values()]
    pad_x = (max(xs) - min(xs)) * 0.04
    ax.set_xlim(min(xs) - pad_x, max(xs) + pad_x)
    ax.set_ylim(min(zs) - 25, max(zs) + 25)
    ax.set_zlim(min(ys) - 15, max(ys) + 15)
    # Ground plane matched to the long, narrow bridge footprint.
    gx0, gx1 = min(xs) - 60, max(xs) + 60
    gz0, gz1 = min(zs) - 30, max(zs) + 30
    gy = min(ys) - 2
    ax.plot(
        [gx0, gx1, gx1, gx0, gx0],
        [gz0, gz0, gz1, gz1, gz0],
        [gy, gy, gy, gy, gy],
        color="#9fb0a4",
        linewidth=1.2,
        alpha=0.9,
        zorder=0,
    )
    ax.set_box_aspect((max(xs) - min(xs), (max(zs) - min(zs)) + 50, max(ys) - min(ys) + 30))
    if perspective:
        ax.set_proj_type("persp", focal_length=0.35)
    ax.view_init(elev=elev, azim=azim)
    ax.set_xlabel("X (m)")
    ax.set_ylabel("Z (m)")
    ax.set_zlabel("Y (m)")
    ax.tick_params(labelsize=8)
    ax.set_title(
        f"Forth Bridge — 3D centerline frame model ({len(NODES)} nodes, "
        f"{len(MEMBERS)} members, span 1457 m)",
        fontsize=15,
        pad=12,
    )
    handles = [
        plt.Line2D([0], [0], color=c, lw=3, label=g) for g, c in GROUP_COLORS.items()
    ]
    handles.append(plt.Line2D([0], [0], color="#222222", marker="o", lw=0, label="Pinned supports"))
    ax.legend(handles=handles, loc="upper left", fontsize=8, framealpha=0.9)
    path = OUTPUT / name
    fig.savefig(path, dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)
    return path


if __name__ == "__main__":
    OUTPUT.mkdir(parents=True, exist_ok=True)
    print(render(18, -58, "bridge_render.png"))
    print(render(2, -90, "bridge_render_elevation.png", perspective=False))
