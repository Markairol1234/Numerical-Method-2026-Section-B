"""Member inspection and analytical material quantities for the current project."""
import json
from pathlib import Path

from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtCore import QEvent, Qt, QSettings, QSortFilterProxyModel, QTimer
from PyQt6.QtWidgets import (
    QApplication, QAbstractItemView, QCheckBox, QComboBox, QDialog, QDialogButtonBox,
    QFileDialog, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget, QMenu, QMessageBox, QPushButton,
    QTableView, QTabWidget, QToolButton, QVBoxLayout, QWidget,
)

import bridge_core as core
import member_reporting as data
import detail_exports as output
from result_envelope_dialog import SCOPES
from result_spreadsheet import ResultRows
from member_report_overview import card, fields, overview, number, paragraph
from engineering_units import METRIC, display_unit, display_value, quantity_display
from inspection_tables import ReportPage, apply_spreadsheet_font


def button(layout, name, callback):
    widget = QPushButton(name)
    widget.setAutoDefault(False)
    widget.clicked.connect(callback)
    layout.addWidget(widget)
    return widget


class ReportRows(ResultRows):
    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        value = super().data(index, Qt.ItemDataRole.UserRole)
        if not index.isValid():
            return None
        if role == Qt.ItemDataRole.DisplayRole:
            return number(value)
        if role == Qt.ItemDataRole.ToolTipRole:
            return str(value) if value is not None else "Unavailable"
        if role == Qt.ItemDataRole.TextAlignmentRole and isinstance(value, (int, float)):
            return Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        return super().data(index, role)


def table(records, *, headers=None, paginate=False):
    view = QTableView()
    apply_spreadsheet_font(view)
    cols = list(dict.fromkeys(k for row in records for k in row))
    model = ReportRows(view) if headers is not None else ResultRows(view)
    model.replace([headers.get(key, key) for key in cols] if headers is not None else cols, [tuple(row.get(k) for k in cols) for row in records])
    proxy = QSortFilterProxyModel(view)
    proxy.setSourceModel(model)
    proxy.setSortRole(Qt.ItemDataRole.UserRole)
    if paginate:
        proxy = ReportPage(proxy, view)
    view.setModel(proxy)
    view.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    view.setSortingEnabled(True)
    view.sortByColumn(-1, Qt.SortOrder.AscendingOrder)
    view.resizeColumnsToContents()
    if headers is not None:
        view.horizontalHeader().setMinimumSectionSize(78)
        for column in range(proxy.columnCount()):
            header = proxy.headerData(column, Qt.Orientation.Horizontal)
            label_width = view.horizontalHeader().fontMetrics().horizontalAdvance(str(header)) + 28
            view.setColumnWidth(column, max(label_width, min(230, max(90, view.columnWidth(column) + 12))))

        def copy_values():
            from csv import writer
            from io import StringIO
            stream = StringIO()
            tsv = writer(stream, delimiter="\t")
            tsv.writerow(model.columns)
            for row in sorted(index.row() for index in view.selectionModel().selectedRows()):
                tsv.writerow(proxy.index(row, c).data(Qt.ItemDataRole.UserRole) for c in range(proxy.columnCount()))
            QApplication.clipboard().setText(stream.getvalue())
        shortcut = QShortcut(QKeySequence.StandardKey.Copy, view)
        shortcut.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        shortcut.activated.connect(copy_values)
        view.setToolTip("Select rows and press Ctrl+C to copy full-precision values with headers.")
    return view


