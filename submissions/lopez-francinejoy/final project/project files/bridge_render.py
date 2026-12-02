"""NumPy geometry builders for structural visualization.

These helpers can be tested without Qt, a GPU or a rendering backend.

Coordinates are DISPLAY coordinates (x, z, y): model Y (gravity) is the third
axis, which is the display vertical.

Face arrays use the VTK flat layout ``[n, i0, i1, ..., n, i0, ...]`` and line
arrays use ``[2, a, b, 2, a, b, ...]``.
"""
from __future__ import annotations

import math
import re
from functools import lru_cache
from typing import Iterable, Sequence

import numpy as np

TUBE_SIDES = 8
MAX_PULLBACK = 0.45

_EMPTY_POINTS = np.empty((0, 3), dtype=float)
_EMPTY_INDEX = np.empty(0, dtype=np.int64)


def radius_from_area(area_m2: float, minimum: float = 0.0) -> float:
    """Display radius of a member from its cross-section area.

    Matches the Matplotlib rendered mode (0.45 x equivalent-circle radius,
    clamped to 0.02..0.35 m) so both renderers show the same sections.
    ``minimum`` keeps thin members visible when the whole bridge is in view.
    """
    radius = min(0.35, max(0.02, math.sqrt(max(float(area_m2), 0.0) / math.pi) * 0.45))
    return max(radius, float(minimum))


def architectural_radius(area_m2: float) -> float:
    """Readability scale for presentation steel with unknown outside dimensions."""
    return min(2.6, max(0.45, 2.8 * math.sqrt(max(float(area_m2), 0.0) / math.pi)))


def to_uint8_colors(colors) -> np.ndarray:
    """RGB colours as (n, 3) uint8. Floats are interpreted as 0..1."""
    array = np.asarray(colors)
    if array.size == 0:
        return np.empty((0, 3), dtype=np.uint8)
    array = array.reshape(-1, 3)
    if array.dtype.kind == "f":
        array = np.clip(np.round(array * 255.0), 0, 255)
    return array.astype(np.uint8)


def _frames(direction: np.ndarray):
    """Two unit vectors perpendicular to each unit direction (right-handed)."""
    reference = np.zeros_like(direction)
    near_vertical = np.abs(direction[:, 2]) >= 0.9
    reference[:, 0] = np.where(near_vertical, 1.0, 0.0)
    reference[:, 2] = np.where(near_vertical, 0.0, 1.0)
    first = np.cross(direction, reference)
    first /= np.linalg.norm(first, axis=1, keepdims=True)
    second = np.cross(direction, first)
    return first, second


def build_line_arrays(segments) -> tuple[np.ndarray, np.ndarray]:
    """(points, lines) for n segments given as (n, 2, 3) or a list of point pairs."""
    points = np.asarray(segments, dtype=float).reshape(-1, 3)
    count = len(points) // 2
    if count == 0:
        return _EMPTY_POINTS.copy(), _EMPTY_INDEX.copy()
    points = points[: 2 * count]
    lines = np.column_stack(
        (
            np.full(count, 2, dtype=np.int64),
            np.arange(0, 2 * count, 2, dtype=np.int64),
            np.arange(1, 2 * count, 2, dtype=np.int64),
        )
    ).ravel()
    return points, lines


def build_tube_arrays(
    starts,
    ends,
    radii,
    colors,
    sides: int = TUBE_SIDES,
    pullback: float = 0.0,
):
    """Open prisms between member ends, one radius per member.

    Returns ``(points, faces, point_colors, kept)``. Vertices are NOT shared
    between members, so a per-point colour array colours each member
    independently and smooth shading only blends around a single tube.
    ``kept`` holds the indices of the input members that were drawn (zero-length
    members are skipped).
    """
    if sides < 3:
        raise ValueError("A tube needs at least 3 sides")
    starts = np.asarray(starts, dtype=float).reshape(-1, 3)
    ends = np.asarray(ends, dtype=float).reshape(-1, 3)
    radii = np.asarray(radii, dtype=float).reshape(-1)
    colors = to_uint8_colors(colors)
    if not (len(starts) == len(ends) == len(radii) == len(colors)):
        raise ValueError("starts, ends, radii and colors must have the same length")

    pullback = min(max(float(pullback), 0.0), MAX_PULLBACK)
    axis = ends - starts
    length = np.linalg.norm(axis, axis=1)
    kept = np.flatnonzero(length > 1e-12)
    if kept.size == 0:
        return _EMPTY_POINTS.copy(), _EMPTY_INDEX.copy(), np.empty((0, 3), np.uint8), kept

    axis = axis[kept]
    length = length[kept]
    start = starts[kept] + axis * pullback
    end = ends[kept] - axis * pullback
    direction = axis / length[:, None]
    first, second = _frames(direction)

    angles = np.linspace(0.0, 2.0 * math.pi, sides, endpoint=False)
    ring = radii[kept][:, None, None] * (
        np.cos(angles)[None, :, None] * first[:, None, :]
        + np.sin(angles)[None, :, None] * second[:, None, :]
    )
    points = np.concatenate(
        (start[:, None, :] + ring, end[:, None, :] + ring), axis=1
    ).reshape(-1, 3)

    base = (np.arange(len(kept), dtype=np.int64) * 2 * sides)[:, None]
    k = np.arange(sides, dtype=np.int64)[None, :]
    nxt = (k + 1) % sides
    quads = np.stack(
        (
            np.full((len(kept), sides), 4, dtype=np.int64),
            base + k,
            base + nxt,
            base + sides + nxt,
            base + sides + k,
        ),
        axis=2,
    ).reshape(-1)
    point_colors = np.repeat(colors[kept], 2 * sides, axis=0)
    return points, quads, point_colors, kept


