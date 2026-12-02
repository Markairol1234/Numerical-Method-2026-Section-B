"""Comprehensive PDF export using the active application's result and model interfaces."""
from collections import Counter
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from textwrap import wrap

import numpy as np
from matplotlib import rc_context, rcParams
from matplotlib.collections import LineCollection
from matplotlib.figure import Figure
from matplotlib.image import imread
from matplotlib.patches import Rectangle
from matplotlib.table import Table

import bridge_core as core
from academic_identity import academic_identity, credit_lines, is_reference_project, pdf_identity
from detail_exports import COMPONENT_UNITS, LABELS, envelope_rows, member_pdf, plot_results, quantity_pdf, write_pdf
from engineering_units import METRIC, display_header, display_rows, display_unit, display_value
from load_audit import case_resultants, write_project_load_exports
from member_reporting import member_detail, member_envelope, takeoff
from project_workspace import check_export_destination, project_settings
from result_spreadsheet import COLUMNS, NODAL, SUPPORT, result_rows
from solver_diagnostics import EQUILIBRIUM_ATOL, EQUILIBRIUM_RTOL
from strux_brand import BONE, CAFE_NOIR, HORIZONTAL_LOGO, KOMBU_GREEN, LIGHT_LINEN, MUTED_TAN, OLIVE, UI_FONT, WARM_CREAM
from structural_drawings import GEO001_KEY, GEO001_NOTICE, VIEWS, current_drawing_model, drawing_figure, extent, project_point

COMPANIONS = ("load_resultants.csv", "applied_loads.csv", "combination_execution.csv")
SECTIONS = ("Model and properties", "Loads and combinations", "Analysis results",
            "Governing force envelopes", "Validation and benchmarks", "Academic assessment",
            "Selected members", "Material Take-Off", "Structural drawings", "Result diagrams")
SCOPES = ("Current executed scenario", "Basic cases", "LRFD", "ASD", "Thermal", "User-defined",
          "All executed combinations", "All executed scenarios")


@dataclass(frozen=True)
class ReportOptions:
    sections: tuple = SECTIONS
    scope: str = SCOPES[0]
    drawings: tuple = tuple(VIEWS)
    author: str = ""
    drawing_labels: bool = False
    drawing_selected: object = None


def scenario_scope(scenarios, active, scope, thermal_cases=()):
    if scope == SCOPES[0]:
        return (active,) if active in scenarios else ()
    if scope == "Basic cases":
        return tuple(key for key in scenarios if key[0] == "case")
    if scope in ("LRFD", "ASD"):
        return tuple(key for key, entry in scenarios.items() if key[0] == "combination" and entry[1] == scope)
    if scope == "Thermal":
        thermal = set(thermal_cases)
        return tuple(key for key, entry in scenarios.items() if thermal.intersection(entry[2]))
    if scope == "User-defined":
        return tuple(key for key, entry in scenarios.items() if entry[1] in ("User", "Manual"))
    if scope == "All executed combinations":
        return tuple(key for key in scenarios if key[0] == "combination")
    if scope == "All executed scenarios":
        return tuple(scenarios)
    raise ValueError(f"Unknown report scope {scope!r}")


def check_destinations(path):
    path = Path(path)
    if path.suffix.lower() != ".pdf":
        raise ValueError("Choose a PDF destination.")
    for target in (path, *(path.parent / name for name in COMPANIONS)):
        check_export_destination(target)
        if target.exists():
            raise FileExistsError(f"{target.name} already exists. Choose a fresh report folder.")
    if not path.parent.is_dir():
        raise ValueError("Choose an existing export folder.")
    return path