def quantity_summary(snapshot, visible, subtotal, system):
    tabs = QTabWidget()
    page = QWidget()
    layout = QVBoxLayout(page)
    tabs.addTab(page, "Project Totals")
    complete = snapshot["total"]
    metrics = (
        ("Total Members", "pieces", None, len(snapshot["rows"]), len(visible)),
        ("Total Pieces", "pieces", None, complete["pieces"], subtotal["pieces"]),
        ("Total Length", "length_m", "m", complete["length_m"], subtotal["length_m"]),
        ("Total Volume", "volume_m3", "m³", complete["volume_m3"], subtotal["volume_m3"]),
        ("Total Mass", "mass_kg", "kg", complete["mass_kg"], subtotal["mass_kg"]),
        ("Total Weight", "weight_kN", "kN", complete["weight_kN"], subtotal["weight_kN"]),
        ("Materials", None, None, len({r["material_id"] for r in snapshot["rows"] if r["material_id"]}),
         len({r["material_id"] for r in visible if r["material_id"]})),
        ("Sections", None, None, len({r["section_id"] for r in snapshot["rows"] if r["section_id"]}),
         len({r["section_id"] for r in visible if r["section_id"]})),
        ("Unavailable Records", "unavailable_rows", None, complete["unavailable_rows"], subtotal["unavailable_rows"]),
        ("Completion Status", "status", None, complete["status"], subtotal["status"]),
    )

    def show(value, unit=None):
        if value is None:
            return "Unavailable"
        if unit:
            return f"{display_value(value, unit, system):,.3f} {display_unit(unit, system)}"
        return f"{value:,}" if isinstance(value, int) else str(value)

    comparison, body = card("Complete Project and Filtered Scope")
    grid = QGridLayout()
    for column, label in enumerate(("Quantity", "Complete Project", "Filtered Scope", "Share")):
        grid.addWidget(paragraph(label), 0, column)
    for row, (label, key, unit, total, filtered) in enumerate(metrics, 1):
        share = (f"{filtered / total:.1%}" if key not in ("status", "unavailable_rows")
                 and total and filtered is not None else "—")
        for column, text in enumerate((label, show(total, unit), show(filtered, unit), share)):
            grid.addWidget(paragraph(text), row, column)
    body.addLayout(grid)
    layout.addWidget(comparison)
    layout.addStretch()
    page = QWidget()
    layout = QVBoxLayout(page)
    tabs.addTab(page, "C1 Reconciliation")
    reconciliation, body = card("C1 Self-Weight Reconciliation")
    relative = snapshot["relative_difference"]
    fields(body, [
        ("Calculated Material Weight", show(complete["weight_kN"], "kN")),
        ("C1 Self-Weight Magnitude", show(snapshot["c1_mag_kN"], "kN")),
        ("Self-Weight Factor", number(snapshot["self_weight_factor"])),
        ("Absolute Difference", "Unavailable" if snapshot["difference_kN"] is None else
         f"{display_value(snapshot['difference_kN'], 'kN', system):.3g} {display_unit('kN', system)}"),
        ("Relative Difference", f"{relative * 100:.3g}%" if relative is not None else "Unavailable"),
        ("Acceptance Tolerance", "Unspecified"),
        ("Status", "Comparison available" if snapshot["difference_kN"] is not None else "Incomplete"),
    ])
    layout.addWidget(reconciliation)
    layout.addWidget(paragraph(snapshot["scope"] + "\nMass is derived from nominal unit weight using standard gravity."))
    layout.addStretch()
    return tabs


def clear_tabs(tabs):
    while tabs.count():
        widget = tabs.widget(0)
        tabs.removeTab(0)
        widget.deleteLater()


