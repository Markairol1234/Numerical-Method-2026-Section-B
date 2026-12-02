"""Open and copy the bundled reference-model A1 poster."""
from pathlib import Path

from PyQt6.QtCore import QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import QFileDialog, QMessageBox

from academic_identity import ROOT
from project_workspace import check_export_destination
from result_publication import adjacent_staging_file, publish_staged_file

POSTER = Path("documentation/poster/final/STRUX_Forth_Bridge_A1_Final")
FORMATS = {"PDF (*.pdf)": ".pdf", "PNG (*.png)": ".png"}


def open_poster(window, suffix):
    source = (ROOT / POSTER).with_suffix(suffix)
    try:
        with source.open("rb") as file:
            file.read(1)
    except PermissionError as error:
        QMessageBox.warning(window, "A1 Academic Poster",
                            f"The app was denied read access to the bundled poster. Check the file's access permissions.\n\n{source}\n{error}")
        return
    except OSError as error:
        QMessageBox.warning(window, "A1 Academic Poster",
                            f"Could not read the bundled poster.\n\n{source}\n{error}")
        return
    try:
        if QDesktopServices.openUrl(QUrl.fromLocalFile(str(source))):
            return
        raise OSError("Windows or the desktop could not open the file. Check your default file viewer.")
    except OSError as error:
        QMessageBox.warning(window, "A1 Academic Poster",
                            f"Could not open the poster in the default viewer.\n\n{source}\n{error}")


def save_poster_as(window):
    name, chosen = QFileDialog.getSaveFileName(
        window, "Save prepared A1 poster", POSTER.with_suffix(".pdf").name,
        ";;".join(FORMATS), options=QFileDialog.Option.DontConfirmOverwrite,
    )
    if not name:
        return
    try:
        destination = Path(name)
        suffix = FORMATS[chosen]
        if destination.suffix and destination.suffix.lower() not in FORMATS.values():
            raise ValueError("Choose a PDF or PNG filename.")
        if destination.suffix.lower() != suffix:
            destination = destination.with_suffix(suffix)
        check_export_destination(destination)
        source = (ROOT / POSTER).with_suffix(suffix)
        if (destination.resolve() == source.resolve()
                or destination.stem.casefold() == "original_forth_bridge_a1_poster"):
            raise ValueError("Choose a different name or folder for the poster copy.")
        existing = destination.stat() if destination.exists() else None
        if existing is not None:
            if not destination.is_file() or destination.resolve().is_relative_to(ROOT):
                raise ValueError("Choose a fresh destination outside the application files.")
            reply = QMessageBox.question(
                window, "Replace poster copy?", f"Replace the existing file?\n\n{destination}",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
        content = source.read_bytes()
        with adjacent_staging_file(destination) as staged:
            staged.write_bytes(content)
            if staged.read_bytes() != content:
                raise OSError("The copied poster did not match the bundled file.")
            if existing is None:
                publish_staged_file(staged, destination)
            else:
                check_export_destination(destination)
                current = destination.stat()
                if (existing.st_dev, existing.st_ino, existing.st_size, existing.st_mtime_ns) != (
                        current.st_dev, current.st_ino, current.st_size, current.st_mtime_ns):
                    raise OSError("The destination changed. Choose a fresh filename and try again.")
                staged.replace(destination)
        window.statusBar().showMessage(f"A1 poster copy saved to {destination}", 8000)
    except (KeyError, OSError, ValueError) as error:
        QMessageBox.warning(window, "Save A1 Academic Poster", str(error))


def install_poster_menu(window, publication):
    menu = publication.addMenu("A1 Academic Poster")
    menu.setToolTipsVisible(True)
    description = "Final A1 landscape poster for the bundled reference model. PNG is 300 DPI."
    menu.menuAction().setToolTip(description)
    for label, suffix in (("PDF", ".pdf"), ("PNG", ".png")):
        action = menu.addAction(f"Open A1 Poster ({label})", lambda checked=False, ext=suffix: open_poster(window, ext))
        action.setToolTip(description)
    save = menu.addAction("Save Poster As…", lambda: save_poster_as(window))
    save.setToolTip("Copy the prepared reference poster as a PDF or PNG.")
