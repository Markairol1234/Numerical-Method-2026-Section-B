"""Vector drawing sheets for an explicit academic model snapshot."""
from dataclasses import dataclass, field
from datetime import date
from hashlib import sha256
from math import sqrt
from pathlib import Path
from shutil import copyfileobj
from tempfile import TemporaryFile

from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.collections import LineCollection
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from drawing_annotations import (
    SUPPORT_COLOR, cut_at_station, drawing_dimensions, label_drawing_members, representative_station, support_glyph,
)
from project_workspace import check_export_destination, project_settings
from engineering_units import METRIC, display_unit, display_value

VIEWS = {
    "elevation": ("S-01", "Longitudinal elevation", "Global X–Y"),
    "plan": ("S-02", "Structural plan", "Global X–Z"),
    "transverse": ("S-03", "Transverse projection", "Global Z–Y · full model projection"),
    "isometric": ("S-04", "Isometric framing", "Global X, Y and Z · equal-axis axonometric"),
    "section": ("S-05", "Representative analytical section", "Global Z–Y · station plane"),
}
PALETTE = ("#203f54", "#715241", "#276564", "#784964", "#565c29", "#525b79")


@dataclass(frozen=True)
class DrawingModel:
    project: str
    revision: str
    nodes: dict
    members: tuple
    supports: dict
    groups: dict
    context: tuple = ()
    section_ids: dict = field(default_factory=dict)
    analysis_revision: str = ""
    source: str = ""

    @property
    def publication_key(self):
        return self.source, self.project, self.revision, self.analysis_revision

    @property
    def geometry_key(self):
        return sha256(repr((sorted(self.nodes.items()), sorted(self.members))).encode()).hexdigest()


@dataclass(frozen=True)
class DrawingOptions:
    members: bool = True
    supports: bool = True
    nodes: bool = False
    context: bool = False
    dimensions: bool = True
    axes: bool = True
    group: str = ""
    selected: object = None
    group_labels: bool = False
    author: str = ""
    unit_system: str = METRIC


def drawing_project_title(directory):
    directory = Path(directory).resolve()
    title = project_settings(directory)["name"]
    reference = Path(__file__).resolve().parent / "model_data"
    if directory == reference and not (directory / "project.json").exists():
        return "Forth Bridge"
    return title


def current_drawing_model(window):
    import bridge_core as core
    core.require_current_database()
    provenance = window._result_provenance()
    analysis = provenance["analysis_revision"] if window._analysis_state() == "current" else ""
    return DrawingModel(drawing_project_title(core.DATA_DIR), provenance["model_revision"],
                        dict(core.NODES), tuple(core.MEMBERS), dict(core.SUPPORTS),
                        dict(core.MEMBER_GROUPS), tuple(core.VISUAL_CONTEXT),
                        {member: core.member_section_id(member) for member, _, _ in core.MEMBERS},
                        analysis, str(core.DATA_DIR))


def project_point(view, point):
    x, y, z = point
    if view == "elevation":
        return x, y
    if view == "plan":
        return x, z
    if view in {"transverse", "section"}:
        return z, y
    if view == "isometric":
        return (x - z) / sqrt(2), (2*y - x - z) / sqrt(6)
    raise ValueError(f"Unknown drawing view {view!r}")


def extent(nodes):
    if not nodes:
        raise ValueError("Open a model with nodes before drawing.")
    return tuple((min(values), max(values)) for values in zip(*nodes.values(), strict=True))


GEO001_KEY = "fab0d26cb9ec0bd54675a54caf17f226855ea0e4cd63887be54e4d5c0eaecf14"
GEO001_NOTICE = (
    "GEO-001 remains open. At global X = 0 m the academic database has no direct member records "
    "for N426–N511 or N644–N729. At X = 1,457.2 m those connections are represented by M1434 "
    "and M1868. The earliest Git model and protected Phase 0 backup show the same asymmetry. "
    "OpenGL and Matplotlib each accounted for all 2,008 analytical members. Instructor clarification "
    "is pending on whether the original academic geometry was intentional."
)