class ReportDialog(QDialog):
    def __init__(self, window, title):
        super().__init__(window)
        self.window = window
        self.setWindowTitle(title)
        self.resize(1000, 740)
        self.layout_box = QVBoxLayout(self)
        self.controls = QHBoxLayout()
        self.layout_box.addLayout(self.controls)
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.layout_box.addWidget(self.status)
        self.tabs = QTabWidget()
        self.layout_box.addWidget(self.tabs)
        self.footer = QHBoxLayout()
        self.layout_box.addLayout(self.footer)

    def enable_table_paging(self):
        navigation = QHBoxLayout()
        self.layout_box.insertLayout(self.layout_box.indexOf(self.tabs) + 1, navigation)
        self.previous_page = button(navigation, "Previous Rows", lambda: self.move_page(-1))
        self.next_page = button(navigation, "Next Rows", lambda: self.move_page(1))
        self.page_status = QLabel()
        navigation.addWidget(self.page_status)
        navigation.addStretch()
        self.more_columns = button(navigation, "Next Columns", self.next_columns)
        self.columns = QToolButton()
        self.columns.setText("Columns")
        self.columns.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.column_menu = QMenu(self.columns)
        self.column_menu.aboutToShow.connect(self.update_column_menu)
        self.columns.setMenu(self.column_menu)
        navigation.addWidget(self.columns)
        self.hidden_columns = {}
        self.column_pages = {}
        self.fit_timer = QTimer(self)
        self.fit_timer.setSingleShot(True)
        self.fit_timer.timeout.connect(self.update_paging)
        self.tabs.currentChanged.connect(self.update_paging)
        self.update_paging()

    def prepare_paged_table(self, view):
        view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        view.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        view.verticalHeader().hide()
        view.horizontalHeader().setTextElideMode(Qt.TextElideMode.ElideNone)
        view.report_column_widths = [view.columnWidth(c) for c in range(view.model().columnCount())]
        view.viewport().installEventFilter(self)
        return view

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.Resize:
            self.fit_timer.start(0)
        return super().eventFilter(watched, event)

    def fit_table(self, view, model, *, reveal_column=None):
        row_size = max(1, view.viewport().height() // view.verticalHeader().defaultSectionSize())
        if model.size != row_size:
            first_row = model.page * model.size
            model.size = row_size
            model.set_page(first_row // row_size)
            view.scrollToTop()
        title = self.tabs.tabText(self.tabs.currentIndex())
        widths = view.report_column_widths
        hidden = self.hidden_columns.get(title, set())
        groups = [[]]
        if widths:
            remaining = max(0, view.viewport().width() - widths[0])
            used = 0
            for column in range(1, len(widths)):
                if column in hidden:
                    continue
                if groups[-1] and used + widths[column] > remaining:
                    groups.append([])
                    used = 0
                groups[-1].append(column)
                used += widths[column]
        page = self.column_pages.get(title, 0) % len(groups)
        if reveal_column:
            page = next(i for i, columns in enumerate(groups) if reveal_column in columns)
        self.column_pages[title] = page
        for column in range(1, len(widths)):
            view.setColumnHidden(column, column not in groups[page])
        self.more_columns.setVisible(len(groups) > 1)
        self.more_columns.setText(f"Columns {page + 1}/{len(groups)}  ›")
        self.more_columns.setToolTip("Show the next set of columns")

    def next_columns(self):
        title = self.tabs.tabText(self.tabs.currentIndex())
        self.column_pages[title] = self.column_pages.get(title, 0) + 1
        self.update_paging()

    def update_paging(self, *_):
        view = self.tabs.currentWidget()
        model = view.model() if isinstance(view, QTableView) and isinstance(view.model(), ReportPage) else None
        self.columns.setVisible(model is not None)
        self.previous_page.setVisible(model is not None)
        self.next_page.setVisible(model is not None)
        self.page_status.setVisible(model is not None)
        self.more_columns.hide()
        if model is not None:
            self.fit_table(view, model)
            total = model.sourceModel().rowCount()
            start = model.page * model.size
            self.previous_page.setEnabled(start > 0)
            self.next_page.setEnabled(start + model.size < total)
            self.page_status.setText(f"{start + 1:,}–{start + model.rowCount():,} of {total:,} rows" if total else "0 rows")

    def move_page(self, direction):
        view = self.tabs.currentWidget()
        model = view.model()
        model.set_page(model.page + direction)
        view.clearSelection()
        view.scrollToTop()
        self.update_paging()

    def update_column_menu(self):
        self.column_menu.clear()
        view = self.tabs.currentWidget()
        title = self.tabs.tabText(self.tabs.currentIndex())
        model = view.model()
        for column in range(model.columnCount()):
            action = self.column_menu.addAction(str(model.headerData(column, Qt.Orientation.Horizontal)))
            action.setCheckable(True)
            action.setChecked(column not in self.hidden_columns.get(title, ()))
            if column == 0:
                action.setEnabled(False)
            else:
                action.toggled.connect(lambda shown, col=column: self.set_column_visible(title, col, shown))

    def set_column_visible(self, title, column, shown):
        hidden = self.hidden_columns.setdefault(title, set())
        if shown:
            hidden.discard(column)
        else:
            hidden.add(column)
        self.update_paging()

    def showEvent(self, event):
        super().showEvent(event)
        bounds = self.screen().availableGeometry()
        self.resize(min(self.width(), bounds.width()-12), min(self.height(), bounds.height()-50))

    def save(self, suffix, writer):
        path, _ = QFileDialog.getSaveFileName(self, "Choose a new output file", "", f"{suffix.upper()} (*.{suffix})")
        if not path:
            return
        if not Path(path).suffix:
            path += "."+suffix
        try:
            self.ensure_current()
            writer(path)
        except (ValueError, OSError, RuntimeError) as error:
            QMessageBox.warning(self, "Export unavailable", str(error))


class MemberDialog(ReportDialog):
    def __init__(self, window, member):
        super().__init__(window, "Member Detail Report")
        area = self.screen().availableGeometry()
        self.resize(min(1000, area.width() - 24), min(690, area.height() - 64))
        self.setSizeGripEnabled(True)
        self.member = QComboBox()
        self.member.setEditable(True)
        self.member.setMinimumContentsLength(7)
        self.member.setAccessibleName('Member ID')
        self.member.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.member.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.member.addItems([m for m, _, _ in core.MEMBERS])
        self.member.setCurrentIndex(self.member.findText(member))
        self.controls.addWidget(QLabel("Member"))
        self.previous = button(self.controls, "Previous", lambda: self.step(-1))
        self.member.setMaximumWidth(165)
        self.controls.addWidget(self.member)
        self.next = button(self.controls, "Next", lambda: self.step(1))
        self.scenario = QComboBox()
        self.scenario.setAccessibleName('Executed scenario')
        self.scenario.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.scenario.setMinimumContentsLength(10)
        self.scenario.currentTextChanged.connect(self.scenario.setToolTip)
        self.heading = QLabel()
        self.heading.setTextFormat(Qt.TextFormat.PlainText)
        self.heading.setWordWrap(True)
        self.heading.setStyleSheet("font-size: 17pt; font-weight: 600; padding: 5px;")
        self.layout_box.insertWidget(0, self.heading)
        self.rebuild_scenarios()
        self.scope = QComboBox()
        self.scope.setAccessibleName('Envelope scope')
        self.scope.addItems(["Selected Scenario", *SCOPES, "Choose Scenarios…"])
        self.scenario_controls = QWidget(self)
        scenario_row = QHBoxLayout(self.scenario_controls)
        scenario_row.setContentsMargins(0, 0, 0, 0)
        self.layout_box.insertWidget(2, self.scenario_controls)
        self.scenario_controls.setVisible(self.scenario.count() > 0)
        scenario_row.addWidget(QLabel("Scenario"))
        scenario_row.addWidget(self.scenario, 1)
        scenario_row.addWidget(QLabel("Scope"))
        self.scope.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.scope.setMinimumContentsLength(14)
        self.scope.currentTextChanged.connect(self.scope.setToolTip)
        self.scope.setToolTip(self.scope.currentText())
        scenario_row.addWidget(self.scope)
        self.enable_table_paging()
        self.layout_box.setStretchFactor(self.tabs, 1)
        self.include = QCheckBox("Add to Full Report")
        self.include.setToolTip('Remember this member for the future comprehensive report.')
        self.controls.addStretch(1)
        self.controls.addWidget(self.include)
        self.settings = QSettings("Forth Bridge Project", "Cube Solver Rev 3")
        self.pref_key = report_selection_key(core.DATA_DIR)
        self.include.toggled.connect(self.mark)
        self.export_kind = QComboBox()
        self.export_kind.addItems(["Individual PDF", "Station CSV", "Extrema CSV", "Envelope CSV", "Translation Envelope CSV"])
        self.export_kind.setAccessibleName("Export Format")
        self.footer.addWidget(self.export_kind)
        self.export_button = button(self.footer,"Export…",self.export)
        self.footer.addStretch()
        button(self.footer, "Select in Model", self.select_in_model)
        button(self.footer,"Close",self.accept)
        self.selected_scope = []
        self.member.activated.connect(self.refresh)
        self.member.lineEdit().editingFinished.connect(self.finish_member_entry)
        self.scenario.currentIndexChanged.connect(self.refresh)
        self.scope.currentIndexChanged.connect(self.choose_scope)
        self.reload_guard = QTimer(self)
        self.reload_guard.timeout.connect(self.guard)
        self.reload_guard.start(750)
        self.refresh()

    def select_in_model(self):
        key = self.member.currentText()
        if key in core.MEMBER_GROUPS:
            self.window.tabs.setCurrentWidget(self.window.tab_model)
            self.window._select_structural_entity(key)
            self.window.activateWindow()

    def finish_member_entry(self):
        key = self.member.currentText().strip().upper()
        index = self.member.findText(key)
        if index >= 0 and (not self.detail or self.detail["geometry"]["member"] != key):
            self.member.setCurrentIndex(index)
            self.refresh()
        elif index < 0:
            self.refresh()

    def choose_scope(self):
        if self.scope.currentText() == "Choose Scenarios…":
            dlg = QDialog(self)
            dlg.setWindowTitle("Select Executed Scenarios")
            box = QVBoxLayout(dlg)
            choices = QListWidget()
            choices.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)
            keys = list(self.window._result_scenarios())
            for key in keys:
                choices.addItem(f"{key[0]} {key[1]} · {self.window._result_scenarios()[key][0]}")
            box.addWidget(choices)
            actions = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
            actions.accepted.connect(dlg.accept)
            actions.rejected.connect(dlg.reject)
            box.addWidget(actions)
            self.selected_scope = [keys[i.row()] for i in choices.selectedIndexes()] if dlg.exec() else []
        self.refresh()

    def mark(self, checked):
        settings = self.settings
        members = set(included_report_members(core.DATA_DIR, core.MEMBER_GROUPS, settings=settings))
        member = self.member.currentText()
        if checked and member in core.MEMBER_GROUPS:
            members.add(member)
        else:
            members.discard(member)
        settings.setValue(self.pref_key, sorted(members))

    def step(self, direction):
        index = self.member.currentIndex() + direction
        if 0 <= index < self.member.count():
            self.member.setCurrentIndex(index)
            self.refresh()

    def guard(self):
        if not self.isVisible():
            return
        state = self.window._analysis_state()
        if state != self.last_state or self.last_analysis is not self.window.analysis_results:
            self.rebuild_scenarios()
            self.refresh()

    def rebuild_scenarios(self):
        selected = self.scenario.currentData()
        if selected is None:
            case, combo = self.window._current()
            selected = ("case", case.id) if case else ("combination", combo.id)
        self.scenario.blockSignals(True)
        self.scenario.clear()
        if self.window._analysis_state() == "current":
            for identity, (name, _, _) in self.window._result_scenarios().items():
                self.scenario.addItem(f"{identity[0].capitalize()} {identity[1]} · {name}", identity)
            index = next((i for i in range(self.scenario.count()) if self.scenario.itemData(i) == selected), 0)
            self.scenario.setCurrentIndex(index)
        self.scenario.setPlaceholderText("No Executed Scenario")
        self.scenario.setEnabled(self.scenario.count() > 0)
        if hasattr(self, "scenario_controls"):
            self.scenario_controls.setVisible(self.scenario.count() > 0)
        self.scenario.setToolTip(self.scenario.currentText() or self.scenario.placeholderText())
        self.scenario.blockSignals(False)

    def ensure_current(self):
        if not self.detail or self.window._analysis_state() != "current" or self.window._result_provenance() != self.revision:
            raise ValueError("Member results have changed. Reopen the report for current results.")

    def refresh(self):
        clear_tabs(self.tabs)
        self.last_state = self.window._analysis_state()
        self.last_analysis = self.window.analysis_results
        self.detail = None
        self.envelope = []
        self.export_button.setEnabled(False)
        self.include.setEnabled(False)
        key = self.member.currentText()
        if key not in core.MEMBER_GROUPS:
            self.status.setText("Select a member from the project list.")
            return
        self.previous.setEnabled(self.member.currentIndex() > 0)
        self.next.setEnabled(self.member.currentIndex()+1 < self.member.count())
        self.include.blockSignals(True)
        self.include.setChecked(key in included_report_members(core.DATA_DIR, core.MEMBER_GROUPS, settings=self.settings))
        self.include.blockSignals(False)
        try:
            geo = data.member_geometry(key)
            self.include.setEnabled(True)
            self.window._select_structural_entity(key)
            project = data.project_settings(core.DATA_DIR)["name"]
            self.heading.setText(f"Member {key}")
            self.setWindowTitle(f"Member Detail Report · {key}")
            group = geo["group"].replace("_", " ").title()
            context = f"{group} · {project} · {self.member.currentIndex()+1} of {self.member.count()}"
            state = self.window._analysis_state()
            self.status.setText(f"{context} · Analysis {state}")
            if state != "current" or self.scenario.currentIndex() < 0:
                self.show_overview(geo, None, (), "", state)
                return
            self.revision = self.window._result_provenance()
            detail = data.member_detail(self.window, key, self.scenario.currentData())
            scope = self.scope.currentText()
            self.scope_meta = {"scope":scope}
            if self.scope.currentIndex():
                scenarios = self.window._result_scenarios()
                if scope == "Choose Scenarios…":
                    ids = [identity for identity in self.selected_scope if identity in scenarios]
                else:
                    methods = SCOPES[scope]
                    ids = [k for k,v in scenarios.items() if methods is None or v[1] in methods]
                    if scope == "All combinations":
                        ids = [k for k in scenarios if k[0] == "combination"]
                self.scope_meta["included_scenarios"] = [dict(type=k[0], id=k[1], name=scenarios[k][0], factors=scenarios[k][2]) for k in ids]
                if ids:
                    self.envelope = output.envelope_rows(data.member_envelope(
                        self.window, key, ids, include_translations=True))
                else:
                    context += " · No executed scenarios in this scope"
            self.show_overview(geo, detail, self.envelope, scope, state)
            self.tabs.setCurrentIndex(0)
            system = getattr(self.window, "unit_system", METRIC)
            station_label = f"Station ({display_unit('m', system)})"
            self.tabs.addTab(self.prepare_paged_table(table(output.member_result_rows(detail["stations"], system), headers={
                key: output.display_header(label, system) for key, label in output.LABELS.items()
            } | {
                "station_m": station_label, "fraction": "Station Fraction", "side": "Side",
            }, paginate=True)), "Stations")
            self.tabs.addTab(self.prepare_paged_table(table(output.member_result_rows(detail["extrema"], system), headers={
                "component": "Quantity", "extremum": "Extremum", "signed_value": "Signed Value",
                "station_m": station_label, "side": "Side", "method": "Recovery Method",
            }, paginate=True)), "Extrema")
            if self.envelope:
                self.tabs.addTab(self.prepare_paged_table(table(output.member_result_rows(self.envelope, system), headers={
                    "station_m": station_label, "fraction": "Station Fraction", "side": "Side",
                    "component": "Quantity", "min": "Signed Minimum", "max": "Signed Maximum",
                    "min_scenario_type": "Min Scenario Type", "max_scenario_type": "Max Scenario Type",
                    "min_scenario_id": "Min Scenario ID", "max_scenario_id": "Max Scenario ID",
                    "min_state": "Min Compatible Actions", "max_state": "Max Compatible Actions",
                }, paginate=True)), "Envelope")
            self.status.setText(f"{context} · Analysis Current")
            self.detail = detail
            self.export_button.setEnabled(True)
            for index in (3, 4):
                self.export_kind.model().item(index).setEnabled(bool(self.envelope))
            if not self.envelope and self.export_kind.currentIndex() in (3, 4):
                self.export_kind.setCurrentIndex(0)
        except (ValueError, KeyError, RuntimeError) as exc:
            self.status.setText(str(exc))

    def show_overview(self, geo, detail, envelope, scope, state):
        sections = [("geometry", "Overview"), ("properties", "Properties")]
        if detail:
            sections.append(("response", "Response"))
        for section, label in sections:
            page = overview(geo, detail, envelope, scope, state, section=section,
                            scope_metadata=self.scope_meta if envelope else None,
                            system=getattr(self.window, "unit_system", METRIC))
            self.tabs.addTab(page, label)

    def export(self):
        kind = self.export_kind.currentText()
        system = getattr(self.window, "unit_system", METRIC)
        if kind == "Individual PDF":
            self.save("pdf", lambda path: output.write_pdf(path, lambda pdf: output.member_pdf(
                pdf, self.detail, self.envelope, self.scope.currentText(), scope_metadata=self.scope_meta,
                system=system)))
        else:
            if kind in ("Envelope CSV", "Translation Envelope CSV"):
                components = data.TRANSLATION_COMPONENTS if kind.startswith("Translation") else data.MEMBER_FORCE_COMPONENTS
                rows = [row for row in self.envelope if row["component"] in components]
            else:
                rows = self.detail["stations" if kind == "Station CSV" else "extrema"]
            meta = self.detail["metadata"] | {"node_i":self.detail["geometry"]["node_i"],"node_j":self.detail["geometry"]["node_j"],
                    "material_id":self.detail["geometry"]["material_id"],"section_id":self.detail["geometry"]["section_id"],
                    "local_displacement":f"sampled total local translation ({display_unit('mm', system)})",
                    "assessment":"Academic; resistance unavailable"}
            if kind in ("Envelope CSV", "Translation Envelope CSV"):
                meta = {k:v for k,v in meta.items() if k not in ("scenario_id","scenario_type","scenario_name","method","factors")}
                meta.update(self.scope_meta)
            self.save("csv", lambda path: output.write_csv(
                path, meta, output.member_result_rows(rows, system, export=True)))


class QuantityDialog(ReportDialog):
    column_labels = {
        "member": "Member ID", "material_id": "Material ID", "section_id": "Section ID",
        "node_i": "Start Node", "node_j": "End Node", "unavailable_rows": "Unavailable Records",
        "length_m": "Length (m)", "length_ft": "Length (ft)",
        "area_m2": "Area (m²)", "area_in2": "Area (in²)",
        "unit_weight_kN_m3": "Unit Weight (kN/m³)", "unit_weight_pcf": "Unit Weight (pcf)",
        "volume_m3": "Volume (m³)", "volume_ft3": "Volume (ft³)",
        "mass_kg": "Mass (kg)", "mass_lb": "Mass (lb)",
        "weight_kN": "Weight (kN)", "weight_kip": "Weight (kip)",
        "pieces": "Pieces", "material": "Material", "section": "Section",
        "group": "Group", "status": "Status",
    }

    def __init__(self, window):
        super().__init__(window, "Material Take-Off")
        self.unit_system = getattr(window, "unit_system", METRIC)
        self.snapshot = data.takeoff(window)
        self.setWindowTitle(f"Material Take-Off · {Path(self.snapshot['project']).name}")
        self.material = QComboBox()
        self.section = QComboBox()
        self.group = QComboBox()
        self.filters = ((self.material, "material_id", "All Materials"),
                        (self.section, "section_id", "All Sections"), (self.group, "group", "All Groups"))
        for widget, key, title in self.filters:
            widget.addItem(title, None)
            for item in sorted({r[key] for r in self.snapshot["rows"] if r[key]}):
                widget.addItem(item,item)
            self.controls.addWidget(widget)
            widget.currentIndexChanged.connect(self.filter)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Find Member ID")
        self.controls.addWidget(self.search)
        self.search.textChanged.connect(self.filter)
        button(self.controls,"Clear Filters",self.clear)
        self.enable_table_paging()
        button(self.footer,"Copy Rows",self.copy)
        button(self.footer,"Show Group Members",self.inspect)
        button(self.footer,"Select in Model",self.select_model)
        self.footer.addStretch()
        exports = QHBoxLayout()
        self.layout_box.addLayout(exports)
        exports.addStretch()
        self.export_kind = QComboBox()
        self.export_kind.addItems(["Grouped CSV","Detailed CSV","Summary PDF"])
        exports.addWidget(self.export_kind)
        button(exports,"Export Filtered…",self.export)
        button(exports,"Close",self.accept)
        self.filter()
        self.revision_timer = QTimer(self)
        self.revision_timer.timeout.connect(self.check_revision)
        self.revision_timer.start(1000)

    def check_revision(self):
        if not self.isVisible():
            return
        try:
            if self.window._result_provenance()["model_revision"] != self.snapshot["model_revision"]:
                self.snapshot = data.takeoff(self.window)
                for widget, key, _ in self.filters:
                    old = widget.currentData()
                    widget.blockSignals(True)
                    while widget.count() > 1:
                        widget.removeItem(1)
                    for identifier in sorted({r[key] for r in self.snapshot["rows"] if r[key]}):
                        widget.addItem(identifier, identifier)
                    widget.setCurrentIndex(max(0, widget.findData(old)))
                    widget.blockSignals(False)
                self.filter()
        except (OSError, ValueError) as exc:
            clear_tabs(self.tabs)
            self.status.setText(str(exc))

    def ensure_current(self):
        if self.window._result_provenance()["model_revision"] != self.snapshot["model_revision"]:
            raise ValueError("The project has changed. Reopen the quantity report.")

    def clear(self):
        for widget, _, _ in self.filters:
            widget.setCurrentIndex(0)
        self.search.clear()

    def filter(self):
        index = self.tabs.currentIndex()
        clear_tabs(self.tabs)
        self.visible = [r for r in self.snapshot["rows"]
                        if all(widget.currentData() in (None, r[key]) for widget, key, _ in self.filters)
                        and self.search.text().lower() in r["member"].lower()]
        self.groups = data.grouped(self.visible)
        for title, rows in (("Materials and Sections",self.groups),("Members",self.visible),
                            ("Material Subtotals",data.grouped(self.visible,("material_id",)))):
            view = table([quantity_display(row, self.unit_system) for row in rows],
                         headers=self.column_labels, paginate=True)
            self.prepare_paged_table(view)
            self.tabs.addTab(view, title)
        subtotal = data.totals(self.visible)
        self.tabs.addTab(quantity_summary(self.snapshot, self.visible, subtotal, self.unit_system),
                         "Totals and Reconciliation")
        self.tabs.setCurrentIndex(max(index,0))
        self.update_paging()
        weight = subtotal["weight_kN"]
        weight_text = number(display_value(weight, "kN", self.unit_system)) if weight is not None else "Unavailable"
        self.status.setText(f"Members Shown: {subtotal['pieces']:,} of {self.snapshot['total']['pieces']:,} · "
                            f"Filtered Weight: {weight_text} {display_unit('kN', self.unit_system)} · {subtotal['status']}")
        self.status.setToolTip(str(self.snapshot["project"]))

    def copy(self):
        view = self.tabs.currentWidget()
        if isinstance(view,QTableView):
            model = view.model()
            selected = view.selectionModel().selectedRows()
            if selected:
                cols = range(model.columnCount())
                rows = [[model.headerData(c,Qt.Orientation.Horizontal) for c in cols]]
                rows.extend([model.index(i.row(),c).data(Qt.ItemDataRole.UserRole) for c in cols] for i in selected)
                QApplication.clipboard().setText("\n".join("\t".join("" if v is None else str(v) for v in r) for r in rows))

    def select_model(self):
        view = self.tabs.currentWidget()
        if not isinstance(view, QTableView) or not view.currentIndex().isValid():
            return
        source = view.model().original_row(view.currentIndex())
        tab = self.tabs.currentIndex()
        if tab == 1:
            members = [self.visible[source]["member"]]
        else:
            row = (self.groups if tab == 0 else data.grouped(self.visible, ("material_id",)))[source]
            members = [r["member"] for r in self.visible if r["material_id"] == row["material_id"]
                       and (tab != 0 or r["section_id"] == row["section_id"])]
        try:
            self.ensure_current()
            core.require_current_database()
        except ValueError as exc:
            QMessageBox.warning(self, "Refresh Project", str(exc))
            return
        self.window._show_quantity_members(members)
        self.accept()

    def inspect(self):
        view = self.tabs.currentWidget()
        if not isinstance(view,QTableView) or not view.currentIndex().isValid():
            return
        source = view.model().original_row(view.currentIndex())
        if self.tabs.currentIndex() == 1:
            self.select_model()
        elif self.tabs.currentIndex() in (0,2):
            row = (self.groups if self.tabs.currentIndex()==0 else data.grouped(self.visible,("material_id",)))[source]
            self.material.setCurrentIndex(self.material.findData(row["material_id"]))
            if "section_id" in row:
                self.section.setCurrentIndex(self.section.findData(row["section_id"]))
            self.tabs.setCurrentIndex(1)

    def export(self):
        meta = {k:self.snapshot[k] for k in ("project","model_revision","scope")}
        meta.update(material_filter=self.material.currentData(),section_filter=self.section.currentData(),member_filter=self.search.text())
        if self.group.currentData() is not None:
            meta["group_filter"] = self.group.currentData()
        kind = self.export_kind.currentText()
        if kind == "Summary PDF":
            self.save("pdf", lambda path: output.write_pdf(
                path, lambda pdf: output.quantity_pdf(pdf, self.snapshot, self.visible, system=self.unit_system)))
        else:
            rows = self.visible if kind == "Detailed CSV" else self.groups
            self.save("csv", lambda path: output.write_csv(path, meta, [quantity_display(row, self.unit_system) for row in rows]))


def report_selection_key(project):
    return "member-report/" + Path(project).resolve().as_posix()


def included_report_members(project, member_ids, *, settings=None):
    """Read project-specific saved member IDs, pruning members no longer in the model."""
    if settings is None:
        settings = QSettings("Forth Bridge Project", "Cube Solver Rev 3")
    key = report_selection_key(project)
    stored = settings.value(key, [], type=list)
    valid = tuple(sorted(set(stored).intersection(member_ids)))
    if list(valid) != stored:
        settings.setValue(key, list(valid))
    return valid


def open_member(window, *, member=None, identity=None, station=None):
    from PyQt6.QtWidgets import QInputDialog
    if member is not None and member not in core.MEMBER_GROUPS:
        return
    if identity is not None and (window._analysis_state() != "current"
                                 or identity not in window._result_scenarios()):
        raise ValueError("This executed scenario is unavailable. Run analysis and reopen the current results.")
    member = member if member is not None else window._selected
    if member not in core.MEMBER_GROUPS:
        member, ok = QInputDialog.getItem(window,"Member Detail Report","Select member",list(core.MEMBER_GROUPS),0,True)
        if not ok or member not in core.MEMBER_GROUPS:
            return
    dialog = getattr(window, "_member_report", None)
    if dialog is None:
        dialog = window._member_report = MemberDialog(window, member)
        dialog.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, True)
    else:
        dialog.rebuild_scenarios()
        dialog.member.setCurrentIndex(dialog.member.findText(member))
        dialog.refresh()
    if identity is not None:
        from PyQt6.QtCore import QSignalBlocker
        index = next((i for i in range(dialog.scenario.count())
                      if tuple(dialog.scenario.itemData(i)) == identity), -1)
        if index < 0:
            raise ValueError("The governing scenario is no longer available in the member report.")
        with QSignalBlocker(dialog.scenario), QSignalBlocker(dialog.scope):
            dialog.scenario.setCurrentIndex(index)
            dialog.scope.setCurrentIndex(0)
        dialog.refresh()
    if station is not None:
        select_report_station(dialog, *station)
    dialog.show()
    dialog.raise_()
    dialog.activateWindow()



