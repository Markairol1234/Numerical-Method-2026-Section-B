"""Summarize existing results and saved-project findings without a new solve."""
import numpy as np
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QDialogButtonBox, QHeaderView, QMessageBox, QVBoxLayout, QWidget

import bridge_core as core
from engineering_units import METRIC, display_unit, display_value
from analysis_inspection import (
    choice_key, equilibrium_lines, inspection_shell, overview_section, project_lines,
    project_snapshot, scenario_equilibrium, selected_scenario, show_section, technical_section, text_section, timing_rows,
)
from inspection_tables import inspection_table
from project_workspace import ProjectWorkspace

ASSUMPTIONS = (
    "Academic limitation: Linear elastic frame, idealized connections and restraints. The reference bridge "
    "uses the declared effective torsion convention. Physical profiles and resistance inputs remain provisional.",
    "Instructor-dependent: GEO-001 terminal connectivity intent for the reference bridge; NSCP 2015 applicability; "
    "wind and seismic input basis; physical section dimensions; torsional properties; connection and restraint "
    "idealization; serviceability criteria and resistance/utilization criteria.",
)
COMPONENTS = (
    ("axial", "N", "kN"), ("shear_y", "Vy", "kN"), ("shear_z", "Vz", "kN"),
    ("torsion", "T", "kN·m"), ("moment_y", "My", "kN·m"), ("moment_z", "Mz", "kN·m"),
)


def governing(records):
    values = list(records)
    if not values:
        return ()
    return (min(values, key=lambda row: row[0]), max(values, key=lambda row: row[0]),
            max(values, key=lambda row: abs(row[0])))


def stations_summary(profiles, member):
    for field, label, unit in COMPONENTS:
        candidates = []
        for mid, data in profiles.items():
            values = np.asarray(data[field])
            for index in (np.argmin(values), np.argmax(values), np.argmax(np.abs(values))):
                candidates.append((float(values[index]), mid, float(data["stations"][index]),
                                   str(data["station_side"][index])))
        yield field, label, unit, governing(candidates)
    if member in profiles:
        data = profiles[member]
        for i, axis in enumerate("xyz"):
            samples = data["local_translation_m"][:, i]
            extrema = governing((float(value * 1000), member, float(station), str(side))
                               for value, station, side in zip(samples, data["stations"], data["station_side"], strict=True))
            yield f"D{axis}_mm", f"{member} sampled Local {axis.upper()} total translation", "mm", extrema


def member_summary(profiles, member):
    """Compact textual representation retained for verification and scripting."""
    if not profiles:
        return ["Member force and sampled translation governors are unavailable for this selection."]
    lines = []
    for _, label, unit, extrema in stations_summary(profiles, member):
        def formatted(extremum, omit_member=False):
            value, entity, station, side = extremum
            suffix = f" {side}" if side else ""
            return f"{value:+.6g} at {'' if omit_member else entity + ', '}s={station:.6g} m from I{suffix}"
        low, high, absolute = extrema
        lines.append(f"{label} ({unit}): min {formatted(low, 'sampled' in label)} · max {formatted(high)}"
                     f" · |max| {abs(absolute[0]):.6g} ({absolute[0]:+.6g})")
    return lines


def response_groups(window, key, factors):
    model = window.model
    if key[0] == "case":
        displacements = window.results_by_case[key[1]].displacements
    else:
        # Superposition of the already executed basic results. Do not invoke the solver.
        displacements = sum((multiplier * window.results_by_case[case].displacements
                             for case, multiplier in factors.items()), start=np.zeros(model.n_active))
    for dof in core.GLOBAL_DOFS:
        unit = "m" if dof.startswith("D") else "rad"
        records = ((float(displacements[eq]) if eq >= 0 else 0.0, node, None, "")
                   for (node, axis), eq in model.dof_map.items() if axis == dof)
        yield dof, f"Nodal {dof}", unit, governing(records)
    forces, moments = {}, {}
    for case_id, factor in factors.items():
        case = window.results_by_case[case_id]
        for source, combined in ((case.reactions, forces), (case.reaction_moments, moments)):
            for node, vector in source.items():
                combined.setdefault(node, np.zeros(3))
                combined[node] += factor * vector
    for records, prefix, unit in ((forces, "F", "kN"), (moments, "M", "kN·m")):
        for i, axis in enumerate("XYZ"):
            signed = ((float(vector[i]), node, None, "") for node, vector in records.items()
                      if core.SUPPORTS[node][i + (3 if prefix == "M" else 0)])
            yield prefix + axis, f"Support {prefix}{axis}", unit, governing(signed)
    profiles = window._member_force_diagram_cache.get(tuple(factors.items()))
    if profiles:
        yield from stations_summary(profiles, window._selected)