def drawing_figure(model, view, options=DrawingOptions()):
    unit = display_unit("m", options.unit_system)
    factor = display_value(1.0, "m", options.unit_system)
    number, name, orientation = VIEWS[view]
    bounds = extent(model.nodes)
    members = model.members
    support_nodes = tuple(model.supports)
    crossings = {}
    station = None
    if view == "section":
        station = representative_station(model)
        members, crossings = cut_at_station(model, station)
        support_nodes = tuple(n for n in support_nodes if model.nodes[n][0] == station)
    points = {node: project_point(view, xyz) for node, xyz in model.nodes.items()
              if station is None or xyz[0] == station}
    fig = Figure(figsize=(16.54, 11.69), facecolor="white")
    fig.text(.05, .923, model.project, weight="bold", color="#203f54", fontsize=20)
    fig.text(.05, .88, f"{number}   {name}", fontsize=14)
    fig.text(.95, .885, orientation, ha="right", fontsize=10)
    if station is not None:
        fig.text(.05, .842, f"Section A–A   ·   X = {station*factor:,.3f} {unit}", fontsize=11, color="#203f54")
    elif view in {"elevation", "plan"}:
        fig.text(.05, .842, f"Section A–A at global X = {representative_station(model)*factor:,.3f} {unit} · see S-05",
                 fontsize=10, color="#203f54")
    fig.add_artist(Rectangle((.035, .06), .93, .91, transform=fig.transFigure,
                             fill=False, linewidth=.65, edgecolor="#203f54"))
    ax = fig.add_axes((.09, .373, .59, .409) if view == "section" else (.105, .385, .81, .399))
    ax.set_aspect("equal", adjustable="box")
    groups = {key: PALETTE[i % len(PALETTE)] for i, key in enumerate(sorted(set(model.groups.values())))}
    handles = []
    used_groups = set()
    visible = {}
    support_artists = []
    if view != "section" and options.context and model.context:
        context = LineCollection([[project_point(view, p) for p in line] for line in model.context],
                                 colors="#a7aeb1", linewidths=.5, linestyles="dashed")
        context.set_gid("visual-context")
        ax.add_collection(context)
        handles.append(Line2D([], [], color="#a7aeb1", ls="--", label="Visual context"))
    if options.members:
        for member, i, j in members:
            group = model.groups[member]
            if options.group and group != options.group:
                continue
            used_groups.add(group)
            start, end = points[i], points[j]
            line, = ax.plot(*zip(start, end), color=groups[group], lw=.56, solid_capstyle="round")
            line.set_gid(member)
            if options.group_labels or station is not None or member == options.selected:
                visible[member] = (group, start, end)
            if member == options.selected:
                line.set_linewidth(1.6)
        if station is not None:
            cut_points = [point for member, point in crossings.items()
                          if not options.group or model.groups[member] == options.group]
            if cut_points:
                ax.scatter(*zip(*cut_points), s=10, facecolors="white", edgecolors="#203f54", zorder=4,
                           linewidths=.7, gid="section-centerline-intersections")
                handles.append(Line2D([], [], marker="o", mfc="white", color="#203f54", ls="",
                                      label="Crossing centerline"))
            if options.selected in crossings:
                group = model.groups[options.selected]
                if not options.group or group == options.group:
                    cut = crossings[options.selected]
                    visible[options.selected] = (group, cut, cut)
                    ax.scatter(*cut, s=24, facecolors="white", edgecolors="#172f41", zorder=6)
    if options.nodes and points:
        ax.scatter(*zip(*points.values()), s=3, color="#334655", zorder=4)
    if isinstance(options.selected, int) and options.selected in points:
        point = points[options.selected]
        ax.scatter(*point, s=15, color="#334655", zorder=5)
        ax.annotate(f"N{options.selected}", point, xytext=(4, 5), textcoords="offset points", fontsize=8)
    if options.supports and support_nodes:
        symbols = {}
        for node in support_nodes:
            label, glyph = support_glyph(model.supports[node], view)
            art, = ax.plot(*points[node], marker=glyph, color=SUPPORT_COLOR, markerfacecolor="none",
                           markeredgewidth=1, markersize=8 if isinstance(glyph, str) else 12,
                           linestyle="None", zorder=5, clip_on=False)
            art.set_gid(f"support-N{node}")
            support_artists.append(art)
            symbols.setdefault(label, art)
        for label, art in symbols.items():
            handles.append(Line2D([], [], marker=art.get_marker(), color=SUPPORT_COLOR,
                                  markerfacecolor="none", markersize=8, ls="", label=label))
    handles.extend(Line2D([], [], color=groups[group], label=group.replace("_", " ").title())
                   for group in sorted(used_groups))
    if handles:
        fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(.5, .164), ncol=5, fontsize=8)
    points_list = [*points.values(), *crossings.values()]
    if view != "section" and options.context:
        points_list.extend(project_point(view, p) for line in model.context for p in line)
    if not points_list:
        fig.text(.09, .66, "No analytical centerline intersects this station.", fontsize=12)
        ax.set_axis_off()
        return fig
    u, v = zip(*points_list)
    span = max(max(u)-min(u), max(v)-min(v), 1.0)
    ax.set_xlim(min(u)-span*.055, max(u)+span*.055)
    ax.set_ylim(min(v)-span*.055, max(v)+span*.055)
    if options.axes and view != "isometric":
        ax.set_xlabel({"elevation":"X", "plan":"X", "transverse":"Z", "section":"Z"}[view] + f" ({unit})")
        ax.set_ylabel(("Z" if view == "plan" else "Y") + f" ({unit})")
        if factor != 1:
            ax.xaxis.set_major_formatter(lambda value, _: f"{value*factor:.6g}")
            ax.yaxis.set_major_formatter(lambda value, _: f"{value*factor:.6g}")
        ax.grid(True, color="#dde3e6", linewidth=.45)
    else:
        ax.set_axis_off()
    if options.dimensions:
        dims = "    ·    ".join(f"{axis} {(hi-lo)*factor:,.3f} {unit} [{lo*factor:,.3f}, {hi*factor:,.3f}]"
                               for axis, (lo, hi) in zip("XYZ", bounds, strict=True))
        fig.text(.055, .145, "Modeled bounding dimensions   " + dims, fontsize=9)
        if view in {"elevation", "plan", "section"}:
            station_refs = []
            dim_low, dim_high = min(u), max(u)
            if view in {"elevation", "plan"}:
                dim_low, dim_high = bounds[0]
                axes_stations = sorted({model.nodes[n][0] for n in model.supports})
                if len(axes_stations) <= 12:
                    station_refs = [(x, str(i)) for i, x in enumerate(axes_stations, 1)]
                cut = representative_station(model)
                for i, (x, label) in enumerate(station_refs):
                    if x == cut:
                        station_refs[i] = (x, f"{label}/A")
                        break
                else:
                    if not any(abs(x-cut) < (dim_high-dim_low)*.025 for x, _ in station_refs):
                        station_refs.append((cut, "A"))
            if dim_high > dim_low:
                drawing_dimensions(ax, dim_low, dim_high, station_refs,
                                   key="Transverse span" if view == "section" else "Overall X",
                                   factor=factor, unit=unit)
        if view in {"elevation", "section"}:
            fig.text(.05, .812, f"Analytical levels Y min {min(v)*factor:g} {unit} · max {max(v)*factor:g} {unit}", fontsize=8)
        if options.supports and view in {"elevation", "plan"}:
            stations = sorted({model.nodes[n][0] for n in model.supports})
            if stations:
                fig.text(.055, .126, f"Support X stations ({unit})   " + "   ".join(f"{x*factor:g}" for x in stations[:20])
                         + ("  …" if len(stations)>20 else ""), fontsize=8)
    if model.geometry_key == GEO001_KEY:
        fig.text(.055, .105, "GEO-001 open · Terminal linework follows the recorded analytical connectivity.", fontsize=8)
    fig.text(.055, .083, f"Academic analytical model · NOT TO SCALE (fit to sheet) · dimensions in {unit} · {date.today().isoformat()}"
             + (f" · {options.author}" if options.author else ""), fontsize=8)
    provenance = f"Model revision {model.revision}   ·   Analysis {model.analysis_revision or 'unavailable or stale'}"
    fig.text(.055, .067, provenance, fontsize=7.5)
    if visible:
        references = label_drawing_members(ax, visible, options.selected, support_artists,
                                           representatives=options.group_labels, section=station is not None)
        if station is not None:
            fig.text(.72, .747, "In-plane member references", fontsize=10, weight="bold", color="#203f54")
            for i, (member, label) in enumerate(references, 1):
                section = model.section_ids.get(member, "unassigned")
                reference = member if label == member else f"{label}   {member}"
                fig.text(.72, .747-i*.026, f"{reference}   ·   {section}", fontsize=9)
            fig.text(.72, .545, "Section IDs refer to the model\nproperty schedule.", fontsize=8)
            fig.text(.72, .486, "Analytical centerlines only.\nPhysical profiles and connection\ndetails are unavailable.", fontsize=8)
    return fig