def section_side_quads(start, end, local_y, local_z, outlines, pullback=0.0):
    """Sweep local y/z outlines between the analytical member endpoints."""
    start, end = np.asarray(start), np.asarray(end)
    axis = end - start
    if np.linalg.norm(axis) <= 1e-12:
        return np.empty((0, 4, 3))
    pullback = min(max(float(pullback), 0), MAX_PULLBACK)
    faces = []
    for outline in outlines:
        ring = outline[:, :1] * local_y + outline[:, 1:] * local_z
        a = start + axis * pullback + ring
        b = end - axis * pullback + ring
        faces.extend(np.stack((a, np.roll(a, -1, axis=0), np.roll(b, -1, axis=0), b), axis=1))
    return np.asarray(faces)


@lru_cache(maxsize=8)
def architectural_context_faces(segments):
    """Skin closed four-sided plinths already present in visual-only linework."""
    from collections import defaultdict

    neighbors = defaultdict(set)
    for a, b in segments:
        if a != b:
            neighbors[a].add(b)
            neighbors[b].add(a)
    unseen = set(neighbors)
    faces = []
    while unseen:
        todo = [min(unseen)]
        group = set()
        while todo:
            point = todo.pop()
            if point in group:
                continue
            group.add(point)
            todo.extend(neighbors[point] - group)
        unseen.difference_update(group)
        levels = sorted({point[2] for point in group})
        if len(group) != 8 or len(levels) != 2 or any(len(neighbors[point]) != 3 for point in group):
            continue
        lower = sorted(point for point in group if point[2] == levels[0])
        upper = group.difference(lower)
        if len(lower) != 4:
            continue
        connections = [neighbors[point] & upper for point in lower]
        if any(len(link) != 1 for link in connections) or len(set.union(*connections)) != 4:
            continue
        center = np.mean(lower, axis=0)
        lower.sort(key=lambda point: math.atan2(point[1] - center[1], point[0] - center[0]))
        top = [next(iter(neighbors[point] & upper)) for point in lower]
        edges = [(i, (i + 1) % 4) for i in range(4)]
        if not all(lower[j] in neighbors[lower[i]] and top[j] in neighbors[top[i]] for i, j in edges):
            continue
        faces.extend((tuple(reversed(lower)), tuple(top)))
        faces.extend((lower[i], lower[j], top[j], top[i]) for i, j in edges)
    return tuple(faces)


def build_support_arrays(points, size: float) -> tuple[np.ndarray, np.ndarray]:
    """Pin symbols: a square pyramid with its apex on every support node."""
    points = np.asarray(points, dtype=float).reshape(-1, 3)
    if len(points) == 0 or size <= 0.0:
        return _EMPTY_POINTS.copy(), _EMPTY_INDEX.copy()
    half = size * 0.6
    local = np.array(
        (
            (0.0, 0.0, 0.0),
            (-half, -half, -size),
            (half, -half, -size),
            (half, half, -size),
            (-half, half, -size),
        )
    )
    vertices = (points[:, None, :] + local[None, :, :]).reshape(-1, 3)
    base = (np.arange(len(points), dtype=np.int64) * 5)[:, None]
    faces = []
    for a, b, c in ((0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1)):
        faces.append(
            np.stack(
                (np.full((len(points), 1), 3), base + a, base + b, base + c), axis=2
            ).reshape(len(points), -1)
        )
    faces.append(
        np.stack(
            (np.full((len(points), 1), 4), base + 1, base + 2, base + 3, base + 4),
            axis=2,
        ).reshape(len(points), -1)
    )
    return vertices, np.concatenate(faces, axis=1).reshape(-1).astype(np.int64)


