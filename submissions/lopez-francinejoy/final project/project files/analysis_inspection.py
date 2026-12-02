"""Read-only teaching and diagnostics views over the active analysis."""
from html import escape

import numpy as np
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPalette
from PyQt6.QtWidgets import QComboBox, QDialog, QDialogButtonBox, QLabel, QTabWidget, QTextBrowser, QVBoxLayout, QWidget
from inspection_tables import add_document_navigation

import bridge_core as core
from engineering_units import METRIC, display_unit, display_value
from project_workspace import project_settings
from solver_diagnostics import EQUILIBRIUM_ATOL, EQUILIBRIUM_RTOL

METHOD = """Model and degrees of freedom
The linear elastic, prismatic 3D frame uses two-node Euler–Bernoulli elements. Each node has three translations and three rotations. The local 12 × 12 stiffness includes axial EA/L, torsional GJ/L and bending about both local axes. Effective J comes from the selected section convention. X is longitudinal, Y vertical and Z transverse in solver coordinates.

Assembly and boundary conditions
K u = F: K is assembled stiffness, u the nodal translations (m) and rotations (rad), and F the corresponding forces (kN) and moments (kN·m). The element transform maps global displacements to local ones: uₗ = T uₑ and Kₑ = Tᵀ kₗ T. Element contributions are added to shared equations. F combines nodal loads and equivalent element loads, including applicable thermal strain. A separate full load vector preserves loads at restrained DOFs.
Specified support DOFs are held at zero. When a diaphragm is configured, dependent DOFs are expressed through independent DOFs using C. In general, if P is that reduction map, Kᵣ = Pᵀ Kₐ P and Fᵣ = Pᵀ Fₐ, where subscript a denotes active support-unrestrained DOFs.

Solution and recovery
SciPy SuperLU factors CSC reduced stiffness. The sparse factorization is reused across load cases and executed combinations with the same stiffness. Dependent displacements are reconstructed from independent displacements. Support actions use K_full u_full − F_full at restrained DOFs, accounting for applicable diaphragm constraint actions. Local member end actions use element displacement and equivalent loads. Recovery evaluates signed N, Vy, Vz, T, My and Mz at stations from end I, with one-sided results at applicable point loads.

Verification
Algebraic backward error, force and moment balance, independent benchmarks and historical regression comparisons answer different questions. Numerical checks apply to this idealized model. See Independent Benchmarks for live reference comparisons and Help for the archived evidence and academic limitations."""


def project_snapshot(window):
    state = getattr(window, "_analysis_activity", None) or window._analysis_state()
    try:
        core.require_current_database()
        provenance = window._result_provenance()
    except (OSError, ValueError):
        provenance = {}
    return state, provenance


def project_lines(state, provenance):
    try:
        name = project_settings(core.DATA_DIR)["name"]
    except (OSError, ValueError):
        name = core.DATA_DIR.name
    return [
        f"Project: {name}",
        f"Project folder: {core.DATA_DIR}",
        f"Analysis status: {state if state != 'none' else 'unsolved'}",
        f"Model revision: {provenance.get('model_revision', 'unavailable; reopen to refresh')}",
        f"Analysis revision: {provenance.get('analysis_revision', 'unavailable') if state == 'current' else 'unavailable until current solve'}",
        f"Loaded model: {len(core.NODES):,} nodes · {len(core.MEMBERS):,} members · {len(core.SUPPORTS):,} supports",
    ]


def matrix_statistics(matrix):
    if matrix is None:
        return "Unassembled or unavailable"
    rows, cols = matrix.shape
    nnz = int(np.count_nonzero(matrix.data))
    density = nnz / (rows * cols) if rows and cols else 0.0
    return (f"{matrix.format.upper()} {rows:,} × {cols:,} · stored {matrix.nnz:,} · "
            f"nonzero {nnz:,} · density {density:.4%}")


def selected_scenario(window):
    if window.entries:
        case, combo = window._current()
        return ("case", case.id) if case is not None else ("combination", combo.id)


def timing_rows(model):
    phases = {
        "restraint_check_s": "Restraint screening",
        "active_assembly_s": "Active stiffness assembly",
        "full_assembly_s": "Full stiffness assembly for recovery",
        "factorization_s": "Sparse LU factorization",
        "conditioning_s": "Scaled condition estimation",
        "equilibrium_s": "Accumulated equilibrium checks",
    }
    return [(label, model.timings[key]) for key, label in phases.items()
            if key in model.timings]


