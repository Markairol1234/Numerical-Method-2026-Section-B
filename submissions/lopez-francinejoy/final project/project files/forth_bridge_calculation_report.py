"""Automatic calculation report for the Forth Bridge linear-elastic model.

Run from this directory::

    python forth_bridge_calculation_report.py

Writes ``forth_bridge_outputs/Forth_Bridge_Calculation_Report.pdf``.
The solver and the application UI are not modified. This script only solves
the current Dead, Live, and Wind cases and writes the report.
"""

from __future__ import annotations

import os
import sys
import textwrap
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib

if "matplotlib.pyplot" not in sys.modules:
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages

from project_workspace import check_export_destination, project_settings
from bridge_core import run_rev3_workflow
from load_audit import case_resultants, write_project_load_exports
from bridge_core import (
    BRIDGE_SITE,
    BRIDGE_SITE_COORDINATES_DEG,
    CF_WIND,
    DATA_DIR,
    DECK_MEMBER_IDS,
    DECK_NODE_IDS,
    L,
    MATERIALS,
    MEMBER_GROUPS,
    MEMBERS,
    NODES,
    ROOF_ELEVATION,
    SECTIONS,
    SUPPORTS,
    WIND_BASIC_PRESSURE_KPA,
    WIND_BASIC_VELOCITY_MPS,
    WIND_SITE_REFERENCE,
    WIND_X_REDUCTION_FACTOR,
    FrameModel,
    applied_resultant,
    element_stiffness_global,
    equivalent_nodal_forces_distributed,
    equivalent_nodal_forces_point,
    load_case_audit,
    member_properties,
    member_section_id,
    require_current_database,
    resolve_torsion,
    support_description,
    torsion_disclosure,
    self_weight_force,
    thermal_load_vector,
    build_rev3_load_cases,
)
ROOT = Path(__file__).resolve().parent
OUTPUT = (ROOT if DATA_DIR == ROOT / "model_data" else DATA_DIR) / "forth_bridge_outputs"
DEFAULT_PDF = OUTPUT / "Forth_Bridge_Calculation_Report.pdf"
DOF_NAMES = ("DX", "DY", "DZ", "RX", "RY", "RZ")
REPORT_CASE_IDS = (1, 2, 3, 5, 6)
EQUILIBRIUM_TOL_KN = 1e-6

PAGE_W = 8.27
PAGE_H = 11.69


def _member_load_vectors(model: FrameModel, factors: dict[int, float]) -> dict[str, np.ndarray]:
    """Same recovery as the deliverable exporter. Local copy avoids an import cycle."""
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


def _node_displacement(model: FrameModel, values: np.ndarray, node_id: int) -> np.ndarray:
    displacement = np.zeros(6)
    for dof, name in enumerate(DOF_NAMES):
        equation = model.dof_map[(node_id, name)]
        if equation >= 0:
            displacement[dof] = values[equation]
    return displacement


def _application_text(case) -> str:
    if case.self_weight:
        return (
            f"Applied as member self-weight on all {len(MEMBERS)} members. "
            f"W = gamma * A * L, global {case.self_weight.direction}, "
            f"factor {case.self_weight.factor:g} (downward). Converted to equivalent "
            "end forces (W/2) and fixed-end moments (W*L/12). No extra nodes."
        )
    if case.distributed_loads:
        sample = case.distributed_loads[0]
        return (
            f"Applied as a member UDL of {sample.magnitude:g} kN/m, global "
            f"{sample.direction}, on {len(case.distributed_loads)} deck members "
            "(DECK_CHORD and FLOOR_BEAM). Converted to consistent nodal forces "
            "w*L/2 and fixed-end moments w*L^2/12."
        )
    if case.point_loads:
        total = sum(load.magnitude for load in case.point_loads)
        sample = case.point_loads[0]
        return (
            f"Applied as member point loads totalling {total:.3f} kN, global "
            f"{sample.direction}, split by member length and placed at midspan "
            f"(relative location {sample.location:g}) of {len(case.point_loads)} "
            "deck members. Equivalent nodal forces; no extra nodes."
        )
    if case.nodal_loads and case.symbol == "W" and case.variant == "Z":
        return (
            f"Applied as nodal Fz on {len(case.nodal_loads)} deck nodes. "
            f"Station force = q_b * CF_WIND * tributary length * exposed height, "
            f"then shared by the deck nodes at that station. "
            f"q_b = 0.5*rho*v_b^2 = {WIND_BASIC_PRESSURE_KPA:.3f} kN/m2; "
            + case.description
        )
    if case.nodal_loads and case.symbol == "W":
        return (
            f"Applied as nodal Fx on {len(case.nodal_loads)} deck nodes, "
            f"distributed by tributary length. Total = {WIND_X_REDUCTION_FACTOR:g} "
            "of the transverse wind resultant (assumed reduction, not a derived action)."
        )
    return case.description or case.category


