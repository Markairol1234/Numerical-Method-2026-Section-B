"""Dimension-driven catalog schematics for the AISC reference browser."""
from math import isfinite

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import QWidget

from strux_brand import KOMBU_GREEN, MOSS_GREEN, WARM_CREAM


def catalog_profile(row, system):
    """Return the outline dimensions from the workbook's matching unit columns."""
    offset = 82 if system == "Metric" else 0

    def dimension(column):
        try:
            value = float(row[column + offset])
        except (IndexError, ValueError, TypeError):
            return 0
        return value if isfinite(value) and value > 0 else 0

    family = row[0]
    depth, flange, web, flange_t = map(dimension, (6, 11, 16, 19))
    diameter, wall = map(dimension, (10, 23))
    if family in ("HSS", "PIPE"):
        if diameter:
            kind, width, height, thickness, secondary = "round", diameter, diameter, wall, 0
        else:
            kind, width, height, thickness, secondary = "box", dimension(13), dimension(8), wall, 0
    elif family in ("L", "2L"):
        kind, width, height, thickness, secondary = "angle", dimension(14), depth, dimension(21), 0
    else:
        kind = {"W": "i", "M": "i", "S": "i", "HP": "i", "C": "channel", "MC": "channel",
                "WT": "tee", "MT": "tee", "ST": "tee"}.get(family)
        width, height, thickness, secondary = flange, depth, web, flange_t

    if not kind or not (0 < thickness < min(width, height)):
        return None
    if kind in ("round", "box") and 2 * thickness >= min(width, height):
        return None
    if kind in ("i", "channel", "tee") and not 0 < secondary * (1 if kind == "tee" else 2) < height:
        return None
    return kind, width, height, thickness, secondary


def profile_path(profile):
    kind, width, height, thickness, flange = profile
    path = QPainterPath()
    if kind in ("round", "solid_round"):
        path.addEllipse(QRectF(0, 0, width, height))
        if thickness:
            path.addEllipse(QRectF(thickness, thickness, width - 2 * thickness, height - 2 * thickness))
    elif kind in ("box", "solid_box"):
        path.addRect(QRectF(0, 0, width, height))
        if thickness:
            path.addRect(QRectF(thickness, thickness, width - 2 * thickness, height - 2 * thickness))
    elif kind == "double_angle":
        gap = flange
        leg = (width - gap) / 2
        for start, web in ((0, leg - thickness), (leg + gap, leg + gap)):
            path.addRect(QRectF(start, 0, leg, thickness))
            path.addRect(QRectF(web, thickness, thickness, height - thickness))
        path = path.simplified()
    elif kind == "built_up":
        for rectangle in flange:
            path.addRect(QRectF(*rectangle))
        path = path.simplified()
    else:
        cap = flange or thickness
        web_x = (width - thickness) / 2 if kind in ("i", "tee") else 0
        path.addRect(QRectF(0, 0, width, cap))
        if kind in ("i", "channel"):
            path.addRect(QRectF(0, height - cap, width, cap))
            path.addRect(QRectF(web_x, cap, thickness, height - 2 * cap))
        else:
            path.addRect(QRectF(web_x, cap, thickness, height - cap))
        path = path.simplified()
    return path


class SectionPreview(QWidget):
    def __init__(self):
        super().__init__()
        self.setAccessibleName("AISC cross-section schematic")
        self.setMinimumHeight(145)
        self.profile = None
        self.caption = ""

    def set_section(self, row, system):
        self.profile = catalog_profile(row, system) if row else None
        unit = "mm" if system == "Metric" else "in"
        if self.profile:
            _, width, height, _, _ = self.profile
            suffix = " · one angle shown" if row[0] == "2L" else ""
            self.caption = f"{width:g} × {height:g} {unit}{suffix}"
        else:
            self.caption = "Preview unavailable" if row else "Select a section"
        self.setAccessibleDescription(self.caption)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(WARM_CREAM))
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QColor(KOMBU_GREEN))
        caption = QRectF(4, self.height() - 31, max(1, self.width() - 8), 29)
        painter.drawText(caption, Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, self.caption)
        if self.profile:
            _, width, height, _, _ = self.profile
            area_height = self.height() - 37
            scale = min(max(1, self.width() - 24) / width, area_height / height)
            painter.translate((self.width() - scale * width) / 2, (area_height - scale * height) / 2)
            painter.scale(scale, scale)
            pen = QPen(QColor(KOMBU_GREEN))
            pen.setCosmetic(True)
            painter.setPen(pen)
            painter.setBrush(QColor(MOSS_GREEN))
            painter.drawPath(profile_path(self.profile))
