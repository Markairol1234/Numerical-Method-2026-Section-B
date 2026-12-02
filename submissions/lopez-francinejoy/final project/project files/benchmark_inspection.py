"""Bounded presentation and isolated replay of existing independent benchmarks."""
import csv
import json
from hashlib import sha256
from pathlib import Path
import re
from engineering_units import ENGLISH, METRIC, display_unit, display_value
import sys
from tempfile import TemporaryDirectory

from PyQt6.QtCore import QProcess, Qt
from PyQt6.QtWidgets import (
    QComboBox, QDialog, QDialogButtonBox, QFileDialog, QHBoxLayout,
    QLabel, QMessageBox, QPushButton, QScrollArea, QSizePolicy, QTabWidget, QVBoxLayout, QWidget,
)

from academic_identity import ROOT
from benchmark_matrix_dialog import matrix_dialog
from benchmark_schematic import FixtureSchematic
from inspection_tables import add_document_navigation, inspection_table
from project_workspace import check_export_destination
from solver_benchmarks import AREA, E, G, IY, IZ, J

HISTORICAL = ROOT / "verification/phase12/INDEPENDENT_BENCHMARKS.csv"
FAMILIES = {
    "Cantilever": ("cantilever-",
        "4 m; 1, 2, 4 or 8 elements. N1 restrains all six DOFs. Separate +Y or +Z tip force "
        "(10 kN), tip couple (6 kN·m) or line load (3 kN/m). For the tip force, δ = PL³/(3EI)."),
    "Simply supported beam": ("simple-",
        "4 m; 2, 4 or 8 elements. N1 restrains DX, DY, DZ and RX; far bearing restrains "
        "DY and DZ. Separate negative Y or Z midspan force (10 kN) or line load (3 kN/m). "
        "Midspan displacement magnitudes: PL³/(48EI) and 5wL⁴/(384EI)."),
    "Portal frame": ("portal-",
        "5 m span, 3 m height; members M1=N1–N2, M2=N2–N3, M3=N4–N3. "
        "N1 and N4 restrain all DOFs. Gravity: −8 kN FY each at N2/N3. Lateral: +12 kN FX "
        "at N3. Independent planar stiffness from energy integration gives u, support reactions and end actions."),
}
SCHEMATIC_DATA = ROOT / "verification/phase12_5/Group3-Benchmark-Fixtures.json"
WALKTHROUGHS = {
    "Cantilever": "cantilever-Y-2-1", "Simply supported beam": "simple-Y-2-1", "Portal frame": "portal-lateral",
}
PROPERTIES = f"E={E/1000:g} MPa · G={G/1000:g} MPa · A={AREA:g} m² · Iy={IY:g} m⁴ · Iz={IZ:g} m⁴ · J={J:g} m⁴"
FIXTURE_QUANTITY = re.compile(r"([+−-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?) (kN·m|kN/m|MPa|m[²⁴]|kN|m)\b")
COLUMNS = {
    "benchmark": "Fixture", "quantity": "Response", "units": "Unit", "reference": "Independent reference",
    "expected": "Reference value", "actual": "Computed value", "absolute_error": "Absolute error",
    "relative_error": "Relative error (ratio)", "absolute_tolerance": "Absolute tolerance",
    "relative_tolerance": "Relative tolerance", "passed": "Check",
}
NUMERIC = set(COLUMNS) - {"benchmark", "quantity", "units", "reference", "passed"}
DIMENSIONAL = {"expected", "actual", "absolute_error", "absolute_tolerance"}


def benchmark_display_record(row, system):
    if system != ENGLISH:
        return row
    unit = row["units"].replace("kN.m", "kN·m")
    converted = dict(row, units=display_unit(unit, system))
    for field in DIMENSIONAL:
        if row[field]:
            converted[field] = repr(display_value(float(row[field]), unit, system))
    return converted


def read_records(path, *, displayed=True):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != list(COLUMNS):
            raise ValueError("Unexpected independent benchmark CSV fields.")
        return [row for row in reader if not displayed or any(row["benchmark"].startswith(prefix)
                                                               for prefix, *_ in FAMILIES.values())]