def _solve_report_cases(load_parameters=None):
    settings = project_settings(DATA_DIR)
    if settings["load_profile"] != "bridge":
        raise ValueError("The model-only project has no applicable bridge load configuration")
    cases = build_rev3_load_cases(**{**settings["load_parameters"], **(load_parameters or {})})
    selected = [case for case in cases if case.id in REPORT_CASE_IDS]
    model = FrameModel(selected)
    solved = []
    for case in selected:
        result = model.solve_case(case)
        audit = load_case_audit(case)
        forces = _member_end_forces(model, result.displacements, {case.id: 1.0})
        solved.append((case, result, audit, _key_response(forces, model, result)))
    return model, solved


def _key_response(forces: dict[str, np.ndarray], model: FrameModel, result) -> dict:
    peaks = {
        "axial": (0.0, "", "", 0.0),
        "shear": (0.0, "", ""),
        "moment": (0.0, "", ""),
        "torsion": (0.0, "", ""),
    }
    for member_id, vector in forces.items():
        group = MEMBER_GROUPS[member_id]
        axial = max(abs(float(vector[0])), abs(float(vector[6])))
        shear = max(abs(float(value)) for value in (vector[1], vector[2], vector[7], vector[8]))
        torsion = max(abs(float(vector[3])), abs(float(vector[9])))
        moment = max(
            abs(float(value)) for value in (vector[4], vector[5], vector[10], vector[11])
        )
        if axial > peaks["axial"][0]:
            area = member_properties(member_id)["A"]
            stress = axial / area / 1000.0 if area else float("nan")
            peaks["axial"] = (axial, member_id, group, stress)
        if shear > peaks["shear"][0]:
            peaks["shear"] = (shear, member_id, group)
        if moment > peaks["moment"][0]:
            peaks["moment"] = (moment, member_id, group)
        if torsion > peaks["torsion"][0]:
            peaks["torsion"] = (torsion, member_id, group)

    max_mag = (0.0, 0, np.zeros(6))
    max_down = (float("inf"), 0, np.zeros(6))
    max_horizontal = (0.0, 0, np.zeros(6))
    for node_id in NODES:
        displacement = _node_displacement(model, result.displacements, node_id)
        magnitude = float(np.linalg.norm(displacement[:3]))
        horizontal = float(np.hypot(displacement[0], displacement[2]))
        if magnitude > max_mag[0]:
            max_mag = (magnitude, node_id, displacement)
        if displacement[1] < max_down[0]:
            max_down = (float(displacement[1]), node_id, displacement)
        if horizontal > max_horizontal[0]:
            max_horizontal = (horizontal, node_id, displacement)
    return {
        "peaks": peaks,
        "max_mag": max_mag,
        "max_down": max_down,
        "max_horizontal": max_horizontal,
    }


def _bounds() -> tuple[float, float, float, float, float, float]:
    xs = [point[0] for point in NODES.values()]
    ys = [point[1] for point in NODES.values()]
    zs = [point[2] for point in NODES.values()]
    return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)


class _Doc:
    def __init__(self) -> None:
        self.blocks: list[tuple[str, Any]] = []

    def add(self, kind: str, text: object) -> None:
        self.blocks.append((kind, text))

    def h1(self, text: str) -> None:
        self.add("h1", text)

    def h2(self, text: str) -> None:
        self.add("h2", text)

    def p(self, text: str) -> None:
        self.add("p", text)

    def mono(self, text: str) -> None:
        self.add("mono", text)

    def blank(self) -> None:
        self.add("blank", "")

    def table(self, headers: tuple[str, ...], rows: list[tuple[str, ...]]) -> None:
        self.add("table", (headers, rows))


