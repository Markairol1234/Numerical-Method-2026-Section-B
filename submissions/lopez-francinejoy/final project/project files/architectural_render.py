"""Shaded architectural perspective shared by STRUX and its A1 poster."""
from matplotlib.collections import PolyCollection
import numpy as np

import bridge_core as core
from bridge_render import architectural_context_faces, architectural_radius, build_tube_arrays


def display(point):
    x, y, z = point
    return x, z, y


def camera(nodes):
    low, high = nodes.min(axis=0), nodes.max(axis=0)
    span = max(high[0] - low[0], high[1] - low[1], high[2] - low[2])
    center = (low + high) / 2
    eye = np.array((high[0] + .1 * span, center[1] - .57 * span, low[2] + .025 * span))
    target = np.array((center[0], center[1], center[2]))
    forward = target - eye
    forward /= np.linalg.norm(forward)
    right = np.cross(forward, (0., 0., 1.))
    right /= np.linalg.norm(right)
    up = np.cross(right, forward)

    def project(points):
        vectors = points - eye
        depth = vectors @ forward
        return (vectors @ np.column_stack((right, up))) / depth[..., None], depth

    horizontal = forward.copy()
    horizontal[2] = 0
    horizon, _ = project(eye + horizontal)
    return project, horizon[1]


def backdrop(ax, limits, horizon):
    x0, x1, y0, y1 = limits
    rows = np.linspace(y0, y1, 600)
    sky = np.array((.49, .67, .82))
    haze = np.array((.90, .93, .94))
    water = np.array((.21, .35, .45))
    shore_haze = np.array((.59, .70, .74))
    height = np.clip((rows - horizon) / max(y1 - horizon, 1e-8), 0, 1)
    depth = np.clip((horizon - rows) / max(horizon - y0, 1e-8), 0, 1)
    pixels = np.where((rows > horizon)[:, None],
                      haze + height[:, None] * (sky - haze),
                      shore_haze + depth[:, None]**.6 * (water - shore_haze))
    columns = np.linspace(0, 1, 900)
    altitude = (rows - horizon) / max(y1 - horizon, 1e-8)
    clouds = np.zeros((len(rows), len(columns)))
    for cx, cy, sx, sy, strength in ((.16,.66,.13,.047,.29), (.39,.46,.16,.042,.30),
                                     (.63,.78,.12,.053,.22), (.86,.53,.15,.055,.26)):
        clouds += strength * np.exp(-((columns - cx) / sx)**2 - ((altitude[:, None] - cy) / sy)**2)
    pixels = pixels[:, None, :] + clouds[..., None] * (1 - pixels[:, None, :])
    ax.imshow(pixels, origin="lower", extent=limits, aspect="auto", zorder=0)

    if y0 < horizon < y1:
        x = np.linspace(x0, x1, 150)
        ridge = .008 + .013 * np.sin(columns[:150] * 49)**2 + .010 * np.cos(columns[:150] * 109)**2
        ax.fill_between(x, horizon, horizon + ridge * (y1 - horizon), color="#84989a",
                        alpha=.72, linewidth=0, zorder=.1)
        rng = np.random.default_rng(2026)
        for depth in rng.random(430) ** 2:
            y = horizon - depth * (horizon - y0)
            x = rng.uniform(x0, x1)
            length = rng.uniform(.002, .020) * (x1 - x0) * (.4 + depth)
            ax.plot((x, x + length), (y, y), color=(.85, .92, .93),
                    alpha=.12 + .12 * depth, linewidth=.25 + .25 * depth, zorder=0.2)