def timing_lines(model):
    return [f"{label}: {seconds:.6f} s" for label, seconds in timing_rows(model)]


def scenario_equilibrium(window, key):
    if key[0] == "case":
        return window.results_by_case[key[1]].equilibrium
    return window.model.combination_equilibrium.get(key[1])


def equilibrium_lines(equilibrium, system=METRIC):
    if equilibrium is None:
        return ["Scenario diagnostics unavailable."]
    eq = equilibrium
    force_limit = EQUILIBRIUM_ATOL + EQUILIBRIUM_RTOL * eq.force_scale
    moment_limit = EQUILIBRIUM_ATOL + EQUILIBRIUM_RTOL * eq.moment_scale
    def vector(values, unit):
        return ", ".join(f"{display_value(value, unit, system):+.6g}" for value in values)

    def quantity(value, unit):
        return f"{display_value(value, unit, system):.6g} {display_unit(unit, system)}"
    return [
        f"Reduced-system backward error: {eq.backward_error:.6g} (dimensionless, limit 1e-10).",
        "Definition: ‖Kᵣuᵣ − Fᵣ‖∞ / (‖Kᵣ‖∞‖uᵣ‖∞ + ‖Fᵣ‖∞).",
        f"Global force residual (X, Y, Z): ({vector(eq.force_residual, 'kN')}) {display_unit('kN', system)}; "
        f"L2 {quantity(eq.force_norm, 'kN')}, advisory limit {quantity(force_limit, 'kN')}.",
        f"Global moment residual (X, Y, Z): ({vector(eq.moment_residual, 'kN·m')}) {display_unit('kN·m', system)}; "
        f"L2 {quantity(eq.moment_norm, 'kN·m')}, advisory limit {quantity(moment_limit, 'kN·m')}.",
        f"Moment reference (X, Y, Z): ({vector(eq.reference, 'm')}) {display_unit('m', system)}.",
        f"Largest joint force residual: {quantity(eq.joint_force_max, 'kN')} at N{eq.joint_force_node}.",
        f"Largest joint moment residual: {quantity(eq.joint_moment_max, 'kN·m')} at N{eq.joint_moment_node}.",
        f"Numerical equilibrium status: {eq.status}.",
    ]


def method_lines(window, state, provenance, key):
    model = window.model
    current = state == "current"
    reduced = model._Kred_cache if current else None
    lines = project_lines(state, provenance) + [
        "",
        "Equation inventory (loaded DOF map)",
        "Per node: DX, DY, DZ (m); RX, RY, RZ (rad).",
        f"Total: {len(model.dof_map):,} · Support-restrained: {sum(eq < 0 for eq in model.dof_map.values()):,} "
        f"· Support-unrestrained: {model.n_active:,}",
        f"Independent solve DOFs: {reduced[0].shape[0]:,} · Dependent diaphragm DOFs: {len(reduced[2]):,}"
        if reduced is not None else "Independent solve DOFs and diaphragm reduction: available after a current solve.",
        f"Full stiffness: {matrix_statistics(model._K_full_cache if current else None)}",
        f"Active stiffness: {matrix_statistics(model._K_cache if current else None)}",
        f"Reduced stiffness: {matrix_statistics(reduced[0] if reduced is not None else None)}",
        "Density = nonzero entries / (rows × columns). Stored entries include any explicit zeros.",
    ]
    if current:
        if model.scaled_condition is not None:
            lines.append(f"Scaled stiffness condition estimate (one-norm): {model.scaled_condition:.6g}")
        lines.extend(("", "Measured solver phases", *timing_lines(model),
                      "Separate solve, member recovery, envelope, display and export timings: unavailable here."))
        if key is not None:
            name = window._result_scenarios()[key][0]
            lines.extend(("", f"Scenario: {key[0]} {key[1]} · {name}",
                          *equilibrium_lines(scenario_equilibrium(window, key), getattr(window, "unit_system", METRIC))))
    return [*lines, "", METHOD]


def text_section(title, parent=None):
    page = QWidget(parent)
    layout = QVBoxLayout(page)
    page.browser = QTextBrowser(page)
    page.browser.setAccessibleName(title)
    layout.addWidget(page.browser, 1)
    add_document_navigation(layout, page.browser)
    return page


def show_section(page, heading, lines):
    show_sections(page, [(heading, lines)])