def _build_document(solved) -> _Doc:
    doc = _Doc()
    title = os.environ.get(
        "FORTH_BRIDGE_PROJECT_TITLE", "FORTH BRIDGE — LINEAR-ELASTIC MODEL"
    )
    team = os.environ.get("FORTH_BRIDGE_TEAM", "[ADD TEAM / AUTHORS]")
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    x_min, x_max, y_min, y_max, z_min, z_max = _bounds()
    lat, lon = BRIDGE_SITE_COORDINATES_DEG
    span = x_max - x_min

    doc.h1("1. Project identity and team")
    doc.p(f"Project: {project_settings(DATA_DIR)['name']} - {title}")
    doc.p(f"Team / authors: {team}")
    doc.p("Document: calculation summary for basic bridge Dead, Live, and Wind cases")
    doc.p(f"Generated: {generated}")
    doc.p(
        f"Site: {BRIDGE_SITE}, approximately {lat:.4f} deg N, {abs(lon):.4f} deg W."
    )
    doc.p("Report is generated from the current CSV-backed teaching model.")

    doc.h1("2. Units and modelling assumptions")
    doc.table(
        ("Item", "Value / assumption"),
        [
            ("Length / force / stress", "m / kN / MPa"),
            ("Moment / pressure", "kN.m / kN/m2"),
            ("Global axes", "+X along bridge; +Y upward; +Z transverse"),
            ("Support model", "Six-DOF restraints defined in supports.csv"),
            ("Diaphragm", "None"),
            (
                "Material / sections",
                "See active material and section catalogs below",
            ),
        ],
    )
    doc.p(
        "CSV coordinates (X, Y, Z) are remapped to solver axes (X, Z, Y), so "
        "solver Y is vertical. Geometry is conceptual/interpolated; visual-context "
        "lines are drawing overlays only."
    )

    doc.h1("3. Geometry summary")
    doc.table(
        ("Property", "Value"),
        [
            ("Nodes / members / supports", f"{len(NODES)} / {len(MEMBERS)} / {len(SUPPORTS)}"),
            ("Bridge span / reported L", f"{span:.3f} m / {L:.3f} m"),
            ("Overall height", f"{y_max - y_min:.3f} m"),
            ("Solver X bounds", f"{x_min:.3f} to {x_max:.3f} m"),
            ("Solver Y bounds", f"{y_min:.3f} to {y_max:.3f} m"),
            ("Solver Z bounds", f"{z_min:.3f} to {z_max:.3f} m"),
            ("Deck elevation", f"{ROOF_ELEVATION:.3f} m"),
            ("Deck members / nodes", f"{len(DECK_MEMBER_IDS)} / {len(DECK_NODE_IDS)}"),
        ],
    )

    doc.table(("Support", "Analytical restraint"),
              [(f"N{node}", support_description(node)) for node in SUPPORTS])
    doc.h1("4. Material and section assumptions")
    for key, material in MATERIALS.items():
        doc.p(
            f"{key} ({material['type']}): E={material['E_MPa']:g} MPa, "
            f"G={material['G_MPa']:g} MPa, Fy={material['Fy_MPa']:g} MPa, "
            f"Fu={material['Fu_MPa']:g} MPa, unit weight {material['density_kNm3']:g} kN/m3, "
            f"thermal expansion {material['therm_1e-6_C']:g} microstrain/degC. "
            f"Status: {material.get('verification_status', 'legacy academic')}."
        )
    doc.p("Catalog properties are nominal academic inputs. Physical plate dimensions are unavailable.")
    counts: dict[str, int] = {}
    for member_id, _, _ in MEMBERS:
        section_id = member_section_id(member_id)
        counts[section_id] = counts.get(section_id, 0) + 1
    doc.table(
        ("Section ID", "Count", "A (m2)", "Iy (m4)", "Iz (m4)", "Catalog J (m4)"),
        [
            (
                group,
                str(counts.get(group, 0)),
                f"{section['A']:.4f}",
                f"{section['Iy']:.4f}",
                f"{section['Iz']:.4f}",
                f"{section['J']:.4f}",
            )
            for group, section in SECTIONS.items()
        ],
    )

    torsion = [resolve_torsion(key) for key in counts]
    doc.p(torsion_disclosure(torsion))
    doc.table(
        ("Section ID", "Effective J (m4)", "Convention", "Verification status"),
        [(item.section_id, f"{item.effective_m4:g}", item.convention, item.status)
         for item in torsion],
    )
    doc.p("Independent circular and elliptical benchmarks verify GJ/L for known properties. "
          "Physical validation of the original bridge torsional properties remains outstanding.")
    doc.h1("5. Basic load summary — Dead, Live, and Wind")
    doc.p(
        "Cases are solved individually. Dead includes member self-weight and "
        "deck dead load; the simplified railway live load is a deck UDL. Wind "
        "includes the model's longitudinal and transverse global directions. "
        "The separate deck point-load case is outside this report."
    )
    doc.table(
        ("Case", "Category", "Applied resultant Fx / Fy / Fz (kN)"),
        [
            (
                f"{case.id}: {case.name}",
                case.category,
                " / ".join(f"{value:+.1f}" for value in audit["applied"]),
            )
            for case, _result, audit, _response in solved
        ],
    )
    for case, _result, _audit, _response in solved:
        doc.p(f"Case {case.id} application: {_application_text(case)}")

    doc.h1("6. Load combinations")
    doc.p(
        "NSCP-style LRFD / ASD factors are illustrative classroom combinations "
        "only. They have not been verified against the printed code and are not "
        "used in the individual basic-case results in this report."
    )

    doc.h1("7. Analysis method")
    doc.p(
        "Linear-elastic, first-order 3D frame analysis using the direct matrix "
        "stiffness method. Member stiffness matrices are transformed to global "
        "coordinates, assembled over active degrees of freedom, and solved using "
        "sparse factorization. Loads are applied as equivalent nodal loads where "
        "required; member-end actions are recovered from local element forces."
    )
    doc.p(
        "No geometric nonlinearity, staged construction, connection flexibility, "
        "rigid deck diaphragm, or member design checks are included."
    )

    doc.h1("8. Key support reactions")
    doc.p(
        "Reactions are reported at the restrained translations. The table shows "
        "the support with the largest vertical reaction magnitude for each basic "
        "case; all support reactions are available in the Results tab."
    )
    doc.table(
        ("Case", "Node", "Rx (kN)", "Ry (kN)", "Rz (kN)"),
        [
            (
                f"{case.id}: {case.name}",
                f"N{max(result.reactions.items(), key=lambda item: abs(item[1][1]))[0]}",
                *(
                    f"{value:+.2f}"
                    for value in max(
                        result.reactions.items(),
                        key=lambda item: abs(item[1][1]),
                    )[1]
                ),
            )
            for case, result, _audit, _response in solved
        ],
    )

    doc.h1("9. Critical member internal forces")
    doc.p(
        "Peak absolute local member-end components per case. Axial stress is "
        "N/A at the peak-axial member only; it ignores bending and is not a design check."
    )
    doc.table(
        ("Case", "Max |N| (kN)", "Member", "Max |V| (kN)", "Member", "Max |M| (kN.m)", "Member"),
        [
            (
                f"{case.id}: {case.name}",
                f"{response['peaks']['axial'][0]:.1f}",
                response["peaks"]["axial"][1],
                f"{response['peaks']['shear'][0]:.1f}",
                response["peaks"]["shear"][1],
                f"{response['peaks']['moment'][0]:.1f}",
                response["peaks"]["moment"][1],
            )
            for case, _result, _audit, response in solved
        ],
    )

    doc.h1("10. Displacements and simple drift proxy")
    doc.p(
        "Global displacement is in metres. The horizontal displacement/span "
        "ratio below is a simple global proxy, not a code drift or allowable "
        "deflection check."
    )
    doc.table(
        ("Case", "Max |u| (m)", "Node", "Max horizontal (m)", "Node", "Horizontal / span"),
        [
            (
                f"{case.id}: {case.name}",
                f"{response['max_mag'][0]:.5g}",
                str(response["max_mag"][1]),
                f"{response['max_horizontal'][0]:.5g}",
                str(response["max_horizontal"][1]),
                f"{response['max_horizontal'][0] / max(span, 1e-12):.3e}",
            )
            for case, _result, _audit, response in solved
        ],
    )

    doc.h1("11. Equilibrium residual check")
    doc.p(
        f"Global force-balance tolerance: {EQUILIBRIUM_TOL_KN:.0e} kN. "
        "Residual is the maximum absolute component of summed support reactions "
        "plus applied resultant."
    )
    doc.table(
        ("Case", "Residual (kN)", "Status"),
        [
            (
                f"{case.id}: {case.name}",
                f"{result.equilibrium_error:.3e}",
                "PASS" if result.equilibrium_error < EQUILIBRIUM_TOL_KN else "FAIL",
            )
            for case, result, _audit, _response in solved
        ],
    )
    doc.p(
        "Independent element/benchmark comparisons are run as solver checks; "
        "they do not validate the bridge geometry, assumptions, or design."
    )

    doc.p("Linear elastic, small-displacement Euler-Bernoulli frame. "
          "The active torsional conventions are listed with the section properties.")
    doc.table(
        ("Case", "Origin moment residual (kN.m)", "Max joint force (kN)",
         "Max joint moment (kN.m)", "Status"),
        [(str(case.id), f"{result.equilibrium.moment_norm:.3e}",
          f"{result.equilibrium.joint_force_max:.3e}",
          f"{result.equilibrium.joint_moment_max:.3e}",
          result.equilibrium.status.upper()) for case, result, _, _ in solved],
    )
    doc.h1("12. Limitations")
    doc.p(
        "This is a conceptual teaching model, not an assessment of the real "
        "Forth Bridge or a design deliverable. NSCP-style factors have not been "
        "verified against the printed code. The nominal Grade 50 strengths "
        "shown under the ASTM A709 material label require verification against "
        "the applicable product form, "
        "thickness, standard edition, and mill certificate; section geometry, "
        "plate thicknesses, non-strength material constants, and loads are "
        "illustrative assumptions. The model omits staged construction, "
        "geometric nonlinearity, fatigue, approach spans, cables, bearings, "
        "connections, foundations, member design checks, and a rigid deck diaphragm."
    )
    doc.p(
        "Do not use these results for construction, safety decisions, or real "
        "bridge design. Obtain qualified engineering review and verified project "
        "data for any real structure."
    )
    return doc


