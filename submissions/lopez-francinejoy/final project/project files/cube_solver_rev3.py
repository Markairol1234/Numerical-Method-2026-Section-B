"""Cube Solver Rev. 3 — PyQt6 structural-load solver interface.

Run with ``python cube_solver_rev3.py``. The interface uses QtAgg for its
interactive Matplotlib load and model views.
"""

from __future__ import annotations

import os
import sys
import csv
import math
import time

os.environ["QT_API"] = "PyQt6"
os.environ["MPLBACKEND"] = "QtAgg"

import matplotlib

matplotlib.use("QtAgg", force=True)

import matplotlib.pyplot as plt
from matplotlib import colors as mpl_colors
import numpy as np
from matplotlib.backends.backend_qtagg import (
    FigureCanvasQTAgg,
    NavigationToolbar2QT,
)
from matplotlib.figure import Figure
from mpl_toolkits.mplot3d.art3d import Line3DCollection
from mpl_toolkits.mplot3d import proj3d
from PyQt6.QtCore import QEvent, QTimer, Qt
from PyQt6.QtGui import (
    QAction,
    QBrush,
    QColor,
    QCursor,
    QKeySequence,
    QResizeEvent,
    QShortcut,
)
from PyQt6.QtWidgets import (
    QApplication,
    QColorDialog,
    QComboBox,
    QDoubleSpinBox,
    QAbstractSpinBox,
    QButtonGroup,
    QFileDialog,
    QDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPinchGesture,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QToolButton,
    QVBoxLayout,
    QWidget,
    QWidgetAction,
)

from cube_structure_rev4 import L, MEMBERS, NODES, SUPPORTS, member_type
from rev3_analysis import (
    element_stiffness_global,
    equivalent_nodal_forces_distributed,
    equivalent_nodal_forces_point,
    member_properties,
    run_rev3_workflow,
    self_weight_force,
    thermal_load_vector,
)
from rev3_loads import (
    DIRECTIONS,
    nscp_asd_combinations,
    nscp_lrfd_combinations,
    nscp_temperature_combinations,
)
from rev3_viewer import (
    OUTPUT_DIR,
    _draw_structure,
    _sphere,
    draw_load_case,
    render_combination,
)


C_BG = "#EDE8DF"
C_CARD = "#F7F4EF"
C_CARD2 = "#E5DFD4"
C_EDGE = "#C4B5A0"
C_TXT = "#3D3830"
C_SUB = "#6B5E50"
C_ACC = "#8B9A7A"
C_ACC_D = "#5C6B4A"
VALIDATION_RESIDUAL_TOL = 1e-6
VALIDATION_RESIDUAL_CRITICAL = 1e-3


class ViewerCanvas(FigureCanvasQTAgg):
    """Qt canvas that routes camera gestures to its owning 3D viewer."""

    def __init__(
        self,
        figure,
        on_zoom,
        on_pan=None,
        on_rotate=None,
        mode_getter=None,
        on_reset=None,
        on_click=None,
        fast_drag_getter=None,
        parent=None,
    ):
        super().__init__(figure)
        self.on_zoom = on_zoom
        self.on_pan = on_pan
        self.on_rotate = on_rotate
        self.mode_getter = mode_getter or (lambda: "rotate")
        self.on_reset = on_reset
        self.on_click = on_click
        self.fast_drag_getter = fast_drag_getter or (lambda: True)
        self._zoom = 1.0
        self._pinch_total_scale = 1.0
        self._pan_active = False
        self._pan_last_pos = None
        self._last_pan_update = 0.0
        self._left_press_pos = None
        self._left_last_pos = None
        self._left_dragged = False
        self._left_pan_requested = False
        self._drag_active = False
        self._space_pan = False
        self._drag_opt_state = False
        self._drag_hidden = []
        self._drag_linewidths = []
        self._drag_rasterized = []
        self._drag_draw_in_flight = False
        self._drag_draw_pending = False
        self._drag_last_draw_started = 0.0
        self.setParent(parent)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )
        self.setMinimumSize(200, 200)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._update_cursor()
        self.grabGesture(Qt.GestureType.PinchGesture)
        self.mpl_connect("draw_event", self._on_draw_finished)

    def set_space_pan(self, enabled: bool) -> None:
        self._space_pan = enabled
        self._update_cursor()

    def _update_cursor(self, dragging: bool = False) -> None:
        if dragging:
            cursor = Qt.CursorShape.ClosedHandCursor
        elif self._space_pan or self.mode_getter() == "pan":
            cursor = Qt.CursorShape.OpenHandCursor
        else:
            cursor = Qt.CursorShape.ArrowCursor
        self.setCursor(cursor)

    def _fast_drag_enabled(self) -> bool:
        try:
            return bool(self.fast_drag_getter())
        except Exception:
            return True

    def _apply_drag_optimizations(self, active: bool) -> None:
        """Fast-drag mode: hide ONLY load/ID detail, thin members, rasterize.

        The structural frame (``fb_members`` linework and ``fb_supports``
        markers) is never hidden or rasterised into invisibility; it is only
        thinned/rasterised for speed. With fast drag off, nothing happens.
        """
        if active:
            if self._drag_opt_state or not self._fast_drag_enabled():
                return
            self._capture_drag_optimizations()
        else:
            self._restore_drag_optimizations()

    def _capture_drag_optimizations(self) -> None:
        members = []
        panes = []
        hide_text = []
        hide_arrows = []
        hide_bands = []
        hide_nodes = []
        for axes in self.figure.axes:
            for pane in (axes.xaxis.pane, axes.yaxis.pane, axes.zaxis.pane):
                panes.append(pane)
            for text in axes.texts:
                if text.get_gid() == "fb_id_text":
                    hide_text.append(text)
            for line in axes.lines:
                if line.get_gid() == "fb_load_band":
                    hide_bands.append(line)
            for collection in axes.collections:
                gid = collection.get_gid()
                if gid == "fb_members":
                    members.append(collection)
                elif gid == "fb_nodes":
                    try:
                        too_many_nodes = len(collection.get_offsets()) > 500
                    except Exception:
                        too_many_nodes = False
                    if too_many_nodes:
                        hide_nodes.append(collection)
                elif gid in ("fb_load_arrow", "fb_load_band"):
                    hide_arrows.append(collection)
        for artist in hide_text + hide_arrows + hide_bands + hide_nodes:
            self._drag_hidden.append((artist, artist.get_visible()))
            artist.set_visible(False)
        for collection in members:
            original_lw = np.asarray(collection.get_linewidths(), dtype=float)
            self._drag_linewidths.append((collection, original_lw.copy()))
            collection.set_linewidths(original_lw * 0.4)
        for artist in members + panes:
            try:
                was_rasterized = artist.get_rasterized()
            except Exception:
                was_rasterized = False
            self._drag_rasterized.append((artist, was_rasterized))
            try:
                artist.set_rasterized(True)
            except Exception:
                pass
        self._drag_opt_state = True

    def _restore_drag_optimizations(self) -> None:
        if not self._drag_opt_state:
            return
        for artist, was_visible in self._drag_hidden:
            artist.set_visible(was_visible)
        for collection, original_lw in self._drag_linewidths:
            try:
                collection.set_linewidths(original_lw)
            except Exception:
                pass
        for artist, was_rasterized in self._drag_rasterized:
            try:
                artist.set_rasterized(was_rasterized)
            except Exception:
                pass
        self._drag_hidden.clear()
        self._drag_linewidths.clear()
        self._drag_rasterized.clear()
        self._drag_opt_state = False

    def draw_idle_throttled(self) -> None:
        """Redraw during a drag: ~30 ms throttle + skip if one is in flight.

        Outside a drag this is a plain ``draw_idle()`` so normal redraws stay
        immediate.
        """
        if not self._drag_active:
            self.draw_idle()
            return
        now = time.perf_counter()
        if self._drag_draw_in_flight:
            self._drag_draw_pending = True
            return
        if now - self._drag_last_draw_started < 0.030:
            self._drag_draw_pending = True
            return
        self._drag_draw_pending = False
        self._drag_last_draw_started = now
        self._drag_draw_in_flight = True
        self.draw_idle()

    def _on_draw_finished(self, _event=None) -> None:
        self._drag_draw_in_flight = False
        if (
            self._drag_draw_pending
            and self._drag_active
            and self._fast_drag_enabled()
        ):
            self._drag_draw_pending = False
            self.draw_idle_throttled()

    def _finish_pan(self) -> None:
        self._pan_active = False
        self._pan_last_pos = None
        self._left_press_pos = None
        self._left_last_pos = None
        self._drag_active = False
        self._left_pan_requested = False
        self._apply_drag_optimizations(False)
        self._drag_draw_pending = False
        self._drag_draw_in_flight = False
        self._update_cursor()
        self.draw_idle()

    def _start_drag(self, position) -> None:
        self._drag_active = True
        self._left_last_pos = self._left_press_pos or (
            position.x(), position.y()
        )
        self._drag_draw_pending = False
        self._drag_draw_in_flight = False
        self._drag_last_draw_started = 0.0
        self._apply_drag_optimizations(True)
        self._update_cursor(dragging=True)

    def mousePressEvent(self, event) -> None:
        button = event.button()
        modifiers = event.modifiers()
        position = event.position()
        self.setFocus(Qt.FocusReason.MouseFocusReason)
        pan_gesture = (
            button in (Qt.MouseButton.RightButton, Qt.MouseButton.MiddleButton)
        )
        if pan_gesture and self.on_pan is not None:
            self._pan_active = True
            self._pan_last_pos = (position.x(), position.y())
            self._last_pan_update = time.perf_counter()
            self._left_press_pos = (position.x(), position.y())
            self._start_drag(position)
            self.grabMouse()
            event.accept()
            return
        if button == Qt.MouseButton.LeftButton:
            self._left_press_pos = (position.x(), position.y())
            self._left_last_pos = (position.x(), position.y())
            self._left_dragged = False
            self._left_pan_requested = (
                bool(modifiers & Qt.KeyboardModifier.ShiftModifier)
                or self._space_pan
                or self.mode_getter() == "pan"
            )
            event.accept()
            return
        event.accept()

    def mouseMoveEvent(self, event) -> None:
        position = event.position()
        if self._pan_active and self._pan_last_pos is not None:
            now = time.perf_counter()
            if now - self._last_pan_update >= 1.0 / 30.0:
                dx = position.x() - self._pan_last_pos[0]
                dy = position.y() - self._pan_last_pos[1]
                if dx or dy:
                    self.on_pan(dx, dy)
                    self._pan_last_pos = (position.x(), position.y())
                    self._last_pan_update = now
            event.accept()
            return
        if self._left_press_pos is not None:
            if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                self._left_pan_requested = True
            dx = position.x() - self._left_press_pos[0]
            dy = position.y() - self._left_press_pos[1]
            if dx * dx + dy * dy >= 16.0:
                self._left_dragged = True
                if not self._drag_active:
                    self._start_drag(position)
                if self._left_last_pos is not None:
                    move_x = position.x() - self._left_last_pos[0]
                    move_y = position.y() - self._left_last_pos[1]
                    now = time.perf_counter()
                    if now - self._last_pan_update >= 0.03:
                        if (
                            self._left_pan_requested
                            or self._space_pan
                            or self.mode_getter() == "pan"
                            or bool(
                                event.modifiers()
                                & Qt.KeyboardModifier.ShiftModifier
                            )
                        ):
                            if self.on_pan is not None:
                                self.on_pan(move_x, move_y)
                        elif self.on_rotate is not None:
                            self.on_rotate(move_x, move_y)
                        self._left_last_pos = (position.x(), position.y())
                        self._last_pan_update = now
        event.accept()

    def mouseReleaseEvent(self, event) -> None:
        if self._pan_active or self._drag_active:
            position = event.position()
            last_position = self._pan_last_pos if self._pan_active else self._left_last_pos
            if last_position is not None:
                dx = position.x() - last_position[0]
                dy = position.y() - last_position[1]
                if dx or dy:
                    if (
                        self._pan_active
                        or self._left_pan_requested
                        or self._space_pan
                        or self.mode_getter() == "pan"
                    ):
                        if self.on_pan is not None:
                            self.on_pan(dx, dy)
                    elif self.on_rotate is not None:
                        self.on_rotate(dx, dy)
            was_pan = self._pan_active
            self._finish_pan()
            if was_pan:
                self.releaseMouse()
            event.accept()
            return
        position = event.position()
        moved = self._left_dragged
        if self._left_press_pos is not None:
            dx = position.x() - self._left_press_pos[0]
            dy = position.y() - self._left_press_pos[1]
            moved = moved or dx * dx + dy * dy >= 16.0
        is_click = (
            event.button() == Qt.MouseButton.LeftButton
            and self._left_press_pos is not None
            and not moved
        )
        self._left_press_pos = None
        self._left_last_pos = None
        self._left_dragged = False
        self._left_pan_requested = False
        self._update_cursor()
        event.accept()
        if is_click and self.on_click is not None:
            ratio = self.device_pixel_ratio
            self.on_click(
                position.x() * ratio,
                (self.height() - position.y()) * ratio,
            )

    def mouseDoubleClickEvent(self, event) -> None:
        self._left_press_pos = None
        self._left_last_pos = None
        self._left_dragged = False
        if self.on_reset is not None:
            self.on_reset()
        event.accept()

    def pan_by_pixels(self, dx: float, dy: float) -> None:
        if self.on_pan is not None:
            self.on_pan(dx, dy)

    def wheelEvent(self, event) -> None:
        delta = event.angleDelta().y()
        if delta == 0:
            delta = event.pixelDelta().y()
        if delta:
            factor = min(1.25, max(0.8, 1.1 ** (delta / 120.0)))
            self.on_zoom(factor)
        event.accept()

    def event(self, event) -> bool:
        if event.type() == QEvent.Type.Gesture:
            gesture = event.gesture(Qt.GestureType.PinchGesture)
            if isinstance(gesture, QPinchGesture):
                state = gesture.state()
                total_scale = gesture.totalScaleFactor()
                if state == Qt.GestureState.GestureStarted:
                    self._pinch_total_scale = total_scale
                    self._drag_active = True
                    self._drag_draw_pending = False
                    self._drag_draw_in_flight = False
                    self._drag_last_draw_started = 0.0
                    self._apply_drag_optimizations(True)
                elif state == Qt.GestureState.GestureUpdated:
                    factor = total_scale / max(self._pinch_total_scale, 1e-12)
                    self._pinch_total_scale = total_scale
                    if math.isfinite(factor) and factor > 0.0:
                        self.on_zoom(factor)
                elif state == Qt.GestureState.GestureFinished:
                    self._pinch_total_scale = 1.0
                    self._apply_drag_optimizations(False)
                    self._drag_active = False
                    self._drag_draw_pending = False
                    self._drag_draw_in_flight = False
                    self.draw_idle()
                return True
        return super().event(event)