def saved_findings(path):
    try:
        _, warnings, blockers = ProjectWorkspace.open(path).validate()
    except (OSError, ValueError) as error:
        return [f"Error · {error}"]
    return [*(f"Error · {blocker}" for blocker in blockers),
            *(f"Warning · {warning}" for warning in warnings)] or ["Information · Saved model record checks completed."]


def validate_governor(window, provenance, key, entity):
    if window._analysis_state() != "current" or window._result_provenance() != provenance:
        raise ValueError("The project or analysis revision changed. Reopen the summary after reanalysis.")
    if key not in window._result_scenarios():
        raise ValueError("The governing scenario is unavailable.")
    records = core.NODES if isinstance(entity, int) else core.MEMBER_GROUPS
    if entity not in records:
        raise ValueError("The governing entity is unavailable in the current project.")


def open_governor(window, provenance, key, entity, *, station=None):
    from detail_dialogs import open_member
    validate_governor(window, provenance, key, entity)
    if isinstance(entity, int):
        scenario_index = next((index for index, (category, record) in enumerate(window.entries)
            if ("case" if category == "Load Case" else "combination", record.id) == key), None)
        if scenario_index is None:
            raise ValueError("The governing scenario is unavailable in the workspace.")
        window.load_filter.clear()
        window._switch_load_category(window.entries[scenario_index][0])
        window._on_load_selection_changed(scenario_index)
        if selected_scenario(window) != key:
            raise ValueError("The workspace could not activate the governing scenario.")
        window.tabs.setCurrentWidget(window.tab_model)
        window._select_structural_entity(entity)
    else:
        open_member(window, member=entity, identity=key, station=station)


def show_analysis_summary(window):
    dialog, choices, tabs, buttons = inspection_shell(window, "Analysis Summary")
    overview, verification, technical, limits = (text_section(name) for name in
        ("Project and scope", "Numerical verification", "Technical identity", "Academic limitations"))
    system = getattr(window, "unit_system", METRIC)
    response_page = QWidget(tabs)
    response = inspection_table(("Response", "Extremum", "Signed Value", "Magnitude", "Unit",
                                 "Entity", f"Station ({display_unit('m', system)})", "Side"),
                                parent=response_page, page_layout=QVBoxLayout(response_page))
    response_rows = response.pages.sourceModel().sourceModel()
    response.setToolTip("Supports and nodal responses use global axes. Member actions use local axes: "
                        "N axial, Vy/Vz shear, T torsion, My/Mz bending. Station starts at member end I.")
    timing = inspection_table(("Measured phase", "Seconds"), widths=(340, 140))
    for page, label in ((overview, "Overview"), (verification, "Verification"), (response_page, "Governing Responses"),
                        (timing, "Timings"), (technical, "Technical Details"), (limits, "Limitations")):
        tabs.addTab(page, label)
    locate = buttons.addButton("Inspect Governing Result", QDialogButtonBox.ButtonRole.ActionRole)
    targets = []
    snapshot = ()

    def update_button():
        index = response.currentIndex()
        row = response.pages.original_row(index) if index.isValid() else -1
        locate.setEnabled(tabs.currentWidget() is response_page and 0 <= row < len(targets)
                          and targets[row] is not None)

    def inspect():
        index = response.currentIndex()
        row = response.pages.original_row(index) if index.isValid() else -1
        target = targets[row] if 0 <= row < len(targets) else None
        if target is None:
            return
        component, entity, station, side, value = target
        provenance, key = snapshot
        try:
            open_governor(window, provenance, key, entity,
                          station=(station, side, component, value) if station is not None else None)
        except ValueError as error:
            QMessageBox.information(dialog, "Inspect governor", str(error))
            return
        dialog.accept()

    def refresh():
        nonlocal snapshot
        state, provenance = project_snapshot(window)
        key = choice_key(choices) if state == "current" else None
        scenarios = window._result_scenarios() if state == "current" else {}
        item = scenarios.get(key)
        model = window.model
        identity = project_lines(state, provenance)
        main = overview_section(identity) + [
            f"{len(core.MATERIALS)} materials · {len(core.SECTIONS)} sections · "
            f"{len(model.load_cases)} defined cases · {len(model.defined_combinations)} defined combinations"]
        rows = []
        targets.clear()
        if item:
            name, category, factors = item
            case_count = len(window.results_by_case)
            active_case, active_combo = window._current()
            active = f"case {active_case.id}" if active_case else f"combination {active_combo.id}"
            main.extend((f"Executed: {case_count} cases and {len(scenarios) - case_count} combinations.",
                         f"Active workspace scenario: {active}",
                         f"Summary scope: {key[0]} {key[1]} · {name} · {category}",
                         "Factors: " + ", ".join(f"C{case} × {factor:g}" for case, factor in factors.items()),
                         "Governors are independent. The station column is measured from local end I.",
                         "An unrestrained support rotation has no restrained support moment to report."))
            if tuple(factors.items()) not in window._member_force_diagram_cache:
                main.append("Open Results for this scenario to recover member station profiles.")
            else:
                main.append("Sampled local translation includes endpoint movement. Serviceability criteria remain open.")
            for field, label, unit, values in response_groups(window, key, factors):
                label_unit = display_unit(unit, system)
                if not values:
                    unrestrained = field in ("MX", "MY", "MZ") and not any(
                        flags[3 + "XYZ".index(field[-1])] for flags in core.SUPPORTS.values())
                    rows.append((label, "Unrestrained" if unrestrained else "Unavailable",
                                 None, None, label_unit, None, None, None))
                    targets.append(None)
                for which, (value, entity, station, side) in zip(("Minimum", "Maximum", "Absolute"), values):
                    shown = display_value(value, unit, system)
                    shown_station = display_value(station, "m", system) if station is not None else None
                    rows.append((label, which, shown, abs(shown) if which == "Absolute" else None, label_unit,
                                 f"N{entity}" if isinstance(entity, int) else entity, shown_station, side or None))
                    targets.append((field, entity, station, side, value))
        else:
            main.append("No current executed response available.")
        snapshot = provenance, key
        response_rows.replace(rows)
        timing.model().replace(timing_rows(model) if item else [])
        checks = equilibrium_lines(scenario_equilibrium(window, key), system) if item else ["Scenario diagnostics unavailable."]
        if item:
            checks.append(f"Session benchmark summaries passed: {sum(bool(row.get('ok')) for row in window._benchmark_rows)}"
                          f"/{len(window._benchmark_rows)}.")
        show_section(verification, "Run checks", checks)
        show_section(overview, "Project and scenario", main)
        show_section(technical, "Run provenance", technical_section(identity))
        show_section(limits, "Declared academic scope", ASSUMPTIONS)
        update_button()

    response.selectionModel().currentChanged.connect(update_button)
    response.doubleClicked.connect(inspect)
    choices.currentIndexChanged.connect(refresh)
    tabs.currentChanged.connect(update_button)
    locate.clicked.connect(inspect)
    refresh()
    dialog.exec()