class Pages:
    """Number pages across core and reused vector appendices."""
    def __init__(self, pdf, project):
        self.pdf, self.project = pdf, project
        self.number = 0
        self.logo = imread(HORIZONTAL_LOGO)

    @staticmethod
    def band(figure, bounds, color):
        x, y, width, height = bounds
        figure.add_artist(Rectangle((x, y), width, height, transform=figure.transFigure,
                                    facecolor=color, edgecolor="none", zorder=-2))

    def place_logo(self, figure, bounds):
        logo = figure.add_axes(bounds)
        logo.imshow(self.logo)
        logo.set_axis_off()

    def savefig(self, figure, *, plate=False):
        self.number += 1
        if plate:
            figure.text(.045, .022, "Academic calculation report · " + self.project,
                        fontsize=7, color="#52616a")
            figure.text(.95, .022, f"{self.number:02d}", ha="right", fontsize=8, color="#52616a")
            self.pdf.savefig(figure)
            return
        figure.set_facecolor(WARM_CREAM)
        for table in figure.findobj(Table):
            for (row, _), cell in table.get_celld().items():
                cell.set_edgecolor(MUTED_TAN)
                cell.set_linewidth(.38)
                cell.set_facecolor(KOMBU_GREEN if not row else LIGHT_LINEN if row % 2 else WARM_CREAM)
                cell.get_text().set_color(BONE if not row else KOMBU_GREEN)
                if row == 0:
                    cell.get_text().set_fontweight("bold")
        self.band(figure, (0, 0, 1, .037), KOMBU_GREEN)
        self.place_logo(figure, (.045, .008, .085, .023))
        figure.text(.145, .0185, "Academic calculation report · " + self.project,
                    va="center", fontsize=7, color=BONE)
        figure.text(.95, .0185, f"{self.number:02d}", va="center", ha="right", fontsize=8, color=BONE)
        self.pdf.savefig(figure)

    def sheet(self, title, subtitle="", *, cover=False):
        figure = Figure(figsize=(11.69, 8.27), facecolor=WARM_CREAM)
        if cover:
            self.band(figure, (0, .859, 1, .141), KOMBU_GREEN)
            self.band(figure, (0, .853, 1, .006), OLIVE)
            self.place_logo(figure, (.795, .891, .15, .072))
            figure.text(.055, .961, "STRUX  /  3D STRUCTURAL ANALYSIS", fontsize=10, color=BONE)
            figure.text(.055, .902, title, fontsize=27, fontweight="bold", color=BONE)
        else:
            self.band(figure, (.055, .863, .89, .002), MUTED_TAN)
            figure.text(.055, .925, title, fontsize=19, fontweight="bold", color=KOMBU_GREEN)
            figure.text(.055, .887, subtitle, fontsize=9, color=CAFE_NOIR)
        return figure

    def prose(self, title, paragraphs, subtitle="", *, cover=False):
        lines = [line for p in paragraphs for line in (*wrap(str(p), 118), "")]
        for offset in range(0, max(1, len(lines)), 27):
            figure = self.sheet(title, subtitle, cover=cover and offset == 0)
            for i, line in enumerate(lines[offset:offset+27]):
                figure.text(.055, .824 - .027*i, line, fontsize=10, color=KOMBU_GREEN)
            self.savefig(figure)

    def table(self, title, headers, rows, subtitle=""):
        rows = list(rows)
        if not rows:
            self.prose(title, ["No records in this scope."], subtitle)
            return
        for offset in range(0, len(rows), 20):
            figure = self.sheet(title, subtitle)
            entries = [[str(value) for value in row] for row in rows[offset:offset+20]]
            axes = figure.add_axes((.055, .08, .89, .76))
            axes.set_axis_off()
            feature = axes.table(cellText=entries, colLabels=headers, cellLoc="left", colLoc="left",
                                 bbox=(0, 1-.041*(len(entries)+1), 1, .041*(len(entries)+1)))
            feature.set_fontsize(9)
            self.savefig(figure)


def fmt(value):
    return "Unavailable" if value is None else f"{value:.7g}" if isinstance(value, (float, np.floating)) else str(value)


