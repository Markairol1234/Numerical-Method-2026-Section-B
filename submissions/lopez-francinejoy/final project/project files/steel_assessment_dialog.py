"""Compact applicability view attached to the existing Results tab."""
import json
from pathlib import Path
from PyQt6.QtCore import QSettings, QSignalBlocker, QStandardPaths, Qt, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (QComboBox, QDialog, QFileDialog, QFormLayout, QGridLayout, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
                             QMessageBox, QPushButton, QInputDialog, QScrollArea, QSizePolicy, QTabWidget,
                             QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)
from steel_assessment import assessment_reference, audit_members, compatible_demand, display_demand, write_applicability_csv
from steel_assessment import AISC_TENSION_REFERENCE, academic_tension_unity
from engineering_units import METRIC, display_unit, display_value
from member_report_overview import card, paragraph


def academic_unity_example(parent):
    page = QWidget(parent)
    layout = QVBoxLayout(page)
    guidance = QLabel(
        'Illustrative steel building member with editable inputs. '
        'Enter factored axial tension and effective net area. This example covers two member '
        'limit states. Connection strength, fatigue, combined actions and railway code checks are outside its scope. '
        f'<a href="{AISC_TENSION_REFERENCE}">AISC 360-16 Section D2, LRFD</a>'
    )
    guidance.setWordWrap(True)
    guidance.setOpenExternalLinks(True)
    layout.addWidget(guidance)
    form = QFormLayout()
    fields = []
    for label, initial in (
        ("Factored Tension (kN)", "150"), ("Yield Strength (MPa)", "250"),
        ("Ultimate Strength (MPa)", "400"), ("Gross Area (mm²)", "1000"),
        ("Effective Net Area (mm²)", "700"),
    ):
        field = QLineEdit(initial, page)
        form.addRow(label, field)
        fields.append(field)
    gross_area, effective_area = fields[3:]
    catalog = QPushButton("Use AISC Catalog Gross Area", page)
    catalog.setToolTip("Load only the published gross area for a selected shape.")
    form.addRow(catalog)
    area_source = QLabel("Sample gross area. Select a catalog shape to use a published value.", page)
    area_source.setWordWrap(True)
    form.addRow(area_source)
    layout.addLayout(form)
    result = QLabel(page)
    result.setWordWrap(True)
    layout.addWidget(result)
    layout.addStretch()

    def calculate():
        try:
            values = [float(field.text()) for field in fields]
            yielding, rupture, ratio = academic_tension_unity(*values)
        except ValueError as error:
            result.setText(str(error) if all(field.text().strip() for field in fields)
                           else "Enter all five inputs to calculate a unity ratio.")
            return
        governs = ("Gross-section yielding" if yielding < rupture else
                   "Effective net-section rupture" if rupture < yielding else "Both tension checks")
        status = "PASS" if ratio <= 1 else "FAIL"
        result.setText(
            f"Gross-section yielding (0.90 × Fy × Ag)   {yielding:.6g} kN\n"
            f"Effective net-section rupture (0.75 × Fu × Ae)   {rupture:.6g} kN\n"
            f"Governing resistance   {min(yielding, rupture):.6g} kN ({governs})\n"
            f"Unity ratio   {ratio:.6g}   {status} for these two checks"
        )

    for field in fields:
        field.textChanged.connect(calculate)

    def choose_catalog_area():
        from reference_library import project_presets

        try:
            shapes = project_presets("sections.csv")
        except (OSError, ValueError) as error:
            QMessageBox.warning(page, "AISC Shape Catalog", str(error))
            return
        label, accepted = QInputDialog.getItem(
            page, "AISC Shape Catalog", "Shape", sorted(shapes), 0, True,
        )
        if not accepted:
            return
        if label not in shapes:
            QMessageBox.information(page, "AISC Shape Catalog", "Select a complete shape designation.")
            return
        gross_area.setText(f"{float(shapes[label]['area_m2']) * 1e6:.12g}")
        effective_area.clear()
        area_source.setText(f"AISC Shapes Database v16.0 · {label}. Enter this member’s effective net area.")
        effective_area.setFocus()

    catalog.clicked.connect(choose_catalog_area)
    gross_area.textEdited.connect(lambda _: area_source.setText("Gross area entered manually."))
    calculate()
    return page


