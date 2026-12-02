"""Application-wide Qt styling for STRUX desktop windows."""
from PyQt6.QtCore import QSettings
from PyQt6.QtGui import QActionGroup, QColor, QFont, QPalette
from PyQt6.QtWidgets import QApplication

from strux_brand import BONE, CAFE_NOIR, KOMBU_GREEN, LIGHT_LINEN, MUTED_TAN, NUMERIC_FONT, OLIVE, UI_FONT, WARM_CREAM

CONTENT_FONT_PT = 10


DARK_BG, DARK_PANEL, DARK_EDGE = "#26282B", "#323539", "#555A61"
DARK_TEXT, DARK_ACCENT = "#E9E5DD", "#A8B398"


def appearance_settings():
    return QSettings("Forth Bridge Project", "Cube Solver Rev 3")


def apply_application_style(app, mode="Light"):
    dark = mode == "Dark"
    app.setProperty("struxTheme", "Dark" if dark else "Light")
    app.setFont(QFont(UI_FONT, CONTENT_FONT_PT))
    background, panel = (DARK_BG, DARK_PANEL) if dark else (WARM_CREAM, LIGHT_LINEN)
    text, accent = (DARK_TEXT, DARK_ACCENT) if dark else (KOMBU_GREEN, OLIVE)
    palette = app.palette()
    for role, color in {
        QPalette.ColorRole.Window: background, QPalette.ColorRole.Base: background,
        QPalette.ColorRole.AlternateBase: panel, QPalette.ColorRole.Button: panel,
        QPalette.ColorRole.WindowText: text, QPalette.ColorRole.Text: text,
        QPalette.ColorRole.ButtonText: text, QPalette.ColorRole.Link: text,
        QPalette.ColorRole.Highlight: accent, QPalette.ColorRole.HighlightedText: "#000000",
        QPalette.ColorRole.ToolTipBase: "#34383D" if dark else KOMBU_GREEN,
        QPalette.ColorRole.ToolTipText: BONE,
        QPalette.ColorRole.PlaceholderText: "#B7B9B7" if dark else "#696450",
    }.items():
        palette.setColor(role, QColor(color))
    for role in (QPalette.ColorRole.WindowText, QPalette.ColorRole.Text, QPalette.ColorRole.ButtonText):
        palette.setColor(QPalette.ColorGroup.Disabled, role, QColor("#B5B9AB" if dark else "#81796F"))
    app.setPalette(palette)
    app.setStyleSheet(DARK_STYLESHEET if dark else STYLESHEET)
    from engineering_icons import refresh_engineering_icons
    refresh_engineering_icons(app)


def install_appearance_menu(parent, menu):
    from PyQt6.QtGui import QAction

    settings = appearance_settings()
    app = QApplication.instance()
    group = QActionGroup(parent)
    group.setExclusive(True)

    def select(mode):
        settings.setValue("appearance/theme", mode)
        apply_application_style(app, mode)

    for mode in ("Light", "Dark"):
        action = QAction(f"{mode} Mode", parent, checkable=True)
        action.setChecked(mode == (app.property("struxTheme") or "Light"))
        action.triggered.connect(lambda checked, mode=mode: select(mode) if checked else None)
        group.addAction(action)
        menu.addAction(action)