def model_pages(pages, drawing, system=METRIC):
    bounds = extent(drawing.nodes)
    unit = display_unit("m", system)
    dimensions = " · ".join(f"{axis} [{display_value(lo, 'm', system):g}, "
                            f"{display_value(hi, 'm', system):g}] {unit}, "
                            f"extent {display_value(hi-lo, 'm', system):g} {unit}"
                            for axis, (lo, hi) in zip("XYZ", bounds, strict=True))
    pages.prose("Structural model", [
        dimensions, "Global X is longitudinal, Y is vertical and Z is transverse. Local x runs from node I to J.",
        "The academic model uses 3D frame members with three translations and three rotations per node. "
        "Analytical incidence comes from the member table. Visual context is a separate overlay.",
        "Boundary restraint flags follow the support table. Member end releases and physical connection offsets "
        "are outside the supported project schema.",
        f"Deck datum (median of deck-chord/floor-beam node elevations) "
        f"{display_value(core.ROOF_ELEVATION, 'm', system):g} {unit}."
        if core.DECK_NODE_IDS else "Deck datum unavailable.",
        "Member groups: " + " · ".join(f"{key} {n}" for key, n in sorted(Counter(drawing.groups.values()).items())),
    ])
    unit_table(pages, system, "Material properties",
                ("ID", "Designation", "E (MPa)", "G (MPa)", "ν", "Fy (MPa)", "Fu (MPa)", "Unit weight (kN/m³)", "α (µ/°C)"),
                [(key, m.get("type"), *(m.get(field) for field in
                    ("E_MPa", "G_MPa", "Nu", "Fy_MPa", "Fu_MPa", "density_kNm3", "therm_1e-6_C")))
                 for key, m in core.MATERIALS.items()])
    unit_table(pages, system, "Section properties",
               ("Section", "A (m²)", "Iy (m⁴)", "Iz (m⁴)", "Catalog J (m⁴)", "Effective J (m⁴)", "Basis"),
               [(key, *(s[k] for k in ("A", "Iy", "Iz", "J")),
                 core.resolve_torsion(key).effective_m4, s["torsion_basis"]) for key, s in core.SECTIONS.items()])
    pages.prose("Property sources and assumptions", [
        "Legacy polar basis uses Iy + Iz for effective analytical torsion. Catalog J is reported separately. "
        "Physical section dimensions and section moduli are unavailable when absent from the catalog.",
        *(f"{key} · {item.get('type', '')} · {item.get('verification_status', 'Unavailable')} · "
          f"{item.get('source', 'Source unavailable')} · {item.get('notes', '')}"
          for catalog in (core.MATERIALS, core.SECTIONS) for key, item in catalog.items()),
    ])
    unit_table(pages, system, "Support restraints",
                ("Node", "X (m)", "Y (m)", "Z (m)", "Restrained global DOFs", "Status"),
                [(f"N{node}", *drawing.nodes[node],
                  " ".join(dof for dof, flag in zip(("UX","UY","UZ","RX","RY","RZ"), flags) if flag),
                  core.SUPPORT_STATUS[node][0]) for node, flags in drawing.supports.items()])


AXES = ("Fx_kN", "Fy_kN", "Fz_kN", "Mx_kNm", "My_kNm", "Mz_kNm")
ACTION_HEADERS = ("Fx (kN)", "Fy (kN)", "Fz (kN)", "Mx (kN·m)", "My (kN·m)", "Mz (kN·m)")


def unit_table(pages, system, title, headers, rows, *notes):
    headers, rows = display_rows(headers, rows, system)
    pages.table(title, headers, [tuple(map(fmt, row)) for row in rows], *notes)