def _style(kind: str) -> dict:
    if kind == "h1":
        return {"size": 11, "weight": "bold", "family": "DejaVu Sans", "lh": 0.020, "gap": 0.008, "width": 92}
    if kind == "h2":
        return {"size": 9, "weight": "bold", "family": "DejaVu Sans", "lh": 0.016, "gap": 0.004, "width": 96}
    if kind == "mono":
        return {"size": 7.4, "weight": "normal", "family": "DejaVu Sans Mono", "lh": 0.0122, "gap": 0.001, "width": 110}
    if kind == "blank":
        return {"size": 8, "weight": "normal", "family": "DejaVu Sans", "lh": 0.008, "gap": 0.0, "width": 90}
    return {"size": 8.5, "weight": "normal", "family": "DejaVu Sans", "lh": 0.0145, "gap": 0.006, "width": 96}


def _wrap(kind: str, text: str) -> list[str]:
    style = _style(kind)
    if kind == "blank":
        return [""]
    if kind == "mono":
        return text.splitlines() or [""]
    return textwrap.wrap(text, width=style["width"]) or [""]


def write_envelope_appendix(pdf_path, envelope_csv) -> None:
    """Append Member Force Envelopes section from CSV."""
    import csv
    from matplotlib.backends.backend_pdf import PdfPages
    import matplotlib.pyplot as plt
    from pathlib import Path

    with open(envelope_csv) as f:
        rows = list(csv.DictReader(f))
    sample = rows[:30]

    check_export_destination(pdf_path)
    with PdfPages(Path(pdf_path)) as pdf:
        fig = plt.figure(figsize=(8.5, 11), facecolor="white")
        fig.text(0.06, 0.96, "Member Force Envelopes (Appendix)", fontsize=12, fontweight="bold")
        fig.text(0.06, 0.92,
                 "Global sampled extrema, combinations 1-26. Torsion unavailable.\n"
                 "Temperature combinations 27-30 defined but not analyzed. Provisional.",
                 fontsize=8, va="top")
        table_data = [["Member", "Component", "Max", "Combo", "Station", "Min", "Combo", "Station"]]
        for r in sample:
            table_data.append([
                r["member_id"], r["component"],
                r["max_value"][:8], r["max_combo_id"], r["max_station_m"][:6],
                r["min_value"][:8], r["min_combo_id"], r["min_station_m"][:6],
            ])
        ax = fig.add_axes([0.04, 0.12, 0.92, 0.75])
        ax.axis("off")
        table = ax.table(cellText=table_data, loc="upper center", cellLoc="center")
        table.auto_set_font_size(True)
        table.set_fontsize(5.5)
        table.scale(1, 1.1)
        pdf.savefig(fig)
        plt.close(fig)


