"""Draw an actual captured X/Y benchmark fixture using the Qt paint engine."""
from math import hypot

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPen, QPolygonF
from PyQt6.QtWidgets import QWidget
from engineering_units import METRIC, display_unit, display_value


class FixtureSchematic(QWidget):
    def __init__(self, parent=None, *, system=METRIC):
        super().__init__(parent)
        self.setMinimumHeight(162)
        self.setAccessibleName("Benchmark geometry, supports and applied loads")
        self.fixture = None
        self.system = system

    def set_fixture(self, fixture):
        self.fixture = fixture
        self.update()

    def paintEvent(self, event):
        view = QPainter(self)
        view.setRenderHint(QPainter.RenderHint.Antialiasing)
        view.fillRect(self.rect(), self.palette().base())
        if self.fixture is None:
            view.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Benchmark schematic unavailable")
            return
        data = self.fixture
        nodes = data["nodes"]
        width, height = self.width(), self.height()
        xs, ys = zip(*((x, y) for x, y, _ in nodes.values()))
        span, rise = max(xs) - min(xs), max(ys) - min(ys)
        scale = min((width - 180) / span, (height - 80) / rise if rise else float("inf"))
        left = (width - span * scale) / 2
        base = (height + rise * scale) / 2 + (7 if rise else 0)

        def point(x, y):
            return QPointF(left + (x - min(xs)) * scale, base - (y - min(ys)) * scale)

        def caption(x, y, label):
            view.drawText(QRectF(x - 70, y, 140, 19), Qt.AlignmentFlag.AlignHCenter, label)

        def quantity(value, unit, precision=".5g"):
            return f"{display_value(value, unit, self.system):{precision}} {display_unit(unit, self.system)}"

        def arrow(start, end, color):
            view.setPen(QPen(color, 2))
            view.setBrush(color)
            vector = end - start
            length = hypot(vector.x(), vector.y())
            unit = vector / length
            normal = QPointF(-unit.y(), unit.x())
            view.drawLine(start, end)
            view.drawPolygon(QPolygonF([end, end - 8 * unit + 4 * normal, end - 8 * unit - 4 * normal]))

        view.setPen(QPen(QColor("#35534e"), 3))
        for member, ni, nj in data["members"]:
            a, b = [point(*nodes[str(node)][:2]) for node in (ni, nj)]
            view.drawLine(a, b)
            midpoint = (a + b) / 2
            caption(midpoint.x() + (29 if a.x() == b.x() else 0), midpoint.y() + 3, member)
        for node, (x, y, _) in nodes.items():
            pos = point(x, y)
            view.setPen(QPen(QColor("#263f43"), 1.3))
            view.setBrush(QColor("#263f43"))
            view.drawEllipse(pos, 3, 3)
            support = data["supports"].get(node)
            if support and support == [1] * 6:
                view.drawLine(pos + QPointF(-13, 8), pos + QPointF(13, 8))
                for mark in range(-12, 13, 6):
                    view.drawLine(pos + QPointF(mark, 8), pos + QPointF(mark - 5, 14))
            elif support:
                view.setBrush(Qt.BrushStyle.NoBrush)
                view.drawPolygon(QPolygonF([pos, pos + QPointF(-7, 10), pos + QPointF(7, 10)]))
                if not support[0]:
                    view.drawEllipse(pos + QPointF(-4, 13), 2, 2)
                    view.drawEllipse(pos + QPointF(4, 13), 2, 2)
            label_offset = 17 if support else -22
            # Roof load labels occupy the top of the fixture.
            if rise and not support:
                label_offset = 3
            loaded_y = any(str(load[0]) == node and load[2] for load in data["nodal_loads"])
            offset = (-22 if x == min(xs) else 22) if rise and not support else (22 if loaded_y else 0)
            caption(pos.x() + offset, pos.y() + label_offset, f"N{node}")

        load_color = QColor("#9a3e24")
        ends = {member: (ni, nj) for member, ni, nj in data["members"]}
        distributed = data.get("distributed_loads", ())
        for member, direction, magnitude in distributed:
            ni, nj = ends[member]
            a, b = [point(*nodes[str(node)][:2]) for node in (ni, nj)]
            dy = -1 if direction == "Y+" else 1
            # Arrowheads point toward the applied positive or negative global direction.
            for fraction in (.125, .375, .625, .875):
                end = a + fraction * (b - a) + QPointF(0, -4)
                arrow(end + QPointF(0, -22 * dy), end, load_color)
        if distributed:
            _, direction, magnitude = distributed[0]
            view.setPen(load_color)
            caption(width / 2, 4, f"{quantity(magnitude, 'kN/m')} · {direction}")
        for node, fx, fy, _fz, _mx, _my, mz in data["nodal_loads"]:
            if mz:
                center = point(*nodes[str(node)][:2]) + QPointF(18, -10)
                sense = 1 if mz > 0 else -1
                view.setPen(QPen(load_color, 2))
                view.setBrush(Qt.BrushStyle.NoBrush)
                view.drawArc(QRectF(center.x() - 17, center.y() - 17, 34, 34), 0, sense * 270 * 16)
                tip = center + QPointF(0, 17 * sense)
                arrow(tip - QPointF(10, 0), tip, load_color)
                caption(center.x(), center.y() - 38, f"{quantity(mz, 'kN·m', '+.5g')} MZ")
            for force, direction, axis in ((fx, QPointF(1, 0), "FX"), (fy, QPointF(0, -1), "FY")):
                if not force:
                    continue
                origin = point(*nodes[str(node)][:2])
                direction *= 1 if force > 0 else -1
                if axis == "FX":
                    start, end = origin + 5 * direction, origin + 53 * direction
                    label = start + QPointF(49, -21)
                elif force > 0:
                    start, end = origin + 4 * direction, origin + 40 * direction
                    label = end + QPointF(0, -20)
                else:
                    start, end = origin - 35 * direction, origin - 4 * direction
                    label = start + QPointF(0, -18)
                arrow(start, end, QColor("#9a3e24"))
                caption(label.x(), max(2, label.y()), f"{quantity(force, 'kN', '+.5g')} {axis}")

        view.setPen(QColor("#4e595f"))
        y = min(height - 23, base + 41)
        view.drawLine(QPointF(left, y), QPointF(left + span * scale, y))
        for tip in (left, left + span * scale):
            view.drawLine(QPointF(tip, y - 3), QPointF(tip, y + 3))
        caption(left + span * scale / 2, y + 2, quantity(span, "m"))
        if rise:
            x = left - 44
            top = base - rise * scale
            view.drawLine(QPointF(x, base), QPointF(x, top))
            for tip in (base, top):
                view.drawLine(QPointF(x - 3, tip), QPointF(x + 3, tip))
            caption(x - 26, (base + top) / 2 - 10, quantity(rise, "m"))
        arrow(QPointF(28, height - 24), QPointF(54, height - 24), QColor("#4e595f"))
        arrow(QPointF(28, height - 24), QPointF(28, height - 50), QColor("#4e595f"))
        caption(62, height - 34, "X")
        caption(28, height - 67, "Y")
