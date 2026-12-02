"""Views and project-editor presets for the supplied engineering references."""
from __future__ import annotations

import posixpath
from math import isfinite
from pathlib import Path
from zipfile import BadZipFile, ZipFile
from xml.etree import ElementTree as ET

from PyQt6.QtCore import (
    QAbstractTableModel, QModelIndex, QSettings, QSignalBlocker, QSortFilterProxyModel, Qt, QUrl,
)
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QAbstractItemView, QApplication, QComboBox, QDialog, QDialogButtonBox, QFormLayout,
    QHBoxLayout, QHeaderView, QInputDialog, QLabel, QLineEdit, QMenu, QMessageBox, QPushButton, QSplitter,
    QTabWidget, QTableView, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget,
)
from engineering_units import ENGLISH, INCH, METRIC, display_unit, display_value
from inspection_tables import PagedTableView, spreadsheet_numeric_font


REFERENCE_DIR = Path(__file__).resolve().parent / "assets" / "reference_data"
UNIT_WORKBOOK = REFERENCE_DIR / "Units_Imperial_Metric.xlsx"
MATERIAL_WORKBOOK = REFERENCE_DIR / "RISA_Materials_Library.xlsx"
SHAPE_WORKBOOK = REFERENCE_DIR / "aisc-shapes-database-v160-2.xlsx"
SUPPLIED_BOOKS = (
    UNIT_WORKBOOK, MATERIAL_WORKBOOK, SHAPE_WORKBOOK,
    REFERENCE_DIR / "RISA_Materials_Library_Imperial.xlsx",
    REFERENCE_DIR / "RISA_Materials_Library_Metric.xlsx",
)

_MAIN_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_PACKAGE_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
_NS = {"main": _MAIN_NS}


def _column_index(reference: str) -> int:
    letters = "".join(character for character in reference if character.isalpha())
    if not letters:
        raise ValueError(f"Invalid spreadsheet cell reference: {reference!r}")
    result = 0
    for character in letters.upper():
        result = result * 26 + ord(character) - ord("A") + 1
    return result - 1


def read_xlsx_sheet(path: Path, sheet_name: str) -> list[tuple[str, ...]]:
    """Read cached cell values from one worksheet without an Excel dependency."""
    path = Path(path)
    try:
        with ZipFile(path) as workbook:
            workbook_xml = ET.fromstring(workbook.read("xl/workbook.xml"))
            relationships_xml = ET.fromstring(
                workbook.read("xl/_rels/workbook.xml.rels")
            )
            relationships = {
                item.attrib["Id"]: item.attrib["Target"]
                for item in relationships_xml.findall(
                    f"{{{_PACKAGE_REL_NS}}}Relationship"
                )
            }
            sheet = next(
                (
                    item
                    for item in workbook_xml.findall(".//main:sheet", _NS)
                    if item.attrib.get("name") == sheet_name
                ),
                None,
            )
            if sheet is None:
                raise ValueError(f"{path.name}: worksheet {sheet_name!r} is missing")
            target = relationships[sheet.attrib[f"{{{_REL_NS}}}id"]]
            target = posixpath.normpath(
                target.lstrip("/") if target.startswith("/") else posixpath.join("xl", target)
            )
            if not target.startswith("xl/"):
                raise ValueError(f"{path.name}: invalid worksheet location")

            shared_strings = []
            if "xl/sharedStrings.xml" in workbook.namelist():
                shared_xml = ET.fromstring(workbook.read("xl/sharedStrings.xml"))
                shared_strings = [
                    "".join(node.text or "" for node in item.iter(f"{{{_MAIN_NS}}}t"))
                    for item in shared_xml.findall("main:si", _NS)
                ]

            worksheet = ET.fromstring(workbook.read(target))
            result = []
            for row in worksheet.findall(".//main:sheetData/main:row", _NS):
                cells = {}
                for position, cell in enumerate(row.findall("main:c", _NS)):
                    reference = cell.attrib.get("r")
                    column = _column_index(reference) if reference else position
                    kind = cell.attrib.get("t")
                    if kind == "inlineStr":
                        value = "".join(
                            node.text or "" for node in cell.iter(f"{{{_MAIN_NS}}}t")
                        )
                    else:
                        value_node = cell.find("main:v", _NS)
                        value = "" if value_node is None else value_node.text or ""
                        if kind == "s" and value:
                            value = shared_strings[int(value)]
                    cells[column] = value
                if cells:
                    values = [""] * (max(cells) + 1)
                    for column, value in cells.items():
                        values[column] = value
                    if any(values):
                        result.append(tuple(values))
            return result
    except (OSError, BadZipFile, KeyError, ET.ParseError, IndexError) as error:
        raise ValueError(
            f"{path.name}: unable to read worksheet {sheet_name!r}: {error}"
        ) from error