def show_assessment(window):
    import bridge_core as core
    from bridge_app import MEMBERS, member_material_id, member_section_id
    from project_workspace import ProjectWorkspace, project_settings
    from result_envelope_dialog import SCOPES

    settings = project_settings(core.DATA_DIR).get("steel_assessment", {})
    system = getattr(window, "unit_system", METRIC)
    scenarios = window._result_scenarios() if window._analysis_state() == "current" else {}
    profiles = {}
    dialog = QDialog(window)
    dialog.setWindowTitle("Academic Steel Assessment")
    area = dialog.screen().availableGeometry()
    dialog.resize(min(1050, area.width() - 24), min(660, area.height() - 58))
    layout = QVBoxLayout(dialog)
    tabs = QTabWidget(dialog)
    applicability, details = QWidget(tabs), QWidget(tabs)
    applicability_layout, details_layout = QVBoxLayout(applicability), QVBoxLayout(details)
    tabs.addTab(applicability, "Applicability")
    reference_scroll = QScrollArea(tabs)
    reference_scroll.setWidgetResizable(True)
    reference_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    reference_scroll.setWidget(details)
    tabs.addTab(reference_scroll, "Reference and Demand")
    unity_scroll = QScrollArea(tabs)
    unity_scroll.setWidgetResizable(True)
    unity_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    unity_scroll.setWidget(academic_unity_example(unity_scroll))
    tabs.addTab(unity_scroll, "Unity Ratio Example")
    limitation = QLabel("The supplied references can be used for coursework. To show a bridge unity ratio, "
                        "STRUX needs applicable bridge provisions, a calculation implemented for the limit state, "
                        "and verified resistance inputs for the selected member.")
    limitation.setWordWrap(True)
    layout.addWidget(limitation)
    references = QLabel(
        'Philippine bridge reference: <a href="https://www.dpwh.gov.ph/dpwh/sites/default/files/webform/civil_works/advertisement/25a00289_plans.pdf#page=3">'
        'DPWH DGCS 2015, Volume 5 — road bridge example</a><br>'
        'Reference guidance: <a href="https://www.fhwa.dot.gov/bridge/structures/policy.cfm">'
        'FHWA Bridge Standards Notice</a> · '
        '<a href="https://www.fhwa.dot.gov/bridge/lrfd/us_ds1.cfm">FHWA Steel Girder Example</a>'
    )
    references.setWordWrap(True)
    references.setOpenExternalLinks(True)
    details_layout.addWidget(references)
    historical = QLabel(
        '<b>Forth Bridge reference model</b><br>'
        'The supplied Photo Refined archive matches the bundled reference across 861 node coordinates, '
        '2,008 member connections, and 16 support locations. It leaves material, section, and restraint '
        'assignments unspecified.<br><br>'
        'The historical design table reports 142 in² (91,612.72 mm²) of net area for '
        'the central girder bottom members. The original cantilever description identifies '
        'the principal tension members as built-up lattice girders. A connection and station '
        'mapping is needed before the historical net area can inform an effective net area '
        'or resistance for a STRUX member.<br>'
        '<a href="https://upload.wikimedia.org/wikipedia/commons/5/5c/'
        'The_Forth_bridge_%28microform%29_%28IA_cihm_00842%29.pdf#page=30">Historical design table</a> · '
        '<a href="https://www.electricscotland.com/history/transport/'
        'ExtractedConstructionForthRailBridge.pdf#page=54">Original cantilever description</a> · '
        '<a href="https://safety.networkrail.co.uk/wp-content/uploads/2022/01/'
        'NR-IM-Safety-Authorisation-Part-One-v6-January-17-2022.pdf#page=310">'
        'Network Rail assessment reference</a>'
    )
    historical.setWordWrap(True)
    historical.setOpenExternalLinks(True)
    details_layout.addWidget(historical)
    historical_stress = 6.2
    historical_ceiling = 30 / 4
    historical_ratio = historical_stress / historical_ceiling
    comparison = QLabel(
        '<b>Historical stress-to-ceiling comparison</b><br>'
        'Central girder bottom member · historical dead, live and wind loads.<br>'
        f'Published combined stress {historical_stress:g} tons/in². '
        f'Board of Trade ceiling using the specified minimum tensile strength '
        f'30 ÷ 4 = {historical_ceiling:g} tons/in².<br>'
        f'<b>Historical ratio {historical_ratio:.3f}</b> (6.2 ÷ 7.5). '
        'This checks the reported ceiling only. It uses the historical load case, '
        'and leaves fatigue, connections, current condition and STRUX member checks unevaluated.<br>'
        '<a href="https://upload.wikimedia.org/wikipedia/commons/5/5c/'
        'The_Forth_bridge_%28microform%29_%28IA_cihm_00842%29.pdf#page=31">Published stress table</a> · '
        '<a href="https://en.wikisource.org/wiki/The_Forth_Bridge/The_Steel">'
        'Westhofen’s original steel specification and ceiling</a> · '
        '<a href="https://www.networkrail.co.uk/wp-content/uploads/2026/01/'
        'Challenges-Issue-December-2025.pdf#page=17">Network Rail underbridge assessment reference</a>'
    )
    comparison.setWordWrap(True)
    comparison.setOpenExternalLinks(True)
    details_layout.addWidget(comparison)
    nscp = QLabel("NSCP 2015 Volume I covers buildings, towers, and other vertical structures. "
                  "STRUX lists it for academic reference.")
    nscp.setWordWrap(True)
    details_layout.addWidget(nscp)
    reference_settings = QSettings("Forth Bridge Project", "Cube Solver Rev 3")
    downloads = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DownloadLocation)
    default_pdf = Path(downloads) / "NSCP 2015.pdf"

    def open_nscp():
        path = Path(reference_settings.value("assessment/nscp_pdf", str(default_pdf), type=str))
        if not path.is_file():
            filename, _ = QFileDialog.getOpenFileName(dialog, "Locate NSCP 2015 PDF", downloads, "PDF Files (*.pdf)")
            if not filename:
                return
            path = Path(filename)
        if QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.resolve()))):
            reference_settings.setValue("assessment/nscp_pdf", str(path))
        else:
            QMessageBox.warning(dialog, "NSCP 2015 Reference", "The PDF could not be opened in the system viewer.")

    open_reference = QPushButton("Open NSCP 2015 PDF")
    open_reference.clicked.connect(open_nscp)
    details_layout.addWidget(open_reference, alignment=Qt.AlignmentFlag.AlignLeft)
    member = QComboBox(dialog)
    assignments = [(key, member_material_id(key), member_section_id(key)) for key, *_ in MEMBERS]
    member.addItems([key for key, _, _ in assignments])
    filters = QGridLayout()
    layout.addLayout(filters)
    material_filter, section_filter, status_filter = (QComboBox(dialog) for _ in range(3))
    for index, (picker, title, values) in enumerate((
        (material_filter, "All Materials", sorted({m for _, m, _ in assignments})),
        (section_filter, "All Sections", sorted({v for _, _, v in assignments})),
        (status_filter, "All Input Statuses", ("Insufficient information", "Provisional input")),
    )):
        picker.addItems([title, *values])
        filters.addWidget(picker, index // 2, index % 2)
    filters.addWidget(member, 1, 1)
    category = QComboBox(dialog)
    category.addItem("All Categories")
    from steel_assessment import REQUIRED
    category.addItems(REQUIRED)
    filters.addWidget(category, 2, 0)
    scope = QComboBox(dialog)
    scope.addItems([*SCOPES, 'Selected executed scenarios'])
    filters.addWidget(scope, 0, 2)
    selected_ids = QLineEdit(dialog)
    selected_ids.setPlaceholderText("Optional selection: case:4, combination:2")
    filters.addWidget(selected_ids, 1, 2)
    scenario = QComboBox(dialog)
    filters.addWidget(scenario, 2, 1)
    station = QComboBox(dialog)
    filters.addWidget(station, 2, 2)
    for picker in (category, scope, scenario, section_filter, status_filter):
        picker.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        picker.setMinimumContentsLength(12)
        picker.currentTextChanged.connect(picker.setToolTip)
        picker.setToolTip(picker.currentText())
    panels = QHBoxLayout()
    details_layout.addLayout(panels)
    details_layout.addStretch(1)
    values = {}
    for title, names in (
        ("Selected Member", ("Member", "Material", "Section", "Project")),
        ("Assessment Reference and Demand", ("Reference", "Edition", "Source", "Reference Status",
                                             "Analysis Revision", "Local Actions")),
    ):
        panel, body = card(title)
        rows = QFormLayout()
        for name in names:
            values[name] = paragraph("")
            values[name].setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
            rows.addRow(name, values[name])
        body.addLayout(rows)
        panels.addWidget(panel, 1)
    table = QTableWidget(dialog)
    window._configure_table(table, ("Category", "Reference Status", "Input Status", "Method Availability", "Required Information"))
    table.setWordWrap(True)
    table.setTextElideMode(Qt.TextElideMode.ElideNone)
    table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
    table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    table.setVerticalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
    table.setMinimumHeight(145)
    applicability_layout.addWidget(table, 1)
    layout.addWidget(tabs, 1)
    records = []
    def filter_members():
        previous = member.currentText()
        member.blockSignals(True)
        member.clear()
        candidates = settings.get("members", {})
        for key, material, section in assignments:
            status = "Provisional input" if candidates.get(key) else "Insufficient information"
            if all(picker.currentIndex() == 0 or picker.currentText() == value
                   for picker, value in ((material_filter, material), (section_filter, section),
                                         (status_filter, status))):
                member.addItem(key)
        if member.findText(previous) >= 0:
            member.setCurrentText(previous)
        member.blockSignals(False)
        refresh()

    def refresh():
        key = member.currentText()
        if not key:
            records.clear()
            table.setRowCount(0)
            station.clear()
            for label in values.values():
                label.setText("—")
            values["Member"].setText("No members match the selected filters.")
            return
        records[:] = [record for record in
                      audit_members([(key, member_material_id(key), member_section_id(key))], settings)
                      if category.currentIndex() == 0 or category.currentText() == record.category]
        table.setRowCount(len(records))
        for i, record in enumerate(records):
            for j, value in enumerate((record.category, record.status, record.input_status, record.method_status, record.missing)):
                table.setItem(i, j, QTableWidgetItem(value))
        previous = station.currentData()
        with QSignalBlocker(station):
            station.clear()
            profile = selected_profiles().get(key)
            if profile is not None:
                for x, side in zip(profile["stations"], profile["station_side"], strict=True):
                    label = f"{display_value(x, 'm', system):.8g} {display_unit('m', system)}"
                    station.addItem(f"{label} · {side.title()}" if side else label,
                                    (float(x), str(side)))
                for index in range(station.count()):
                    if station.itemData(index) == previous:
                        station.setCurrentIndex(index)
                        break
        update_detail()

    def demand():
        profile = selected_profiles().get(member.currentText())
        if profile is None or station.currentData() is None:
            return None
        return compatible_demand(profile, member.currentText(), *station.currentData(),
                                 metadata())

    def update_detail():
        key = member.currentText()
        if not key:
            return
        try:
            state = demand()
        except ValueError:
            state = None
        citation, reference_status = assessment_reference(settings, key)
        for name in ("Reference", "Edition", "Source"):
            values[name].setText(citation[name.lower()] or "Required for candidate citation")
        values["Reference Status"].setText(reference_status)
        values["Member"].setText(key)
        values["Material"].setText(member_material_id(key))
        values["Section"].setText(member_section_id(key))
        project_path = str(core.DATA_DIR)
        values["Project"].setToolTip(project_path)
        values["Project"].setText(project_path.replace(chr(92), chr(92) + chr(8203)).replace("/", "/" + chr(8203)))
        revision = str(state["analysis_revision"]) if state else ""
        values["Analysis Revision"].setToolTip(revision)
        values["Analysis Revision"].setText(revision[:12] if revision else "Unavailable")
        forces = display_demand(state, system)["forces"] if state else {}
        values["Local Actions"].setText(
            " · ".join(f"{label} {value:+.7g}" for label, value in forces.items())
            if forces else "Unavailable for the current selection."
        )

    def metadata():
        identity = scenario.currentData()
        if identity not in scenarios or window._analysis_state() != "current":
            raise ValueError("Select a current executed scenario.")
        name, _, factors = scenarios[identity]
        return {**window._result_provenance(), "scenario_type": identity[0],
                "scenario_id": identity[1], "scenario_name": name,
                "factors": json.dumps(factors, sort_keys=True), "executed": True}

    def selected_profiles():
        identity = scenario.currentData()
        if identity not in scenarios or window._analysis_state() != "current":
            return {}
        factors = scenarios[identity][2]
        existing = window._member_force_diagram_cache.get(tuple(factors.items()))
        key = member.currentText()
        if existing is not None and key in existing:
            return existing
        cache_key = (identity, key, window._result_provenance()["analysis_revision"])
        if cache_key not in profiles:
            u = sum(factor * window.results_by_case[key].displacements
                    for key, factor in factors.items())
            profiles.clear()
            profiles[cache_key] = window._member_force_results(u, factors, members={key})[1]
        return profiles[cache_key]

    def select_scope():
        label = scope.currentText()
        kinds = SCOPES.get(label)
        chosen = None
        if label == "Selected executed scenarios":
            chosen = {token.strip().lower() for token in selected_ids.text().split(",")}

        scenario.blockSignals(True)
        scenario.clear()
        for identity, (name, method, _) in scenarios.items():
            if (kinds is None or method in kinds) and (
                    chosen is None or f"{identity[0]}:{identity[1]}" in chosen):
                scenario.addItem(f"{identity[0]} {identity[1]} | {name}", identity)
        scenario.blockSignals(False)
        refresh()

    def edit_metadata():
        nonlocal settings
        from project_workspace import ASSESSMENT_LENGTHS, ASSESSMENT_TEXT
        fields = ", ".join(sorted(ASSESSMENT_LENGTHS | ASSESSMENT_TEXT))
        text, accepted = QInputDialog.getMultiLineText(
            dialog, "Edit project assessment metadata",
            "Record a candidate reference, edition and source for bridge review. "
            "Member fields under members: " + fields,
            json.dumps(settings, indent=2, ensure_ascii=False),
        )
        if not accepted:
            return
        try:
            core.require_current_database()
            workspace = ProjectWorkspace.open(core.DATA_DIR)
            workspace.save_assessment_settings(json.loads(text))
            core.DATABASE_FINGERPRINT = core.fingerprint(core.DATA_DIR)
            settings = workspace.settings.get("steel_assessment", {})
            filter_members()
        except (OSError, ValueError) as error:
            QMessageBox.warning(dialog, "Assessment metadata", str(error))

    def export():
        if not records:
            return
        path, _ = QFileDialog.getSaveFileName(dialog, "Export member applicability",
                                              "academic-assessment.csv", "CSV (*.csv)")
        if path:
            try:
                state = demand()
                core.require_current_database()
                if state is None:
                    project = window._result_provenance()
                    basis = {"project": project["project"], "model_revision": project["model_revision"],
                             "analysis_revision": "", "executed": False,
                             "validity": window._analysis_state()}
                else:
                    basis = metadata()
                provenance = {**basis, "scope": scope.currentText(),
                              "assessment_inputs": json.dumps(settings, sort_keys=True)}
                write_applicability_csv(path, records, provenance, state, system=system)
            except (OSError, ValueError) as error:
                QMessageBox.warning(dialog, "Assessment export", str(error))

    for picker in (material_filter, section_filter, status_filter):
        picker.currentIndexChanged.connect(filter_members)
    member.currentTextChanged.connect(refresh)
    category.currentTextChanged.connect(refresh)
    scope.currentTextChanged.connect(select_scope)
    selected_ids.editingFinished.connect(select_scope)
    scenario.currentIndexChanged.connect(refresh)
    edit = QPushButton("Edit Assessment Reference", dialog)
    edit.clicked.connect(edit_metadata)
    footer = QHBoxLayout()
    footer.addWidget(edit)
    footer.addStretch(1)
    station.currentIndexChanged.connect(update_detail)
    button = QPushButton("Export Member Applicability", dialog)
    button.clicked.connect(export)
    footer.addWidget(button)
    layout.addLayout(footer)
    select_scope()
    try:
        dialog.exec()
    finally:
        dialog.deleteLater()