def select_report_station(dialog, station, side, component, value):
    """Locate the same recovered station and side, preserving proxy sorting."""
    from math import isclose
    dialog.ensure_current()
    field = {"axial": "axial_kN", "shear_y": "shear_y_kN", "shear_z": "shear_z_kN",
             "torsion": "torsion_kNm", "moment_y": "moment_y_kNm", "moment_z": "moment_z_kNm"}.get(component, component)
    rows = dialog.detail["stations"]
    position = next((i for i, row in enumerate(rows)
                     if row["side"] == side and isclose(row["station_m"], station, rel_tol=0, abs_tol=1e-9)), None)
    if position is None:
        raise ValueError("This station and discontinuity side are unavailable in the current report.")
    record = rows[position]
    if field in record and not isclose(record[field], value, rel_tol=1e-8, abs_tol=1e-8):
        raise ValueError("The report value differs from the selected governor. Refresh the current results.")
    tab = next(i for i in range(dialog.tabs.count()) if dialog.tabs.tabText(i) == "Stations")
    view = dialog.tabs.widget(tab)
    proxy = view.model()
    sorted_model = proxy.sourceModel()
    source = sorted_model.sourceModel()
    column = list(rows[0]).index(field) if field in record else 0
    sorted_index = sorted_model.mapFromSource(source.index(position, column))
    dialog.tabs.setCurrentIndex(tab)
    dialog.hidden_columns.get("Stations", set()).discard(column)
    dialog.fit_table(view, proxy, reveal_column=column)
    proxy.set_page(sorted_index.row() // proxy.size)
    dialog.update_paging()
    target = proxy.mapFromSource(sorted_index)
    from PyQt6.QtWidgets import QAbstractItemView
    view.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectItems)
    view.setCurrentIndex(target)
    view.scrollTo(target, QAbstractItemView.ScrollHint.PositionAtCenter)
    view.setFocus()
    suffix = f" · {side}" if side else ""
    system = getattr(dialog.window, "unit_system", METRIC)
    label = output.display_header(output.LABELS.get(field, field), system)
    shown_station = display_value(station, "m", system)
    component_text = (
        f" · {label} {display_value(record[field], output.COMPONENT_UNITS[field], system):+.8g}"
        if field in output.COMPONENT_UNITS else ""
    )
    dialog.status.setText(f"{dialog.status.text()} · Station {shown_station:.10g} "
                          f"{display_unit('m', system)} ({record['fraction']:.6g} L)"
                          f" from I{suffix}{component_text}")



def open_takeoff(window):
    try:
        dialog = QuantityDialog(window)
    except (OSError,ValueError) as exc:
        QMessageBox.warning(window,"Material Take-Off",str(exc))
        return
    try:
        dialog.exec()
    finally:
        dialog.deleteLater()


def attach_member_menu(view, window, resolve):
    """Open the shared command for the entity under the context-menu pointer."""
    from PyQt6.QtWidgets import QMenu
    def choose(point):
        index = view.indexAt(point)
        member = resolve(index) if index.isValid() else None
        if member in core.MEMBER_GROUPS:
            view.selectRow(index.row())
            window._select_structural_entity(member)
            menu = QMenu(view)
            menu.addAction(window._workspace_actions["Member Detail Report"])
            menu.exec(view.viewport().mapToGlobal(point))
    view.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
    view.customContextMenuRequested.connect(choose)