def _header_index(rows: list[tuple[str, ...]], first: str, second: str) -> int:
    for index, row in enumerate(rows):
        if len(row) >= 2 and row[0].strip() == first and row[1].strip() == second:
            return index
    raise ValueError(f"Worksheet is missing the {first!r}, {second!r} header")


def load_unit_reference(path: Path = UNIT_WORKBOOK):
    rows = read_xlsx_sheet(path, "Conversion Factors")
    header_index = _header_index(rows, "Quantity", "Imperial unit")
    factors = []
    for row in rows[header_index + 1:]:
        if len(row) < 6 or not row[0].strip() or row[0].startswith("Derived"):
            continue
        factors.append({
            "category": row[0].strip(),
            "imperial": row[1].strip(),
            "metric": row[2].strip(),
            "factor": row[3].strip(),
            "reciprocal": row[4].strip(),
            "derivation": row[5].strip(),
        })
    factors.append({
        "category": "Temperature difference", "imperial": "Δ°F", "metric": "Δ°C",
        "factor": str(1 / 1.8), "reciprocal": "1.8", "derivation": "Scale only, with no offset.",
    })

    systems = read_xlsx_sheet(path, "Unit Systems")
    systems_index = _header_index(systems, "Quantity", "Imperial")
    system_rows = [
        row for row in systems[systems_index + 1:]
        if row and row[0].strip() and not row[0].startswith("Note:")
    ]
    return factors, tuple(systems[systems_index]), system_rows


def convert_unit_value(value: float, category: str, from_unit: str, to_unit: str,
                       factors: list[dict]) -> float:
    if not isfinite(value):
        raise ValueError("Enter a finite numeric value.")
    for item in factors:
        if item["category"] != category:
            continue
        if item["imperial"] == from_unit and item["metric"] == to_unit:
            try:
                return value * float(item["factor"])
            except ValueError:
                if category == "Temperature (offset)":
                    return (value - 32) / 1.8
        if item["metric"] == from_unit and item["imperial"] == to_unit:
            try:
                return value * float(item["reciprocal"])
            except ValueError:
                if category == "Temperature (offset)":
                    return value * 1.8 + 32
    raise ValueError(f"No supplied conversion for {from_unit} to {to_unit}.")


def load_material_rows(path: Path = MATERIAL_WORKBOOK):
    rows = read_xlsx_sheet(path, "All Materials")
    header_index = _header_index(rows, "Category", "Label")
    headers = rows[header_index]
    categories = {
        "Hot Rolled", "Cold Formed", "Wood", "Concrete", "Masonry",
        "Aluminum", "Stainless", "General",
    }
    records = [
        row for row in rows[header_index + 1:]
        if len(row) >= 2 and row[0] in categories and row[1].strip()
    ]
    if not records:
        raise ValueError(f"{Path(path).name}: no material records found")
    return headers, records


def material_view(headers: tuple[str, ...], rows: list[tuple[str, ...]],
                  unit_system: str):
    if unit_system == "Imperial":
        indices = (0, 1, 2, 3, 4, 5, 6, 7, 8)
    elif unit_system == "Metric":
        indices = (0, 1, 9, 10, 4, 11, 12, 14, 15, 13)
    else:
        raise ValueError(f"Unsupported material unit system: {unit_system}")
    return (
        tuple(headers[index] for index in indices),
        [tuple(row[index] if index < len(row) else "" for index in indices) for row in rows],
    )


def load_shape_rows(path: Path = SHAPE_WORKBOOK):
    rows = read_xlsx_sheet(path, "Database v16.0")
    header_index = next(
        (
            index for index, row in enumerate(rows)
            if len(row) > 2 and row[0].strip() == "Type"
            and row[2].strip() == "AISC_Manual_Label"
        ),
        None,
    )
    if header_index is None:
        raise ValueError(f"{Path(path).name}: AISC shape headers are missing")
    headers = rows[header_index]
    records = [
        row for row in rows[header_index + 1:]
        if len(row) > 2 and row[0].strip() and row[2].strip()
    ]
    if not records:
        raise ValueError(f"{Path(path).name}: no AISC shape records found")
    return headers, records


def shape_view(rows: list[tuple[str, ...]], unit_system: str):
    if unit_system == "Imperial":
        indices = (0, 2, 4, 5, 6, 11, 16, 19, 38, 42, 49)
        units = ("Type", "AISC Manual Label", "W (lb/ft)", "A (in^2)", "d (in)",
                 "bf (in)", "tw (in)", "tf (in)", "Ix (in^4)", "Iy (in^4)", "J (in^4)")
    elif unit_system == "Metric":
        indices = (0, 85, 86, 87, 88, 93, 98, 101, 120, 124, 131)
        units = (
            "Type", "AISC Manual Label", "W (kg/m)", "A (mm^2)", "d (mm)",
            "bf (mm)", "tw (mm)", "tf (mm)", "Ix (10^6 mm^4)",
            "Iy (10^6 mm^4)", "J (10^3 mm^4)",
        )
    else:
        raise ValueError(f"Unsupported AISC shape unit system: {unit_system}")
    return units, [
        tuple(row[index] if index < len(row) else "" for index in indices)
        for row in rows
    ]


