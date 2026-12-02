"""Snap-to-joint line drawing on the existing model viewport."""
import numpy as np
from mpl_toolkits.mplot3d import proj3d
from PyQt6.QtCore import QEvent, QObject, QPointF, Qt
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import QWidget

import bridge_core as core
from strux_brand import KOMBU_GREEN, WARM_CREAM


class DrawingOverlay(QWidget):
    def __init__(self, tool):
        super().__init__(tool.viewport)
        self.tool = tool
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)

    def paintEvent(self, event):
        tool = self.tool
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(QColor(KOMBU_GREEN), 3))
        for a, b in tool.lines:
            pixels, valid = tool.project((a, b))
            if all(valid):
                painter.drawLine(QPointF(*pixels[0]), QPointF(*pixels[1]))
        if tool.start is not None:
            pixels, valid = tool.project((tool.start,))
            if valid[0] and tool.cursor is not None:
                painter.setPen(QPen(QColor(KOMBU_GREEN), 2, Qt.PenStyle.DashLine))
                painter.drawLine(QPointF(*pixels[0]), tool.cursor)
        if tool.snap is not None:
            pixels, valid = tool.project((tool.snap,))
            if valid[0]:
                painter.setBrush(QColor(WARM_CREAM))
                painter.setPen(QPen(QColor(KOMBU_GREEN), 2))
                painter.drawEllipse(QPointF(*pixels[0]), 5, 5)


class ModelLineDrawing(QObject):
    def __init__(self, window, editor, viewport):
        super().__init__(window)
        self.window, self.editor, self.viewport = window, editor, viewport
        self.matplotlib = viewport is window.model_canvas
        self.start = self.snap = self.cursor = None
        self.lines = []
        self.previous_cursor = viewport.cursor()
        self.overlay = DrawingOverlay(self)
        self.overlay.setGeometry(viewport.rect())
        self.overlay.show()
        self.overlay.raise_()
        viewport.installEventFilter(self)
        viewport.setFocus(Qt.FocusReason.OtherFocusReason)
        viewport.setCursor(Qt.CursorShape.CrossCursor)
        self.message("Drag from one joint to another. Esc opens the draft for review.")

    def message(self, text):
        self.window.statusBar().showMessage(text)

    def project(self, nodes):
        coordinates = np.asarray([core.NODES[node] for node in nodes])[:, (0, 2, 1)]
        if not self.matplotlib:
            pixels, _, valid = self.viewport._project_points(coordinates)
            return pixels, valid
        axes = self.window.model_axes
        x, y, _ = proj3d.proj_transform(*coordinates.T, axes.get_proj())
        pixels = axes.transData.transform(np.column_stack((x, y)))
        pixels /= self.viewport.device_pixel_ratio
        pixels[:, 1] = self.viewport.height() - pixels[:, 1]
        return pixels, np.isfinite(pixels).all(axis=1)

    def snap_joint(self, position):
        nodes = tuple(core.NODES)
        pixels, valid = self.project(nodes)
        d2 = ((pixels - (position.x(), position.y())) ** 2).sum(axis=1)
        d2[~valid] = np.inf
        nearest = int(d2.argmin())
        return (nodes[nearest], QPointF(*pixels[nearest])) if d2[nearest] <= 100 else (None, position)

    def finish_line(self, start, end):
        draft = {int(row["node_id"]): tuple(float(row[f"{axis}_m"]) for axis in "xyz")
                 for row in self.editor.workspace.rows["nodes.csv"]}
        fixed = tuple((core.NODES[node][0], core.NODES[node][2], core.NODES[node][1]) for node in (start, end))
        if any(draft.get(node) != point for node, point in zip((start, end), fixed, strict=True)):
            self.message("A draft joint differs from the active model. Open the saved draft before drawing on it.")
            return
        members = self.editor.draw_frame("Line", snapped_points=fixed)
        if members:
            self.lines.append((start, end))
            self.message(f"Draft member M{members[0]} added. Draw another line or press Esc to review and save.")
        self.viewport.setFocus(Qt.FocusReason.OtherFocusReason)
        self.overlay.update()

    def eventFilter(self, watched, event):
        kind = event.type()
        if kind in (QEvent.Type.ShortcutOverride, QEvent.Type.KeyPress) and event.key() == Qt.Key.Key_Escape:
            event.accept()
            if kind == QEvent.Type.KeyPress:
                self.window._stop_model_line_drawing(review=True)
            return True
        if kind == QEvent.Type.Resize:
            self.overlay.setGeometry(watched.rect())
        if kind in (QEvent.Type.MouseButtonPress, QEvent.Type.MouseButtonRelease, QEvent.Type.MouseMove,
                    QEvent.Type.MouseButtonDblClick, QEvent.Type.Wheel):
            self.overlay.update()
        if kind == QEvent.Type.MouseMove:
            self.snap, self.cursor = self.snap_joint(event.position())
            return self.start is not None
        if kind not in (QEvent.Type.MouseButtonPress, QEvent.Type.MouseButtonRelease,
                        QEvent.Type.MouseButtonDblClick) or event.button() != Qt.MouseButton.LeftButton:
            return False
        self.snap, self.cursor = self.snap_joint(event.position())
        if kind == QEvent.Type.MouseButtonPress:
            self.start = self.snap
            if self.start is None:
                self.message("Start the line on a model joint. Zoom in if joints are close together.")
        elif kind == QEvent.Type.MouseButtonRelease:
            start, self.start = self.start, None
            if start is not None and self.snap is not None and start != self.snap:
                self.finish_line(start, self.snap)
            elif start is not None:
                self.message("End the line on a different model joint.")
        return True

    def stop(self):
        self.viewport.removeEventFilter(self)
        self.viewport.setCursor(self.previous_cursor)
        self.overlay.hide()
        self.overlay.deleteLater()
        self.deleteLater()