class SolverApp(QMainWindow):
    """Qt main window for the Cube Solver Rev. 3 workflow."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle("Rev. 3 — Structural Load Solver")
        self.resize(1420, 900)
        self.setMinimumSize(760, 600)
        self._is_fullscreen = False
        self._viewer_mode = "rotate"
        self._space_pan_active = False
        self._menu_actions: dict[str, QAction] = {}
        self._mode_button_groups: list[QButtonGroup] = []
        self._controls_dialog = None
        self._shortcuts: list[QShortcut] = []
        self._set_style()

        (
            self.model,
            self.diaphragm,
            self.validation,
            _results,
            _combinations,
        ) = run_rev3_workflow(run_analysis=False)

        self.entries = [("Load Case", case) for case in self.model.load_cases]
        self.entries += [("LRFD", combo) for combo in nscp_lrfd_combinations()]
        self.entries += [("ASD", combo) for combo in nscp_asd_combinations()]
        self.entries += [
            ("Temperature", combo) for combo in nscp_temperature_combinations()
        ]
        self.load_colors: dict[str, str] = {}
        self._load_categories = tuple(
            dict.fromkeys(case.category for case in self.model.load_cases)
        )
        self._selected_idx = 0
        self._active_kind = "Load Case"
        self._visible_entries: list[int] = []
        self._load_viewer_expanded = False
        self._load_splitter_sizes = [300, 1100]
        self._load_zoom_factor = 1.0
        self._load_zoom = 1.0
        self._load_base_limits = None
        self._load_pan = np.zeros(3, dtype=float)
        self._load_box_aspect = None
        self._load_view_angles = (22, -50)
        self._last_load_selection_key = None
        self._results_dirty = True
        self._model_dirty = True
        self._member_force_envelope_cache = {}
        self._model_hit_positions = np.empty((0, 2), dtype=float)
        self._model_hit_items = []
        self._last_model_hover_time = 0.0
        self._model_zoom_factor = 1.0
        self._model_zoom = 1.0
        self._model_pan = np.zeros(3, dtype=float)
        self._selected = None
        self.analysis_results = None
        self.results_by_case = {}
        self.combination_analysis = []
        self._current_member_forces = None
        self._current_reactions = None
        self._current_displacements = None
        self._current_result_label = None

        self._build_window()
        self._bind_shortcuts()
        QApplication.instance().installEventFilter(self)
        self.showMaximized()

    def _set_style(self) -> None:
        self.setStyleSheet(
            f"""
            QWidget {{
                background: {C_BG};
                color: {C_TXT};
                font-family: "Segoe UI";
                font-size: 10pt;
            }}
            QFrame#card {{
                background: {C_CARD};
                border: 1px solid {C_EDGE};
                border-radius: 5px;
            }}
            QLabel#cardTitle {{
                color: {C_ACC_D};
                font-size: 11pt;
                font-weight: bold;
                background: transparent;
            }}
            QPushButton {{
                background: {C_CARD};
                border: 1px solid {C_EDGE};
                border-radius: 4px;
                padding: 7px 12px;
            }}
            QPushButton:hover, QPushButton:checked {{
                background: {C_ACC_D};
                color: white;
                border-color: {C_ACC_D};
            }}
            QToolButton {{
                background: {C_CARD};
                color: {C_TXT};
                border: 1px solid {C_EDGE};
                border-radius: 4px;
                padding: 3px 8px;
            }}
            QToolButton:hover, QToolButton:checked {{
                background: {C_ACC_D};
                color: white;
                border-color: {C_ACC_D};
            }}
            QPushButton:pressed {{
                background: #46553A;
                color: white;
            }}
            QPushButton:disabled {{
                color: #81796F;
                background: #E8E2D9;
                border-color: #D4CABB;
            }}
            QLineEdit, QComboBox, QTableWidget, QTextEdit {{
                background: {C_CARD};
                color: {C_TXT};
                border: 1px solid {C_EDGE};
                border-radius: 4px;
                selection-background-color: #DCE7D9;
                selection-color: {C_TXT};
            }}
            QLineEdit, QComboBox, QTextEdit {{
                padding: 5px 7px;
            }}
            QComboBox QAbstractItemView {{
                background: {C_CARD};
                color: {C_TXT};
                selection-background-color: #DCE7D9;
                selection-color: {C_TXT};
                border: 1px solid {C_EDGE};
            }}
            QTableWidget {{
                alternate-background-color: #EEE9E0;
                gridline-color: #D5CBBE;
                border-radius: 4px;
            }}
            QTableWidget::item {{
                color: {C_TXT};
                padding: 5px;
            }}
            QTableWidget::item:selected {{
                background: #DCE7D9;
                color: {C_TXT};
            }}
            QCheckBox {{
                spacing: 7px;
            }}
            QCheckBox::indicator {{
                width: 16px;
                height: 16px;
            }}
            QSplitter::handle {{
                background: {C_EDGE};
            }}
            QSplitter::handle:horizontal {{
                width: 3px;
            }}
            QSplitter::handle:vertical {{
                height: 3px;
            }}
            QTabWidget::pane {{
                border: 1px solid {C_EDGE};
                background: {C_BG};
                border-radius: 5px;
                top: -1px;
            }}
            QTabBar::tab {{
                background: {C_CARD};
                color: {C_SUB};
                border: 1px solid {C_EDGE};
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                padding: 9px 18px;
                margin-right: 3px;
            }}
            QTabBar::tab:selected {{
                background: #DCE7D9;
                color: {C_ACC_D};
                font-weight: bold;
                border-bottom-color: #DCE7D9;
            }}
            QTabBar::tab:hover:!selected {{
                background: #EEE9E0;
            }}
            QHeaderView::section {{
                background: {C_CARD2};
                color: {C_TXT};
                border: 0px;
                border-bottom: 1px solid {C_EDGE};
                padding: 8px 6px;
                font-weight: bold;
            }}
            """
        )

    @staticmethod
    def _card(title: str, parent: QWidget | None = None) -> tuple[QFrame, QVBoxLayout]:
        card = QFrame(parent)
        card.setObjectName("card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(10, 8, 10, 10)
        layout.setSpacing(7)
        heading = QLabel(title)
        heading.setObjectName("cardTitle")
        layout.addWidget(heading)
        return card, layout

    def _build_window(self) -> None:
        central = QWidget(self)
        outer = QVBoxLayout(central)
        outer.setContentsMargins(10, 10, 10, 10)
        outer.setSpacing(7)

        header = QHBoxLayout()
        badge = QLabel("REV. 3")
        badge.setStyleSheet(
            f"background: {C_ACC}; color: white; font-weight: bold; "
            "padding: 5px 10px; border-radius: 3px;"
        )
        title = QLabel("Structural Load Solver")
        title.setStyleSheet("font-size: 15pt; font-weight: bold;")
        self.model_summary = QLabel(
            f"{len(NODES)} nodes · {len(MEMBERS)} members · "
            f"{len(self.model.load_cases)} load cases"
        )
        self.model_summary.setStyleSheet(f"color: {C_SUB};")
        self.run_analysis_button = QPushButton("Run Analysis  [R]")
        self.run_analysis_button.setToolTip("Run Analysis (R)")
        self.run_analysis_button.clicked.connect(self.run_analysis)
        self.fullscreen_button = QPushButton("Fullscreen  [F11]")
        self.fullscreen_button.setToolTip("Fullscreen (F11)")
        self.fullscreen_button.clicked.connect(self._toggle_fullscreen)
        header.addWidget(badge)
        header.addWidget(title)
        header.addStretch(1)
        header.addWidget(self.model_summary)
        header.addWidget(self.run_analysis_button)
        header.addWidget(self.fullscreen_button)
        outer.addLayout(header)

        self.tabs = QTabWidget()
        outer.addWidget(self.tabs, 1)
        self.tab_loads = QWidget()
        self.tab_valid = QWidget()
        self.tab_combo = QWidget()
        self.tab_results = QWidget()
        self.tab_model = QWidget()
        for name, page in (
            ("Loads", self.tab_loads),
            ("Validation", self.tab_valid),
            ("Combinations", self.tab_combo),
            ("Results", self.tab_results),
            ("Model", self.tab_model),
        ):
            self.tabs.addTab(page, name)

        self._build_loads_tab()
        self._build_validation_tab()
        self._build_combinations_tab()
        self._build_results_tab()
        self._build_model_tab()
        self.tabs.currentChanged.connect(self._on_analysis_tab_changed)
        self.setCentralWidget(central)

    def _bind_shortcuts(self) -> None:
        shortcuts = (
            ("F1", self._show_controls_dialog),
            ("Escape", self._exit_fullscreen),
        )
        for sequence, callback in shortcuts:
            shortcut = QShortcut(QKeySequence(sequence), self)
            shortcut.setContext(Qt.ShortcutContext.WindowShortcut)
            shortcut.activated.connect(
                lambda action=callback: self._run_shortcut(action)
            )
            self._shortcuts.append(shortcut)

    def _run_shortcut(self, callback) -> None:
        if not self._typing_in_progress():
            callback()

    def _menu_action(
        self, name: str, key: str, callback, *, checkable: bool = False
    ) -> QAction:
        action = self._menu_actions.get(name)
        if action is not None:
            return action
        action = QAction(name, self)
        action.setShortcut(QKeySequence(key))
        action.setShortcutContext(Qt.ShortcutContext.WindowShortcut)
        action.setToolTip(f"{name} ({key})")
        action.setCheckable(checkable)
        if callback is not None:
            action.triggered.connect(
                lambda _checked=False, fn=callback: self._run_shortcut(fn)
            )
        self._menu_actions[name] = action
        return action

    def _add_viewer_mode_buttons(self, parent, layout, tool_style) -> None:
        group = QButtonGroup(parent)
        group.setExclusive(True)
        self._mode_button_groups.append(group)
        for label, mode, key in (
            ("Rotate  [Q]", "rotate", "Q"),
            ("Pan  [W]", "pan", "W"),
        ):
            button = QToolButton(parent)
            button.setText(label)
            button.setCheckable(True)
            button.setStyleSheet(tool_style)
            button.setToolTip(f"{label.split('  [')[0]} ({key})")
            button.setChecked(self._viewer_mode == mode)
            button.clicked.connect(
                lambda _checked=False, selected=mode:
                self._set_viewer_mode(selected)
            )
            group.addButton(button)
            layout.addWidget(button)

    def _set_viewer_mode(self, mode: str) -> None:
        if mode not in {"rotate", "pan"}:
            raise ValueError(f"Unknown viewer interaction mode: {mode}")
        self._viewer_mode = mode
        for group in self._mode_button_groups:
            for button in group.buttons():
                button.setChecked(button.text().startswith(
                    "Rotate" if mode == "rotate" else "Pan"
                ))
        for canvas in (getattr(self, "canvas", None),
                       getattr(self, "model_canvas", None)):
            if canvas is not None:
                canvas._update_cursor()

    def _set_temporary_pan(self, enabled: bool) -> None:
        self._space_pan_active = enabled
        for canvas in (getattr(self, "canvas", None),
                       getattr(self, "model_canvas", None)):
            if canvas is not None:
                canvas.set_space_pan(enabled)

    def eventFilter(self, watched, event) -> bool:
        event_type = event.type()
        if event_type not in (QEvent.Type.KeyPress, QEvent.Type.KeyRelease):
            return super().eventFilter(watched, event)
        if (
            event.key() == Qt.Key.Key_Space
            and event_type == QEvent.Type.KeyRelease
            and not event.isAutoRepeat()
        ):
            self._set_temporary_pan(False)
        if self._typing_in_progress():
            if event_type == QEvent.Type.KeyPress and not event.isAutoRepeat():
                disabled = []
                for shortcut in self._shortcuts:
                    if shortcut.isEnabled():
                        shortcut.setEnabled(False)
                        disabled.append(shortcut)
                for action in self._menu_actions.values():
                    if action.isEnabled():
                        action.setEnabled(False)
                        disabled.append(action)
                if disabled:
                    QTimer.singleShot(
                        0,
                        lambda items=disabled: [
                            item.setEnabled(True) for item in items
                        ],
                    )
            return super().eventFilter(watched, event)

        if event.key() == Qt.Key.Key_Space:
            if event_type == QEvent.Type.KeyPress and not event.isAutoRepeat():
                under_mouse = QApplication.widgetAt(QCursor.pos())
                if any(
                    canvas is not None
                    and under_mouse is not None
                    and (
                        under_mouse is canvas
                        or canvas.isAncestorOf(under_mouse)
                    )
                    for canvas in (getattr(self, "canvas", None),
                                   getattr(self, "model_canvas", None))
                ):
                    self._set_temporary_pan(True)
            return False

        if event_type != QEvent.Type.KeyPress or event.isAutoRepeat():
            return super().eventFilter(watched, event)
        focus = QApplication.focusWidget()
        if focus is None:
            return super().eventFilter(watched, event)
        if focus is self.canvas or focus is self.model_canvas:
            direction = {
                Qt.Key.Key_Left: (-1, 0),
                Qt.Key.Key_Right: (1, 0),
                Qt.Key.Key_Up: (0, -1),
                Qt.Key.Key_Down: (0, 1),
            }.get(event.key())
            if direction is not None:
                amount = 5.0 if event.modifiers() & Qt.KeyboardModifier.ShiftModifier else 1.0
                self._pan_keyboard(
                    direction[0] * amount, direction[1] * amount
                )
                return True
        if (
            self.tabs.currentWidget() is self.tab_loads
            and self.load_button_container.isAncestorOf(focus)
            and event.key() in (Qt.Key.Key_Left, Qt.Key.Key_Right)
        ):
            self._navigate_loads(
                -1 if event.key() == Qt.Key.Key_Left else 1
            )
            return True
        return super().eventFilter(watched, event)

    def _show_controls_dialog(self) -> None:
        if self._controls_dialog is None:
            dialog = QDialog(self)
            dialog.setWindowTitle("Controls")
            dialog.setModal(False)
            layout = QGridLayout(dialog)
            tables = []
            for column, title in enumerate(("Mouse / touchpad", "Keyboard")):
                layout.addWidget(QLabel(title), 0, column)
                table = QTableWidget(dialog)
                table.setColumnCount(2)
                table.setHorizontalHeaderLabels(("Input", "Action"))
                table.setRowCount(0)
                table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
                table.horizontalHeader().setSectionResizeMode(
                    QHeaderView.ResizeMode.Stretch
                )
                layout.addWidget(table, 1, column)
                tables.append(table)
            mouse_rows = (
                ("Left-drag (Rotate)", "Rotate the camera view"),
                ("Left-drag (Pan)", "Pan the camera view"),
                ("Shift+left-drag", "Pan the camera view"),
                ("Right / middle drag", "Pan the camera view"),
                ("Hold Space + left-drag", "Temporarily pan"),
                ("Wheel / pinch", "Zoom the camera"),
                ("Double-click", "Fit all"),
                ("Model click (<4 px)", "Select a node or member"),
            )
            keyboard_rows = (
                ("+ / -", "Zoom in / out"),
                ("0", "Reset view"),
                ("Home", "Fit all"),
                ("C", "Center on bridge"),
                ("1 / 2 / 3 / 4", "3D / Elevation / Plan / End"),
                ("Arrow keys", "Pan view when viewer has focus"),
                ("Shift+Arrow", "Pan view in larger steps"),
                ("Left / Right", "Previous / next load when list has focus"),
                ("G", "Toggle grid"),
                ("I", "Toggle node/member IDs"),
                ("B", "Toggle load bands"),
                ("D", "Toggle deflected shape"),
                ("Q / W", "Rotate / Pan mode"),
                ("E", "Expand / restore load viewer"),
                ("R", "Run analysis"),
                ("F", "Toggle force coloring"),
                ("Ctrl+S", "Save PNG"),
                ("Ctrl+Shift+S", "Save all PNGs"),
                ("F11 / Esc", "Enter / exit fullscreen"),
                ("F1", "Show controls"),
            )
            for table, rows in zip(tables, (mouse_rows, keyboard_rows)):
                table.setRowCount(len(rows))
                for row_index, row in enumerate(rows):
                    for column_index, text in enumerate(row):
                        table.setItem(
                            row_index, column_index, QTableWidgetItem(text)
                        )
            dialog.resize(700, 500)
            self._controls_dialog = dialog
        self._controls_dialog.show()
        self._controls_dialog.raise_()
        self._controls_dialog.activateWindow()

    def _shortcut_force_color(self) -> None:
        if self.analysis_results is None:
            return
        self.color_by_force_check.setChecked(
            not self.color_by_force_check.isChecked()
        )

    def _shortcut_view_zoom(self, factor: float | None) -> None:
        if self._typing_in_progress():
            return
        if self.tabs.currentWidget() is self.tab_loads:
            if factor is None:
                self._reset_load_view()
            else:
                self._apply_zoom(factor, "loads")
        elif self.tabs.currentWidget() is self.tab_model:
            if factor is None:
                self._reset_model_camera()
            else:
                self._apply_zoom(factor, "model")

    def _pan_keyboard(self, horizontal: int, vertical: int) -> None:
        if self._typing_in_progress():
            return
        if self.tabs.currentWidget() is self.tab_loads:
            canvas = self.canvas
            view = "loads"
        elif self.tabs.currentWidget() is self.tab_model:
            canvas = self.model_canvas
            view = "model"
        else:
            return
        self._pan_view_pixels(
            view,
            horizontal * canvas.width() * 0.035,
            vertical * canvas.height() * 0.035,
        )

    def _typing_in_progress(self) -> bool:
        focus = QApplication.focusWidget()
        return isinstance(focus, (QLineEdit, QTextEdit, QAbstractSpinBox)) or (
            isinstance(focus, QComboBox) and focus.isEditable()
        )

    def _navigate_loads(self, step: int) -> None:
        if self._typing_in_progress() or self.tabs.currentWidget() is not self.tab_loads:
            return
        if not self._visible_entries:
            return
        try:
            position = self._visible_entries.index(self._selected_idx)
        except ValueError:
            position = 0 if step > 0 else len(self._visible_entries) - 1
        target = self._visible_entries[
            (position + step) % len(self._visible_entries)
        ]
        self._on_load_selection_changed(target)

    def _shortcut_grid(self) -> None:
        if self._typing_in_progress():
            return
        self.grid_check.setChecked(not self.grid_check.isChecked())

    def _on_grid_changed(self, _checked: bool) -> None:
        self.redraw()
        if hasattr(self, "model_axes"):
            self._draw_model()

    def _on_show_ids_changed(self, _checked: bool) -> None:
        self.redraw()
        if hasattr(self, "model_axes"):
            self._draw_model()

    def _reset_current_view(self) -> None:
        if self.tabs.currentWidget() is self.tab_loads:
            self._reset_load_view()
        elif self.tabs.currentWidget() is self.tab_model:
            self._reset_model_camera()

    def _center_current_view(self) -> None:
        if self.tabs.currentWidget() is self.tab_loads:
            self._center_view("loads")
        elif self.tabs.currentWidget() is self.tab_model:
            self._center_view("model")

    def _fit_current_view(self) -> None:
        if self.tabs.currentWidget() is self.tab_loads:
            self._fit_view("loads")
        elif self.tabs.currentWidget() is self.tab_model:
            self._fit_view("model")

    def _set_current_view_preset(self, preset: str) -> None:
        if self.tabs.currentWidget() is self.tab_loads:
            self._set_load_view_preset(preset)
        elif self.tabs.currentWidget() is self.tab_model:
            self._set_model_view_preset(preset)

    def _center_view(self, view: str) -> None:
        if view == "loads":
            self._load_pan[:] = 0.0
            self._apply_load_zoom()
        elif view == "model":
            self._model_pan[:] = 0.0
            self._apply_model_zoom()
        else:
            raise ValueError(f"Unknown viewer: {view}")

    def _fit_view(self, view: str) -> None:
        if view == "loads":
            self._load_zoom_factor = self._load_zoom = 1.0
            self._load_pan[:] = 0.0
            self._apply_load_zoom()
        elif view == "model":
            self._model_zoom_factor = self._model_zoom = 1.0
            self._model_pan[:] = 0.0
            self._apply_model_zoom()
        else:
            raise ValueError(f"Unknown viewer: {view}")

    def _rotate_view(self, view: str, dx: float, dy: float) -> None:
        if view == "loads":
            if not self.fig.axes:
                return
            axes = self.fig.axes[0]
            self._load_view_angles = (axes.elev + dy * 0.4, axes.azim + dx * 0.4)
            axes.view_init(elev=self._load_view_angles[0], azim=self._load_view_angles[1])
            self.canvas.draw_idle()
        elif view == "model":
            self.model_axes.view_init(
                elev=self.model_axes.elev + dy * 0.4,
                azim=self.model_axes.azim + dx * 0.4,
            )
            self.model_canvas.draw_idle()
        else:
            raise ValueError(f"Unknown viewer: {view}")

    def _shortcut_force_color(self) -> None:
        if self._typing_in_progress() or self.analysis_results is None:
            return
        self.color_by_force_check.setChecked(
            not self.color_by_force_check.isChecked()
        )

    def _toggle_fullscreen(self) -> None:
        self._is_fullscreen = not self._is_fullscreen
        self.showFullScreen() if self._is_fullscreen else self.showMaximized()

    def _exit_fullscreen(self) -> None:
        if self._is_fullscreen:
            self._is_fullscreen = False
            self.showMaximized()

    def _build_loads_tab(self) -> None:
        layout = QHBoxLayout(self.tab_loads)
        layout.setContentsMargins(8, 8, 8, 8)
        split = QSplitter(Qt.Orientation.Horizontal, self.tab_loads)
        self.load_splitter = split
        layout.addWidget(split)

        side = QWidget(split)
        self.load_sidebar = side
        side.setMinimumWidth(250)
        side_layout = QVBoxLayout(side)
        side_layout.setContentsMargins(0, 0, 5, 0)
        side_layout.setSpacing(6)

        category_row = QGridLayout()
        category_row.setHorizontalSpacing(5)
        category_row.setVerticalSpacing(4)
        self._load_groups = (
            ("Cases", "Load Case"),
            ("LRFD", "LRFD"),
            ("ASD", "ASD"),
            ("Temp", "Temperature"),
        )
        self._category_buttons: dict[str, QPushButton] = {}
        for position, (label, kind) in enumerate(self._load_groups):
            button = QPushButton(label)
            button.setMinimumWidth(0)
            button.setFixedHeight(26)
            button.setStyleSheet("padding: 2px 5px; font-size: 8pt;")
            button.setCheckable(True)
            button.setAutoExclusive(True)
            button.clicked.connect(
                lambda _checked, target=kind: self._switch_load_category(target)
            )
            self._category_buttons[kind] = button
            category_row.addWidget(button, position // 2, position % 2)
        category_row.setColumnStretch(0, 1)
        category_row.setColumnStretch(1, 1)
        side_layout.addLayout(category_row)

        filter_row = QHBoxLayout()
        filter_row.addWidget(QLabel("Search"))
        self.load_filter = QLineEdit()
        self.load_filter.setPlaceholderText("Filter by name")
        self.load_filter.textChanged.connect(self._populate_load_buttons)
        filter_row.addWidget(self.load_filter, 1)
        side_layout.addLayout(filter_row)

        self.load_button_container = QWidget()
        self.load_button_layout = QGridLayout(self.load_button_container)
        self.load_button_layout.setContentsMargins(0, 0, 0, 0)
        self.load_button_layout.setHorizontalSpacing(5)
        self.load_button_layout.setVerticalSpacing(4)
        self._load_selection_buttons: dict[int, QPushButton] = {}
        self.load_button_container.setMinimumHeight(190)
        self.load_button_container.setMaximumHeight(230)

        detail_card, detail_layout = self._card("LOAD VIEW", side)
        self.load_detail_card = detail_card
        self.copy_detail_button = QPushButton("Copy Detail")
        self.copy_detail_button.clicked.connect(self._copy_load_detail)
        detail_layout.addWidget(self.copy_detail_button)
        self.load_detail = QTextEdit()
        self.load_detail.setReadOnly(True)
        self.load_detail.setMinimumHeight(100)
        self.load_detail.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)
        self.load_detail.setFontFamily("Consolas")
        self.load_detail.setFontPointSize(9)
        detail_layout.addWidget(self.load_detail, 1)
        detail_card.setMinimumHeight(190)

        self.load_content_splitter = QSplitter(Qt.Orientation.Vertical, side)
        self.load_content_splitter.setChildrenCollapsible(False)
        self.load_content_splitter.addWidget(self.load_button_container)
        self.load_content_splitter.addWidget(detail_card)
        self.load_content_splitter.setStretchFactor(0, 3)
        self.load_content_splitter.setStretchFactor(1, 2)
        self.load_content_splitter.setSizes([230, 400])
        side_layout.addWidget(self.load_content_splitter, 1)

        right = QWidget(split)
        right.setMinimumWidth(320)
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(5, 0, 0, 0)
        controls = QHBoxLayout()
        controls.setContentsMargins(0, 0, 0, 0)
        controls.setSpacing(4)
        tool_style = (
            f"QToolButton {{ background: {C_CARD}; color: {C_TXT}; "
            f"border: 1px solid {C_EDGE}; border-radius: 4px; "
            "padding: 3px 8px; }"
            f"QToolButton:hover {{ background: {C_ACC_D}; color: white; "
            f"border-color: {C_ACC_D}; }}"
            f"QToolButton:checked {{ background: {C_ACC_D}; color: white; "
            f"border-color: {C_ACC_D}; }}"
            f"QToolButton:checked {{ background: {C_ACC_D}; color: white; "
            f"border-color: {C_ACC_D}; }}"
        )

        def menu_button(text: str, menu: QMenu) -> QToolButton:
            button = QToolButton(right)
            button.setText(text)
            button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
            button.setMenu(menu)
            button.setFixedHeight(28)
            button.setStyleSheet(tool_style)
            button.setToolTip(f"{text.replace(' ▾', '')} (menu)")
            controls.addWidget(button)
            return button

        view_menu = QMenu(right)
        self.zoom_load_in_button = self._menu_action(
            "Zoom In", "+", lambda: self._shortcut_view_zoom(1.25)
        )
        view_menu.addAction(self.zoom_load_in_button)
        self.zoom_load_out_button = self._menu_action(
            "Zoom Out", "-", lambda: self._shortcut_view_zoom(1.0 / 1.25)
        )
        view_menu.addAction(self.zoom_load_out_button)
        self.reset_load_view_button = self._menu_action(
            "Reset View", "0", self._reset_current_view
        )
        view_menu.addAction(self.reset_load_view_button)
        self.fit_load_view_action = self._menu_action(
            "Fit all", "Home", lambda: self._fit_current_view()
        )
        view_menu.addAction(self.fit_load_view_action)
        self.center_load_view_action = self._menu_action(
            "Center on bridge", "C", self._center_current_view
        )
        view_menu.addAction(self.center_load_view_action)
        view_menu.addSeparator()
        self._load_view_preset_actions = {}
        for label, preset, key in (
            ("3D", "3D", "1"),
            ("Elevation", "Elevation", "2"),
            ("Plan", "Plan", "3"),
            ("End", "End", "4"),
        ):
            action = self._menu_action(
                label, key,
                lambda target=preset: self._set_current_view_preset(target),
            )
            view_menu.addAction(action)
            self._load_view_preset_actions[preset] = action
        for name, key, mode in (
            ("Rotate mode", "Q", "rotate"),
            ("Pan mode", "W", "pan"),
        ):
            view_menu.addAction(self._menu_action(
                name, key, lambda target=mode: self._set_viewer_mode(target)
            ))
        view_menu.addAction(self._menu_action(
            "Expand Viewer", "E", self._toggle_load_viewer_expanded
        ))
        view_button = menu_button("View ▾", view_menu)
        view_button.setToolTip(
            "View (controls). Drag: rotate | Shift+drag or right-drag: pan | "
            "Wheel/pinch: zoom | Double-click: fit all | Hold Space: temporary pan"
        )
        self._add_viewer_mode_buttons(right, controls, tool_style)

        display_menu = QMenu(right)
        self.grid_check = self._menu_action(
            "Grid", "G", None, checkable=True
        )
        display_menu.addAction(self.grid_check)
        self.grid_check.setCheckable(True)
        self.grid_check.setChecked(True)
        self.grid_check.toggled.connect(self._on_grid_changed)
        self.show_load_ids_check = self._menu_action(
            "Show IDs", "I", None, checkable=True
        )
        display_menu.addAction(self.show_load_ids_check)
        self.show_load_ids_check.setCheckable(True)
        self.show_load_ids_check.setChecked(False)
        self.show_load_ids_check.toggled.connect(self._on_show_ids_changed)
        self.show_load_bands_check = self._menu_action(
            "Show load bands", "B", None, checkable=True
        )
        display_menu.addAction(self.show_load_bands_check)
        self.show_load_bands_check.setCheckable(True)
        self.show_load_bands_check.setChecked(False)
        self.show_load_bands_check.toggled.connect(self.redraw)
        menu_button("Display ▾", display_menu)

        color_menu = QMenu(right)
        color_panel = QWidget(color_menu)
        color_controls = QHBoxLayout(color_panel)
        color_controls.setContentsMargins(8, 6, 8, 6)
        color_controls.addWidget(QLabel("Color type"))
        self.color_category = QComboBox()
        self.color_category.addItems(self._load_categories)
        self.color_category.currentTextChanged.connect(self._update_color_swatch)
        self.color_category.setMinimumWidth(80)
        color_controls.addWidget(self.color_category, 1)
        choose_color = QPushButton("Choose")
        choose_color.setFixedHeight(28)
        choose_color.clicked.connect(self._choose_load_color)
        color_controls.addWidget(choose_color)
        self.load_color_swatch = QLabel("   ")
        self.load_color_swatch.setFixedWidth(28)
        self.load_color_swatch.setStyleSheet(
            f"background: {C_CARD2}; border: 1px solid {C_EDGE};"
        )
        color_controls.addWidget(self.load_color_swatch)
        reset_color = QPushButton("Reset")
        reset_color.setFixedHeight(28)
        reset_color.clicked.connect(self._reset_load_color)
        color_controls.addWidget(reset_color)
        color_widget_action = QWidgetAction(color_menu)
        color_widget_action.setDefaultWidget(color_panel)
        color_menu.addAction(color_widget_action)
        menu_button("Color ▾", color_menu)

        export_menu = QMenu(right)
        self.save_png_action = self._menu_action("Save PNG", "Ctrl+S", self.save_png)
        export_menu.addAction(self.save_png_action)
        self.save_all_pngs_action = self._menu_action(
            "Save All PNGs", "Ctrl+Shift+S", self.save_all_pngs
        )
        export_menu.addAction(self.save_all_pngs_action)
        menu_button("Export ▾", export_menu)

        self.expand_load_view_button = QToolButton(right)
        self.expand_load_view_button.setText("Expand Viewer  [E]")
        self.expand_load_view_button.setFixedHeight(28)
        self.expand_load_view_button.setStyleSheet(tool_style)
        self.expand_load_view_button.setToolTip("Expand Viewer (E)")
        self.expand_load_view_button.clicked.connect(
            self._toggle_load_viewer_expanded
        )
        controls.addWidget(self.expand_load_view_button)
        controls.addStretch(1)
        right_layout.addLayout(controls)

        self.fig = draw_load_case(self.model, self.model.load_cases[0])
        self.canvas = ViewerCanvas(
            self.fig,
            on_zoom=lambda factor: self._apply_zoom(factor, "loads"),
            on_pan=lambda dx, dy: self._pan_view_pixels("loads", dx, dy),
            on_rotate=lambda dx, dy: self._rotate_view("loads", dx, dy),
            mode_getter=lambda: self._viewer_mode,
            on_reset=lambda: self._fit_view("loads"),
            parent=right,
        )
        self.fig.axes[0].mouse_init(rotate_btn=[], pan_btn=[], zoom_btn=[])
        self._load_base_limits = self._axes_limits(self.fig.axes[0])
        self._load_box_aspect = self.fig.axes[0].get_box_aspect()
        self.toolbar = NavigationToolbar2QT(self.canvas, right)
        self.toolbar.setVisible(False)
        right_layout.addWidget(self.toolbar)
        right_layout.addWidget(self.canvas, 1)
        self.load_view_hint = QLabel(
            "Drag: rotate  |  Shift+drag: pan  |  Wheel / pinch: zoom  |  "
            "Double-click: fit all  |  F1: all controls",
            right,
        )
        self.load_view_hint.setStyleSheet(f"color: {C_SUB}; font-size: 8pt;")
        right_layout.addWidget(self.load_view_hint)
        split.addWidget(side)
        split.addWidget(right)
        split.setChildrenCollapsible(False)
        split.setHandleWidth(8)
        split.setStretchFactor(0, 0)
        split.setStretchFactor(1, 1)
        split.setSizes(self._load_splitter_sizes)

        self._category_buttons[self._active_kind].setChecked(True)
        self._populate_load_buttons()
        self.redraw()

    def _toggle_load_viewer_expanded(self) -> None:
        self._load_viewer_expanded = not self._load_viewer_expanded
        if self._load_viewer_expanded:
            self._load_splitter_sizes = self.load_splitter.sizes()
            self.load_sidebar.hide()
            self.expand_load_view_button.setText("Show Details  [E]")
            self.expand_load_view_button.setToolTip("Show Details (E)")
        else:
            self.load_sidebar.show()
            self.load_splitter.setSizes(self._load_splitter_sizes)
            self.expand_load_view_button.setText("Expand Viewer  [E]")
            self.expand_load_view_button.setToolTip("Expand Viewer (E)")
        self.canvas.draw_idle()

    def _populate_load_buttons(self, *_args) -> None:
        previous = self._selected_idx
        case, combo = self._current()
        previous_selection_key = case.name if case is not None else combo.name
        query = self.load_filter.text().strip().casefold()
        self._visible_entries = [
            index
            for index, (kind, entry) in enumerate(self.entries)
            if kind == self._active_kind and query in entry.name.casefold()
        ]

        while self.load_button_layout.count():
            item = self.load_button_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        self._load_selection_buttons.clear()

        if not self._visible_entries:
            empty = QPushButton("No matching loads")
            empty.setEnabled(False)
            self.load_button_layout.addWidget(empty, 0, 0, 1, 2)
            return

        if previous in self._visible_entries:
            self._selected_idx = previous
        else:
            self._selected_idx = self._visible_entries[0]

        for position, index in enumerate(self._visible_entries):
            kind, entry = self.entries[index]
            if kind == "Load Case":
                short_name = {
                    "BRIDGE SELF-WEIGHT": "Self Weight",
                    "BRIDGE DECK DEAD LOAD": "Deck Dead",
                    "RAILWAY LIVE LOAD": "Rail Live",
                    "BRIDGE DECK POINT LOAD": "Point Load",
                    "BRIDGE WIND X": "Wind X",
                    "BRIDGE WIND Z": "Wind Z",
                    "BRIDGE SEISMIC X": "Seismic X",
                    "BRIDGE SEISMIC Z": "Seismic Z",
                    "BRIDGE TEMPERATURE +15": "Temperature",
                }.get(entry.name, entry.name)
                label = {
                    "Self Weight": "C1 Dead SW",
                    "Deck Dead": "C2 Deck D",
                    "Rail Live": "C3 Rail L",
                    "Point Load": "C4 Point",
                    "Wind X": "C5 Wind X",
                    "Wind Z": "C6 Wind Z",
                    "Seismic X": "C7 Seis X",
                    "Seismic Z": "C8 Seis Z",
                    "Temperature": "C9 Temp",
                }.get(short_name, f"C{entry.id} {short_name}")
            else:
                category_label = {"Temperature": "TEMP"}.get(kind, kind)
                label = f"{category_label} {entry.id}"
            button = QPushButton(label)
            button.setToolTip(entry.name)
            button.setMinimumWidth(0)
            button.setStyleSheet("padding: 1px 3px; font-size: 8pt;")
            button.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Fixed,
            )
            button.setFixedHeight(24)
            button.setCheckable(True)
            button.setAutoExclusive(True)
            button.clicked.connect(
                lambda _checked, target=index: self._on_load_selection_changed(target)
            )
            button.setChecked(index == self._selected_idx)
            self._load_selection_buttons[index] = button
            self.load_button_layout.addWidget(button, position // 2, position % 2)

        self._select_color_category_for_current_case()
        self.redraw()
        case, combo = self._current()
        if (case.name if case is not None else combo.name) != previous_selection_key:
            self._refresh_visible_analysis_tab()

    def _switch_load_category(self, kind: str) -> None:
        if kind not in self._category_buttons:
            return
        self._active_kind = kind
        for current_kind, button in self._category_buttons.items():
            button.setChecked(current_kind == kind)
        self._populate_load_buttons()

    def _on_load_selection_changed(self, index: int) -> None:
        if index not in self._visible_entries:
            return
        case, combo = self._current()
        previous_selection_key = case.name if case is not None else combo.name
        self._selected_idx = index
        for button_index, button in self._load_selection_buttons.items():
            button.setChecked(button_index == index)
        self._select_color_category_for_current_case()
        self.redraw()
        case, combo = self._current()
        if (case.name if case is not None else combo.name) != previous_selection_key:
            self._refresh_visible_analysis_tab()

    def _select_color_category_for_current_case(self) -> None:
        case, _combo = self._current()
        if case is not None and self.color_category.currentText() != case.category:
            self.color_category.setCurrentText(case.category)

    def _update_color_swatch(self, category: str) -> None:
        color = self.load_colors.get(category, C_CARD2)
        self.load_color_swatch.setStyleSheet(
            f"background: {color}; border: 1px solid {C_EDGE};"
        )

    def _choose_load_color(self) -> None:
        category = self.color_category.currentText()
        initial = QColor(self.load_colors.get(category, C_CARD2))
        color = QColorDialog.getColor(initial, self, f"Choose {category} color")
        if color.isValid():
            self.load_colors[category] = color.name()
            self._update_color_swatch(category)
            self.redraw()

    def _reset_load_color(self) -> None:
        category = self.color_category.currentText()
        self.load_colors.pop(category, None)
        self._update_color_swatch(category)
        self.redraw()

    def _current(self):
        index = self._selected_idx
        if not 0 <= index < len(self.entries):
            index = 0
        kind, entry = self.entries[index]
        if kind == "Load Case":
            return entry, None
        return None, entry

    def redraw(self, *_args) -> None:
        case, combo = self._current()
        selection_key = case.name if case is not None else combo.name
        selection_changed = selection_key != self._last_load_selection_key
        if selection_changed:
            self._last_load_selection_key = selection_key
            self._results_dirty = True
            self._model_dirty = True
        self._update_load_view(case, combo)
        old_figure = self.fig
        if case is not None:
            new_figure = draw_load_case(
                self.model,
                case,
                show_grid=self.grid_check.isChecked(),
                show_band=self.show_load_bands_check.isChecked(),
                load_color=self.load_colors.get(case.category),
                show_ids=self.show_load_ids_check.isChecked(),
            )
        else:
            new_figure = render_combination(
                self.model,
                combo,
                show_grid=self.grid_check.isChecked(),
                show_band=self.show_load_bands_check.isChecked(),
                show_ids=self.show_load_ids_check.isChecked(),
            )
        axes = new_figure.axes[0]
        axes.set_position([0, 0, 1, 1])
        axes.mouse_init(rotate_btn=[], pan_btn=[], zoom_btn=[])
        axes.view_init(elev=self._load_view_angles[0], azim=self._load_view_angles[1])
        self._load_base_limits = self._axes_limits(axes)
        self._load_box_aspect = axes.get_box_aspect()
        new_figure.set_dpi(old_figure.dpi)
        old_figure.clear()
        plt.close(old_figure)
        self.fig = new_figure
        self.canvas.figure = new_figure
        new_figure.set_canvas(self.canvas)
        self.canvas.resizeEvent(
            QResizeEvent(self.canvas.size(), self.canvas.size())
        )
        self._apply_load_zoom()
        self.canvas.draw_idle()

    @staticmethod
    def _axes_limits(axes):
        return axes.get_xlim(), axes.get_ylim(), axes.get_zlim()

    def _apply_load_zoom(self, factor: float = 1.0) -> None:
        """Apply camera zoom while keeping the full bridge limits unchanged."""
        self._load_zoom = min(8.0, max(0.4, self._load_zoom * factor))
        self._load_zoom_factor = self._load_zoom
        self.canvas._zoom = self._load_zoom
        if not self.fig.axes:
            return
        axes = self.fig.axes[0]
        if self._load_base_limits is None:
            self._load_base_limits = self._axes_limits(axes)
        if self._load_box_aspect is None:
            self._load_box_aspect = axes.get_box_aspect()
        axes.set_box_aspect(self._load_box_aspect, zoom=self._load_zoom)
        for (low, high), offset, set_limits in zip(
            self._load_base_limits, self._load_pan,
            (axes.set_xlim, axes.set_ylim, axes.set_zlim),
        ):
            set_limits(low + offset, high + offset)
        self.canvas.draw_idle()

    def _zoom_load_view(self, factor: float) -> None:
        if not math.isfinite(factor) or factor <= 0.0:
            raise ValueError("Zoom factor must be finite and greater than zero")
        self._apply_zoom(factor, "loads")

    def _apply_zoom(self, factor: float, view: str) -> None:
        if not math.isfinite(factor) or factor <= 0.0:
            raise ValueError("Zoom factor must be finite and greater than zero")
        if view == "loads":
            self._apply_load_zoom(factor)
        elif view == "model":
            self._apply_model_zoom(factor)
        else:
            raise ValueError(f"Unknown viewer: {view}")

    def _reset_load_view(self) -> None:
        self._load_zoom_factor = 1.0
        self._load_zoom = 1.0
        self.canvas._zoom = 1.0
        self._load_pan[:] = 0.0
        self._load_view_angles = (22, -50)
        if self.fig.axes:
            self.fig.axes[0].view_init(elev=22, azim=-50)
            self._apply_load_zoom()

    def _set_load_view_preset(self, preset: str) -> None:
        angles = {
            "3D": (22, -50),
            "Elevation": (0, -90),
            "Plan": (90, -90),
            "End": (0, 0),
        }
        if preset not in angles:
            raise ValueError(f"Unknown load-view preset: {preset}")
        self._load_view_angles = angles[preset]
        if self.fig.axes:
            self.fig.axes[0].view_init(*self._load_view_angles)
            self.canvas.draw_idle()

    def _pan_view_pixels(self, view: str, dx: float, dy: float) -> None:
        if view == "loads":
            if not self.fig.axes or self._load_base_limits is None:
                return
            axes = self.fig.axes[0]
            canvas = self.canvas
            limits = self._load_base_limits
            zoom = self._load_zoom_factor
            pan = self._load_pan
        elif view == "model":
            if self._model_base_limits is None:
                return
            axes = self.model_axes
            canvas = self.model_canvas
            limits = self._model_base_limits
            zoom = self._model_zoom_factor
            pan = self._model_pan
        else:
            raise ValueError(f"Unknown viewer: {view}")

        width = max(canvas.width(), 1)
        height = max(canvas.height(), 1)
        spans = np.asarray([high - low for low, high in limits], dtype=float)
        azimuth = math.radians(axes.azim)
        elevation = math.radians(axes.elev)
        screen_right = np.asarray(
            [-math.sin(azimuth), math.cos(azimuth), 0.0]
        )
        screen_up = np.asarray(
            [
                -math.sin(elevation) * math.cos(azimuth),
                -math.sin(elevation) * math.sin(azimuth),
                math.cos(elevation),
            ]
        )
        delta = (
            -screen_right * (dx * spans / (width * zoom))
            + screen_up * (dy * spans / (height * zoom))
        )
        pan += delta
        if view == "loads":
            self._apply_load_zoom()
        else:
            self._apply_model_zoom()

    def _on_analysis_tab_changed(self, index: int) -> None:
        tab = self.tabs.widget(index)
        if tab is self.tab_results and self._results_dirty:
            self._refresh_results_view()
            self._results_dirty = False
        elif tab is self.tab_model and self._model_dirty:
            self._draw_model()
            self._model_dirty = False

    def _refresh_visible_analysis_tab(self) -> None:
        tab = self.tabs.currentWidget()
        if tab is self.tab_results and self._results_dirty:
            self._refresh_results_view()
            self._results_dirty = False
        elif tab is self.tab_model and self._model_dirty:
            self._draw_model()
            self._model_dirty = False

    def _update_load_view(self, case, combo) -> None:
        lines = []
        if case is not None:
            lines.extend(
                (
                    case.name,
                    f"Category: {case.category}",
                    case.description,
                    "",
                    f"Applied loads ({case.loads_summary()}):",
                )
            )
            if case.self_weight:
                sign = "+" if case.self_weight.factor >= 0 else "-"
                lines.append(
                    f"  Self-weight: {abs(case.self_weight.factor):g} x {sign}"
                    f"{case.self_weight.direction}"
                )
            for load in case.nodal_loads:
                force = [
                    f"F{axis}={value:g} kN"
                    for axis, value in zip("xyz", (load.fx, load.fy, load.fz))
                    if value
                ]
                moment = [
                    f"M{axis}={value:g} kN.m"
                    for axis, value in zip("xyz", (load.mx, load.my, load.mz))
                    if value
                ]
                if force or moment:
                    lines.append(f"  N{load.node_id}: " + ", ".join(force + moment))
            distributed_groups = {}
            for load in case.distributed_loads:
                key = (
                    load.magnitude,
                    load.unit,
                    load.direction,
                    load.distribution_type,
                )
                distributed_groups.setdefault(key, []).append(load.member_id)
            for (magnitude, unit, direction, _distribution_type), member_ids in (
                distributed_groups.items()
            ):
                targets = (
                    ", ".join(member_ids)
                    if len(member_ids) <= 8
                    else f"{len(member_ids)} bridge members"
                )
                lines.append(
                    f"  {magnitude:g} {unit} UDL {direction} on {targets}"
                )
            point_groups = {}
            for load in case.point_loads:
                key = (load.magnitude, load.unit, load.direction, load.location)
                point_groups.setdefault(key, []).append(load.member_id)
            for (magnitude, unit, direction, location), member_ids in point_groups.items():
                targets = (
                    ", ".join(member_ids)
                    if len(member_ids) <= 8
                    else f"{len(member_ids)} bridge members"
                )
                lines.append(
                    f"  {magnitude:g} {unit} point {direction} at {location:.0%} "
                    f"on {targets}"
                )
            for load in case.temperature_loads:
                lines.append(
                    f"  Temperature: {load.temperature_change:+g} {load.unit} "
                    f"on {len(load.member_ids)} members"
                )
            if not any(
                (
                    case.self_weight,
                    case.nodal_loads,
                    case.distributed_loads,
                    case.point_loads,
                    case.temperature_loads,
                )
            ):
                lines.append("  No applied loads")
        else:
            lines.extend(
                (combo.name, f"Method: {combo.design_method}", combo.source, "",
                 "Contributing cases:")
            )
            case_by_id = {load_case.id: load_case for load_case in self.model.load_cases}
            for case_id, factor in combo.factors.items():
                lines.append(f"  {factor:g} x {case_by_id[case_id].name}")
        self.load_detail.setPlainText("\n".join(lines))

    def save_png(self) -> None:
        case, combo = self._current()
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        if case is not None:
            safe = case.name.replace(" ", "_").replace("/", "-")
            path = OUTPUT_DIR / f"rev3_loads_case{case.id}_{safe}.png"
            figure = draw_load_case(
                self.model,
                case,
                path,
                show_grid=self.grid_check.isChecked(),
                show_band=self.show_load_bands_check.isChecked(),
                load_color=self.load_colors.get(case.category),
                show_ids=self.show_load_ids_check.isChecked(),
            )
        else:
            safe_name = combo.name.replace(" ", "_").replace("+", "p")
            path = OUTPUT_DIR / f"rev3_combination_{safe_name}.png"
            figure = render_combination(
                self.model,
                combo,
                path,
                show_grid=self.grid_check.isChecked(),
                show_band=self.show_load_bands_check.isChecked(),
                show_ids=self.show_load_ids_check.isChecked(),
            )
        plt.close(figure)
        QMessageBox.information(self, "PNG saved", f"Saved view to:\n{path}")

    def save_all_pngs(self) -> None:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        saved = 0
        for kind, entry in self.entries:
            safe_name = "".join(
                char if char.isalnum() or char in "-_." else "_"
                for char in entry.name
            ).strip("_")
            if kind == "Load Case":
                path = OUTPUT_DIR / f"rev3_loads_case{entry.id}_{safe_name}.png"
                figure = draw_load_case(
                    self.model,
                    entry,
                    path,
                    show_grid=self.grid_check.isChecked(),
                    show_band=self.show_load_bands_check.isChecked(),
                    load_color=self.load_colors.get(entry.category),
                    show_ids=self.show_load_ids_check.isChecked(),
                )
            else:
                path = OUTPUT_DIR / (
                    f"rev3_combination_{kind}_{entry.id}_{safe_name}.png"
                )
                figure = render_combination(
                    self.model,
                    entry,
                    path,
                    show_grid=self.grid_check.isChecked(),
                    show_band=self.show_load_bands_check.isChecked(),
                    show_ids=self.show_load_ids_check.isChecked(),
                )
            plt.close(figure)
            saved += 1
        QMessageBox.information(
            self,
            "PNG export complete",
            f"Saved {saved} load-case and combination views to:\n{OUTPUT_DIR}",
        )

    def _copy_load_detail(self) -> None:
        QApplication.clipboard().setText(self.load_detail.toPlainText())

    @staticmethod
    def _configure_table(table: QTableWidget, headers: tuple[str, ...]) -> None:
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(34)
        table.setShowGrid(True)
        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

    def _build_validation_tab(self) -> None:
        layout = QVBoxLayout(self.tab_valid)
        card, card_layout = self._card("LOAD-CASE VALIDATION", self.tab_valid)
        controls = QHBoxLayout()
        controls.addWidget(QLabel("Filter:"))
        self.validation_category_filter = QComboBox()
        self.validation_category_filter.addItem("All")
        self.validation_category_filter.addItems(
            sorted({case.category for case in self.model.load_cases})
        )
        self.validation_category_filter.currentTextChanged.connect(
            self._refresh_validation_table
        )
        controls.addWidget(self.validation_category_filter)
        controls.addWidget(QLabel("Sort:"))
        self.validation_sort = QComboBox()
        self.validation_sort.addItems(
            ("Total (high-low)", "Total (low-high)", "Case order")
        )
        self.validation_sort.currentTextChanged.connect(
            self._refresh_validation_table
        )
        controls.addWidget(self.validation_sort)
        controls.addStretch(1)
        self.validation_export_button = QPushButton("Export CSV")
        self.validation_export_button.clicked.connect(self._export_validation_csv)
        self.validation_copy_button = QPushButton("Copy")
        self.validation_copy_button.clicked.connect(self._copy_validation_table)
        controls.addWidget(self.validation_export_button)
        controls.addWidget(self.validation_copy_button)
        card_layout.addLayout(controls)

        self.validation_table = QTableWidget()
        self._configure_table(
            self.validation_table,
            ("Case", "Name", "Category", "Total (kN)", "Equilibrium residual (kN)", "Status"),
        )
        self.validation_table.cellClicked.connect(self._on_validation_row_clicked)
        card_layout.addWidget(self.validation_table, 1)
        layout.addWidget(card, 1)

        diaphragm_card, diaphragm_layout = self._card("DIAPHRAGM", self.tab_valid)
        diaphragm_summary = QLabel(self.diaphragm.describe())
        diaphragm_summary.setWordWrap(True)
        diaphragm_layout.addWidget(diaphragm_summary)
        layout.addWidget(diaphragm_card)
        self._refresh_validation_table()

    def _validation_rows(self):
        category = self.validation_category_filter.currentText()
        rows = []
        for case in self.model.load_cases:
            if category != "All" and case.category != category:
                continue
            result = self.results_by_case.get(case.id)
            totals = (
                result.totals
                if result is not None
                else self.model.load_vector(case)[1]
            )
            rows.append(
                (
                    case,
                    sum(totals.values()),
                    result.equilibrium_error if result is not None else None,
                )
            )
        sort_mode = self.validation_sort.currentText()
        if sort_mode == "Total (high-low)":
            rows.sort(key=lambda row: row[1], reverse=True)
        elif sort_mode == "Total (low-high)":
            rows.sort(key=lambda row: row[1])
        return rows

    def _refresh_validation_table(self, *_args) -> None:
        if not hasattr(self, "validation_table"):
            return
        rows = self._validation_rows()
        self.validation_table.setRowCount(len(rows))
        for row_index, (case, total, residual) in enumerate(rows):
            case_item = QTableWidgetItem(str(case.id))
            case_item.setData(Qt.ItemDataRole.UserRole, case.id)
            cells = (
                case_item,
                QTableWidgetItem(case.name),
                QTableWidgetItem(case.category),
                QTableWidgetItem(f"{total:.3f}"),
            )
            for column, item in enumerate(cells):
                self.validation_table.setItem(row_index, column, item)

            if residual is None:
                residual_item = QTableWidgetItem("Not run")
                status_item = QTableWidgetItem("—")
                for item in (residual_item, status_item):
                    item.setForeground(QBrush(QColor(C_SUB)))
                    item.setToolTip("Run analysis to calculate equilibrium residual.")
            else:
                residual_item = QTableWidgetItem(f"{residual:.3e}")
                absolute_residual = abs(residual)
                if absolute_residual <= VALIDATION_RESIDUAL_TOL:
                    color, status = "#2E7D32", "✓"
                    description = "Within tolerance"
                elif absolute_residual <= VALIDATION_RESIDUAL_CRITICAL:
                    color, status = "#C77700", "⚠"
                    description = "Residual exceeds tolerance"
                else:
                    color, status = "#C62828", "✕"
                    description = "Residual exceeds critical limit"
                status_item = QTableWidgetItem(status)
                for item in (residual_item, status_item):
                    item.setForeground(QBrush(QColor(color)))
                    item.setToolTip(
                        f"{description}; tolerance {VALIDATION_RESIDUAL_TOL:.0e} kN."
                    )
            self.validation_table.setItem(row_index, 4, residual_item)
            self.validation_table.setItem(row_index, 5, status_item)
        self.validation_table.resizeRowsToContents()

    def _on_validation_row_clicked(self, row: int, _column: int) -> None:
        item = self.validation_table.item(row, 0)
        if item is None:
            return
        case_id = item.data(Qt.ItemDataRole.UserRole)
        target = next(
            (
                index
                for index, (kind, case) in enumerate(self.entries)
                if kind == "Load Case" and case.id == case_id
            ),
            None,
        )
        if target is None:
            return
        self._category_buttons["Load Case"].setChecked(True)
        self._active_kind = "Load Case"
        self.load_filter.clear()
        self._populate_load_buttons()
        self._on_load_selection_changed(target)
        self.tabs.setCurrentWidget(self.tab_loads)

    def _copy_validation_table(self) -> None:
        lines = [
            "\t".join(
                self.validation_table.horizontalHeaderItem(column).text()
                for column in range(self.validation_table.columnCount())
            )
        ]
        for row in range(self.validation_table.rowCount()):
            lines.append(
                "\t".join(
                    self.validation_table.item(row, column).text()
                    if self.validation_table.item(row, column) is not None
                    else ""
                    for column in range(self.validation_table.columnCount())
                )
            )
        QApplication.clipboard().setText("\n".join(lines))

    def _export_validation_csv(self) -> None:
        try:
            OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            QMessageBox.critical(self, "Validation export failed", str(exc))
            return
        file_path, _selected_filter = QFileDialog.getSaveFileName(
            self,
            "Export validation",
            str(OUTPUT_DIR / "rev3_load_validation.csv"),
            "CSV files (*.csv)",
        )
        if not file_path:
            return
        if not file_path.lower().endswith(".csv"):
            file_path += ".csv"
        try:
            with open(file_path, "w", newline="", encoding="utf-8") as output:
                writer = csv.writer(output)
                writer.writerow(
                    ("Case", "Name", "Category", "Total (kN)",
                     "Equilibrium residual (kN)", "Status")
                )
                for case, total, residual in self._validation_rows():
                    if residual is None:
                        residual_text, status = "", "Not run"
                    elif abs(residual) <= VALIDATION_RESIDUAL_TOL:
                        residual_text, status = f"{residual:.12g}", "Within tolerance"
                    elif abs(residual) <= VALIDATION_RESIDUAL_CRITICAL:
                        residual_text, status = f"{residual:.12g}", "Warning"
                    else:
                        residual_text, status = f"{residual:.12g}", "Critical"
                    writer.writerow(
                        (
                            case.id,
                            case.name,
                            case.category,
                            f"{total:.6f}",
                            residual_text,
                            status,
                        )
                    )
        except OSError as exc:
            QMessageBox.critical(self, "Validation export failed", str(exc))
            return
        QMessageBox.information(
            self, "Validation export complete", f"Saved validation to:\n{file_path}"
        )

    def _build_combinations_tab(self) -> None:
        layout = QVBoxLayout(self.tab_combo)
        card, card_layout = self._card("NSCP LOAD COMBINATIONS", self.tab_combo)
        self.combination_table = QTableWidget()
        self._configure_table(
            self.combination_table,
            ("Type", "ID", "Combination", "Source"),
        )
        combos = [
            (kind, combo)
            for kind, entries in (
                ("LRFD", nscp_lrfd_combinations()),
                ("ASD", nscp_asd_combinations()),
                ("Temperature", nscp_temperature_combinations()),
            )
            for combo in entries
        ]
        self.combination_table.setRowCount(len(combos))
        for row, (kind, combo) in enumerate(combos):
            values = (kind, str(combo.id), combo.name, combo.source)
            for column, value in enumerate(values):
                self.combination_table.setItem(
                    row, column, QTableWidgetItem(value)
                )
        card_layout.addWidget(self.combination_table, 1)
        layout.addWidget(card, 1)

    def _build_results_tab(self) -> None:
        layout = QVBoxLayout(self.tab_results)
        top = QHBoxLayout()
        self.results_status = QLabel("Run an analysis to populate result tables.")
        self.results_status.setStyleSheet("font-weight: bold;")
        self.results_run_button = self.run_analysis_button
        self.export_results_button = QPushButton("Export Results CSV")
        self.export_results_button.setEnabled(False)
        self.export_results_button.clicked.connect(self._export_results_csv)
        top.addWidget(self.results_status, 1)
        top.addWidget(self.export_results_button)
        layout.addLayout(top)

        tables = QSplitter(Qt.Orientation.Horizontal, self.tab_results)
        reaction_card, reaction_layout = self._card("SUPPORT REACTIONS")
        force_card, force_layout = self._card("MAX MEMBER FORCES")
        self.reaction_table = QTableWidget()
        self._configure_table(
            self.reaction_table, ("Node", "Rx (kN)", "Ry (kN)", "Rz (kN)")
        )
        self.member_force_table = QTableWidget()
        self._configure_table(
            self.member_force_table,
            ("Member", "Max N (kN)", "Max V (kN)", "Max M (kN.m)"),
        )
        for table in (self.reaction_table, self.member_force_table):
            table.setRowCount(1)
            table.setSpan(0, 0, 1, table.columnCount())
            table.setItem(
                0,
                0,
                QTableWidgetItem("Run an analysis to view results here."),
            )
        reaction_layout.addWidget(self.reaction_table, 1)
        force_layout.addWidget(
            QLabel(
                "Axial is signed (+ tension / − compression); shear and moment "
                "are maximum resultants over the member span."
            )
        )
        force_layout.addWidget(self.member_force_table, 1)
        tables.addWidget(reaction_card)
        tables.addWidget(force_card)
        tables.setStretchFactor(0, 1)
        tables.setStretchFactor(1, 1)
        layout.addWidget(tables, 1)

    def run_analysis(self) -> None:
        self.results_status.setText("Analysis running...")
        self.run_analysis_button.setEnabled(False)
        self.results_run_button.setEnabled(False)
        QApplication.setOverrideCursor(QCursor(Qt.CursorShape.WaitCursor))
        QApplication.processEvents()
        try:
            model, diaphragm, validation, results, combinations = run_rev3_workflow(
                run_analysis=True,
            )
        except (ImportError, ValueError, RuntimeError, np.linalg.LinAlgError) as exc:
            self.results_status.setText(f"Analysis failed: {exc}")
            QMessageBox.critical(self, "Analysis failed", str(exc))
            return
        finally:
            QApplication.restoreOverrideCursor()
            self.run_analysis_button.setEnabled(True)
            self.results_run_button.setEnabled(True)

        self.model = model
        self.diaphragm = diaphragm
        self.validation = validation
        self.analysis_results = results
        self.results_by_case = {result.load_case_id: result for result in results}
        self.combination_analysis = combinations
        self._member_force_envelope_cache.clear()
        self._results_dirty = True
        self._model_dirty = True
        self.color_by_force_check.setEnabled(True)
        self.deflected_shape_check.setEnabled(True)
        self.deflection_scale.setEnabled(True)
        self.find_critical_button.setEnabled(True)
        self._refresh_validation_table()
        case, combo = self._current()
        self._last_load_selection_key = case.name if case is not None else combo.name
        self.redraw()
        self._refresh_results_view()
        self._results_dirty = False
        self._draw_model()
        self._model_dirty = False

    def _selected_analysis_data(self):
        case, combo = self._current()
        if case is not None:
            result = self.results_by_case.get(case.id)
            if result is None:
                raise ValueError(f"No analysis result is available for {case.name}.")
            return result.displacements, result.reactions, {case.id: 1.0}, case.name

        _load_vector, displacements = self.model.solve_combination(combo)
        reactions = {}
        for case_id, factor in combo.factors.items():
            result = self.results_by_case.get(case_id)
            if result is None:
                raise ValueError(
                    f"No analysis result is available for load case {case_id}."
                )
            for node_id, reaction in result.reactions.items():
                reactions.setdefault(node_id, np.zeros(3))
                reactions[node_id] += factor * reaction
        return displacements, reactions, combo.factors, combo.name

    def _member_force_envelopes(self, displacements, factors):
        case_by_id = {case.id: case for case in self.model.load_cases}
        member_loads = {member: np.zeros(12) for member, _ni, _nj in MEMBERS}
        member_uniform_loads = {
            member: np.zeros(3) for member, _ni, _nj in MEMBERS
        }
        member_point_loads = {member: [] for member, _ni, _nj in MEMBERS}
        transforms = {
            member: element_stiffness_global(member)[1]
            for member, _ni, _nj in MEMBERS
        }
        for case_id, factor in factors.items():
            if abs(factor) < 1e-12:
                continue
            case = case_by_id[case_id]
            if case.self_weight:
                direction = np.zeros(3)
                direction[{"X": 0, "Y": 1, "Z": 2}[case.self_weight.direction]] = 1.0
                for member, ni, nj in MEMBERS:
                    equivalent, weight = self_weight_force(member, case)
                    member_loads[member] += factor * equivalent
                    length = float(
                        np.linalg.norm(np.asarray(NODES[nj]) - np.asarray(NODES[ni]))
                    )
                    member_uniform_loads[member] += (
                        factor
                        * transforms[member][:3, :3]
                        @ direction
                        * (weight / length)
                        * case.self_weight.factor
                    )
            for load in case.distributed_loads:
                member_loads[load.member_id] += (
                    factor * equivalent_nodal_forces_distributed(load.member_id, load)
                )
                member_uniform_loads[load.member_id] += (
                    factor
                    * transforms[load.member_id][:3, :3]
                    @ (np.asarray(DIRECTIONS[load.direction]) * load.magnitude)
                )
            for load in case.point_loads:
                member_loads[load.member_id] += (
                    factor * equivalent_nodal_forces_point(load.member_id, load)
                )
                member_point_loads[load.member_id].append(
                    (
                        load.location,
                        factor
                        * transforms[load.member_id][:3, :3]
                        @ (np.asarray(DIRECTIONS[load.direction]) * load.magnitude),
                    )
                )
            for load in case.temperature_loads:
                for member in load.member_ids:
                    member_loads[member] += factor * thermal_load_vector(
                        member, load.temperature_change,
                    )

        envelopes = {}
        for member, ni, nj in MEMBERS:
            global_stiffness, transform = element_stiffness_global(member)
            element_u = np.zeros(12)
            for offset, node_id in ((0, ni), (6, nj)):
                for dof_index, label in enumerate(
                    ("DX", "DY", "DZ", "RX", "RY", "RZ"),
                ):
                    equation = self.model.dof_map[(node_id, label)]
                    if equation >= 0:
                        element_u[offset + dof_index] = displacements[equation]
            local_u = transform @ element_u
            local_stiffness = transform @ global_stiffness @ transform.T
            local_applied = transform @ member_loads[member]
            end_forces = local_stiffness @ local_u - local_applied
            length = float(
                np.linalg.norm(np.asarray(NODES[nj]) - np.asarray(NODES[ni]))
            )
            point_loads = [
                (location * length, point)
                for location, point in member_point_loads[member]
            ]
            stations = set(np.linspace(0.0, length, 21))
            for location, _point in point_loads:
                stations.add(max(0.0, location - length * 1e-8))
                stations.add(location)

            axial_values = []
            shear_values = []
            moment_values = []
            for x in sorted(stations):
                applied_points = [
                    (position, point)
                    for position, point in point_loads
                    if position <= x
                ]
                axial = -float(end_forces[0]) - member_uniform_loads[member][0] * x
                shear_y = -float(end_forces[1]) - member_uniform_loads[member][1] * x
                shear_z = -float(end_forces[2]) - member_uniform_loads[member][2] * x
                moment_y = (
                    -float(end_forces[4])
                    - x * float(end_forces[2])
                    - member_uniform_loads[member][2] * x**2 / 2
                )
                moment_z = (
                    -float(end_forces[5])
                    + x * float(end_forces[1])
                    + member_uniform_loads[member][1] * x**2 / 2
                )
                for position, point in applied_points:
                    axial -= float(point[0])
                    shear_y -= float(point[1])
                    shear_z -= float(point[2])
                    moment_y -= (x - position) * float(point[2])
                    moment_z += (x - position) * float(point[1])
                axial_values.append(axial)
                shear_values.append(float(np.hypot(shear_y, shear_z)))
                moment_values.append(float(np.hypot(moment_y, moment_z)))
            envelopes[member] = (
                max(axial_values, key=abs),
                max(shear_values),
                max(moment_values),
            )
        return envelopes

    def _refresh_results_view(self) -> None:
        self.reaction_table.setRowCount(0)
        self.member_force_table.setRowCount(0)
        if self.analysis_results is None:
            self.results_status.setText("Run an analysis to populate result tables.")
            self._current_member_forces = None
            self._current_reactions = None
            self._current_displacements = None
            self._current_result_label = None
            self.export_results_button.setEnabled(False)
            self._results_dirty = False
            for table in (self.reaction_table, self.member_force_table):
                table.setRowCount(1)
                table.setSpan(0, 0, 1, table.columnCount())
                table.setItem(
                    0,
                    0,
                    QTableWidgetItem("Run an analysis to view results here."),
                )
            return

        try:
            displacements, reactions, factors, label = self._selected_analysis_data()
            member_forces = self._member_force_envelope_cache.get(label)
            if member_forces is None:
                member_forces = self._member_force_envelopes(displacements, factors)
                self._member_force_envelope_cache[label] = member_forces
        except (KeyError, ValueError, np.linalg.LinAlgError) as exc:
            self.results_status.setText(f"Could not display results: {exc}")
            self._current_member_forces = None
            self._current_reactions = None
            self._current_displacements = None
            self._current_result_label = None
            self.export_results_button.setEnabled(False)
            self._results_dirty = False
            return

        self._current_member_forces = member_forces
        self._current_reactions = reactions
        self._current_displacements = displacements
        self._current_result_label = label
        self.results_status.setText(f"Results for: {label}")
        self.reaction_table.setRowCount(len(reactions))
        for row, (node_id, reaction) in enumerate(sorted(reactions.items())):
            values = (f"N{node_id}", *(f"{value:.3f}" for value in reaction))
            for column, value in enumerate(values):
                self.reaction_table.setItem(
                    row, column, QTableWidgetItem(value)
                )
        ordered_forces = sorted(
            member_forces.items(),
            key=lambda item: abs(item[1][0]),
            reverse=True,
        )
        self.member_force_table.setRowCount(len(ordered_forces))
        for row, (member, (axial, shear, moment)) in enumerate(ordered_forces):
            values = (member, f"{axial:+.3f}", f"{shear:.3f}", f"{moment:.3f}")
            for column, value in enumerate(values):
                self.member_force_table.setItem(
                    row, column, QTableWidgetItem(value)
                )
        self.export_results_button.setEnabled(True)
        self._results_dirty = False
        if isinstance(self._selected, str):
            self._show_detail(self._selected)

    def _export_results_csv(self) -> None:
        if self._current_member_forces is None or self._current_reactions is None:
            QMessageBox.information(
                self, "No results", "Run an analysis before exporting results."
            )
            return
        try:
            OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            QMessageBox.critical(self, "CSV export failed", str(exc))
            return
        default_path = OUTPUT_DIR / "rev3_analysis_results.csv"
        file_path, _selected_filter = QFileDialog.getSaveFileName(
            self,
            "Export analysis results",
            str(default_path),
            "CSV files (*.csv)",
        )
        if not file_path:
            return
        if not file_path.lower().endswith(".csv"):
            file_path += ".csv"
        try:
            self._write_results_csv(file_path)
        except OSError as exc:
            QMessageBox.critical(self, "CSV export failed", str(exc))
            return
        QMessageBox.information(self, "CSV export complete", f"Saved results to:\n{file_path}")

    def _write_results_csv(self, file_path: str) -> None:
        with open(file_path, "w", newline="", encoding="utf-8") as output:
            writer = csv.writer(output)
            writer.writerow(
                (
                    "Result for",
                    self._current_result_label or "",
                )
            )
            writer.writerow(
                (
                    "Type",
                    "ID",
                    "Rx (kN)",
                    "Ry (kN)",
                    "Rz (kN)",
                    "Axial N (kN)",
                    "Shear V (kN)",
                    "Moment M (kN.m)",
                )
            )
            for node_id, reaction in sorted(self._current_reactions.items()):
                writer.writerow(
                    ("Reaction", f"N{node_id}", *[f"{value:.6f}" for value in reaction])
                )
            for member, (axial, shear, moment) in sorted(
                self._current_member_forces.items()
            ):
                writer.writerow(
                    (
                        "Member",
                        member,
                        "",
                        "",
                        "",
                        f"{axial:.6f}",
                        f"{shear:.6f}",
                        f"{moment:.6f}",
                    )
                )

    def _build_model_tab(self) -> None:
        layout = QVBoxLayout(self.tab_model)
        toolbar = QFrame(self.tab_model)
        toolbar.setObjectName("card")
        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setContentsMargins(8, 5, 8, 5)
        toolbar_layout.setSpacing(5)
        tool_style = (
            f"QToolButton {{ background: {C_CARD}; color: {C_TXT}; "
            f"border: 1px solid {C_EDGE}; border-radius: 4px; "
            "padding: 3px 8px; }"
            f"QToolButton:hover {{ background: {C_ACC_D}; color: white; "
            f"border-color: {C_ACC_D}; }}"
        )

        view_menu = QMenu(toolbar)
        self.zoom_in_button = self._menu_action(
            "Zoom In", "+", lambda: self._shortcut_view_zoom(1.25)
        )
        view_menu.addAction(self.zoom_in_button)
        self.zoom_out_button = self._menu_action(
            "Zoom Out", "-", lambda: self._shortcut_view_zoom(1.0 / 1.25)
        )
        view_menu.addAction(self.zoom_out_button)
        self.reset_camera_button = self._menu_action(
            "Reset View", "0", self._reset_current_view
        )
        view_menu.addAction(self.reset_camera_button)
        view_menu.addAction(self._menu_action("Fit all", "Home", self._fit_current_view))
        view_menu.addAction(self._menu_action(
            "Center on bridge", "C", self._center_current_view
        ))
        view_menu.addSeparator()
        self._model_view_preset_actions = {}
        for label, preset, key in (
            ("3D", "3D", "1"),
            ("Elevation", "Elevation", "2"),
            ("Plan", "Plan", "3"),
            ("End", "End", "4"),
        ):
            action = self._menu_action(
                label, key,
                lambda target=preset: self._set_current_view_preset(target),
            )
            view_menu.addAction(action)
            self._model_view_preset_actions[preset] = action
        for name, key, mode in (
            ("Rotate mode", "Q", "rotate"),
            ("Pan mode", "W", "pan"),
        ):
            view_menu.addAction(self._menu_action(
                name, key, lambda target=mode: self._set_viewer_mode(target)
            ))
        view_menu.addAction(self._menu_action(
            "Expand Viewer", "E", self._toggle_load_viewer_expanded
        ))

        view_button = QToolButton(toolbar)
        view_button.setText("View ▾")
        view_button.setMenu(view_menu)
        view_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        view_button.setFixedHeight(28)
        view_button.setStyleSheet(tool_style)
        view_button.setToolTip(
            "View (controls). Drag: rotate | Shift+drag or right-drag: pan | "
            "Wheel/pinch: zoom | Double-click: fit all | Hold Space: temporary pan"
        )
        toolbar_layout.addWidget(view_button)
        self._add_viewer_mode_buttons(toolbar, toolbar_layout, tool_style)

        display_menu = QMenu(toolbar)
        display_menu.addAction(self.grid_check)
        self.show_model_ids_check = self.show_load_ids_check
        display_menu.addAction(self.show_model_ids_check)
        self.color_by_force_check = self._menu_action(
            "Color by axial force", "F", self._draw_model, checkable=True
        )
        display_menu.addAction(self.color_by_force_check)
        self.color_by_force_check.setEnabled(False)
        self.deflected_shape_check = self._menu_action(
            "Show deflected shape", "D", self._draw_model, checkable=True
        )
        display_menu.addAction(self.deflected_shape_check)
        self.deflected_shape_check.setEnabled(False)

        display_panel = QWidget(display_menu)
        display_panel_layout = QHBoxLayout(display_panel)
        display_panel_layout.setContentsMargins(8, 4, 8, 4)
        display_panel_layout.addWidget(QLabel("Deflection scale"))
        self.deflection_scale = QDoubleSpinBox()
        self.deflection_scale.setRange(1.0, 10000.0)
        self.deflection_scale.setValue(50.0)
        self.deflection_scale.setDecimals(0)
        self.deflection_scale.setSuffix("×")
        self.deflection_scale.setToolTip("Scale applied to the displayed displacement.")
        self.deflection_scale.setEnabled(False)
        self.deflection_scale.valueChanged.connect(self._draw_model)
        self.deflection_scale.setFixedWidth(85)
        display_panel_layout.addWidget(self.deflection_scale)
        legend = QLabel("Compression: blue    Near zero: gray    Tension: red")
        legend.setStyleSheet(f"color: {C_SUB};")
        display_panel_layout.addWidget(legend)
        display_widget_action = QWidgetAction(display_menu)
        display_widget_action.setDefaultWidget(display_panel)
        display_menu.addAction(display_widget_action)

        display_button = QToolButton(toolbar)
        display_button.setText("Display ▾")
        display_button.setMenu(display_menu)
        display_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        display_button.setFixedHeight(28)
        display_button.setStyleSheet(tool_style)
        display_button.setToolTip("Display (menu)")
        toolbar_layout.addWidget(display_button)

        export_menu = QMenu(toolbar)
        export_menu.addAction(self.save_png_action)
        export_menu.addAction(self.save_all_pngs_action)
        export_button = QToolButton(toolbar)
        export_button.setText("Export ▾")
        export_button.setMenu(export_menu)
        export_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        export_button.setFixedHeight(28)
        export_button.setStyleSheet(tool_style)
        export_button.setToolTip("Export (menu)")
        toolbar_layout.addWidget(export_button)

        self.find_critical_button = QToolButton(toolbar)
        self.find_critical_button.setText("Find Critical")
        self.find_critical_button.setFixedHeight(28)
        self.find_critical_button.setStyleSheet(tool_style)
        self.find_critical_button.setEnabled(False)
        self.find_critical_button.clicked.connect(self._find_critical_member)
        self.find_critical_button.setToolTip("Find Critical (analysis results)")
        toolbar_layout.addWidget(self.find_critical_button)
        toolbar_layout.addStretch(1)
        layout.addWidget(toolbar)

        split = QSplitter(Qt.Orientation.Horizontal, self.tab_model)
        detail_card, detail_layout = self._card("MODEL EXPLORER")
        self.copy_model_detail_button = QPushButton("Copy Detail")
        self.copy_model_detail_button.clicked.connect(self._copy_model_detail)
        detail_layout.addWidget(self.copy_model_detail_button)
        self.detail = QTextEdit()
        self.detail.setReadOnly(True)
        self.detail.setFontFamily("Consolas")
        self.detail.setPlainText("Click a node or member on the 3D view.")
        detail_layout.addWidget(self.detail, 1)
        split.addWidget(detail_card)
        split.widget(0).setMinimumWidth(280)
        split.widget(0).setMaximumWidth(400)

        self.model_figure = Figure(figsize=(8.4, 7.2), facecolor=C_BG)
        self.model_axes = self.model_figure.add_axes(
            [0.0, 0.0, 1.0, 1.0], projection="3d",
        )
        self.model_canvas = ViewerCanvas(
            self.model_figure,
            on_zoom=lambda factor: self._apply_zoom(factor, "model"),
            on_pan=lambda dx, dy: self._pan_view_pixels("model", dx, dy),
            on_rotate=lambda dx, dy: self._rotate_view("model", dx, dy),
            mode_getter=lambda: self._viewer_mode,
            on_reset=lambda: self._fit_view("model"),
            on_click=self._on_model_click,
            parent=split,
        )
        self.model_axes.view_init(elev=22, azim=-50)
        self.model_canvas.mpl_connect("motion_notify_event", self._on_model_hover)
        self.model_axes.mouse_init(rotate_btn=[], pan_btn=[], zoom_btn=[])
        self.model_canvas.mpl_connect("draw_event", self._update_model_hit_cache)
        self._model_base_limits = None
        self._model_box_aspect = None
        split.addWidget(self.model_canvas)
        split.setStretchFactor(0, 0)
        split.setStretchFactor(1, 1)
        split.setSizes([320, 1000])
        layout.addWidget(split, 1)
        self.model_view_hint = QLabel(
            "Drag: rotate  |  Shift+drag: pan  |  Wheel / pinch: zoom  |  "
            "Double-click: fit all  |  F1: all controls",
            self.tab_model,
        )
        self.model_view_hint.setStyleSheet(f"color: {C_SUB}; font-size: 8pt;")
        layout.addWidget(self.model_view_hint)
        for name, key, callback in (
            ("Run Analysis", "R", self.run_analysis),
            ("Fullscreen", "F11", self._toggle_fullscreen),
        ):
            action = self._menu_action(name, key, callback)
            self.addAction(action)
        self._draw_model()

    def _draw_model(self, *_args) -> None:
        ax = self.model_axes
        elev, azim = ax.elev, ax.azim
        ax.clear()
        ax.set_position([0, 0, 1, 1])
        ax.mouse_init(rotate_btn=[], pan_btn=[], zoom_btn=[])
        ax.set_facecolor(C_BG)
        for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
            pane.set_facecolor(C_BG)
            pane.set_alpha(1.0)
            pane.set_edgecolor(C_BG)
        _draw_structure(
            ax,
            self.model,
            show_ids=self.show_model_ids_check.isChecked(),
            show_grid=self.grid_check.isChecked(),
        )
        force_data = self._current_member_forces
        if self.color_by_force_check.isChecked() and force_data:
            max_axial = max(abs(values[0]) for values in force_data.values())
            threshold = max(1e-6, max_axial * 0.02)
            neutral = np.asarray(mpl_colors.to_rgb("#999999"))
            force_segments = []
            force_colors = []
            for member, ni, nj in MEMBERS:
                axial = force_data[member][0]
                p, q = NODES[ni], NODES[nj]
                force_segments.append(
                    ((p[0], p[2], p[1]), (q[0], q[2], q[1]))
                )
                force_colors.append(
                    self._axial_force_color(
                        axial, max_axial, threshold, neutral,
                    )
                )
            ax.add_collection3d(
                Line3DCollection(
                    force_segments,
                    colors=force_colors,
                    linewidths=5.4,
                    alpha=0.98,
                    zorder=4,
                )
            )
            ax.text2D(
                0.02,
                0.97,
                f"Axial force for {self._current_result_label} (kN)",
                transform=ax.transAxes,
                color=C_TXT,
                fontsize=9,
                bbox={"facecolor": C_CARD, "edgecolor": C_EDGE, "alpha": 0.9},
            )

        if (
            self.deflected_shape_check.isChecked()
            and self._current_displacements is not None
        ):
            scale = self.deflection_scale.value()
            deflected_segments = []
            for _member, ni, nj in MEMBERS:
                deformed = []
                for node_id in (ni, nj):
                    x, y, z = NODES[node_id]
                    translations = []
                    for label in ("DX", "DY", "DZ"):
                        equation = self.model.dof_map[(node_id, label)]
                        translations.append(
                            self._current_displacements[equation]
                            if equation >= 0
                            else 0.0
                        )
                    dx, dy, dz = translations
                    deformed.append(
                        (x + dx * scale, z + dz * scale, y + dy * scale)
                    )
                deflected_segments.append(deformed)
            ax.add_collection3d(
                Line3DCollection(
                    deflected_segments,
                    colors="#D7A52A",
                    linewidths=2.2,
                    linestyles="dashed",
                    alpha=0.95,
                    zorder=5,
                )
            )

        if isinstance(self._selected, int):
            x, y, z = NODES[self._selected]
            _sphere(ax, (x, z, y), 0.36, "#FFC55C", n=18)
        elif self._selected is not None:
            ni, nj = next(
                (ni, nj) for member, ni, nj in MEMBERS if member == self._selected
            )
            p, q = NODES[ni], NODES[nj]
            ax.plot(
                [p[0], q[0]],
                [p[2], q[2]],
                [p[1], q[1]],
                color="#FFC55C",
                lw=7.0,
                zorder=6,
                solid_capstyle="round",
                alpha=0.9,
            )
        x_values = [point[0] for point in NODES.values()]
        z_values = [point[2] for point in NODES.values()]
        y_values = [point[1] for point in NODES.values()]

        def padded_bounds(values):
            low, high = min(values), max(values)
            center = (low + high) / 2.0
            half_range = max((high - low) * 0.55, 0.5)
            return center - half_range, center + half_range

        x_bounds = padded_bounds(x_values)
        z_bounds = padded_bounds(z_values)
        y_bounds = padded_bounds(y_values)
        self._model_base_limits = (x_bounds, z_bounds, y_bounds)
        x_range = x_bounds[1] - x_bounds[0]
        z_range = z_bounds[1] - z_bounds[0]
        y_range = y_bounds[1] - y_bounds[0]
        # Slightly exaggerate bridge width in the perspective view so the two
        # truss planes and cross-bracing remain visually distinct at overview.
        z_display_range = max(z_range, 0.12 * max(x_range, y_range))
        self._model_box_aspect = (x_range, z_display_range, y_range)
        self._apply_model_zoom()
        ax.view_init(elev=elev, azim=azim)
        ax.set_proj_type("persp", focal_length=0.45)
        ax.set_xlabel("X (m)", color=C_TXT, fontsize=11)
        ax.set_ylabel("Z (m)", color=C_TXT, fontsize=11)
        ax.set_zlabel("Y (m)", color=C_TXT, fontsize=11)
        ax.tick_params(labelsize=10, colors="#6A5A8E")
        ax.set_title("Model — click a node or member", color=C_SUB, fontsize=12, pad=2)
        self.model_figure.patch.set_facecolor(C_BG)
        self.model_canvas.draw_idle()

    def _apply_model_zoom(self, factor: float = 1.0) -> None:
        if not math.isfinite(factor) or factor <= 0.0:
            raise ValueError("Zoom factor must be finite and greater than zero")
        self._model_zoom_factor = min(
            8.0,
            max(0.4, self._model_zoom_factor * factor),
        )
        self._model_zoom = self._model_zoom_factor
        self.model_canvas._zoom = self._model_zoom
        if self._model_base_limits is None:
            return
        self.model_axes.set_box_aspect(
            self._model_box_aspect,
            zoom=self._model_zoom_factor,
        )
        for (low, high), offset, set_limits in zip(
            self._model_base_limits,
            self._model_pan,
            (
                self.model_axes.set_xlim,
                self.model_axes.set_ylim,
                self.model_axes.set_zlim,
            ),
        ):
            set_limits(low + offset, high + offset)
        self.model_canvas.draw_idle()

    def _reset_model_camera(self) -> None:
        self._model_zoom_factor = 1.0
        self._model_zoom = 1.0
        self.model_canvas._zoom = 1.0
        self._model_pan[:] = 0.0
        self.model_axes.view_init(elev=22, azim=-50)
        self._apply_model_zoom()
        self.model_canvas.draw_idle()

    def _zoom_model(self, factor: float) -> None:
        self._apply_zoom(factor, "model")

    def _zoom_in(self) -> None:
        self._zoom_model(1.25)

    def _zoom_out(self) -> None:
        self._zoom_model(1.0 / 1.25)

    def _set_model_view_preset(self, preset: str) -> None:
        angles = {
            "3D": (22, -50),
            "Elevation": (0, -90),
            "Plan": (90, -90),
            "End": (0, 0),
        }
        if preset not in angles:
            raise ValueError(f"Unknown model-view preset: {preset}")
        self.model_axes.view_init(*angles[preset])
        self.model_canvas.draw_idle()

    def _find_critical_member(self) -> None:
        if not self._current_member_forces:
            QMessageBox.information(
                self, "No analysis results", "Run an analysis first."
            )
            return
        member = max(
            self._current_member_forces,
            key=lambda name: abs(self._current_member_forces[name][0]),
        )
        self._selected = member
        self._show_detail(member)
        self.tabs.setCurrentWidget(self.tab_model)
        self._draw_model()

    def _copy_model_detail(self) -> None:
        QApplication.clipboard().setText(self.detail.toPlainText())

    def _project_model_point(self, point):
        x2d, y2d, _depth = proj3d.proj_transform(
            point[0], point[2], point[1], self.model_axes.get_proj(),
        )
        return self.model_axes.transData.transform((x2d, y2d))

    def _update_model_hit_cache(self, _event=None) -> None:
        coordinates = []
        hit_items = []
        for node_id, point in NODES.items():
            coordinates.append(point)
            hit_items.append(("node", node_id))
        for member_id, ni, nj in MEMBERS:
            p = np.asarray(NODES[ni], dtype=float)
            q = np.asarray(NODES[nj], dtype=float)
            for fraction in (0.25, 0.5, 0.75):
                coordinates.append(p + (q - p) * fraction)
                hit_items.append(("member", member_id))
        if not coordinates:
            self._model_hit_positions = np.empty((0, 2), dtype=float)
            self._model_hit_items = []
            return

        points = np.asarray(coordinates, dtype=float)
        x2d, y2d, _depth = proj3d.proj_transform(
            points[:, 0],
            points[:, 2],
            points[:, 1],
            self.model_axes.get_proj(),
        )
        self._model_hit_positions = self.model_axes.transData.transform(
            np.column_stack((x2d, y2d))
        )
        self._model_hit_items = hit_items

    def _on_model_hover(self, event) -> None:
        if (
            event.inaxes is not self.model_axes
            or event.x is None
            or event.y is None
        ):
            self.model_canvas.setToolTip("")
            return

        now = time.perf_counter()
        if now - self._last_model_hover_time < 1.0 / 30.0:
            return
        self._last_model_hover_time = now
        if not len(self._model_hit_positions):
            self.model_canvas.setToolTip("")
            return

        delta = self._model_hit_positions - np.array((event.x, event.y))
        distances_squared = np.einsum("ij,ij->i", delta, delta)
        nearest = int(np.argmin(distances_squared))
        if distances_squared[nearest] > 18**2:
            self.model_canvas.setToolTip("")
            return
        kind, item_id = self._model_hit_items[nearest]
        label = f"Node N{item_id}" if kind == "node" else f"Member {item_id}"
        self.model_canvas.setToolTip(label)

    @staticmethod
    def _axial_force_color(axial, maximum, threshold, neutral):
        if abs(axial) <= threshold or maximum <= threshold:
            return mpl_colors.to_hex(neutral)
        strength = min(abs(axial) / maximum, 1.0)
        endpoint = np.asarray(
            mpl_colors.to_rgb("#2878B5" if axial < 0 else "#C62828")
        )
        return mpl_colors.to_hex(neutral + (endpoint - neutral) * strength)

    def _on_model_click(self, x: float, y: float) -> None:
        bounds = self.model_axes.get_window_extent()
        if not (bounds.x0 <= x <= bounds.x1 and bounds.y0 <= y <= bounds.y1):
            return

        if not len(self._model_hit_positions):
            return
        delta = self._model_hit_positions - np.array((x, y))
        nearest = int(np.argmin(np.einsum("ij,ij->i", delta, delta)))
        _kind, selected = self._model_hit_items[nearest]
        if selected is not None:
            self._selected = selected
            self._show_detail(selected)
            self._draw_model()

    def _show_detail(self, selected) -> None:
        if isinstance(selected, int):
            x, y, z = NODES[selected]
            base = selected in SUPPORTS
            in_diaphragm = (
                bool(self.diaphragm.constrained_nodes)
                and (
                    selected in self.diaphragm.constrained_nodes
                    or selected == self.diaphragm.master_node
                )
            )
            lines = [
                f"NODE N{selected}",
                f"  X: {x:.2f} m",
                f"  Y: {y:.2f} m",
                f"  Z: {z:.2f} m",
                f"  support: {'pinned' if base else 'free'}",
                f"  diaphragm: {'yes' if in_diaphragm else 'none (deck is not rigid in-plane)'}",
            ]
        else:
            ni, nj = next(
                (ni, nj) for member, ni, nj in MEMBERS if member == selected
            )
            kind = member_type(selected, ni, nj)
            properties = member_properties(selected)
            lines = [
                f"MEMBER {selected}",
                f"  nodes: N{ni} -> N{nj}",
                f"  type:  {kind}",
                f"  section A: {properties['A'] * 1e4:.1f} cm2",
                f"  material:  {properties['material']}",
                f"  E:  {properties['E'] / 1e6:.0f} MPa",
                f"  alpha: {properties['alpha'] * 1e6:.1f} 1e-6/C",
                "  (loads per case: see Loads tab)",
            ]
            if self._current_member_forces and selected in self._current_member_forces:
                axial, shear, moment = self._current_member_forces[selected]
                lines.extend(
                    (
                        "",
                        "  Selected case / combo:",
                        f"  N: {axial:+.3f} kN",
                        f"  max V: {shear:.3f} kN",
                        f"  max M: {moment:.3f} kN.m",
                    )
                )
        self.detail.setPlainText("\n".join(lines))


def main() -> None:
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = SolverApp()
    window.showMaximized()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