def project_presets(table):
    """Prepare catalog rows for the project editor's existing validation path."""
    presets = {}
    if table == "materials.csv":
        _, rows = load_material_rows()
        fields = ("E_MPa", "G_MPa", "poisson_ratio", "Fy_MPa", "Fu_MPa",
                  "unit_weight_kN_m3", "alpha_micro_per_C")
        for row in rows:
            category, label = row[:2]
            if category not in ("Hot Rolled", "Cold Formed", "Aluminum"):
                continue
            try:
                values = tuple(float(row[index]) for index in (9, 10, 4, 14, 15, 12, 11))
            except (ValueError, IndexError):
                continue
            if not all(isfinite(value) for value in values):
                continue
            presets[f"{category} · {label}"] = dict(
                zip(fields, values, strict=True), name=label, designation=label,
                source=f"{MATERIAL_WORKBOOK.name} / All Materials / {category}",
                verification_status="PROVISIONAL_ACADEMIC",
                notes="Published catalog defaults. Verify applicability before assigning to a member.",
            )
    elif table == "sections.csv":
        _, rows = load_shape_rows()
        for row in rows:
            family, label = row[0], row[2]
            try:
                area, strong, weak, torsion = (float(row[index]) for index in (5, 38, 42, 49))
            except (ValueError, IndexError):
                continue
            if not all(isfinite(value) and value > 0 for value in (area, strong, weak, torsion)):
                continue
            presets[f"{family} · {label}"] = {
                "name": label, "shape_classification": family, "area_m2": area * INCH**2,
                "Iy_m4": weak * INCH**4, "Iz_m4": strong * INCH**4, "J_m4": torsion * INCH**4,
                "torsion_basis": "catalog_J", "source": f"{SHAPE_WORKBOOK.name} / Database v16.0 / {label}",
                "verification_status": "PROVISIONAL_ACADEMIC",
                "notes": "AISC Ix maps to local Iz and AISC Iy to local Iy. Verify orientation and applicability.",
            }
    return {label: {key: str(value) for key, value in preset.items()}
            for label, preset in presets.items()}


class ReferenceTableModel(QAbstractTableModel):
    def __init__(self, headers=(), rows=(), parent=None):
        super().__init__(parent)
        self.headers = tuple(headers)
        self.rows = list(rows)

    def replace(self, headers, rows):
        self.beginResetModel()
        self.headers = tuple(headers)
        self.rows = list(rows)
        self.endResetModel()

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.rows)

    def columnCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.headers)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        value = self.rows[index.row()][index.column()]
        if role in (Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.ToolTipRole):
            return value
        if role in (Qt.ItemDataRole.TextAlignmentRole, Qt.ItemDataRole.FontRole):
            try:
                float(value)
            except (TypeError, ValueError):
                return None
            if role == Qt.ItemDataRole.FontRole:
                return spreadsheet_numeric_font()
            return int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        return None

    def headerData(self, section, orientation,
                   role=Qt.ItemDataRole.DisplayRole):
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            return self.headers[section]
        return super().headerData(section, orientation, role)