def show_sections(page, sections):
    browser = page.browser
    palette = browser.palette()
    accent = palette.color(QPalette.ColorRole.AlternateBase).name()
    border = palette.color(QPalette.ColorRole.Mid).name()
    panels = []
    for heading, lines in sections:
        content = []
        for line in filter(None, lines):
            label, separator, value = line.partition(": ")
            if separator and len(label) <= 48 and "." not in label:
                content.append(f"<p><b>{escape(label)}:</b> {escape(value).replace(chr(10), '<br>')}</p>")
            else:
                content.append(f"<p>{escape(line).replace(chr(10), '<br>')}</p>")
        panels.append(
            f'<table width="100%" cellspacing="0" cellpadding="8" style="border: 1px solid {border}">'
            f'<tr><td bgcolor="{accent}"><b>{escape(heading)}</b></td></tr>'
            f'<tr><td>{"".join(content)}</td></tr></table>'
        )
    browser.setHtml("<br>".join(panels))


def inspection_shell(window, title):
    dialog = QDialog(window)
    dialog.setWindowTitle(title)
    dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
    screen = dialog.screen().availableGeometry()
    dialog.resize(min(850, screen.width() - 30), min(650, screen.height() - 45))
    layout = QVBoxLayout(dialog)
    choices = QComboBox(dialog)
    choices.setAccessibleName("Executed scenario")
    choices.setMinimumContentsLength(18)
    choices.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
    state, _ = project_snapshot(window)
    scenarios = window._result_scenarios() if state == "current" else {}
    for key, (name, category, _) in scenarios.items():
        choices.addItem(f"{key[0].capitalize()} {key[1]} · {name} · {category}", key)
    selected = selected_scenario(window)
    if selected in scenarios:
        choices.setCurrentIndex(list(scenarios).index(selected))
    if scenarios:
        layout.addWidget(QLabel("Executed scenario", dialog))
    choices.setVisible(bool(scenarios))
    layout.addWidget(choices)
    tabs = QTabWidget(dialog)
    layout.addWidget(tabs, 1)
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, parent=dialog)
    buttons.rejected.connect(dialog.reject)
    layout.addWidget(buttons)
    return dialog, choices, tabs, buttons


def choice_key(choices):
    data = choices.currentData()
    return tuple(data) if data is not None else None


def overview_section(lines):
    return [line for line in lines if not line.startswith(("Project folder:", "Model revision:", "Analysis revision:"))]


def technical_section(lines):
    return [line for line in lines if line.startswith(("Project folder:", "Model revision:", "Analysis revision:"))]


def show_numerical_method(window):
    from inspection_tables import inspection_table
    dialog, choices, tabs, buttons = inspection_shell(window, "Numerical Method Information")
    inventory = text_section("System inventory")
    workflow = text_section("Method and recovery")
    diagnostics = text_section("Residuals and run identity")
    timing = inspection_table(("Measured phase", "Seconds"), widths=(340, 140))
    for page, label in ((inventory, "System"), (workflow, "Method"),
                        (diagnostics, "Numerical Checks"), (timing, "Timings")):
        tabs.addTab(page, label)

    def refresh():
        state, provenance = project_snapshot(window)
        key = choice_key(choices) if state == "current" else None
        lines = method_lines(window, state, provenance, key)
        end = lines.index("Measured solver phases") if state == "current" else len(lines) - 1
        groups = overview_section(lines[:end])
        headings = (
            ("Analysis context", [line for line in groups[:6] if line.startswith(("Project:", "Analysis status:"))]),
            ("Model inventory", [next(line for line in groups if line.startswith("Loaded model:")),
                                 f"{len(core.MATERIALS)} materials · {len(core.SECTIONS)} sections"]),
            ("Equation inventory", [line for line in groups if line.startswith(
                ("Per node:", "Total:", "Independent solve DOFs"))]),
            ("Sparse matrix information", [line for line in groups if line.startswith(
                ("Full stiffness:", "Active stiffness:", "Reduced stiffness:", "Density", "Scaled stiffness"))]),
        )
        show_sections(inventory, headings)
        blocks = [block.split("\n", 1) for block in METHOD.split("\n\n")]
        show_sections(workflow, [(title, (body,)) for title, body in blocks])
        available = state == "current" and key in window._result_scenarios()
        eq = scenario_equilibrium(window, key) if available else None
        show_section(diagnostics, "Residuals and run identity",
                     technical_section(lines[:6]) + ([f"Scenario: {key[0]} {key[1]}"] if available else [])
                     + equilibrium_lines(eq, getattr(window, "unit_system", METRIC)))
        timing.model().replace(timing_rows(window.model) if state == "current" else [])

    choices.currentIndexChanged.connect(refresh)
    refresh()
    dialog.exec()