def build_arrow_arrays(
    starts,
    ends,
    head_fraction: float = 0.28,
    head_aspect: float = 0.32,
):
    """Batched arrows for one colour group.

    Returns ``(shaft_points, shaft_lines, head_points, head_faces)``: every
    shaft is a line segment and every head a 4-sided pyramid, so any number of
    arrows costs two PyVista actors instead of one actor per arrow.
    """
    starts = np.asarray(starts, dtype=float).reshape(-1, 3)
    ends = np.asarray(ends, dtype=float).reshape(-1, 3)
    if len(starts) != len(ends):
        raise ValueError("starts and ends must have the same length")
    vector = ends - starts
    length = np.linalg.norm(vector, axis=1)
    kept = np.flatnonzero(length > 1e-12)
    if kept.size == 0:
        return (
            _EMPTY_POINTS.copy(),
            _EMPTY_INDEX.copy(),
            _EMPTY_POINTS.copy(),
            _EMPTY_INDEX.copy(),
        )
    starts, ends, vector, length = starts[kept], ends[kept], vector[kept], length[kept]
    direction = vector / length[:, None]
    shaft_points, shaft_lines = build_line_arrays(np.stack((starts, ends), axis=1))

    head_length = length * float(head_fraction)
    head_radius = head_length * float(head_aspect)
    centre = ends - direction * head_length[:, None]
    first, second = _frames(direction)
    corners = np.stack(
        (
            centre + first * head_radius[:, None],
            centre + second * head_radius[:, None],
            centre - first * head_radius[:, None],
            centre - second * head_radius[:, None],
        ),
        axis=1,
    )
    head_points = np.concatenate((ends[:, None, :], corners), axis=1).reshape(-1, 3)
    base = (np.arange(len(kept), dtype=np.int64) * 5)[:, None]
    triangles = []
    for a, b in ((1, 2), (2, 3), (3, 4), (4, 1)):
        triangles.append(
            np.stack(
                (np.full((len(kept), 1), 3), base, base + a, base + b), axis=2
            ).reshape(len(kept), -1)
        )
    triangles.append(
        np.stack(
            (np.full((len(kept), 1), 4), base + 1, base + 2, base + 3, base + 4),
            axis=2,
        ).reshape(len(kept), -1)
    )
    head_faces = np.concatenate(triangles, axis=1).reshape(-1).astype(np.int64)
    return shaft_points, shaft_lines, head_points, head_faces


_MEMBER_TOKEN = re.compile(r"^M?(\d+)$")
_NODE_TOKEN = re.compile(r"^N(\d+)$")


def moment_glyph(center, axis, value: float, radius: float):
    """Signed right-hand rotation in model coordinates, with a tangent arrowhead."""
    direction = np.asarray(axis, dtype=float).reshape(1, 3)
    first, second = _frames(direction)
    angles = np.linspace(0.0, math.copysign(1.6 * math.pi, value), 17)
    ring = np.asarray(center) + radius * (
        np.cos(angles)[:, None] * first + np.sin(angles)[:, None] * second
    )
    tip = ring[-1]
    stem = ring[-2]
    radial = (tip - center) * 0.14
    return np.concatenate((np.stack((ring[:-1], ring[1:]), axis=1),
                           [(stem + radial, tip), (stem - radial, tip)]))


def parse_quick_find(
    query: str,
    member_ids: Iterable[str],
    node_ids: Iterable[int],
):
    """Parse 'M12, N5 77' into ``(found, missing)``.

    ``found`` is an ordered, de-duplicated list of ``("member", "M12")`` /
    ``("node", 5)``. A bare number means a member. ``missing`` keeps the tokens
    that matched nothing, so the UI can report them.
    """
    members = {identifier.upper(): identifier for identifier in member_ids}
    nodes = {int(identifier) for identifier in node_ids}
    found: list[tuple[str, object]] = []
    missing: list[str] = []
    for token in (t for t in re.split(r"[,;\s]+", (query or "").strip().upper()) if t):
        member_match = _MEMBER_TOKEN.match(token)
        node_match = _NODE_TOKEN.match(token)
        item = None
        if node_match and int(node_match.group(1)) in nodes:
            item = ("node", int(node_match.group(1)))
        elif member_match and f"M{int(member_match.group(1))}" in members:
            item = ("member", members[f"M{int(member_match.group(1))}"])
        if item is None:
            missing.append(token)
        elif item not in found:
            found.append(item)
    return found, missing


def selection_bounds(points: Sequence, minimum_pad: float):
    """Padded (xmin, xmax, ymin, ymax, zmin, zmax) around the given points."""
    array = np.asarray(points, dtype=float).reshape(-1, 3)
    low, high = array.min(axis=0), array.max(axis=0)
    pad = max(float(np.max(high - low)) * 1.5, float(minimum_pad))
    low, high = low - pad, high + pad
    return (low[0], high[0], low[1], high[1], low[2], high[2])
