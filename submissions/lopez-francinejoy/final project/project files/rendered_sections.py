"""Resolve catalog section outlines without changing the analytical database."""
from functools import lru_cache
import json
from math import isclose

import numpy as np
from PyQt6.QtGui import QTransform

from aisc_section_preview import catalog_profile, profile_path
from engineering_units import INCH


@lru_cache(maxsize=1)
def _aisc_catalog():
    from reference_library import load_shape_rows

    return {row[2]: row for row in load_shape_rows()[1]}


@lru_cache(maxsize=4096)
def catalog_outlines(source, area, iy, iz, torsion):
    from reference_library import SHAPE_WORKBOOK

    prefix = f"{SHAPE_WORKBOOK.name} / Database v16.0 / "
    if not source.startswith(prefix):
        return ()
    try:
        row = _aisc_catalog().get(source[len(prefix):])
        if not row:
            return ()
        expected = (float(row[5]) * INCH**2, *(float(row[index]) * INCH**4 for index in (42, 38, 49)))
    except (OSError, ValueError):
        return ()
    if not all(isclose(a, b, rel_tol=1e-9) for a, b in zip((area, iy, iz, torsion), expected, strict=True)):
        return ()
    profile = catalog_profile(row, "Imperial")
    return profile_outlines(profile, INCH)


@lru_cache(maxsize=4096)
def custom_outlines(notes, area, iy, iz, torsion, family):
    from custom_section_designer import BUILT_UP, DIMENSIONS_MARKER, RECTANGLES_MARKER, built_up_properties, section_properties

    marker = RECTANGLES_MARKER if family == BUILT_UP else DIMENSIONS_MARKER
    _, found, data = notes.partition(marker)
    if not found:
        return ()
    try:
        dimensions = json.loads(data.removesuffix("."))
        if not isinstance(dimensions, list):
            return ()
        expected, profile = (built_up_properties(dimensions) if family == BUILT_UP
                             else section_properties(family, dimensions))
    except (KeyError, TypeError, ValueError, OverflowError):
        return ()
    current = dict(area_m2=area, Iy_m4=iy, Iz_m4=iz, J_m4=torsion)
    if not all(isclose(current[key], value, rel_tol=1e-9) for key, value in expected.items()):
        return ()
    return profile_outlines(profile, 1, custom=True)


def profile_outlines(profile, metres_per_unit, *, custom=False):
    if not profile or (profile[0] == "angle" and not custom):
        return ()
    kind, width, height, web, cap = profile
    center_x, center_z = width / 2, height / 2
    basis = np.eye(2)
    if kind == "tee":
        center_z = (width * cap * cap / 2 + web * (height - cap) * (height + cap) / 2) / (
            width * cap + web * (height - cap))
    elif kind == "channel":
        center_x = (width**2 * cap + web**2 * (height - 2 * cap) / 2) / (
            2 * width * cap + web * (height - 2 * cap))
    elif kind in ("angle", "double_angle", "built_up"):
        if kind == "built_up":
            rectangles = cap
        elif kind == "angle":
            rectangles = [(0, 0, width, web), (0, web, web, height - web)]
        else:
            leg = (width - cap) / 2
            rectangles = [
                (0, 0, leg, web), (leg - web, web, web, height - web),
                (leg + cap, 0, leg, web), (leg + cap, web, web, height - web),
            ]
        position = np.asarray(rectangles, dtype=float)
        widths, heights = position[:, 2], position[:, 3]
        areas = widths * heights
        centers = position[:, :2] + position[:, 2:] / 2
        center_x, center_z = np.average(centers, axis=0, weights=areas)
        if kind != "double_angle":
            y, z = (centers - (center_x, center_z)).T
            iy = np.sum(areas * (heights**2 / 12 + z**2))
            iz = np.sum(areas * (widths**2 / 12 + y**2))
            product = np.sum(areas * y * z)
            if not (isclose(iy, iz, rel_tol=1e-12) and abs(product) <= abs(iy) * 1e-12):
                _, axes = np.linalg.eigh(((iy, -product), (-product, iz)))
                major = axes[:, 1]
                if major[np.argmax(np.abs(major))] < 0:
                    major = -major
                basis = np.column_stack((major, (-major[1], major[0])))
    scale = 180 / max(width, height)
    loops = []
    for polygon in profile_path(profile).toSubpathPolygons(QTransform.fromScale(scale, scale)):
        points = np.array([(point.x(), point.y()) for point in polygon])
        if np.array_equal(points[0], points[-1]):
            points = points[:-1]
        signed_area = np.sum(points[:, 0] * np.roll(points[:, 1], -1)
                             - points[:, 1] * np.roll(points[:, 0], -1))
        inner = bool(loops) and kind in ("box", "round")
        # The viewport swaps global y/z, so its mesh winding is reversed.
        if (signed_area > 0) != inner:
            points = points[::-1]
        loops.append((points / scale - (center_x, center_z)) @ basis * metres_per_unit)
    return tuple(loops)