def benchmark_revision():
    digest = sha256()
    for name in ("bridge_core.py", "bridge_reports.py", "bridge_results.py", "solver_benchmarks.py", "solver_diagnostics.py"):
        path = ROOT / name
        digest.update(name.encode() + b"\0" + sha256(path.read_bytes()).digest())
    return "source SHA-256 " + digest.hexdigest()


def fixture_text(text, system):
    if system != ENGLISH:
        return text

    def convert(match):
        raw, unit = match.groups()
        value = display_value(float(raw.replace("−", "-")), unit, system)
        precision = "+.6g" if raw.startswith("+") else ".6g"
        return f"{value:{precision}} {display_unit(unit, system)}"

    return FIXTURE_QUANTITY.sub(convert, text)


def export_records(path, rows, source, revision, *, system=METRIC):
    check_export_destination(path)
    with Path(path).open("x", newline="", encoding="utf-8") as stream:
        extra = ("evidence", "software_revision", "fixture_parameters", "material_and_section")
        writer = csv.DictWriter(stream, fieldnames=[*COLUMNS, *extra])
        writer.writeheader()
        for row in rows:
            fixture = next(parameters for prefix, parameters in FAMILIES.values()
                           if row["benchmark"].startswith(prefix))
            writer.writerow(dict(row, evidence=source, software_revision=revision,
                                 fixture_parameters=fixture_text(fixture, system),
                                 material_and_section=fixture_text(PROPERTIES, system)))


class BenchmarkDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.unit_system = getattr(parent, "unit_system", METRIC)
        self.setWindowTitle("Independent Benchmarks")
        screen = self.screen().availableGeometry()
        self.resize(min(1020, screen.width() - 30), min(620, screen.height() - 45))
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.process = QProcess(self)
        self.process.finished.connect(self._finished)
        self.process.errorOccurred.connect(self._process_error)
        self.process.setWorkingDirectory(str(ROOT))
        self.output = None
        self.cancelled = False
        self.rows = []
        self.fixtures = {}
        try:
            self.historical_schematics = json.loads(SCHEMATIC_DATA.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.historical_schematics = {}
        self.expanded_total = None
        self.source = "Historical Phase 12 validation evidence"
        self.revision = "f0c881f (Phase 12 verified application)"
        try:
            self.rows = read_records(HISTORICAL)
            self.expanded_total = len(read_records(HISTORICAL, displayed=False))
        except (OSError, ValueError) as error:
            self.source = f"Historical data unavailable: {error}"

        layout = QVBoxLayout(self)
        toolbar = QHBoxLayout()
        self.selection = QComboBox(self)
        self.selection.setAccessibleName("Benchmark family")
        self.selection.addItems(FAMILIES)
        self.run = QPushButton("Run independent suite", self)
        self.run.clicked.connect(self._execute)
        self.cancel = QPushButton("Cancel run", self)
        self.cancel.setEnabled(False)
        self.cancel.clicked.connect(self._cancel)
        self.export = QPushButton("Export displayed checks…", self)
        self.export.clicked.connect(self._export)
        self.walkthrough = QPushButton("Numerical walkthrough…", self)
        self.walkthrough.setToolTip("Run the independent suite to inspect the actual small-fixture matrices.")
        self.walkthrough.clicked.connect(self._walkthrough)
        for widget in (self.selection, self.run, self.cancel):
            toolbar.addWidget(widget)
        toolbar.addStretch()
        layout.addLayout(toolbar)
        self.pattern = QComboBox(self)
        self.pattern.setAccessibleName("Illustrated load pattern")
        pattern_row = QHBoxLayout()
        pattern_row.addWidget(QLabel("Illustrated Load Pattern"))
        pattern_row.addWidget(self.pattern, 1)
        layout.addLayout(pattern_row)
        self.pattern.currentIndexChanged.connect(self._refresh_schematic)
        self.tabs = QTabWidget(self)
        layout.addWidget(self.tabs, 1)
        fixture_page = QWidget(self.tabs)
        fixture_layout = QVBoxLayout(fixture_page)
        self.schematic = FixtureSchematic(fixture_page, system=self.unit_system)
        fixture_layout.addWidget(self.schematic, 1)
        fixture_tab = QWidget(self.tabs)
        fixture_tab_layout = QVBoxLayout(fixture_tab)
        fixture_scroll = QScrollArea(fixture_tab)
        fixture_scroll.setWidgetResizable(True)
        fixture_scroll.setWidget(fixture_page)
        fixture_tab_layout.addWidget(fixture_scroll, 1)
        add_document_navigation(fixture_tab_layout, fixture_scroll)
        self.tabs.addTab(fixture_tab, "Model and Loads")
        self.fixture = QLabel(self)
        self.fixture.setWordWrap(True)
        self.fixture.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
        fixture_layout.addWidget(self.fixture)
        self.properties = inspection_table(("Category", "Property", "Value", "Unit"), (
            ("Material", "Elastic modulus E", E / 1000, "MPa"),
            ("Material", "Shear modulus G", G / 1000, "MPa"),
            ("Section", "Area A", AREA, "m²"), ("Section", "Iy", IY, "m⁴"),
            ("Section", "Iz", IZ, "m⁴"), ("Section", "Torsion constant J", J, "m⁴"),
        ), fixture_page, widths=(120, 210, 110, 80))
        properties = self.properties.model()
        properties.replace([(category, name, display_value(value, unit, self.unit_system),
                             display_unit(unit, self.unit_system))
                            for category, name, value, unit in properties.rows])
        self.properties.setFixedHeight(
            self.properties.horizontalHeader().sizeHint().height()
            + self.properties.verticalHeader().defaultSectionSize() * properties.rowCount()
            + 2 * self.properties.frameWidth()
        )
        fixture_layout.addWidget(self.properties)
        self.status = QLabel(self)
        self.status.setWordWrap(True)
        layout.insertWidget(1, self.status)
        verification_page = QWidget(self.tabs)
        self.table = inspection_table(tuple(COLUMNS.values()), parent=verification_page,
                                      page_layout=QVBoxLayout(verification_page))
        self.verification_rows = self.table.pages.sourceModel().sourceModel()
        self.tabs.addTab(verification_page, "Verification Checks")
        note = QLabel("Acceptance: absolute error ≤ absolute tolerance + relative tolerance × |reference|. "
                      "A dash means relative error is undefined under the near-zero convention.")
        note.setWordWrap(True)
        layout.addWidget(note)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, self)
        for button in (self.walkthrough, self.export):
            buttons.addButton(button, QDialogButtonBox.ButtonRole.ActionRole)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.selection.currentTextChanged.connect(self._refresh)
        self._refresh()

    def _visible_rows(self):
        prefix = FAMILIES[self.selection.currentText()][0]
        return [row for row in self.rows if row["benchmark"].startswith(prefix)]

    def _refresh_schematic(self):
        key = self.pattern.currentData()
        fixture = self.fixtures.get(key, self.historical_schematics.get(key))
        self.schematic.set_fixture(fixture)
        _, description = FAMILIES[self.selection.currentText()]
        description = fixture_text(description, self.unit_system)
        restraints = " · ".join(
            f"N{node}: " + ", ".join(dof for dof, fixed in
                                     zip(("DX", "DY", "DZ", "RX", "RY", "RZ"), flags) if fixed)
            for node, flags in (fixture or {}).get("supports", {}).items())
        self.fixture.setText(f"Illustrated load: {self.pattern.currentText()}\n"
                             f"Restrained DOFs: {restraints or 'unavailable'}\n"
                             f"Fixture family: {description}")
        self.walkthrough.setEnabled(key in self.fixtures)

    def _refresh(self):
        family = self.selection.currentText()
        selected_pattern = self.pattern.currentData()
        self.pattern.blockSignals(True)
        self.pattern.clear()
        if family == "Portal frame":
            self.pattern.addItem("Lateral · +FX", "portal-lateral")
            self.pattern.addItem("Gravity · −FY", "portal-gravity")
        elif family == "Cantilever":
            self.pattern.addItem("Tip force · +FY", WALKTHROUGHS[family])
            self.pattern.addItem("Tip couple · +MZ", "cantilever-Y-2-2")
            self.pattern.addItem("Uniform · +FY", "cantilever-Y-2-3")
        else:
            self.pattern.addItem("Midspan force · −FY", WALKTHROUGHS[family])
            self.pattern.addItem("Uniform · −FY", "simple-Y-2-2")
        index = self.pattern.findData(selected_pattern)
        self.pattern.setCurrentIndex(max(0, index))
        self.pattern.blockSignals(False)
        self._refresh_schematic()
        self.fixture.setMinimumHeight(self.fixture.sizeHint().height())
        rows = self._visible_rows()
        passed = sum(row["passed"] == "True" for row in rows)
        scope = f" Expanded suite: {self.expanded_total} checks." if self.expanded_total is not None else ""
        self.status.setText(f"{self.source} · {passed} passed, {len(rows) - passed} failed, "
                            f"{len(rows)} family checks.{scope}")
        self.status.setToolTip(self.revision)
        self.export.setEnabled(bool(rows))
        self.verification_rows.replace([
            tuple(("Pass" if row[key] == "True" else "Fail") if key == "passed"
                  else (float(row[key]) if row[key] else None) if key in NUMERIC
                  else row[key] for key in COLUMNS)
            for row in (benchmark_display_record(record, self.unit_system) for record in rows)])

    def _execute(self):
        if self.process.state() != QProcess.ProcessState.NotRunning:
            return
        try:
            self.output = TemporaryDirectory(prefix="forth-benchmark-")
        except OSError as error:
            QMessageBox.warning(self, self.windowTitle(), str(error))
            return
        self.cancelled = False
        self.run.setEnabled(False)
        self.cancel.setEnabled(True)
        self.status.setText("Running the existing independent suite in a separate process.")
        self.process.start(sys.executable, ["-B", str(ROOT / "solver_benchmarks.py"),
                                            "--csv", str(Path(self.output.name) / "checks.csv"),
                                            "--walkthrough", str(Path(self.output.name) / "walkthrough.json")])

    def _cancel(self):
        self.cancelled = True
        self.cancel.setEnabled(False)
        self.process.kill()

    def reject(self):
        if self.process.state() != QProcess.ProcessState.NotRunning:
            self._cancel()
            self.status.setText("Cancelling the benchmark run. Close after cancellation completes.")
            return
        super().reject()

    def _process_error(self, error):
        if error == QProcess.ProcessError.FailedToStart:
            self._complete(f"Benchmark failed to start: {self.process.errorString()}")

    def _finished(self, code, status):
        if self.cancelled:
            self._complete("Benchmark cancelled. Displaying earlier evidence.")
            return
        try:
            if status != QProcess.ExitStatus.NormalExit or code not in (0, 1):
                raise ValueError(f"Benchmark process exited with code {code}.")
            csv_path = Path(self.output.name) / "checks.csv"
            rows = read_records(csv_path)
            expanded_total = len(read_records(csv_path, displayed=False))
            if not rows:
                raise ValueError("Benchmark program produced no matching checks.")
            revision = benchmark_revision()
            fixtures = json.loads((Path(self.output.name) / "walkthrough.json").read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            log = bytes(self.process.readAllStandardError()).decode("utf-8", errors="replace").strip()
            self._complete(f"{error} {log.splitlines()[-1] if log else ''} Earlier evidence retained.")
            return
        self.rows = rows
        self.expanded_total = expanded_total
        self.fixtures = fixtures
        self.source = "Executed in this dialog · failures recorded" if code else "Executed in this dialog"
        self.revision = revision
        self._complete()

    def _complete(self, message=""):
        self.output.cleanup()
        self.output = None
        self.run.setEnabled(True)
        self.cancel.setEnabled(False)
        self._refresh()
        if message:
            self.status.setText(message + " " + self.status.text())

    def _walkthrough(self):
        key = self.pattern.currentData()
        matrix_dialog(self, key, self.fixtures[key]).exec()

    def _export(self):
        filename, _ = QFileDialog.getSaveFileName(self, "Export benchmark checks", "benchmark_checks.csv", "CSV (*.csv)")
        if filename:
            try:
                rows = [benchmark_display_record(row, self.unit_system) for row in self._visible_rows()]
                export_records(filename, rows, self.source, self.revision, system=self.unit_system)
            except (OSError, ValueError) as error:
                QMessageBox.warning(self, "Benchmark export", str(error))


def show_benchmarks(window):
    BenchmarkDialog(window).exec()
