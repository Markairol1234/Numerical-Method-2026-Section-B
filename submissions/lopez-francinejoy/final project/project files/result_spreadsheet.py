"""Read-only Qt views of executed scenario results."""
import csv
import io

import numpy as np
from PyQt6.QtCore import QAbstractTableModel, QItemSelectionModel, QSignalBlocker, QSortFilterProxyModel, Qt
from PyQt6.QtWidgets import (
    QApplication, QComboBox, QDialog, QFileDialog, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QMessageBox, QPushButton, QTableView, QVBoxLayout,
)

import bridge_core as core
from bridge_results import MEMBER_FORCE_COMPONENTS, member_result_samples
from engineering_units import METRIC, display_header, display_rows
from inspection_tables import apply_spreadsheet_font, spreadsheet_numeric_font


FORCE_COLUMNS = ("N (kN)", "Vy (kN)", "Vz (kN)", "T (kN·m)", "My (kN·m)", "Mz (kN·m)")
NODAL = "Nodal Displacements"
SUPPORT = "Support Reactions"
ENDS = "Member End Forces"
STATIONS = "Member Station Results"
COLUMNS = {
    NODAL: ("Node", "UX (m)", "UY (m)", "UZ (m)", "RX (rad)", "RY (rad)", "RZ (rad)"),
    SUPPORT: ("Node", "FX (kN)", "FY (kN)", "FZ (kN)", "MX (kN·m)", "MY (kN·m)", "MZ (kN·m)"),
    ENDS: ("Member", "End", *FORCE_COLUMNS),
    STATIONS: ("Member", "Station (m)", "Side", *FORCE_COLUMNS,
               "UX (m)", "UY (m)", "UZ (m)", "Translation (m)", "Chord-relative deflection (m)"),
}


def result_rows(kind, window, displacements, reactions, factors, profiles=None, member=None):
    if kind == NODAL:
        for node in sorted(core.NODES):
            eqs = (window.model.dof_map[node, label] for label in ("DX", "DY", "DZ", "RX", "RY", "RZ"))
            yield (f"N{node}", *(float(displacements[eq]) if eq >= 0 else 0.0 for eq in eqs))
    elif kind == SUPPORT:
        for node, force in sorted(reactions.items()):
            moments = np.zeros(3)
            for case_id, factor in factors.items():
                moment = window.results_by_case[case_id].reaction_moments.get(node)
                if moment is not None:
                    moments += factor * moment
            yield (f"N{node}", *map(float, force), *map(float, moments))
    elif kind == ENDS:
        for key, profile in sorted(profiles.items()):
            actions = profile["force_inputs"][1]
            for end, row in (("i", actions[:6]), ("j", actions[6:])):
                yield (key, end, *map(float, row))
    else:
        profile = profiles[member]
        samples = member_result_samples(profile)
        for station, side, *row in zip(samples["stations_m"], samples["station_side"],
                *(samples[key] for key in MEMBER_FORCE_COMPONENTS), profile["global_translation_m"],
                samples["translation_m"], samples["chord_deflection_m"], strict=True):
            yield (member, float(station), str(side), *map(float, row[:6]),
                   *map(float, row[6]), float(row[7]), float(row[8]))


class ResultRows(QAbstractTableModel):
    columns = ()
    rows = ()

    def replace(self, columns, rows):
        self.beginResetModel()
        self.columns = columns
        self.rows = rows
        self.endResetModel()

    def rowCount(self, parent):
        return 0 if parent.isValid() else len(self.rows)

    def columnCount(self, parent):
        return 0 if parent.isValid() else len(self.columns)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        value = self.rows[index.row()][index.column()]
        if role == Qt.ItemDataRole.UserRole:
            return value
        if role == Qt.ItemDataRole.DisplayRole:
            return f"{value:.10g}" if isinstance(value, float) else value
        if isinstance(value, (int, float)):
            if role == Qt.ItemDataRole.FontRole:
                return spreadsheet_numeric_font()
            if role == Qt.ItemDataRole.TextAlignmentRole:
                return Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        return None

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            return self.columns[section]
        return super().headerData(section, orientation, role)


