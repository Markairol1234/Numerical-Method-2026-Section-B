"""Results envelopes for executed scenarios of the current analysis."""
import csv
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from PyQt6.QtCore import QThread, Qt, pyqtSignal

from PyQt6.QtWidgets import (
    QComboBox, QDialog, QFileDialog, QFormLayout, QGridLayout, QHeaderView, QLabel, QLineEdit,
    QMessageBox, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout,
)

from project_workspace import check_export_destination
from engineering_units import ENGLISH, METRIC, display_header, display_value

SCOPES = {
    "Basic cases": {"Basic"}, "Strength (LRFD)": {"LRFD"},
    "Service (ASD)": {"ASD"}, "All combinations": {"LRFD", "ASD", "User"},
    "All executed scenarios": None,
}
HEADERS = ("Category", "Entity", "Component (units)", "Extremum", "Signed value",
           "Magnitude", "Scenario type", "Scenario ID", "Scenario name", "Factors",
           "Station (m)", "Fraction", "Side", "Compatible values")


def envelope_rows(data, scenarios):
    for category, entities in data.items():
        for entity, components in entities.items():
            for component, extrema in components.items():
                for extremum, record in extrema.items():
                    kind, identifier = record["scenario"]
                    name, _, factors = scenarios[kind, identifier]
                    value = record["value"]
                    station, side = entity if category == "Station" else ("", "")
                    yield (category, entity, component, extremum, value, abs(value), kind,
                           identifier, name, json.dumps(factors, sort_keys=True),
                           record.get("station_m", station), record.get("station_fraction", ""),
                           record.get("side", side), json.dumps(record["state"]))


_COMPONENTS = {"_kN": ("_kip", "kN"), "_kNm": ("_kipft", "kN·m"), "_m": ("_ft", "m")}


def display_envelope_row(row, system):
    if system != ENGLISH:
        return row

    def quantity(key, value):
        for suffix, (replacement, unit) in _COMPONENTS.items():
            if key.endswith(suffix):
                return key[:-len(suffix)] + replacement, display_value(value, unit, system)
        return key, value

    output = list(row)
    output[2], output[4] = quantity(row[2], row[4])
    output[5] = abs(output[4])
    if output[10] != "":
        output[10] = display_value(output[10], "m", system)
    if row[0] == "Station" and isinstance(row[1], tuple):
        output[1] = (display_value(row[1][0], "m", system), row[1][1])
    output[13] = json.dumps(dict(quantity(key, value) for key, value in json.loads(row[13]).items()))
    return tuple(output)


