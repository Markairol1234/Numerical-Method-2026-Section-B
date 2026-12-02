"""Offline engineering glyphs shared by the Qt command surfaces."""
from functools import lru_cache
from pathlib import Path

from PyQt6.QtCore import QByteArray, Qt
from PyQt6.QtGui import QIcon, QPainter, QPixmap
from PyQt6.QtSvg import QSvgRenderer


ROOT = Path(__file__).resolve().parent / "assets" / "icons"
_icon_names = {}


def engineering_icon(name):
    from PyQt6.QtWidgets import QApplication

    app = QApplication.instance()
    return _engineering_icon(name, bool(app and app.property("struxTheme") == "Dark"))


@lru_cache(maxsize=None)
def _engineering_icon(name, dark):
    source = ROOT / f"{name}.svg"
    icon = QIcon(str(source))
    if dark and source.is_file():
        svg = source.read_bytes().replace(b"#3b503e", b"#e5d7c4")
        renderer = QSvgRenderer(QByteArray(svg))
        icon = QIcon()
        for size in (24, 36, 48, 72):
            pixmap = QPixmap(size, size)
            pixmap.fill(Qt.GlobalColor.transparent)
            painter = QPainter(pixmap)
            renderer.render(painter)
            painter.end()
            icon.addPixmap(pixmap)
    if not icon.isNull():
        _icon_names[icon.cacheKey()] = name
    return icon


def refresh_engineering_icons(app):
    from PyQt6.QtGui import QAction
    from PyQt6.QtWidgets import QAbstractButton, QTreeWidget, QTreeWidgetItemIterator

    for window in app.topLevelWidgets():
        for kind in (QAction, QAbstractButton):
            for item in window.findChildren(kind):
                name = _icon_names.get(item.icon().cacheKey())
                if name:
                    item.setIcon(engineering_icon(name))
        for tree in window.findChildren(QTreeWidget):
            iterator = QTreeWidgetItemIterator(tree)
            while (item := iterator.value()) is not None:
                for column in range(item.columnCount()):
                    name = _icon_names.get(item.icon(column).cacheKey())
                    if name:
                        item.setIcon(column, engineering_icon(name))
                iterator += 1