class ResultSpreadsheet(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.window = window
        self.snapshot = None
        self.metadata = {}
        self.setWindowTitle("Structural Result Spreadsheets")
        self.resize(1020, 580)
        self.kind = QComboBox()
        self.kind.addItems(COLUMNS)
        self.scenario = QComboBox()
        self.member = QComboBox()
        self.member.addItems([key for key, *_ in core.MEMBERS])
        self.search = QLineEdit()
        self.search.setPlaceholderText("Filter by Entity ID")
        self.identity = QLabel()
        self.identity.setWordWrap(True)
        self.identity.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.rows = ResultRows(self)
        self.proxy = QSortFilterProxyModel(self)
        self.proxy.setSourceModel(self.rows)
        self.proxy.setSortRole(Qt.ItemDataRole.UserRole)
        self.proxy.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.copy = QPushButton("Copy Rows")
        self.export = QPushButton("Export Filtered CSV")
        controls = QHBoxLayout()
        for widget in (self.kind, self.scenario, self.member):
            controls.addWidget(widget)
        filters = QHBoxLayout()
        for widget in (self.search, self.copy, self.export):
            filters.addWidget(widget)
        layout = QVBoxLayout(self)
        layout.addLayout(controls)
        layout.addLayout(filters)
        layout.addWidget(self.identity)
        self.table = QTableView(self)
        self.table.setModel(self.proxy)
        apply_spreadsheet_font(self.table)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().hide()
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        header.setResizeContentsPrecision(80)
        layout.addWidget(self.table, 1)
        self.table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self.table.setSortingEnabled(True)
        self.table.horizontalHeader().setTextElideMode(Qt.TextElideMode.ElideNone)
        self.kind.currentTextChanged.connect(self.reload)
        self.scenario.currentIndexChanged.connect(self.reload)
        self.member.currentIndexChanged.connect(self.reload)
        self.search.textChanged.connect(self.proxy.setFilterFixedString)
        self.search.textChanged.connect(self.table.scrollToTop)
        self.search.textChanged.connect(lambda: self.sync_entity(self.window._selected))
        self.copy.clicked.connect(self.copy_rows)
        self.export.clicked.connect(self.export_csv)
        self.table.clicked.connect(self.select_row)

    def reload(self):
        state = self.window._analysis_state()
        kind = self.kind.currentText()
        self.member.setVisible(kind == STATIONS)
        self.metadata = {}
        if self.snapshot is not self.window.analysis_results:
            self._end_key = None
            self._ends = None
        self.snapshot = self.window.analysis_results
        system = getattr(self.window, "unit_system", METRIC)
        self.rows.replace(tuple(display_header(header, system) for header in COLUMNS[kind]), ())
        self.copy.setEnabled(False)
        self.export.setEnabled(False)
        if state != "current":
            self.identity.setText(f"Analysis {state}. Run analysis to view current results.")
            return
        scenarios = self.window._result_scenarios()
        previous = self.scenario.currentData()
        case, combo = self.window._current()
        active = ("case", case.id) if case else ("combination", combo.id)
        with QSignalBlocker(self.scenario):
            self.scenario.clear()
            for key, (name, _, _) in scenarios.items():
                self.scenario.addItem(f"{key[1]} | {name}", key)
            selected = previous if previous in scenarios else active
            if selected in scenarios:
                self.scenario.setCurrentIndex(list(scenarios).index(selected))
        identity = self.scenario.currentData()
        if identity is None:
            self.identity.setText("No executed scenarios are available.")
            return
        try:
            metadata = self.window._selected_result_metadata(identity)
            displacements, reactions, factors, _ = self.window._selected_analysis_data(identity)
            profiles = None
            if kind in {ENDS, STATIONS}:
                key = tuple(factors.items())
                profiles = self.window._member_force_diagram_cache.get(key)
                if profiles is None:
                    requested = {self.member.currentText()} if kind == STATIONS else None
                    if requested is not None:
                        _, profiles = self.window._member_force_results(displacements, factors, members=requested)
                    else:
                        # The end-force sheet only retains the 12 computed end actions per member.
                        cache_key = (key, metadata["analysis_revision"])
                        if getattr(self, "_end_key", None) != cache_key:
                            _, recovered = self.window._member_force_results(displacements, factors)
                            self._ends = {member: {"force_inputs": (member, profile["force_inputs"][1])}
                                          for member, profile in recovered.items()}
                            self._end_key = cache_key
                        profiles = self._ends
            rows = tuple(result_rows(kind, self.window, displacements, reactions, factors,
                                     profiles, self.member.currentText()))
        except (ValueError, KeyError, np.linalg.LinAlgError) as error:
            self.identity.setText(str(error))
            return
        headers, presented = display_rows(COLUMNS[kind], rows, system)
        self.rows.replace(headers, presented)
        self.metadata = metadata
        self.copy.setEnabled(bool(rows))
        self.export.setEnabled(bool(rows))
        self.identity.setText(
            f"{metadata['project']} | {identity[0]} {identity[1]} | {metadata['scenario_name']}\n"
            f"Current | {system} | analysis {metadata['analysis_revision']} | factors {metadata['factors']}\n"
            + ("Local element end actions with local forces and moments signed at each node i and j." if kind == ENDS else
               "Signed internal forces in local member axes (N positive in tension). Global translations and sampled chord-relative deflection."
               if kind == STATIONS else "Global axes."))

    def refresh_if_changed(self):
        if (self.snapshot is not self.window.analysis_results or
                bool(self.metadata) != (self.window._analysis_state() == "current")):
            self.reload()

    def _require_current(self):
        if self.snapshot is not self.window.analysis_results or self.window._analysis_state() != "current":
            self.reload()
            return False
        return bool(self.metadata)

    def _write_rows(self, writer, indices):
        writer.writerow((*self.rows.columns, *self.metadata))
        for index in indices:
            row = self.proxy.mapToSource(index).row()
            writer.writerow((*self.rows.rows[row], *self.metadata.values()))

    def copy_rows(self):
        if self._require_current():
            out = io.StringIO()
            self._write_rows(csv.writer(out, delimiter="	"),
                             self.table.selectionModel().selectedRows())
            QApplication.clipboard().setText(out.getvalue())

    def write_csv(self, path):
        if not self._require_current():
            raise ValueError("Current executed results are required.")
        self.window._check_export_path(path)
        with open(path, "w", newline="", encoding="utf-8") as output:
            self._write_rows(csv.writer(output), (self.proxy.index(i, 0)
                                                 for i in range(self.proxy.rowCount())))

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export result spreadsheet", "", "CSV (*.csv)")
        if path:
            try:
                self.write_csv(path)
            except (OSError, ValueError) as error:
                QMessageBox.warning(self, "Export result spreadsheet", str(error))
            else:
                self.window.statusBar().showMessage(f"Result spreadsheet saved to {path}")

    def select_row(self, index):
        if self._require_current():
            value = self.rows.rows[self.proxy.mapToSource(index).row()][0]
            self.window._select_structural_entity(int(value[1:]) if value.startswith("N") else value)

    def sync_entity(self, entity):
        if entity is None:
            self.table.clearSelection()
            return
        # Keep a station view bound to the selected member, if applicable.
        if isinstance(entity, str) and self.kind.currentText() == STATIONS:
            self.member.setCurrentText(entity)
        key = entity if isinstance(entity, str) else f"N{entity}"
        for row, record in enumerate(self.rows.rows):
            if record[0] == key:
                index = self.proxy.mapFromSource(self.rows.index(row, 0))
                if index.isValid():
                    self.table.selectionModel().select(
                        index, QItemSelectionModel.SelectionFlag.ClearAndSelect |
                        QItemSelectionModel.SelectionFlag.Rows)
                    self.table.scrollTo(index)
                return