def loading_pages(pages, model, scenarios, resultants, parameters, system=METRIC):
    parameter_units = {"deck_dead_kNm": "kN/m", "railway_live_kNm": "kN/m",
                       "point_total_kN": "kN", "temperature_change_C": "Δ°C"}
    parameter_labels = {"deck_dead_kNm": "Deck dead load", "railway_live_kNm": "Railway live load",
                        "point_total_kN": "Total point load", "temperature_change_C": "Temperature change"}
    displayed_parameters = []
    for key, value in parameters.items():
        unit = parameter_units.get(key)
        if unit:
            displayed_parameters.append(f"{parameter_labels[key]} = {display_value(value, unit, system):g} "
                                        f"{display_unit(unit, system)}")
        else:
            displayed_parameters.append(f"{key} = {value:g}")
    pages.prose("Load basis", [
        "Mechanical resultants are in global axes about the model origin. Temperature is an imposed strain. "
        "Applied load records and signed combination factors are available in the companion CSVs.",
        "Wind, equivalent static seismic and thermal inputs are academic assumptions. Verify parameters and "
        "applicable references before any engineering use. Wind, seismic and combination code items remain unverified "
        "pending an instructor-approved NSCP 2015 copy and confirmation of bridge applicability. "
        "Dynamic, moving-load and nonlinear methods are outside this report.",
        "Active load parameters: " + " · ".join(displayed_parameters),
        *(f"C{case.id} · {case.name} · {case.category}. {case.description}" for case in model.load_cases),
    ])
    unit_table(pages, system, "Basic-case mechanical resultants", ("Case", *ACTION_HEADERS),
               [(f"C{key}", *(row["physical_"+axis] for axis in AXES)) for key, row in resultants.items()])
    pages.table("Configured combinations", ("ID", "Name", "Method", "Signed factors", "Status"),
                [(combo.id, combo.name, combo.design_method,
                  ", ".join(f"C{k}×{v:+g}" for k,v in combo.factors.items()),
                  "Executed" if ("combination", combo.id) in scenarios else "Unavailable")
                 for combo in model.defined_combinations], "Factor applicability remains provisional.")


def reaction_pages(pages, window, identities, resultants, system=METRIC):
    nodal = []
    residuals = []
    reactions_rows = []
    resultants_rows = []
    for key in identities:
        values, reactions, factors, _ = window._selected_analysis_data(key)
        selected = f"{key[0]} {key[1]}"
        supports = list(result_rows(SUPPORT, window, values, reactions, factors))
        reactions_rows.extend((selected, *row) for row in supports)
        nodes = list(result_rows(NODAL, window, values, reactions, factors))
        for col, component in enumerate(COLUMNS[NODAL][1:], 1):
            for bound, choose in (("min", min), ("max", max)):
                row = choose(nodes, key=lambda record: record[col])
                unit = component.rsplit(" (", 1)[1][:-1]
                nodal.append((selected, display_header(component, system), bound, row[0],
                              fmt(display_value(row[col], unit, system))))
        eq = (window.results_by_case[key[1]].equilibrium if key[0] == "case"
              else window.model.combination_equilibrium[key[1]])
        residuals.append((selected, eq.force_norm, eq.moment_norm, eq.joint_force_max,
                          eq.joint_moment_max, eq.status))
        origin = np.asarray(eq.reference)
        applied = sum((factor * np.asarray([resultants[k]["equivalent_"+axis] for axis in AXES])
                       for k, factor in factors.items()), start=np.zeros(6))
        applied[3:] -= np.cross(origin, applied[:3])
        support_vector = np.zeros(6)
        for row in supports:
            position = np.asarray(core.NODES[int(row[0][1:])])
            support_vector[:3] += row[1:4]
            support_vector[3:] += row[4:7] + np.cross(position-origin, row[1:4])
        resultants_rows.extend((selected, name, *vector) for name, vector in (
            ("Applied equivalent", applied), ("Support reactions", support_vector),
            ("Solver residual", (*eq.force_residual, *eq.moment_residual))))
    unit_table(pages, system, "Equilibrium diagnostics",
                ("Scenario","Force (kN)","Moment (kN·m)","Joint F (kN)","Joint M (kN·m)","Check"),
                residuals, f"Global resultant and joint norms · solver SI tolerance "
                f"{EQUILIBRIUM_ATOL:g} + {EQUILIBRIUM_RTOL:g} × scale")
    unit_table(pages, system, "Equilibrium resultants", ("Scenario", "Action", *ACTION_HEADERS),
                resultants_rows, "Global axes and solver reference point (model origin for this workflow)")
    # For multi-scenario reports keep the complete support table for the primary scenario.
    if identities:
        primary = f"{identities[0][0]} {identities[0][1]}"
        unit_table(pages, system, "Support reactions", ("Scenario","Node",*COLUMNS[SUPPORT][1:]),
                    [row for row in reactions_rows if row[0] == primary],
                    "Primary executed scenario · use Results CSV for other complete reaction tables.")
    pages.table("Signed nodal displacement extrema", ("Scenario","Component","Bound","Node","Value"), nodal)


