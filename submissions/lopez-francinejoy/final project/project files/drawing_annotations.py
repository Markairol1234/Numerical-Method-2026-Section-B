"""Model-derived analytical section geometry and sheet annotations."""
from collections import defaultdict
from math import dist, isclose

from matplotlib.backends.backend_agg import RendererAgg
from matplotlib.font_manager import FontProperties
from matplotlib.collections import LineCollection
from matplotlib.path import Path as MarkerPath
from matplotlib.transforms import Bbox, blended_transform_factory, offset_copy

DOFS = ("UX", "UY", "UZ", "RX", "RY", "RZ")
SUPPORT_COLOR = "#8c492f"


def support_glyph(flags, view):
    """Use symbolic ground only in vertical views with a clear global restraint."""
    restrained = " ".join(dof for dof, flag in zip(DOFS, flags, strict=True) if flag)
    if view in {"elevation", "transverse", "section"}:
        if tuple(flags) == (1, 1, 1, 1, 1, 1):
            return ("Fixed (all 6 DOFs)", MarkerPath.make_compound_path(*[
                MarkerPath(points) for points in (
                    [(-.62, -.13), (.62, -.13)], [(0, 0), (0, -.13)],
                    [(-.5, -.13), (-.73, -.5)], [(-.15, -.13), (-.38, -.5)],
                    [(.2, -.13), (-.03, -.5)], [(.55, -.13), (.32, -.5)])
            ]))
        triangle = MarkerPath([(0, 0), (-.55, -.7), (.55, -.7), (0, 0)])
        if tuple(flags) == (1, 1, 1, 0, 0, 0):
            return "Pinned idealization (UX UY UZ)", triangle
        free_horizontal = (0, 1, 1, 0, 0, 0) if view == "elevation" else (1, 1, 0, 0, 0, 0)
        if tuple(flags) == free_horizontal:
            rollers = [MarkerPath([(-.57, -1.11), (.57, -1.11)])]
            for center in (-.27, .27):
                rollers.append(MarkerPath([(center, -.75), (center+.13, -.9),
                                           (center, -1.05), (center-.13, -.9), (center, -.75)]))
            return f"Roller idealization ({restrained})", MarkerPath.make_compound_path(triangle, *rollers)
    return f"Support node ({restrained or 'no restrained DOFs'})", "s"


def representative_station(model):
    """Choose the X plane with the most in-plane members, then nearest midspan."""
    scores = defaultdict(int)
    xs = [point[0] for point in model.nodes.values()]
    middle = (min(xs) + max(xs)) / 2
    for _, i, j in model.members:
        x = model.nodes[i][0]
        if x == model.nodes[j][0]:
            scores[x] += 1
    return min(scores, key=lambda x: (-scores[x], abs(x-middle), x)) if scores else middle


def cut_at_station(model, station):
    """Return actual coplanar centerlines and intersections with an X plane."""
    in_plane = []
    crossings = {}
    for member, i, j in model.members:
        x1, y1, z1 = model.nodes[i]
        x2, y2, z2 = model.nodes[j]
        if x1 == x2:
            if x1 == station:
                in_plane.append((member, i, j))
            continue
        fraction = (station - x1) / (x2 - x1)
        if 0 <= fraction <= 1:
            crossings[member] = (z1 + fraction * (z2 - z1), y1 + fraction * (y2 - y1))
    return tuple(in_plane), crossings


def drawing_dimensions(ax, low, high, stations, *, key, factor=1, unit="m"):
    """Mark named station lines and dimension the exact projected span."""
    if isclose(low, high, rel_tol=0, abs_tol=1e-12):
        return
    transform = blended_transform_factory(ax.transData, ax.transAxes)
    color = "#25495f"
    stations = {value: label for value, label in stations}
    for x, label in sorted(stations.items()):
        ax.add_collection(LineCollection([[(x, 0), (x, 1.035)]], transform=transform,
                                         clip_on=False, zorder=0, colors="#bac9cf", lw=.55, linestyles="--"),
                          autolim=False)
        ax.text(x, 1.075, label, transform=transform, ha="center", va="center", fontsize=7, color=color,
                bbox={"boxstyle": "circle,pad=.28", "facecolor": "white", "edgecolor": color, "lw": .55})
    dimension_transform = offset_copy(transform, fig=ax.figure, y=-34, units="points")
    # Use a display offset for the extension height so aspect and sheet size do not change the spacing.
    bottom = offset_copy(transform, fig=ax.figure, y=-37, units="points")
    top = offset_copy(transform, fig=ax.figure, y=-8, units="points")
    for x in (low, high):
        ax.annotate("", xy=(x, 0), xytext=(x, 0), xycoords=top, textcoords=bottom,
                    arrowprops={"arrowstyle": "-", "color": color, "lw": .65},
                    annotation_clip=False)
    ax.annotate("", xy=(high, 0), xytext=(low, 0), xycoords=dimension_transform, textcoords=dimension_transform,
                arrowprops={"arrowstyle": "<->", "color": color, "lw": .7}, annotation_clip=False)
    ax.text((low+high)/2, 0, f"{key} {(high-low)*factor:,.3f} {unit}", transform=bottom, clip_on=False,
            ha="center", va="top", fontsize=9, color=color)



