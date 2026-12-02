"""Qt configuration and vector preview for Phase 10 publication commands."""
from io import BytesIO
from pathlib import Path

from PyQt6.QtCore import QByteArray, Qt, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtSvgWidgets import QSvgWidget
from PyQt6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout,
    QGridLayout, QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPushButton, QSizePolicy, QVBoxLayout,
)

from calculation_package import ReportOptions, SCOPES, SECTIONS, report_identities
from structural_drawings import DrawingOptions, VIEWS, current_drawing_model, drawing_figure, export_drawing, export_drawing_set
from engineering_units import METRIC
from member_report_overview import card


def configure_report(window):
    dialog = QDialog(window)
    dialog.setWindowTitle("Calculation Report")
    layout = QVBoxLayout(dialog)
    form = QFormLayout()
    layout.addLayout(form)
    scope = QComboBox()
    scope.addItems(SCOPES)
    current = window._analysis_state() == "current"
    scope.setEnabled(current)
    form.addRow("Executed Result Scope", scope)
    author = QLineEdit()
    form.addRow("Author or Team (Optional)", author)
    if not current:
        info = QLabel("Current analysis is required for numerical sections. Model, loading and drawing sections are available.")
        info.setWordWrap(True)
        layout.addWidget(info)
    sections = {name: QCheckBox(name.title()) for name in SECTIONS}
    for name, item in sections.items():
        numeric = name in ("Analysis results", "Governing force envelopes", "Selected members", "Result diagrams")
        item.setEnabled(current or not numeric)
        item.setChecked(item.isEnabled())
        layout.addWidget(item)
    views = QGridLayout()
    drawing_checks = {}
    for index, (key, (number, _, _)) in enumerate(VIEWS.items()):
        item = drawing_checks[key] = QCheckBox(f"{number} {key.title()}")
        item.setChecked(True)
        views.addWidget(item, index // 3, index % 3)
    layout.addLayout(views)
    labels = QHBoxLayout()
    representatives = QCheckBox("Representative IDs on Drawings")
    selected = QCheckBox("Selected ID on Drawings")
    labels.addWidget(representatives)
    labels.addWidget(selected)
    layout.addLayout(labels)
    for item in (*drawing_checks.values(), representatives, selected):
        sections["Structural drawings"].toggled.connect(item.setEnabled)
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
    layout.addWidget(buttons)
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    if dialog.exec() != QDialog.DialogCode.Accepted:
        return None
    return ReportOptions(tuple(key for key, widget in sections.items() if widget.isChecked()),
                         scope.currentText(),
                         tuple(key for key, widget in drawing_checks.items() if widget.isChecked()),
                         author.text().strip(), drawing_labels=representatives.isChecked(),
                         drawing_selected=window._selected if selected.isChecked() else None)


def recover_report_envelopes(window, options):
    """Use the existing snapshot worker and reject changes before publication."""
    if "Governing force envelopes" not in options.sections:
        return None
    identities = report_identities(window, window.model, options)
    if not identities:
        return None

    from result_envelope_dialog import EnvelopeJob

    snapshot = window._envelope_snapshot(identities)
    provenance = window._result_provenance()
    analysis = window.analysis_results

    class Progress(QDialog):
        def reject(self):
            job.requestInterruption()
            cancel.setEnabled(False)
            status.setText("Cancelling after the current scenario…")

    dialog = Progress(window)
    dialog.setWindowTitle("Recovering Report Envelopes")
    layout = QVBoxLayout(dialog)
    status = QLabel("Preparing executed scenarios…")
    layout.addWidget(status)
    cancel = QPushButton("Cancel")
    layout.addWidget(cancel)
    job = EnvelopeJob(lambda progress: type(window)._reduce_envelope_snapshot(snapshot, progress=progress), dialog)
    job.progress.connect(status.setText)
    job.finished.connect(dialog.accept)
    cancel.clicked.connect(dialog.reject)
    job.start()
    dialog.exec()
    job.wait()
    try:
        if job.isInterruptionRequested():
            return False
        if job.error:
            raise ValueError(job.error)
        if (window._analysis_state() != "current" or window.analysis_results is not analysis
                or window._result_provenance() != provenance
                or report_identities(window, window.model, options) != identities):
            raise ValueError("The project, analysis or scenario changed. Generate the report again.")
        return job.result
    finally:
        dialog.deleteLater()


class DrawingDialog(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.window = window
        self.model = current_drawing_model(window)
        self.setWindowTitle("Structural Drawings")
        screen = self.screen().availableGeometry()
        self.resize(min(1120, screen.width() - 24), min(700, screen.height() - 64))
        self.setSizeGripEnabled(True)
        self.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint)
        self.layout_box = QVBoxLayout(self)
        workspace = QHBoxLayout()
        self.layout_box.addLayout(workspace, 1)
        controls, controls_layout = card("Drawing Options")
        controls.setMaximumWidth(292)
        controls.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        workspace.addWidget(controls)
        form = QFormLayout()
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapAllRows)
        controls_layout.addLayout(form)
        self.view = QComboBox()
        self.view.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.view.setMinimumContentsLength(20)
        for key, (number, label, _) in VIEWS.items():
            self.view.addItem(f"{number} · {label}", key)
        form.addRow("Drawing Sheet", self.view)
        self.group = QComboBox()
        self.group.addItem("All member groups", "")
        for name in sorted(set(self.model.groups.values())):
            self.group.addItem(name.replace('_', ' ').title(), name)
        form.addRow("Linework", self.group)
        self.author = QLineEdit()
        form.addRow("Author (Optional)", self.author)
        flags = QGridLayout()
        self.flags = {}
        for index, (key, label, default) in enumerate((
            ("members", "Members", True), ("supports", "Supports", True),
            ("nodes", "Nodes", False), ("context", "Visual Context", False),
            ("dimensions", "Dimensions", True), ("axes", "Axes and Grid", True),
            ("group_labels", "Representative IDs", False), ("label_selected", "Selected ID", False),
        )):
            check = self.flags[key] = QCheckBox(label)
            check.setChecked(default)
            flags.addWidget(check, index // 2, index % 2)
            check.toggled.connect(self.refresh)
        controls_layout.addLayout(flags)
        controls_layout.addStretch(1)
        preview, preview_layout = card("Sheet Preview")
        workspace.addWidget(preview, 1)
        self.canvas = QSvgWidget()
        self.canvas.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self.canvas.setMinimumSize(185, 120)
        preview_layout.addWidget(self.canvas, 1)
        footer = QHBoxLayout()
        self.layout_box.addLayout(footer)
        self.open_after_saving = QCheckBox("Open After Saving")
        footer.addWidget(self.open_after_saving)
        footer.addStretch(1)
        for suffix in ("svg", "pdf"):
            button = QPushButton(f"Save {suffix.upper()}…")
            button.clicked.connect(lambda checked, suffix=suffix: self.save(suffix))
            footer.addWidget(button)
        drawing_set = QPushButton("Save Drawing Set PDF…")
        drawing_set.clicked.connect(lambda: self.save("pdf", drawing_set=True))
        footer.addWidget(drawing_set)
        close = QPushButton("Close")
        close.clicked.connect(self.accept)
        footer.addWidget(close)
        self.view.currentIndexChanged.connect(self.refresh)
        self.group.currentIndexChanged.connect(self.refresh)
        self.author.editingFinished.connect(self.refresh)
        self.refresh()

    def current_options(self):
        values = {key: item.isChecked() for key, item in self.flags.items()}
        selected = self.window._selected if values.pop("label_selected") else None
        return DrawingOptions(**values, author=self.author.text().strip(), group=self.group.currentData() or "",
                              selected=selected, unit_system=getattr(self.window, "unit_system", METRIC))

    def refresh(self):
        figure = drawing_figure(self.model, self.view.currentData(), self.current_options())
        with BytesIO() as buffer:
            figure.savefig(buffer, format="svg")
            self.canvas.load(QByteArray(buffer.getvalue()))
        self.canvas.renderer().setAspectRatioMode(Qt.AspectRatioMode.KeepAspectRatio)

    def save(self, suffix, *, drawing_set=False):
        filename = "Structural-Drawing-Set.pdf" if drawing_set else VIEWS[self.view.currentData()][0] + "." + suffix
        path, _ = QFileDialog.getSaveFileName(self, "Save vector drawing", filename, f"{suffix.upper()} (*.{suffix})")
        if not path:
            return
        path = Path(path)
        if not path.suffix:
            path = path.with_suffix("." + suffix)
        try:
            if current_drawing_model(self.window).publication_key != self.model.publication_key:
                raise ValueError("The active project or analysis changed. Reopen the drawing preview before exporting.")
            options = self.current_options()
            if drawing_set:
                export_drawing_set(path, self.model, author=options.author, group_labels=options.group_labels,
                                   selected=options.selected, unit_system=options.unit_system)
            else:
                export_drawing(path, drawing_figure(self.model, self.view.currentData(), options))
        except (OSError, ValueError) as error:
            QMessageBox.critical(self, "Drawing export failed", str(error))
        else:
            self.window.statusBar().showMessage(f"Drawing saved to {path}")
            if self.open_after_saving.isChecked() and not QDesktopServices.openUrl(
                QUrl.fromLocalFile(str(path.absolute()))
            ):
                QMessageBox.information(self, "Drawing saved", f"The drawing was saved, but Windows could not open it:\n{path}")


def open_structural_drawings(window):
    try:
        dialog = DrawingDialog(window)
    except (OSError, ValueError) as error:
        QMessageBox.critical(window, "Drawing preview unavailable", str(error))
        return
    try:
        dialog.exec()
    finally:
        dialog.deleteLater()