def show_model_diagnostics(window):
    findings = saved_findings(core.DATA_DIR)
    dialog, choices, tabs, buttons = inspection_shell(window, "Model Diagnostics")
    findings_view = inspection_table(("Classification", "Finding"), widths=(165,))
    findings_view.setWordWrap(True)
    findings_view.setTextElideMode(Qt.TextElideMode.ElideNone)
    findings_view.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
    findings_view.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
    numerical, identity_view, limits = (text_section(name) for name in
                                         ("Numerical Checks", "Run identity", "Academic limitations"))
    for page, label in ((findings_view, "Findings"), (numerical, "Numerical Checks"),
                        (identity_view, "Project"), (limits, "Limitations")):
        tabs.addTab(page, label)
    force = buttons.addButton("Select Force-Residual Joint", QDialogButtonBox.ButtonRole.ActionRole)
    moment = buttons.addButton("Select Moment-Residual Joint", QDialogButtonBox.ButtonRole.ActionRole)
    snapshot = ()

    def navigate(field):
        provenance, key, eq = snapshot
        if eq is not None:
            entity = getattr(eq, field)
            try:
                open_governor(window, provenance, key, entity)
            except ValueError as error:
                QMessageBox.information(dialog, "Inspect diagnostic", str(error))
                return
            dialog.accept()

    def refresh():
        nonlocal snapshot
        state, provenance = project_snapshot(window)
        choice = choice_key(choices)
        key = choice if state == "current" and choice in window._result_scenarios() else None
        eq = scenario_equilibrium(window, key) if key is not None else None
        current = list(findings)
        if state == "stale":
            current.append("Warning · Analytical inputs changed. Run analysis again, or reopen changed files first.")
        if state == "failed":
            current.append(f"Error · Analysis failed. {getattr(window, '_last_analysis_error', '')}")
        if state == "current":
            current.extend(f"Warning · {warning}" for warning in window.model.diagnostic_warnings)
        if eq is not None:
            label = "Passed numerical check" if eq.status == "pass" else "Warning"
            current.append(f"{label} · Numerical equilibrium {eq.status} for {key[0]} {key[1]}.")
        if eq is None:
            current.append("Unavailable · Current executed-scenario equilibrium results are unavailable.")
        findings_view.model().replace([line.split(" · ", 1) for line in current])
        show_section(numerical, "Current scenario residuals", equilibrium_lines(eq, getattr(window, "unit_system", METRIC)))
        show_section(identity_view, "Current project and analysis", project_lines(state, provenance))
        show_section(limits, "Academic limitations and instructor confirmation", ASSUMPTIONS)
        snapshot = provenance, key, eq
        for button in (force, moment):
            button.setEnabled(eq is not None)

    force.clicked.connect(lambda: navigate("joint_force_node"))
    moment.clicked.connect(lambda: navigate("joint_moment_node"))
    choices.currentIndexChanged.connect(refresh)
    refresh()
    dialog.exec()