def label_drawing_members(ax, visible, selected, supports, *, representatives, section=False):
    """Lay out a bounded, spatially distributed set of vector member labels."""
    ax.apply_aspect()
    figure = ax.figure
    renderer = RendererAgg(figure.bbox.width, figure.bbox.height, figure.dpi)
    point = renderer.points_to_pixels(1)
    area = ax.bbox.padded(-4 * point)
    if section:
        # The narrow cut has room for leaders in its own panel, left of the section schedule.
        panel = ax.get_position(original=True).transformed(figure.transFigure)
        area = Bbox.from_extents(panel.x0, area.y0, panel.x1, area.y1)
    occupied = [artist.get_window_extent(renderer).padded(3 * point)
                for artist in (*supports, *figure.texts, *figure.legends,
                               *ax.texts, ax.xaxis.label, ax.yaxis.label)
                if artist.get_visible()]
    anchors = []
    represented = set()
    result = []
    candidates = []
    for member, (group, start, end) in visible.items():
        a, b = ax.transData.transform([start, end])
        anchor = (a + b) / 2
        length = dist(a, b)
        if member == selected or length >= 2 * point:
            midpoint = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
            candidates.append((member, group, midpoint, anchor, length))

    def place(candidate, label, role):
        member, _, midpoint, anchor, _ = candidate
        if any(dist(anchor, mark) < 10 * point for mark in anchors):
            return False
        size = 8 if role == "selected-id" else 7
        font = FontProperties(size=size, weight="bold" if role == "selected-id" else "normal")
        width, height, _ = renderer.get_text_width_height_descent(label, font, ismath=False)
        half_w = width / 2 + 4 * point
        half_h = max(height, size * point) / 2 + 4 * point
        offsets = ((0, 16), (0, -16), (18, 12), (-18, -12), (-18, 12), (18, -12),
                   (27, 0), (-27, 0), (0, 26), (0, -26), (27, 21), (-27, -21))
        if role == "selected-id":
            offsets += ((38, 24), (-38, 24), (38, -24), (-38, -24))
        for dx, dy in offsets:
            x, y = anchor + (dx * point, dy * point)
            bounds = Bbox.from_extents(x - half_w, y - half_h, x + half_w, y + half_h)
            if (not area.contains(bounds.x0, bounds.y0) or not area.contains(bounds.x1, bounds.y1)
                    or bounds.contains(*anchor) or any(bounds.overlaps(box) for box in occupied)):
                continue
            color = "#172f41" if role == "selected-id" else "#25495f"
            annotation = ax.annotate(label, midpoint, xytext=(dx, dy), textcoords="offset points",
                                     fontproperties=font, color=color, ha="center", va="center",
                                     bbox={"facecolor": "white", "edgecolor": "#b4c6d1", "pad": 1},
                                     arrowprops={"arrowstyle": "-", "color": color, "lw": .55,
                                                 "shrinkB": 0}, zorder=8 if role == "selected-id" else 7)
            annotation.set_gid(f"{role}-{member}")
            occupied.append(bounds)
            anchors.append(anchor)
            return True
        return False

    selected_candidate = next((item for item in candidates if item[0] == selected), None)
    if selected_candidate is not None and place(selected_candidate, selected, "selected-id"):
        represented.add(selected_candidate[1])

    if representatives or section:
        remaining = [item for item in candidates if item[0] != selected and item[1] not in represented]
        limit = 6 if section else 14
        while remaining and len(result) < limit:
            def rank(item):
                member, _, _, anchor, length = item
                spread = min(dist(anchor, mark) for mark in anchors) if anchors else (
                    -dist(anchor, ((area.x0 + area.x1) / 2, (area.y0 + area.y1) / 2)))
                return -spread, -length, member

            for candidate in sorted(remaining, key=rank):
                member, group, _, _, _ = candidate
                label = str(len(result) + 1) if section and not representatives else member
                role = "section-reference" if section and not representatives else "representative-id"
                if place(candidate, label, role):
                    result.append((member, label))
                    represented.add(group)
                    break
            else:
                break
            remaining = [item for item in remaining if item[1] not in represented]
    return result