STYLESHEET = f"""
QWidget {{
    background: {WARM_CREAM};
    color: {KOMBU_GREEN};
}}
QFrame#card {{
    background: {LIGHT_LINEN};
    border: 1px solid {MUTED_TAN};
    border-radius: 5px;
}}
QLabel#cardTitle {{
    color: {KOMBU_GREEN};
    font-size: 11pt;
    font-weight: bold;
    background: transparent;
}}
QPushButton {{
    background: {LIGHT_LINEN};
    border: 1px solid {MUTED_TAN};
    border-radius: 4px;
    padding: 7px 12px;
}}
QPushButton:hover, QPushButton:checked {{
    background: {OLIVE};
    color: black;
    border-color: {KOMBU_GREEN};
}}
QPushButton:default {{
    background: {KOMBU_GREEN};
    color: {BONE};
}}
QToolButton {{
    background: {LIGHT_LINEN};
    color: {KOMBU_GREEN};
    border: 1px solid {MUTED_TAN};
    border-radius: 4px;
    padding: 3px 8px;
}}
QToolButton:hover, QToolButton:checked {{
    background: {OLIVE};
    color: black;
    border-color: {KOMBU_GREEN};
}}
QPushButton:pressed {{
    background: {KOMBU_GREEN};
    color: {BONE};
}}
QPushButton:disabled {{
    color: #81796F;
    background: #E8E2D9;
    border-color: #D4CABB;
}}
QLineEdit, QComboBox, QTableWidget, QTextEdit {{
    background: {LIGHT_LINEN};
    color: {KOMBU_GREEN};
    border: 1px solid {MUTED_TAN};
    border-radius: 4px;
    selection-background-color: {OLIVE};
    selection-color: black;
}}
QDoubleSpinBox, QSpinBox {{
    font-family: "{NUMERIC_FONT}", monospace;
}}
QLineEdit, QComboBox, QTextEdit {{
    padding: 5px 7px;
}}
QComboBox QAbstractItemView {{
    background: {LIGHT_LINEN};
    color: {KOMBU_GREEN};
    selection-background-color: {OLIVE};
    selection-color: black;
    border: 1px solid {MUTED_TAN};
}}
QTableView {{
    background-color: {WARM_CREAM};
    alternate-background-color: {LIGHT_LINEN};
    color: {KOMBU_GREEN};
    selection-background-color: {OLIVE};
    selection-color: black;
    gridline-color: {MUTED_TAN};
    border-radius: 4px;
}}
QTableWidget::item {{
    color: {KOMBU_GREEN};
    padding: 5px;
}}
QTableView::item:selected {{
    background: {OLIVE};
    color: black;
}}
QCheckBox {{
    spacing: 7px;
}}
QCheckBox::indicator {{
    width: 16px;
    height: 16px;
}}
QSplitter::handle {{
    background: {MUTED_TAN};
}}
QSplitter::handle:horizontal {{
    width: 3px;
}}
QSplitter::handle:vertical {{
    height: 3px;
}}
QTabWidget::pane {{
    border: 1px solid {MUTED_TAN};
    background: {WARM_CREAM};
    border-radius: 5px;
    top: -1px;
}}
QTabBar::tab {{
    background: {LIGHT_LINEN};
    color: {CAFE_NOIR};
    border: 1px solid {MUTED_TAN};
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    padding: 9px 18px;
    margin-right: 3px;
}}
QTabBar::tab:selected {{
    background: {OLIVE};
    color: black;
    font-weight: bold;
    border-bottom-color: {OLIVE};
}}
QTabBar::tab:hover:!selected {{
    background: {OLIVE};
    color: black;
}}
QWidget#StruxHeader, QToolBar#QuickAccess, QLabel#StruxLogo {{
    background: {KOMBU_GREEN};
    color: {BONE};
    border: none;
}}
QTabWidget#StructuralRibbon::pane {{
    border: none;
    top: 0;
}}
QTabWidget#StructuralRibbon QTabBar::tab {{
    padding: 5px 12px;
}}
QWidget#RibbonFileCorner {{ background: transparent; }}
QToolButton#WorkspaceFile {{
    padding: 4px 19px 4px 9px;
    background: {KOMBU_GREEN};
    color: {BONE};
}}
QToolButton#WorkspaceFile:hover {{
    background: {OLIVE};
    color: black;
}}
QToolButton#WorkspaceFile::menu-indicator {{
    subcontrol-origin: border;
    subcontrol-position: right center;
    right: 5px;
}}
QToolButton[ribbonCommand="true"] {{
    padding: 3px 4px;
}}
QToolButton[ribbonCommand="true"]:pressed {{
    background: {KOMBU_GREEN};
    color: {BONE};
}}
QToolButton[ribbonCommand="true"]:disabled {{
    color: #81796F;
    background: #E8E2D9;
    border-color: #D4CABB;
}}
QLabel#RibbonGroupCaption {{
    font-size: 8pt;
    color: {CAFE_NOIR};
}}
QFrame#RibbonGroupSeparator, QFrame#WorkspaceSeparator {{
    background: {MUTED_TAN};
}}
QFrame#CentralWorkspace {{
    border: 1px solid {MUTED_TAN};
}}
QFrame#WorkspaceDockOutline {{
    border: 1px solid {CAFE_NOIR};
    background: transparent;
}}
QDockWidget#StructuralExplorer::title, QDockWidget#StructuralProperties::title {{
    background: {LIGHT_LINEN};
    text-align: left;
    padding: 4px 6px;
}}
QFrame#WorkspaceDetail {{
    background: {LIGHT_LINEN};
}}
QTabWidget#WorkspaceTabs QTabBar::tab {{
    padding-left: 12px;
    padding-right: 12px;
}}
QTabWidget#WorkspaceTabs::pane {{
    border: none;
    top: 0;
}}
QHeaderView::section {{
    background: {LIGHT_LINEN};
    color: {KOMBU_GREEN};
    border: 0px;
    border-bottom: 1px solid {MUTED_TAN};
    padding: 8px 6px;
}}
QMenu, QToolTip {{
    border: 1px solid {MUTED_TAN};
    border-radius: 4px;
    padding: 3px;
}}
QMenu::item:selected {{
    background: {OLIVE};
    color: black;
}}
QScrollBar:vertical {{
    width: 10px;
}}
QScrollBar:horizontal {{
    height: 10px;
}}
QScrollBar {{
    background: {LIGHT_LINEN};
    border: none;
    border-radius: 5px;
}}
QScrollBar::handle {{
    background: {OLIVE};
    border: 1px solid {LIGHT_LINEN};
    border-radius: 5px;
    min-width: 24px;
    min-height: 24px;
}}
QScrollBar::handle:hover {{
    background: {KOMBU_GREEN};
}}
QScrollBar::add-line, QScrollBar::sub-line {{
    width: 0px;
    height: 0px;
}}
QScrollBar::add-page, QScrollBar::sub-page {{
    background: transparent;
}}
"""

DARK_STYLESHEET = (
    STYLESHEET
    .replace(f"    color: {KOMBU_GREEN};", f"    color: {DARK_TEXT};")
    .replace(f"    color: {CAFE_NOIR};", f"    color: {DARK_TEXT};")
    .replace(f"border-color: {KOMBU_GREEN};", f"border-color: {DARK_EDGE};")
    .replace(f"    background: {KOMBU_GREEN};", "    background: #343B35;")
    .replace(WARM_CREAM, DARK_BG)
    .replace(LIGHT_LINEN, DARK_PANEL)
    .replace(MUTED_TAN, DARK_EDGE)
    .replace(OLIVE, DARK_ACCENT)
    .replace("#81796F", "#B5B9AB")
    .replace("#E8E2D9", "#2C2E31")
    .replace("#D4CABB", DARK_EDGE)
)