def write_envelope_results(path, data, scenarios, provenance, scope, *, system=METRIC):
    check_export_destination(path)
    with open(path, "w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow((*(display_header(header, system) for header in HEADERS), *provenance, "scope", "executed"))
        writer.writerows((*display_envelope_row(row, system), *provenance.values(), scope, True)
                         for row in envelope_rows(data, scenarios))


class EnvelopeJob(QThread):
    progress = pyqtSignal(str)

    def __init__(self, run, parent=None):
        super().__init__(parent)
        self.task = run
        self.result = None
        self.error = None

    def run(self):
        def progress(message):
            if self.isInterruptionRequested():
                raise InterruptedError("Cancelled.")
            self.progress.emit(message)
        try:
            self.result = self.task(progress)
        except Exception as error:
            self.error = str(error)


def write_stationwise_results(path, inputs, scenarios, provenance, scope, progress, *, system=METRIC):
    from bridge_results import stationwise_force_envelope

    check_export_destination(path)
    with open(path, "w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow((*(display_header(header, system) for header in HEADERS), *provenance, "scope", "executed"))
        for index, (member, cases) in enumerate(sorted(inputs.items()), 1):
            if index == 1 or index % 25 == 0 or index == len(inputs):
                progress(f"Writing member {index}/{len(inputs)}")
            data = {"Station": stationwise_force_envelope(cases)}
            for row in envelope_rows(data, scenarios):
                row = display_envelope_row(row, system)
                writer.writerow((row[0], member, *row[2:], *provenance.values(), scope, True))


class ResultEnvelopeDialog(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.window = window
        self.scenarios = window._result_scenarios()
        self.results = None
        self.job = None
        self.cache_key = None
        self.computed_member = None
        self.preview_rows = []
        self.setWindowTitle("Result Envelopes")
        self.resize(1150, 650)
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.scope = QComboBox()
        self.scope.addItems([*SCOPES, "Selected scenario IDs"])
        self.custom = QLineEdit()
        self.custom.setPlaceholderText("case:1, combination:2")
        self.category = QComboBox()
        self.category.addItems(("Member", "Deflection", "Node", "Support", "Station"))
        self.entity = QLineEdit()
        self.entity.setPlaceholderText("Exact ID, or blank for preview")
        form.addRow("Scope", self.scope)
        form.addRow("Scenario IDs", self.custom)
        form.addRow("Category", self.category)
        form.addRow("Entity", self.entity)
        self.station_member = QLineEdit()
        self.station_member.setPlaceholderText("e.g. M1 (optional)")
        form.addRow("Station-Wise Member", self.station_member)
        layout.addLayout(form)
        actions = QGridLayout()
        layout.addLayout(actions)
        compute = QPushButton("Compute Selected Scope")
        compute.clicked.connect(self.start_compute)
        self.compute_button = compute
        actions.addWidget(compute, 0, 0)
        self.station_export = QPushButton("Export Station-Wise CSV")
        self.station_export.setToolTip("Export all members or the entered member IDs.")
        self.station_export.clicked.connect(self.start_station_export)
        actions.addWidget(self.station_export, 0, 1)
        self.cancel_button = QPushButton("Cancel Calculation")
        self.cancel_button.setEnabled(False)
        self.cancel_button.clicked.connect(self.cancel)
        actions.addWidget(self.cancel_button, 2, 0)
        self.status = QLabel("Deflection extrema are sampled. Each governing row is a compatible state.")
        self.status.setWordWrap(True)
        self.status.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(self.status)
        self.table = QTableWidget()
        system = getattr(window, "unit_system", METRIC)
        headings = tuple(display_header(header, system) for header in HEADERS)
        window._configure_table(self.table, headings)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        header.setTextElideMode(Qt.TextElideMode.ElideNone)
        self.column_widths = [max(95, header.fontMetrics().horizontalAdvance(label) + 24) for label in headings]
        for column, width in enumerate(self.column_widths):
            self.table.setColumnWidth(column, width)
        layout.addWidget(self.table, 1)
        self.inspect_button = QPushButton("Inspect Governing Response")
        self.inspect_button.setEnabled(False)
        self.inspect_button.clicked.connect(self.inspect_governor)
        self.table.currentCellChanged.connect(lambda: self.inspect_button.setEnabled(self.table.currentRow() >= 0))
        self.table.cellDoubleClicked.connect(self.inspect_governor)
        actions.addWidget(self.inspect_button, 1, 0)
        export = QPushButton("Export Computed Scope")
        export.clicked.connect(self.export)
        actions.addWidget(export, 1, 1)
        report = QPushButton("Create Calculation PDF")
        report.setToolTip("Include the envelope summary in the calculation report.")
        report.clicked.connect(self.report)
        actions.addWidget(report, 2, 1)
        self.category.currentTextChanged.connect(self.refresh)
        self.entity.textChanged.connect(self.refresh)

    def selected_scope(self):
        label = self.scope.currentText()
        if label in SCOPES:
            methods = SCOPES[label]
            return {key for key, (_, method, _) in self.scenarios.items()
                    if methods is None or method in methods}
        identities = set()
        for token in self.custom.text().split(","):
            kind, identifier = token.strip().split(":")
            identities.add((kind.strip(), int(identifier)))
        return identities

    def _start_job(self, station_path=None):
        if self.job is not None:
            return
        from bridge_app import MEMBERS, SolverApp
        try:
            identities = self.selected_scope()
            snapshot = self.window._envelope_snapshot(identities)
            provenance = self.window._result_provenance()
            label = self.scope.currentText()
            scope = label + ": " + ", ".join(f"{k}:{i}" for k, i in sorted(identities))
            selection = self.station_member.text().strip().upper()
            if station_path is not None:
                selected = {part.strip() for part in selection.split(",") if part.strip()} or None
                if selected and not selected <= {member for member, *_ in MEMBERS}:
                    raise ValueError("Station export includes an unknown member ID.")
                check_export_destination(station_path)
                if Path(station_path).exists():
                    raise FileExistsError(f"{Path(station_path).name} already exists. Choose a fresh destination.")
                with NamedTemporaryFile(dir=Path(station_path).parent, suffix=".tmp",
                                        delete=False) as stream:
                    temporary = Path(stream.name)
                scenarios = snapshot[3]
                system = getattr(self.window, "unit_system", METRIC)
                def publish(inputs, progress):
                    write_stationwise_results(temporary, inputs, scenarios, provenance, scope, progress, system=system)
                work = lambda progress: SolverApp._reduce_envelope_snapshot(
                    snapshot, progress=progress, station_export=(selected, publish))
            else:
                selected = selection or None
                if selected and selected not in {member for member, *_ in MEMBERS}:
                    raise ValueError("Use one valid member ID for the table preview.")
                temporary = None
                key = (provenance["analysis_revision"], frozenset(identities), selected)
                if key == self.cache_key and self.results is not None:
                    self.status.setText("Showing cached current envelope.")
                    self.refresh()
                    return
                self.results = None
                self.table.setRowCount(0)
                work = lambda progress: SolverApp._reduce_envelope_snapshot(
                    snapshot, selected, progress=progress)
            self.job = EnvelopeJob(work, self)
            self.job.progress.connect(self.status.setText)
            self.job.finished.connect(lambda: self._finish_job(
                provenance, scope, temporary, station_path, selected, sorted(identities)))
            self.compute_button.setEnabled(False)
            self.station_export.setEnabled(False)
            self.cancel_button.setEnabled(True)
            self.status.setText("Starting results recovery.")
            self.job.start()
        except (ValueError, OSError) as error:
            self.status.setText(str(error))

    def start_compute(self):
        self._start_job()

    def start_station_export(self):
        path, _ = QFileDialog.getSaveFileName(self, "Station-wise export", "stations-envelope.csv",
                                              "CSV (*.csv)")
        if path:
            self._start_job(path)

    def cancel(self):
        if self.job is not None:
            self.job.requestInterruption()
            self.status.setText("Cancelling after the current batch.")

    def reject(self):
        if self.job is not None:
            self.cancel()
            return
        super().reject()

    def _finish_job(self, provenance, scope, temporary, path, selected, identities):
        job, self.job = self.job, None
        try:
            if job.isInterruptionRequested() or job.error:
                self.status.setText(job.error or "Cancelled.")
            elif (self.window._analysis_state() != "current"
                  or self.window._result_provenance() != provenance):
                self.status.setText("Inputs changed. Discarded obsolete results.")
            elif path:
                from result_publication import publish_staged_file
                publish_staged_file(temporary, Path(path))
                self.status.setText(f"Station-wise export complete: {path}")
            else:
                self.results = job.result
                self.provenance = provenance
                self.computed_member = selected
                self.computed_scope = scope + (f"; station member {selected}" if selected else "")
                self.cache_key = (provenance["analysis_revision"], frozenset(identities), selected)
                self.status.setText("Current results. Deflection extrema are sampled.")
                self.refresh()
        except (OSError, ValueError) as error:
            self.status.setText(str(error))
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
            self.compute_button.setEnabled(True)
            self.station_export.setEnabled(True)
            self.cancel_button.setEnabled(False)
            job.deleteLater()

    def compute(self):
        self.results = None
        self.table.setRowCount(0)
        label = self.scope.currentText()
        try:
            if label in SCOPES:
                methods = SCOPES[label]
                identities = {key for key, (_, method, _) in self.scenarios.items()
                              if methods is None or method in methods}
            else:
                identities = set()
                for token in self.custom.text().split(","):
                    kind, identifier = token.strip().split(":")
                    identities.add((kind.strip(), int(identifier)))
            member = self.station_member.text().strip().upper() or None
            self.results = self.window._recover_envelope_scope(identities, station_member=member)
            if member and "Station" not in self.results:
                raise ValueError(f"No station data for {member}")
            self.computed_member = member
            self.provenance = self.window._result_provenance()
            self.computed_identities = sorted(identities)
            self.computed_scope = label
            if label == "Selected scenario IDs":
                self.computed_scope += ": " + ", ".join(
                    f"{kind}:{identifier}" for kind, identifier in self.computed_identities
                )
            if member:
                self.computed_scope += f"; station member {member}"
            self.status.setText(f"Current: {label}. Deflection extrema are sampled.")
            self.refresh()
        except (ValueError, RuntimeError) as error:
            self.results = None
            self.status.setText(str(error))

    def refresh(self):
        if self.results is None:
            return
        from itertools import islice

        category = self.category.currentText()
        query = self.entity.text().strip().casefold()
        entities = {key: value for key, value in self.results.get(category, {}).items()
                    if not query or str(key).casefold() == query}
        rows = list(islice(envelope_rows({category: entities}, self.scenarios), 300))
        self.preview_rows = rows
        system = getattr(self.window, "unit_system", METRIC)
        self.table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j, value in enumerate(display_envelope_row(row, system)):
                item = QTableWidgetItem(str(value))
                item.setToolTip(str(value))
                if j in (4, 5, 7, 10, 11):
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                self.table.setItem(i, j, item)

    def inspect_governor(self):
        if self.results is None or not 0 <= self.table.currentRow() < len(self.preview_rows):
            return
        from analysis_summary import open_governor
        category, entity, component, _, value, _, kind, identifier, _, _, station, _, side, _ = (
            self.preview_rows[self.table.currentRow()])
        if category == "Station":
            entity = self.computed_member
        target = (station, side, component, value) if station != "" and isinstance(entity, str) else None
        try:
            open_governor(self.window, self.provenance, (kind, identifier), entity, station=target)
        except ValueError as error:
            self.status.setText(str(error))
        else:
            self.accept()

    def export(self):
        if (self.results is None or self.window._analysis_state() != "current"
                or self.provenance != self.window._result_provenance()):
            self.status.setText("Compute an envelope for the current analysis before exporting.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export results envelopes", "envelopes.csv",
                                              "CSV (*.csv)")
        if path:
            try:
                from result_publication import publish_result_files
                publish_result_files(
                    {Path(path): lambda staged: write_envelope_results(
                        staged, self.results, self.scenarios, self.provenance, self.computed_scope,
                        system=getattr(self.window, "unit_system", METRIC))},
                    ensure_current=lambda: (self.window._analysis_state() == "current"
                                            and self.provenance == self.window._result_provenance()),
                )
            except (OSError, ValueError) as error:
                QMessageBox.warning(self, "Envelope export", str(error))

    def report(self):
        from forth_bridge_calculation_report import write_calculation_report

        if (self.results is None or self.window._analysis_state() != "current"
                or self.provenance != self.window._result_provenance()):
            self.status.setText("Compute an envelope for the current analysis before reporting.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Save calculation PDF", "envelopes.pdf",
                                              "PDF (*.pdf)")
        if not path:
            return
        summary = [f"Scope: {self.computed_scope}.",
                   *(f"{key}: {value}" for key, value in self.provenance.items()),
                   "Local x runs from i to j. N is positive in tension; torque about local x."]
        for category, entities in self.results.items():
            if category == "Station":
                continue
            components = next(iter(entities.values()), {})
            for component in components:
                entity, records = max(((key, values[component]) for key, values in entities.items()),
                                      key=lambda pair: abs(pair[1]["absolute"]["value"]))
                record = records["absolute"]
                kind, identifier = record["scenario"]
                where = (f" at {record['station_m']:.6g} m {record['side']}"
                         if "station_m" in record else "")
                summary.append(f"{category} {entity}, {component}: signed range "
                               f"{records['min']['value']:.7g} to {records['max']['value']:.7g}, "
                               f"governing {record['value']:.7g}, {kind} {identifier}{where}.")
        try:
            write_calculation_report(path, load_parameters=self.window._current_load_params(),
                                     load_configuration=self.window._load_configuration,
                                     result_summary=summary)
        except (OSError, ValueError, RuntimeError) as error:
            QMessageBox.warning(self, "Calculation report", str(error))