def _check_drawing_destination(path):
    check_export_destination(path)
    if path.exists() or path.is_symlink():
        raise FileExistsError(f"Drawing destination already exists: {path}")


def _publish_drawing(path, staging):
    staging.seek(0)
    with path.open("xb") as output:
        try:
            copyfileobj(staging, output)
        except OSError:
            output.close()
            path.unlink()
            raise


def export_drawing(path, figure):
    path = Path(path)
    _check_drawing_destination(path)
    kind = path.suffix.lower().removeprefix(".")
    if kind not in {"svg", "pdf"}:
        raise ValueError("Choose an SVG or PDF drawing destination.")
    with TemporaryFile() as staging:
        figure.savefig(staging, format=kind)
        _publish_drawing(path, staging)


def export_drawing_set(path, model, *, author="", group_labels=False, selected=None, unit_system=METRIC):
    """Publish a complete vector PDF without replacing an occupied destination."""
    path = Path(path)
    _check_drawing_destination(path)
    if path.suffix.lower() != ".pdf":
        raise ValueError("Choose a PDF drawing-set destination.")
    with TemporaryFile() as staging:
        with PdfPages(staging, metadata={"Title": f"{model.project} · structural drawing set"}) as pdf:
            options = DrawingOptions(author=author, group_labels=group_labels, selected=selected, unit_system=unit_system)
            for view in VIEWS:
                pdf.savefig(drawing_figure(model, view, options))
        _publish_drawing(path, staging)