def architectural_mesh(*, sides=12):
    """Return shaded faces in display-world coordinates."""
    if not core.MEMBERS:
        raise ValueError("Add structural members before opening the architectural render.")
    nodes = {key: display(value) for key, value in core.NODES.items()}
    context = tuple((display(start), display(end)) for start, end in core.VISUAL_CONTEXT)
    masonry = architectural_context_faces(context)
    radii = [architectural_radius(core.member_properties(member)["A"]) for member, _, _ in core.MEMBERS]
    starts = [nodes[start] for _, start, _ in core.MEMBERS]
    ends = [nodes[end] for _, _, end in core.MEMBERS]
    steel = (.66, .22, .16)
    vertices, faces, _, _ = build_tube_arrays(starts, ends, radii, [steel] * len(radii), sides=sides)
    quads = vertices[faces.reshape(-1, 5)[:, 1:]]
    colours = np.repeat(np.array([steel]), len(quads), axis=0)
    if masonry:
        quads = np.concatenate((quads, np.array(masonry)))
        colours = np.concatenate((colours, np.tile((.65, .59, .50), (len(masonry), 1))))

    normals = np.cross(quads[:, 1] - quads[:, 0], quads[:, 2] - quads[:, 0])
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-12)
    sun = np.array((.48, -.69, .55))
    light = .50 + .50 * np.clip(normals @ sun, 0, 1)
    return np.array(list(nodes.values())), quads, colours * light[:, None]


def draw_architecture(ax, *, aspect=1.8):
    """Draw the fixed architectural perspective for print and PNG exports."""
    nodes, quads, colours = architectural_mesh()
    project, horizon = camera(nodes)
    projected, depth = project(quads)
    if np.any(depth <= 0):
        raise ValueError("The perspective camera is too close to the bridge geometry.")
    order = np.argsort(depth.mean(axis=1))[::-1]
    bounds = projected.reshape(-1, 2)
    low, high = bounds.min(axis=0), bounds.max(axis=0)
    width = (high[0] - low[0]) * 1.08
    center = (high + low) / 2
    height = max(width / aspect, (high[1] - low[1]) * 1.10)
    limits = (center[0] - width / 2, center[0] + width / 2,
              center[1] - height / 2, center[1] + height / 2)
    backdrop(ax, limits, horizon)
    ax.add_collection(PolyCollection(projected[order], facecolors=colours[order],
                                    edgecolors="none", antialiaseds=True, rasterized=True, zorder=2))
    ax.set(xlim=limits[:2], ylim=limits[2:])
    ax.set_axis_off()


def draw_architecture_3d(ax):
    """Build an orbitable version of the architectural presentation."""
    from itertools import product
    from mpl_toolkits.mplot3d import proj3d
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    _, faces, colours = architectural_mesh(sides=6)
    low, high = faces.reshape(-1, 3).min(axis=0), faces.reshape(-1, 3).max(axis=0)
    span = float(max(high - low))
    padding = span * np.array((.065, .22, .10))
    lower, upper = low - padding, high + padding
    water_level = low[2] - span * .004
    x0, y0, _ = lower
    x1, y1, _ = upper
    water = [(x0, y0, water_level), (x1, y0, water_level),
             (x1, y1, water_level), (x0, y1, water_level)]
    ax.set_facecolor("#a9c5d8")
    ax.figure.set_facecolor("#a9c5d8")
    # Keep the illustrative water behind the bridge independently of collection depth sorting.
    ax.computed_zorder = False
    ax.add_collection3d(Poly3DCollection([water], facecolors="#6d97a9", edgecolors="none",
                                        clip_on=False, zorder=1))
    ax.add_collection3d(Poly3DCollection(faces, facecolors=colours, edgecolors="none",
                                        clip_on=False, zorder=2))
    ax.set_axis_off()
    limits = tuple(zip(lower, upper, strict=True))
    corners = np.asarray(list(product(*zip(low, high, strict=True))))

    def fit():
        ax.set(xlim=limits[0], ylim=limits[1], zlim=limits[2])
        ax.apply_aspect()
        zoom = 1.12
        for _ in range(4):
            ax.set_box_aspect(upper - lower, zoom=zoom)
            x, y, _ = proj3d.proj_transform(*corners.T, ax.get_proj())
            projected = ax.figure.transFigure.inverted().transform(
                ax.transData.transform(np.column_stack((x, y))))
            reach = np.max(np.abs(projected - .5))
            if not np.isfinite(reach) or .40 <= reach <= .44:
                break
            candidate = float(np.clip(zoom * .42 / max(reach, 1e-6), .20, 2.2))
            if candidate == zoom:
                break
            zoom = candidate

    def reset():
        ax.view_init(elev=14, azim=-72)
        fit()

    reset()
    return reset, fit