class ReferenceTableProxy(QSortFilterProxyModel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.query = ""
        self.category = ""
        self.allowed_rows = None

    def set_query(self, value):
        self.query = value.casefold().strip()
        self.invalidateFilter()

    def set_category(self, value):
        self.category = "" if value == "All" else value
        self.invalidateFilter()

    def filterAcceptsRow(self, source_row, source_parent):
        if self.allowed_rows is not None and source_row not in self.allowed_rows:
            return False
        model = self.sourceModel()
        first = str(model.data(model.index(source_row, 0, source_parent)) or "")
        if self.category and first != self.category:
            return False
        if not self.query:
            return True
        return any(
            self.query in str(
                model.data(model.index(source_row, column, source_parent)) or ""
            ).casefold()
            for column in range(model.columnCount(source_parent))
        )

    def lessThan(self, left, right):
        first = str(self.sourceModel().data(left) or "")
        second = str(self.sourceModel().data(right) or "")
        try:
            return float(first) < float(second)
        except ValueError:
            return first.casefold() < second.casefold()


def _searchable_table(headers, rows, placeholder, *, pinned_column=0):
    page = QWidget()
    layout = QVBoxLayout(page)
    controls = QHBoxLayout()
    search = QLineEdit()
    search.setPlaceholderText(placeholder)
    category = QComboBox()
    category.addItem("All")
    categories = sorted({row[0] for row in rows if row and row[0]})
    category.addItems(categories)
    count = QLabel()
    controls.addWidget(search, 1)
    controls.addWidget(category)
    controls.addWidget(count)
    layout.addLayout(controls)

    model = ReferenceTableModel(headers, rows, page)
    proxy = ReferenceTableProxy(page)
    proxy.setSourceModel(model)
    proxy.setSortCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
    table = PagedTableView(proxy, layout, pinned_column)
    table.setSortingEnabled(True)
    table.setAlternatingRowColors(True)
    table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.horizontalHeader().setResizeContentsPrecision(50)
    table.horizontalHeader().setTextElideMode(Qt.TextElideMode.ElideNone)
    table.remeasure()
    search.textChanged.connect(lambda: table.set_page(0))
    category.currentTextChanged.connect(lambda: table.set_page(0))

    def update_count(*_):
        count.setText(f"{proxy.rowCount():,} records")

    search.textChanged.connect(proxy.set_query)
    category.currentTextChanged.connect(proxy.set_category)
    proxy.rowsInserted.connect(update_count)
    proxy.rowsRemoved.connect(update_count)
    proxy.modelReset.connect(update_count)
    proxy.layoutChanged.connect(update_count)
    update_count()
    return page, model, proxy, category


class ReferenceLibraryDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Reference Libraries")
        self.resize(1240, 760)
        self.setMinimumSize(900, 560)
        self.tabs = QTabWidget(self)
        self._unit_factors, system_headers, system_rows = load_unit_reference()
        self._material_headers, self._material_rows = load_material_rows()
        _, self._shape_rows = load_shape_rows()
        self.tabs.addTab(self._units_page(system_headers, system_rows), "Units")
        self.tabs.addTab(self._materials_page(), "Materials")
        self.tabs.addTab(self._shapes_page(), "AISC Shapes")
        if callable(getattr(parent, "_edit_project", None)):
            self.tabs.addTab(self._project_sections_page(), "Project Sections")

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        sources = QPushButton("Archive Sources", self)
        menu = QMenu(sources)
        menu.addAction("Browse Workbook Sheets", self._browse_source_sheets)
        for path in (*SUPPLIED_BOOKS, *sorted(REFERENCE_DIR.glob("*.pptx"))):
            action = menu.addAction(path.name)
            action.triggered.connect(lambda checked=False, path=path: self._open_source(path))
        sources.setMenu(menu)
        layout.addWidget(sources, alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(self.tabs)
        layout.addWidget(buttons)
        if parent is not None and hasattr(parent, "unit_system"):
            system = "Imperial" if parent.unit_system == ENGLISH else "Metric"
            self.material_system.setCurrentText(system)
            self.shape_system.setCurrentText(system)

    def _open_source(self, path):
        if not path.is_file() or not QDesktopServices.openUrl(QUrl.fromLocalFile(str(path))):
            QMessageBox.warning(self, "Archive source", f"Could not open {path.name}.")

    def _browse_source_sheets(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Supplied Workbook Sheets")
        dialog.resize(1050, 640)
        layout = QVBoxLayout(dialog)
        book, sheet = QComboBox(dialog), QComboBox(dialog)
        book.addItems([path.name for path in SUPPLIED_BOOKS])
        layout.addWidget(book)
        layout.addWidget(sheet)
        page, model, _, category = _searchable_table((), [], "Search worksheet values")
        category.hide()
        layout.addWidget(page)

        def load_sheet():
            if not sheet.currentText():
                return
            try:
                rows = read_xlsx_sheet(SUPPLIED_BOOKS[book.currentIndex()], sheet.currentText())
            except ValueError as error:
                QMessageBox.warning(dialog, "Archive source", str(error))
                return
            width = max(map(len, rows), default=0)
            model.replace(tuple(f"Column {number}" for number in range(1, width + 1)),
                          [row + ("",) * (width - len(row)) for row in rows])

        def load_book():
            with QSignalBlocker(sheet):
                sheet.clear()
                try:
                    with ZipFile(SUPPLIED_BOOKS[book.currentIndex()]) as source:
                        root = ET.fromstring(source.read("xl/workbook.xml"))
                    sheet.addItems([item.attrib["name"] for item in root.findall(".//main:sheet", _NS)])
                except (OSError, BadZipFile, ET.ParseError, KeyError) as error:
                    QMessageBox.warning(dialog, "Archive source", str(error))
            load_sheet()

        book.currentIndexChanged.connect(load_book)
        sheet.currentIndexChanged.connect(load_sheet)
        load_book()
        dialog.exec()

    def _units_page(self, system_headers, system_rows):
        page = QWidget()
        layout = QVBoxLayout(page)
        converter = QFormLayout()
        self.unit_category = QComboBox()
        self.unit_value = QLineEdit("1")
        self.unit_from = QComboBox()
        self.unit_to = QComboBox()
        self.unit_result = QLabel()
        self.unit_result.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        categories = list(dict.fromkeys(
            item["category"] for item in self._unit_factors
        ))
        self.unit_category.addItems(categories)
        converter.addRow("Quantity", self.unit_category)
        converter.addRow("Value", self.unit_value)
        converter.addRow("From", self.unit_from)
        converter.addRow("To", self.unit_to)
        converter.addRow("Converted Value", self.unit_result)
        layout.addLayout(converter)

        factor_rows = [
            (
                item["category"], item["imperial"], item["metric"],
                item["factor"], item["reciprocal"], item["derivation"],
            )
            for item in self._unit_factors
        ]
        factor_headers = (
            "Quantity", "Imperial Unit", "Metric Unit", "Multiply By",
            "Reverse Factor", "Derivation",
        )
        factor_page, _, _, _ = _searchable_table(
            factor_headers, factor_rows, "Search conversion factors"
        )
        system_page, _, _, _ = _searchable_table(
            system_headers, system_rows, "Search solver unit guidance"
        )
        references = QTabWidget()
        references.addTab(factor_page, "Conversion Factors")
        references.addTab(system_page, "Unit Systems")
        layout.addWidget(references, 1)
        note = QLabel(
            "Temperature offsets are converted as offsets, not multiplicative factors. "
            "Reference data do not change the active project units or inputs."
        )
        note.setWordWrap(True)
        layout.addWidget(note)

        self.unit_category.currentTextChanged.connect(self._refresh_unit_sources)
        self.unit_from.currentTextChanged.connect(self._refresh_unit_targets)
        self.unit_from.currentTextChanged.connect(self._update_unit_result)
        self.unit_to.currentTextChanged.connect(self._update_unit_result)
        self.unit_category.currentTextChanged.connect(self._update_unit_result)
        self.unit_value.textChanged.connect(self._update_unit_result)
        self._refresh_unit_sources()
        return page

    def _refresh_unit_sources(self):
        category = self.unit_category.currentText()
        units = list(dict.fromkeys(
            unit
            for item in self._unit_factors
            if item["category"] == category
            for unit in (item["imperial"], item["metric"])
            if unit and unit != "n/a"
        ))
        with QSignalBlocker(self.unit_from):
            self.unit_from.clear()
            self.unit_from.addItems(units)
        self._refresh_unit_targets()

    def _refresh_unit_targets(self):
        category = self.unit_category.currentText()
        source = self.unit_from.currentText()
        targets = []
        for item in self._unit_factors:
            if item["category"] != category:
                continue
            if item["imperial"] == source and item["metric"] != "n/a":
                targets.append(item["metric"])
            elif item["metric"] == source and item["imperial"] != "n/a":
                targets.append(item["imperial"])
        with QSignalBlocker(self.unit_to):
            self.unit_to.clear()
            self.unit_to.addItems(list(dict.fromkeys(targets)))
        self._update_unit_result()

    def _update_unit_result(self):
        try:
            value = float(self.unit_value.text())
            result = convert_unit_value(
                value, self.unit_category.currentText(), self.unit_from.currentText(),
                self.unit_to.currentText(), self._unit_factors,
            )
            self.unit_result.setText(
                f"{result:.10g} {self.unit_to.currentText()}"
            )
        except ValueError as error:
            self.unit_result.setText(str(error))

    def _materials_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        controls = QHBoxLayout()
        self.material_system = QComboBox()
        self.material_system.addItems(("Metric", "Imperial"))
        controls.addWidget(QLabel("Unit System"))
        controls.addWidget(self.material_system)
        controls.addStretch()
        layout.addLayout(controls)

        headers, rows = material_view(
            self._material_headers, self._material_rows, "Metric"
        )
        table_page, self.material_model, self.material_proxy, self.material_category = (
            _searchable_table(headers, rows, "Search materials")
        )
        layout.addWidget(table_page, 1)
        note = QLabel(
            "Supplied RISA material reference only; entries are not assigned to the "
            "bridge model or independently verified. The workbook flags the Stainless "
            "SS1 unit basis as uncertain."
        )
        note.setWordWrap(True)
        layout.addWidget(note)
        self.material_system.currentTextChanged.connect(self._refresh_material_table)
        return page

    def _refresh_material_table(self):
        headers, rows = material_view(
            self._material_headers, self._material_rows,
            self.material_system.currentText(),
        )
        self.material_model.replace(headers, rows)

    def _project_sections_page(self):
        from bridge_core import MEMBERS, SECTIONS, member_section_id
        from collections import Counter

        counts = Counter(member_section_id(member) for member, _, _ in MEMBERS)
        source = tuple(SECTIONS.items())

        def view(system):
            fields = (("A", "Area", "m²"), ("Iy", "Iy", "m⁴"), ("Iz", "Iz", "m⁴"), ("J", "Catalog J", "m⁴"))
            headers = ("Source Type", "Section ID", "Designation", "Member Count",
                       *(f"{label} ({display_unit(unit, system)})" for _, label, unit in fields),
                       "Torsion Basis", "Verification", "Source")
            rows = []
            for identifier, section in source:
                provenance = section.get("source", "")
                kind = ("Custom" if provenance == "STRUX Custom Section Designer" else
                        "AISC" if provenance.startswith(SHAPE_WORKBOOK.name + " / ") else "Project")
                rows.append((kind, identifier, section["label_metric"], str(counts[identifier]),
                             *(f"{display_value(section[key], unit, system):.8g}" for key, _, unit in fields),
                             section["torsion_basis"], section["verification_status"], provenance))
            return headers, rows

        table, model, _, _ = _searchable_table(*view(METRIC), "Search project or custom sections")
        controls = QHBoxLayout()
        units = QComboBox(table)
        units.setAccessibleName("Project section display units")
        units.addItems(("Imperial", "Metric"))
        units.setCurrentText(self.shape_system.currentText())
        controls.addWidget(QLabel("Unit System"))
        controls.addWidget(units)
        controls.addStretch()
        table.layout().insertLayout(0, controls)
        button = QPushButton("Open Project Section Editor…", table)

        def edit():
            self.accept()
            self.parent()._edit_project(table="Sections")

        button.clicked.connect(edit)
        table.layout().addWidget(button, alignment=Qt.AlignmentFlag.AlignLeft)
        self.shape_system.currentTextChanged.connect(
            lambda value: model.replace(*view(ENGLISH if value == "Imperial" else METRIC))
        )
        units.currentTextChanged.connect(self.shape_system.setCurrentText)
        self.shape_system.currentTextChanged.connect(units.setCurrentText)
        model.replace(*view(ENGLISH if self.shape_system.currentText() == "Imperial" else METRIC))
        return table

    def _shapes_page(self):
        from aisc_section_preview import SectionPreview

        page = QWidget()
        layout = QVBoxLayout(page)
        controls = QHBoxLayout()
        self.shape_system = QComboBox()
        self.shape_system.addItems(("Imperial", "Metric"))
        controls.addWidget(QLabel("Unit System"))
        controls.addWidget(self.shape_system)
        self.shape_scope = QComboBox()
        self.shape_scope.addItems(("All Catalog Sections", "Favorites", "Recently Viewed"))
        controls.addWidget(self.shape_scope)
        self.shape_compare = QPushButton("Compare Sections…")
        self.shape_compare.clicked.connect(self._compare_shapes)
        controls.addWidget(self.shape_compare)
        controls.addStretch()
        layout.addLayout(controls)

        headers, rows = shape_view(self._shape_rows, "Imperial")
        table_page, self.shape_model, self.shape_proxy, family = _searchable_table(
            headers, rows, "Search AISC Shape Designation or Property", pinned_column=1
        )
        self.shape_table = table_page.findChild(QTableView)
        self.shape_pages = self.shape_table.pages
        self.shape_previous = self.shape_table.previous
        self.shape_next = self.shape_table.next
        self.shape_page_label = self.shape_table.range_label
        columns = QPushButton("Choose Columns")
        self.shape_columns = QMenu(columns)
        self.shape_columns.aboutToShow.connect(self._shape_column_actions)
        columns.setMenu(self.shape_columns)
        self.shape_table.navigation.addWidget(columns)
        self.catalog_settings = QSettings("Forth Bridge Project", "Cube Solver Rev 3")
        self.favorites = set(self.catalog_settings.value("reference/aisc-favorites", [], type=list))
        self.recent_shapes = self.catalog_settings.value("reference/aisc-recent", [], type=list)
        self.favorite_button = QPushButton("Add to Favorites")
        self.favorite_button.clicked.connect(self._toggle_shape_favorite)
        self.shape_scope.currentTextChanged.connect(self._filter_shape_scope)
        self.shape_table.clicked.connect(self._remember_shape)
        self.shape_copy = QPushButton("Copy Section Properties")
        self.shape_copy.clicked.connect(self._copy_shape_properties)
        self.shape_details = QTreeWidget()
        self.shape_details.setAccessibleName("Selected AISC section properties")
        self.shape_details.setHeaderLabels(("Property", "Catalog Value"))
        self.shape_details.setRootIsDecorated(True)
        self.shape_details.setAlternatingRowColors(True)
        self.shape_details.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.shape_details.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.shape_details.header().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        property_pages = QHBoxLayout()
        previous_properties = QPushButton("Previous Properties")
        next_properties = QPushButton("Next Properties")
        property_pages.addWidget(previous_properties)
        property_pages.addWidget(next_properties)
        position = self.shape_details.verticalScrollBar()
        previous_properties.clicked.connect(lambda: position.setValue(position.value() - position.pageStep()))
        next_properties.clicked.connect(lambda: position.setValue(position.value() + position.pageStep()))

        def update_property_pages(*_):
            previous_properties.setEnabled(position.value() > position.minimum())
            next_properties.setEnabled(position.value() < position.maximum())

        position.rangeChanged.connect(update_property_pages)
        position.valueChanged.connect(update_property_pages)
        update_property_pages()
        self.shape_preview = SectionPreview()
        inspector = QWidget()
        inspector_layout = QVBoxLayout(inspector)
        inspector_layout.setContentsMargins(0, 0, 0, 0)
        inspector_layout.addWidget(self.shape_preview)
        note_preview = QLabel("Catalog schematic · fillets, corner radii and flange taper omitted")
        note_preview.setWordWrap(True)
        inspector_layout.addWidget(note_preview)
        inspector_layout.addWidget(self.shape_details, 1)
        inspector_layout.addLayout(property_pages)
        actions = QHBoxLayout()
        actions.addWidget(self.favorite_button)
        actions.addWidget(self.shape_copy)
        inspector_layout.addLayout(actions)
        split = QSplitter(Qt.Orientation.Horizontal)
        split.addWidget(table_page)
        split.addWidget(inspector)
        split.setSizes((815, 350))
        split.setStretchFactor(0, 3)
        split.setStretchFactor(1, 1)
        layout.addWidget(split, 1)
        note = QLabel(
            "AISC Shapes Database v16.0 (August 2023), supplied read-only. "
            "Its source disclaimer requires competent examination and verification "
            "before any application. This library does not make design checks."
        )
        note.setWordWrap(True)
        layout.addWidget(note)
        self.shape_table.selectionModel().currentChanged.connect(self._refresh_shape_details)
        self.shape_system.currentTextChanged.connect(self._refresh_shape_table)
        self.shape_table.setCurrentIndex(self.shape_pages.index(0, 1))
        self._refresh_shape_details()
        self.shape_table.fit()
        return page

    def _shape_source(self, index):
        return self.shape_proxy.mapToSource(self.shape_pages.mapToSource(index))

    def _set_shape_page(self, page):
        self.shape_table.set_page(page)
        self._refresh_shape_details()

    def _shape_column_actions(self):
        self.shape_columns.clear()
        for index, header in enumerate(self.shape_model.headers):
            action = self.shape_columns.addAction(header)
            action.setCheckable(True)
            action.setChecked(index not in self.shape_table.hidden_columns)
            action.setEnabled(index != 1)
            action.toggled.connect(lambda visible, column=index: self._set_shape_column(column, visible))

    def _set_shape_column(self, column, visible):
        if visible:
            self.shape_table.hidden_columns.discard(column)
        else:
            self.shape_table.hidden_columns.add(column)
        self.shape_table.fit()

    def _refresh_shape_table(self):
        row = self._shape_source(self.shape_table.currentIndex()).row()
        headers, rows = shape_view(self._shape_rows, self.shape_system.currentText())
        self.shape_model.replace(headers, rows)
        if row >= 0:
            target = self.shape_proxy.mapFromSource(self.shape_model.index(row, 0))
            if target.isValid():
                self.shape_pages.set_page(target.row() // self.shape_pages.size)
                self.shape_table.setCurrentIndex(self.shape_pages.index(self.shape_pages.mapFromSource(target).row(), 1))
            else:
                self._set_shape_page(0)
        else:
            self._set_shape_page(0)
        self.shape_table.fit()
        self._refresh_shape_details()

    def _refresh_shape_details(self, *_):
        self.shape_details.clear()
        index = self._shape_source(self.shape_table.currentIndex())
        system = self.shape_system.currentText()
        self.favorite_button.setEnabled(index.isValid())
        self.shape_copy.setEnabled(index.isValid())
        self.shape_compare.setEnabled(index.isValid())
        if not index.isValid():
            self.favorite_button.setText("Add to Favorites")
            self.shape_preview.set_section(None, system)
            QTreeWidgetItem(self.shape_details, ("Select an AISC Section", ""))
            return
        raw = self._shape_rows[index.row()]
        self.favorite_button.setText("Remove Favorite" if raw[2] in self.favorites else "Add to Favorites")
        self.shape_preview.set_section(raw, system)
        headers, (values,) = shape_view([raw], system)
        metric = system == "Metric"
        alternate = raw[2] if metric else raw[85]
        offset = 82 if metric else 0
        length = "mm" if metric else "in"
        modulus = "10³ mm³" if metric else "in³"
        warping = "10⁹ mm⁶" if metric else "in⁶"
        additional_dimensions = [(f"{label} ({length})", raw[column + offset]) for label, column in (
            ("Height Ht", 8), ("Outside diameter OD", 10), ("Width B", 13),
            ("Wall thickness t", 21), ("Design wall thickness tdes", 23),
        )]
        additional_properties = [(f"{label} ({unit})", raw[column + offset]) for label, column, unit in (
            ("Plastic modulus Zx", 39, modulus), ("Elastic modulus Sx", 40, modulus),
            ("Gyration radius rx", 41, length), ("Plastic modulus Zy", 43, modulus),
            ("Elastic modulus Sy", 44, modulus), ("Gyration radius ry", 45, length),
            ("Warping constant Cw", 50, warping),
        )]
        sections = (
            ("Identification", [("Family", values[0]), ("Designation", values[1]),
                                ("Alternate Designation", alternate)]),
            ("Weight and Dimensions", list(zip(headers[2:8], values[2:8], strict=True)) + additional_dimensions),
            ("Section Properties", list(zip(headers[8:], values[8:], strict=True)) + additional_properties),
        )
        for title, rows in sections:
            group = QTreeWidgetItem(self.shape_details, (title, ""))
            for label, value in rows:
                item = QTreeWidgetItem(group, (label, value.strip() if value and value.strip() not in ("–", "—", "-") else "Unavailable"))
                item.setToolTip(0, label)
                item.setToolTip(1, item.text(1))
            group.setExpanded(True)
        self.shape_details.scrollToTop()

    def _filter_shape_scope(self, *_):
        scope = self.shape_scope.currentText()
        labels = {"Favorites": self.favorites, "Recently Viewed": set(self.recent_shapes)}.get(scope)
        self.shape_proxy.allowed_rows = (
            {index for index, row in enumerate(self._shape_rows) if row[2] in labels}
            if labels is not None else None
        )
        self.shape_proxy.invalidateFilter()
        self._set_shape_page(0)

    def _toggle_shape_favorite(self):
        index = self._shape_source(self.shape_table.currentIndex())
        if index.isValid():
            label = self._shape_rows[index.row()][2]
            self.favorites.symmetric_difference_update({label})
            self.catalog_settings.setValue("reference/aisc-favorites", sorted(self.favorites))
            self._filter_shape_scope()

    def _remember_shape(self, index):
        source = self._shape_source(index)
        if not source.isValid():
            return
        label = self._shape_rows[source.row()][2]
        self.recent_shapes = [label, *(key for key in self.recent_shapes if key != label)][:20]
        self.catalog_settings.setValue("reference/aisc-recent", self.recent_shapes)

    def _copy_shape_properties(self):
        lines = ["Property\tCatalog Value"]
        for group_index in range(self.shape_details.topLevelItemCount()):
            group = self.shape_details.topLevelItem(group_index)
            lines.extend(f"{group.child(row).text(0)}\t{group.child(row).text(1)}"
                         for row in range(group.childCount()))
        QApplication.clipboard().setText("\n".join(lines))

    def _compare_shapes(self):
        selected = self._shape_source(self.shape_table.currentIndex())
        if not selected.isValid():
            return
        first = self._shape_rows[selected.row()]
        candidates = {row[2]: row for row in self._shape_rows if row is not first}
        label, accepted = QInputDialog.getItem(
            self, "Compare AISC sections", "Second section", sorted(candidates), 0, True,
        )
        if not accepted:
            return
        if label not in candidates:
            QMessageBox.warning(self, "Compare AISC sections", "Select a designation from the catalog.")
            return

        system = self.shape_system.currentText()
        second = candidates[label]
        headers, (first_values, second_values) = shape_view([first, second], system)
        dialog = QDialog(self)
        dialog.setWindowTitle(f"AISC Section Comparison · {system}")
        dialog.resize(680, 475)
        layout = QVBoxLayout(dialog)
        comparison = QTreeWidget(dialog)
        comparison.setRootIsDecorated(False)
        comparison.setAlternatingRowColors(True)
        comparison.setHeaderLabels(("Property", first_values[1], second_values[1]))
        comparison.header().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        for heading, left, right in zip(headers, first_values, second_values, strict=True):
            QTreeWidgetItem(comparison, (heading, left or "Unavailable", right or "Unavailable"))
        layout.addWidget(comparison, 1)
        from aisc_section_preview import SectionPreview
        diagrams = QHBoxLayout()
        for record in (first, second):
            preview = SectionPreview()
            preview.set_section(record, system)
            diagrams.addWidget(preview, 1)
        layout.addLayout(diagrams)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        dialog.exec()