def overview_result_figure(window, drawing, identity, system=METRIC):
    values, reactions, factors, name = window._selected_analysis_data(identity)
    displacements = {int(row[0][1:]): np.asarray(row[1:4])
                     for row in result_rows(NODAL, window, values, reactions, factors)}
    bounds = extent(drawing.nodes)
    length = max(hi-lo for lo, hi in bounds) or 1.0
    maximum = max((np.linalg.norm(d) for d in displacements.values()), default=0.0)
    scale = min(200., .035 * length / maximum) if maximum else 1.
    figure = Figure(figsize=(11.69, 8.27))
    figure.suptitle(f"Structural response · {identity[0]} {identity[1]} · {name}", y=.93, fontsize=16)
    shape, support = figure.subplots(2, 1)
    unit = display_unit("m", system)
    factor = display_value(1.0, "m", system)

    def project(point):
        return np.asarray(project_point("elevation", point)) * factor

    for axes in (shape, support):
        original = LineCollection([[project(drawing.nodes[n]) for n in (i,j)]
                                   for _,i,j in drawing.members], colors=MUTED_TAN, linewidths=.55)
        axes.add_collection(original)
        axes.autoscale()
        axes.set_aspect("equal", adjustable="box")
        axes.set_xlabel(f"Global X ({unit})")
        axes.set_ylabel(f"Global Y ({unit})")
    displaced = {n: project(xyz + scale * displacements[n])
                 for n,xyz in drawing.nodes.items()}
    shape.add_collection(LineCollection([[displaced[i], displaced[j]] for _,i,j in drawing.members],
                                        colors=KOMBU_GREEN, linewidths=.8))
    shape.autoscale()
    shape.set_title(f"Nodal displacement shape · green lines, visual scale ×{scale:.4g}", fontsize=10)
    reaction_max = max((np.linalg.norm(f[:2]) for f in reactions.values()), default=0.)
    if reaction_max:
        for node, force in reactions.items():
            start = project(drawing.nodes[node])
            offset = np.asarray(force[:2]) * (.06 * length * factor / reaction_max)
            support.annotate("", xy=np.asarray(start)+offset, xytext=start,
                             arrowprops={"arrowstyle":"->", "color":CAFE_NOIR, "lw":1.2})
        support.set_ylim(support.get_ylim()[0]-.065*length*factor, support.get_ylim()[1]+.065*length*factor)
    support.set_title(f"Global X–Y support forces · relative arrows · largest projected force "
                      f"{display_value(reaction_max, 'kN', system):.6g} {display_unit('kN', system)}",
                      fontsize=10)
    figure.subplots_adjust(left=.10, right=.92, top=.85, bottom=.09, hspace=.5)
    return figure


def governing_rows(records, system=METRIC):
    rows = []
    for component, label in LABELS.items():
        if component.endswith("_mm"):
            continue
        candidates = [(member, values[component]) for member, values in records.items() if component in values]
        if not candidates:
            continue
        for bound, choose, measure in (("min", min, lambda v:v), ("max", max, lambda v:v),
                                       ("absolute", max, abs)):
            member, extremes = choose(candidates, key=lambda item: measure(item[1][bound]["value"]))
            row = extremes[bound]
            key = row["scenario"]
            rows.append((display_header(label, system), bound,
                         fmt(display_value(row["value"], COMPONENT_UNITS[component], system)),
                         member, fmt(display_value(row["station_m"], "m", system)),
                         row["side"] or "—", f"{key[0]} {key[1]}"))
    return rows