def write_calculation_report(path: Path | None = None, *, load_parameters=None,
                             load_configuration=None, result_summary=None,
                             result_summary_title="Signed result envelope summary") -> Path:
    """Solve Dead, Live, and Wind cases and write the calculation PDF."""
    require_current_database()
    pdf_path = Path(path) if path is not None else DEFAULT_PDF
    check_export_destination(pdf_path)
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Calculation report destination must have a .pdf extension.")
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    print("Solving Dead, Live, and Wind cases...")
    settings = project_settings(DATA_DIR)
    if settings["load_profile"] == "bridge":
        _model, solved = _solve_report_cases(load_parameters)
        document = _build_document(solved)
    else:
        document = _Doc()
        document.h1("Project calculation summary")
        document.p(f"Project: {settings['name']}. Manual load profile.")
    model, _, _, _, executed = run_rev3_workflow(
        True, load_configuration=load_configuration, **(load_parameters or {})
    )
    executed_ids = {combo.id for combo, *_ in executed}
    document.h1("Applied loads and combination execution")
    document.p(f"Active model directory: {DATA_DIR}")
    document.p("Mechanical force and moment resultants about the model origin. "
               "Temperature is imposed strain. Companion CSVs include application "
               "positions, directions, equivalent force and moment resultants, and factors.")
    for case in model.load_cases:
        row = case_resultants(model, case)
        values = ", ".join(f"{axis}={row['physical_' + axis]:.6g}" for axis in (
            "Fx_kN", "Fy_kN", "Fz_kN", "Mx_kNm", "My_kNm", "Mz_kNm"
        ))
        document.p(f"C{case.id} {case.name} ({case.category}). {case.description}. {values}")
    for combo in model.defined_combinations:
        factors = ", ".join(f"C{case_id}={factor:+g}" for case_id, factor in combo.factors.items())
        outcome = "executed" if combo.id in executed_ids else "not selected"
        document.p(f"{combo.id}. {combo.name} ({combo.design_method}, {outcome}): {factors}")
    document.p("Combination factors and physical assumptions are provisional for academic use.")
    if result_summary is not None:
        document.h1(result_summary_title)
        for line in result_summary:
            document.p(line)
        if result_summary_title == "Signed result envelope summary":
            document.p("Each extremum comes from one solved scenario and station. "
                       "Deflection extrema use sampled recovered translations. "
                       "No allowable deflection or adequacy determination is implied.")
    from collections import Counter
    from steel_assessment import REQUIRED, audit_members
    from bridge_core import member_material_id, member_section_id

    assessment = settings.get("steel_assessment", {})
    counts = Counter(record.input_status for record in audit_members(
        ((member, member_material_id(member), member_section_id(member))
         for member, _, _ in MEMBERS), assessment,
    ))
    document.h1("Academic steel assessment applicability")
    document.p(f"Calculated: 0. Uncalculated: {sum(counts.values()):,}. "
               + "; ".join(f"{status}: {count:,}" for status, count in sorted(counts.items())))
    document.p("Assessment categories: " + ", ".join(REQUIRED) + ".")
    document.p("Status: unverified reference and unsupported numerical limit states. "
               "Candidate member inputs remain provisional where supplied.")
    if assessment.get("reference"):
        document.p(f"Candidate reference (unverified): {assessment['reference']}; "
                   f"edition {assessment.get('edition', 'unavailable')}; "
                   f"source {assessment.get('source', 'unavailable')}.")
    document.p("Bridge resistance and utilization are uncalculated. "
               "An instructor-approved assessment reference, verified section resistance "
               "properties, and applicable restraint and connection inputs are outstanding.")
    write_project_load_exports(pdf_path.parent, model, executed_ids)

    page = 1

    def start_page(number: int):
        figure = plt.figure(figsize=(PAGE_W, PAGE_H), facecolor="white")
        figure.text(
            0.06, 0.972, "FORTH BRIDGE  —  CALCULATION REPORT",
            fontsize=8, fontweight="bold", color="#1b2838", fontfamily="DejaVu Sans",
        )
        figure.text(
            0.94, 0.972, f"Page {number}",
            fontsize=8, ha="right", color="#555555", fontfamily="DejaVu Sans",
        )
        figure.add_artist(
            plt.Line2D([0.06, 0.94], [0.962, 0.962], color="#1b2838", linewidth=0.6)
        )
        figure.text(
            0.06, 0.028,
            "Units: m, kN, kN.m, MPa. Teaching model — not a bridge design calculation.",
            fontsize=7, color="#555555", fontfamily="DejaVu Sans",
        )
        return figure, 0.935

    def finish(figure) -> None:
        pdf.savefig(figure)
        plt.close(figure)

    with PdfPages(pdf_path) as pdf:
        fig, y = start_page(page)
        for kind, content in document.blocks:
            if kind == "table":
                headers, rows = content
                table_height = min(0.38, 0.045 + 0.019 * (len(rows) + 1))
                if y - table_height < 0.055:
                    finish(fig)
                    page += 1
                    fig, y = start_page(page)
                axes = fig.add_axes([0.06, y - table_height, 0.88, table_height])
                axes.axis("off")
                widths = None
                if headers[0] == "Case" and len(headers) >= 5:
                    first = 0.25 if any(len(row[0]) > 10 for row in rows) else 0.08
                    widths = [first] + [(1.0 - first) / (len(headers) - 1)] * (len(headers) - 1)
                table = axes.table(
                    cellText=rows,
                    colWidths=widths,
                    colLabels=headers,
                    cellLoc="left",
                    colLoc="left",
                    bbox=[0.0, 0.0, 1.0, 1.0],
                )
                table.auto_set_font_size(True)
                table.set_fontsize(5.5 if len(headers) > 5 else 7.0)
                for (row_index, _column_index), cell in table.get_celld().items():
                    cell.set_edgecolor("#D5DCE5")
                    cell.set_linewidth(0.35)
                    if row_index == 0:
                        cell.set_facecolor("#20344A")
                        cell.get_text().set_color("white")
                        cell.get_text().set_weight("bold")
                    else:
                        cell.set_facecolor(
                            "#F0F4F7" if row_index % 2 == 0 else "white"
                        )
                y -= table_height + 0.022
                continue
            text = str(content)
            style = _style(kind)
            lines = _wrap(kind, text)
            for line in lines:
                if y - style["lh"] < 0.045:
                    finish(fig)
                    page += 1
                    fig, y = start_page(page)
                fig.text(
                    0.06,
                    y,
                    line,
                    fontsize=style["size"],
                    fontweight=style["weight"],
                    fontfamily=style["family"],
                    color="#1a1a1a",
                )
                y -= style["lh"]
            y -= style["gap"]
        finish(fig)
        pdf.infodict()["Title"] = "Forth Bridge calculation report"
        pdf.infodict()["Subject"] = "Dead, Live, and Wind calculation sheet"

    print(f"Wrote {pdf_path} ({page} pages)")
    return pdf_path


if __name__ == "__main__":
    write_calculation_report()
