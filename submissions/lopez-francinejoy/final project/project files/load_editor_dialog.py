"""Structured staging of the existing project load configuration."""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QAbstractItemView, QCheckBox, QDialog, QDialogButtonBox, QHBoxLayout,
    QHeaderView, QLabel, QListWidget, QListWidgetItem, QMessageBox,
    QPushButton, QTabWidget, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

import bridge_core as core
from load_configuration import CONFIG_KEYS
from manual_load_sheet import ManualLoadSheet, configuration_from_rows


class LoadEditorDialog(QDialog):
    def __init__(self, workspace, parent):
        super().__init__(parent)
        self.workspace = workspace
        from engineering_units import METRIC
        self.unit_system = getattr(parent, "unit_system", METRIC)
        self.setWindowTitle("Edit Loads and Combinations")
        self.resize(980, 620)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget(self)
        layout.addWidget(self.tabs)
        self.cases = self.table("Load Cases", ("ID", "Name", "Source", "Description"))
        self.loads = ManualLoadSheet(workspace, None, self, embedded=True)
        self.tabs.addTab(self.loads, "Manual Loads")
        options = QWidget()
        combinations_layout = QVBoxLayout(options)
        combinations_layout.addWidget(QLabel("Generated definitions are read-only. Use one row per case factor for user combinations."))
        self.generated = self.make_table(("ID", "Name", "Classification", "Signed case factors", "Execution"))
        combinations_layout.addWidget(self.generated)
        self.factors = self.make_table(("Combination ID", "Name", "Case ID", "Factor"), editable=True)
        combinations_layout.addWidget(self.factors)
        toolbar = QHBoxLayout()
        for label, callback in (("Add factor row", self.add_factor), ("Delete selected rows", self.delete_factors)):
            button = QPushButton(label)
            button.clicked.connect(callback)
            toolbar.addWidget(button)
        toolbar.addStretch()
        combinations_layout.addLayout(toolbar)
        self.tabs.addTab(options, "Load Combinations")
        execution = QWidget()
        execution_layout = QVBoxLayout(execution)
        self.defaults = QCheckBox("Use the default execution scope")
        self.selection = QListWidget()
        execution_layout.addWidget(self.defaults)
        execution_layout.addWidget(self.selection)
        self.defaults.toggled.connect(self.update_defaults)
        self.tabs.addTab(execution, "Execution Settings")
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Apply | QDialogButtonBox.StandardButton.Cancel)
        apply = buttons.button(QDialogButtonBox.StandardButton.Apply)
        apply.setText("Validate and Apply")
        apply.clicked.connect(self.apply)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self.original = {key: workspace.settings[key] for key in CONFIG_KEYS if key in workspace.settings}
        params = getattr(parent, "_current_load_params", lambda: {})()
        generated_settings = {key: value for key, value in workspace.settings.items() if key not in CONFIG_KEYS}
        self.generated_cases, self.generated_combos, executed = core.configured_loads(generated_settings, params)
        self.default_ids = {combo.id for combo in executed}
        stored = self.original.get("execute_combination_ids")
        self.explicit = self.default_ids.copy() if stored is None else set(stored)
        self.defaults.setChecked(stored is None)
        for record in self.original.get("user_combinations", ()):
            for case, factor in record["factors"].items():
                self.append(self.factors, (record["id"], record["name"], case, factor))
        self.sync_views()
        self.tabs.currentChanged.connect(lambda _: self.sync_views())
        self.generated.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)

    @staticmethod
    def make_table(headings, *, editable=False):
        table = QTableWidget(0, len(headings))
        table.setHorizontalHeaderLabels(headings)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        table.horizontalHeader().setStretchLastSection(True)
        table.setAlternatingRowColors(True)
        table.setStyleSheet("QTableView { alternate-background-color: palette(alternate-base); }")
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        if not editable:
            table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        return table

    def table(self, title, columns):
        table = self.make_table(columns)
        self.tabs.addTab(table, title)
        return table

    @staticmethod
    def append(table, values):
        row = table.rowCount()
        table.insertRow(row)
        for column, value in enumerate(values):
            item = QTableWidgetItem(str(value))
            item.setToolTip(str(value))
            table.setItem(row, column, item)

    def add_factor(self):
        selected = self.factors.currentRow()
        prefix = [self.factors.item(selected, i).text() for i in range(2)] if selected >= 0 else ["", ""]
        self.append(self.factors, (*prefix, "", ""))
        row = self.factors.rowCount() - 1
        self.factors.setCurrentCell(row, 2 if selected >= 0 else 0)
        self.factors.editItem(self.factors.currentItem())

    def delete_factors(self):
        for row in sorted({item.row() for item in self.factors.selectedItems()}, reverse=True):
            self.factors.removeRow(row)

    def user_combinations(self):
        combos = {}
        for row in range(self.factors.rowCount()):
            values = [self.factors.item(row, i).text().strip() for i in range(4)]
            try:
                identifier, case, factor = int(values[0]), str(int(values[2])), float(values[3])
                combo = combos.setdefault(identifier, {"id": identifier, "name": values[1], "factors": {}})
                if combo["name"] != values[1] or case in combo["factors"]:
                    raise ValueError("Use a consistent name and one factor per case.")
                combo["factors"][case] = factor
            except ValueError as error:
                raise ValueError(f"Combination row {row + 1}: {error}") from error
        return list(combos.values())

    def capture_selection(self):
        if not self.selection.isEnabled():
            return
        for i in range(self.selection.count()):
            item = self.selection.item(i)
            identifier = item.data(Qt.ItemDataRole.UserRole)
            if item.checkState() == Qt.CheckState.Checked:
                self.explicit.add(identifier)
            else:
                self.explicit.discard(identifier)

    def update_defaults(self, use_default):
        if use_default:
            self.capture_selection()
        self.selection.setEnabled(not use_default)
        if hasattr(self, "generated_combos"):
            self.sync_views(capture=False)

    def sync_views(self, *, capture=True):
        if capture:
            self.capture_selection()
        selected = self.default_ids if self.defaults.isChecked() else self.explicit
        self.cases.setRowCount(0)
        for case in self.generated_cases:
            self.append(self.cases, (case.id, case.name, "Generated", case.description))
        for identifier, name in dict((row[0], row[1]) for row in self.loads.assignments).items():
            self.append(self.cases, (identifier, name, "Manual", "User-assigned project loads"))
        self.generated.setRowCount(0)
        self.selection.clear()
        choices = {}
        for combo in self.generated_combos:
            factors = ", ".join(f"C{case} × {factor:+g}" for case, factor in combo.factors.items())
            self.append(self.generated, (combo.id, combo.name, combo.design_method, factors,
                                         "Selected" if combo.id in selected else "Excluded"))
            choices[combo.id] = combo.name
        for row in range(self.factors.rowCount()):
            id_text, name = (self.factors.item(row, col).text() for col in range(2))
            if id_text.strip().isdigit():
                choices.setdefault(int(id_text), name)
        for identifier in sorted(set(choices) | selected):
            label = choices.get(identifier, "Undefined selection")
            item = QListWidgetItem(f"{identifier} · {label}", self.selection)
            item.setData(Qt.ItemDataRole.UserRole, identifier)
            item.setCheckState(Qt.CheckState.Checked if identifier in selected else Qt.CheckState.Unchecked)

    def configuration(self):
        self.capture_selection()
        config = configuration_from_rows(self.loads.assignments, self.original)
        config["user_combinations"] = self.user_combinations()
        config["execute_combination_ids"] = None if self.defaults.isChecked() else sorted(self.explicit)
        for key in CONFIG_KEYS:
            if key not in self.original and config[key] in ([], None):
                config.pop(key)
        return config

    def apply(self):
        try:
            self.workspace.set_load_configuration(self.configuration())
        except (OSError, ValueError, OverflowError) as error:
            QMessageBox.warning(self, "Invalid load configuration", str(error))
            return
        self.accept()