def report_identities(window, model, options):
    scenarios = window._result_scenarios() if window._analysis_state() == "current" else {}
    case, combo = window._current()
    active = ("case", case.id) if case else ("combination", combo.id)
    identities = scenario_scope(scenarios, active, options.scope,
                                [case.id for case in model.load_cases if case.temperature_loads])
    if options.scope == "User-defined":
        manual = {case.id for case in model.load_cases if case.category == "Manual"}
        identities = tuple(key for key in scenarios if key in identities or (key[0] == "case" and key[1] in manual))
    return identities


def write_comprehensive_report(window, path, options, *, envelope_results=None):
    """Write the configured report without solving a replacement analysis."""
    from detail_dialogs import included_report_members
    from steel_assessment import REQUIRED, audit_members

    path = check_destinations(path)
    system = getattr(window, "unit_system", METRIC)
    station_unit = display_unit("m", system)
    force_unit = display_unit("kN", system)
    axial_label = display_header(LABELS["axial_kN"], system)
    drawing = current_drawing_model(window)
    settings = project_settings(core.DATA_DIR)
    provenance = window._result_provenance()
    state = window._analysis_state()
    scenarios = window._result_scenarios() if state == "current" else {}
    parameters = window._current_load_params()
    model = window.model if state == "current" else core.run_rev3_workflow(
        False, load_configuration=window._load_configuration, **parameters)[0]
    identities = report_identities(window, model, options)
    selected_members = included_report_members(core.DATA_DIR, drawing.groups)
    executed = {key[1] for key in scenarios if key[0] == "combination"}
    resultants = {case.id: case_resultants(model, case) for case in model.load_cases}
    quantity = takeoff(window) if "Material Take-Off" in options.sections else None
    reductions = envelope_results
    if reductions is None and "Governing force envelopes" in options.sections and identities:
        reductions = window._recover_envelope_scope(identities)

    governors = governing_rows(reductions["Member"], system) if reductions else []

    identity = academic_identity() if is_reference_project(core.DATA_DIR) else None
    credits = list(credit_lines(identity)) if identity else []
    author = [f"Prepared by {options.author}"] if options.author else []

    def render(pdf):
        metadata = pdf_identity(identity, f"{identity['title']} | Structural calculation report") if identity else {
            "Title": f"{drawing.project} | Structural calculation report"
        }
        if options.author:
            metadata["Author"] = options.author
        pdf.infodict().update(metadata)
        pages = Pages(pdf, drawing.project)
        pages.prose("Structural calculation report", [
            drawing.project, f"{identity['title'] if identity else 'Structural calculation'} · academic project · {date.today().isoformat()}",
            *(credits + author or ["Academic analytical model"]),
            f"Project path {provenance['project']}", f"Model revision {drawing.revision}",
            f"Analysis revision {provenance['analysis_revision']}" if state == "current" else f"Analysis {state}",
            f"Result scope {options.scope} · {len(identities)} executed scenarios included",
            f"Selected result presentation units: {system}. Follow the units shown on each table and drawing. "
            "Academic analytical evidence is provisional.",
            "Section index · " + " / ".join(f"{i+1}. {section}" for i, section in enumerate(options.sections)),
        ], cover=True)
        pages.prose("Executive summary", [
            f"{len(drawing.nodes):,} nodes · {len(drawing.members):,} members · {len(drawing.supports)} supports · "
            f"{len(core.MATERIALS)} materials · {len(core.SECTIONS)} section definitions",
            f"{len(model.load_cases)} defined cases · {len(model.defined_combinations)} configured combinations · "
            f"{len(executed)} executed combinations · analysis {state}",
            f"Solver validation {sum(bool(row.get('ok')) for row in window._benchmark_rows)}/{len(window._benchmark_rows)} "
            "independent benchmark summaries passed in the application session." if window._benchmark_rows
            else "Application benchmark summary unavailable in this session.",
            *([f"Analytical member weight {display_value(quantity['total']['weight_kN'], 'kN', system):,.3f} "
               f"{force_unit} · status {quantity['total']['status']}."]
              if quantity and quantity["total"]["weight_kN"] is not None else []),
            *([f"Absolute axial governor {row[2]} {force_unit} at {row[3]}, station {row[4]} {station_unit}, {row[-1]}."
               for row in governors if row[0] == axial_label and row[1] == "absolute"]),
            "GEO-001 is an open geometry clarification for the accepted academic snapshot."
            if drawing.geometry_key == GEO001_KEY else "Model geometry and drawings reflect the active project revision.",
        ])
        pages.prose("Method, limitations and references", [
            "Two-node Euler–Bernoulli frame elements have six DOFs at each node. The transformation maps "
            "global element displacements to local values, so Ke = Teᵀ ke Te. Direct stiffness assembly "
            "sums element contributions into shared global equations. F includes nodal and equivalent "
            "element loads, including thermal strain where applicable.",
            "Restrained DOFs are held at zero. Optional diaphragm relations reduce dependent DOFs. "
            "The reduced CSR system is converted to CSC for reusable sparse SuperLU factorization. "
            "Recovery reconstructs displacements, support reactions, and signed local member actions.",
            "Reduced-system backward error is dimensionless. Global force and moment equilibrium retain "
            "separate units and limits. These checks support numerical verification of the idealized model.",
            "See MODEL_DATABASE.md, RESULT_ENVELOPES.md, solver_benchmarks.py and the project's verification records "
            "for model provenance, conventions and verification methods.",
            "Uncertainties include provisional geometry, material and section properties, academic loads and "
            "unsupported numerical resistance or utilization.",
            *([GEO001_NOTICE] if drawing.geometry_key == GEO001_KEY else []),
        ])
        if "Model and properties" in options.sections:
            model_pages(pages, drawing, system)
        if "Loads and combinations" in options.sections:
            loading_pages(pages, model, scenarios, resultants, parameters, system)
        if "Validation and benchmarks" in options.sections:
            pages.prose("Validation and diagnostics", [
                f"Database preflight passed for model revision {drawing.revision}. Analysis {state}.",
                *(list(getattr(model, "diagnostic_warnings", ())) or ["No solver warnings recorded."]),
                f"Scaled condition estimate {fmt(getattr(model, 'scaled_condition', None))}.",
                "The session comparisons below use the existing GUI fixture reference values and their "
                "1e-6 percent relative limit. The separate expanded independent suite uses analytical beam "
                "responses and a planar portal reference, with absolute plus relative tolerances. "
                "See the consolidated validation report for its separate current run and check counts.",
            ])
            unit_table(pages, system, "Session benchmark comparisons",
                        ("Benchmark", "Ref (m)", "Computed (m)", "Abs. error (m)", "Rel. error %", "Check"),
                        [(row["benchmark"], *(row.get(k) for k in
                          ("reference_m", "actual_m", "absolute_error_m", "relative_error_pct")),
                          "Pass" if row.get("ok") else "Unavailable" if row.get("error") else "Review")
                         for row in window._benchmark_rows])
            for row in window._benchmark_rows:
                if row.get("error"):
                    pages.prose("Benchmark diagnostic", [f"{row['benchmark']} · {row['error']}"])
        if "Analysis results" in options.sections and identities:
            pages.table("Executed report scope", ("Scenario", "Name", "Method", "Case factors"),
                        [(f"{k[0]} {k[1]}", scenarios[k][0], scenarios[k][1],
                          " ".join(f"C{i}×{v:+g}" for i,v in scenarios[k][2].items())) for k in identities], options.scope)
            reaction_pages(pages, window, identities, resultants, system)
        if reductions is not None:
            pages.table("Governing member force envelopes",
                        ("Quantity","Bound","Signed value","Member",f"Station ({station_unit})","Side","Scenario"),
                        governors, options.scope + " · component governors are independent")
        if "Result diagrams" in options.sections and identities:
            pages.savefig(overview_result_figure(window, drawing, identities[0], system))
            representative = selected_members[0] if selected_members else window._selected
            if representative not in drawing.groups:
                representative = next((row[3] for row in governors if row[0] == axial_label and row[1] == "absolute"),
                                      drawing.members[0][0] if drawing.members else None)
            if representative is not None:
                sample = member_detail(window, representative, identities[0])
                chart = Figure(figsize=(11.69, 8.27))
                plot_results(chart, sample, columns=4, callouts=True, system=system)
                chart.subplots_adjust(top=.82, bottom=.16)
                chart.suptitle(f"Representative response · {representative} · {sample['metadata']['scenario_name']}",
                               y=.945, fontsize=15)
                chart.text(.5, .045, f"Station measured in {station_unit} from node I. Dy/Dz are sampled total local translations.",
                           ha="center", fontsize=8)
                pages.savefig(chart)
        if not identities and set(options.sections).intersection((
                "Analysis results", "Governing force envelopes", "Selected members", "Result diagrams")):
            pages.prose("Result availability", [f"Analysis state {state}. Scope {options.scope} contains no compatible executed results."])
        if "Academic assessment" in options.sections:
            counts = Counter(row.input_status for row in audit_members(
                ((m, core.member_material_id(m), core.member_section_id(m)) for m,_,_ in drawing.members),
                settings.get("steel_assessment", {})))
            pages.prose("Academic steel assessment", [
                "Numerical resistance and utilization are unavailable pending verified parameters and approved references.",
                *(f"{key} · {count:,}" for key, count in counts.items()),
                *(f"{name} · required {', '.join(inputs)}" for name, inputs in REQUIRED.items()),
            ])
        if quantity:
            quantity_pdf(pages, quantity, quantity["rows"], system=system)
        if "Selected members" in options.sections:
            pages.prose("Included member details", [
                ", ".join(selected_members) if selected_members else "No members marked Add to Full Report.",
                f"Primary scenario {identities[0][0]} {identities[0][1]}." if identities else "Current results required for member diagrams.",
            ])
            if identities:
                for member in selected_members:
                    detail = member_detail(window, member, identities[0])
                    envelope = envelope_rows(member_envelope(window, member, identities, include_translations=True))
                    scope_info = {"included_scenarios": [{"type": k[0], "id":k[1]} for k in identities]}
                    member_pdf(pages, detail, envelope, options.scope, scope_metadata=scope_info, system=system)
        if "Structural drawings" in options.sections:
            from structural_drawings import DrawingOptions
            drawing_options = DrawingOptions(author=options.author, group_labels=options.drawing_labels,
                                             selected=options.drawing_selected, unit_system=system)
            for view in options.drawings:
                with rc_context(plate_style):
                    pages.savefig(drawing_figure(drawing, view, drawing_options), plate=True)

    # Generate all outputs in a temporary sibling folder, then publish fresh names.
    with TemporaryDirectory(dir=path.parent) as folder:
        staging = Path(folder)
        report_style = {"font.family": [UI_FONT, "DejaVu Sans"], "pdf.fonttype": 42,
                        "text.color": KOMBU_GREEN, "axes.labelcolor": KOMBU_GREEN,
                        "xtick.color": CAFE_NOIR, "ytick.color": CAFE_NOIR,
                        "axes.edgecolor": MUTED_TAN, "grid.color": MUTED_TAN}
        plate_style = {key: rcParams[key] for key in report_style if key != "pdf.fonttype"}
        with rc_context(report_style):
            write_pdf(staging / path.name, render)
        write_project_load_exports(staging, model, executed, system=system)
        if window._result_provenance() != provenance or window._analysis_state() != state:
            raise ValueError("Project or analysis changed during report generation. Export again.")
        check_destinations(path)
        published = []
        try:
            for name in (*COMPANIONS, path.name):
                target = path.parent / name
                with target.open("xb") as stream:
                    published.append(target)
                    stream.write((staging / name).read_bytes())
        except OSError:
            for target in published:
                target.unlink()
            raise
    return path
