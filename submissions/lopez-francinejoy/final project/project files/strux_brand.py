"""Shared STRUX identity for the desktop interface and poster."""
from pathlib import Path
import sys

NAME = "STRUX"
SUBTITLE = "3D STRUCTURAL ANALYSIS"
CAFE_NOIR = "#4C3D19"
KOMBU_GREEN = "#354024"
MOSS_GREEN = "#889063"
TAN = "#CFBB99"
BONE = "#E5D7C4"
WARM_CREAM = "#F6F2EA"
LIGHT_LINEN = "#ECE3D5"
MUTED_TAN = "#D9CBB6"
OLIVE = "#748256"
CONTEXT_COLOR = "#69523B"
UI_FONT = "Segoe UI"
NUMERIC_FONT = "Consolas"

ASSETS = Path(__file__).resolve().parent / "assets"
ICON = ASSETS / "strux-icon.png"
WORDMARK = ASSETS / "strux-wordmark.png"
HEADER_ICON = ASSETS / "strux-header-icon.png"
HEADER_WORDMARK = ASSETS / "strux-header-wordmark.png"
STACKED_LOGO = ASSETS / "strux-logo-stacked.png"
HORIZONTAL_LOGO = ASSETS / "strux-logo-horizontal.png"
PLATFORM_ICON = ASSETS / (
    "strux-icon.ico" if sys.platform == "win32" else
    "strux-icon.icns" if sys.platform == "darwin" else "strux-icon.png"
)
WINDOW_ICON = PLATFORM_ICON if sys.platform == "win32" else ICON


def application_icon():
    from PyQt6.QtGui import QIcon

    icon = QIcon(str(PLATFORM_ICON))
    return icon if not icon.isNull() else QIcon(str(ICON))


def recent_project_settings():
    from PyQt6.QtCore import QSettings

    return QSettings("Forth Bridge Project", "Cube Solver Rev 3")


def remember_project(path):
    from project_workspace import PROJECT_SUFFIX

    path = Path(path).resolve()
    if path.suffix.lower() == PROJECT_SUFFIX:
        settings = recent_project_settings()
        recent = settings.value("strux/recentFiles", [], type=list)
        settings.setValue("strux/recentFiles", [str(path), *(item for item in recent if item != str(path))][:10])


def set_taskbar_identity() -> None:
    if sys.platform == "win32":
        from ctypes import c_long, c_wchar_p, windll

        set_app_id = windll.shell32.SetCurrentProcessExplicitAppUserModelID
        set_app_id.argtypes = (c_wchar_p,)
        set_app_id.restype = c_long
        set_app_id("STRUX.Academic.ForthBridge")
