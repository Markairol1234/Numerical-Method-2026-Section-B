"""Offline help and application credits."""
from importlib.metadata import PackageNotFoundError, version
from platform import python_version

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QDesktopServices, QPixmap
from PyQt6.QtWidgets import QDialog, QDialogButtonBox, QLabel, QMessageBox, QTextBrowser, QVBoxLayout

from academic_identity import ROOT, academic_identity, credit_lines
from inspection_tables import add_document_navigation
from strux_brand import NAME, STACKED_LOGO, SUBTITLE

HELP_DOCUMENTS = {
    "Illustrated User Manual": "documentation/user_manual/Forth_Bridge_User_Manual.pdf",
    "Installation Guide": "INSTALLATION_GUIDE.md",
    "Benchmark and Validation Report": "documentation/validation/Forth_Bridge_Validation_Report.pdf",
    "Technical Defense Guide": "documentation/presentation/TECHNICAL_DEFENSE_GUIDE.md",
    "Academic Limitations": "verification/PHASE_12_FINAL_ACCEPTANCE.md",
}


def open_help_document(parent, label):
    path = ROOT / HELP_DOCUMENTS[label]
    if path.is_file() and QDesktopServices.openUrl(QUrl.fromLocalFile(str(path))):
        return
    QMessageBox.warning(parent, label, f"Could not open the packaged document.\n\n{path}")


def about_dialog(parent):
    identity = academic_identity()
    dependencies = []
    for package in ("NumPy", "SciPy", "Matplotlib", "PyQt6", "PyOpenGL", "pyqtgraph"):
        try:
            dependencies.append(f"{package} {version(package)}")
        except PackageNotFoundError:
            dependencies.append(f"{package} unavailable")

    dialog = QDialog(parent)
    dialog.setWindowTitle(f"About {NAME}")
    dialog.resize(590, 480)
    layout = QVBoxLayout(dialog)
    wordmark = QLabel(parent=dialog)
    wordmark.setAccessibleName(f"{NAME} — {SUBTITLE}")
    wordmark.setPixmap(QPixmap(str(STACKED_LOGO)).scaledToWidth(220, Qt.TransformationMode.SmoothTransformation))
    layout.addWidget(wordmark, alignment=Qt.AlignmentFlag.AlignHCenter)
    details = QTextBrowser(dialog)
    details.setPlainText("\n".join((
        f"Academic project — {identity['title']}",
        f"{identity['release']} · verified base {identity['verified_base']}",
        "", *credit_lines(identity), "",
        "Academic software for studying linear-elastic 3D frame analysis, load "
        "cases and combinations, member actions, displacement and equilibrium.",
        "",
        "Renderers: OpenGL (optional hardware acceleration) and Matplotlib (fallback).",
        f"Runtime: Python {python_version()} · " + " · ".join(dependencies),
        "",
        "Model assumptions are provisional. GEO-001, resistance, serviceability and "
        "regulatory validation remain open. For coursework only.",
    )))
    layout.addWidget(details)
    add_document_navigation(layout, details)
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, parent=dialog)
    buttons.rejected.connect(dialog.reject)
    manual = buttons.addButton("User Manual", QDialogButtonBox.ButtonRole.ActionRole)
    manual.clicked.connect(lambda: open_help_document(dialog, "Illustrated User Manual"))
    layout.addWidget(buttons)
    return dialog


def install_help(parent, commands, shortcuts):
    menu = commands.addMenu("Help")
    for label in HELP_DOCUMENTS:
        menu.addAction(label, lambda checked=False, name=label: open_help_document(parent, name))
    menu.addAction(shortcuts)
    menu.addSeparator()
    menu.addAction("About", lambda: about_dialog(parent).exec())
