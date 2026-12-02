"""STRUX — PyQt6 structural-load solver interface.

Run with ``python bridge_app.py``. The interface uses QtAgg for its
interactive Matplotlib load and model views, with guarded optional renderers.
"""

# ViewSettings centralizes renderer, projection/background/grid, member labels,
# display/color modes, transparency, and load/reaction-arrow options. Auto-fit
# bounds use all NODES plus displayed deflected points and arrow tips, padded
# by 8%; they are shared by Matplotlib and OpenGL and refreshed on load,
# geometry/deflection changes, renderer changes, first Model-tab display, and
# resize. The optional OpenGL view uses the same model and results.
# The existing Matplotlib canvas remains the fallback.

from __future__ import annotations

import os
import sys
import warnings
import subprocess
import csv
import math
import time
import textwrap
import traceback
from collections import defaultdict
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Optional

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "--model-data":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python bridge_app.py --model-data DIRECTORY")
    from project_workspace import PROJECT_SUFFIX, unpack_project

    location = Path(sys.argv[2]).resolve()
    os.environ["FORTH_BRIDGE_MODEL_DATA"] = str(
        unpack_project(location) if location.suffix.lower() == PROJECT_SUFFIX else location
    )
    del sys.argv[1:]

os.environ["QT_API"] = "PyQt6"
os.environ["MPLBACKEND"] = "QtAgg"

import matplotlib

matplotlib.use("QtAgg", force=True)

import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib import colors as mpl_colors
import numpy as np
from matplotlib.backends.backend_qtagg import (
    FigureCanvasQTAgg,
    NavigationToolbar2QT,
)
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, MaxNLocator
from matplotlib import colors as mcolors
from mpl_toolkits.mplot3d.art3d import Line3DCollection, Poly3DCollection
from mpl_toolkits.mplot3d import proj3d
from PyQt6.QtCore import QEvent, QLineF, QProcess, QRect, QSettings, QSize, QTimer, Qt, QUrl, pyqtSignal
from PyQt6.QtGui import (
    QAction,
    QBrush,
    QColor,
    QCursor,
    QDesktopServices,
    QFont,
    QIcon,
    QPainter,
    QPixmap,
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
    QAbstractItemView,
    QButtonGroup,
    QCheckBox,
    QFileDialog,
    QInputDialog,
    QDialog,
    QFrame,
    QFormLayout,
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
    QRubberBand,
    QRadioButton,
    QScrollArea,
    QSizePolicy,
    QSlider,
    QSplitter,
    QStackedWidget,
    QSplashScreen,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QToolButton,
    QVBoxLayout,
    QWidget,
    QWidgetAction,
)

from bridge_core import (
    DATABASE_WARNINGS,
    DATA_DIR,
    DatabaseError,
    DIRECTIONS,
    GROUP_COLORS,
    L,
    MATERIALS,
    MEMBER_GROUPS,
    MEMBERS,
    NODES,
    VISUAL_CONTEXT,
    Diaphragm,
    FrameModel,
    LoadCase,
    LoadCombination,
    MemberDistributedLoad,
    MemberPointLoad,
    NodalLoad,
    SECTIONS,
    SUPPORTS,
    SUPPORT_STATUS,
    TemperatureLoad,
    element_stiffness_global,
    equivalent_nodal_forces_distributed,
    equivalent_nodal_forces_point,
    local_axes,
    load_model_database,
    member_material_id,
    member_properties,
    member_section_id,
    member_type,
    nscp_asd_combinations,
    nscp_lrfd_combinations,
    nscp_temperature_combinations,
    require_current_database,
    resolve_torsion,
    run_rev3_workflow,
    self_weight_force,
    support_description,
    thermal_load_vector,
)
from bridge_core import CF_WIND, CS_ILLUSTRATIVE
import bridge_render as render_geometry
from model_editor import save_member_assignment
from load_audit import applied_records
from load_configuration import CONFIG_KEYS
from bridge_results import (
    MEMBER_FORCE_COMPONENTS, interpolate_member_translation, member_result_samples,
    nodal_and_support_envelopes, signed_state_envelopes, station_forces_for_member,
    stationwise_force_envelope,
)
from project_workspace import (
    PROJECT_FILTER, PROJECT_SUFFIX, ProjectWorkspace, database_directory, project_location, project_settings,
)
from strux_ui import appearance_settings, apply_application_style
from engineering_units import ENGLISH, METRIC, base_value, display_header, display_unit, display_value, write_quantities
from inspection_tables import apply_spreadsheet_font, spreadsheet_numeric_font
from strux_brand import (
    BONE, CAFE_NOIR, CONTEXT_COLOR, KOMBU_GREEN, LIGHT_LINEN, MOSS_GREEN, MUTED_TAN, NAME,
    NUMERIC_FONT, OLIVE, STACKED_LOGO, SUBTITLE, WARM_CREAM,
    WINDOW_ICON, application_icon, recent_project_settings, remember_project, set_taskbar_identity,
)

# The analytical benchmarks live in bridge_reports. Importing it must never
# stop the app from starting, and it selects the non-interactive Agg backend as
# a side effect, so QtAgg is selected again straight after (no figures exist yet).
try:
    from bridge_reports import (
        _benchmark_cantilever,
        _benchmark_portal_frame,
        _benchmark_simply_supported_beam,
    )
except Exception as _benchmark_import_error:  # pragma: no cover - defensive
    _BENCHMARK_FUNCTIONS = ()
    _BENCHMARK_IMPORT_ERROR = f"{type(_benchmark_import_error).__name__}: {_benchmark_import_error}"
else:
    _BENCHMARK_FUNCTIONS = (
        _benchmark_cantilever,
        _benchmark_simply_supported_beam,
        _benchmark_portal_frame,
    )
    _BENCHMARK_IMPORT_ERROR = None
matplotlib.use("QtAgg", force=True)


_MODEL_CHARACTERISTIC_LENGTH = float(
    np.median(
        [
            np.linalg.norm(np.asarray(NODES[node_j]) - np.asarray(NODES[node_i]))
            for _, node_i, node_j in MEMBERS
        ]
    )
)
_MODEL_DISPLAY_SPAN = max(
    max(point[axis] for point in NODES.values())
    - min(point[axis] for point in NODES.values())
    for axis in range(3)
)
_LOAD_VIEW_ARROW_LENGTH = max(
    _MODEL_CHARACTERISTIC_LENGTH * 0.12,
    _MODEL_DISPLAY_SPAN * 0.015,
)
_LOAD_VIEW_ARROW_MAX_LENGTH = max(
    _MODEL_CHARACTERISTIC_LENGTH * 0.35,
    _MODEL_DISPLAY_SPAN * 0.03,
)


C_BG = WARM_CREAM
C_CARD = LIGHT_LINEN
C_CARD2 = LIGHT_LINEN
C_EDGE = MUTED_TAN
C_TXT = KOMBU_GREEN
C_SUB = CAFE_NOIR
C_ACC = OLIVE
C_ACC_D = KOMBU_GREEN
VALIDATION_RESIDUAL_TOL = 1e-6
VALIDATION_RESIDUAL_CRITICAL = 1e-3
BENCHMARK_REL_TOL_PCT = 1e-6  # same strict limit as bridge_reports.run_benchmarks
_PARAM_DEFAULTS = {
    "deck_dead_kNm": 5.0,
    "railway_live_kNm": 3.0,
    "point_total_kN": 20.0,
    "cf_wind": CF_WIND,
    "cs": CS_ILLUSTRATIVE,
    "self_weight_factor": -1.0,
    "temperature_change_C": 15.0,
}
_SELECTED_MEMBER_PLACEHOLDER = "Select a Member"
_MEMBER_INDEX = {member: index for index, (member, _i, _j) in enumerate(MEMBERS)}
_FOLLOW_LOAD_TAB_SELECTION = "follow-loads-tab"
_MATERIAL_COLORS = {
    material_name: mpl_colors.to_hex(plt.cm.tab10(index % 10))
    for index, material_name in enumerate(sorted(MATERIALS))
}


def _scale_display_values(
    values,
    maximum: float,
    reference_length: float,
    scale: float = 1.0,
    max_length: Optional[float] = None,
) -> np.ndarray:
    """Map signed load/result values into bounded model-space offsets."""
    values = np.asarray(values, dtype=float)
    if maximum <= 1e-12:
        return np.zeros_like(values)
    scaled = values * (reference_length * scale / maximum)
    if max_length is not None:
        scaled = np.clip(scaled, -max_length, max_length)
    return scaled


@dataclass
class ViewSettings:
    auto_fit: bool = True
    projection: str = "Orthographic"
    renderer: str = "Matplotlib"
    background_color: str = C_BG
    grid: bool = True
    show_nodes: bool = False
    show_global_axes: bool = True
    members_visible: bool = True
    labeling: str = "None"
    label_location: str = "Centered"
    display_mode: str = "Wireframe"
    end_pullback: bool = False
    percent_of_length: int = 5
    color_coding: str = "None"
    show_node_numbers: bool = False
    show_member_numbers: bool = False
    pin_symbols: bool = True
    rigid_offsets: bool = False
    transparency: int = 0
    show_load_arrows: bool = False
    load_selection: str = _FOLLOW_LOAD_TAB_SELECTION
    load_arrow_scale: float = 1.0
    load_color_by_category: bool = True
    show_reaction_arrows: bool = False


@dataclass
class ResultsViewSettings:
    diagram: str = "None"
    show_magnitudes: bool = True
    decimal_places: int = 2
    diagram_scale: float = 1.0
    transparency: int = 40
    reaction_component: str = "All"


_REACTION_COMPONENTS = ("All", "Fx", "Fy", "Fz", "Mx", "My", "Mz")


def _reaction_components(selection):
    if selection == "All":
        return _REACTION_COMPONENTS[1:]
    requested = set(selection.split(",")) if isinstance(selection, str) else set()
    return tuple(name for name in _REACTION_COMPONENTS[1:] if name in requested)


def _model_display_bounds(extra_points=(), margin: float = 0.08):
    """Return padded (X, Z, Y) limits shared by the model renderers."""
    points = [
        (point[0], point[2], point[1])
        for point in NODES.values()
    ]
    points.extend(tuple(point) for point in extra_points)
    coordinates = np.asarray(points, dtype=float)
    low = coordinates.min(axis=0)
    high = coordinates.max(axis=0)
    padding = np.maximum((high - low) * margin, 0.75)
    return tuple(
        (float(low[index] - padding[index]), float(high[index] + padding[index]))
        for index in range(3)
    )


def _apply_model_artist_settings(ax, settings: ViewSettings) -> None:
    member_alpha = 1.0 - settings.transparency / 100.0
    width_scale = 1.7 if settings.display_mode == "Rendered" else 1.0
    for artist in ax.get_children():
        gid = getattr(artist, "get_gid", lambda: None)()
        if gid == "fb_members":
            artist.set_visible(settings.members_visible and (
                settings.display_mode != "Rendered" or isinstance(artist, Poly3DCollection)
            ))
            artist.set_alpha(member_alpha)
            artist.set_linewidths(
                np.asarray(artist.get_linewidths(), dtype=float) * width_scale
            )
            if settings.color_coding == "None" and not isinstance(artist, Poly3DCollection):
                artist.set_color("#000000")
        elif gid == "fb_nodes":
            artist.set_visible(settings.show_nodes)
        elif gid == "fb_supports":
            artist.set_visible(settings.pin_symbols)
        elif gid == "fb_global_axes":
            artist.set_visible(settings.show_global_axes)


DEFAULT_NODE_COLOR = "#64849A"
SELECTED_MEMBER_COLOR = "#D98A40"


def node_marker_diameter(zoom, viewport_height):
    """Return a bounded logical-pixel diameter for analytical node markers."""
    viewport_scale = max(.7, min(1.25, viewport_height / 460))
    return max(1.5, min(8.0, 4.0 * viewport_scale * math.sqrt(max(zoom, .01))))


def scale_node_artists(axes, zoom, viewport_height):
    # Scatter sizes are in square points, independently of Qt's pixel ratio.
    canvas = axes.figure.canvas
    ratio = getattr(canvas, "device_pixel_ratio", 1)
    area = (node_marker_diameter(zoom, viewport_height) * 72 * ratio / axes.figure.get_dpi()) ** 2
    for artist in axes.collections:
        if artist.get_gid() == "fb_nodes":
            artist.set_sizes([area])
    for line in axes.lines:
        if line.get_gid() == "fb_selected_node":
            line.set_markersize(math.sqrt(area) * 1.5)


def _defer_viewport_callback(area, callback):
    """Run after Qt lays out the viewport, unless the owning area is destroyed."""
    timer = QTimer(area)
    timer.setSingleShot(True)
    timer.timeout.connect(timer.deleteLater)
    timer.timeout.connect(callback)
    timer.start(0)


LOAD_BUTTON_HEIGHT = 24
LOAD_BUTTON_SPACING = 4


def load_button_grid_height(count: int) -> int:
    """Exact pixel height of the two-column load-button grid for ``count`` buttons.

    The grid used to be squeezed into leftover space, which clipped the last
    row (C9 Temp) and overlapped the Load View box; sizing it from the number
    of rows removes that guesswork.
    """
    if count <= 0:
        return 32  # the single "No matching loads" placeholder button
    rows = (count + 1) // 2
    return rows * LOAD_BUTTON_HEIGHT + (rows - 1) * LOAD_BUTTON_SPACING


class _NoWheelDoubleSpinBox(QDoubleSpinBox):
    """Spin box that ignores the mouse wheel until it has keyboard focus.

    Inside a scrolling sidebar, scrolling past a spin box would otherwise
    change a load value by accident and mark the results STALE.
    """

    def wheelEvent(self, event) -> None:
        if self.hasFocus():
            super().wheelEvent(event)
        else:
            event.ignore()


def _banner_style(kind: str) -> str:
    """Stylesheet for status banners: neutral, pass, warn or fail."""
    palette = {
        "neutral": (C_CARD2, C_TXT, C_EDGE),
        "pass": ("#E6F4EA", "#1B5E20", "#A5D6A7"),
        "warn": ("#FFF3CD", "#644700", "#D9CBB6"),
        "fail": ("#FDECEA", "#B71C1C", "#F5C6CB"),
    }
    background, foreground, border = palette[kind]
    return (
        f"font-family: '{NUMERIC_FONT}', monospace; font-weight: bold; padding: 8px; background: {background}; "
        f"color: {foreground}; border: 1px solid {border}; border-radius: 4px;"
    )


def collect_benchmark_rows() -> list[dict]:
    """Run each analytical benchmark on its own and never raise.

    A failing or crashing benchmark becomes a visible FAIL/ERROR row instead of
    emptying the whole table (bridge_reports.run_benchmarks stops at the first
    failure, which is right for report generation but not for a live display).
    """
    if not _BENCHMARK_FUNCTIONS:
        return [
            {
                "benchmark": "Benchmarks unavailable",
                "ok": False,
                "error": _BENCHMARK_IMPORT_ERROR or "bridge_reports could not be imported",
            }
        ]
    rows = []
    for function in _BENCHMARK_FUNCTIONS:
        try:
            row = dict(function())
            relative = float(row["relative_error_pct"])
            row["ok"] = math.isfinite(relative) and abs(relative) <= BENCHMARK_REL_TOL_PCT
            row["error"] = None
        except Exception as exc:
            row = {
                "benchmark": function.__name__.replace("_benchmark_", "").replace("_", " "),
                "ok": False,
                "error": f"{type(exc).__name__}: {exc}",
            }
        rows.append(row)
    return rows


def member_end_forces(profile) -> dict:
    """Internal forces at end i and end j from a member's force-diagram profile.

    Uses the same sign convention as the force diagrams: N positive in tension;
    V and M follow the member's local y/z axes.
    """
    keys = (
        ("N", "axial"),
        ("Vy", "shear_y"),
        ("Vz", "shear_z"),
        ("My", "moment_y"),
        ("Mz", "moment_z"),
    )
    if "torsion" in profile:
        keys += (("T", "torsion"),)
    return {
        "i": {label: float(profile[key][0]) for label, key in keys},
        "j": {label: float(profile[key][-1]) for label, key in keys},
    }


def draw_member_diagrams(figure, member_id: str, profile, member_kind: str = "", *, system=METRIC) -> None:
    """Draw axial, shear and moment diagrams along one member onto a Figure."""
    figure.clear()
    stations = display_value(np.asarray(profile["stations"], dtype=float), "m", system)
    panels = (
        ("Axial N (kN)", (("N", "axial", "#C62828"),)),
        (
            "Shear V (kN)",
            (("Vy", "shear_y", "#C62828"), ("Vz", "shear_z", "#2878B5")),
        ),
        (
            "Moment M (kN·m)",
            (("My", "moment_y", "#C62828"), ("Mz", "moment_z", "#2878B5")),
        ),
    )
    if "torsion" in profile:
        panels += (("Torsion T (kN.m)", (("T", "torsion", "#67439B"),)),)
    for axes, (title, series) in zip(figure.subplots(1, len(panels)), panels):
        axes.set_facecolor(C_CARD)
        axes.axhline(0.0, color="#8A8A8A", linewidth=0.8)
        for label, key, color in series:
            unit = "kN·m" if key in ("moment_y", "moment_z", "torsion") else "kN"
            values = display_value(np.asarray(profile[key], dtype=float), unit, system)
            axes.plot(stations, values, color=color, linewidth=1.6, label=label)
            axes.fill_between(stations, 0.0, values, color=color, alpha=0.12)
        axes.set_title(display_header(title, system), fontsize=9, color=C_TXT)
        axes.set_xlabel(display_header("x along member (m)", system), fontsize=8, color=C_SUB)
        axes.tick_params(labelsize=8, colors=C_SUB)
        axes.grid(True, alpha=0.25)
        if len(series) > 1:
            axes.legend(fontsize=7, loc="best")
    heading = f"Member {member_id}"
    if member_kind:
        heading += f" — {member_kind}"
    heading += f" — length {display_value(float(profile['length']), 'm', system):.2f} {display_unit('m', system)}"
    figure.suptitle(heading, fontsize=10, color=C_TXT)
    figure.tight_layout(rect=(0.0, 0.0, 1.0, 0.92))


def _natural_member_key(member_id: str):
    digits = "".join(character for character in member_id if character.isdigit())
    return (member_id.rstrip("0123456789"), int(digits) if digits else 0)


class ModelViewSettingsDialog(QDialog):
    """Edit model-view preferences, with preview and a saved default."""

    def __init__(
        self,
        current_settings: ViewSettings,
        renderer_options,
        load_categories,
        on_preview,
        on_apply,
        on_default,
        on_load_color,
        parent=None,
        load_entries=(),
    ):
        super().__init__(parent)
        self.setWindowTitle("Model View Settings")
        self.setMinimumWidth(520)
        self._original_settings = ViewSettings(**asdict(current_settings))
        self._previewed = False
        self._on_preview = on_preview
        self._on_apply = on_apply
        self._on_default = on_default
        self._on_load_color = on_load_color

        layout = QVBoxLayout(self)
        tabs = QTabWidget(self)
        layout.addWidget(tabs)

        general = QWidget(tabs)
        general_form = QFormLayout(general)
        self.renderer_combo = QComboBox(general)
        self.renderer_combo.addItems(renderer_options)
        self.renderer_combo.setCurrentText(current_settings.renderer)
        self.grid_check = QCheckBox("Show Grid", general)
        self.grid_check.setChecked(current_settings.grid)
        self.nodes_check = QCheckBox("Show Nodes", general)
        self.nodes_check.setChecked(current_settings.show_nodes)
        self.global_axes_check = QCheckBox("Show Global Axes", general)
        self.global_axes_check.setChecked(current_settings.show_global_axes)
        self.auto_fit_check = QCheckBox("Fit view when geometry changes", general)
        self.auto_fit_check.setChecked(current_settings.auto_fit)
        self.projection_combo = QComboBox(general)
        self.projection_combo.addItems(("Orthographic", "Perspective"))
        self.projection_combo.setCurrentText(current_settings.projection)
        self.background_color_button = QPushButton(
            current_settings.background_color, general
        )
        self.background_color_button.setStyleSheet(
            f"background: {current_settings.background_color};"
        )
        self.background_color_button.clicked.connect(self._choose_background)
        general_form.addRow("Renderer", self.renderer_combo)
        general_form.addRow("", self.grid_check)
        general_form.addRow("", self.nodes_check)
        general_form.addRow("", self.global_axes_check)
        general_form.addRow("Projection", self.projection_combo)
        general_form.addRow("", self.auto_fit_check)
        general_form.addRow("Background", self.background_color_button)
        tabs.addTab(general, "General")

        members = QWidget(tabs)
        members_form = QFormLayout(members)
        self.members_check = QCheckBox("Members On", members)
        self.members_check.setChecked(current_settings.members_visible)
        self.labeling_combo = QComboBox(members)
        self.labeling_combo.addItems(
            ("None", "Member ID", "Section", "Material", "Axial Force", "Length")
        )
        self.labeling_combo.setCurrentText(current_settings.labeling)
        self.label_location_combo = QComboBox(members)
        self.label_location_combo.addItems(("Centered", "End i", "End j"))
        self.label_location_combo.setCurrentText(current_settings.label_location)
        self.wireframe_radio = QRadioButton("Wireframe", members)
        self.rendered_radio = QRadioButton("Rendered", members)
        mode_group = QButtonGroup(members)
        mode_group.addButton(self.wireframe_radio)
        mode_group.addButton(self.rendered_radio)
        self.wireframe_radio.setChecked(current_settings.display_mode == "Wireframe")
        self.rendered_radio.setChecked(current_settings.display_mode == "Rendered")
        display_mode_row = QHBoxLayout()
        display_mode_row.addWidget(self.wireframe_radio)
        display_mode_row.addWidget(self.rendered_radio)
        display_mode_container = QWidget(members)
        display_mode_container.setLayout(display_mode_row)
        self.end_pullback_check = QCheckBox("End Pullback", members)
        self.end_pullback_check.setChecked(current_settings.end_pullback)
        self.percent_of_length_spin = QDoubleSpinBox(members)
        self.percent_of_length_spin.setRange(0.0, 50.0)
        self.percent_of_length_spin.setDecimals(1)
        self.percent_of_length_spin.setSuffix("%")
        self.percent_of_length_spin.setValue(current_settings.percent_of_length)
        self.color_coding_combo = QComboBox(members)
        self.color_coding_combo.addItems(
            (
                "None",
                "By Member Type",
                "By Material",
                "By Section",
                "By Axial Force",
            )
        )
        self.color_coding_combo.setToolTip("Color members by model assignment or current axial force.")
        self.color_coding_combo.setCurrentText(current_settings.color_coding)
        self.node_numbers_check = QCheckBox("Show Node Numbers", members)
        self.node_numbers_check.setChecked(current_settings.show_node_numbers)
        self.member_numbers_check = QCheckBox("Show Member Numbers", members)
        self.member_numbers_check.setChecked(current_settings.show_member_numbers)
        self.pin_symbols_check = QCheckBox("Support Markers", members)
        self.pin_symbols_check.setToolTip("Mark support nodes. See Properties for the actual restraints.")
        self.pin_symbols_check.setChecked(current_settings.pin_symbols)
        self.rigid_offsets_check = QCheckBox("Rigid Offsets", members)
        self.rigid_offsets_check.setChecked(current_settings.rigid_offsets)
        self.rigid_offsets_check.setEnabled(False)
        self.rigid_offsets_check.setToolTip("No rigid offsets are defined in this model.")
        self.transparency_slider = QSlider(Qt.Orientation.Horizontal, members)
        self.transparency_slider.setRange(0, 100)
        self.transparency_slider.setValue(current_settings.transparency)
        self.transparency_value = QLabel(f"{current_settings.transparency}%", members)
        transparency_row = QHBoxLayout()
        transparency_row.addWidget(self.transparency_slider, 1)
        transparency_row.addWidget(self.transparency_value)
        self.transparency_slider.valueChanged.connect(
            lambda value: self.transparency_value.setText(f"{value}%")
        )
        self._rendered_controls = (
            self.end_pullback_check,
            self.percent_of_length_spin,
            self.transparency_slider,
        )
        self.wireframe_radio.toggled.connect(self._update_rendered_controls)
        self._update_rendered_controls()
        members_form.addRow("", self.members_check)
        members_form.addRow("Labeling", self.labeling_combo)
        members_form.addRow("Label Location", self.label_location_combo)
        members_form.addRow("Display Mode", display_mode_container)
        members_form.addRow("", self.end_pullback_check)
        members_form.addRow("Percent of Length", self.percent_of_length_spin)
        members_form.addRow("Color Coding", self.color_coding_combo)
        members_form.addRow("Transparency", transparency_row)
        members_form.addRow("", self.pin_symbols_check)
        members_form.addRow("", self.rigid_offsets_check)
        members_form.addRow("", self.node_numbers_check)
        members_form.addRow("", self.member_numbers_check)
        tabs.addTab(members, "Members")

        loads = QWidget(tabs)
        loads_form = QFormLayout(loads)
        self.load_arrows_check = QCheckBox("Show Load Arrows", loads)
        self.load_arrows_check.setChecked(current_settings.show_load_arrows)
        self.load_selection_combo = QComboBox(loads)
        self.load_selection_combo.addItem(
            "Follow Loads tab selection",
            _FOLLOW_LOAD_TAB_SELECTION,
        )
        self.load_selection_combo.setToolTip(
            "Choose a load case or combination for the Model view, or follow "
            "the selection in the Loads tab."
        )
        for kind, entry in load_entries:
            self.load_selection_combo.addItem(
                f"{kind}: {entry.name}",
                f"{kind}:{entry.id}",
            )
        selected_load_index = self.load_selection_combo.findData(
            current_settings.load_selection
        )
        self.load_selection_combo.setCurrentIndex(
            max(0, selected_load_index)
        )
        self.reaction_arrows_check = QCheckBox("Show Reaction Arrows", loads)
        self.reaction_arrows_check.setChecked(current_settings.show_reaction_arrows)
        self.load_arrow_scale_spin = QDoubleSpinBox(loads)
        self.load_arrow_scale_spin.setRange(0.1, 5.0)
        self.load_arrow_scale_spin.setSingleStep(0.1)
        self.load_arrow_scale_spin.setValue(current_settings.load_arrow_scale)
        self.load_color_by_category_check = QCheckBox(
            "Use load colour by category", loads
        )
        self.load_color_by_category_check.setChecked(
            current_settings.load_color_by_category
        )
        self.load_category_combo = QComboBox(loads)
        self.load_category_combo.addItems(load_categories)
        self.load_color_button = QPushButton("Choose category colour", loads)
        self.load_color_button.clicked.connect(
            lambda: self._on_load_color(self.load_category_combo.currentText())
        )
        load_color_row = QHBoxLayout()
        load_color_row.addWidget(self.load_category_combo, 1)
        load_color_row.addWidget(self.load_color_button)
        load_color_container = QWidget(loads)
        load_color_container.setLayout(load_color_row)
        loads_form.addRow("", self.load_arrows_check)
        loads_form.addRow("Display loads from", self.load_selection_combo)
        loads_form.addRow("", self.reaction_arrows_check)
        loads_form.addRow("Arrow Scale", self.load_arrow_scale_spin)
        loads_form.addRow("", self.load_color_by_category_check)
        loads_form.addRow("Category colour", load_color_container)
        tabs.addTab(loads, "Loads")

        self.status_label = QLabel("", self)
        layout.addWidget(self.status_label)
        buttons = QHBoxLayout()
        self.default_check = QCheckBox("Set as Default", self)
        self.preview_button = QPushButton("Preview", self)
        self.apply_button = QPushButton("Apply", self)
        self.cancel_button = QPushButton("Cancel", self)
        buttons.addWidget(self.default_check)
        buttons.addStretch(1)
        buttons.addWidget(self.preview_button)
        buttons.addWidget(self.apply_button)
        buttons.addWidget(self.cancel_button)
        layout.addLayout(buttons)
        self.preview_button.clicked.connect(self._preview)
        self.apply_button.clicked.connect(self._apply)
        self.cancel_button.clicked.connect(self._cancel)

    def _update_rendered_controls(self, *_args) -> None:
        enabled = self.rendered_radio.isChecked()
        for control in self._rendered_controls:
            control.setEnabled(enabled)

    def _choose_background(self) -> None:
        color = QColorDialog.getColor(QColor(self.background_color_button.text()), self)
        if color.isValid():
            self.background_color_button.setText(color.name())
            self.background_color_button.setStyleSheet(f"background: {color.name()};")
            self._preview()

    def _preview(self) -> None:
        self._previewed = True
        self._on_preview(self.values())

    def values(self) -> ViewSettings:
        return ViewSettings(
            auto_fit=self.auto_fit_check.isChecked(),
            projection=self.projection_combo.currentText(),
            renderer=self.renderer_combo.currentText(),
            background_color=self.background_color_button.text(),
            grid=self.grid_check.isChecked(),
            show_nodes=self.nodes_check.isChecked(),
            show_global_axes=self.global_axes_check.isChecked(),
            members_visible=self.members_check.isChecked(),
            labeling=self.labeling_combo.currentText(),
            label_location=self.label_location_combo.currentText(),
            display_mode=(
                "Rendered" if self.rendered_radio.isChecked() else "Wireframe"
            ),
            end_pullback=self.end_pullback_check.isChecked(),
            percent_of_length=round(self.percent_of_length_spin.value()),
            color_coding=self.color_coding_combo.currentText(),
            show_node_numbers=self.node_numbers_check.isChecked(),
            show_member_numbers=self.member_numbers_check.isChecked(),
            pin_symbols=self.pin_symbols_check.isChecked(),
            rigid_offsets=self.rigid_offsets_check.isChecked(),
            transparency=self.transparency_slider.value(),
            show_load_arrows=self.load_arrows_check.isChecked(),
            load_selection=(
                self.load_selection_combo.currentData()
                or _FOLLOW_LOAD_TAB_SELECTION
            ),
            load_arrow_scale=self.load_arrow_scale_spin.value(),
            load_color_by_category=self.load_color_by_category_check.isChecked(),
            show_reaction_arrows=self.reaction_arrows_check.isChecked(),
        )

    def _apply(self) -> None:
        values = self.values()
        if self.default_check.isChecked():
            self._on_default(values)
        self._on_apply(values)
        self._previewed = False
        self.accept()

    def _cancel(self) -> None:
        self.reject()

    def reject(self) -> None:
        if self._previewed:
            self._previewed = False
            self._on_preview(self._original_settings)
        super().reject()


class ResultsViewSettingsDialog(QDialog):
    """Configure result diagrams and magnitude annotations on the model view."""

    def __init__(
        self,
        settings: ResultsViewSettings,
        on_preview,
        on_apply,
        on_default,
        parent=None,
    ):
        super().__init__(parent)
        self.setWindowTitle("Results View Settings")
        self.setMinimumWidth(460)
        self._original_settings = ResultsViewSettings(**asdict(settings))
        self._previewed = False
        self._on_preview = on_preview
        self._on_apply = on_apply
        self._on_default = on_default

        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(10)

        self.diagram_combo = QComboBox(self)
        self.diagram_combo.addItems(
            ("None", "Axial", "Shear Local Y", "Shear Local Z",
             "Moment Local Y", "Moment Local Z", "Torsion Local X")
        )
        self.diagram_combo.setCurrentText(settings.diagram)
        form.addRow("Force Diagram", self.diagram_combo)

        self.reaction_component_combo = QComboBox(self)
        self.reaction_component_combo.addItems(_REACTION_COMPONENTS)
        self.reaction_component_combo.addItem("Custom")
        self.reaction_component_combo.setCurrentText(settings.reaction_component)
        self.reaction_component_combo.setToolTip("Enable reaction arrows in Model View Settings to display this component.")
        form.addRow("Support Reactions", self.reaction_component_combo)
        reaction_options = QWidget(self)
        reaction_layout = QGridLayout(reaction_options)
        reaction_layout.setContentsMargins(0, 0, 0, 0)
        self.reaction_checks = {}
        for index, name in enumerate(_REACTION_COMPONENTS[1:]):
            check = QCheckBox(name, reaction_options)
            check.setChecked(name in _reaction_components(settings.reaction_component))
            reaction_layout.addWidget(check, index // 3, index % 3)
            self.reaction_checks[name] = check
        form.addRow(reaction_options)
        if settings.reaction_component not in _REACTION_COMPONENTS:
            self.reaction_component_combo.setCurrentText("Custom")
        self.reaction_component_combo.currentTextChanged.connect(
            lambda name: reaction_options.setVisible(name == "Custom"))
        reaction_options.setVisible(self.reaction_component_combo.currentText() == "Custom")

        self.magnitudes_check = QCheckBox("Show critical member magnitudes", self)
        self.magnitudes_check.setChecked(settings.show_magnitudes)
        form.addRow("", self.magnitudes_check)

        self.decimal_places_spin = QDoubleSpinBox(self)
        self.decimal_places_spin.setRange(0, 5)
        self.decimal_places_spin.setDecimals(0)
        self.decimal_places_spin.setValue(settings.decimal_places)
        form.addRow("Decimal Places", self.decimal_places_spin)

        self.diagram_scale_spin = QDoubleSpinBox(self)
        self.diagram_scale_spin.setRange(0.1, 3.0)
        self.diagram_scale_spin.setSingleStep(0.1)
        self.diagram_scale_spin.setSuffix("×")
        self.diagram_scale_spin.setValue(settings.diagram_scale)
        form.addRow("Diagram Size", self.diagram_scale_spin)

        self.transparency_slider = QSlider(Qt.Orientation.Horizontal, self)
        self.transparency_slider.setRange(0, 90)
        self.transparency_slider.setValue(settings.transparency)
        self.transparency_value = QLabel(f"{settings.transparency}%", self)
        transparency_row = QHBoxLayout()
        transparency_row.addWidget(self.transparency_slider, 1)
        transparency_row.addWidget(self.transparency_value)
        self.transparency_slider.valueChanged.connect(
            lambda value: self.transparency_value.setText(f"{value}%")
        )
        form.addRow("Diagram Transparency", transparency_row)
        layout.addLayout(form)

        description = QLabel(
            "Positive values are red and negative values are blue. "
            "Shear and moment directions use each member's local axes.",
            self,
        )
        description.setWordWrap(True)
        layout.addWidget(description)

        buttons = QHBoxLayout()
        self.default_check = QCheckBox("Set as Default", self)
        self.preview_button = QPushButton("Preview", self)
        self.apply_button = QPushButton("Apply", self)
        self.cancel_button = QPushButton("Cancel", self)
        buttons.addWidget(self.default_check)
        buttons.addStretch(1)
        buttons.addWidget(self.preview_button)
        buttons.addWidget(self.apply_button)
        buttons.addWidget(self.cancel_button)
        layout.addLayout(buttons)
        self.preview_button.clicked.connect(self._preview)
        self.apply_button.clicked.connect(self._apply)
        self.cancel_button.clicked.connect(self._cancel)

    def values(self) -> ResultsViewSettings:
        reaction = self.reaction_component_combo.currentText()
        if reaction == "Custom":
            reaction = ",".join(name for name, check in self.reaction_checks.items() if check.isChecked())
        return ResultsViewSettings(
            diagram=self.diagram_combo.currentText(),
            show_magnitudes=self.magnitudes_check.isChecked(),
            decimal_places=int(self.decimal_places_spin.value()),
            diagram_scale=self.diagram_scale_spin.value(),
            transparency=self.transparency_slider.value(),
            reaction_component=reaction,
        )

    def _apply(self) -> None:
        values = self.values()
        if self.default_check.isChecked():
            self._on_default(values)
        self._on_apply(values)
        self._previewed = False
        self.accept()

    def _cancel(self) -> None:
        self.reject()

    def _preview(self) -> None:
        self._previewed = True
        self._on_preview(self.values())

    def reject(self) -> None:
        if self._previewed:
            self._previewed = False
            self._on_preview(self._original_settings)
        super().reject()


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
        on_box_zoom=None,
        on_resize=None,
        parent=None,
        ignore_input_at=None,
        on_double_click=None,
    ):
        super().__init__(figure)
        self.on_zoom = on_zoom
        self.on_pan = on_pan
        self.on_rotate = on_rotate
        self.mode_getter = mode_getter or (lambda: "rotate")
        self.on_reset = on_reset
        self.on_click = on_click
        self.on_double_click = on_double_click
        self.ignore_input_at = ignore_input_at
        self._ignored_press = False
        self.on_box_zoom = on_box_zoom
        self.on_resize = on_resize
        self._resize_timer = QTimer(self)
        self._resize_timer.setSingleShot(True)
        self._resize_timer.setInterval(120)
        self._resize_timer.timeout.connect(self._notify_resize)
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
        self._zoom_box_mode = False
        self._zoom_box_start = None
        self._zoom_box_rubber_band = QRubberBand(
            QRubberBand.Shape.Rectangle, self
        )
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

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self.on_resize is not None:
            self._resize_timer.start()

    def _notify_resize(self) -> None:
        if self.on_resize is not None:
            self.on_resize()

    def set_space_pan(self, enabled: bool) -> None:
        self._space_pan = enabled
        self._update_cursor()

    def _is_input_ignored(self, position) -> bool:
        return bool(
            self.ignore_input_at is not None
            and self.ignore_input_at(position)
        )

    def set_zoom_box_mode(self, enabled: bool) -> None:
        self._zoom_box_mode = bool(enabled)
        self._zoom_box_start = None
        self._zoom_box_rubber_band.hide()
        self.setCursor(
            Qt.CursorShape.CrossCursor
            if self._zoom_box_mode
            else Qt.CursorShape.ArrowCursor
        )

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
        hide_force_diagrams = []
        for axes in self.figure.axes:
            for pane in (axes.xaxis.pane, axes.yaxis.pane, axes.zaxis.pane):
                panes.append(pane)
            for text in axes.texts:
                if text.get_gid() in (
                    "fb_id_text",
                    "fb_model_label",
                    "fb_force_diagram_label",
                ):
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
                elif gid in ("fb_force_diagram", "fb_force_diagram_fill"):
                    hide_force_diagrams.append(collection)
                elif gid in ("fb_load_arrow", "fb_load_band"):
                    hide_arrows.append(collection)
        for artist in (
            hide_text + hide_arrows + hide_bands + hide_nodes + hide_force_diagrams
        ):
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

    def _start_drag(self, global_position) -> None:
        self._drag_active = True
        self._left_last_pos = self._left_press_pos or global_position
        self._drag_draw_pending = False
        self._drag_draw_in_flight = False
        self._drag_last_draw_started = 0.0
        self._apply_drag_optimizations(True)
        self._update_cursor(dragging=True)

    def _drag_pos(self, event):
        global_position = event.globalPosition()
        return global_position.x(), global_position.y()

    def mousePressEvent(self, event) -> None:
        gx, gy = self._drag_pos(event)
        if self._is_input_ignored(event.position()):
            self._ignored_press = True
            event.accept()
            return
        button = event.button()
        modifiers = event.modifiers()
        position = event.position()
        self.setFocus(Qt.FocusReason.MouseFocusReason)
        if (
            button == Qt.MouseButton.LeftButton
            and self._zoom_box_mode
            and self.on_box_zoom is not None
        ):
            self._zoom_box_start = position.toPoint()
            self._zoom_box_rubber_band.setGeometry(
                QRect(self._zoom_box_start, self._zoom_box_start)
            )
            self._zoom_box_rubber_band.show()
            event.accept()
            return
        pan_gesture = (
            button in (Qt.MouseButton.RightButton, Qt.MouseButton.MiddleButton)
        )
        if pan_gesture and self.on_pan is not None:
            self._pan_active = True
            self._pan_last_pos = (gx, gy)
            self._last_pan_update = time.perf_counter()
            self._left_press_pos = (gx, gy)
            self._start_drag((gx, gy))
            self.grabMouse()
            event.accept()
            return
        if button == Qt.MouseButton.LeftButton:
            self._left_press_pos = (gx, gy)
            self._left_last_pos = (gx, gy)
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
        gx, gy = self._drag_pos(event)
        position = event.position()
        if self._zoom_box_start is not None:
            self._zoom_box_rubber_band.setGeometry(
                QRect(self._zoom_box_start, position.toPoint()).normalized()
            )
            event.accept()
            return
        if self._pan_active and self._pan_last_pos is not None:
            now = time.perf_counter()
            if now - self._last_pan_update >= 1.0 / 30.0:
                dx = gx - self._pan_last_pos[0]
                dy = gy - self._pan_last_pos[1]
                if dx or dy:
                    self.on_pan(dx, dy)
                    self._pan_last_pos = (gx, gy)
                    self._last_pan_update = now
            event.accept()
            return
        if self._left_press_pos is not None:
            if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                self._left_pan_requested = True
            dx = gx - self._left_press_pos[0]
            dy = gy - self._left_press_pos[1]
            if dx * dx + dy * dy >= 16.0:
                self._left_dragged = True
                if not self._drag_active:
                    self._start_drag((gx, gy))
                if self._left_last_pos is not None:
                    move_x = gx - self._left_last_pos[0]
                    move_y = gy - self._left_last_pos[1]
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
                        self._left_last_pos = (gx, gy)
                        self._last_pan_update = now
        event.accept()

    def mouseReleaseEvent(self, event) -> None:
        gx, gy = self._drag_pos(event)
        if self._ignored_press:
            self._ignored_press = False
            event.accept()
            return
        if (
            event.button() == Qt.MouseButton.LeftButton
            and self._zoom_box_start is not None
        ):
            box = QRect(self._zoom_box_start, event.position().toPoint()).normalized()
            self._zoom_box_start = None
            self._zoom_box_rubber_band.hide()
            if box.width() >= 8 and box.height() >= 8:
                self.on_box_zoom(box)
            event.accept()
            return
        if self._pan_active or self._drag_active:
            position = event.position()
            last_position = self._pan_last_pos if self._pan_active else self._left_last_pos
            if last_position is not None:
                dx = gx - last_position[0]
                dy = gy - last_position[1]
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
            dx = gx - self._left_press_pos[0]
            dy = gy - self._left_press_pos[1]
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
        if self._is_input_ignored(event.position()):
            event.accept()
            return
        self._left_press_pos = None
        self._left_last_pos = None
        self._left_dragged = False
        position = event.position()
        ratio = self.device_pixel_ratio
        handled = (event.button() == Qt.MouseButton.LeftButton and self.on_double_click
                   and self._zoom_box_start is None and
                   self.on_double_click(position.x() * ratio, (self.height() - position.y()) * ratio))
        if not handled and self.on_reset is not None:
            self.on_reset()
        event.accept()

    def pan_by_pixels(self, dx: float, dy: float) -> None:
        if self.on_pan is not None:
            self.on_pan(dx, dy)

    def wheelEvent(self, event) -> None:
        if self._is_input_ignored(event.position()):
            event.accept()
            return
        delta = event.angleDelta().y()
        if delta == 0:
            delta = event.pixelDelta().y()
        if delta:
            factor = min(1.25, max(0.8, 1.1 ** (delta / 120.0)))
            self.on_zoom(factor)
        event.accept()

    def event(self, event) -> bool:
        if event.type() in (QEvent.Type.UngrabMouse, QEvent.Type.WindowDeactivate, QEvent.Type.FocusOut, QEvent.Type.Hide):
            if getattr(self, "_zoom_box_start", None) is not None:
                self._zoom_box_start = None
                self._zoom_box_rubber_band.hide()
            if (getattr(self, "_drag_active", False) or getattr(self, "_pan_active", False)
                    or getattr(self, "_left_press_pos", None) is not None):
                captured = self._pan_active
                self._finish_pan()
                if captured and QWidget.mouseGrabber() is self:
                    self.releaseMouse()
            self._ignored_press = False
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


try:
    import pyqtgraph.opengl as gl
    from PyQt6.QtGui import QMatrix4x4, QVector3D
except (ImportError, OSError, RuntimeError):
    GLBridgeView = None
else:
    # pyqtgraph caches shader IDs across widgets. Keep those IDs valid when
    # the application opens a replacement viewport or another native window.
    if QApplication.instance() is None:
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)

    class _GLLabelOverlay(QWidget):
        def paintEvent(self, event):
            view = self.parentWidget()
            points = np.asarray([point for point, _, _ in view._labels]).reshape(-1, 3)
            pixels, _, valid = view._project_points(points)
            painter = QPainter(self)
            try:
                painter.setFont(QFont("Segoe UI", 8))
                metrics = painter.fontMetrics()
                occupied = [view._paint_overview(painter)] if view._overview_enabled else []
                for index in np.flatnonzero(valid):
                    _, label, color = view._labels[index]
                    x, y = np.rint(pixels[index]).astype(int)
                    box = QRect(int(x) - 2, int(y) - metrics.ascent() - 2,
                                metrics.horizontalAdvance(label) + 4, metrics.height() + 4)
                    if not self.rect().contains(box) or any(old.intersects(box) for old in occupied):
                        continue
                    painter.setPen(QColor(color))
                    painter.drawText(int(x), int(y), label)
                    occupied.append(box)
            finally:
                painter.end()

    class GLBridgeView(gl.GLViewWidget):
        """Draw structural geometry in display (longitudinal, transverse, up) coordinates."""

        failed = pyqtSignal(str)
        entity_selected = pyqtSignal(object)
        member_activated = pyqtSignal(str)

        def __init__(self, parent=None):
            super().__init__(parent)
            self.opts.update(fov=35, elevation=22, azimuth=-50)
            self._bridge_items = []
            self._bounds_diagonal = 1.0
            self._node_markers = None
            self._marker_fit_distance = 1.0
            self._fit_bounds = None
            self._fit_on_show = True
            self._camera_on_show = None
            self._labels = []
            self._overview_enabled = False
            self._label_overlay = _GLLabelOverlay(self)
            self._label_overlay.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            self._label_overlay.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
            self._label_overlay.setGeometry(self.rect())
            self._project_key = None
            self._orthographic = False
            self._node_ids = ()
            self._member_ids = ()
            self._node_points = np.empty((0, 3))
            self._member_points = np.empty((0, 2, 3))
            self._selection_items = []
            self._selected_id = None
            self._show_node_markers = False
            self._show_members = True
            self._zoom_box_mode = False
            self._zoom_box = QRubberBand(QRubberBand.Shape.Rectangle, self)
            self._gesture_button = None
            self._last_mouse_pos = None
            self._press_pos = None
            self._dragged = False
            self.interaction_mode = "rotate"
            self._failed = False
            self.setBackgroundColor("#F4EFE7")

        def _report_failure(self, reason):
            if not self._failed:
                self._failed = True
                QTimer.singleShot(0, lambda: self.failed.emit(str(reason)))

        def showEvent(self, event):
            super().showEvent(event)
            if self._fit_on_show and self._fit_bounds is not None:
                self.fit_all(self._fit_bounds)
                self._fit_on_show = False
            if self._camera_on_show is not None:
                restore, self._camera_on_show = self._camera_on_show, None
                QTimer.singleShot(0, restore)
            QTimer.singleShot(350, self._check_context)

        def _check_context(self):
            if self.isVisible() and not self.isValid():
                self._report_failure("Qt could not create an OpenGL rendering context")

        def initializeGL(self):
            try:
                super().initializeGL()
            except Exception as exc:
                self._report_failure(exc)

        def paintGL(self):
            if not self._failed:
                try:
                    with warnings.catch_warnings():
                        # pyqtgraph reports caught item paint exceptions as warnings.
                        warnings.filterwarnings("error", category=RuntimeWarning,
                                                module=r"pyqtgraph\.opengl\.GLViewWidget")
                        selected_node = self._selection_items[0] if isinstance(self._selected_id, int) and self._selection_items else None
                        if self._node_markers is not None or selected_node is not None:
                            diameter = node_marker_diameter(
                                self._marker_fit_distance / self.opts["distance"], self.height(),
                            ) * self.devicePixelRatioF()
                            if self._node_markers is not None and self._node_markers.size != diameter:
                                self._node_markers.setData(size=diameter)
                            if selected_node is not None and selected_node.size != diameter * 1.5:
                                selected_node.setData(size=diameter * 1.5)
                        super().paintGL()
                    self._label_overlay.update()
                except Exception as exc:
                    self._report_failure(exc)

        def resizeEvent(self, event):
            super().resizeEvent(event)
            self._label_overlay.setGeometry(self.rect())

        def projectionMatrix(self, region=None, viewport=None):
            if viewport is None:
                viewport = self.getViewport()
            if isinstance(viewport, QRect):
                width, height = viewport.width(), viewport.height()
            else:
                _, _, width, height = viewport
            aspect = max(float(width) / max(height, 1), 1e-6)
            distance = max(float(self.opts.get("distance", 1.0)), 0.01)
            near = max(0.005, min(distance * 0.001, self._bounds_diagonal * 0.01))
            far = distance + self._bounds_diagonal * 10.0
            matrix = QMatrix4x4()
            if getattr(self, "_orthographic", False):
                height = distance * math.tan(math.radians(self.opts["fov"]) / 2)
                half_width = height * aspect
                matrix.ortho(-half_width, half_width, -height, height, -far, far)
            else:
                matrix.perspective(float(self.opts["fov"]), aspect, near, far)
            return matrix

        def _add_bridge_item(self, item):
            self.addItem(item)
            self._bridge_items.append(item)
            return item

        def _line_item(self, points, color, width=1.0, translucent=False):
            return gl.GLLinePlotItem(
                pos=np.asarray(points, dtype=np.float32).reshape(-1, 3),
                color=color, width=width, antialias=True, mode="lines",
                glOptions="translucent" if translucent else "opaque",
            )

        def _paint_overview(self, painter):
            width = min(220, max(80, self.width() // 3))
            height = min(112, max(50, self.height() // 3))
            box = QRect(max(0, self.width() - width - 10), 10, width, height)
            painter.fillRect(box, QColor("#FBF8F2"))
            painter.setPen(QColor("#887968"))
            painter.drawRect(box)
            painter.drawText(box.left() + 7, box.top() + 13, "Full bridge")
            if not len(self._member_points):
                return box
            rotation = np.asarray(self.viewMatrix().data()).reshape(4, 4).T
            basis = rotation[:2, :3].copy()
            basis[1] *= -1
            projected = self._member_points @ basis.T
            all_points = projected.reshape(-1, 2)
            low, high = all_points.min(axis=0), all_points.max(axis=0)
            midpoint = (low + high) / 2
            span = np.maximum(high - low, 1)
            scale = min((width - 16) / span[0], (height - 27) / span[1])
            origin = np.array((box.center().x(), box.center().y() + 7))
            projected = (projected - midpoint) * scale + origin
            painter.setPen(QColor("#40535C"))
            painter.drawLines([QLineF(*map(float, ends.ravel())) for ends in projected])
            world_center = self.opts["center"]
            center = (basis @ np.array((world_center.x(), world_center.y(), world_center.z()))
                      - midpoint) * scale + origin
            vertical = self.opts["distance"] * math.tan(math.radians(self.opts["fov"]) / 2)
            horizontal = vertical * self.width() / max(self.height(), 1)
            half = np.array((horizontal, vertical)) * scale
            left, top = np.maximum(center - half, (box.left(), box.top() + 17))
            right, bottom = np.minimum(center + half, (box.right(), box.bottom()))
            if right > left and bottom > top:
                painter.setPen(QColor("#BD4C1E"))
                painter.drawRect(QRect(round(left), round(top), round(right - left), round(bottom - top)))
            return box

        def _draw_reference(self, bounds, settings, unit_system=METRIC):
            if not bounds:
                return
            (xmin, xmax), (zmin, zmax), (ymin, ymax) = bounds
            if settings.grid:
                grid = []
                for x in np.linspace(xmin, xmax, 7):
                    grid.extend(((x, zmin, ymin), (x, zmax, ymin)))
                for z in np.linspace(zmin, zmax, 4):
                    grid.extend(((xmin, z, ymin), (xmax, z, ymin)))
                self._add_bridge_item(self._line_item(grid, (0.63, 0.61, 0.57, 0.55),
                                                      translucent=True))
            if settings.show_global_axes:
                origin = (xmin, zmin, ymin)
                unit = display_unit("m", unit_system)
                for point, label, color in (
                    ((xmax, zmin, ymin), f"X ({unit})", "#8E403B"),
                    ((xmin, zmax, ymin), f"Z ({unit})", "#315C87"),
                    ((xmin, zmin, ymax), f"Y ({unit})", "#36654B"),
                ):
                    self._add_bridge_item(self._line_item((origin, point), mpl_colors.to_rgba(color), 1.5))
                    self._labels.append((point, label, color))

        def set_model(
            self, *, nodes, members, member_colors, members_visible,
            deflected_segments, arrows, show_node_numbers, labels, bounds,
            background, force_diagram_segments=None, settings=None, supports=(),
            radii=(), selected=None, project=None, display_nodes=None, graphics=None,
            context=(), diagram_surfaces=(), diagram_opacity=0.6, extra_lines=(),
            unit_system=METRIC, section_faces=None, context_faces=(),
        ):
            for item in self._bridge_items:
                self.removeItem(item)
            self._bridge_items.clear()
            self._labels.clear()
            for item in self._selection_items:
                self.removeItem(item)
            self._selection_items.clear()
            settings = settings or ViewSettings(projection="Perspective", grid=False, show_global_axes=False)
            self._orthographic = settings.projection == "Orthographic"
            self.setBackgroundColor(background)
            self._node_ids = tuple(nodes)
            self._node_points = np.asarray(list(nodes.values()), dtype=float).reshape(-1, 3)[:, (0, 2, 1)]
            indices = {node: i for i, node in enumerate(nodes)}
            self._member_ids = tuple(member for member, _, _ in members)
            pairs = np.asarray([(indices[a], indices[b]) for _, a, b in members], dtype=int).reshape(-1, 2)
            self._member_points = self._node_points[pairs]
            self._show_members = members_visible
            self._show_node_markers = settings.show_nodes if display_nodes is None else display_nodes
            colors = np.asarray(member_colors, dtype=np.float32).reshape(-1, 3)
            opacity = 1 - settings.transparency / 100
            if len(pairs) and members_visible and opacity > 0:
                if settings.display_mode == "Rendered" and len(radii):
                    pullback = settings.percent_of_length / 100 if settings.end_pullback else 0
                    section_faces = section_faces or {}
                    schematic = ([index for index in range(len(pairs)) if index not in section_faces]
                                 if section_faces else slice(None))
                    points, quads, rgb, _ = render_geometry.build_tube_arrays(
                        self._member_points[schematic, 0], self._member_points[schematic, 1],
                        np.asarray(radii)[schematic], colors[schematic],
                        pullback=pullback,
                    )
                    quads = quads.reshape(-1, 5)[:, 1:]
                    faces = np.concatenate((quads[:, (0, 1, 2)], quads[:, (0, 2, 3)]))
                    rgba = np.column_stack((rgb / 255, np.full(len(rgb), opacity)))
                    if len(faces):
                        self._add_bridge_item(gl.GLMeshItem(
                            vertexes=points, faces=faces, vertexColors=rgba, shader="shaded",
                            smooth=True, glOptions="opaque" if opacity == 1 else "translucent",
                        ))
                    if section_faces:
                        section_points = np.concatenate(tuple(section_faces.values())).reshape(-1, 3)
                        section_quads = np.arange(len(section_points)).reshape(-1, 4)
                        triangles = np.concatenate((section_quads[:, (0, 1, 2)], section_quads[:, (0, 2, 3)]))
                        section_colors = np.concatenate([
                            np.tile((*colors[index], opacity), (faces.shape[0] * 4, 1))
                            for index, faces in section_faces.items()
                        ])
                        self._add_bridge_item(gl.GLMeshItem(
                            vertexes=section_points, faces=triangles, vertexColors=section_colors, shader="shaded",
                            smooth=False, glOptions="opaque" if opacity == 1 else "translucent",
                        ))
                else:
                    rgba = np.column_stack((colors, np.full(len(colors), opacity)))
                    self._add_bridge_item(self._line_item(
                        self._member_points, np.repeat(rgba, 2, axis=0), 1.5, opacity < 1,
                    ))
            self._show_members = members_visible and opacity > 0
            self._draw_reference(bounds, settings, unit_system)
            if context:
                self._add_bridge_item(self._line_item(
                    context, mpl_colors.to_rgba(CONTEXT_COLOR, 0.8), translucent=True))
            if context_faces:
                vertices = np.asarray(context_faces).reshape(-1, 3)
                quads = np.arange(len(vertices)).reshape(-1, 4)
                triangles = np.concatenate((quads[:, (0, 1, 2)], quads[:, (0, 2, 3)]))
                self._add_bridge_item(gl.GLMeshItem(
                    vertexes=vertices, faces=triangles, color=mpl_colors.to_rgba("#A79576"),
                    shader="shaded", smooth=False, glOptions="opaque",
                ))
            self._node_markers = None
            if self._show_node_markers and len(self._node_points):
                from OpenGL import GL
                markers = gl.GLScatterPlotItem(
                    pos=self._node_points, color=mpl_colors.to_rgba(DEFAULT_NODE_COLOR),
                    size=6, pxMode=True, glOptions={GL.GL_DEPTH_TEST: False, GL.GL_BLEND: False},
                )
                markers.setDepthValue(80)
                self._add_bridge_item(markers)
                self._node_markers = markers
            if settings.pin_symbols and supports:
                points, flat = render_geometry.build_support_arrays(
                    [self._node_points[indices[node]] for node in supports if node in indices],
                    _MODEL_CHARACTERISTIC_LENGTH * 0.18,
                )
                faces, offset = [], 0
                while offset < len(flat):
                    count = flat[offset]
                    a, b, c, *rest = flat[offset + 1:offset + 1 + count]
                    faces.append((a, b, c))
                    if rest:
                        faces.append((a, c, rest[0]))
                    offset += count + 1
                if faces:
                    self._add_bridge_item(gl.GLMeshItem(
                        vertexes=points, faces=np.asarray(faces), shader="shaded",
                        color=(0.57, 0.39, 0.25, 1), smooth=False, glOptions="opaque",
                    ))
            if len(deflected_segments):
                self._add_bridge_item(self._line_item(deflected_segments, (0.84, 0.65, 0.16, 1), 2.0))
            if len(arrows):
                batches = defaultdict(list)
                for start, end, color in arrows:
                    batches[tuple(mpl_colors.to_rgba(color))].append((start, end))
                for color, segments in batches.items():
                    pairs_array = np.asarray(segments)
                    tails, tips = pairs_array[:, 0], pairs_array[:, 1]
                    direction = tips - tails
                    length = np.linalg.norm(direction, axis=1)
                    keep = length > 1e-12
                    unit = direction[keep] / length[keep, None]
                    sides, _ = render_geometry._frames(unit)
                    stem = tips[keep] - direction[keep] * 0.23
                    wing = sides * length[keep, None] * 0.10
                    arrow_lines = np.concatenate((pairs_array, np.stack((tips[keep], stem + wing), axis=1),
                                                  np.stack((tips[keep], stem - wing), axis=1)))
                    highlighted = color == mpl_colors.to_rgba("#AC2C8C")
                    item = self._line_item(arrow_lines, color, 3.5 if highlighted else 2.0, color[3] < 1)
                    if highlighted:
                        from OpenGL import GL
                        item.setGLOptions({GL.GL_DEPTH_TEST: False, GL.GL_BLEND: False})
                        item.setDepthValue(90)
                    self._add_bridge_item(item)
            for points, color in extra_lines:
                self._add_bridge_item(self._line_item(points, mpl_colors.to_rgba(color), 2))
            if graphics:
                batches = defaultdict(list)
                for vertices, color, alpha in graphics["bands"]:
                    batches[(color, alpha)].extend((vertices[[0, 1, 2]], vertices[[0, 2, 3]]))
                for (color, alpha), triangles in batches.items():
                    points = np.asarray(triangles).reshape(-1, 3)
                    self._add_bridge_item(gl.GLMeshItem(
                        vertexes=points, faces=np.arange(len(points)).reshape(-1, 3),
                        color=mpl_colors.to_rgba(color, alpha), smooth=False, glOptions="translucent",
                    ))
                for points, color in graphics["lines"]:
                    self._add_bridge_item(self._line_item(points, mpl_colors.to_rgba(color), 3))
                labels = (*labels, *graphics["labels"])
            for color, segments in (force_diagram_segments or {}).items():
                if len(segments):
                    self._add_bridge_item(self._line_item(segments, mpl_colors.to_rgba(color), 2.0))
            if diagram_surfaces and diagram_opacity > 0:
                polygons, colors = diagram_surfaces
                polygons = np.asarray(polygons).reshape(-1, 4, 3)
                points = polygons[:, (0, 1, 2, 0, 2, 3)].reshape(-1, 3)
                rgba = np.repeat(mpl_colors.to_rgba_array(colors, diagram_opacity), 6, axis=0)
                self._add_bridge_item(gl.GLMeshItem(
                    vertexes=points, faces=np.arange(len(points)).reshape(-1, 3),
                    vertexColors=rgba, smooth=False, glOptions="translucent",
                ))
            self._labels.extend((point, label, "#3D3830") for point, label in labels)
            if show_node_numbers:
                self._labels.extend((point, f"N{node}", "#3D3830")
                                    for node, point in zip(self._node_ids, self._node_points, strict=True))
            self.set_selection(selected)
            should_fit = self._fit_bounds is None or project != self._project_key
            self._project_key = project
            self._fit_bounds = bounds
            if should_fit:
                self.fit_all(bounds)
                self._fit_on_show = not self.isVisible()
            self.update()

        def set_selection(self, entity):
            for item in self._selection_items:
                self.removeItem(item)
            self._selection_items.clear()
            self._selected_id = entity
            item = None
            color = mpl_colors.to_rgba(MOSS_GREEN)
            if entity in self._node_ids:
                item = gl.GLScatterPlotItem(pos=self._node_points[[self._node_ids.index(entity)]],
                                            color=mpl_colors.to_rgba(SELECTED_MEMBER_COLOR), size=11, pxMode=True)
            elif self._show_members and isinstance(entity, tuple):
                identifiers = set(entity)
                indices = [index for index, member in enumerate(self._member_ids) if member in identifiers]
                if indices:
                    item = self._line_item(self._member_points[indices], color, 4.0)
            elif self._show_members and entity in self._member_ids:
                item = self._line_item(self._member_points[self._member_ids.index(entity)],
                                       mpl_colors.to_rgba(SELECTED_MEMBER_COLOR), 4.0)
            if item is not None:
                from OpenGL import GL
                item.setGLOptions({GL.GL_DEPTH_TEST: False, GL.GL_BLEND: False})
                item.setDepthValue(100)
                self.addItem(item)
                self._selection_items.append(item)
            self.update()

        def fit_all(self, bounds):
            if not bounds:
                return
            limits = np.asarray(bounds)
            self._bounds_diagonal = max(float(np.linalg.norm(np.ptp(limits, axis=1))), 1.0)
            self.opts["center"] = QVector3D(*limits.mean(axis=1))
            self._marker_fit_distance = self._distance_for_bounds(bounds)
            self.setCameraPosition(distance=self._marker_fit_distance)

        def _distance_for_bounds(self, bounds):
            from itertools import product
            corners = np.asarray(list(product(*bounds))) - np.mean(bounds, axis=1)
            camera = self.viewMatrix()
            rotation = np.asarray(camera.data()).reshape(4, 4).T[:3, :3]
            horizontal, vertical, depth = (corners @ rotation.T).T
            slope = math.tan(math.radians(self.opts["fov"]) / 2)
            aspect = max(self.width(), 1) / max(self.height(), 1)
            needed = np.maximum(np.abs(horizontal) / aspect, np.abs(vertical)) / (0.92 * slope)
            if not self._orthographic:
                needed += depth
            return max(float(needed.max()), 1.0)

        def _project_points(self, points):
            """Project into top-left Qt logical pixels, independent of framebuffer DPI."""
            matrix = self.projectionMatrix() * self.viewMatrix()
            transform = np.asarray(matrix.data()).reshape(4, 4).T
            clip = points @ transform[:, :3].T + transform[:, 3]
            good = clip[:, 3] > 0
            ndc = clip[:, :3] / np.where(good, clip[:, 3], 1)[:, None]
            pixels = (ndc[:, :2] * (0.5, -0.5) + 0.5) * (self.width(), self.height())
            return pixels, ndc[:, 2], good & (np.abs(ndc[:, 2]) <= 1)

        def pick_entity(self, position):
            cursor = np.asarray((position.x(), position.y()))
            pixels, depth, valid = self._project_points(self._node_points)
            if self._show_node_markers:
                distances = np.linalg.norm(pixels - cursor, axis=1)
                candidates = np.flatnonzero(valid & (distances <= 6))
                if len(candidates):
                    near = candidates[distances[candidates] <= distances[candidates].min() + 1.5]
                    return self._node_ids[near[np.argmin(depth[near])]]
            if self._show_members and len(self._member_points):
                projected, depth, valid = self._project_points(self._member_points.reshape(-1, 3))
                a, b = projected.reshape(-1, 2, 2).transpose(1, 0, 2)
                ab = b - a
                denom = np.einsum("ij,ij->i", ab, ab)
                t = np.clip(np.einsum("ij,ij->i", cursor - a, ab) / np.maximum(denom, 1e-10), 0, 1)
                distance = np.linalg.norm(a + t[:, None] * ab - cursor, axis=1)
                candidates = np.flatnonzero(valid.reshape(-1, 2).all(axis=1) & (distance <= 6))
                if len(candidates):
                    near = candidates[distance[candidates] <= distance[candidates].min() + 1.5]
                    end_depth = depth.reshape(-1, 2)
                    depth_at_pick = end_depth[:, 0] + t * (end_depth[:, 1] - end_depth[:, 0])
                    return self._member_ids[near[np.argmin(depth_at_pick[near])]]
            return None

        def zoom(self, factor):
            if not math.isfinite(factor) or factor <= 0.0:
                raise ValueError("Zoom factor must be finite and greater than zero")
            distance = np.clip(self.opts["distance"] / factor, 0.02, self._bounds_diagonal * 80)
            self.setCameraPosition(distance=float(distance))

        def set_zoom_box_mode(self, enabled):
            self._zoom_box_mode = bool(enabled)
            self.setCursor(Qt.CursorShape.CrossCursor if enabled else Qt.CursorShape.ArrowCursor)

        def mousePressEvent(self, event):
            self._gesture_button = event.button()
            self._press_pos = self._last_mouse_pos = event.position().toPoint()
            self._dragged = False
            if self._zoom_box_mode and event.button() == Qt.MouseButton.LeftButton:
                self._zoom_box.setGeometry(QRect(self._press_pos, self._press_pos))
                self._zoom_box.show()
            event.accept()

        def mouseMoveEvent(self, event):
            if self._gesture_button is None:
                return
            current = event.position().toPoint()
            if not self._dragged and (current - self._press_pos).manhattanLength() < 4:
                return
            self._dragged = True
            if self._zoom_box.isVisible():
                self._zoom_box.setGeometry(QRect(self._press_pos, current).normalized())
            else:
                self._move_camera(current, event.modifiers())
            event.accept()

        def _move_camera(self, current, modifiers):
            delta = current - self._last_mouse_pos
            if not delta.isNull():
                if (self._gesture_button in (Qt.MouseButton.MiddleButton, Qt.MouseButton.RightButton)
                        or self.interaction_mode == "pan" or modifiers & Qt.KeyboardModifier.ShiftModifier):
                    self._pan_pixels(delta.x(), delta.y())
                else:
                    self.setCameraPosition(
                        azimuth=self.opts["azimuth"] - delta.x() * 0.4,
                        elevation=float(np.clip(self.opts["elevation"] + delta.y() * 0.4, -90, 90)),
                    )
            self._last_mouse_pos = current

        def mouseReleaseEvent(self, event):
            if event.button() != self._gesture_button:
                event.accept()
                return
            if self._zoom_box.isVisible():
                box = QRect(self._press_pos, event.position().toPoint()).normalized()
                self._zoom_box.hide()
                self.set_zoom_box_mode(False)
                if box.width() >= 5 and box.height() >= 5:
                    self._pan_pixels(self.width() / 2 - box.center().x(), self.height() / 2 - box.center().y())
                    self.zoom(min(self.width() / box.width(), self.height() / box.height()))
            else:
                current = event.position().toPoint()
                if self._dragged or (current - self._press_pos).manhattanLength() >= 4:
                    self._move_camera(current, event.modifiers())
                elif event.button() == Qt.MouseButton.LeftButton:
                    self.entity_selected.emit(self.pick_entity(event.position()))
            self._gesture_button = None
            event.accept()

        def mouseDoubleClickEvent(self, event):
            selected = (self.pick_entity(event.position())
                        if event.button() == Qt.MouseButton.LeftButton and not self._zoom_box_mode else None)
            self._gesture_button = None
            self._dragged = True
            if isinstance(selected, str) and self.receivers(self.member_activated):
                self.member_activated.emit(selected)
            else:
                self.fit_all(self._fit_bounds)
            event.accept()

        def wheelEvent(self, event):
            delta = event.angleDelta().y() or event.pixelDelta().y()
            if delta:
                self.zoom(1.15 ** (max(-240, min(240, delta)) / 120))
            event.accept()

        def event(self, event):
            if event.type() in (QEvent.Type.UngrabMouse, QEvent.Type.WindowDeactivate, QEvent.Type.FocusOut, QEvent.Type.Hide):
                self._gesture_button = None
                box = getattr(self, "_zoom_box", None)
                if box is not None:
                    box.hide()
            return super().event(event)

        def _pan_pixels(self, dx, dy):
            rotation = np.asarray(self.viewMatrix().data()).reshape(4, 4).T
            distance = float(self.opts["distance"])
            scale = 2 * distance * math.tan(math.radians(self.opts["fov"]) / 2) / max(self.height(), 1)
            shift = (-dx * rotation[0, :3] + dy * rotation[1, :3]) * scale
            self.opts["center"] += QVector3D(*shift)
            self.update()

class SolverApp(QMainWindow):
    """Qt main window for the STRUX workflow."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(f"{NAME}[*]")
        self.setWindowIcon(application_icon())
        self.resize(1420, 900)
        self.setMinimumSize(760, 600)
        self._is_fullscreen = False
        self._viewer_mode = "rotate"
        self._space_pan_active = False
        self._menu_actions: dict[str, QAction] = {}
        self._mode_button_groups: list[QButtonGroup] = []
        self._controls_dialog = None
        self._shortcuts: list[QShortcut] = []

        (
            self.model,
            self.diaphragm,
            self.validation,
            _results,
            _combinations,
        ) = run_rev3_workflow(run_analysis=False)

        self._selected_idx = 0
        settings = project_settings(DATA_DIR)
        self._load_configuration = {key: settings[key] for key in CONFIG_KEYS if key in settings}
        self._saved_load_configuration = self._load_configuration
        self._rebuild_load_entries()
        self._display_load_configuration = self._load_configuration
        self.load_colors: dict[str, str] = {}
        self._load_categories = tuple(
            dict.fromkeys(case.category for case in self.model.load_cases)
        )
        self._selected_idx = 0
        self._has_explicit_load_selection = False
        self._active_kind = "Load Case"
        self._visible_entries: list[int] = []
        self._load_viewer_expanded = False
        self._load_splitter_sizes = [300, 1100]
        self._load_zoom_factor = 1.0
        self._load_zoom = 1.0
        self._load_base_limits = None
        self._load_pan = np.zeros(3, dtype=float)
        self._load_box_aspect = None
        self._load_fit_zoom = 0.9
        self._load_view_angles = (22, -50)
        self._last_load_selection_key = None
        self._results_dirty = True
        self._model_dirty = True
        self._member_force_envelope_cache = {}
        self._member_force_diagram_cache = {}
        self._model_hit_positions = np.empty((0, 2), dtype=float)
        self._model_hit_items = []
        self._last_model_hover_time = 0.0
        self._model_label_layout = []
        self._model_zoom_factor = 1.0
        self._model_zoom = 1.0
        self._model_pan = np.zeros(3, dtype=float)
        self._model_overview_enabled = False
        self._model_overview_structure_drawn = False
        self._model_overview_crop_artist = None
        self._model_geometry_signature = None
        self.model_view_settings = self._load_model_view_settings()
        self._model_presentation = "Structural"
        stored = QSettings("Forth Bridge Project", "Cube Solver Rev 3")
        architectural_mode = stored.value("model_view/architectural_display_mode", "Rendered")
        self._architectural_display_mode = architectural_mode if architectural_mode in ("Wireframe", "Rendered") else "Rendered"
        self._show_visual_context = {"Structural": False, "Architectural": True}
        self.results_view_settings = self._load_results_view_settings()
        self._selected = None
        self.analysis_results = None
        self.results_by_case = {}
        self.combination_analysis = []
        self._current_member_forces = None
        self._current_member_diagrams = None
        self._display_force_diagram_segments = {}
        self._current_reactions = None
        self._current_displacements = None
        self._current_result_label = None
        self._analyzed_params = None
        self._analyzed_load_configuration = None
        self._benchmark_rows = []
        self.unit_system = METRIC

        self._build_window()
        self._saved_load_params = self._current_load_params()
        self._display_load_params = self._saved_load_params
        self._skip_project_close_prompt = False
        database_menu = self.menuBar().addMenu("Model Data")
        database_menu.addAction("New Project...", self._new_project)
        database_menu.addAction("Edit Project Tables...", self._edit_project)
        database_menu.addAction("Reference Libraries...", self._show_reference_libraries)
        database_menu.addAction("Save Project", self._save_project)
        database_menu.addAction("Save Project As...", self._save_project_as)
        database_menu.addAction("Validate Project", self._validate_project)
        database_menu.addAction("Open Database Folder...", self._open_database_folder)
        database_menu.addAction("Reopen Current Database", lambda: self._start_database(DATA_DIR))
        database_menu.addAction("Assign Selected Member...", self._assign_selected_member)
        if DATABASE_WARNINGS:
            self.statusBar().showMessage(" | ".join(DATABASE_WARNINGS))
        from structural_workspace import install_workspace
        install_workspace(self)
        self._bind_shortcuts()
        QApplication.instance().installEventFilter(self)
        self.show()

    def _open_database_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Open legacy model database", str(project_location(DATA_DIR)))
        if folder:
            self._start_database(Path(folder))

    def _open_project_file(self) -> None:
        filename, _ = QFileDialog.getOpenFileName(
            self, "Open STRUX Project", str(project_location(DATA_DIR).parent), PROJECT_FILTER
        )
        if filename:
            self._start_database(Path(filename))

    def _populate_recent_projects(self, menu):
        menu.clear()
        recent = recent_project_settings().value("strux/recentFiles", [], type=list)
        for item in recent:
            path = Path(item)
            if path.suffix.lower() == PROJECT_SUFFIX and path.is_file():
                action = menu.addAction(QIcon(str(WINDOW_ICON)), path.name)
                action.setToolTip(item)
                action.triggered.connect(lambda checked=False, path=path: self._start_database(path))
        if not menu.actions():
            menu.addAction("No recent STRUX projects").setEnabled(False)

    def _show_welcome(self):
        dialog = QDialog(self)
        dialog.setWindowTitle(NAME)
        layout = QVBoxLayout(dialog)
        logo = QLabel()
        logo.setAccessibleName(f"{NAME} — {SUBTITLE}")
        logo.setPixmap(QPixmap(str(STACKED_LOGO)).scaledToWidth(360, Qt.TransformationMode.SmoothTransformation))
        layout.addWidget(logo, alignment=Qt.AlignmentFlag.AlignHCenter)
        commands = (("New Project", self._new_project), ("Open Project", self._open_project_file))
        for index, (label, _) in enumerate(commands, start=1):
            button = QPushButton(label)
            button.clicked.connect(lambda checked=False, index=index: dialog.done(index))
            layout.addWidget(button)
        choice = dialog.exec()
        if choice:
            commands[choice - 1][1]()

    def _save_active_project(self) -> bool:
        if DATA_DIR == Path(__file__).resolve().parent / "model_data":
            return self._save_project_as()
        return self._save_project()

    def _show_reference_libraries(self) -> None:
        from reference_library import ReferenceLibraryDialog

        try:
            ReferenceLibraryDialog(self).exec()
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Reference libraries", str(error))

    def _quantity(self, value, unit, precision=".6g"):
        system = getattr(self, "unit_system", METRIC)
        return f"{display_value(value, unit, system):{precision}} {display_unit(unit, system)}"

    def _set_unit_system(self, system):
        if system not in (METRIC, ENGLISH) or system == getattr(self, "unit_system", METRIC):
            return
        previous = getattr(self, "unit_system", METRIC)
        params = self._current_load_params()
        self.unit_system = system
        for key, spin, unit in self._dimensional_load_inputs():
            low = base_value(spin.minimum(), unit, previous)
            high = base_value(spin.maximum(), unit, previous)
            step = base_value(spin.singleStep(), unit, previous)
            blocked = spin.blockSignals(True)
            try:
                spin.setDecimals(8 if system == ENGLISH else 2)
                spin.setRange(display_value(round(low, 2), unit, system),
                              display_value(round(high, 2), unit, system))
                spin.setSingleStep(display_value(round(step, 2), unit, system))
                spin.setSuffix(f" {display_unit(unit, system)}")
                spin.setValue(display_value(params[key], unit, system))
            finally:
                spin.blockSignals(blocked)
        sheet = getattr(self, "_result_sheet", None)
        if sheet is not None:
            sheet.reload()
        editor = getattr(self, "_live_project_editor", None)
        if editor is not None:
            editor.refresh()
        self._refresh_validation_table()
        self._populate_benchmark_table()
        for table in (self.reaction_table, self.member_force_table, self.selected_member_table):
            table.setHorizontalHeaderLabels([display_header(header, system) for header in table.si_headers])
        if self.analysis_results is not None:
            self._refresh_results_view()
        self.redraw()
        if self._selected is not None:
            self._show_detail(self._selected)
        if self.tabs.currentWidget() == self.tab_model:
            self._draw_model()
        else:
            self._model_dirty = True
        self._refresh_workspace_status()

    def _new_project(self) -> None:
        name, accepted = QInputDialog.getText(self, "New STRUX Project", "Project Name", text="Untitled")
        if accepted and name.strip() and self._confirm_project_close():
            self._show_project_editor(ProjectWorkspace.new(name))

    def _edit_project(self, *, table=None) -> None:
        self._stop_model_line_drawing()
        try:
            workspace = ProjectWorkspace.open(DATA_DIR)
            if self._project_loads_dirty():
                workspace.set_load_parameters(self._current_load_params())
                workspace.set_load_configuration(self._load_configuration)
            self._show_project_editor(workspace, table=table)
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Project editor", str(error))

    def _show_project_editor(self, workspace, *, table=None) -> None:
        from project_editor_dialog import ProjectEditor

        shapes = {"Draw Line": "Line", "Draw Rectangle": "Rectangle", "Draw Triangle": "Triangle"}
        destination = "Members" if table in shapes else "Nodes" if table == "Draw Node" else table
        existing = getattr(self, "_live_project_editor", None)
        if existing is not None:
            if destination is not None:
                existing.table_choice.setCurrentText(destination)
            existing.show()
            existing.raise_()
            existing.activateWindow()
            if table == "Draw Node":
                existing.draw_node()
            elif table in shapes:
                existing.draw_frame(shapes[table])
            return
        editor = ProjectEditor(workspace, self)
        if destination is not None:
            editor.table_choice.setCurrentText(destination)
        editor.select_entity(self._selected)
        if table is not None and workspace.path == DATA_DIR:
            self._live_project_editor = editor
            from detail_dialogs import attach_member_menu
            def saved_member(index):
                if editor.kind != "members.csv" or editor.workspace.dirty:
                    return None
                row = editor.table_proxy.mapToSource(index).row()
                return "M"+editor.workspace.rows[editor.kind][row]["member_id"]
            attach_member_menu(editor.table, self, saved_member)
            editor.entity_selected.connect(
                lambda entity: self._select_structural_entity(entity) if editor.workspace.path == DATA_DIR else None
            )
            editor.finished.connect(lambda _: self._finish_live_editor(editor))
            editor.show()
            area = editor.screen().availableGeometry()
            editor.resize(min(editor.width(), area.width()), min(editor.height(), area.height()))
            editor.raise_()
            editor.activateWindow()
            if table == "Draw Node":
                editor.draw_node()
            elif table in shapes:
                editor.draw_frame(shapes[table])
            return
        editor.exec()
        if editor.workspace.path == DATA_DIR:
            editor.entity_selected.connect(self._select_structural_entity)
            editor.publish_entity()
        self._finish_project_editor(editor)

    def _finish_live_editor(self, editor):
        self._stop_model_line_drawing()
        self._live_project_editor = None
        if not getattr(self, "_close_in_progress", False):
            self._finish_project_editor(editor)
        editor.deleteLater()

    def _finish_project_editor(self, editor):
        if editor.launch_path:
            if self._start_database(editor.launch_path, allow_draft_editor=False, check_unsaved=False):
                return
        if editor.workspace.path == DATA_DIR:
            try:
                require_current_database()
            except DatabaseError:
                if editor.launch_path or not self._start_database(
                        DATA_DIR, allow_draft_editor=False, check_unsaved=False):
                    self._invalidate_result_display()
                    self._update_stale_state()

    def _save_project(self) -> bool:
        if self._defer_project_command_to_editor():
            return False
        try:
            import bridge_core as core
            require_current_database()
            workspace = ProjectWorkspace.open(DATA_DIR)
            workspace.set_load_parameters(self._current_load_params())
            workspace.set_load_configuration(self._load_configuration)
            self._set_project_equilibrium(workspace)
            if workspace.dirty or project_location(DATA_DIR) != DATA_DIR:
                workspace.save()
            core.DATABASE_FINGERPRINT = core.fingerprint(DATA_DIR)
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Could not save project", str(error))
            return False
        self._saved_load_params = self._current_load_params()
        self._saved_load_configuration = self._load_configuration
        self.setWindowModified(False)
        self.statusBar().showMessage(f"Saved project {project_location(DATA_DIR)}")
        return True

    def _save_project_as(self) -> bool:
        if self._defer_project_command_to_editor():
            return False
        from project_editor_dialog import choose_new_location
        try:
            require_current_database()
            target = choose_new_location(self, project_location(DATA_DIR).parent, project_settings(DATA_DIR)["name"])
            if target is None:
                return False
            workspace = ProjectWorkspace.open(DATA_DIR)
            workspace.set_load_parameters(self._current_load_params())
            workspace.set_load_configuration(self._load_configuration)
            self._set_project_equilibrium(workspace)
            workspace.save(target)
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Could not save project copy", str(error))
            return False
        return self._start_database(target, check_unsaved=False)

    def _set_project_equilibrium(self, workspace):
        if self._analysis_state() == "current":
            checks = [result.equilibrium for result in self.analysis_results]
            checks.extend(self.model.combination_equilibrium.values())
            workspace.equilibrium_check = {
                "status": next((status for status in ("fail", "warning")
                                if any(item.status == status for item in checks)), "pass"),
                "maxForceResidual_kN": max(item.force_norm for item in checks),
                "maxMomentResidual_kNm": max(item.moment_norm for item in checks),
            }

    def _validate_project(self) -> None:
        try:
            _, warnings, blockers = ProjectWorkspace.open(DATA_DIR).validate()
            if not blockers:
                self._preflight_project(DATA_DIR)
            message = "\n".join(["Records validated.",
                *(f"Analysis blocked: {item}" for item in blockers),
                *(f"Warning: {item}" for item in warnings)])
            QMessageBox.information(self, "Project validation", message)
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Project validation", str(error))

    def _project_loads_dirty(self) -> bool:
        return (self._current_load_params() != self._saved_load_params
                or self._load_configuration != self._saved_load_configuration)

    def _defer_project_command_to_editor(self):
        editor = getattr(self, "_live_project_editor", None)
        if editor is None:
            return False
        self.statusBar().showMessage("Close the structural editor before saving or switching the active project.")
        editor.raise_()
        return True

    def _confirm_project_close(self) -> bool:
        if self._defer_project_command_to_editor():
            return False
        if not self._project_loads_dirty():
            return True
        result = QMessageBox.question(self, "Unsaved project", "Save the modified load configuration?",
            QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard |
            QMessageBox.StandardButton.Cancel, QMessageBox.StandardButton.Cancel)
        return result == QMessageBox.StandardButton.Discard or (
            result == QMessageBox.StandardButton.Save and self._save_project())

    def closeEvent(self, event) -> None:
        if getattr(self, "_analysis_in_progress", False):
            self._close_after_analysis = True
            self.statusBar().showMessage("Closing after the current analysis finishes.")
            event.ignore()
            return
        if getattr(self, "_close_in_progress", False):
            event.ignore()
            return
        self._close_in_progress = True
        try:
            self._close_project_window(event)
        finally:
            self._close_in_progress = False

    def _close_project_window(self, event):
        editor = getattr(self, "_live_project_editor", None)
        if editor is not None and not editor.close():
            event.ignore()
            return
        if self._skip_project_close_prompt or self._confirm_project_close():
            popup = getattr(self, "_model_popup", None)
            if popup is not None:
                popup.close()
            render = getattr(self, "_architectural_render", None)
            if render is not None:
                render.close()
            member_report = getattr(self, "_member_report", None)
            if member_report is not None:
                member_report.close()
                member_report.reload_guard.stop()
            save_workspace = getattr(self, "_save_structural_layout", None)
            if save_workspace is not None:
                save_workspace()
            super().closeEvent(event)
        else:
            event.ignore()

    @staticmethod
    def _preflight_project(directory: Path) -> None:
        # Candidate import and load applicability are checked in another process.
        try:
            result = subprocess.run([sys.executable, "-B", "-c",
                "import bridge_core as c; c.run_rev3_workflow(run_analysis=False)"],
                cwd=Path(__file__).resolve().parent,
                env={**os.environ, "FORTH_BRIDGE_MODEL_DATA": str(directory),
                     "PYTHONIOENCODING": "utf-8"},
                capture_output=True, encoding="utf-8", timeout=45,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except subprocess.TimeoutExpired as error:
            raise DatabaseError("Project validation timed out") from error
        if result.returncode:
            description = result.stderr.strip().splitlines()
            raise DatabaseError(description[-1] if description else "Project could not initialize")

    def _assign_selected_member(self) -> None:
        member_id = self._selected
        if not isinstance(member_id, str):
            QMessageBox.information(self, "Member assignment", "Select a member in the Model tab first.")
            return
        section_ids = sorted(SECTIONS)
        section, accepted = QInputDialog.getItem(
            self, "Member assignment", f"{member_id} section", section_ids,
            section_ids.index(member_section_id(member_id)), False,
        )
        if not accepted:
            return
        material_ids = sorted(MATERIALS)
        material, accepted = QInputDialog.getItem(
            self, "Member assignment", f"{member_id} material", material_ids,
            material_ids.index(member_material_id(member_id)), False,
        )
        if not accepted or (section, material) == (member_section_id(member_id), member_material_id(member_id)):
            return
        if not self._confirm_project_close():
            return
        try:
            require_current_database()
            if project_location(DATA_DIR) != DATA_DIR:
                workspace = ProjectWorkspace.open(DATA_DIR)
                index = next(i for i, row in enumerate(workspace.rows["members.csv"])
                             if f"M{int(row['member_id'])}" == member_id)
                workspace.assign([index], section_id=section, material_id=material)
                workspace.save()
            else:
                save_member_assignment(DATA_DIR, member_id, section, material)
        except (DatabaseError, OSError) as error:
            QMessageBox.warning(self, "Could not save member assignment", str(error))
            return
        self._update_stale_state()
        self._start_database(DATA_DIR, check_unsaved=False)

    def _start_database(self, directory: Path, *, allow_draft_editor=True,
                        check_unsaved=True) -> bool:
        if self._defer_project_command_to_editor():
            return False
        directory = database_directory(directory)
        try:
            candidate = ProjectWorkspace.open(directory)
            _, _, blockers = candidate.validate()
            if blockers:
                if allow_draft_editor:
                    if not check_unsaved or self._confirm_project_close():
                        remember_project(project_location(candidate.path))
                        self._show_project_editor(candidate)
                else:
                    QMessageBox.warning(self, "Analysis unavailable", "\n".join(blockers))
                return False
            self._preflight_project(candidate.path)
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Invalid model database", str(error))
            return False
        if check_unsaved and not self._confirm_project_close():
            return False
        location = project_location(candidate.path)
        started, _pid = QProcess.startDetached(
            sys.executable, ["-B", str(Path(__file__).resolve()), "--model-data", str(location)]
        )
        if not started:
            QMessageBox.warning(self, "Model database", f"Could not open {directory}")
            return False
        remember_project(location)
        self._skip_project_close_prompt = True
        self.close()
        return True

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
        central = QFrame(self)
        central.setObjectName("CentralWorkspace")
        outer = QVBoxLayout(central)
        outer.setContentsMargins(6, 1, 6, 6)
        outer.setSpacing(7)

        self.tabs = QTabWidget()
        self.tabs.setObjectName("WorkspaceTabs")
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
        self._update_stale_state()

    def _bind_shortcuts(self) -> None:
        shortcuts = (
            ("F1", self._show_controls_dialog),
            ("Ctrl+N", self._workspace_actions["New Project"].trigger),
            ("Ctrl+O", self._workspace_actions["Open Project"].trigger),
            ("Ctrl+F", self._workspace_actions["Find Entity"].trigger),
            ("Ctrl+S", self._workspace_actions["Save Project"].trigger),
            ("Ctrl+Shift+S", self._workspace_actions["Save As"].trigger),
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
                lambda _checked=False, fn=callback: fn()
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
        view = getattr(self, "_renderer_widgets", {}).get("OpenGL")
        if view is not None:
            view.interaction_mode = mode
        if getattr(self, "_load_gl_view", None) is not None:
            self._load_gl_view.interaction_mode = mode
        for key, active in (("Rotate mode", mode == "rotate"), ("Pan mode", mode == "pan")):
            action = self._menu_actions.get(key)
            if action is not None and action.isCheckable():
                action.setChecked(active)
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
        if (
            event_type == QEvent.Type.Resize
            and watched is getattr(self, "load_scroll", None)
        ):
            QTimer.singleShot(0, self._on_load_canvas_resize)
            return False
        if (
            event_type == QEvent.Type.Resize
            and watched is getattr(self, "model_view_stack", None)
        ):
            QTimer.singleShot(0, self._on_model_canvas_resize)
            return False
        if (event_type == QEvent.Type.ShortcutOverride and event.key() == Qt.Key.Key_Escape
                and isinstance(watched, QWidget) and isinstance(watched.window(), QDialog)):
            event.accept()
            return True
        if event_type == QEvent.Type.ShortcutOverride and self._typing_in_progress():
            pressed = QKeySequence(event.keyCombination())
            if any(pressed == key for key in (
                *(action.shortcut() for action in self._menu_actions.values()),
                *(shortcut.key() for shortcut in self._shortcuts),
            )):
                event.accept()
                return True
        if event_type not in (QEvent.Type.KeyPress, QEvent.Type.KeyRelease):
            return super().eventFilter(watched, event)
        if (
            event.key() == Qt.Key.Key_Space
            and event_type == QEvent.Type.KeyRelease
            and not event.isAutoRepeat()
        ):
            self._set_temporary_pan(False)
        if self._typing_in_progress():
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
                apply_spreadsheet_font(table)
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
                ("Ctrl+N / Ctrl+O", "New project / Open project"),
                ("Ctrl+F", "Find an entity in Model Explorer"),
                ("Esc in a modal dialog", "Close or cancel when supported"),
                ("C", "Center on bridge"),
                ("1 / 2 / 3 / 4", "3D / Elevation / Plan / End"),
                ("Arrow keys", "Pan view when viewer has focus"),
                ("Shift+Arrow", "Pan view in larger steps"),
                ("Left / Right", "Previous / next load when list has focus"),
                ("G", "Toggle grid"),
                ("I", "Toggle node/member IDs"),
                ("A", "Toggle load arrows"),
                ("B", "Toggle load bands"),
                ("D", "Toggle deflected shape"),
                ("Q / W", "Rotate / Pan mode"),
                ("E", "Expand / restore load viewer"),
                ("R", "Run analysis"),
                ("F", "Toggle force coloring"),
                ("Ctrl+S / Ctrl+Shift+S", "Save project / Save project as"),
                ("Ctrl+Alt+P / Ctrl+Alt+Shift+P", "Save load PNG / Save all load PNGs"),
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
            view = "loads"
            viewport = self.load_scroll.viewport()
            step_width = viewport.width()
            step_height = viewport.height()
        elif self.tabs.currentWidget() is self.tab_model:
            view = "model"
            if self._active_renderer == "Matplotlib":
                viewport = self.model_scroll.viewport()
                step_width = viewport.width()
                step_height = viewport.height()
            else:
                canvas = self.model_canvas
                step_width = canvas.width()
                step_height = canvas.height()
        else:
            return
        self._pan_view_pixels(
            view,
            horizontal * step_width * 0.035,
            vertical * step_height * 0.035,
        )

    def _typing_in_progress(self) -> bool:
        focus = QApplication.focusWidget()
        while focus is not None and focus is not self:
            if isinstance(focus, (QLineEdit, QTextEdit, QAbstractSpinBox, QComboBox, QAbstractItemView)):
                return True
            focus = focus.parentWidget()
        return False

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
        self.model_view_settings.grid = _checked
        self.redraw()
        if hasattr(self, "model_axes"):
            self._draw_model()

    def _on_show_ids_changed(self, _checked: bool) -> None:
        self.model_view_settings.show_node_numbers = _checked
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

    def _available_renderers(self) -> list[str]:
        return ["Matplotlib", "OpenGL"] if GLBridgeView is not None else ["Matplotlib"]

    def _set_model_renderer(self, renderer: str) -> None:
        if renderer not in self._available_renderers():
            if renderer == "OpenGL":
                self.statusBar().showMessage("OpenGL dependencies unavailable. Using Matplotlib.")
            renderer = "Matplotlib"
        previous = self._active_renderer
        if previous != renderer:
            self._stop_model_line_drawing()
        transfer = previous != renderer and self._model_base_limits is not None
        cameras = []
        if transfer:
            for which, pane in (("loads", self.tab_loads), ("model", self.tab_model)):
                # Preserve the inactive target viewport's own established camera.
                # The active viewport contributes the current handoff.
                target_view = self._load_gl_view if which == "loads" else self._renderer_widgets.get("OpenGL")
                if self.tabs.currentWidget() is pane or (
                        renderer == "OpenGL" and target_view is None):
                    cameras.append((which, self._renderer_camera(which, previous)))
        try:
            if renderer == "OpenGL":
                if "OpenGL" not in self._renderer_widgets:
                    self._renderer_widgets["OpenGL"] = self._create_gl_view(self.model_view_stack)
                if self._load_gl_view is None:
                    self._load_gl_view = self._create_gl_view(self.load_view_stack)
        except Exception as exc:
            self._fall_back_to_matplotlib(renderer, exc)
            return
        self._active_renderer = renderer
        self.model_view_settings.renderer = renderer
        self.model_view_stack.setCurrentWidget(self._renderer_widgets[renderer])
        self.load_view_stack.setCurrentWidget(
            self._load_gl_view if renderer == "OpenGL" else self.load_scroll
        )
        if cameras:
            for which, camera in cameras:
                QTimer.singleShot(0, lambda pane=which, state=camera:
                                  self._restore_renderer_camera(pane, renderer, state))
        if hasattr(self, "_refresh_workspace_status"):
            self._refresh_workspace_status()

    def _renderer_camera(self, which, renderer):
        loads = which == "loads"
        area = self.load_scroll if loads else self.model_scroll
        limits = self._load_base_limits if loads else self._model_base_limits
        if renderer == "OpenGL":
            widget = self._load_gl_view if loads else self._renderer_widgets.get("OpenGL")
            if widget is None or widget._fit_bounds is None:
                return None
            midpoint = np.mean(limits, axis=1)
            center = widget.opts["center"]
            delta = np.array((center.x(), center.y(), center.z())) - midpoint
            rotation = np.asarray(widget.viewMatrix().data()).reshape(4, 4).T
            scale = (2 * widget.opts["distance"] * math.tan(math.radians(widget.opts["fov"]) / 2)
                     / max(widget.height(), 1))
            pan = ((rotation[0, :3] @ delta) / (scale * max(widget.width(), 1)),
                   -(rotation[1, :3] @ delta) / (scale * max(widget.height(), 1)))
            return (widget.opts["elevation"], widget.opts["azimuth"],
                    widget._distance_for_bounds(limits) / widget.opts["distance"], pan)

        axes = self.fig.axes[0] if loads else self.model_axes
        zoom = self._load_zoom_factor if loads else self._model_zoom_factor
        viewport = area.viewport()
        xbar, ybar = area.horizontalScrollBar(), area.verticalScrollBar()
        x = xbar.value() - xbar.maximum() / 2
        y = ybar.value() - ybar.maximum() / 2
        return (axes.elev, axes.azim, zoom,
                (x / max(viewport.width(), 1), y / max(viewport.height(), 1)))

    def _restore_renderer_camera(self, which, renderer, state):
        if state is None or renderer != self._active_renderer:
            return
        elevation, azimuth, zoom, (pan_x, pan_y) = state
        loads = which == "loads"
        if renderer == "OpenGL":
            widget = self._load_gl_view if loads else self._renderer_widgets["OpenGL"]
            limits = self._load_base_limits if loads else self._model_base_limits
            if not widget.isVisible():
                widget._camera_on_show = lambda: self._restore_renderer_camera(which, renderer, state)
                return
            widget.setCameraPosition(elevation=elevation, azimuth=azimuth)
            widget.fit_all(limits)
            widget.zoom(zoom)
            widget._pan_pixels(-pan_x * widget.width(), -pan_y * widget.height())
            return

        area = self.load_scroll if loads else self.model_scroll
        axes = self.fig.axes[0] if loads else self.model_axes
        axes.view_init(elev=elevation, azim=azimuth)
        if loads:
            self._load_view_angles = (elevation, azimuth)
            self._load_zoom_factor = 1
            self._update_load_fit_zoom()
            self._apply_load_zoom(zoom)
        else:
            self._model_zoom_factor = 1
            self._update_model_fit_zoom()
            self._apply_model_zoom(zoom)

        def restore_scroll():
            if self._active_renderer != renderer:
                return
            for bar, fraction, dimension in (
                (area.horizontalScrollBar(), pan_x, area.viewport().width()),
                (area.verticalScrollBar(), pan_y, area.viewport().height()),
            ):
                bar.setValue(round(bar.maximum() / 2 + fraction * dimension))
        canvas = area.widget()
        def after_draw(event):
            canvas.mpl_disconnect(callback)
            _defer_viewport_callback(area, restore_scroll)
        callback = canvas.mpl_connect("draw_event", after_draw)
        restore_scroll()
        canvas.draw_idle()

    def _create_gl_view(self, stack):
        widget = GLBridgeView(stack)
        widget.interaction_mode = self._viewer_mode
        widget._overview_enabled = stack is self.model_view_stack and self._model_overview_enabled
        widget.failed.connect(lambda reason: self._fall_back_to_matplotlib(
            "OpenGL", RuntimeError(reason)))
        widget.entity_selected.connect(self._select_structural_entity)
        if stack is self.model_view_stack:
            widget.member_activated.connect(self._open_picked_member)
        stack.addWidget(widget)
        return widget

    def _model_member_colors(self, settings=None, *, architectural=None):
        settings = settings or self._presentation_settings()
        if architectural is None:
            architectural = self._model_presentation == "Architectural"
        colors = []
        section_colors = {key: plt.cm.tab20(i % 20) for i, key in enumerate(sorted(SECTIONS))}
        force_data = self._current_member_forces or {}
        max_axial = max(
            (abs(values[0]) for values in force_data.values()),
            default=0.0,
        )
        threshold = max(1e-6, max_axial * 0.02)
        neutral = np.asarray(mpl_colors.to_rgb("#999999"))
        for member, node_i, node_j in MEMBERS:
            mode = settings.color_coding
            if mode == "None" and architectural:
                color = "#8C3E32"
            elif mode == "None" and settings.display_mode == "Wireframe" and self._active_renderer == "Matplotlib":
                color = GROUP_COLORS[member_type(member, node_i, node_j)]
            elif mode == "By Member Type":
                color = GROUP_COLORS[member_type(member, node_i, node_j)]
            elif mode == "By Material":
                color = _MATERIAL_COLORS[member_material_id(member)]
            elif mode == "By Section":
                color = section_colors[member_section_id(member)]
            elif mode == "By Axial Force" and member in force_data:
                color = self._axial_force_color(
                    force_data[member][0], max_axial, threshold, neutral
                )
            else:
                color = "#84939D" if settings.display_mode == "Rendered" else "#252D33"
            colors.append(mpl_colors.to_rgb(color))
        return colors

    def _gl_member_radii(self, settings=None):
        settings = settings or self._presentation_settings()
        if settings.display_mode != "Rendered":
            return ()
        # The database has analytical areas but no physical section dimensions.
        # Enlarge only the schematic mesh radius for legibility at bridge scale.
        return [max(0.6, 5 * render_geometry.radius_from_area(SECTIONS[member_section_id(member)]["A"]))
                for member, _, _ in MEMBERS]

    def _update_alternative_renderer(self, bounds, arrows, section_faces=None) -> None:
        if self._active_renderer != "OpenGL":
            return
        settings = self._presentation_settings()
        try:
            self._renderer_widgets["OpenGL"].set_model(
                nodes=NODES, members=MEMBERS, member_colors=self._model_member_colors(),
                members_visible=settings.members_visible,
                deflected_segments=getattr(self, "_display_deflected_segments", ()),
                arrows=(*arrows, *self._model_load_graphics["arrows"]), graphics=self._model_load_graphics,
                show_node_numbers=settings.show_node_numbers and self.show_model_ids_check.isChecked(),
                labels=getattr(self, "_model_text_labels", ()),
                bounds=bounds, background=settings.background_color,
                force_diagram_segments=self._display_force_diagram_segments,
                settings=settings, selected=self._quantity_selection_ids() or self._selected, supports=SUPPORTS,
                radii=self._architectural_member_radii() if self._model_presentation == "Architectural"
                else self._gl_member_radii(), project=DATA_DIR,
                section_faces=section_faces,
                unit_system=getattr(self, "unit_system", METRIC),
                context=[(_pt(start), _pt(end)) for start, end in VISUAL_CONTEXT]
                if self._show_visual_context[self._model_presentation] else (),
                context_faces=self._architectural_context_faces(),
                diagram_surfaces=getattr(self, "_display_force_diagram_surfaces", ()),
                diagram_opacity=1 - self.results_view_settings.transparency / 100,
                extra_lines=self._display_reaction_moments,
            )
        except Exception as exc:
            self._fall_back_to_matplotlib("OpenGL", exc)

    def _architectural_context_faces(self):
        if self._model_presentation != "Architectural" or not self._show_visual_context["Architectural"]:
            return ()
        return render_geometry.architectural_context_faces(
            tuple((tuple(_pt(start)), tuple(_pt(end))) for start, end in VISUAL_CONTEXT)
        )

    def _architectural_member_radii(self):
        if self._presentation_settings().display_mode != "Rendered":
            return ()
        return [render_geometry.architectural_radius(SECTIONS[member_section_id(member)]["A"])
                for member, _, _ in MEMBERS]

    def _fall_back_to_matplotlib(self, renderer: str, exc: Exception) -> None:
        """Restore the existing canvas and release a failed optional view."""
        failed = self._renderer_widgets.get(renderer)
        self._set_model_renderer("Matplotlib")
        self._renderer_widgets.pop(renderer, None)
        if self._load_gl_view is not None:
            self.load_view_stack.removeWidget(self._load_gl_view)
            self._load_gl_view.deleteLater()
            self._load_gl_view = None
        if failed is not None:
            self.model_view_stack.removeWidget(failed)
            failed.deleteLater()
        self.statusBar().showMessage(f"{renderer} unavailable ({exc}). Using Matplotlib.")

    def _load_model_view_settings(self) -> ViewSettings:
        stored = QSettings("Forth Bridge Project", "Cube Solver Rev 3")
        values = asdict(ViewSettings())
        enum_values = {
            "projection": ("Orthographic", "Perspective"),
            "labeling": (
                "None",
                "Member ID",
                "Section",
                "Material",
                "Axial Force",
                "Length",
            ),
            "label_location": ("Centered", "End i", "End j"),
            "display_mode": ("Wireframe", "Rendered"),
            "color_coding": (
                "None",
                "By Member Type",
                "By Material",
                "By Section",
                "By Axial Force",
            ),
            "renderer": ("Matplotlib", "OpenGL"),
        }
        for key, default in values.items():
            value = stored.value(f"model_view/{key}", default)
            if isinstance(default, bool):
                if isinstance(value, bool):
                    values[key] = value
                else:
                    values[key] = str(value).strip().lower() in {"1", "true", "yes"}
            elif isinstance(default, int):
                try:
                    values[key] = max(0, min(100, int(value))) if key == "transparency" else int(value)
                except (TypeError, ValueError):
                    values[key] = default
            elif isinstance(default, float):
                try:
                    values[key] = float(value)
                except (TypeError, ValueError):
                    values[key] = default
            elif key == "load_selection":
                valid_selections = {_FOLLOW_LOAD_TAB_SELECTION}
                valid_selections.update(
                    f"{kind}:{entry.id}" for kind, entry in self.entries
                )
                if str(value) in valid_selections:
                    values[key] = str(value)
            elif key == "background_color":
                color = QColor(str(value))
                values[key] = color.name() if color.isValid() else default
            elif key == "renderer" and not stored.contains("model_view/renderer"):
                if GLBridgeView is not None and QApplication.platformName() not in {"offscreen", "minimal"}:
                    values[key] = "OpenGL"
            elif value in enum_values.get(key, ()):
                values[key] = value
        return ViewSettings(**values)

    def _save_model_view_defaults(self, values: ViewSettings) -> None:
        stored = QSettings("Forth Bridge Project", "Cube Solver Rev 3")
        for key, value in asdict(values).items():
            stored.setValue(f"model_view/{key}", value)
        stored.sync()

    def _load_results_view_settings(self) -> ResultsViewSettings:
        stored = QSettings("Forth Bridge Project", "Cube Solver Rev 3")
        defaults = asdict(ResultsViewSettings())
        values = {}
        diagrams = (
            "None",
            "Axial",
            "Shear Local Y",
            "Shear Local Z",
            "Moment Local Y",
            "Moment Local Z",
            "Torsion Local X",
        )
        diagram = stored.value("results_view/diagram", defaults["diagram"])
        values["diagram"] = diagram if diagram in diagrams else defaults["diagram"]
        reaction = stored.value("results_view/reaction_component", defaults["reaction_component"])
        parts = _reaction_components(reaction)
        values["reaction_component"] = (
            reaction if reaction in ("All", "") else ",".join(parts) if parts else "All"
        )
        show_magnitudes = stored.value(
            "results_view/show_magnitudes", defaults["show_magnitudes"]
        )
        values["show_magnitudes"] = (
            show_magnitudes
            if isinstance(show_magnitudes, bool)
            else str(show_magnitudes).strip().lower() in {"1", "true", "yes"}
        )
        try:
            values["decimal_places"] = max(
                0,
                min(5, int(stored.value("results_view/decimal_places",
                                        defaults["decimal_places"]))),
            )
        except (TypeError, ValueError):
            values["decimal_places"] = defaults["decimal_places"]
        try:
            scale = float(
                stored.value("results_view/diagram_scale",
                             defaults["diagram_scale"])
            )
            values["diagram_scale"] = (
                min(5.0, max(0.1, scale))
                if math.isfinite(scale)
                else defaults["diagram_scale"]
            )
        except (TypeError, ValueError):
            values["diagram_scale"] = defaults["diagram_scale"]
        try:
            values["transparency"] = max(
                0,
                min(90, int(stored.value("results_view/transparency",
                                         defaults["transparency"]))),
            )
        except (TypeError, ValueError):
            values["transparency"] = defaults["transparency"]
        return ResultsViewSettings(**values)

    def _save_results_view_defaults(self, values: ResultsViewSettings) -> None:
        stored = QSettings("Forth Bridge Project", "Cube Solver Rev 3")
        for key, value in asdict(values).items():
            stored.setValue(f"results_view/{key}", value)
        stored.sync()

    def _apply_results_view_settings(self, values: ResultsViewSettings) -> None:
        self.results_view_settings = ResultsViewSettings(**asdict(values))
        if hasattr(self, "_sync_workspace_display"):
            self._sync_workspace_display()
        if hasattr(self, "model_axes"):
            self._draw_model()

    def _open_results_view_settings(self) -> None:
        if getattr(self, "_results_view_dialog", None) is not None:
            self._results_view_dialog.raise_()
            self._results_view_dialog.activateWindow()
            return
        dialog = ResultsViewSettingsDialog(
            self.results_view_settings,
            on_preview=self._apply_results_view_settings,
            on_apply=self._apply_results_view_settings,
            on_default=self._save_results_view_defaults,
            parent=self,
        )
        self._results_view_dialog = dialog
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.finished.connect(
            lambda _result: setattr(self, "_results_view_dialog", None)
        )
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()

    def _apply_model_view_settings(self, values: ViewSettings) -> None:
        self.model_view_settings = ViewSettings(**asdict(values))
        if hasattr(self, "_sync_workspace_display"):
            self._sync_workspace_display()
        for action, checked in (
            (self.grid_check, values.grid),
            (self.show_model_ids_check, values.show_node_numbers),
        ):
            action.blockSignals(True)
            action.setChecked(checked)
            action.blockSignals(False)
        if hasattr(self, "model_axes"):
            self._set_model_renderer(values.renderer)
            self.redraw()
            self._draw_model()

    def _open_model_view_settings(self) -> None:
        if getattr(self, "_model_view_dialog", None) is not None:
            self._model_view_dialog.raise_()
            self._model_view_dialog.activateWindow()
            return
        architectural = self._model_presentation == "Architectural"

        def shared_settings(values):
            return replace(values, display_mode=self.model_view_settings.display_mode) if architectural else values

        def apply(values):
            if architectural:
                self._architectural_display_mode = values.display_mode
            self._apply_model_view_settings(shared_settings(values))

        def save_default(values):
            if architectural:
                stored = QSettings("Forth Bridge Project", "Cube Solver Rev 3")
                stored.setValue("model_view/architectural_display_mode", values.display_mode)
            self._save_model_view_defaults(shared_settings(values))

        dialog = ModelViewSettingsDialog(
            self._presentation_settings(),
            self._available_renderers(),
            self._load_categories,
            on_preview=apply,
            on_apply=apply,
            on_default=save_default,
            on_load_color=self._choose_load_color_for_category,
            parent=self,
            load_entries=self.entries,
        )
        self._model_view_dialog = dialog
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.finished.connect(lambda _result: setattr(self, "_model_view_dialog", None))
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()

    def _set_current_view_preset(self, preset: str) -> None:
        if self.tabs.currentWidget() is self.tab_loads:
            self._set_load_view_preset(preset)
        elif self.tabs.currentWidget() is self.tab_model:
            self._set_model_view_preset(preset)

    def _center_view(self, view: str) -> None:
        if self.__dict__.get("_active_renderer") == "OpenGL":
            widget = self._load_gl_view if view == "loads" else self._renderer_widgets["OpenGL"]
            if widget._fit_bounds is not None:
                widget.opts["center"] = QVector3D(*np.mean(widget._fit_bounds, axis=1))
                widget.update()
            return
        if view == "loads":
            self._load_pan[:] = 0.0
            viewport = self.load_scroll.viewport().size()
            hbar = self.load_scroll.horizontalScrollBar()
            vbar = self.load_scroll.verticalScrollBar()
            canvas = self.canvas
            QTimer.singleShot(
                0,
                lambda: (
                    hbar.setValue(
                        max(0, (canvas.width() - viewport.width()) // 2)
                    ),
                    vbar.setValue(
                        max(0, (canvas.height() - viewport.height()) // 2)
                    ),
                ),
            )
            self.canvas.draw_idle()
        elif view == "model":
            self._model_pan[:] = 0.0
            if self._active_renderer == "Matplotlib":
                viewport = self.model_scroll.viewport().size()
                hbar = self.model_scroll.horizontalScrollBar()
                vbar = self.model_scroll.verticalScrollBar()
                canvas = self.model_canvas
                QTimer.singleShot(
                    0,
                    lambda: (
                        hbar.setValue(
                            max(0, (canvas.width() - viewport.width()) // 2)
                        ),
                        vbar.setValue(
                            max(0, (canvas.height() - viewport.height()) // 2)
                        ),
                    ),
                )
                self.model_canvas.draw_idle()
            else:
                self._apply_model_zoom()
        else:
            raise ValueError(f"Unknown viewer: {view}")

    def _fit_view(self, view: str) -> None:
        if view == "loads":
            if self.__dict__.get("_active_renderer") == "OpenGL":
                self._load_gl_view.fit_all(self._load_base_limits)
                return
            self._load_zoom_factor = self._load_zoom = 1.0
            self._load_pan[:] = 0.0
            self._update_load_fit_zoom()
            self._apply_load_zoom()
        elif view == "model":
            self._model_zoom_factor = self._model_zoom = 1.0
            self._model_pan[:] = 0.0
            if self._model_base_limits is None:
                self._draw_model()
            if self._active_renderer == "Matplotlib":
                self._update_model_fit_zoom()
                self._apply_model_zoom()
            else:
                self._fit_model_renderer()
        else:
            raise ValueError(f"Unknown viewer: {view}")

    def _on_model_canvas_resize(self) -> None:
        if not hasattr(self, "model_axes") or self._model_base_limits is None:
            return
        if self._active_renderer == "Matplotlib":
            self._update_model_fit_zoom()
            self._apply_model_zoom()

    def _on_load_canvas_resize(self) -> None:
        if not hasattr(self, "canvas") or self._load_base_limits is None:
            return
        self._update_load_fit_zoom()
        self._apply_load_zoom()

    def _fit_model_renderer(self) -> None:
        self._renderer_widgets["OpenGL"].fit_all(self._model_base_limits)

    def _model_overview_ignore_input(self, position) -> bool:
        if not hasattr(self, "model_overview_axes"):
            return False
        if not self.model_overview_axes.get_visible():
            return False
        ratio = self.model_canvas.device_pixel_ratio
        x = position.x() * ratio
        y = (self.model_canvas.height() - position.y()) * ratio
        return self.model_overview_axes.get_window_extent().contains(x, y)

    def _set_model_overview_enabled(self, enabled: bool) -> None:
        self._model_overview_enabled = bool(enabled)
        gl_view = self._renderer_widgets.get("OpenGL")
        if gl_view is not None:
            gl_view._overview_enabled = self._model_overview_enabled
            gl_view._label_overlay.update()
        self._update_model_overview()
        self.model_canvas.draw_idle()

    def _update_model_overview(self) -> None:
        if (
            not hasattr(self, "model_overview_axes")
            or self._model_base_limits is None
        ):
            return
        overview = self.model_overview_axes
        overview.set_visible(self._model_overview_enabled)
        if not self._model_overview_enabled:
            return

        overview.set_position([0.77, 0.72, 0.21, 0.25])
        overview.set_facecolor("#FBF8F2")
        overview.patch.set_facecolor("#FBF8F2")
        overview.patch.set_alpha(0.94)
        if not self._model_overview_structure_drawn:
            overview.clear()
            overview.set_position([0.77, 0.72, 0.21, 0.25])
            overview.set_proj_type("ortho")
            overview.view_init(elev=22, azim=-50)
            overview.mouse_init(rotate_btn=[], pan_btn=[], zoom_btn=[])
            overview.set_axis_off()
            overview.set_facecolor("#FBF8F2")
            overview.patch.set_facecolor("#FBF8F2")
            overview.patch.set_alpha(0.94)
            overview_segments = [
                (_pt(NODES[node_i]), _pt(NODES[node_j]))
                for _member, node_i, node_j in MEMBERS
            ]
            overview.add_collection3d(
                Line3DCollection(
                    overview_segments,
                    colors="#111111",
                    linewidths=0.55,
                    alpha=0.9,
                    zorder=2,
                )
            )
            node_points = np.asarray([_pt(point) for point in NODES.values()])
            overview.scatter(
                node_points[:, 0],
                node_points[:, 1],
                node_points[:, 2],
                s=2.0,
                color=MOSS_GREEN,
                depthshade=False,
                zorder=3,
            )
            overview_bounds = _model_display_bounds(margin=0.06)
            spans = np.asarray(
                [high - low for low, high in overview_bounds],
                dtype=float,
            )
            for setter, (low, high) in zip(
                (overview.set_xlim, overview.set_ylim, overview.set_zlim),
                overview_bounds,
            ):
                setter(low, high)
            overview.set_box_aspect(spans)
            overview.text2D(
                0.03,
                0.94,
                "FULL BRIDGE",
                transform=overview.transAxes,
                fontsize=7,
                color=C_TXT,
            )
            self._model_overview_structure_drawn = True
        if self._model_overview_crop_artist is not None:
            self._model_overview_crop_artist.remove()
            self._model_overview_crop_artist = None

        if (
            self._model_zoom_factor > 1.08
            or np.linalg.norm(self._model_pan) > 1e-8
        ):
            limits = np.asarray(self._model_base_limits, dtype=float)
            centers = limits.mean(axis=1) + self._model_pan
            half_spans = (
                limits[:, 1] - limits[:, 0]
            ) / (2.0 * self._model_zoom_factor)
            low = centers - half_spans
            high = centers + half_spans
            corners = np.asarray(
                [
                    (low[0], low[1], low[2]),
                    (high[0], low[1], low[2]),
                    (high[0], high[1], low[2]),
                    (low[0], high[1], low[2]),
                    (low[0], low[1], high[2]),
                    (high[0], low[1], high[2]),
                    (high[0], high[1], high[2]),
                    (low[0], high[1], high[2]),
                ],
                dtype=float,
            )
            edge_indices = (
                (0, 1), (1, 2), (2, 3), (3, 0),
                (4, 5), (5, 6), (6, 7), (7, 4),
                (0, 4), (1, 5), (2, 6), (3, 7),
            )
            self._model_overview_crop_artist = Line3DCollection(
                [(corners[i], corners[j]) for i, j in edge_indices],
                colors="#E27A31",
                linewidths=1.2,
                zorder=5,
            )
            overview.add_collection3d(self._model_overview_crop_artist)

    def _rotate_view(self, view: str, dx: float, dy: float) -> None:
        if self.__dict__.get("_active_renderer") == "OpenGL":
            viewport = self._load_gl_view if view == "loads" else self._renderer_widgets["OpenGL"]
            viewport.setCameraPosition(azimuth=viewport.opts["azimuth"] - dx * 0.4,
                                       elevation=float(np.clip(viewport.opts["elevation"] + dy * 0.4, -90, 90)))
            return
        if view == "loads":
            if not self.fig.axes:
                return
            axes = self.fig.axes[0]
            self._load_view_angles = (axes.elev + dy * 0.4, axes.azim - dx * 0.4)
            axes.view_init(elev=self._load_view_angles[0], azim=self._load_view_angles[1])
            self._update_load_fit_zoom()
            self._apply_load_zoom()
        elif view == "model":
            self.model_axes.view_init(
                elev=self.model_axes.elev + dy * 0.4,
                azim=self.model_axes.azim - dx * 0.4,
            )
            if self._active_renderer == "Matplotlib":
                self._update_model_fit_zoom()
                self.model_axes.set_box_aspect(
                    self._model_box_aspect,
                    zoom=self._model_fit_zoom,
                )
                self.model_canvas.draw_idle()
            else:
                self._update_model_overview()
                self.model_canvas.draw_idle()
        else:
            raise ValueError(f"Unknown viewer: {view}")

    def _shortcut_force_color(self) -> None:
        if self._typing_in_progress() or self.analysis_results is None:
            return
        self.color_by_force_check.setChecked(
            not self.color_by_force_check.isChecked()
        )

    def _insert_model_shape(self) -> None:
        shape, accepted = QInputDialog.getItem(
            self, "Insert Shape", "Shape", ("Rectangle", "Triangle"), editable=False,
        )
        if accepted:
            self._edit_project(table=f"Draw {shape}")

    def _toggle_model_line_drawing(self) -> None:
        if self._stop_model_line_drawing(review=True):
            return
        from model_line_drawing import ModelLineDrawing

        action = self._workspace_actions["Draw Line on Model"]
        popup = getattr(self, "_model_popup", None)
        if popup is not None:
            popup.close()
        self._edit_project(table="Members")
        editor = getattr(self, "_live_project_editor", None)
        if editor is None:
            action.setChecked(False)
            return
        editor.hide()
        self.tabs.setCurrentWidget(self.tab_model)
        viewport = (self.model_canvas if self._active_renderer == "Matplotlib" else
                    self._renderer_widgets[self._active_renderer])
        self._model_line_drawing = ModelLineDrawing(self, editor, viewport)
        action.setChecked(True)
        self.activateWindow()

    def _stop_model_line_drawing(self, *, review=False) -> bool:
        tool = getattr(self, "_model_line_drawing", None)
        if tool is None:
            return False
        self._model_line_drawing = None
        self._workspace_actions["Draw Line on Model"].setChecked(False)
        tool.stop()
        self.statusBar().clearMessage()
        if review:
            tool.editor.show()
            tool.editor.raise_()
            tool.editor.activateWindow()
        return True

    def _open_architectural_render(self) -> None:
        from architectural_render import draw_architecture_3d
        from engineering_icons import engineering_icon

        existing = getattr(self, "_architectural_render", None)
        if existing is not None:
            existing.showNormal()
            existing.raise_()
            existing.activateWindow()
            return

        figure = Figure(figsize=(9, 5), facecolor=C_BG)
        try:
            axes = figure.add_axes((0, 0, 1, 1), projection="3d")
            reset, fit = draw_architecture_3d(axes)
        except ValueError as error:
            QMessageBox.information(self, "Architectural Render", str(error))
            return
        dialog = QDialog(self)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint)
        dialog.setWindowTitle("Architectural Render · STRUX")
        dialog.setSizeGripEnabled(True)
        layout = QVBoxLayout(dialog)
        class RenderCanvas(FigureCanvasQTAgg):
            def inaxes(self, xy):
                return axes if self.figure.bbox.contains(*xy) else None

        canvas = RenderCanvas(figure)
        canvas.setAccessibleName("Orbitable shaded bridge")
        auto_fit = True
        original_spans = tuple(abs(hi - lo) for lo, hi in (axes.get_xlim(), axes.get_ylim(), axes.get_zlim()))

        def fit_all():
            nonlocal auto_fit
            auto_fit = True
            fit()
            canvas.draw_idle()

        def reset_camera():
            reset()
            fit_all()

        def zoom(steps):
            nonlocal auto_fit
            auto_fit = False
            factor = 1.15 ** -max(-4, min(steps, 4))
            controls = ((axes.get_xlim, axes.set_xlim), (axes.get_ylim, axes.set_ylim),
                        (axes.get_zlim, axes.set_zlim))
            for (getter, setter), original in zip(controls, original_spans, strict=True):
                lo, hi = getter()
                center = (lo + hi) / 2
                half = min(original * 2, max(original * .01, (hi - lo) * factor / 2))
                setter(center - half, center + half)
            canvas.draw_idle()

        toolbar = QHBoxLayout()
        modes = QButtonGroup(dialog)
        modes.setExclusive(True)

        def control(label, icon, handler, *, checkable=False):
            button = QToolButton(dialog)
            button.setText(label)
            button.setAccessibleName(label)
            button.setIcon(engineering_icon(icon))
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
            button.setCheckable(checkable)
            button.clicked.connect(lambda checked=False: handler())
            toolbar.addWidget(button)
            return button

        def set_mode(pan):
            axes.mouse_init(rotate_btn=[] if pan else [1], pan_btn=[1, 2] if pan else [2], zoom_btn=[])

        orbit = control("Rotate", "rotate", lambda: set_mode(False), checkable=True)
        pan = control("Pan", "pan", lambda: set_mode(True), checkable=True)
        modes.addButton(orbit)
        modes.addButton(pan)
        orbit.setChecked(True)
        set_mode(False)
        control("Zoom In", "zoom-in", lambda: zoom(1))
        control("Zoom Out", "zoom-out", lambda: zoom(-1))
        control("Fit All", "fit", fit_all)
        control("Reset Camera", "projection", reset_camera)
        toolbar.addStretch(1)

        def release(event):
            nonlocal auto_fit
            if event.button == 2 or (event.button == 1 and pan.isChecked()):
                auto_fit = False
            elif event.button == 1 and auto_fit:
                fit_all()

        canvas.mpl_connect("button_release_event", release)
        canvas.mpl_connect("resize_event", lambda event: fit_all() if auto_fit else None)
        canvas.mpl_connect("scroll_event", lambda event: zoom(event.step) if event.inaxes is axes and event.step else None)
        layout.addLayout(toolbar)
        layout.addWidget(canvas, 1)
        note = QLabel("Drag to rotate or pan · Scroll to zoom · Fit All shows the entire bridge. "
                      "Member thickness and waterfront are illustrative.")
        note.setWordWrap(True)
        layout.addWidget(note)
        self._architectural_render = dialog
        dialog.finished.connect(lambda _: setattr(self, "_architectural_render", None))
        area = self.screen().availableGeometry()
        dialog.resize(min(1120, area.width()), min(690, area.height() - 45))
        dialog.show()

    def _pop_out_model(self) -> None:
        self._stop_model_line_drawing()
        popup = getattr(self, "_model_popup", None)
        if popup is not None:
            popup.showNormal()
            popup.raise_()
            popup.activateWindow()
            return
        view = self.model_view_stack
        splitter = view.parentWidget()
        index = splitter.indexOf(view)
        sizes = splitter.sizes()
        placeholder = QLabel("The model is open in a separate window.")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        placeholder.setWordWrap(True)
        splitter.replaceWidget(index, placeholder)

        popup = QDialog(self)
        popup.setWindowTitle("STRUX Model View")
        popup.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint)
        popup.setSizeGripEnabled(True)
        popup.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        layout = QVBoxLayout(popup)
        layout.addWidget(view, 1)
        controls = QHBoxLayout()
        fit = QPushButton("Fit Model", popup)
        fit.clicked.connect(lambda: self._fit_view("model"))
        controls.addWidget(fit)
        controls.addStretch()
        dock = QPushButton("Return Model to Workspace", popup)
        dock.clicked.connect(popup.accept)
        controls.addWidget(dock)
        layout.addLayout(controls)

        def restore(_result):
            view.setParent(None)
            splitter.replaceWidget(index, view)
            splitter.setSizes(sizes)
            placeholder.deleteLater()
            self._model_popup = None

        popup.finished.connect(restore)
        self._model_popup = popup
        area = self.screen().availableGeometry()
        popup.resize(min(720, area.width()), min(550, area.height()))
        popup.move(max(area.left(), area.right() - popup.width() - 15),
                   min(area.top() + 50, area.top() + area.height() - popup.height()))
        popup.show()
        if not self._model_first_shown:
            self._model_first_shown = True
            QTimer.singleShot(0, lambda: self._fit_view("model"))
        if self._model_dirty:
            self._draw_model()
            self._model_dirty = False

    def _toggle_fullscreen(self) -> None:
        self._is_fullscreen = not self._is_fullscreen
        self.showFullScreen() if self._is_fullscreen else self.showMaximized()

    def _exit_fullscreen(self) -> None:
        if self._stop_model_line_drawing(review=True):
            return
        if self._is_fullscreen:
            self._is_fullscreen = False
            self.showMaximized()

    def _build_loads_tab(self) -> None:
        layout = QHBoxLayout(self.tab_loads)
        layout.setContentsMargins(8, 8, 8, 8)
        split = QSplitter(Qt.Orientation.Horizontal, self.tab_loads)
        self.load_splitter = split
        layout.addWidget(split)

        # The whole sidebar scrolls, so no section can be squeezed or clipped
        # when the window is short (the parameter card made it taller).
        side = QScrollArea(split)
        side.setWidgetResizable(True)
        side.setFrameShape(QFrame.Shape.NoFrame)
        side.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.load_sidebar = side
        side.setMinimumWidth(270)
        side_content = QWidget()
        side.setWidget(side_content)
        side_layout = QVBoxLayout(side_content)
        side_layout.setContentsMargins(0, 0, 8, 0)  # keeps content clear of the scrollbar
        side_layout.setSpacing(6)

        param_card, param_layout = self._card("EDITABLE LOAD PARAMETERS", side_content)
        param_layout.itemAt(0).widget().hide()  # replaced by a clickable heading
        self._param_expanded = True
        self.param_toggle = QPushButton("▾  EDITABLE LOAD PARAMETERS")
        self.param_toggle.setFlat(True)
        self.param_toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        self.param_toggle.setToolTip("Click to collapse or expand the load parameters")
        self.param_toggle.setStyleSheet(
            "QPushButton { background: transparent; border: none; text-align: left; "
            "padding: 0; font-size: 11pt; font-weight: bold; }"
            "QPushButton:hover, QPushButton:pressed "
            "{ background: transparent; color: #46553A; }"
        )
        self.param_toggle.clicked.connect(self._toggle_parameter_card)
        param_layout.insertWidget(0, self.param_toggle)
        self.param_body = QWidget()
        param_body_layout = QVBoxLayout(self.param_body)
        param_body_layout.setContentsMargins(0, 0, 0, 0)
        param_body_layout.setSpacing(6)
        param_layout.addWidget(self.param_body)
        param_form = QFormLayout()
        param_form.setSpacing(4)
        initial_parameters = {**_PARAM_DEFAULTS, **project_settings(DATA_DIR)["load_parameters"]}
        self.param_deck_dead = self._param_spin(
            0.0, 50.0, initial_parameters["deck_dead_kNm"], 0.5, " kN/m"
        )
        self.param_live = self._param_spin(
            0.0, 50.0, initial_parameters["railway_live_kNm"], 0.5, " kN/m"
        )
        self.param_point = self._param_spin(
            0.0, 500.0, initial_parameters["point_total_kN"], 1.0, " kN"
        )
        self.param_cf_wind = self._param_spin(
            0.1, 5.0, initial_parameters["cf_wind"], 0.1
        )
        self.param_cs = self._param_spin(
            0.01, 1.0, initial_parameters["cs"], 0.01
        )
        self.param_sw_factor = self._param_spin(
            -2.0, 0.0, initial_parameters["self_weight_factor"], 0.1
        )
        self.param_temperature = self._param_spin(
            -1000.0, 1000.0, initial_parameters["temperature_change_C"], 1.0, " \u00b0C"
        )
        for label, spin in (
            ("Deck dead:", self.param_deck_dead),
            ("Railway live:", self.param_live),
            ("Point total:", self.param_point),
            ("CF_WIND:", self.param_cf_wind),
            ("Cs:", self.param_cs),
            ("Self-weight factor:", self.param_sw_factor),
            ("Temperature change:", self.param_temperature),
        ):
            param_form.addRow(label, spin)
            spin.valueChanged.connect(self._on_parameter_changed)
        param_body_layout.addLayout(param_form)
        reset_row = QHBoxLayout()
        self.reset_params_button = QPushButton("Reset to defaults")
        self.reset_params_button.setFixedHeight(26)
        self.reset_params_button.setStyleSheet("padding: 2px 8px; font-size: 8pt;")
        self.reset_params_button.clicked.connect(self._reset_parameters)
        reset_row.addWidget(self.reset_params_button)
        reset_row.addStretch(1)
        param_body_layout.addLayout(reset_row)
        param_note = QLabel(
            "Changing a value marks results STALE; press Run Analysis [R]. "
            "NSCP factors are illustrative / not verified."
        )
        param_note.setWordWrap(True)
        param_note.setStyleSheet("font-size: 8pt;")
        param_body_layout.addWidget(param_note)
        side_layout.addWidget(param_card)
        edit_loads = QPushButton("Edit manual loads and combinations")
        edit_loads.clicked.connect(self._edit_load_configuration)
        side_layout.addWidget(edit_loads)

        category_row = QGridLayout()
        category_row.setHorizontalSpacing(5)
        category_row.setVerticalSpacing(4)
        self._load_groups = (
            ("Cases", "Load Case"),
            ("LRFD", "LRFD"),
            ("ASD", "ASD"),
            ("Temp", "Temperature"),
            ("User", "User"),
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
        self.load_button_container.setSizePolicy(
            QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed
        )
        self.load_button_container.setFixedHeight(load_button_grid_height(9))

        detail_card, detail_layout = self._card("LOAD VIEW", side_content)
        self.load_detail_card = detail_card
        self.copy_detail_button = QPushButton("Copy Detail")
        self.copy_detail_button.clicked.connect(self._copy_load_detail)
        detail_layout.addWidget(self.copy_detail_button)
        inspect_load_button = QPushButton("Inspect applied loads")
        inspect_load_button.clicked.connect(self._inspect_applied_loads)
        detail_layout.addWidget(inspect_load_button)
        self.load_detail = QTextEdit()
        self.load_detail.setReadOnly(True)
        self.load_detail.setMinimumHeight(170)
        self.load_detail.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)
        self.load_detail.setFontFamily("Consolas")
        self.load_detail.setFontPointSize(9)
        detail_layout.addWidget(self.load_detail, 1)
        detail_card.setMinimumHeight(290)
        side_layout.addWidget(self.load_button_container)
        side_layout.addWidget(detail_card, 1)

        right = QWidget(split)
        right.setMinimumWidth(320)
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(5, 0, 0, 0)
        control_row = QWidget(right)
        controls = QHBoxLayout(control_row)
        controls.setContentsMargins(0, 0, 0, 0)
        controls.setSpacing(4)
        tool_style = (
            f"QToolButton {{ background: palette(button); color: palette(button-text); "
            f"border: 1px solid {C_EDGE}; border-radius: 4px; "
            "padding: 3px 8px; }"
            f"QToolButton:hover, QToolButton:checked {{ background: {MOSS_GREEN}; color: black; "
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
        self.load_zoom_box_action = self._menu_action(
            "Zoom Box", "Z", None, checkable=True
        )
        self.load_zoom_box_action.toggled.connect(self._set_load_zoom_box_mode)
        view_menu.addAction(self.load_zoom_box_action)
        for name, key, mode in (
            ("Rotate mode", "Q", "rotate"),
            ("Pan mode", "W", "pan"),
        ):
            view_menu.addAction(self._menu_action(
                name, key, lambda target=mode: self._set_viewer_mode(target)
            ))
        self.model_view_settings_action = self._menu_action(
            "Model View Settings",
            "Ctrl+M",
            self._open_model_view_settings,
        )
        view_menu.addAction(self.model_view_settings_action)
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
        self.load_nodes_check = self._menu_action(
            "Show Nodes", "N", None, checkable=True
        )
        display_menu.addAction(self.load_nodes_check)
        self.load_nodes_check.setCheckable(True)
        self.load_nodes_check.setChecked(False)
        self.load_nodes_check.toggled.connect(self.redraw)
        self.show_load_arrows_check = self._menu_action(
            "Show Load Arrows", "A", None, checkable=True
        )
        display_menu.addAction(self.show_load_arrows_check)
        self.show_load_arrows_check.setCheckable(True)
        self.show_load_arrows_check.setChecked(False)
        self.show_load_arrows_check.toggled.connect(self.redraw)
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
        self.show_load_bands_check.toggled.connect(
            lambda: self._draw_model() if self.tabs.currentWidget() is self.tab_model else
            setattr(self, "_model_dirty", True)
        )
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
        self.save_png_action = self._menu_action("Save PNG", "Ctrl+Alt+P", self.save_png)
        export_menu.addAction(self.save_png_action)
        self.save_all_pngs_action = self._menu_action(
            "Save All PNGs", "Ctrl+Alt+Shift+P", self.save_all_pngs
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
        control_scroll = QScrollArea(right)
        control_scroll.setWidget(control_row)
        control_scroll.setWidgetResizable(True)
        control_scroll.setFrameShape(QFrame.Shape.NoFrame)
        control_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        control_row.setMinimumWidth(controls.sizeHint().width())
        control_scroll.setFixedHeight(control_row.sizeHint().height()
                                      + control_scroll.horizontalScrollBar().sizeHint().height())
        right_layout.addWidget(control_scroll)

        info = QVBoxLayout()
        info.setSpacing(4)
        self._compact_load_notes = self.screen().availableGeometry().height() < 650
        self.load_view_title, self.load_view_description, self.load_view_legend = (QLabel(right) for _ in range(3))
        heading_row = QHBoxLayout()
        heading_row.setSpacing(8)
        info.addLayout(heading_row)
        for label, style in zip(
            (self.load_view_title, self.load_view_description, self.load_view_legend),
            ("font-size: 14pt; font-weight: bold;", "font-size: 9pt;", "font-size: 8pt;"),
        ):
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setWordWrap(not self._compact_load_notes)
            label.setMinimumWidth(0)
            label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Minimum)
            label.setStyleSheet(style)
            if label is self.load_view_title:
                heading_row.addWidget(label, 1)
            else:
                info.addWidget(label)
        self.load_view_details = QToolButton(right)
        self.load_view_details.setText("Case details")
        self.load_view_details.setVisible(self._compact_load_notes)
        self.load_view_details.clicked.connect(
            lambda: QMessageBox.information(self, "Load view", self.load_view_details.toolTip()))
        self.load_view_details.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        heading_row.addWidget(self.load_view_details)
        if self._compact_load_notes:
            self.load_view_description.hide()
        right_layout.addLayout(info)
        self.fig = draw_load_case(self.model, self.model.load_cases[0], embedded=True)
        self.canvas = ViewerCanvas(
            self.fig,
            on_zoom=lambda factor: self._apply_zoom(factor, "loads"),
            on_pan=lambda dx, dy: self._pan_view_pixels("loads", dx, dy),
            on_rotate=lambda dx, dy: self._rotate_view("loads", dx, dy),
            mode_getter=lambda: self._viewer_mode,
            on_reset=lambda: self._fit_view("loads"),
            on_box_zoom=self._zoom_load_to_box,
            parent=right,
        )
        self.canvas.set_zoom_box_mode(self.load_zoom_box_action.isChecked())
        self.fig.axes[0].mouse_init(rotate_btn=[], pan_btn=[], zoom_btn=[])
        self._load_base_limits = self._axes_limits(self.fig.axes[0])
        self._load_box_aspect = self.fig.axes[0].get_box_aspect()
        self.load_scroll = QScrollArea(right)
        self.load_scroll.setWidgetResizable(False)
        self.load_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.load_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.load_scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.load_scroll.setWidget(self.canvas)
        self.load_scroll.installEventFilter(self)
        self.toolbar = NavigationToolbar2QT(self.canvas, right)
        self.toolbar.setVisible(False)
        right_layout.addWidget(self.toolbar)
        self._load_gl_view = None
        self.load_view_stack = QStackedWidget(right)
        self.load_view_stack.addWidget(self.load_scroll)
        right_layout.addWidget(self.load_view_stack, 1)
        self.load_view_hint = QLabel(
            "Drag: rotate  |  Shift+drag: pan  |  Wheel / touchpad scroll: zoom  |  "
            "Double-click: fit all  |  F1: all controls",
            right,
        )
        self.load_view_hint.setStyleSheet("font-size: 8pt;")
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
        if self.screen().availableGeometry().width() < 1000:
            self._toggle_load_viewer_expanded()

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
        previous_selection_key = ("case", case.id) if case is not None else ("combination", combo.id)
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
            self.load_button_container.setFixedHeight(load_button_grid_height(0))
            self._has_explicit_load_selection = False
            self._set_load_arrows_visible(False)
            self.load_detail.clear()
            self.redraw()
            return

        if previous in self._visible_entries:
            self._selected_idx = previous
        else:
            self._selected_idx = self._visible_entries[0]
            self._has_explicit_load_selection = False
            self._set_load_arrows_visible(False)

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
            button.setChecked(
                self._has_explicit_load_selection
                and index == self._selected_idx
            )
            self._load_selection_buttons[index] = button
            self.load_button_layout.addWidget(button, position // 2, position % 2)
        self.load_button_container.setFixedHeight(
            load_button_grid_height(len(self._visible_entries))
        )

        self._select_color_category_for_current_case()
        self.redraw()
        case, combo = self._current()
        if (("case", case.id) if case is not None else ("combination", combo.id)) != previous_selection_key:
            self._refresh_visible_analysis_tab()
            if hasattr(self, "_refresh_workspace_status"):
                self._refresh_workspace_status()

    def _switch_load_category(self, kind: str) -> None:
        if kind not in self._category_buttons or kind == self._active_kind:
            return
        self._active_kind = kind
        self._has_explicit_load_selection = False
        self._set_load_arrows_visible(False)
        for current_kind, button in self._category_buttons.items():
            button.setChecked(current_kind == kind)
        self._populate_load_buttons()

    def _on_load_selection_changed(self, index: int) -> None:
        if index not in self._visible_entries:
            return
        case, combo = self._current()
        previous_selection_key = ("case", case.id) if case is not None else ("combination", combo.id)
        self._selected_idx = index
        self._has_explicit_load_selection = True
        for button_index, button in self._load_selection_buttons.items():
            button.setChecked(button_index == index)
        self._select_color_category_for_current_case()
        self._set_load_arrows_visible(True)
        self.redraw()
        case, combo = self._current()
        if (("case", case.id) if case is not None else ("combination", combo.id)) != previous_selection_key:
            self._refresh_visible_analysis_tab()

        if hasattr(self, "_refresh_workspace_status"):
            self._refresh_workspace_status()

    def _select_color_category_for_current_case(self) -> None:
        case, _ = self._current()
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
            if hasattr(self, "model_axes"):
                self._draw_model()

    def _choose_load_color_for_category(self, category: str) -> None:
        if category not in self._load_categories:
            return
        self.color_category.setCurrentText(category)
        self._choose_load_color()

    def _reset_load_color(self) -> None:
        category = self.color_category.currentText()
        self.load_colors.pop(category, None)
        self._update_color_swatch(category)
        self.redraw()
        if hasattr(self, "model_axes"):
            self._draw_model()

    def _current(self):
        index = self._selected_idx
        if not 0 <= index < len(self.entries):
            index = 0
        kind, entry = self.entries[index]
        if kind == "Load Case":
            return entry, None
        return None, entry

    def _set_load_arrows_visible(self, visible: bool) -> None:
        previous_blocked = self.show_load_arrows_check.blockSignals(True)
        self.show_load_arrows_check.setChecked(visible)
        self.show_load_arrows_check.blockSignals(previous_blocked)

    def redraw(self, *_args) -> None:
        case, combo = self._current()
        selection_key = ("case", case.id) if case is not None else ("combination", combo.id)
        selected = self.__dict__.get("_selected_applied_record")
        if selected and selected[0] != self._applied_view_identity(case, combo):
            self._selected_applied_record = None
        selection_changed = selection_key != self._last_load_selection_key
        if selection_changed:
            self._last_load_selection_key = selection_key
            self._results_dirty = True
            self._model_dirty = True
        if self._has_explicit_load_selection:
            self._update_load_view(case, combo)
        else:
            self.load_detail.clear()
        old_figure = self.fig
        system = getattr(self, "unit_system", METRIC)
        graphics = {key: [] for key in ("arrows", "bands", "lines", "labels")}
        self._loads_graphics = graphics
        if case is not None:
            new_figure = draw_load_case(
                self.model,
                case,
                show_grid=self.grid_check.isChecked(),
                graphics=graphics, arrow_scale=self.model_view_settings.load_arrow_scale, embedded=True,
                system=system,
                show_nodes=self.load_nodes_check.isChecked(),
                show_band=self.show_load_bands_check.isChecked(),
                load_color=(self.load_colors.get(case.category)
                            if self.model_view_settings.load_color_by_category else None),
                show_ids=self.show_load_ids_check.isChecked(),
                show_loads=self.show_load_arrows_check.isChecked(),
                title_override=(
                    "" if self._has_explicit_load_selection
                    else "Bridge Structure"
                ),
            )
        else:
            new_figure = render_combination(
                self.model,
                combo,
                show_grid=self.grid_check.isChecked(),
                graphics=graphics, arrow_scale=self.model_view_settings.load_arrow_scale, embedded=True,
                system=system,
                show_nodes=self.load_nodes_check.isChecked(),
                show_band=self.show_load_bands_check.isChecked(),
                show_ids=self.show_load_ids_check.isChecked(),
                show_loads=self.show_load_arrows_check.isChecked(),
                title_override=(
                    "" if self._has_explicit_load_selection
                    else "Bridge Structure"
                ),
            )
        # The interactive canvas is resized and scrolled by camera controls.
        # Keep the exported figure's annotations in fixed Qt screen space here.
        from html import escape
        title, description = new_figure.texts[:2]
        if self._compact_load_notes and self._has_explicit_load_selection:
            title_text = f"C{case.id} · {case.name}" if case is not None else combo.name
            self.load_view_title.setStyleSheet("font-size: 11pt; font-weight: bold;")
        else:
            title_text = title.get_text()
        self.load_view_title.setText(title_text)
        self.load_view_description.setText(" ".join(description.get_text().splitlines()))
        for artist in (title, description):
            artist.remove()
        entries = []
        for legend in tuple(new_figure.legends):
            for handle, label in zip(legend.legend_handles, legend.get_texts()):
                from matplotlib.colors import to_hex
                color = handle.get_color() if hasattr(handle, "get_color") else handle.get_facecolor()
                entries.append(f'<span style="color:{to_hex(color)}">●</span> {escape(label.get_text())}')
            legend.remove()
        if self.show_load_arrows_check.isChecked():
            highlight = self._paint_selected_applied_record(new_figure.axes[0], case, combo)
            if highlight:
                entries.append(f'<span style="color:#AC2C8C">●</span> {escape(highlight)}')
        self.load_view_legend.setText(" &nbsp;·&nbsp; ".join(entries))
        self.load_view_legend.setVisible(bool(entries) and not self._compact_load_notes)
        self.load_view_title.setToolTip(title.get_text())
        summary = (
            f"<b>{escape(title.get_text())}</b><p>{escape(description.get_text())}</p>"
            f"<p>{self.load_view_legend.text()}</p>"
        )
        self.load_view_details.setToolTip(summary)
        axes = new_figure.axes[0]
        axes.set_position([0, 0, 1, 1])
        axes.mouse_init(rotate_btn=[], pan_btn=[], zoom_btn=[])
        axes.view_init(elev=self._load_view_angles[0], azim=self._load_view_angles[1])
        axes.set_proj_type("ortho" if self.model_view_settings.projection == "Orthographic" else "persp")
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
        self._update_load_fit_zoom()
        self._apply_load_zoom()
        if self.__dict__.get("_active_renderer") == "OpenGL":
            settings = self.model_view_settings
            try:
                self._load_gl_view.set_model(
                    nodes=NODES, members=MEMBERS, member_colors=self._model_member_colors(settings, architectural=False),
                    members_visible=settings.members_visible, deflected_segments=(),
                    arrows=graphics["arrows"], show_node_numbers=self.show_load_ids_check.isChecked(),
                    labels=(), bounds=self._load_base_limits, background=settings.background_color,
                    settings=settings, supports=SUPPORTS, selected=self._selected, project=DATA_DIR,
                    radii=self._gl_member_radii(settings), display_nodes=self.load_nodes_check.isChecked(),
                    unit_system=system,
                    graphics=graphics, context=[(_pt(start), _pt(end)) for start, end in VISUAL_CONTEXT],
                )
            except Exception as exc:
                self._fall_back_to_matplotlib("OpenGL", exc)

    @staticmethod
    def _axes_limits(axes):
        return axes.get_xlim(), axes.get_ylim(), axes.get_zlim()

    def _update_load_fit_zoom(self) -> None:
        if self._load_base_limits is None or not self.fig.axes:
            return
        axes = self.fig.axes[0]
        if self._load_box_aspect is None:
            self._load_box_aspect = axes.get_box_aspect()
        axes.set_box_aspect(self._load_box_aspect, zoom=1.0)
        for (low, high), setter in zip(
            self._load_base_limits,
            (axes.set_xlim, axes.set_ylim, axes.set_zlim),
        ):
            setter(low, high)
        corners = np.asarray(
            [
                (x, y, z)
                for x in self._load_base_limits[0]
                for y in self._load_base_limits[1]
                for z in self._load_base_limits[2]
            ],
            dtype=float,
        )
        x2d, y2d, _ = proj3d.proj_transform(
            corners[:, 0], corners[:, 1], corners[:, 2], axes.get_proj()
        )
        pixels = axes.transData.transform(np.column_stack((x2d, y2d)))
        width = float(np.ptp(pixels[:, 0]))
        height = float(np.ptp(pixels[:, 1]))
        extent = axes.get_window_extent()
        if width < 1.0 or height < 1.0 or extent.width < 1.0:
            return
        self._load_fit_zoom = float(
            np.clip(
                0.88 * min(extent.width / width, extent.height / height),
                0.3,
                4.0,
            )
        )

    def _apply_load_zoom(self, factor: float = 1.0) -> None:
        if not math.isfinite(factor) or factor <= 0.0:
            raise ValueError("Zoom factor must be finite and greater than zero")
        if self._load_base_limits is None or not self.fig.axes:
            return
        area = self.load_scroll
        viewport = area.viewport().size()
        hbar = area.horizontalScrollBar()
        vbar = area.verticalScrollBar()
        canvas_width = max(self.canvas.width(), 1)
        canvas_height = max(self.canvas.height(), 1)
        fx = (hbar.value() + viewport.width() / 2.0) / canvas_width
        fy = (vbar.value() + viewport.height() / 2.0) / canvas_height
        self._load_zoom_factor = min(
            4.0, max(1.0, self._load_zoom_factor * factor)
        )
        self._load_zoom = self._load_zoom_factor
        self.canvas._zoom = self._load_zoom
        new_width = max(int(viewport.width() * self._load_zoom), 1)
        new_height = max(int(viewport.height() * self._load_zoom), 1)
        self.canvas.setFixedSize(new_width, new_height)
        axes = self.fig.axes[0]
        if self._load_box_aspect is None:
            self._load_box_aspect = axes.get_box_aspect()
        axes.set_box_aspect(self._load_box_aspect, zoom=self._load_fit_zoom)
        for (low, high), setter in zip(
            self._load_base_limits,
            (axes.set_xlim, axes.set_ylim, axes.set_zlim),
        ):
            setter(low, high)
        _defer_viewport_callback(
            self.load_scroll,
            lambda: (
                hbar.setValue(int(fx * new_width - viewport.width() / 2.0)),
                vbar.setValue(int(fy * new_height - viewport.height() / 2.0)),
            ),
        )
        scale_node_artists(axes, self._load_zoom_factor, viewport.height())
        self.canvas.draw_idle()

    def _zoom_load_view(self, factor: float) -> None:
        if not math.isfinite(factor) or factor <= 0.0:
            raise ValueError("Zoom factor must be finite and greater than zero")
        self._apply_zoom(factor, "loads")

    def _apply_zoom(self, factor: float, view: str) -> None:
        if not math.isfinite(factor) or factor <= 0.0:
            raise ValueError("Zoom factor must be finite and greater than zero")
        if view == "loads":
            if self._active_renderer == "OpenGL":
                self._load_gl_view.zoom(factor)
            else:
                self._apply_load_zoom(factor)
        elif view == "model":
            self._apply_model_zoom(factor)
        else:
            raise ValueError(f"Unknown viewer: {view}")

    def _reset_load_view(self) -> None:
        if self.__dict__.get("_active_renderer") == "OpenGL":
            self._load_gl_view.setCameraPosition(elevation=22, azimuth=-50)
            self._load_gl_view.fit_all(self._load_base_limits)
            return
        self._load_zoom_factor = 1.0
        self._load_zoom = 1.0
        self.canvas._zoom = 1.0
        self._load_pan[:] = 0.0
        self._load_view_angles = (22, -50)
        if self.fig.axes:
            self.fig.axes[0].view_init(elev=22, azim=-50)
            self._update_load_fit_zoom()
            self._apply_load_zoom()

    def _set_load_zoom_box_mode(self, enabled: bool) -> None:
        if hasattr(self, "canvas"):
            self.canvas.set_zoom_box_mode(enabled)
        if getattr(self, "_load_gl_view", None) is not None:
            self._load_gl_view.set_zoom_box_mode(enabled)

    def _zoom_load_to_box(self, box: QRect) -> None:
        old = self._load_zoom_factor
        viewport = self.load_scroll.viewport().size()
        factor = min(
            viewport.width() / max(box.width(), 1),
            viewport.height() / max(box.height(), 1),
        )
        ratio = min(4.0, max(1.0, old * factor)) / old
        center_x, center_y = box.center().x() * ratio, box.center().y() * ratio
        self._apply_load_zoom(ratio)
        hbar = self.load_scroll.horizontalScrollBar()
        vbar = self.load_scroll.verticalScrollBar()
        _defer_viewport_callback(
            self.load_scroll,
            lambda: (
                hbar.setValue(int(center_x - viewport.width() / 2.0)),
                vbar.setValue(int(center_y - viewport.height() / 2.0)),
            ),
        )
        if self.load_zoom_box_action.isChecked():
            self.load_zoom_box_action.setChecked(False)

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
        if self.__dict__.get("_active_renderer") == "OpenGL":
            elevation, azimuth = self._load_view_angles
            self._load_gl_view.setCameraPosition(elevation=elevation, azimuth=azimuth)
            self._load_gl_view.fit_all(self._load_base_limits)
            return
        if self.fig.axes:
            self.fig.axes[0].view_init(*self._load_view_angles)
            self._update_load_fit_zoom()
            self._apply_load_zoom()

    def _pan_view_pixels(self, view: str, dx: float, dy: float) -> None:
        if self.__dict__.get("_active_renderer") == "OpenGL":
            viewport = self._load_gl_view if view == "loads" else self._renderer_widgets["OpenGL"]
            viewport._pan_pixels(dx, dy)
            return
        if view == "loads":
            hbar = self.load_scroll.horizontalScrollBar()
            vbar = self.load_scroll.verticalScrollBar()
            hbar.setValue(hbar.value() - int(dx))
            vbar.setValue(vbar.value() - int(dy))
            return
        if view == "model" and self._active_renderer == "Matplotlib":
            hbar = self.model_scroll.horizontalScrollBar()
            vbar = self.model_scroll.verticalScrollBar()
            hbar.setValue(hbar.value() - int(dx))
            vbar.setValue(vbar.value() - int(dy))
            return
        if view == "model":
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
        self._apply_model_zoom()

    def _on_analysis_tab_changed(self, index: int) -> None:
        if self.tabs.widget(index) is not self.tab_model:
            self._stop_model_line_drawing()
        tab = self.tabs.widget(index)
        if tab is self.tab_results and self._results_dirty:
            self._refresh_results_view()
            self._results_dirty = False
        elif tab is self.tab_model and self._model_dirty:
            self._draw_model()
            self._model_dirty = False
        if tab is self.tab_model and not self._model_first_shown:
            self._fit_view("model")
            self._model_first_shown = True

    def _refresh_visible_analysis_tab(self) -> None:
        tab = self.tabs.currentWidget()
        if tab is self.tab_results and self._results_dirty:
            self._refresh_results_view()
            self._results_dirty = False
        if (tab is self.tab_model or getattr(self, "_model_popup", None)) and self._model_dirty:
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
                    f"Applied Loads ({case.loads_summary()}):",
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
        if (self._analysis_state() == "stale"
                or self._display_load_configuration != self._load_configuration
                or self._display_load_params != self._current_load_params()):
            QMessageBox.information(self, "Load graphics", "Run analysis to refresh load graphics.")
            return
        case, combo = self._current()
        if self._active_renderer == "OpenGL":
            entry = case if case is not None else combo
            kind = "case" if case is not None else "combination"
            path, _ = QFileDialog.getSaveFileName(
                self, "Save OpenGL viewport", str(OUTPUT_DIR / f"opengl-{kind}-{entry.id}.png"),
                "PNG image (*.png)")
            if path:
                try:
                    destination = Path(path)
                    if destination.suffix.casefold() != ".png":
                        destination = destination.with_suffix(".png")
                    self._check_export_path(destination)
                    image = self.load_view_stack.grab()
                    if image.isNull() or not image.save(str(destination), "PNG"):
                        raise OSError("Could not save the OpenGL viewport.")
                except (OSError, ValueError) as exc:
                    QMessageBox.warning(self, "OpenGL export failed", str(exc))
            return
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        if case is not None:
            safe = case.name.replace(" ", "_").replace("/", "-")
            path = OUTPUT_DIR / f"rev3_loads_case{case.id}_{safe}.png"
            figure = draw_load_case(
                self.model,
                case,
                path,
                show_grid=self.grid_check.isChecked(),
                system=getattr(self, "unit_system", METRIC),
                show_nodes=self.load_nodes_check.isChecked(),
                show_band=self.show_load_bands_check.isChecked(),
                load_color=self.load_colors.get(case.category),
                show_ids=self.show_load_ids_check.isChecked(),
                show_loads=self.show_load_arrows_check.isChecked(),
                title_override=(
                    "" if self._has_explicit_load_selection
                    else "Bridge Structure"
                ),
            )
        else:
            safe_name = combo.name.replace(" ", "_").replace("+", "p")
            path = OUTPUT_DIR / f"rev3_combination_{safe_name}.png"
            figure = render_combination(
                self.model,
                combo,
                path,
                show_grid=self.grid_check.isChecked(),
                system=getattr(self, "unit_system", METRIC),
                show_nodes=self.load_nodes_check.isChecked(),
                show_band=self.show_load_bands_check.isChecked(),
                show_ids=self.show_load_ids_check.isChecked(),
                show_loads=self.show_load_arrows_check.isChecked(),
                title_override=(
                    "" if self._has_explicit_load_selection
                    else "Bridge Structure"
                ),
            )
        plt.close(figure)
        QMessageBox.information(self, "PNG saved", f"Saved view to:\n{path}")

    def save_all_pngs(self) -> None:
        if (self._analysis_state() == "stale"
                or self._display_load_configuration != self._load_configuration
                or self._display_load_params != self._current_load_params()):
            QMessageBox.information(self, "Load graphics", "Run analysis to refresh load graphics.")
            return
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
                    system=getattr(self, "unit_system", METRIC),
                    show_nodes=self.load_nodes_check.isChecked(),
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
                    system=getattr(self, "unit_system", METRIC),
                    show_nodes=self.load_nodes_check.isChecked(),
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

    @staticmethod
    def _applied_view_identity(case, combo):
        return ("case", case.id) if case is not None else (
            ("combination", combo.id, tuple(combo.factors.items())) if combo is not None else None)

    def _paint_selected_applied_record(self, ax, case, combo):
        selected = self.__dict__.get("_selected_applied_record")
        if (selected is None or selected[0] != self._applied_view_identity(case, combo)
                or self._display_load_params != self._current_load_params()
                or self._display_load_configuration != self._load_configuration):
            return
        _, record, station = selected
        source, kind, target, axis, value, unit, _ = record
        marker = LoadCase(id=source, name="Selected applied record", category="Inspection")
        if not value:
            return
        if kind == "Nodal":
            key = axis.lower()
            marker.nodal_loads.append(NodalLoad(int(target), **{key: value}))
        elif kind == "Uniform member":
            marker.distributed_loads.append(MemberDistributedLoad(target, axis, value))
        elif kind == "Point on member":
            marker.point_loads.append(MemberPointLoad(target, station, axis, value))
        elif kind == "Thermal strain input":
            marker.temperature_loads.append(TemperatureLoad([target], value))
        elif kind == "Self-weight":
            # The displayed row applies one member's signed weight intensity.
            point = np.mean(_member_ends(target), axis=0)
            vector = np.eye(3)["XYZ".index(axis[0])] * math.copysign(_LOAD_VIEW_ARROW_LENGTH, value)
            _arrow(ax, point, vector * self.model_view_settings.load_arrow_scale, "#AC2C8C", tip_ball=True)
        _draw_applied_glyphs(ax, marker, show_band=False, load_color="#AC2C8C",
                             arrow_scale=self.model_view_settings.load_arrow_scale,
                             system=getattr(self, "unit_system", METRIC))
        if kind == "Thermal strain input":
            edge = [_pt(x) for x in _member_ends(target)]
            ax.add_collection3d(Line3DCollection([edge], colors="#AC2C8C", linewidths=3))
            graphics = getattr(ax, "_bridge_load_graphics", None)
            if graphics is not None:
                graphics["lines"].append(([edge], "#AC2C8C"))
        return f"Selected contribution · C{source} · {target} · {axis} {value:+g} {unit}"

    def _inspect_applied_loads(self) -> None:
        if (self._analysis_state() == "stale"
                or self._display_load_configuration != self._load_configuration
                or self._display_load_params != self._current_load_params()):
            QMessageBox.information(self, "Applied Loads", "Run analysis to refresh applied loads.")
            return
        case, combo = self._current()
        cases = {entry.id: entry for entry in self.model.load_cases}
        selected = [(case, 1.0)] if case is not None else [
            (cases[case_id], factor) for case_id, factor in combo.factors.items()
        ]
        headers = ("Case", "Origin", "Type", "Target", "Global axis", "Signed value", "Unit",
                   "Position")
        records = []
        rows = []
        system = getattr(self, "unit_system", METRIC)
        for entry, factor in selected:
            point_stations = iter(load.location for load in entry.point_loads)
            for row in applied_records(entry, factor):
                station = next(point_stations) if row[1] == "Point on member" else None
                records.append((row, station))
                displayed = row[1:]
                if system == ENGLISH:
                    _, kind, target, axis, value, source_unit, position = row
                    unit = "Δ°C" if source_unit == "degC" else source_unit
                    displayed = (kind, target, axis, display_value(value, unit, system),
                                 display_unit(unit, system), position)
                rows.append(tuple(map(str, (row[0], "Manual" if entry.category == "Manual"
                                            else "Generated", *displayed))))
        dialog = QDialog(self)
        dialog.setWindowTitle("Applied Loads")
        dialog.resize(950, 540)
        layout = QVBoxLayout(dialog)
        instructions = QLabel(
            "Application records. Thermal input is a temperature change. "
            "Direction suffix and signed value both enter the global component."
        )
        instructions.setWordWrap(True)
        layout.addWidget(instructions)
        search = QLineEdit(dialog)
        search.setPlaceholderText("Filter by case, type, target or component")
        layout.addWidget(search)
        table = QTableWidget(dialog)
        apply_spreadsheet_font(table)
        self._configure_table(table, headers)
        layout.addWidget(table)

        def refresh(query):
            visible = [(index, row) for index, row in enumerate(rows)
                       if query.casefold() in " ".join(row).casefold()]
            table.setRowCount(len(visible))
            for i, (index, row) in enumerate(visible):
                for j, value in enumerate(row):
                    item = QTableWidgetItem(value)
                    item.setData(Qt.ItemDataRole.UserRole, index)
                    table.setItem(i, j, item)

        def show_record(item=None):
            item = item or table.currentItem()
            if item is None:
                return
            record, station = records[item.data(Qt.ItemDataRole.UserRole)]
            self._selected_applied_record = self._applied_view_identity(case, combo), record, station
            self._set_load_arrows_visible(True)
            self._has_explicit_load_selection = True
            self.redraw()
            self._draw_model()
            dialog.accept()

        def clear_record():
            self._selected_applied_record = None
            self.redraw()
            self._draw_model()
            dialog.accept()

        def export():
            filename, _ = QFileDialog.getSaveFileName(dialog, "Export applied loads",
                                                      "applied_loads.csv", "CSV (*.csv)")
            if filename:
                try:
                    self._check_export_path(filename)
                    with open(filename, "w", encoding="utf-8", newline="") as stream:
                        writer = csv.writer(stream)
                        writer.writerow(headers)
                        writer.writerows(rows)
                except (OSError, ValueError) as error:
                    QMessageBox.warning(dialog, "Export failed", str(error))

        search.textChanged.connect(refresh)
        button = QPushButton("Export all records")
        button.clicked.connect(export)
        layout.addWidget(button)
        highlight = QPushButton("Highlight Selected Load", dialog)
        highlight.clicked.connect(lambda: show_record())
        clear = QPushButton("Clear Load Highlight", dialog)
        clear.clicked.connect(clear_record)
        layout.addWidget(highlight)
        layout.addWidget(clear)
        table.itemDoubleClicked.connect(show_record)
        refresh("")
        dialog.exec()

    def _copy_load_detail(self) -> None:
        QApplication.clipboard().setText(self.load_detail.toPlainText())

    @staticmethod
    def _configure_table(table: QTableWidget, headers: tuple[str, ...]) -> None:
        apply_spreadsheet_font(table)
        table.si_headers = headers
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
        sections = QTabWidget(self.tab_valid)
        self.validation_banner = QLabel("Run analysis to check equilibrium and stability.")
        self.validation_banner.setStyleSheet(_banner_style("neutral"))
        self.validation_banner.setWordWrap(True)
        layout.addWidget(self.validation_banner)
        card = QWidget(sections)
        card_layout = QVBoxLayout(card)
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
            ("Case", "Name", "Category", "Total (kN)", "Residual (kN)", "Status"),
        )
        self.validation_table.cellClicked.connect(self._on_validation_row_clicked)
        self.validation_table.setMinimumHeight(176)
        sections.addTab(card, "Load-Case Validation")

        bench_card = QWidget(sections)
        bench_layout = QVBoxLayout(bench_card)
        bench_controls = QHBoxLayout()
        bench_note = QLabel(
            "Independent of the load parameters above. Limit: "
            f"{BENCHMARK_REL_TOL_PCT:.0e} % relative error."
        )
        bench_note.setStyleSheet("font-size: 8pt;")
        bench_note.setWordWrap(True)
        self.benchmark_rerun_button = QPushButton("Re-run Benchmarks")
        self.benchmark_rerun_button.setFixedHeight(26)
        self.benchmark_rerun_button.clicked.connect(self._refresh_benchmarks)
        bench_controls.addWidget(bench_note, 1)
        bench_controls.addWidget(self.benchmark_rerun_button)
        bench_layout.addLayout(bench_controls)
        self.benchmark_table = QTableWidget()
        self._configure_table(
            self.benchmark_table,
            (
                "Benchmark",
                "Reference (m)",
                "Computed (m)",
                "Abs. Error (m)",
                "Rel. Error (%)",
                "Status",
            ),
        )
        for table, table_layout in ((self.validation_table, card_layout), (self.benchmark_table, bench_layout)):
            table.setWordWrap(True)
            table.setTextElideMode(Qt.TextElideMode.ElideNone)
            table.verticalHeader().setMinimumSectionSize(28)
            table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
            table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            table_layout.addWidget(table, 1)
            self._add_row_navigation(table_layout, table)
        sections.addTab(bench_card, "Benchmarks")
        layout.addWidget(sections, 1)

        diaphragm_card, diaphragm_layout = self._card("DIAPHRAGM", self.tab_valid)
        diaphragm_summary = QLabel(self.diaphragm.describe() if self.diaphragm else "No diaphragm assigned")
        diaphragm_summary.setWordWrap(True)
        diaphragm_layout.addWidget(diaphragm_summary)
        layout.addWidget(diaphragm_card)
        self._refresh_benchmarks()
        self._refresh_validation_table()

    @staticmethod
    def _add_row_navigation(layout, table, labels=("Previous Rows", "Next Rows")):
        controls = QHBoxLayout()
        previous = QPushButton(labels[0])
        following = QPushButton(labels[1])
        controls.addWidget(previous)
        controls.addWidget(following)
        controls.addStretch()
        layout.addLayout(controls)
        position = table.verticalScrollBar()
        previous.clicked.connect(lambda: position.triggerAction(position.SliderAction.SliderPageStepSub))
        following.clicked.connect(lambda: position.triggerAction(position.SliderAction.SliderPageStepAdd))

        def update(*_):
            previous.setEnabled(position.value() > position.minimum())
            following.setEnabled(position.value() < position.maximum())

        position.rangeChanged.connect(update)
        position.valueChanged.connect(update)
        update()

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
        system = getattr(self, "unit_system", METRIC)
        unit = display_unit("kN", system)
        for column, name in ((3, "Total"), (4, "Residual")):
            self.validation_table.setHorizontalHeaderItem(column, QTableWidgetItem(f"{name} ({unit})"))
        self.validation_table.setRowCount(len(rows))
        for row_index, (case, total, residual) in enumerate(rows):
            case_item = QTableWidgetItem(str(case.id))
            case_item.setData(Qt.ItemDataRole.UserRole, case.id)
            cells = (
                case_item,
                QTableWidgetItem(case.name),
                QTableWidgetItem(case.category),
                QTableWidgetItem(f"{display_value(total, 'kN', system):.3f}"),
            )
            for column, item in enumerate(cells):
                if column in (0, 3):
                    item.setFont(spreadsheet_numeric_font())
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                self.validation_table.setItem(row_index, column, item)

            if residual is None:
                residual_item = QTableWidgetItem("Not run")
                status_item = QTableWidgetItem("—")
                for item in (residual_item, status_item):
                    item.setForeground(QBrush(QColor(C_SUB)))
                    item.setToolTip("Run analysis to calculate equilibrium residual.")
            else:
                residual_item = QTableWidgetItem(f"{display_value(residual, 'kN', system):.3e}")
                absolute_residual = abs(residual)
                if absolute_residual <= VALIDATION_RESIDUAL_TOL:
                    color, status = "#1B5E20", "✓"
                    description = "Within tolerance"
                elif absolute_residual <= VALIDATION_RESIDUAL_CRITICAL:
                    color, status = "#644700", "⚠"
                    description = "Residual exceeds tolerance"
                else:
                    color, status = "#9B2020", "✕"
                    description = "Residual exceeds critical limit"
                status_item = QTableWidgetItem(status)
                for item in (residual_item, status_item):
                    item.setForeground(QBrush(QColor(color)))
                    item.setToolTip(
                        f"{description}. Tolerance {self._quantity(VALIDATION_RESIDUAL_TOL, 'kN', '.3g')}."
                    )
            residual_item.setFont(spreadsheet_numeric_font())
            residual_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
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
        except (OSError, ValueError) as exc:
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
            self._check_export_path(file_path)
            system = getattr(self, "unit_system", METRIC)
            unit = display_unit("kN", system)
            with open(file_path, "w", newline="", encoding="utf-8") as output:
                writer = csv.writer(output)
                writer.writerow(
                    ("Case", "Name", "Category", f"Total ({unit})",
                     f"Equilibrium residual ({unit})", "Status")
                )
                for case, total, residual in self._validation_rows():
                    if residual is None:
                        residual_text, status = "", "Not run"
                    elif abs(residual) <= VALIDATION_RESIDUAL_TOL:
                        residual_text, status = f"{display_value(residual, 'kN', system):.12g}", "Within tolerance"
                    elif abs(residual) <= VALIDATION_RESIDUAL_CRITICAL:
                        residual_text, status = f"{display_value(residual, 'kN', system):.12g}", "Warning"
                    else:
                        residual_text, status = f"{display_value(residual, 'kN', system):.12g}", "Critical"
                    writer.writerow(
                        (
                            case.id,
                            case.name,
                            case.category,
                            display_value(total, "kN", system),
                            residual_text,
                            status,
                        )
                    )
        except (OSError, ValueError) as exc:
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
            ("Type", "ID", "Combination", "Signed factors", "Status", "Source"),
        )
        card_layout.addWidget(self.combination_table, 1)
        edit = QPushButton("Edit manual loads and combinations")
        edit.clicked.connect(self._edit_load_configuration)
        card_layout.addWidget(edit)
        layout.addWidget(card, 1)
        self._refresh_combination_table()

    def _refresh_combination_table(self):
        combos = self.model.defined_combinations
        self.combination_table.setRowCount(len(combos))
        solved = {combo.id for combo, *_ in self.combination_analysis}
        stale = (self._analysis_state() == "stale"
                 or self._display_load_configuration != self._load_configuration)
        for row, combo in enumerate(combos):
            status = ("Stale" if stale else "Executed" if combo.id in solved else
                      "Selected" if combo.id in self.model.selected_combination_ids else "Not selected")
            factors = ", ".join(f"C{case}: {factor:+g}" for case, factor in combo.factors.items())
            values = (combo.design_method, str(combo.id), combo.name, factors, status, combo.source)
            for column, value in enumerate(values):
                self.combination_table.setItem(row, column, QTableWidgetItem(value))

    def _edit_load_configuration(self, sheet=None):
        from project_editor_dialog import edit_project_loads

        try:
            require_current_database()
            workspace = ProjectWorkspace.open(DATA_DIR)
            workspace.set_load_configuration(self._load_configuration)
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Project load editor", str(error))
            return
        if sheet is None or sheet is False:
            accepted = edit_project_loads(workspace, self)
        else:
            from manual_load_sheet import ManualLoadSheet

            accepted = ManualLoadSheet(workspace, sheet, self).exec()
        if accepted:
            self._load_configuration = {key: workspace.settings[key]
                                        for key in CONFIG_KEYS if key in workspace.settings}
            self._on_parameter_changed()
            self._refresh_combination_table()

    def _build_results_tab(self) -> None:
        layout = QVBoxLayout(self.tab_results)
        from engineering_icons import engineering_icon

        top = QGridLayout()
        self.results_status = QLabel("Run an analysis to view results.")
        self.results_status.setStyleSheet("font-weight: bold;")
        self.export_results_button = QPushButton("Export Results CSV")
        self.export_results_button.setEnabled(False)
        self.export_results_button.clicked.connect(self._export_results_csv)
        self.results_status.setWordWrap(True)
        layout.addWidget(self.results_status)
        envelopes = QPushButton("Result Envelopes")
        envelopes.clicked.connect(self._open_result_envelopes)
        self.export_calculation_report_button = QPushButton(
            "Export Calculation Report"
        )
        self.export_calculation_report_button.clicked.connect(
            self._export_calculation_report
        )
        assessment = QPushButton("Academic Steel Assessment")
        assessment.clicked.connect(self._open_steel_assessment)
        for index, (button, icon) in enumerate((
            (self.export_results_button, "table"), (envelopes, "envelope"),
            (self.export_calculation_report_button, "report"), (assessment, "assessment"),
        )):
            button.setIcon(engineering_icon(icon))
            top.addWidget(button, index // 2, index % 2)
        layout.addLayout(top)

        self.results_pages = QTabWidget(self.tab_results)
        reaction_card, force_card, sel_card, diagram_card = (QWidget(self.results_pages) for _ in range(4))
        reaction_layout = QVBoxLayout(reaction_card)
        force_layout = QVBoxLayout(force_card)
        sel_layout = QVBoxLayout(sel_card)
        self.reaction_table = QTableWidget()
        reaction_columns = ("Node", "Rx (kN)", "Ry (kN)", "Rz (kN)")
        if any(any(flags[3:]) for flags in SUPPORTS.values()):
            reaction_columns += ("Mx (kN.m)", "My (kN.m)", "Mz (kN.m)")
        self._configure_table(self.reaction_table, reaction_columns)
        self.member_force_table = QTableWidget()
        self._configure_table(
            self.member_force_table,
            ("Member", "Max N (kN)", "Max V (kN)", "Max M (kN.m)"),
        )
        self.member_force_table.cellClicked.connect(self._on_member_force_row_clicked)
        explanation = QLabel(
            "Axial force is signed (+ tension / − compression). Shear and moment are maximum resultants."
        )
        explanation.setWordWrap(True)
        force_layout.addWidget(explanation)
        for table, page_layout in ((self.reaction_table, reaction_layout), (self.member_force_table, force_layout)):
            page_layout.addWidget(table, 1)
        self.results_pages.addTab(reaction_card, "Support Reactions")
        self.results_pages.addTab(force_card, "Maximum Member Forces")
        self.results_pages.addTab(sel_card, "Selected Member")

        member_controls = QWidget(self.tab_results)
        member_layout = QVBoxLayout(member_controls)
        member_layout.setContentsMargins(0, 0, 0, 0)
        sel_row = QHBoxLayout()
        sel_row.addWidget(QLabel("Member:"))
        self.selected_member_combo = QComboBox()
        self.selected_member_combo.setEditable(True)
        self.selected_member_combo.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.selected_member_combo.setMinimumWidth(170)
        self.selected_member_combo.addItem(_SELECTED_MEMBER_PLACEHOLDER)
        self.selected_member_combo.currentTextChanged.connect(self._update_selected_member)
        self.selected_member_combo.currentTextChanged.connect(self._select_structural_entity)
        sel_row.addWidget(self.selected_member_combo)
        sel_row.addStretch(1)
        member_layout.addLayout(sel_row)
        self.selected_member_label = QLabel(
            "Run an analysis, then pick a member (or click a row above)."
        )
        self.selected_member_label.setWordWrap(True)
        member_layout.addWidget(self.selected_member_label)
        self.selected_member_table = QTableWidget()
        self._configure_table(
            self.selected_member_table,
            ("End", "N (kN)", "Vy (kN)", "Vz (kN)", "My (kN.m)", "Mz (kN.m)", "T (kN.m)"),
        )
        self.selected_member_figure = Figure(figsize=(8.0, 2.6), facecolor=C_CARD)
        self.selected_member_canvas = FigureCanvasQTAgg(self.selected_member_figure)
        self.selected_member_canvas.setMinimumHeight(160)
        sel_layout.addWidget(self.selected_member_table)
        diagram_layout = QVBoxLayout(diagram_card)
        diagram_layout.addWidget(self.selected_member_canvas, 1)
        self.results_pages.addTab(diagram_card, "Force Diagrams")
        self.results_pages.currentChanged.connect(lambda index: member_controls.setVisible(index >= 2))
        self.result_member_controls = member_controls
        member_controls.hide()
        layout.addWidget(member_controls)
        layout.addWidget(self.results_pages, 1)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.results_pages.hide()

    def _result_scenarios(self):
        cases = {("case", case.id): (case.name, "Basic", {case.id: 1.0})
                 for case in self.model.load_cases if case.id in self.results_by_case}
        cases.update({("combination", combo.id): (combo.name, combo.design_method, combo.factors)
                      for combo, *_ in self.combination_analysis})
        return cases

    def _result_provenance(self):
        import hashlib
        import json
        from project_workspace import revision

        settings = project_settings(DATA_DIR)
        settings.pop("steel_assessment", None)
        analytical_inputs = [(name, digest) for name, digest in revision(DATA_DIR)
                             if name != "project.json"]
        model_revision = hashlib.sha256(json.dumps(
            [analytical_inputs, settings], sort_keys=True
        ).encode()).hexdigest()
        payload = [model_revision, self._current_load_params(), self._load_configuration]
        analysis_revision = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
        return {"project": str(DATA_DIR), "model_revision": model_revision,
                "analysis_revision": analysis_revision, "validity": "current"}

    def _envelope_snapshot(self, identities):
        from copy import deepcopy
        from types import SimpleNamespace

        if self._analysis_state() != "current":
            raise ValueError("Run analysis for the current project inputs first.")
        scenarios = self._result_scenarios()
        identities = set(identities)
        if not identities or not identities <= scenarios.keys():
            raise ValueError("Select one or more executed scenarios.")
        # Recovery needs only these model fields. Never pass a live QWidget or solver cache
        # to the worker. The frame geometry loaded by this process is fixed on project switch.
        model = SimpleNamespace(load_cases=self.model.load_cases, dof_map=self.model.dof_map)
        return deepcopy((model, self.results_by_case, self.combination_analysis,
                         {key: scenarios[key] for key in identities}))

    def _recover_envelope_scope(self, identities, station_member=None):
        return SolverApp._reduce_envelope_snapshot(self._envelope_snapshot(identities),
                                                   station_member)

    @staticmethod
    def _reduce_envelope_snapshot(snapshot, station_member=None, progress=lambda message: None,
                                  station_export=None):
        from types import SimpleNamespace
        model, results_by_case, combinations, scenarios = snapshot
        recovery = SimpleNamespace(model=model)
        identities = sorted(scenarios)
        member = {}
        deflection = {}
        station_inputs = {}
        for completed, identity in enumerate(identities, 1):
            progress(f"Recovering scenario {completed}/{len(identities)}")
            factors = scenarios[identity][2]
            vector = sum(factor * results_by_case[key].displacements
                         for key, factor in factors.items())
            _, profiles = SolverApp._member_force_results(recovery, vector, factors)
            if station_export is not None:
                wanted, _ = station_export
                for key, profile in profiles.items():
                    if wanted is None or key in wanted:
                        station_inputs.setdefault(key, {})[identity] = profile["force_inputs"]
                continue
            if station_member in profiles:
                station_inputs[identity] = profiles[station_member]["force_inputs"]
            samples = {key: member_result_samples(value) for key, value in profiles.items()}
            signed_state_envelopes({identity: samples}, MEMBER_FORCE_COMPONENTS, into=member)
            signed_state_envelopes({identity: samples}, ("translation_m", "chord_deflection_m"),
                                   into=deflection)
        if station_export is not None:
            _, publish = station_export
            publish(station_inputs, progress)
            return None
        nodes, supports = nodal_and_support_envelopes(
            model, results_by_case, [c for c, *_ in combinations],
            NODES, scope=identities,
        )
        result = {"Member": member, "Deflection": deflection, "Node": nodes, "Support": supports}
        if station_inputs:
            result["Station"] = stationwise_force_envelope(station_inputs)
        return result

    def _open_result_envelopes(self):
        from result_envelope_dialog import ResultEnvelopeDialog

        if self._analysis_state() != "current":
            QMessageBox.information(self, "Result envelopes", "Run analysis for the current inputs.")
            return
        dialog = ResultEnvelopeDialog(self)
        try:
            dialog.exec()
        finally:
            dialog.deleteLater()

    def _open_steel_assessment(self):
        from steel_assessment_dialog import show_assessment
        show_assessment(self)

    def _export_calculation_report(self) -> None:
        from calculation_package import COMPANIONS, check_destinations, write_comprehensive_report
        from publication_dialogs import configure_report, recover_report_envelopes

        report_path = OUTPUT_DIR / "forth_bridge_outputs" / "Forth_Bridge_Calculation_Report.pdf"
        companion_names = COMPANIONS

        def destinations(pdf):
            return (pdf, *(pdf.parent / name for name in companion_names))

        if not report_path.parent.is_dir() or any(path.exists() or path.is_symlink()
                                                   for path in destinations(report_path)):
            filename, _ = QFileDialog.getSaveFileName(
                self, "Save calculation report and companion CSVs in a new output folder",
                str(report_path.with_name("Forth_Bridge_Calculation_New.pdf")), "PDF (*.pdf)",
            )
            if not filename:
                return
            report_path = Path(filename)
            if not report_path.suffix:
                report_path = report_path.with_suffix(".pdf")
        try:
            check_destinations(report_path)
            options = configure_report(self)
            if options is None:
                return
            envelopes = recover_report_envelopes(self, options)
            if envelopes is False:
                return
            QApplication.setOverrideCursor(QCursor(Qt.CursorShape.WaitCursor))
            try:
                written_path = write_comprehensive_report(self, report_path, options, envelope_results=envelopes)
            finally:
                QApplication.restoreOverrideCursor()
        except (OSError, ValueError, RuntimeError) as exc:
            QMessageBox.critical(
                self,
                "Calculation report failed",
                f"The calculation report could not be generated:\n{exc}",
            )
            return

        if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(written_path))):
            QMessageBox.information(
                self,
                "Calculation report saved",
                f"The report was saved, but could not be opened automatically:\n"
                f"{written_path}",
            )
            return
        self.results_status.setText(f"Calculation report saved: {written_path}")

    def run_analysis(self) -> None:
        if self.__dict__.get("_analysis_in_progress") or self.__dict__.get("_close_in_progress"):
            return
        self._analysis_in_progress = True
        try:
            SolverApp._run_analysis_impl(self)
        finally:
            self._analysis_in_progress = False
            if self.__dict__.get("_close_after_analysis"):
                self._close_after_analysis = False
                QTimer.singleShot(0, self.close)

    def _run_analysis_impl(self):
        self._last_analysis_error = ""
        self._analysis_activity = "running"
        self._refresh_workspace_status()
        self.results_status.setText("Analysis running...")
        self._run_analysis_action.setEnabled(False)
        QApplication.setOverrideCursor(QCursor(Qt.CursorShape.WaitCursor))
        QApplication.processEvents()
        try:
            params = self._current_load_params()
            model, diaphragm, validation, results, combinations = run_rev3_workflow(
                run_analysis=True, load_configuration=self._load_configuration, **params
            )
        except (ImportError, ValueError, RuntimeError, np.linalg.LinAlgError) as exc:
            self._last_analysis_error = str(exc)
            self._analysis_activity = "failed"
            self.analysis_results = None
            self.results_by_case.clear()
            self.combination_analysis = []
            self._analyzed_params = None
            self._member_force_envelope_cache.clear()
            self._member_force_diagram_cache.clear()
            self._refresh_results_view()
            self._refresh_invalidated_model_view()
            self._update_stale_state()
            self.results_status.setText(f"Analysis failed: {exc}")
            self.statusBar().showMessage(f"Analysis failed: {exc}")
            QMessageBox.critical(self, "Analysis failed", str(exc))
            return
        finally:
            QApplication.restoreOverrideCursor()
            self._run_analysis_action.setEnabled(True)

        self._analysis_activity = None
        self.model = model
        self.diaphragm = diaphragm
        self.validation = validation
        self.analysis_results = results
        self._analyzed_params = dict(params)
        self._analyzed_load_configuration = self._load_configuration
        self.results_status.setText(f"Analysis complete — {len(results)} cases solved.")
        self.results_by_case = {result.load_case_id: result for result in results}
        self.combination_analysis = combinations
        checks = [result.equilibrium for result in results] + list(model.combination_equilibrium.values())
        message = (
            f"Equilibrium: max force {max(item.force_norm for item in checks):.3g} kN, "
            f"max moment {max(item.moment_norm for item in checks):.3g} kN.m. "
            f"Scaled condition estimate {model.scaled_condition:.3g}."
        )
        warnings = list(model.diagnostic_warnings)
        if any(item.status == "warning" for item in checks):
            warnings.append("Equilibrium residual exceeded the advisory tolerance.")
        self.statusBar().showMessage(" ".join([message, *warnings]))
        self._rebuild_load_entries()
        self._display_load_configuration = self._load_configuration
        self._display_load_params = dict(params)
        self._refresh_combination_table()
        self._member_force_envelope_cache.clear()
        self._member_force_diagram_cache.clear()
        self._results_dirty = True
        self._model_dirty = True
        self.color_by_force_check.setEnabled(True)
        self.deflected_shape_check.setEnabled(True)
        self.deflection_scale.setEnabled(True)
        self.find_critical_button.setEnabled(True)
        self._refresh_validation_table()
        case, combo = self._current()
        self._last_load_selection_key = ("case", case.id) if case is not None else ("combination", combo.id)
        self.redraw()
        self._refresh_results_view()
        self._results_dirty = False
        self._draw_model()
        self._model_dirty = False
        self._update_stale_state()
        self.tabs.setCurrentWidget(self.tab_valid)

    @staticmethod
    def _param_spin(low, high, value, step, suffix="") -> QDoubleSpinBox:
        spin = _NoWheelDoubleSpinBox()
        spin.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        spin.setRange(low, high)
        spin.setSingleStep(step)
        spin.setDecimals(2)
        if suffix:
            spin.setSuffix(suffix)
        spin.setValue(value)
        return spin

    def _toggle_parameter_card(self) -> None:
        self._param_expanded = not self._param_expanded
        self.param_body.setVisible(self._param_expanded)
        arrow = "▾" if self._param_expanded else "▸"
        self.param_toggle.setText(f"{arrow}  EDITABLE LOAD PARAMETERS")

    def _current_load_params(self) -> dict:
        system = getattr(self, "unit_system", METRIC)
        dimensional = {
            key: (round(base_value(spin.value(), unit, system), 2) if system == ENGLISH else spin.value())
            for key, spin, unit in self._dimensional_load_inputs()
        }
        return {
            **dimensional,
            "cf_wind": self.param_cf_wind.value(),
            "cs": self.param_cs.value(),
            "self_weight_factor": self.param_sw_factor.value(),
        }

    def _dimensional_load_inputs(self):
        return (
            ("deck_dead_kNm", self.param_deck_dead, "kN/m"),
            ("railway_live_kNm", self.param_live, "kN/m"),
            ("point_total_kN", self.param_point, "kN"),
            ("temperature_change_C", self.param_temperature, "Δ°C"),
        )

    def _reset_parameters(self) -> None:
        system = getattr(self, "unit_system", METRIC)
        units = {key: unit for key, _, unit in self._dimensional_load_inputs()}
        for spin, key in (
            (self.param_deck_dead, "deck_dead_kNm"),
            (self.param_live, "railway_live_kNm"),
            (self.param_point, "point_total_kN"),
            (self.param_cf_wind, "cf_wind"),
            (self.param_cs, "cs"),
            (self.param_sw_factor, "self_weight_factor"),
            (self.param_temperature, "temperature_change_C"),
        ):
            spin.blockSignals(True)
            spin.setValue(display_value(_PARAM_DEFAULTS[key], units.get(key), system))
            spin.blockSignals(False)
        self._on_parameter_changed()

    def _on_parameter_changed(self, _value=0.0) -> None:
        self.setWindowModified(self._project_loads_dirty())
        if self._analysis_state() == "stale":
            self._invalidate_result_display()
        if self.__dict__.get("_selected_applied_record") is not None:
            self._selected_applied_record = None
            self.redraw()
        self._update_stale_state()

    def _invalidate_result_display(self) -> None:
        """Clear result-derived artists and data without changing the project."""
        self._refresh_results_view()
        self._refresh_invalidated_model_view()

    def _refresh_invalidated_model_view(self) -> None:
        if self._selected is not None:
            self._show_detail(self._selected)
        self._model_dirty = True
        if self.tabs.currentWidget() is self.tab_model or getattr(self, "_model_popup", None):
            self._draw_model()
            self._model_dirty = False

    def _rebuild_load_entries(self) -> None:
        """Rebuild the selectable load list from the model that was just solved.

        Without this the Loads tab, load detail text and Model-tab arrows keep
        showing the original magnitudes after the parameters were edited.
        The ordering is unchanged, so the current selection stays valid.
        """
        self.entries = [("Load Case", case) for case in self.model.load_cases]
        self.entries.extend(("Temperature" if 27 <= combo.id <= 30 else combo.design_method, combo)
                            for combo in self.model.defined_combinations)
        self._selected_idx = min(self._selected_idx, len(self.entries) - 1)

    def _analysis_state(self) -> str:
        if self.analysis_results is None:
            return "none"
        try:
            require_current_database()
        except DatabaseError:
            return "stale"
        same_controls = self._analyzed_params == self._current_load_params()
        same_configuration = self._analyzed_load_configuration == self._load_configuration
        return "current" if same_controls and same_configuration else "stale"

    def _stale_suffix(self) -> str:
        if self._analysis_state() == "stale":
            return "   ⚠ STALE: inputs changed since this run"
        return ""

    def _update_stale_state(self) -> None:
        refresh_workspace = getattr(self, "_refresh_workspace_status", None)
        if refresh_workspace is not None:
            refresh_workspace()
        # Refresh the Validation banner and the results status.
        state = self._analysis_state()
        if state == "stale" and self._current_result_label is not None:
            self._invalidate_result_display()
        sheet = getattr(self, "_result_sheet", None)
        if sheet is not None and sheet.isVisible():
            sheet.refresh_if_changed()
        results = self.analysis_results or []
        residuals = [abs(result.equilibrium_error) for result in results]
        max_residual = max(residuals) if residuals else None
        benchmarks = list(getattr(self, "_benchmark_rows", []))
        benchmarks_ok = bool(benchmarks) and all(row.get("ok") for row in benchmarks)
        passed = sum(1 for row in benchmarks if row.get("ok"))

        if state == "none":
            banner, banner_kind = (
                "Run analysis [R] to check equilibrium and stability.",
                "neutral",
            )
        elif state == "stale":
            banner, banner_kind = (
                "⚠ Results are STALE — model data or load parameters changed. "
                "Reopen edited databases from Model Data, or run analysis for load changes.",
                "warn",
            )
        else:
            if max_residual > VALIDATION_RESIDUAL_CRITICAL or not benchmarks_ok:
                verdict, banner_kind = "FAIL", "fail"
            elif max_residual > VALIDATION_RESIDUAL_TOL:
                verdict, banner_kind = "WARNING", "warn"
            else:
                verdict, banner_kind = "PASS", "pass"
            banner = (
                f"{verdict} — max equilibrium residual {max_residual:.2e} kN "
                f"(limit {VALIDATION_RESIDUAL_TOL:.0e}) · {len(results)} load cases "
                f"solved · benchmarks {passed}/{len(benchmarks)} pass"
            )
        if hasattr(self, "validation_banner"):
            self.validation_banner.setText(banner)
            self.validation_banner.setStyleSheet(_banner_style(banner_kind))
        if (
            state != "none"
            and self._current_result_label
            and hasattr(self, "results_status")
        ):
            self.results_status.setText(
                f"Results for: {self._current_result_label}{self._stale_suffix()}"
            )

    def _refresh_benchmarks(self) -> None:
        if not hasattr(self, "benchmark_table"):
            return
        self._benchmark_rows = collect_benchmark_rows()
        self._populate_benchmark_table()
        self._update_stale_state()

    def _populate_benchmark_table(self):
        rows = self._benchmark_rows
        system = getattr(self, "unit_system", METRIC)
        unit = display_unit("m", system)
        for column, label in enumerate(("Reference", "Computed", "Abs. Error"), start=1):
            self.benchmark_table.setHorizontalHeaderItem(column, QTableWidgetItem(f"{label} ({unit})"))
        self.benchmark_table.setRowCount(len(rows))
        nan = float("nan")
        for index, row in enumerate(rows):
            if row.get("error"):
                cells = (str(row["benchmark"]), "—", "—", "—", "—", "ERROR")
                color, tooltip = "#C62828", row["error"]
            else:
                ok = row["ok"]
                cells = (
                    str(row["benchmark"]),
                    f"{display_value(row.get('reference_m', nan), 'm', system):.6g}",
                    f"{display_value(row.get('actual_m', nan), 'm', system):.6g}",
                    f"{display_value(row.get('absolute_error_m', nan), 'm', system):.3e}",
                    f"{row.get('relative_error_pct', nan):.3e}",
                    "✓ PASS" if ok else "✕ FAIL",
                )
                color = "#1B5E20" if ok else "#9B2020"
                tooltip = (
                    "Within tolerance."
                    if ok
                    else f"Relative error exceeds {BENCHMARK_REL_TOL_PCT:.0e} %."
                )
            for column, text in enumerate(cells):
                item = QTableWidgetItem(text)
                if 0 < column < len(cells) - 1:
                    item.setFont(spreadsheet_numeric_font())
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                if column == len(cells) - 1:
                    item.setForeground(QBrush(QColor(color)))
                    item.setToolTip(tooltip)
                elif column == 0:
                    item.setToolTip(text)
                self.benchmark_table.setItem(index, column, item)
    def _on_member_force_row_clicked(self, row: int, _column: int) -> None:
        item = self.member_force_table.item(row, 0)
        if item is None or not self._current_member_forces:
            return
        self.selected_member_combo.setCurrentText(item.text())
        self.results_pages.setCurrentIndex(2)

    def _clear_selected_member_panel(self, message: str) -> None:
        if not hasattr(self, "selected_member_table"):
            return
        self.selected_member_label.setText(message)
        self.selected_member_table.setRowCount(0)
        self.selected_member_table.hide()
        self.selected_member_canvas.hide()
        self.selected_member_figure.clear()
        self.selected_member_canvas.draw_idle()

    def _update_selected_member(self, member_id: str) -> None:
        if not hasattr(self, "selected_member_table"):
            return
        text = (member_id or "").strip()
        if not text or text == _SELECTED_MEMBER_PLACEHOLDER:
            self._clear_selected_member_panel(
                "Pick a member (or click a row above) to see its end forces and diagrams."
            )
            return
        forces = self._current_member_forces
        profiles = self._current_member_diagrams
        if not forces or not profiles:
            self._clear_selected_member_panel("Run an analysis first, then select a member.")
            return
        key = next((name for name in forces if name.casefold() == text.casefold()), None)
        if key is None or key not in profiles:
            example = next(iter(forces))
            self._clear_selected_member_panel(
                f"No member named '{text}'. Type a full member ID such as {example}."
            )
            return
        profile = profiles[key]
        ends = member_end_forces(profile)
        node_i, node_j = next((ni, nj) for name, ni, nj in MEMBERS if name == key)
        kind = member_type(key, node_i, node_j)
        axial, shear, moment = forces[key]
        system = getattr(self, "unit_system", METRIC)
        self.selected_member_label.setText(
            f"Member {key} ({kind}), nodes N{node_i} → N{node_j}.  Envelope over the "
            f"span: max |N| {self._quantity(axial, 'kN', '+.3f')} · max V "
            f"{self._quantity(shear, 'kN', '.3f')} · max M "
            f"{self._quantity(moment, 'kN·m', '.3f')}.  Result for: {self._current_result_label}"
            f"{self._stale_suffix()}"
        )
        self.selected_member_table.show()
        self.selected_member_canvas.show()
        self.selected_member_table.setRowCount(2)
        for row, (end_key, node_id) in enumerate((("i", node_i), ("j", node_j))):
            values = ends[end_key]
            cells = (f"{end_key}  (N{node_id})",) + tuple(
                f"{display_value(values[name], 'kN' if name in ('N', 'Vy', 'Vz') else 'kN·m', system):+.3f}"
                for name in ("N", "Vy", "Vz", "My", "Mz", "T") if name in values
            )
            for column, cell in enumerate(cells):
                self.selected_member_table.setItem(row, column, self._result_table_item(cell, column))
        draw_member_diagrams(self.selected_member_figure, key, profile, kind, system=system)
        self.selected_member_canvas.draw_idle()

    def _selected_analysis_data(self, identity=None):
        if identity is None:
            case, combo = self._current()
        else:
            kind, key = identity
            case = next((item for item in self.model.load_cases
                         if kind == "case" and item.id == key), None)
            combo = next((item for item, *_ in self.combination_analysis
                          if kind == "combination" and item.id == key), None)
            if case is None and combo is None:
                raise ValueError("The selected scenario was not executed.")
        if case is not None:
            result = self.results_by_case.get(case.id)
            if result is None:
                raise ValueError(f"No analysis result is available for {case.name}.")
            return result.displacements, result.reactions, {case.id: 1.0}, case.name

        if combo.id not in self.model.selected_combination_ids:
            raise ValueError(f"Combination {combo.id} was not selected for execution.")
        _, displacements = self.model.solve_combination(combo)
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

    def _member_force_results(self, displacements, factors, *, members=None):
        selected = MEMBERS if members is None else [record for record in MEMBERS if record[0] in members]
        case_by_id = {case.id: case for case in self.model.load_cases}
        member_loads = {member: np.zeros(12) for member, _, _ in selected}
        member_uniform_loads = {
            member: np.zeros(3) for member, _, _ in selected
        }
        member_point_loads = {member: [] for member, _, _ in selected}
        transforms = {
            member: element_stiffness_global(member)[1]
            for member, _, _ in selected
        }
        for case_id, factor in factors.items():
            if abs(factor) < 1e-12:
                continue
            case = case_by_id[case_id]
            if case.self_weight:
                direction = np.zeros(3)
                direction[{"X": 0, "Y": 1, "Z": 2}[case.self_weight.direction]] = 1.0
                for member, ni, nj in selected:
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
                if load.member_id not in member_loads:
                    continue
                member_loads[load.member_id] += (
                    factor * equivalent_nodal_forces_distributed(load.member_id, load)
                )
                member_uniform_loads[load.member_id] += (
                    factor
                    * transforms[load.member_id][:3, :3]
                    @ (np.asarray(DIRECTIONS[load.direction]) * load.magnitude)
                )
            for load in case.point_loads:
                if load.member_id not in member_loads:
                    continue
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
                    if member in member_loads:
                        member_loads[member] += factor * thermal_load_vector(
                            member, load.temperature_change,
                        )

        envelopes = {}
        diagrams = {}
        for member, ni, nj in selected:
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
            profile = station_forces_for_member(
                member, end_forces, length, member_uniform_loads[member], point_loads,
                critical=True, exact_sides=True,
            )
            station_values = profile["stations_m"]
            axial_values = profile["axial_kN"]
            shear_y_values = profile["shear_y_kN"]
            shear_z_values = profile["shear_z_kN"]
            moment_y_values = profile["moment_y_kNm"]
            moment_z_values = profile["moment_z_kNm"]
            shear_values = np.hypot(shear_y_values, shear_z_values)
            moment_values = np.hypot(moment_y_values, moment_z_values)
            envelopes[member] = (
                max(axial_values, key=abs),
                max(shear_values),
                max(moment_values),
            )
            local_axes_global = transform[:3, :3].T
            props = member_properties(member)
            translation = interpolate_member_translation(
                local_u, length, station_values, transform[:3, :3],
                rigidities=(props["E"] * props["A"], props["E"] * props["Ix"],
                            props["E"] * props["Iy"]),
                uniform=member_uniform_loads[member], points=point_loads,
            )
            diagrams[member] = {
                "stations": station_values,
                "station_side": profile["station_side"],
                "force_inputs": (member, end_forces, length, member_uniform_loads[member], point_loads),
                **translation,
                "length": length,
                "axial": axial_values,
                "shear_y": shear_y_values,
                "shear_z": shear_z_values,
                "moment_y": moment_y_values,
                "moment_z": moment_z_values,
                "torsion": profile["torsion_kNm"],
                "local_y": local_axes_global[:, 1],
                "local_z": local_axes_global[:, 2],
            }
        return envelopes, diagrams

    @staticmethod
    def _result_table_item(text, column):
        item = QTableWidgetItem(text)
        if column:
            item.setFont(spreadsheet_numeric_font())
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        return item

    def _refresh_results_view(self) -> None:
        self.results_pages.hide()
        self.result_member_controls.hide()
        self.reaction_table.setRowCount(0)
        self.member_force_table.setRowCount(0)
        state = self._analysis_state()
        if state != "current":
            note = ("Inputs changed. Run analysis again." if state == "stale"
                    else "Run an analysis to view results.")
            self.results_status.setText(note)
            self._current_member_forces = None
            self._current_member_diagrams = None
            self._current_reactions = None
            self._current_displacements = None
            self._current_result_label = None
            self.export_results_button.setEnabled(False)
            if hasattr(self, "results_view_settings_button"):
                self.results_view_settings_button.setEnabled(False)
            self._results_dirty = False
            self._clear_selected_member_panel(
                "Run an analysis, then pick a member (or click a row above)."
            )
            return

        try:
            displacements, reactions, factors, label = self._selected_analysis_data()
            cache_key = tuple(factors.items())
            member_forces = self._member_force_envelope_cache.get(cache_key)
            member_diagrams = self._member_force_diagram_cache.get(cache_key)
            if member_forces is None or member_diagrams is None:
                member_forces, member_diagrams = self._member_force_results(
                    displacements, factors
                )
                self._member_force_envelope_cache[cache_key] = member_forces
                self._member_force_diagram_cache[cache_key] = member_diagrams
        except (KeyError, ValueError, np.linalg.LinAlgError) as exc:
            self.results_status.setText(f"Could not display results: {exc}")
            self._clear_selected_member_panel("Results are not available for this selection.")
            self._current_member_forces = None
            self._current_member_diagrams = None
            self._current_reactions = None
            self._current_displacements = None
            self._current_result_label = None
            self.export_results_button.setEnabled(False)
            if hasattr(self, "results_view_settings_button"):
                self.results_view_settings_button.setEnabled(False)
            self._results_dirty = False
            return

        self._current_member_forces = member_forces
        self._current_member_diagrams = member_diagrams
        self._current_reactions = reactions
        self._current_displacements = displacements
        self._current_result_label = label
        system = getattr(self, "unit_system", METRIC)
        case, combo = self._current()
        scenario_key = f"Case {case.id}" if case is not None else f"Combination {combo.id}"
        self.results_status.setText(f"{scenario_key}: {label}{self._stale_suffix()}")
        self.reaction_table.setRowCount(len(reactions))
        show_moments = self.reaction_table.columnCount() == 7
        for row, (node_id, reaction) in enumerate(sorted(reactions.items())):
            values = (f"N{node_id}", *(f"{display_value(value, 'kN', system):.3f}" for value in reaction))
            if show_moments:
                moment = sum((factor * self.results_by_case[case_id].reaction_moments.get(
                    node_id, np.zeros(3)) for case_id, factor in factors.items()), start=np.zeros(3))
                values += tuple(f"{display_value(value, 'kN·m', system):.3f}" for value in moment)
            for column, value in enumerate(values):
                self.reaction_table.setItem(
                    row, column, self._result_table_item(value, column)
                )
        ordered_forces = sorted(
            member_forces.items(),
            key=lambda item: abs(item[1][0]),
            reverse=True,
        )
        self.member_force_table.setRowCount(len(ordered_forces))
        for row, (member, (axial, shear, moment)) in enumerate(ordered_forces):
            values = (member, f"{display_value(axial, 'kN', system):+.3f}",
                      f"{display_value(shear, 'kN', system):.3f}",
                      f"{display_value(moment, 'kN·m', system):.3f}")
            for column, value in enumerate(values):
                self.member_force_table.setItem(
                    row, column, self._result_table_item(value, column)
                )
        self.results_pages.show()
        self.result_member_controls.setVisible(self.results_pages.currentIndex() >= 2)
        self.export_results_button.setEnabled(True)
        if hasattr(self, "results_view_settings_button"):
            self.results_view_settings_button.setEnabled(True)
        current_member = self._selected if isinstance(self._selected, str) else self.selected_member_combo.currentText()
        self.selected_member_combo.blockSignals(True)
        self.selected_member_combo.clear()
        self.selected_member_combo.addItem(_SELECTED_MEMBER_PLACEHOLDER)
        self.selected_member_combo.addItems(
            sorted(member_forces.keys(), key=_natural_member_key)
        )
        restored = self.selected_member_combo.findText(current_member)
        if restored >= 0:
            self.selected_member_combo.setCurrentIndex(restored)
        self.selected_member_combo.blockSignals(False)
        self._update_selected_member(self.selected_member_combo.currentText())
        self._results_dirty = False
        if isinstance(self._selected, str):
            self._show_detail(self._selected)

    def _export_results_csv(self) -> None:
        try:
            require_current_database()
        except DatabaseError as error:
            QMessageBox.warning(self, "Model data changed", str(error))
            self._update_stale_state()
            return
        if self._analysis_state() != "current":
            QMessageBox.information(
                self, "No results", "Run an analysis before exporting results."
            )
            return
        try:
            OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        except (OSError, ValueError) as exc:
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
            provenance = self._selected_result_metadata()
            if self._results_dirty or self._current_member_forces is None or self._current_reactions is None:
                self._refresh_results_view()
            if self._current_member_diagrams is None or self._current_reactions is None:
                raise ValueError("No recovered response is available for the selected scenario.")
            from bridge_reports import write_torsional_properties_csv
            from result_publication import publish_result_files

            path = Path(file_path)
            metadata_path = path.with_name(path.stem + ".torsion.csv")
            station_path = path.with_name(path.stem + ".stations.csv")
            nodal_path = path.with_name(path.stem + ".nodes-results.csv")
            end_path = path.with_name(path.stem + ".member-ends.csv")
            publish_result_files(
                {
                    path: self._write_results_csv,
                    metadata_path: lambda target: write_torsional_properties_csv(target, self.model.torsion_sections),
                    station_path: self._write_station_results_csv,
                    nodal_path: self._write_nodal_results_csv,
                    end_path: self._write_member_end_actions_csv,
                },
                ensure_current=lambda: self._selected_result_metadata() == provenance,
            )
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "CSV export failed", str(exc))
            return
        QMessageBox.information(self, "CSV export complete",
                                f"Saved results to:\n{file_path}\nTorsional properties:\n{metadata_path}\nMember stations:\n{station_path}\nNodal results:\n{nodal_path}\nMember end actions:\n{end_path}")

    def _selected_result_metadata(self, identity=None):
        import json

        if self._analysis_state() != "current":
            raise ValueError("Run analysis before exporting current results.")
        if identity is None:
            case, combo = self._current()
            identity = ("case", case.id) if case is not None else ("combination", combo.id)
        key = identity
        scenarios = self._result_scenarios()
        if key not in scenarios:
            raise ValueError("The selected scenario was not executed.")
        name, _, factors = scenarios[key]
        return {"scenario_type": key[0], "scenario_id": key[1], "scenario_name": name,
                "factors": json.dumps(factors, sort_keys=True), "executed": True,
                **self._result_provenance()}

    def _open_result_spreadsheet(self, kind):
        from result_spreadsheet import ResultSpreadsheet

        if self._analysis_state() != "current":
            self.statusBar().showMessage("Run analysis before opening result spreadsheets.")
            return
        dialog = getattr(self, "_result_sheet", None)
        if dialog is None:
            dialog = self._result_sheet = ResultSpreadsheet(self)
            from detail_dialogs import attach_member_menu
            attach_member_menu(dialog.table, self, lambda index:
                dialog.rows.rows[dialog.proxy.mapToSource(index).row()][0] if dialog._require_current() else None)
        from PyQt6.QtCore import QSignalBlocker

        with QSignalBlocker(dialog.kind), QSignalBlocker(dialog.member):
            dialog.kind.setCurrentText(kind)
            if isinstance(self._selected, str):
                dialog.member.setCurrentText(self._selected)
        dialog.reload()
        dialog.sync_entity(self._selected)
        dialog.show()
        dialog.raise_()

    def _write_member_end_actions_csv(self, path):
        self._check_export_path(path)
        metadata = self._selected_result_metadata()
        with open(path, "w", newline="", encoding="utf-8") as output:
            writer = csv.writer(output)
            write = write_quantities(writer, ("member_id", "end", "N_kN", "Vy_kN", "Vz_kN",
                                     "T_kNm", "My_kNm", "Mz_kNm", *metadata),
                                     getattr(self, "unit_system", METRIC))
            for member, profile in sorted(self._current_member_diagrams.items()):
                ends = profile["force_inputs"][1]
                for label, row in (("i", ends[:6]), ("j", ends[6:])):
                    write((member, label, *row, *metadata.values()))

    def _write_nodal_results_csv(self, path):
        self._check_export_path(path)
        metadata = self._selected_result_metadata()
        case, combo = self._current()
        kind, scenario = ("case", case) if case is not None else ("combination", combo)
        factors = {case.id: 1.0} if case is not None else combo.factors
        with open(path, "w", newline="", encoding="utf-8") as output:
            writer = csv.writer(output)
            write = write_quantities(writer, ("scenario_type", "scenario_id", "scenario_name", "node_id",
                                     "UX_m", "UY_m", "UZ_m", "RX_rad", "RY_rad", "RZ_rad",
                                     "translation_m", "FX_kN", "FY_kN", "FZ_kN",
                                     "MX_kNm", "MY_kNm", "MZ_kNm", *list(metadata)[3:]),
                                     getattr(self, "unit_system", METRIC))
            for node in sorted(NODES):
                equations = (self.model.dof_map[node, label]
                             for label in ("DX", "DY", "DZ", "RX", "RY", "RZ"))
                u = [self._current_displacements[eq] if eq >= 0 else 0.0 for eq in equations]
                reactions = self._current_reactions.get(node)
                support = ()
                if reactions is not None:
                    moments = sum((factor * self.results_by_case[case_id].reaction_moments.get(
                        node, np.zeros(3)) for case_id, factor in factors.items()), start=np.zeros(3))
                    support = (*reactions, *moments)
                write((kind, scenario.id, scenario.name, node, *u,
                       np.linalg.norm(u[:3]), *(support or ("",) * 6), *list(metadata.values())[3:]))

    def _write_station_results_csv(self, path):
        self._check_export_path(path)
        metadata = self._selected_result_metadata()
        components = ("axial", "shear_y", "shear_z", "torsion", "moment_y", "moment_z")
        with open(path, "w", newline="", encoding="utf-8") as output:
            writer = csv.writer(output)
            case, combo = self._current()
            kind, scenario = ("case", case) if case is not None else ("combination", combo)
            write = write_quantities(writer, ("scenario_type", "scenario_id", "scenario", "member_id",
                                     "station_m", "station_side", "N_kN", "Vy_kN", "Vz_kN",
                                     "T_kNm", "My_kNm", "Mz_kNm", *list(metadata)[3:]),
                                     getattr(self, "unit_system", METRIC))
            for member, profile in sorted(self._current_member_diagrams.items()):
                for row in zip(profile["stations"], profile["station_side"], *(profile[key] for key in components),
                               strict=True):
                    write((kind, scenario.id, scenario.name, member, *row, *list(metadata.values())[3:]))

    @staticmethod
    def _check_export_path(filename):
        from project_workspace import check_export_destination

        check_export_destination(filename)

    def _write_results_csv(self, file_path: str) -> None:
        SolverApp._check_export_path(file_path)
        system = getattr(self, "unit_system", METRIC)
        with open(file_path, "w", newline="", encoding="utf-8") as output:
            writer = csv.writer(output)
            writer.writerow(
                (
                    "Result for",
                    self._current_result_label or "",
                )
            )
            write = write_quantities(
                writer, (
                    "Type",
                    "ID",
                    "Rx (kN)",
                    "Ry (kN)",
                    "Rz (kN)",
                    "Axial N (kN)",
                    "Shear V (kN)",
                    "Moment M (kN.m)",
                ), system
            )
            for node_id, reaction in sorted(self._current_reactions.items()):
                write(
                    ("Reaction", f"N{node_id}", *[f"{value:.6f}" if system == METRIC else value for value in reaction],
                     *(("", "", "") if system == ENGLISH else ()))
                )
            for member, (axial, shear, moment) in sorted(
                self._current_member_forces.items()
            ):
                write(
                    (
                        "Member",
                        member,
                        "",
                        "",
                        "",
                        f"{axial:.6f}" if system == METRIC else axial,
                        f"{shear:.6f}" if system == METRIC else shear,
                        f"{moment:.6f}" if system == METRIC else moment,
                    )
                )

    def _build_model_tab(self) -> None:
        layout = QVBoxLayout(self.tab_model)
        toolbar = QFrame(self.tab_model)
        toolbar.setObjectName("ModelToolbar")
        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setContentsMargins(8, 2, 8, 2)
        toolbar_layout.setSpacing(5)
        tool_style = (
            f"QToolButton {{ background: palette(button); color: palette(button-text); "
            f"border: 1px solid {C_EDGE}; border-radius: 4px; "
            "padding: 3px 8px; }"
            f"QToolButton:hover {{ background: {MOSS_GREEN}; color: black; "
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

        for label, callback in (
            ("Zoom In", lambda: self._apply_zoom(1.25, "model")),
            ("Zoom Out", lambda: self._apply_zoom(1.0 / 1.25, "model")),
            ("Zoom Extents", lambda: self._fit_view("model")),
        ):
            button = QToolButton(toolbar)
            button.setText(label)
            button.setFixedHeight(28)
            button.setStyleSheet(tool_style)
            button.clicked.connect(callback)
            toolbar_layout.addWidget(button)
        self.zoom_box_button = QToolButton(toolbar)
        self.zoom_box_button.setText("Zoom Box")
        self.zoom_box_button.setCheckable(True)
        self.zoom_box_button.setFixedHeight(28)
        self.zoom_box_button.setStyleSheet(tool_style)
        self.zoom_box_button.setToolTip("Drag a rectangle to zoom to that area")
        self.zoom_box_button.toggled.connect(self._set_model_zoom_box_mode)
        toolbar_layout.addWidget(self.zoom_box_button)
        self.model_view_settings_button = QToolButton(toolbar)
        self.model_view_settings_button.setText("Model View Settings")
        self.model_view_settings_button.setFixedHeight(28)
        self.model_view_settings_button.setStyleSheet(tool_style)
        self.model_view_settings_button.clicked.connect(
            self._open_model_view_settings
        )
        toolbar_layout.addWidget(self.model_view_settings_button)
        self.results_view_settings_button = QToolButton(toolbar)
        self.results_view_settings_button.setText("Results View Settings")
        self.results_view_settings_button.setFixedHeight(28)
        self.results_view_settings_button.setStyleSheet(tool_style)
        self.results_view_settings_button.setEnabled(False)
        self.results_view_settings_button.clicked.connect(
            self._open_results_view_settings
        )
        toolbar_layout.addWidget(self.results_view_settings_button)
        self.model_overview_button = QToolButton(toolbar)
        self.model_overview_button.setText("Overview")
        self.model_overview_button.setCheckable(True)
        self.model_overview_button.setChecked(False)
        self.model_overview_button.setFixedHeight(28)
        self.model_overview_button.setStyleSheet(tool_style)
        self.model_overview_button.setToolTip(
            "Show a full-bridge overview while zoomed or panned"
        )
        self.model_overview_button.toggled.connect(
            self._set_model_overview_enabled
        )
        toolbar_layout.addWidget(self.model_overview_button)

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
        self.quick_find_edit = QLineEdit(toolbar)
        self.quick_find_edit.setPlaceholderText("Quick Find: M12 or N5")
        self.quick_find_edit.setFixedWidth(170)
        self.quick_find_edit.setToolTip(
            "Type a member (M12 or just 12) or node (N5) and press Enter. "
            "Several IDs may be separated by commas; the first one is selected."
        )
        self.quick_find_edit.returnPressed.connect(self._quick_find)
        toolbar_layout.addWidget(self.quick_find_edit)
        self.quick_find_status = QLabel("")
        self.quick_find_status.setStyleSheet("font-size: 8pt;")
        toolbar_layout.addWidget(self.quick_find_status)
        toolbar_layout.addStretch(1)
        scroll = QScrollArea(self.tab_model)
        scroll.setWidgetResizable(True)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        # Compact the existing Model controls. Preserve button instances and callbacks.
        from engineering_icons import engineering_icon

        glyphs = ("axes", "rotate", "pan", "zoom-in", "zoom-out", "fit", "zoom-box",
                  "projection", "moment", "visibility", "labels", "export", "select")
        tools = [toolbar_layout.itemAt(i).widget() for i in range(toolbar_layout.count())]
        for button, glyph in zip((item for item in tools if isinstance(item, QToolButton)), glyphs, strict=True):
            if not button.toolTip():
                button.setToolTip(button.text())
            button.setIcon(engineering_icon(glyph))
            button.setIconSize(QSize(18, 18))
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
            button.setStyleSheet(tool_style.replace("3px 8px", "3px"))
        self.quick_find_edit.setFixedWidth(122)
        toolbar.setMinimumWidth(toolbar_layout.sizeHint().width())
        scroll.setWidget(toolbar)
        scroll.setFixedHeight(toolbar.sizeHint().height()
                              + scroll.horizontalScrollBar().sizeHint().height() + 4)
        layout.addWidget(scroll)

        split = QSplitter(Qt.Orientation.Horizontal, self.tab_model)
        detail_card, detail_layout = self._card("Selected Entity")
        self.model_detail_card = detail_card
        self.copy_model_detail_button = QPushButton("Copy Detail")
        self.copy_model_detail_button.clicked.connect(self._copy_model_detail)
        self.copy_model_detail_button.setIcon(engineering_icon("copy"))
        detail_layout.addWidget(self.copy_model_detail_button, alignment=Qt.AlignmentFlag.AlignLeft)
        self.detail = QTextEdit()
        self.detail.setFontFamily(NUMERIC_FONT)
        self.detail.setReadOnly(True)
        self.detail.setFontFamily("Segoe UI")
        self.detail.setPlainText("No Entity Selected\n\nSelect a model entity to view its properties.")
        self.detail.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.detail.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        detail_layout.addWidget(self.detail, 1)
        self._add_row_navigation(detail_layout, self.detail, ("Previous", "Next"))
        split.addWidget(detail_card)
        split.widget(0).setMinimumWidth(280)
        split.widget(0).setMaximumWidth(400)

        self.model_figure = Figure(figsize=(8.4, 7.2), facecolor=C_BG)
        self.model_axes = self.model_figure.add_axes(
            [0.0, 0.0, 1.0, 1.0], projection="3d",
        )
        self.model_overview_axes = self.model_figure.add_axes(
            [0.77, 0.72, 0.21, 0.25],
            projection="3d",
            label="model-overview",
        )
        self.model_overview_axes.set_visible(False)
        self.model_canvas = ViewerCanvas(
            self.model_figure,
            on_zoom=lambda factor: self._apply_zoom(factor, "model"),
            on_pan=lambda dx, dy: self._pan_view_pixels("model", dx, dy),
            on_rotate=lambda dx, dy: self._rotate_view("model", dx, dy),
            mode_getter=lambda: self._viewer_mode,
            on_reset=lambda: self._fit_view("model"),
            on_click=self._on_model_click,
            on_double_click=self._on_model_double_click,
            on_box_zoom=self._zoom_model_to_box,
            on_resize=None,
            parent=split,
            ignore_input_at=self._model_overview_ignore_input,
        )
        self.model_canvas.set_zoom_box_mode(self.zoom_box_button.isChecked())
        self.model_axes.view_init(elev=22, azim=-50)
        self.model_canvas.mpl_connect("motion_notify_event", self._on_model_hover)
        self.model_axes.mouse_init(rotate_btn=[], pan_btn=[], zoom_btn=[])
        self.model_overview_axes.mouse_init(rotate_btn=[], pan_btn=[], zoom_btn=[])
        self.model_canvas.mpl_connect(
            "draw_event", self._update_model_label_visibility
        )
        self.model_canvas.mpl_connect("draw_event", self._update_model_hit_cache)
        self._model_base_limits = None
        self._model_box_aspect = None
        self._model_fit_zoom = 0.9
        self._model_first_shown = False
        self.model_scroll = QScrollArea(split)
        self.model_scroll.setWidgetResizable(False)
        self.model_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.model_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.model_scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.model_scroll.setWidget(self.model_canvas)
        self.model_view_stack = QStackedWidget(split)
        self.model_view_stack.addWidget(self.model_scroll)
        self.model_view_stack.installEventFilter(self)
        self._renderer_widgets = {"Matplotlib": self.model_scroll}
        self._active_renderer = "Matplotlib"
        split.addWidget(self.model_view_stack)
        split.setStretchFactor(0, 0)
        split.setStretchFactor(1, 1)
        split.setSizes([320, 1000])
        layout.addWidget(split, 1)
        self.model_view_hint = QLabel(
            "Drag: rotate  |  Shift+drag: pan  |  Wheel / touchpad scroll: zoom  |  "
            "Double-click: fit all  |  F1: all controls",
            self.tab_model,
        )
        self.model_view_hint.setStyleSheet("font-size: 8pt;")
        self.model_view_summary = QLabel(self.tab_model)
        self.model_view_summary.setWordWrap(True)
        self.model_view_summary.setStyleSheet("font-size: 8pt;")
        self.model_load_legend = QLabel(self.tab_model)
        self.model_load_legend.setWordWrap(True)
        self.model_load_legend.setStyleSheet("font-size: 8pt;")
        layout.addWidget(self.model_load_legend)
        layout.addWidget(self.model_view_summary)
        self.model_view_hint.setText("Model — select a node or member. " + self.model_view_hint.text())
        layout.addWidget(self.model_view_hint)
        for name, key, callback in (
            ("Run Analysis", "R", self.run_analysis),
            ("Fullscreen", "F11", self._toggle_fullscreen),
        ):
            action = self._menu_action(name, key, callback)
            self.addAction(action)
            if name == "Run Analysis":
                self._run_analysis_action = action
        self._set_model_renderer(self.model_view_settings.renderer)
        if self._active_renderer == "OpenGL":
            self.redraw()
        self._draw_model()

    def _model_arrow_segments(self, *, include_loads=True):
        settings = self.model_view_settings
        arrows = []

        if include_loads and settings.show_load_arrows:
            case, combo = self._model_current_load()
            if case is not None:
                selected_cases = ((case, 1.0),)
                color_category = case.category
            elif combo is not None:
                cases_by_id = {
                    load_case.id: load_case for load_case in self.model.load_cases
                }
                selected_cases = tuple(
                    (cases_by_id[case_id], factor)
                    for case_id, factor in combo.factors.items()
                )
                color_category = None
            else:
                selected_cases = ()
                color_category = None

            if selected_cases:
                category_color = (
                    self.load_colors.get(color_category)
                    if settings.load_color_by_category and color_category is not None
                    else None
                )
                color_for = lambda default: category_color or default
                raw_loads = []
                thermal_arrows = []
                nodal_vectors = defaultdict(lambda: np.zeros(3, dtype=float))
                distributed_magnitudes = defaultdict(float)
                point_magnitudes = defaultdict(float)
                self_weight_vectors = defaultdict(
                    lambda: np.zeros(3, dtype=float)
                )
                member_ends = {
                    member_id: (node_i, node_j)
                    for member_id, node_i, node_j in MEMBERS
                }
                for load_case, factor in selected_cases:
                    for load in load_case.nodal_loads:
                        nodal_vectors[load.node_id] += factor * np.asarray(
                            (load.fx, load.fy, load.fz), dtype=float
                        )
                    for load in load_case.distributed_loads:
                        key = (load.member_id, load.direction)
                        distributed_magnitudes[key] += load.magnitude * factor
                    for load in load_case.point_loads:
                        key = (
                            load.member_id,
                            load.direction,
                            load.location,
                        )
                        point_magnitudes[key] += load.magnitude * factor
                    self_weight = getattr(load_case, "self_weight", None)
                    if self_weight:
                        gravity_axis = np.asarray(
                            {
                                "X": (1.0, 0.0, 0.0),
                                "Y": (0.0, 1.0, 0.0),
                                "Z": (0.0, 0.0, 1.0),
                            }[self_weight.direction],
                            dtype=float,
                        )
                        for member_id, _, _ in MEMBERS:
                            _, weight = self_weight_force(member_id, load_case)
                            self_weight_vectors[member_id] += (
                                gravity_axis
                                * weight
                                * self_weight.factor
                                * factor
                            )
                    for thermal_load in getattr(
                        load_case, "temperature_loads", ()
                    ):
                        temperature_change = thermal_load.temperature_change * factor
                        if abs(temperature_change) < 1e-12:
                            continue
                        thermal_color = (
                            "#C62828" if temperature_change > 0 else "#1565C0"
                        )
                        arrow_length = min(
                            _LOAD_VIEW_ARROW_LENGTH * 1.5,
                            _LOAD_VIEW_ARROW_MAX_LENGTH,
                        ) * settings.load_arrow_scale
                        for member_id in thermal_load.member_ids[::4]:
                            node_i, node_j = member_ends[member_id]
                            point_i = np.asarray(NODES[node_i], dtype=float)
                            point_j = np.asarray(NODES[node_j], dtype=float)
                            member_axis = point_j - point_i
                            member_axis /= np.linalg.norm(member_axis)
                            midpoint = (point_i + point_j) / 2.0
                            half_arrow = member_axis * (arrow_length / 2.0)
                            for sign in (-1.0, 1.0):
                                start = midpoint
                                end = midpoint + sign * half_arrow
                                thermal_arrows.append(
                                    (
                                        (start[0], start[2], start[1]),
                                        (end[0], end[2], end[1]),
                                        thermal_color,
                                    )
                                )

                for node_id, vector in nodal_vectors.items():
                    magnitude = float(np.linalg.norm(vector))
                    if magnitude <= 0.0:
                        continue
                    axis = int(np.argmax(np.abs(vector)))
                    direction = f"{'XYZ'[axis]}{'+' if vector[axis] > 0 else '-'}"
                    raw_loads.append(
                        (
                            np.asarray(NODES[node_id], dtype=float)
                            + vector / magnitude * 0.35,
                            vector,
                            "nodal",
                            color_for(DIR_COLOR[direction]),
                        )
                    )
                distributed_seen_on_member = defaultdict(int)
                for (member_id, direction), magnitude in (
                    distributed_magnitudes.items()
                ):
                    if magnitude == 0.0:
                        continue
                    node_i, node_j = member_ends[member_id]
                    point_i = np.asarray(NODES[node_i], dtype=float)
                    point_j = np.asarray(NODES[node_j], dtype=float)
                    member_vector = point_j - point_i
                    member_length = float(np.linalg.norm(member_vector))
                    member_axis = member_vector / member_length
                    load_axis = np.asarray(
                        {
                            "X": (1.0, 0.0, 0.0),
                            "Y": (0.0, 1.0, 0.0),
                            "Z": (0.0, 0.0, 1.0),
                        }[direction[0]],
                        dtype=float,
                    )
                    stack_index = distributed_seen_on_member[member_id]
                    distributed_seen_on_member[member_id] += 1
                    lateral = np.cross(member_axis, load_axis)
                    lateral_length = float(np.linalg.norm(lateral))
                    if lateral_length > 1e-6:
                        lateral = lateral / lateral_length * 0.30 * stack_index
                    else:
                        lateral = np.asarray((0.0, 0.0, 0.30 * stack_index))
                    if load_parallel_to_member(member_id, load_axis):
                        reference = np.eye(3)[
                            int(np.argmin(np.abs(member_axis)))
                        ]
                        gap = np.cross(member_axis, reference)
                        gap = gap / np.linalg.norm(gap) * BAND_GAP_M
                    else:
                        gap = np.asarray(DIRECTIONS[direction], dtype=float)
                        gap = gap / np.linalg.norm(gap) * BAND_GAP_M
                    vector = np.asarray(DIRECTIONS[direction], dtype=float) * magnitude
                    for station in np.linspace(
                        0.04,
                        0.96,
                        distributed_station_count(member_length),
                    ):
                        raw_loads.append(
                            (
                                point_i + member_vector * station + gap + lateral,
                                vector,
                                "distributed",
                                color_for(DIR_COLOR[direction]),
                            )
                        )
                for (member_id, direction, location), magnitude in (
                    point_magnitudes.items()
                ):
                    if magnitude == 0.0:
                        continue
                    node_i, node_j = member_ends[member_id]
                    point_i = np.asarray(NODES[node_i], dtype=float)
                    point_j = np.asarray(NODES[node_j], dtype=float)
                    vector = np.asarray(DIRECTIONS[direction], dtype=float) * magnitude
                    raw_loads.append(
                        (
                            point_i
                            + (point_j - point_i) * location
                            + np.asarray((0.0, -0.12, 0.0)),
                            vector,
                            "point",
                            color_for(DIR_COLOR[direction]),
                        )
                    )
                for member_id, vector in self_weight_vectors.items():
                    if np.linalg.norm(vector) <= 0.0:
                        continue
                    node_i, node_j = member_ends[member_id]
                    point_i = np.asarray(NODES[node_i], dtype=float)
                    point_j = np.asarray(NODES[node_j], dtype=float)
                    raw_loads.append(
                        (
                            (point_i + point_j) / 2.0,
                            vector,
                            "self_weight",
                            color_for(SW_COLOR),
                        )
                    )

                maxima = {}
                for _, vector, group, _color in raw_loads:
                    maxima[group] = max(
                        maxima.get(group, 0.0),
                        float(np.linalg.norm(vector)),
                    )
                for point, vector, group, color in raw_loads:
                    magnitude = float(np.linalg.norm(vector))
                    if magnitude <= 0.0:
                        continue
                    start = (point[0], point[2], point[1])
                    direction = np.asarray(
                        (vector[0], vector[2], vector[1]), dtype=float
                    ) / magnitude
                    if group == "self_weight":
                        length = min(
                            _LOAD_VIEW_ARROW_LENGTH * settings.load_arrow_scale,
                            _LOAD_VIEW_ARROW_MAX_LENGTH,
                        )
                    else:
                        length = float(
                            _scale_display_values(
                                np.asarray([magnitude]),
                                maxima[group],
                                _LOAD_VIEW_ARROW_LENGTH,
                                settings.load_arrow_scale,
                                _LOAD_VIEW_ARROW_MAX_LENGTH,
                            )[0]
                        )
                    arrows.append(
                        (start, tuple(np.asarray(start) + direction * length), color)
                    )
                arrows.extend(thermal_arrows)

        reactions = self._current_reactions or {}
        result_settings = self.__dict__.get("results_view_settings")
        selection = result_settings.reaction_component if result_settings is not None else "All"
        components = _reaction_components(selection)
        if settings.show_reaction_arrows and reactions and any(name.startswith("F") for name in components):
            mask = np.array([name in components for name in ("Fx", "Fy", "Fz")])
            forces = {node: np.asarray(values[:3], dtype=float) * mask for node, values in reactions.items()}
            maximum = max(float(np.linalg.norm(force)) for force in forces.values())
            for node_id, force in forces.items():
                magnitude = float(np.linalg.norm(force))
                if magnitude <= 0.0:
                    continue
                point = NODES[node_id]
                start = (point[0], point[2], point[1])
                direction = np.asarray(
                    (force[0], force[2], force[1]), dtype=float
                ) / magnitude
                length = float(
                    _scale_display_values(
                        np.asarray([magnitude]),
                        maximum,
                        _MODEL_CHARACTERISTIC_LENGTH * 0.08,
                        max_length=_MODEL_CHARACTERISTIC_LENGTH * 0.35,
                    )[0]
                )
                arrows.append(
                    (start, tuple(np.asarray(start) + direction * length), "#3478C8")
                )
        return arrows

    def _model_current_load(self):
        selection = self.model_view_settings.load_selection
        if selection == _FOLLOW_LOAD_TAB_SELECTION:
            return self._current()
        for kind, entry in self.entries:
            if selection != f"{kind}:{entry.id}":
                continue
            if kind == "Load Case":
                return entry, None
            return None, entry
        return self._current()

    def _add_model_label(
        self,
        ax,
        position,
        text: str,
        fontsize: float,
        priority: int,
        member_endpoints=None,
    ) -> None:
        position = tuple(float(value) for value in position)
        label = str(text)
        artist = ax.text(
            *position,
            label,
            color=C_TXT,
            fontsize=fontsize,
            ha="center",
            va="center",
            fontweight="bold",
            zorder=6,
            gid="fb_model_label",
        )
        self._model_text_labels.append((position, label))
        self._model_label_layout.append(
            (artist, position, label, fontsize, priority, member_endpoints)
        )

    def _update_model_label_visibility(self, event=None) -> None:
        if not self._model_label_layout or event is None:
            return
        if getattr(self.model_canvas, "_drag_opt_state", False):
            return
        renderer = event.renderer
        axes_bounds = self.model_axes.get_window_extent(renderer)
        overview_bounds = None
        if self.model_overview_axes.get_visible():
            overview_bounds = self.model_overview_axes.get_window_extent(renderer)

        candidates = sorted(
            self._model_label_layout,
            key=lambda item: (-item[4], -len(item[2])),
        )
        cell_size = 24.0
        occupied = {}
        accepted = []
        visibility = {}
        changed = False
        dpi_scale = self.model_figure.dpi / 72.0
        projection = self.model_axes.get_proj()
        for artist, position, text, fontsize, _, member_endpoints in candidates:
            x2d, y2d, _ = proj3d.proj_transform(
                *position, projection
            )
            pixel_x, pixel_y = self.model_axes.transData.transform((x2d, y2d))
            text_width = max(
                12.0,
                fontsize * 0.62 * len(text) * dpi_scale + 5.0,
            )
            text_height = fontsize * 1.35 * dpi_scale + 4.0
            angle = 0.0
            if member_endpoints is not None:
                projected_endpoints = []
                for endpoint in member_endpoints:
                    endpoint_x, endpoint_y, _ = proj3d.proj_transform(
                        *endpoint, projection
                    )
                    projected_endpoints.append(
                        self.model_axes.transData.transform(
                            (endpoint_x, endpoint_y)
                        )
                    )
                delta = projected_endpoints[1] - projected_endpoints[0]
                if np.linalg.norm(delta) > 1e-8:
                    angle = math.degrees(math.atan2(delta[1], delta[0]))
                    if angle > 90.0:
                        angle -= 180.0
                    elif angle < -90.0:
                        angle += 180.0
            if not math.isclose(
                float(artist.get_rotation()),
                angle,
                abs_tol=0.1,
            ):
                artist.set_rotation(angle)
                changed = True
            angle_radians = math.radians(angle)
            width = (
                abs(text_width * math.cos(angle_radians))
                + abs(text_height * math.sin(angle_radians))
            )
            height = (
                abs(text_width * math.sin(angle_radians))
                + abs(text_height * math.cos(angle_radians))
            )
            rectangle = (
                pixel_x - width / 2.0,
                pixel_y - height / 2.0,
                pixel_x + width / 2.0,
                pixel_y + height / 2.0,
            )
            visible = axes_bounds.contains(pixel_x, pixel_y)
            if visible and overview_bounds is not None:
                visible = not (
                    rectangle[0] < overview_bounds.x1
                    and rectangle[2] > overview_bounds.x0
                    and rectangle[1] < overview_bounds.y1
                    and rectangle[3] > overview_bounds.y0
                )
            cell_keys = []
            if visible:
                cell_keys = [
                    (column, row)
                    for column in range(
                        math.floor(rectangle[0] / cell_size),
                        math.floor(rectangle[2] / cell_size) + 1,
                    )
                    for row in range(
                        math.floor(rectangle[1] / cell_size),
                        math.floor(rectangle[3] / cell_size) + 1,
                    )
                ]
                seen = set()
                for key in cell_keys:
                    for index in occupied.get(key, ()):
                        if index in seen:
                            continue
                        seen.add(index)
                        other = accepted[index]
                        if (
                            rectangle[0] - 2.0 < other[2]
                            and rectangle[2] + 2.0 > other[0]
                            and rectangle[1] - 2.0 < other[3]
                            and rectangle[3] + 2.0 > other[1]
                        ):
                            visible = False
                            break
                    if not visible:
                        break
            if visible and len(accepted) >= 400:
                visible = False
            if visible:
                index = len(accepted)
                accepted.append(rectangle)
                for key in cell_keys:
                    occupied.setdefault(key, []).append(index)
            visibility[artist] = visible

        for artist, visible in visibility.items():
            if artist.get_visible() != visible:
                artist.set_visible(visible)
                changed = True
        self._model_text_labels = [
            (position, text)
            for artist, position, text, _, _, _
            in self._model_label_layout
            if visibility.get(artist, False)
        ]
        if changed and self._active_renderer == "Matplotlib":
            self.model_canvas.draw_idle()

    def _draw_force_diagram(self, ax):
        settings = self.results_view_settings
        profiles = self._current_member_diagrams
        self._display_force_diagram_segments = {}
        self._display_force_diagram_surfaces = ()
        component_options = {
            "Axial": ("axial", "local_y", "kN"),
            "Shear Local Y": ("shear_y", "local_y", "kN"),
            "Shear Local Z": ("shear_z", "local_z", "kN"),
            "Moment Local Y": ("moment_y", "local_z", "kN.m"),
            "Moment Local Z": ("moment_z", "local_y", "kN.m"),
            "Torsion Local X": ("torsion", "local_y", "kN.m"),
        }
        selected = component_options.get(settings.diagram)
        if not profiles or selected is None:
            return []

        component, offset_name, unit = selected
        maximum = max(
            (
                float(np.max(np.abs(profile[component])))
                for profile in profiles.values()
            ),
            default=0.0,
        )
        if maximum <= 1e-12:
            return []

        polygons = []
        polygon_colors = []
        diagram_segments = []
        diagram_segments_by_color = {
            "#C62828": [],
            "#2878B5": [],
            "#8A8A8A": [],
        }
        segment_colors = []
        critical_members = []
        diagram_points = []
        for member, node_i, node_j in MEMBERS:
            profile = profiles.get(member)
            if profile is None:
                continue
            length = profile["length"]
            values = profile[component]
            start = np.asarray(_pt(NODES[node_i]), dtype=float)
            end = np.asarray(_pt(NODES[node_j]), dtype=float)
            base_points = start + np.outer(profile["stations"] / length, end - start)
            offset_direction = np.asarray(_vec(profile[offset_name]), dtype=float)
            offset_direction /= max(np.linalg.norm(offset_direction), 1e-12)
            offsets = _scale_display_values(
                values,
                maximum,
                length * 0.12,
                settings.diagram_scale,
                length * 0.35,
            )
            shifted_points = base_points + np.outer(
                offsets,
                offset_direction,
            )
            diagram_points.extend(tuple(point) for point in shifted_points)

            for index in range(len(values) - 1):
                sign_value = float((values[index] + values[index + 1]) / 2.0)
                color = (
                    "#C62828"
                    if sign_value > 1e-12
                    else "#2878B5"
                    if sign_value < -1e-12
                    else "#8A8A8A"
                )
                polygons.append(
                    (
                        base_points[index],
                        base_points[index + 1],
                        shifted_points[index + 1],
                        shifted_points[index],
                    )
                )
                polygon_colors.append(color)
                diagram_segments.append(
                    (shifted_points[index], shifted_points[index + 1])
                )
                diagram_segments_by_color[color].append(
                    (shifted_points[index], shifted_points[index + 1])
                )
                segment_colors.append(color)

            peak_index = int(np.argmax(np.abs(values)))
            critical_members.append(
                (
                    float(abs(values[peak_index])),
                    member,
                    float(values[peak_index]),
                    tuple(shifted_points[peak_index]),
                )
            )

        self._display_force_diagram_segments = diagram_segments_by_color
        self._display_force_diagram_surfaces = (polygons, polygon_colors)
        alpha = 1.0 - settings.transparency / 100.0
        fill_collection = Poly3DCollection(
            polygons,
            facecolors=polygon_colors,
            edgecolors="none",
            alpha=alpha,
            zorder=4,
        )
        fill_collection.set_gid("fb_force_diagram_fill")
        ax.add_collection3d(fill_collection)
        line_collection = Line3DCollection(
            diagram_segments,
            colors=segment_colors,
            linewidths=1.15,
            alpha=alpha,
            zorder=5,
        )
        line_collection.set_gid("fb_force_diagram")
        ax.add_collection3d(line_collection)

        if settings.show_magnitudes:
            critical_members.sort(reverse=True, key=lambda item: item[0])
            labels = critical_members[:18]
            if isinstance(self._selected, str):
                selected_label = next(
                    (item for item in critical_members if item[1] == self._selected),
                    None,
                )
                if selected_label is not None and selected_label not in labels:
                    labels.append(selected_label)
            member_endpoints = {
                member: (_pt(NODES[node_i]), _pt(NODES[node_j]))
                for member, node_i, node_j in MEMBERS
            }
            for _, member, value, position in labels:
                self._add_model_label(
                    ax,
                    position,
                    f"{member} {value:+.{settings.decimal_places}f} {unit}",
                    fontsize=7,
                    priority=7 if member == self._selected else 3,
                    member_endpoints=member_endpoints[member],
                )
        return diagram_points

    def _draw_model(self, *_args) -> None:
        self._model_view_notes = []
        if self.analysis_results is not None and self._results_dirty:
            self._refresh_results_view()
        ax = self.model_axes
        elev, azim = ax.elev, ax.azim
        settings = self._presentation_settings()
        self._model_text_labels = []
        self._model_label_layout = []
        ax.clear()
        self._model_selection_artist = None
        ax.set_position([0, 0, 1, 1])
        ax.mouse_init(rotate_btn=[], pan_btn=[], zoom_btn=[])
        ax.set_facecolor(settings.background_color)
        member_alpha = 1.0 - settings.transparency / 100.0
        for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
            pane.set_facecolor(settings.background_color)
            pane.set_alpha(1.0)
            pane.set_edgecolor(C_BG)
        _draw_structure(
            ax,
            self.model,
            show_ids=False,
            show_grid=settings.grid,
            member_colors=dict(zip((member for member, _, _ in MEMBERS),
                                   self._model_member_colors(), strict=True)),
            show_context=self._show_visual_context[self._model_presentation],
            emphasize_context=True,
        )
        context_faces = self._architectural_context_faces()
        if context_faces:
            surfaces = Poly3DCollection(context_faces, facecolors="#A79576", edgecolors="none", zorder=2)
            surfaces.set_gid("fb_visual_context")
            ax.add_collection3d(surfaces)
        section_faces = _catalog_member_faces(settings) if self._model_presentation == "Structural" else {}
        if settings.display_mode == "Rendered":
            _draw_rendered_member_mesh(
                ax,
                settings,
                self._model_member_colors(),
                section_faces=section_faces,
                radii=self._architectural_member_radii() if self._model_presentation == "Architectural" else (),
            )
        _apply_model_artist_settings(ax, settings)
        if settings.show_nodes:
            # Explicitly order the analytical marker layer above shaded members.
            ax.computed_zorder = False
            for artist in ax.collections:
                if artist.get_gid() == "fb_nodes":
                    artist.set_facecolor(DEFAULT_NODE_COLOR)
                    artist.set_edgecolor("#354855")
                    artist.set_linewidth(.45)
                    artist.set_zorder(30)
        else:
            ax.computed_zorder = True

        if (
            self.show_model_ids_check.isChecked()
            and settings.show_node_numbers
        ):
            for node_id, point in NODES.items():
                side = 0.24 if node_id % 2 else -0.24
                label_position = (
                    point[0] + side,
                    point[2],
                    point[1] + 0.55,
                )
                self._add_model_label(
                    ax,
                    label_position,
                    f"N{node_id}",
                    fontsize=7,
                    priority=5 if node_id in SUPPORTS else 2,
                )

        label_mode = settings.labeling
        if (
            settings.members_visible
            and settings.show_member_numbers
            and label_mode != "None"
        ):
            for member, node_i, node_j in MEMBERS:
                p = np.asarray(NODES[node_i], dtype=float)
                q = np.asarray(NODES[node_j], dtype=float)
                if label_mode == "Member ID":
                    label = member
                elif label_mode == "Section":
                    label = member_section_id(member)
                elif label_mode == "Material":
                    material_name = member_material_id(member)
                    label = MATERIALS[material_name]["type"]
                elif label_mode == "Axial Force":
                    force_values = self._current_member_forces or {}
                    label = (
                        f"{force_values[member][0]:.1f} kN"
                        if member in force_values
                        else "— kN"
                    )
                else:
                    label = f"{np.linalg.norm(q - p):.2f} m"
                fraction = {
                    "Centered": 0.5,
                    "End i": 0.1,
                    "End j": 0.9,
                }[settings.label_location]
                member_axis = q - p
                label_normal = np.cross(member_axis, np.array((0.0, 1.0, 0.0)))
                if np.linalg.norm(label_normal) <= 1e-8:
                    label_normal = np.cross(
                        member_axis, np.array((0.0, 0.0, 1.0))
                    )
                label_normal /= max(np.linalg.norm(label_normal), 1e-12)
                label_offset = min(
                    0.7,
                    max(0.25, np.linalg.norm(member_axis) * 0.025),
                )
                position = (
                    p + member_axis * fraction + label_normal * label_offset
                )
                self._add_model_label(
                    ax,
                    _pt(position),
                    label,
                    fontsize=6,
                    priority=8 if member == self._selected else 1,
                    member_endpoints=(_pt(p), _pt(q)),
                )

        force_data = self._current_member_forces
        color_mode = settings.color_coding
        show_force_colors = (
            color_mode == "By Axial Force"
            or (
                color_mode == "None"
                and self.color_by_force_check.isChecked()
            )
        )
        if (
            settings.members_visible
            and show_force_colors
            and force_data
        ):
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
                    alpha=member_alpha,
                    zorder=4,
                )
            )
            self._model_view_notes.append(f"Axial force for {self._current_result_label} (kN)")

        if settings.display_mode == "Rendered" and settings.members_visible:
            if self._model_presentation == "Architectural":
                self._model_view_notes.append("Illustrative steel thickness and visual-only context")
            elif section_faces:
                schematic = len(MEMBERS) - len(section_faces)
                self._model_view_notes.append(f"Section profiles on {len(section_faces):,} members")
                if schematic:
                    self._model_view_notes.append(f"Schematic display for {schematic:,} members")
            else:
                self._model_view_notes.append("Schematic sections · physical dimensions unavailable")
        else:
            self._model_view_notes.append("Analytical centerlines · physical dimensions unavailable")
        if color_mode == "By Section":
            self._model_view_notes.append("Member colors identify section IDs. Inspect a member for its section.")
        reaction_component = self.results_view_settings.reaction_component
        components = _reaction_components(reaction_component)
        if settings.show_reaction_arrows and self._current_reactions and components:
            if reaction_component == "All":
                self._model_view_notes.append("Support reaction forces (kN) and moments (kN.m)")
            else:
                self._model_view_notes.append("Support reactions · " + ", ".join(components))

        diagram_points = self._draw_force_diagram(ax)
        if diagram_points:
            self._model_view_notes.append(
                f"{self.results_view_settings.diagram} force diagram — {self._current_result_label}")
        self.model_view_summary.setText(" · ".join(self._model_view_notes))
        self.model_view_summary.setVisible(bool(self._model_view_notes))
        deflected_points = []
        deflected_segments = []
        if (
            self.deflected_shape_check.isChecked()
            and self._current_displacements is not None
        ):
            scale = self.deflection_scale.value()
            for member, ni, nj in MEMBERS:
                profile = self._current_member_diagrams[member]
                start, end = np.asarray(NODES[ni]), np.asarray(NODES[nj])
                fraction = profile["stations"] / profile["length"]
                deformed = (start + fraction[:, None] * (end - start)
                            + scale * profile["global_translation_m"])
                points = deformed[:, [0, 2, 1]]
                deflected_points.extend(map(tuple, points))
                deflected_segments.extend((tuple(a), tuple(b))
                                          for a, b in zip(points, points[1:]))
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
        self._display_deflected_segments = tuple(deflected_segments)

        graphics = {key: [] for key in ("arrows", "bands", "lines", "labels")}
        ax._bridge_load_graphics = graphics
        self._model_load_graphics = graphics
        legend_items = []
        if settings.show_load_arrows:
            case, combo = self._model_current_load()
            visual_case = case if case is not None else (
                _combination_load_view(self.model, combo) if combo is not None else None)
            if visual_case is not None:
                color = self.load_colors.get(case.category) if case and settings.load_color_by_category else None
                legend_items, _ = _draw_applied_glyphs(
                    ax, visual_case, show_band=self.show_load_bands_check.isChecked(),
                    load_color=color, arrow_scale=settings.load_arrow_scale,
                    system=getattr(self, "unit_system", METRIC),
                )
                self._model_view_notes.append(f"Loads · {visual_case.name}")
                highlight = self._paint_selected_applied_record(ax, case, combo)
                if highlight:
                    self._model_view_notes.append(highlight)
        from html import escape
        self.model_load_legend.setText(" · ".join(
            f'<span style="color:{mpl_colors.to_hex(entry.get_color())}">●</span> {escape(entry.get_label())}'
            for entry in legend_items
        ))
        self.model_load_legend.setToolTip(self.model_load_legend.text())
        self.model_load_legend.setVisible(bool(legend_items))
        self.model_view_summary.setText(" · ".join(self._model_view_notes))
        self.model_view_summary.setVisible(bool(self._model_view_notes))

        arrows = self._model_arrow_segments(include_loads=False)
        for start, end, color in arrows:
            vector = np.asarray(end, dtype=float) - np.asarray(start, dtype=float)
            ax.quiver(
                *start,
                *vector,
                length=1.0,
                normalize=False,
                color=color,
                arrow_length_ratio=0.16,
                linewidth=1.4,
                zorder=7,
            )

        reaction_labels = {}
        if settings.show_reaction_arrows and reaction_component != "All" and self.results_view_settings.show_magnitudes:
            decimals = self.results_view_settings.decimal_places
            for node, values in (self._current_reactions or {}).items():
                labels = [f"{name} {value:+.{decimals}f} kN"
                          for name, value in zip(("Fx", "Fy", "Fz"), values)
                          if name in components and abs(value) > 1e-9]
                if labels:
                    reaction_labels[node] = labels

        self._display_reaction_moments = []
        if (settings.show_reaction_arrows and self._current_reactions
                and any(name.startswith("M") for name in components) and self._analysis_state() == "current"):
            _, _, factors, _ = self._selected_analysis_data()
            for node in self._current_reactions:
                values = sum((factor * self.results_by_case[case].reaction_moments.get(node, np.zeros(3))
                              for case, factor in factors.items()), start=np.zeros(3))
                for name, axis, value in zip(("Mx", "My", "Mz"), np.eye(3), values):
                    if abs(value) <= 1e-9 or name not in components:
                        continue
                    positions = render_geometry.moment_glyph(
                        np.asarray(NODES[node]), axis, value, _MODEL_CHARACTERISTIC_LENGTH * 0.07)
                    segments = positions[:, :, (0, 2, 1)]
                    color = "#6C3E87"
                    self._display_reaction_moments.append((segments, color))
                    ax.add_collection3d(Line3DCollection(segments, colors=color, linewidths=1.7))
                    if self.results_view_settings.show_magnitudes:
                        decimals = self.results_view_settings.decimal_places
                        if reaction_component == "All":
                            self._add_model_label(ax, _pt(NODES[node]),
                                                  f"N{node} {name} {value:+.{decimals}f} kN.m",
                                                  fontsize=8, priority=9)
                        else:
                            reaction_labels.setdefault(node, []).append(
                                f"{name} {value:+.{decimals}f} kN.m")
        for node, labels in reaction_labels.items():
            self._add_model_label(ax, _pt(NODES[node]), f"N{node} " + " · ".join(labels),
                                  fontsize=8, priority=9)
        self._update_selection_artist()
        geometry_signature = (
            tuple((node_id, tuple(point)) for node_id, point in NODES.items()),
            tuple(MEMBERS),
            tuple(deflected_points),
        )
        arrow_points = [point for start, end, _color in (*arrows, *graphics['arrows'])
                        for point in (start, end)]
        x_bounds, z_bounds, y_bounds = _model_display_bounds(
            (*deflected_points, *arrow_points, *diagram_points),
            margin=0.12,
        )
        self._model_base_limits = (x_bounds, z_bounds, y_bounds)
        x_range = x_bounds[1] - x_bounds[0]
        z_range = z_bounds[1] - z_bounds[0]
        y_range = y_bounds[1] - y_bounds[0]
        # Slightly exaggerate bridge width in the perspective view so the two
        # truss planes and cross-bracing remain visually distinct at overview.
        z_display_range = max(z_range, 0.12 * max(x_range, y_range))
        self._model_box_aspect = (x_range, z_display_range, y_range)
        if (
            self._model_geometry_signature is None
            or (
                settings.auto_fit
                and geometry_signature != self._model_geometry_signature
            )
        ):
            self._model_zoom_factor = 1.0
            self._model_zoom = 1.0
            self._model_pan[:] = 0.0
        self._model_geometry_signature = geometry_signature
        ax.view_init(elev=elev, azim=azim)
        if settings.projection == "Perspective":
            ax.set_proj_type("persp", focal_length=0.8)
        else:
            ax.set_proj_type("ortho")
        self._update_model_fit_zoom()
        self._apply_model_zoom()
        from matplotlib.ticker import FuncFormatter, MaxNLocator
        system = getattr(self, "unit_system", METRIC)
        unit = display_unit("m", system)
        ax.set_xlabel(f"X ({unit})", color=C_TXT, fontsize=11)
        ax.set_ylabel(f"Z ({unit})", color=C_TXT, fontsize=11)
        ax.set_zlabel(f"Y ({unit})", color=C_TXT, fontsize=11)
        for axis, maximum in ((ax.xaxis, 5), (ax.yaxis, 2), (ax.zaxis, 3)):
            axis.set_major_locator(MaxNLocator(maximum))
            if system == ENGLISH:
                axis.set_major_formatter(FuncFormatter(lambda value, _: f"{display_value(value, 'm', system):g}"))
        ax.tick_params(labelsize=8, colors="#6A5A8E")
        self.model_figure.patch.set_facecolor(settings.background_color)
        self._update_alternative_renderer(self._model_base_limits, arrows, section_faces)
        self.model_canvas.draw_idle()

    def _presentation_settings(self):
        if self._model_presentation == "Architectural":
            return replace(self.model_view_settings, display_mode=self._architectural_display_mode)
        return self.model_view_settings

    def _show_model_presentation(self, presentation):
        if presentation != self._model_presentation:
            self._model_presentation = presentation
            self._model_dirty = True
        if self.tabs.currentWidget() is self.tab_model and self._model_dirty:
            self._draw_model()
            self._model_dirty = False
        self.tabs.setCurrentWidget(self.tab_model)
        self._sync_workspace_display()

    def _set_visual_context_visible(self, visible):
        self._show_visual_context[self._model_presentation] = visible
        self._draw_model()

    def _quantity_selection_ids(self):
        anchor, members = getattr(self, "_quantity_selection", (None, ()))
        return members if anchor == self._selected else ()

    def _show_quantity_members(self, members):
        members = tuple(m for m in members if m in MEMBER_GROUPS)
        if not members:
            return
        self.tabs.setCurrentWidget(self.tab_model)
        self._select_structural_entity(members[0])
        self._quantity_selection = (members[0], members)
        self._update_selection_artist()
        self.model_canvas.draw_idle()
        self.statusBar().showMessage(f"Quantity selection: {len(members)} members; Properties shows {members[0]}.")

    def _update_selection_artist(self):
        artist = getattr(self, "_model_selection_artist", None)
        if artist is not None:
            artist.remove()
        self._model_selection_artist = None
        if self._active_renderer == "OpenGL":
            self._renderer_widgets["OpenGL"].set_selection(self._quantity_selection_ids() or self._selected)
            self._load_gl_view.set_selection(self._selected)
        ax = self.model_axes
        group = self._quantity_selection_ids()
        if not self.model_view_settings.members_visible and (group or isinstance(self._selected, str)):
            return
        if group:
            segments = [[_pt(NODES[i]), _pt(NODES[j])] for _, i, j in (MEMBERS[_MEMBER_INDEX[m]] for m in group)]
            self._model_selection_artist = Line3DCollection(segments, colors=MOSS_GREEN, linewidths=4)
            ax.add_collection3d(self._model_selection_artist)
        elif isinstance(self._selected, int):
            x, y, z = NODES[self._selected]
            self._model_selection_artist, = ax.plot(
                [x], [z], [y], marker="o", markersize=7, color=SELECTED_MEMBER_COLOR,
                linestyle="none", zorder=31, gid="fb_selected_node")
            scale_node_artists(ax, self._model_zoom_factor, self.model_scroll.viewport().height())
        elif self._selected is not None:
            ni, nj = next(
                (ni, nj) for member, ni, nj in MEMBERS if member == self._selected
            )
            p, q = NODES[ni], NODES[nj]
            self._model_selection_artist, = ax.plot(
                [p[0], q[0]],
                [p[2], q[2]],
                [p[1], q[1]],
                color=SELECTED_MEMBER_COLOR,
                lw=7.0,
                zorder=6,
                solid_capstyle="round",
                alpha=0.9,
            )

    def _apply_model_zoom(self, factor: float = 1.0) -> None:
        if not math.isfinite(factor) or factor <= 0.0:
            raise ValueError("Zoom factor must be finite and greater than zero")
        if self._active_renderer == "OpenGL":
            self._renderer_widgets["OpenGL"].zoom(factor)
            return
        if self._model_base_limits is None:
            return
        area = self.model_scroll
        viewport = area.viewport().size()
        hbar = area.horizontalScrollBar()
        vbar = area.verticalScrollBar()
        fx = (
            hbar.value() + viewport.width() / 2.0
        ) / max(self.model_canvas.width(), 1)
        fy = (
            vbar.value() + viewport.height() / 2.0
        ) / max(self.model_canvas.height(), 1)
        self._model_zoom_factor = min(
            4.0,
            max(1.0, self._model_zoom_factor * factor),
        )
        self._model_zoom = self._model_zoom_factor
        self.model_canvas._zoom = self._model_zoom
        new_w = max(int(viewport.width() * self._model_zoom), 1)
        new_h = max(int(viewport.height() * self._model_zoom), 1)
        self.model_canvas.setFixedSize(new_w, new_h)
        self.model_axes.set_box_aspect(
            self._model_box_aspect,
            zoom=self._model_fit_zoom,
        )
        for (low, high), setter in zip(
            self._model_base_limits,
            (
                self.model_axes.set_xlim,
                self.model_axes.set_ylim,
                self.model_axes.set_zlim,
            ),
        ):
            setter(low, high)
        _defer_viewport_callback(
            self.model_scroll,
            lambda: (
                hbar.setValue(
                    int(fx * new_w - viewport.width() / 2.0)
                ),
                vbar.setValue(
                    int(fy * new_h - viewport.height() / 2.0)
                ),
            ),
        )
        scale_node_artists(self.model_axes, self._model_zoom_factor, viewport.height())
        self.model_canvas.draw_idle()

    def _update_model_fit_zoom(self) -> None:
        if (
            self._model_base_limits is None
            or self._active_renderer != "Matplotlib"
        ):
            return
        ax = self.model_axes
        compact = self.model_scroll.viewport().height() < 220
        for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
            axis.set_major_locator(MaxNLocator(nbins=2 if compact or axis is not ax.xaxis else 5))
            axis.label.set_fontsize(8 if compact else 10)
        ax.tick_params(labelsize=7 if compact else 10, colors="#6A5A8E")
        ax.set_box_aspect(self._model_box_aspect, zoom=1.0)
        for (low, high), setter in zip(
            self._model_base_limits,
            (ax.set_xlim, ax.set_ylim, ax.set_zlim),
        ):
            setter(low, high)
        points = np.asarray([_pt(point) for point in NODES.values()], dtype=float)
        x2d, y2d, _ = proj3d.proj_transform(
            points[:, 0],
            points[:, 1],
            points[:, 2],
            ax.get_proj(),
        )
        projected = ax.transData.transform(np.column_stack((x2d, y2d)))
        width = float(np.ptp(projected[:, 0]))
        height = float(np.ptp(projected[:, 1]))
        extent = ax.get_window_extent()
        if width < 1.0 or height < 1.0 or extent.width < 1.0:
            return
        self._model_fit_zoom = float(
            np.clip(
                0.88 * min(extent.width / width, extent.height / height),
                0.3,
                4.0,
            )
        )

    def _reset_model_camera(self) -> None:
        self._model_zoom_factor = 1.0
        self._model_zoom = 1.0
        self.model_canvas._zoom = 1.0
        self._model_pan[:] = 0.0
        if self._active_renderer == "Matplotlib":
            self.model_axes.view_init(elev=22, azim=-50)
            self._update_model_fit_zoom()
            self._apply_model_zoom()
            self.model_canvas.draw_idle()
        else:
            self._renderer_widgets["OpenGL"].setCameraPosition(elevation=22, azimuth=-50)
            self._fit_view("model")

    def _zoom_model(self, factor: float) -> None:
        self._apply_zoom(factor, "model")

    def _set_model_zoom_box_mode(self, enabled: bool) -> None:
        if hasattr(self, "model_canvas"):
            self.model_canvas.set_zoom_box_mode(enabled)
        if self._active_renderer != "Matplotlib":
            renderer = self._renderer_widgets[self._active_renderer]
            if hasattr(renderer, "set_zoom_box_mode"):
                renderer.set_zoom_box_mode(enabled)

    def _zoom_model_to_box(self, box: QRect) -> None:
        old = self._model_zoom_factor
        viewport = self.model_scroll.viewport().size()
        factor = min(
            viewport.width() / max(box.width(), 1),
            viewport.height() / max(box.height(), 1),
        )
        ratio = min(4.0, max(1.0, old * factor)) / old
        center_x = box.center().x() * ratio
        center_y = box.center().y() * ratio
        self._apply_model_zoom(ratio)
        hbar = self.model_scroll.horizontalScrollBar()
        vbar = self.model_scroll.verticalScrollBar()
        _defer_viewport_callback(
            self.model_scroll,
            lambda: (
                hbar.setValue(int(center_x - viewport.width() / 2.0)),
                vbar.setValue(int(center_y - viewport.height() / 2.0)),
            ),
        )
        if self.zoom_box_button.isChecked():
            self.zoom_box_button.setChecked(False)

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
        if self._active_renderer == "Matplotlib":
            self._update_model_fit_zoom()
            self._apply_model_zoom()
        else:
            view = self._renderer_widgets["OpenGL"]
            elevation, azimuth = angles[preset]
            view.setCameraPosition(elevation=elevation, azimuth=azimuth)
            self._fit_model_renderer()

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

    def _quick_find(self) -> None:
        found, missing = render_geometry.parse_quick_find(
            self.quick_find_edit.text(),
            (member for member, _i, _j in MEMBERS),
            NODES.keys(),
        )
        if not found:
            suffix = f": {', '.join(missing)}" if missing else ""
            self.quick_find_status.setText(f"No match{suffix}")
            return
        kind, identifier = found[0]
        self._select_structural_entity(identifier)
        label = f"N{identifier}" if kind == "node" else identifier
        note = f"Selected {label}"
        if len(found) > 1:
            others = ", ".join(
                f"N{ident}" if k == "node" else ident for k, ident in found[1:]
            )
            note += f" (first of {len(found)}; also found: {others})"
        if missing:
            note += f" · not found: {', '.join(missing)}"
        self.quick_find_status.setText(note)

    def _focus_renderer_on(self, identifier) -> None:
        """Zoom the OpenGL camera onto a member or node."""
        if self._active_renderer == "Matplotlib":
            return
        if isinstance(identifier, int):
            point = NODES[identifier]
            points = [(point[0], point[2], point[1])]
        else:
            _member, node_i, node_j = MEMBERS[_MEMBER_INDEX[identifier]]
            points = [
                (NODES[node][0], NODES[node][2], NODES[node][1])
                for node in (node_i, node_j)
            ]
        bounds = render_geometry.selection_bounds(points, _MODEL_CHARACTERISTIC_LENGTH * 2.0)
        view = self._renderer_widgets["OpenGL"]
        view.fit_all(((bounds[0], bounds[1]), (bounds[2], bounds[3]), (bounds[4], bounds[5])))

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

    def _open_picked_member(self, member):
        from detail_dialogs import open_member
        open_member(self, member=member)

    def _on_model_double_click(self, x, y):
        selected = self._pick_model_entity(x, y, radius=10 * self.model_canvas.device_pixel_ratio)
        if isinstance(selected, str):
            self._open_picked_member(selected)
            return True
        return False

    def _on_model_click(self, x: float, y: float) -> None:
        selected = self._pick_model_entity(x, y)
        if selected is not None:
            self._select_structural_entity(selected)

    def _pick_model_entity(self, x, y, *, radius=None):
        bounds = self.model_axes.get_window_extent()
        if not (bounds.x0 <= x <= bounds.x1 and bounds.y0 <= y <= bounds.y1):
            return

        if not len(self._model_hit_positions):
            return
        delta = self._model_hit_positions - np.array((x, y))
        distances = np.einsum("ij,ij->i", delta, delta)
        nearest = int(np.argmin(distances))
        if radius is None or distances[nearest] <= radius ** 2:
            return self._model_hit_items[nearest][1]

    def _select_structural_entity(self, selected):
        if isinstance(selected, str):
            selected = selected.strip().upper()
            if selected not in MEMBER_GROUPS:
                return
        elif selected is not None and selected not in NODES:
            return
        if self._selected == selected and not self._quantity_selection_ids():
            return
        self._quantity_selection = (None, ())
        self._selected = selected
        if selected is None:
            self.detail.setPlainText("No Entity Selected\n\nSelect a model entity to view its properties.")
            self._sync_structural_selection(None)
        else:
            self._show_detail(selected)
            if isinstance(selected, str) and self.selected_member_combo.findText(selected) >= 0:
                self.selected_member_combo.setCurrentText(selected)
        self._update_selection_artist()
        self.model_canvas.draw_idle()

    def _show_detail(self, selected) -> None:
        from functools import partial

        quantity = partial(SolverApp._quantity, self)
        if isinstance(selected, int):
            x, y, z = NODES[selected]
            base = selected in SUPPORTS
            in_diaphragm = (
                self.diaphragm is not None and bool(self.diaphragm.constrained_nodes)
                and (
                    selected in self.diaphragm.constrained_nodes
                    or selected == self.diaphragm.master_node
                )
            )
            lines = [
                f"Node N{selected}",
                "Geometry",
                f"  Global X: {quantity(x, 'm', '.2f')}",
                f"  Global Y: {quantity(y, 'm', '.2f')}",
                f"  Global Z: {quantity(z, 'm', '.2f')}",
                "Connectivity",
                "  Connected Members: " + (", ".join(
                    member for member, start, end in MEMBERS if selected in (start, end)
                ) or "None"),
                "Boundary Conditions",
                f"  support: {support_description(selected)}",
                f"  diaphragm: {'yes' if in_diaphragm else 'none (deck is not rigid in-plane)'}",
            ]
            if base:
                status, notes = SUPPORT_STATUS[selected]
                lines.extend((f"  status: {status}", f"  notes: {notes}"))
        else:
            ni, nj = next(
                (ni, nj) for member, ni, nj in MEMBERS if member == selected
            )
            kind = member_type(selected, ni, nj)
            properties = member_properties(selected)
            torsion = resolve_torsion(member_section_id(selected))
            lines = [
                f"Member {selected}",
                "Identification and Geometry",
                "  layer: Analytical",
                f"  group: {MEMBER_GROUPS[selected]}",
                f"  start node: N{ni}",
                f"  end node: N{nj}",
                f"  type:  {kind}",
                f"  length: {quantity(math.dist(NODES[ni], NODES[nj]), 'm')}",
                "Material and Section",
                f"  section: {member_section_id(selected)}",
                f"  section A: {quantity(properties['A'] * 1e4, 'cm2', '.1f')}",
                f"  material:  {properties['material']}",
                f"  E:  {quantity(properties['E'] / 1e3, 'MPa', '.0f' if getattr(self, 'unit_system', METRIC) == METRIC else '.6g')}",
                f"  alpha: {quantity(properties['alpha'] * 1e6, '1e-6/C', '.1f')}",
                f"  catalog J: {quantity(torsion.catalog_m4, 'm^4')}",
                f"  effective J: {quantity(torsion.effective_m4, 'm^4')} ({torsion.convention})",
                f"  torsion status: {torsion.status}",
                "Local Axes in Global X/Y/Z",
            ]
            _, *axes = local_axes(ni, nj, 90.0 if kind == "Column" else 0.0)
            for axis, vector in zip("xyz", axes, strict=True):
                components = ", ".join(f"{value:+.5g}" for value in vector)
                lines.append(f"  local {axis}: ({components})")
            lines.append("  See the Loads tab for case loads.")
            if self._current_member_forces and selected in self._current_member_forces:
                axial, shear, moment = self._current_member_forces[selected]
                lines.extend(
                    (
                        "Analysis Results",
                        f"  Scenario: {self._current_result_label}",
                        f"  N: {quantity(axial, 'kN', '+.3f')}",
                        f"  max V: {quantity(shear, 'kN', '.3f')}",
                        f"  max M: {quantity(moment, 'kN.m', '.3f')}",
                    )
                )
        SolverApp._set_property_detail(self, lines)
        sync_entity = getattr(self, "_sync_structural_selection", None)
        if sync_entity is not None:
            sync_entity(selected)

    def _set_property_detail(self, lines):
        from html import escape
        if isinstance(self.detail, QTextEdit):
            fields = []
            for line in lines[1:]:
                if not line.strip():
                    continue
                label, separator, value = line.strip().partition(":")
                if separator:
                    value = value.strip()
                    if label.startswith("local ") or (value and value[0] in "0123456789+-("):
                        value_html = f'<span style="font-family: {NUMERIC_FONT};">{escape(value)}</span>'
                    else:
                        value_html = escape(value)
                    heading = escape(label.capitalize() if label.startswith("local ") else label.replace("_", " ").title())
                    fields.append(f"<tr><td><b>{heading}</b></td><td>{value_html}</td></tr>")
                else:
                    heading = escape(label)
                    if line == line.lstrip():
                        heading = f"<b>{heading}</b>"
                    fields.append(f'<tr><td colspan="2">{heading}</td></tr>')
            self.detail.setHtml(f"<b>{escape(lines[0])}</b><p>Read-Only Properties</p>"
                                f"<table cellspacing='4'>{''.join(fields)}</table>")
        else:
            self.detail.setPlainText("\n".join(lines))



_APP_ROOT = Path(__file__).resolve().parent
_PROJECT_LOCATION = project_location(DATA_DIR)
OUTPUT_DIR = (
    _PROJECT_LOCATION.with_name(f"{_PROJECT_LOCATION.stem}_outputs") if _PROJECT_LOCATION != DATA_DIR else
    _APP_ROOT if DATA_DIR == _APP_ROOT / "model_data" else DATA_DIR
)

# Direction -> arrow color, so +X / -X etc. are unmistakable (req. 12)
DIR_COLOR = {
    "X+": "#8A4F24", "X-": "#5A3D2E",
    "Y+": "#4B6034", "Y-": "#33452A",
    "Z+": "#704F17", "Z-": "#51451F",
}
DIR_GLYPH = {"X+": "→ +X", "X-": "← −X", "Y+": "↑ +Y",
             "Y-": "↓ −Y", "Z+": "↗ +Z", "Z-": "↙ −Z"}
NODE_BASE = CAFE_NOIR
NODE_TOP = MOSS_GREEN
STRUCTURE = "#4A4038"
DIAPH_COLOR = "#A67C52"
GROUND = WARM_CREAM
PANEL_BG = LIGHT_LINEN
PANEL_EDGE = CAFE_NOIR
INK = KOMBU_GREEN
SW_COLOR = "#6B5344"
UDL_COLOR = "#4F5E3F"
POINT_COLOR = "#A67C52"
BG = WARM_CREAM


class ConeSurface:
    """Small helper building the (xs, ys, zs) vertex arrays of a 3D cone
    centred on the origin, apex at z=h — used to draw 3D pinned supports."""
    _verts3d = None  # filled by __init__ (class attr only for pickling-free reuse)

    def __init__(self, r=0.3, h=0.55, n=24):
        ang = np.linspace(0, 2 * np.pi, n)
        xs = r * np.cos(ang)
        ys = r * np.sin(ang)
        zs = np.zeros_like(xs)
        apex = [0.0, 0.0, h]
        # base ring closed back to the apex for each facet
        self._verts3d = (
            np.concatenate([xs, xs[:1], [apex[0]]]),
            np.concatenate([ys, ys[:1], [apex[1]]]),
            np.concatenate([zs, zs[:1], [apex[2]]]),
        )


def _set_grid(ax, show_grid: bool = True):
    """Grid/pane visibility TOGGLE.

    TRAP: Axes3D.grid() forces visible=True whenever ANY keyword is passed, so
    ax.grid(False, alpha=0.3) silently does nothing. The alpha lives ONLY on the
    'on' branch; the off branch hides gridlines AND the three shaded panes.
    """
    if show_grid:
        ax.grid(True, alpha=0.3)
    else:
        ax.grid(False)
        for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
            pane.set_visible(False)


def _cone_verts(r=0.30, h=0.55, n=28):
    """Vertex arrays (xs, ys, zs) of a cone: base ring at z=0, apex at z=h.
    Used with plot_surface to draw the 3D pinned supports."""
    ang = np.linspace(0, 2 * np.pi, n)
    xs = np.vstack([r * np.cos(ang), np.zeros(n)])   # (2, n): ring + apex rows
    ys = np.vstack([r * np.sin(ang), np.zeros(n)])
    zs = np.vstack([np.zeros(n), np.full(n, h)])
    return xs, ys, zs


def _pt(p):
    """Model (x, y, z) -> display coords with model Y (gravity) screen-vertical."""
    x, y, z = p
    return (x, z, y)


def _vec(v):
    """Model vector (vx, vy, vz) -> display vector (same remap as _pt)."""
    vx, vy, vz = v
    return (vx, vz, vy)


def _fmt_kn(value: float) -> str:
    """Format a force without silently rounding 3.75 -> 3.8 (req. 12/13)."""
    return f"{value:.4f}".rstrip("0").rstrip(".")


# Keep distributed-load glyphs readable on long bridge members.
ARROW_SPACING_M = 7.0
BAND_GAP_M = 0.18
BAND_ALPHA = 0.30
SELF_WEIGHT_BAND_ALPHA = 0.18


def distributed_station_count(length_m: float) -> int:
    """Return a bounded arrow count so long members do not become cluttered."""
    return max(2, min(3, int(round(float(length_m) / ARROW_SPACING_M))))


def _member_ends(member_id: str):
    ni, nj = next((ni, nj) for m, ni, nj in MEMBERS if m == member_id)
    return np.array(NODES[ni], dtype=float), np.array(NODES[nj], dtype=float)


def load_parallel_to_member(member_id: str, direction, tol: float = 1e-3) -> bool:
    """True when a load runs along the member. A band polygon would have zero area."""
    p, q = _member_ends(member_id)
    axis = q - p
    axis = axis / (np.linalg.norm(axis) + 1e-12)
    vector = np.asarray(direction, dtype=float)
    vector = vector / (np.linalg.norm(vector) + 1e-12)
    return abs(float(np.dot(axis, vector))) > 1.0 - tol


def distributed_glyphs(
    member_id: str,
    direction: str,
    magnitude: float,
    maximum_magnitude: Optional[float] = None,
    arrow_scale: float = 1.0,
):
    """Stations and arrow vector for one line load. Independent of the band toggle."""
    p, q = _member_ends(member_id)
    length = float(np.linalg.norm(q - p))
    count = distributed_station_count(length)
    axis_name = direction[0]
    sign = -1.0 if direction.endswith("-") else 1.0
    unit = np.array({"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[axis_name], dtype=float)
    unit = unit * sign * (-1 if magnitude < 0 else 1)
    stations = np.linspace(0.04, 0.96, count)
    maximum = abs(magnitude) if maximum_magnitude is None else abs(maximum_magnitude)
    arrow_length = float(
        _scale_display_values(
            np.asarray([abs(magnitude)]),
            maximum,
            _LOAD_VIEW_ARROW_LENGTH,
            scale=arrow_scale, max_length=_LOAD_VIEW_ARROW_MAX_LENGTH,
        )[0]
    )
    arrow = unit * arrow_length
    return stations, arrow, unit, p, q


def _arrow(ax, origin, vector, color, label=None, lw=2.5, headroom=0.55,
           label_shift=(0.0, 0.0, 0.0), tip_ball=True, extent_points=None):
    # origin/vector are in MODEL coords; remapped so gravity reads downward.
    # HEAVIER glyphs: thick shafts, bigger heads and a glossy tip ball so the
    # load end is unmistakable even in dense views.
    # NOTE: no path-effect stroke on the 3D quiver itself — outlining a 3D
    # line draws it twice and makes the arrowhead look bent/frayed.
    highlighted = color == "#AC2C8C"
    ar = ax.quiver(*_pt(origin), *_vec(vector), color=color, lw=max(lw, 3.5) if highlighted else lw,
                   arrow_length_ratio=0.32, pivot="tail", zorder=10 if highlighted else 6,
                   capstyle="butt", gid="fb_load_arrow")
    origin = np.asarray(origin, dtype=float)
    tip = origin + np.asarray(vector, dtype=float)
    if extent_points is not None:
        extent_points.extend((origin, tip))
    graphics = getattr(ax, "_bridge_load_graphics", None)
    if graphics is not None:
        graphics["arrows"].append((_pt(origin), _pt(tip), color))
        if label:
            graphics["labels"].append((_pt(tip), label))
    if tip_ball:
        # glossy end-ball: reads as a 3D load point and never blends into lines
        ax.scatter(*_pt(tip), s=46, color=color, edgecolors="white",
                   linewidths=0.9, depthshade=False, zorder=7,
                   gid="fb_load_arrow")
    if label:
        unit = np.asarray(vector) / (np.linalg.norm(vector) + 1e-9)
        # nudge the label past the tip along the arrow direction so it never
        # sits on top of the node it loads, and halo it for readability
        ax.text(*_pt(tip + unit * headroom + [0, 0.28, 0] + np.asarray(label_shift)),
                label, color=color, fontsize=9.5,
                ha="center", fontweight="bold", zorder=8,
                path_effects=[pe.withStroke(linewidth=4.2, foreground="white")])
    return ar


# ----------------------------------------------------------------------
# 3D primitives — shaded solid geometry so the frame reads as real 3D
# ----------------------------------------------------------------------
def _cylinder_mesh(p0, p1, r, n_theta=18, n_s=3):
    """(X, Y, Z) plot_surface mesh of a solid cylinder between DISPLAY points."""
    p0 = np.asarray(p0, dtype=float)
    p1 = np.asarray(p1, dtype=float)
    axis = p1 - p0
    a = axis / (np.linalg.norm(axis) + 1e-12)
    ref = np.array([0.0, 0.0, 1.0]) if abs(a[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    u = np.cross(a, ref)
    u = u / (np.linalg.norm(u) + 1e-12)
    v = np.cross(a, u)
    th = np.linspace(0.0, 2.0 * np.pi, n_theta)
    s = np.linspace(0.0, 1.0, n_s)
    along = p0 + np.outer(s, axis)                     # stations along the axis
    ring = np.stack([np.cos(th), np.sin(th)], axis=1)  # (n_theta, 2)
    X = np.outer(along[:, 0], np.ones(n_theta)) + r * np.outer(np.ones(n_s), ring[:, 0] * u[0] + ring[:, 1] * v[0])
    Y = np.outer(along[:, 1], np.ones(n_theta)) + r * np.outer(np.ones(n_s), ring[:, 0] * u[1] + ring[:, 1] * v[1])
    Z = np.outer(along[:, 2], np.ones(n_theta)) + r * np.outer(np.ones(n_s), ring[:, 0] * u[2] + ring[:, 1] * v[2])
    return X, Y, Z


def _catalog_member_faces(settings):
    if settings.display_mode != "Rendered" or not settings.members_visible:
        return {}
    from rendered_sections import catalog_outlines, custom_outlines

    outlines = {}
    for key, section in SECTIONS.items():
        source = section.get("source", "")
        values = (section["A"], section["Iy"], section["Iz"], section["J"])
        outlines[key] = (
            custom_outlines(section.get("notes", ""), *values, section["type"])
            if source == "STRUX Custom Section Designer" else catalog_outlines(source, *values)
        )
    if not any(outlines.values()):
        return {}
    pullback = settings.percent_of_length / 100 if settings.end_pullback else 0
    faces = {}
    for index, (member, i, j) in enumerate(MEMBERS):
        rings = outlines[member_section_id(member)]
        if rings:
            _, _, local_y, local_z = local_axes(i, j, 90 if member_type(member, i, j) == "Column" else 0)
            faces[index] = render_geometry.section_side_quads(
                _pt(NODES[i]), _pt(NODES[j]), np.asarray(_vec(local_y)), np.asarray(_vec(local_z)), rings, pullback,
            )
    return faces


def _draw_rendered_member_mesh(ax, settings: ViewSettings, colors, *, section_faces=None, radii=()) -> None:
    faces = []
    face_colors = []
    side_count = 8
    section_faces = section_faces or {}
    for index, ((member, node_i, node_j), color) in enumerate(zip(MEMBERS, colors)):
        if index in section_faces:
            mesh = section_faces[index]
            faces.extend(mesh)
            face_colors.extend([mpl_colors.to_rgb(color)] * len(mesh))
            continue
        start = np.asarray(_pt(NODES[node_i]), dtype=float)
        end = np.asarray(_pt(NODES[node_j]), dtype=float)
        axis = end - start
        length = float(np.linalg.norm(axis))
        if length <= 1e-12:
            continue
        direction = axis / length
        pullback = (
            min(length * 0.45, length * settings.percent_of_length / 100.0)
            if settings.end_pullback
            else 0.0
        )
        start += direction * pullback
        end -= direction * pullback
        radius = (radii[index] if len(radii)
                  else render_geometry.radius_from_area(member_properties(member)["A"]))
        x_grid, y_grid, z_grid = _cylinder_mesh(
            start, end, radius, n_theta=side_count + 1, n_s=2
        )
        base_color = np.asarray(mpl_colors.to_rgb(color), dtype=float)
        for side in range(side_count):
            faces.append(
                (
                    (x_grid[0, side], y_grid[0, side], z_grid[0, side]),
                    (x_grid[0, side + 1], y_grid[0, side + 1], z_grid[0, side + 1]),
                    (x_grid[1, side + 1], y_grid[1, side + 1], z_grid[1, side + 1]),
                    (x_grid[1, side], y_grid[1, side], z_grid[1, side]),
                )
            )
            shade = 0.68 + 0.32 * (
                0.5 + 0.5 * math.cos(2.0 * math.pi * (side + 0.5) / side_count)
            )
            face_colors.append(base_color * shade)

    if not faces:
        return
    collection = Poly3DCollection(
        faces,
        facecolors=face_colors,
        edgecolors="none",
        alpha=1.0 - settings.transparency / 100.0,
        zorder=2.5,
    )
    collection.set_gid("fb_members")
    ax.add_collection3d(collection)


def _tube(ax, p0, p1, r, color, alpha=0.97, n_theta=18, n_s=3):
    """One shaded cylindrical member between DISPLAY points."""
    X, Y, Z = _cylinder_mesh(p0, p1, r, n_theta, n_s)
    ax.plot_surface(X, Y, Z, color=color, alpha=alpha, shade=True,
                    lw=0.0, antialiased=True, zorder=2)


def _sphere(ax, center, r, color, n=14):
    """A shaded glossy sphere (3D joint ball) at a DISPLAY point."""
    u = np.linspace(0.0, 2.0 * np.pi, n)
    v = np.linspace(0.0, np.pi, n)
    cx, cy, cz = center
    X = cx + r * np.outer(np.cos(u), np.sin(v))
    Y = cy + r * np.outer(np.sin(u), np.sin(v))
    Z = cz + r * np.outer(np.ones_like(u), np.cos(v))
    ax.plot_surface(X, Y, Z, color=color, shade=True, lw=0.0,
                    antialiased=True, zorder=3)


def _disc(ax, center, normal, r, color, n=18, alpha=1.0, zorder=1):
    """Flat disc polygon (support base pad) in DISPLAY coords."""
    nv = np.asarray(normal, dtype=float)
    nv = nv / (np.linalg.norm(nv) + 1e-12)
    ref = np.array([0.0, 0.0, 1.0]) if abs(nv[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    u = np.cross(nv, ref)
    u = u / (np.linalg.norm(u) + 1e-12)
    vv = np.cross(nv, u)
    th = np.linspace(0.0, 2.0 * np.pi, n)
    ring = np.stack([np.cos(th), np.sin(th)], axis=1)
    pts = np.asarray(center) + r * (np.outer(ring[:, 0], u) + np.outer(ring[:, 1], vv))
    ax.add_collection3d(Poly3DCollection([pts], facecolor=color, alpha=alpha,
                                         edgecolor="none", zorder=zorder))


# Member-group line weights so the bridge reads clearly: piers/tower legs
# thickest, main chords & diagonals medium-heavy, deck/bracing thinner.
GROUP_WEIGHTS = {
    "MAIN_TOWER_LEG": 3.4,
    "PIER": 3.0,
    "UPPER_CHORD": 2.6,
    "LOWER_CHORD": 2.6,
    "MAIN_DIAGONAL": 2.0,
    "MAIN_POST": 2.2,
    "DECK_CHORD": 1.6,
    "DECK_WEB": 1.1,
    "DECK_POST": 1.1,
    "FLOOR_BEAM": 1.1,
    "DECK_PLAN_BRACE": 0.8,
    "BOTTOM_TRANSVERSE": 0.9,
    "TOP_TRANSVERSE": 0.9,
    "TOP_LATERAL": 0.8,
}
# Primary members draw on top of the deck.
PRIMARY_GROUPS = {
    "MAIN_TOWER_LEG", "PIER", "UPPER_CHORD", "LOWER_CHORD",
    "MAIN_DIAGONAL", "MAIN_POST",
}


def _ground_plane(ax, pad=0.8):
    """Ground slab matched to the long, narrow bridge footprint (display z=0)."""
    z_lo, z_hi = -20.0, 20.0
    corners = [(-pad, z_lo, 0.0), (L + pad, z_lo, 0.0),
               (L + pad, z_hi, 0.0), (-pad, z_hi, 0.0)]
    ax.add_collection3d(Poly3DCollection([corners], facecolor=WARM_CREAM,
                                         alpha=0.08, edgecolor=GROUND,
                                         linewidths=0.8, linestyles=(0, (3, 3)),
                                         zorder=1))


def _draw_structure(
    ax,
    model: FrameModel,
    show_ids: bool = True,
    show_grid: bool = True,
    base_member_color: Optional[str] = None,
    show_nodes: bool = True,
    material_colors_by_name: Optional[dict[str, str]] = None,
    member_colors=None,
    show_context: bool = True,
    emphasize_context: bool = False,
):
    model_points = np.asarray(list(NODES.values()), dtype=float)
    # whisper-light panes so loads stay the visual focus, then a translucent
    # ground slab that gives the scene depth anchors the whole frame in 3D.
    if show_grid:
        for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
            pane.set_facecolor(WARM_CREAM)
            pane.set_alpha(1.0)
            pane.set_edgecolor(WARM_CREAM)
    _set_grid(ax, show_grid)
    _ground_plane(ax)

    if show_context and VISUAL_CONTEXT:
        ax.add_collection3d(
            Line3DCollection(
                [(_pt(start), _pt(end)) for start, end in VISUAL_CONTEXT],
                colors=CONTEXT_COLOR if emphasize_context else "#858585",
                linewidths=1.1 if emphasize_context else 0.7,
                linestyles="dashed" if emphasize_context else "solid",
                alpha=0.8 if emphasize_context else 0.16,
                zorder=0,
                gid="fb_visual_context",
            )
        )

    # Draw deck/brace members first, primary members (piers, tower legs,
    # chords, diagonals) last so they render on top of the deck.
    deck_segments, deck_colors, deck_widths = [], [], []
    primary_segments, primary_colors, primary_widths = [], [], []
    for name, ni, nj in MEMBERS:
        kind = member_type(name, ni, nj)
        if member_colors is not None:
            color = member_colors[name]
        elif material_colors_by_name is not None:
            color = material_colors_by_name[member_material_id(name)]
        elif base_member_color is None:
            color = GROUP_COLORS[kind]
        else:
            color = base_member_color
        weight = GROUP_WEIGHTS[kind]
        p, q = NODES[ni], NODES[nj]
        segment = (_pt(p), _pt(q))
        if kind in PRIMARY_GROUPS:
            primary_segments.append(segment)
            primary_colors.append(color)
            primary_widths.append(weight)
        else:
            deck_segments.append(segment)
            deck_colors.append(color)
            deck_widths.append(weight)
        if show_ids:
            mid = (np.array(p) + np.array(q)) / 2
            axis_vec = np.array(q) - np.array(p)
            is_vertical = abs(axis_vec[1]) > max(abs(axis_vec[0]), abs(axis_vec[2])) + 1e-9
            if is_vertical:
                cx = (model_points[:, 0].min() + model_points[:, 0].max()) / 2.0
                cz = (model_points[:, 2].min() + model_points[:, 2].max()) / 2.0
                radial = np.array([p[0] - cx, 0.0, p[2] - cz])
                rn = np.linalg.norm(radial)
                radial = radial / rn if rn > 1e-6 else np.array([1.0, 0.0, 0.0])
                label_off = radial * 0.95
            else:
                label_off = np.array([0.0, 0.62, 0.0])
            ax.text(*_pt(mid + label_off), name, color=INK, fontsize=8,
                    ha="center", fontweight="bold", zorder=5,
                    path_effects=[pe.withStroke(linewidth=3.0, foreground="white")],
                    gid="fb_id_text")
    for segments, colors, widths, alpha, zorder in (
        (deck_segments, deck_colors, deck_widths, 0.85, 2),
        (primary_segments, primary_colors, primary_widths, 0.98, 3),
    ):
        if segments:
            ax.add_collection3d(Line3DCollection(
                segments, colors=colors, linewidths=widths, alpha=alpha,
                zorder=zorder, gid="fb_members",
            ))

    # All joints use one scatter artist instead of one 3D surface per node.
    if show_nodes:
        display_nodes = np.asarray([_pt(point) for point in NODES.values()])
        base_nodes = np.asarray([node_id in SUPPORTS for node_id in NODES])
        node_colors = np.where(base_nodes, NODE_BASE, DEFAULT_NODE_COLOR)
        node_sizes = np.where(base_nodes, 22.0, 14.0)
        ax.scatter(
            display_nodes[:, 0],
            display_nodes[:, 1],
            display_nodes[:, 2],
            c=node_colors,
            s=node_sizes,
            depthshade=False,
            linewidths=0.0,
            zorder=3,
            gid="fb_nodes",
        )
    for nid, point in NODES.items():
        if show_ids:
            base = nid in SUPPORTS
            ax.text(*_pt(np.array(point) + [0, (0.62 if base else 0.5), 0]),
                    f"N{nid}", color=INK, fontsize=9, ha="center",
                    fontweight="bold", zorder=6,
                    path_effects=[pe.withStroke(linewidth=3.0, foreground="white")],
                    gid="fb_id_text")

    support_nodes = np.asarray(
        [_pt(NODES[node_id]) for node_id in SUPPORTS],
        dtype=float,
    )
    if len(support_nodes):
        ax.scatter(
            support_nodes[:, 0],
            support_nodes[:, 1],
            support_nodes[:, 2] - 0.45,
            marker="^",
            s=55,
            color=NODE_BASE,
            edgecolors="white",
            linewidths=0.5,
            depthshade=False,
            zorder=4,
            gid="fb_supports",
        )

    # Draw one dashed perimeter around the deck diaphragm, not every tied pair.
    d = model.diaphragm
    if d.constrained_nodes:
        roof_ids = [d.master_node] + d.constrained_nodes
        roof_points = np.asarray([NODES[n] for n in roof_ids], dtype=float)
        by_x = {}
        for point in roof_points:
            key = round(float(point[0]), 8)
            bounds = by_x.setdefault(key, [point.copy(), point.copy()])
            if point[2] < bounds[0][2]:
                bounds[0] = point.copy()
            if point[2] > bounds[1][2]:
                bounds[1] = point.copy()
        lower_edge = [bounds[0] for _, bounds in sorted(by_x.items())]
        upper_edge = [bounds[1] for _, bounds in sorted(by_x.items(), reverse=True)]
        perimeter = np.asarray(
            [_pt(point) for point in lower_edge + upper_edge + lower_edge[:1]],
            dtype=float,
        )
        ax.plot(
            perimeter[:, 0],
            perimeter[:, 1],
            perimeter[:, 2],
            color=DIAPH_COLOR,
            lw=1.4,
            ls=(0, (5, 3)),
            alpha=0.7,
            zorder=3,
        )

    # global axes triad — parked in the clear front-bottom-left corner instead
    # of the model origin, where it used to collide with node N1, its support
    # pyramid, and the column self-weight arrows
    triad_base = np.array([-1.8, -1.8, -1.8])
    for vec, color, lab in (((1, 0, 0), "#C62828", "X"), ((0, 1, 0), "#2E7D32", "Y"),
                            ((0, 0, 1), "#1565C0", "Z")):
        tip = triad_base + np.array(vec) * 1.5
        axis_arrow = ax.quiver(
            *_pt(triad_base),
            *_vec(np.array(vec) * 1.5),
            color=color,
            lw=3.0,
            arrow_length_ratio=0.16,
            zorder=4,
        )
        axis_arrow.set_gid("fb_global_axes")
        ax.text(*_pt(tip + np.array(vec) * 0.14), lab, color=color, fontsize=11,
                fontweight="bold", zorder=5, ha="center",
                path_effects=[pe.withStroke(linewidth=3.2, foreground="white")],
                gid="fb_global_axes")
    # diaphragm legend entry (built here so draw_load_case can reuse it)
    if d.constrained_nodes:
        _draw_structure.diaph_legend = Line2D(
            [0], [0], color=DIAPH_COLOR, lw=1.8, ls="--",
            label=f"Bridge-deck diaphragm \u2014 {len(d.constrained_nodes)} tied nodes")
    else:
        _draw_structure.diaph_legend = Line2D(
            [0], [0], color="#777777", lw=0.0,
            label="none (deck is not rigid in-plane)")


def _panel_block(rows, width=48):
    """Build a neatly aligned monospace key-value panel block.

    rows: list of (key, value) or (None, text) for full-width lines.
    Column width is set by the longest key so values always line up.
    """
    keys = [k for k, _ in rows if k is not None]
    key_w = max((len(k) for k in keys), default=0) + 2
    lines = []
    for key, value in rows:
        if key is None:
            lines.append(f"  {value}")
        else:
            wrapped = textwrap.wrap(str(value), width=width - key_w - 2) or [""]
            lines.append(f"  {key.ljust(key_w)}{wrapped[0]}")
            for extra in wrapped[1:]:
                lines.append(f"  {' ' * key_w}{extra}")
    return "\n".join(lines)


def _draw_line_load(
    ax,
    member_id,
    direction,
    magnitude,
    color,
    show_band,
    alpha,
    lateral=None,
    maximum_magnitude=None,
    extent_points=None,
    arrow_scale=1.0,
):
    """One distributed glyph set. show_band changes the fill only, never the count."""
    axis_direction = np.asarray(
        {"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[direction[0]],
        dtype=float,
    )
    parallel = load_parallel_to_member(member_id, axis_direction)
    stations, arrow, unit, p0, q0 = distributed_glyphs(
        member_id,
        direction,
        magnitude,
        maximum_magnitude, arrow_scale,
    )
    shift = np.zeros(3) if lateral is None else lateral
    p, q = p0 + shift, q0 + shift
    if parallel:
        member_axis = (q0 - p0) / np.linalg.norm(q0 - p0)
        reference = np.eye(3)[int(np.argmin(np.abs(member_axis)))]
        gap = np.cross(member_axis, reference)
        gap = gap / np.linalg.norm(gap) * BAND_GAP_M
    else:
        gap = unit * BAND_GAP_M
    if show_band and not parallel:
        graphics = getattr(ax, "_bridge_load_graphics", None)
        if graphics is not None:
            start, end = (p + (q - p) * t + gap for t in (stations[0], stations[-1]))
            graphics["bands"].append((np.array([_pt(v) for v in (start, end, end + arrow, start + arrow)]),
                                      color, alpha))
        band = Poly3DCollection(
            [[tuple(_pt(p + (q - p) * t + gap)) for t in stations],
             [tuple(_pt(p + (q - p) * t + gap + arrow)) for t in stations]],
            closed=True, facecolor=color, alpha=alpha, edgecolor=color,
            linewidths=1.1, zorder=3, gid="fb_load_band")
        ax.add_collection3d(band)
        t0 = _pt(p + (q - p) * stations[0] + gap + arrow)
        t1 = _pt(p + (q - p) * stations[-1] + gap + arrow)
        ax.plot3D([t0[0], t1[0]], [t0[1], t1[1]], [t0[2], t1[2]],
                  color=color, lw=1.6, alpha=1.0, zorder=4, gid="fb_load_band")
    for t in stations:
        _arrow(
            ax,
            p + (q - p) * t + gap,
            arrow,
            color,
            lw=1.1,
            tip_ball=False,
            extent_points=extent_points,
        )
    return len(stations)


def _draw_applied_glyphs(ax, case, *, show_band, load_color=None, arrow_scale=1.0, extra_legend=None, system=METRIC):
    """Shared visual geometry and engineering legend for both workspaces."""
    graphics = getattr(ax, "_bridge_load_graphics", None)
    legend_items = []
    load_arrow_points = []
    color_for = lambda default: load_color or default

    def quantity(value, unit, precision="g"):
        return f"{display_value(value, unit, system):{precision}} {display_unit(unit, system)}"

    # ---- self-weight: line-load glyphs. Columns are axial, so the band is skipped. ----
    if case.self_weight:
        sw_axis = case.self_weight.direction
        sw_dir = f"{sw_axis}{'+' if case.self_weight.factor >= 0 else '-'}"
        sw_vector = np.zeros(3, dtype=float)
        sw_vector[{"X": 0, "Y": 1, "Z": 2}[sw_axis]] = case.self_weight.factor
        sw_color = color_for(SW_COLOR)
        self_weight_arrow_length = _LOAD_VIEW_ARROW_LENGTH * arrow_scale
        sw_vector = np.clip(sw_vector, -_LOAD_VIEW_ARROW_MAX_LENGTH / self_weight_arrow_length,
                            _LOAD_VIEW_ARROW_MAX_LENGTH / self_weight_arrow_length)
        for member_id, _ni, _nj in MEMBERS:
            p, q = _member_ends(member_id)
            _arrow(
                ax,
                (p + q) / 2,
                sw_vector * self_weight_arrow_length,
                sw_color,
                lw=1.6,
                tip_ball=False,
                extent_points=load_arrow_points,
            )
        total_sw = sum(self_weight_force(m, case)[1] for m, _, _ in MEMBERS)
        legend_items.append(Line2D([0], [0], color=sw_color, lw=2.4,
                                  label=f"Self-weight {DIR_GLYPH[sw_dir]}, "
                                        f"total {quantity(total_sw, 'kN', '.3f')}"))

    # ---- distributed loads: arrows along the member (kN/m, global dir) ----
    # A combination (or any case) can stack more than one distributed load on
    # the SAME member — e.g. dead + live on a roof beam. Drawn at identical
    # positions those bands sit exactly on top of each other and become
    # unreadable, so every load past the first on a given member is nudged
    # sideways, perpendicular to both the member and its own load direction,
    # so stacked loads appear as separate parallel bands instead of one blob.
    dl_seen_on_member = {}
    dl_groups = {}
    max_distributed_magnitude = max(
        (abs(load.magnitude) for load in case.distributed_loads),
        default=0.0,
    )
    for dl in case.distributed_loads:
        p0, q0 = _member_ends(dl.member_id)
        d = np.array({"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[dl.direction[0]])
        stack_idx = dl_seen_on_member.get(dl.member_id, 0)
        dl_seen_on_member[dl.member_id] = stack_idx + 1
        axis = q0 - p0
        axis = axis / (np.linalg.norm(axis) + 1e-9)
        perp = np.cross(axis, d)
        perp_n = np.linalg.norm(perp)
        perp = perp / perp_n if perp_n > 1e-6 else np.array([0.0, 0.0, 1.0])
        lateral = perp * 0.30 * stack_idx
        load_glyph_color = color_for(DIR_COLOR[dl.direction])
        _draw_line_load(ax, dl.member_id, dl.direction, dl.magnitude,
                        load_glyph_color, show_band, BAND_ALPHA, lateral,
                        max_distributed_magnitude, load_arrow_points, arrow_scale)
        group = (
            dl.direction,
            dl.magnitude,
            dl.unit,
            dl.distribution_type,
        )
        dl_groups.setdefault(group, []).append(dl.member_id)
    for (direction, magnitude, unit, _distribution_type), member_ids in dl_groups.items():
        legend_items.append(Line2D(
            [0], [0], color=color_for(DIR_COLOR[direction]), lw=2.4,
            label=f"{quantity(magnitude, unit)} UDL {DIR_GLYPH[direction]} "
                  f"({len(member_ids)} members)",
        ))

    # ---- member point loads at conceptual location (no new node) ----
    pl_seen_on_member = {}
    pl_groups = {}
    max_point_magnitude = max(
        (abs(load.magnitude) for load in case.point_loads),
        default=0.0,
    )
    for pl in case.point_loads:
        p, q = _member_ends(pl.member_id)
        d = np.array({"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[pl.direction[0]])
        sign = (-1.0 if pl.direction.endswith("-") else 1.0) * np.sign(pl.magnitude)
        if not sign:
            continue
        origin = p + (q - p) * pl.location
        stack_idx = pl_seen_on_member.get(pl.member_id, 0)
        pl_seen_on_member[pl.member_id] = stack_idx + 1
        # stagger a second/third point load at the same spot sideways, and
        # drop its label further so stacked labels don't overlap either
        stagger = stack_idx * 0.55
        # arrow only — no floating "6 kN @ 50%" text on the model itself.
        # That text (one per load) was landing on whichever member/node
        # happened to be nearby on screen and was the biggest source of the
        # clutter around busy nodes; the exact number is in the legend
        # instead, and the arrow + tip ball still shows location/direction.
        load_glyph_color = color_for(DIR_COLOR[pl.direction])
        arrow_length = float(
            _scale_display_values(
                np.asarray([abs(pl.magnitude)]),
                max_point_magnitude,
                _LOAD_VIEW_ARROW_LENGTH,
                scale=arrow_scale,
                max_length=_LOAD_VIEW_ARROW_MAX_LENGTH,
            )[0]
        )
        _arrow(ax, origin + [stagger, -0.12, 0], d * sign * arrow_length,
               load_glyph_color, headroom=0.5, lw=2.7,
               extent_points=load_arrow_points)
        group = (pl.direction, pl.magnitude, pl.unit, pl.location)
        pl_groups.setdefault(group, []).append(pl.member_id)
    for (direction, magnitude, unit, location), member_ids in pl_groups.items():
        legend_items.append(Line2D(
            [0], [0], color=color_for(DIR_COLOR[direction]), lw=2.4,
            label=f"{quantity(magnitude, unit)} point {DIR_GLYPH[direction]} "
                  f"@ {location:.0%} ({len(member_ids)} members)",
        ))

    # ---- temperature loads: red/blue member overlays; temperature is not force ----
    member_ends = {member_id: (node_i, node_j) for member_id, node_i, node_j in MEMBERS}
    for tl in case.temperature_loads:
        if abs(tl.temperature_change) < 1e-12:
            continue
        thermal_color = "#C62828" if tl.temperature_change > 0 else "#1565C0"
        sign = "+" if tl.temperature_change > 0 else "\u2212"
        thermal_segments = []
        for member_id in tl.member_ids:
            node_i, node_j = member_ends[member_id]
            thermal_segments.append(
                (_pt(NODES[node_i]), _pt(NODES[node_j]))
            )
        if thermal_segments:
            if graphics is not None:
                graphics["lines"].append((thermal_segments, thermal_color))
            ax.add_collection3d(
                Line3DCollection(
                    thermal_segments,
                    colors=thermal_color,
                    linewidths=4.5,
                    alpha=0.9,
                    zorder=6,
                    gid="fb_members",
                )
            )

        arrow_length = min(
            _LOAD_VIEW_ARROW_LENGTH * 1.5 * arrow_scale,
            _LOAD_VIEW_ARROW_MAX_LENGTH,
        )
        for member_id in tl.member_ids[::4]:
            node_i, node_j = member_ends[member_id]
            p = np.asarray(NODES[node_i], dtype=float)
            q = np.asarray(NODES[node_j], dtype=float)
            axis = (q - p) / np.linalg.norm(q - p)
            midpoint = (p + q) / 2.0
            half_arrow = axis * (arrow_length / 2.0)
            for direction in (-1.0, 1.0):
                arrow_vector = direction * half_arrow
                origin = midpoint if tl.temperature_change > 0 else midpoint + arrow_vector
                if tl.temperature_change < 0:
                    arrow_vector = -arrow_vector
                load_arrow_points.extend(
                    (origin, origin + arrow_vector)
                )
                if graphics is not None:
                    graphics["arrows"].append((_pt(origin), _pt(origin + arrow_vector), thermal_color))
                ax.quiver(
                    *_pt(origin),
                    *_vec(arrow_vector),
                    color=thermal_color,
                    lw=2.0,
                    arrow_length_ratio=0.2,
                    pivot="tail",
                    zorder=7,
                    gid="fb_load_arrow",
                )
        legend_items.append(Line2D(
            [0], [0], color=thermal_color, lw=2.2,
            label=f"{len(tl.member_ids)} members {sign}{quantity(abs(tl.temperature_change), 'Δ°C')} "
                  "(thermal strain)"))

    # ---- nodal loads ----
    # A combination can put more than one nodal load on the same node in the
    # same rough direction (e.g. wind X + a live-load nodal reaction on N5) —
    # stagger each extra one so the arrows/labels fan out instead of stacking.
    if any(load.mx or load.my or load.mz for load in case.nodal_loads):
        legend_items.append(Line2D(
            [0], [0], color=color_for("#6C3E87"), label=f"Nodal couples ({display_unit('kN.m', system)})"
        ))
        for load in case.nodal_loads:
            for axis, name, value in zip(np.eye(3), "XYZ", (load.mx, load.my, load.mz)):
                if abs(value) <= 1e-12:
                    continue
                center = np.asarray(NODES[load.node_id])
                positions = render_geometry.moment_glyph(center, axis, value, _LOAD_VIEW_ARROW_LENGTH * 0.45 * arrow_scale)
                segments = positions[:, :, (0, 2, 1)]
                color = color_for("#6C3E87")
                label = f"N{load.node_id} M{name} {quantity(value, 'kN.m', '+g')}"
                anchor = _pt(center + axis * 1.1)
                ax.add_collection3d(Line3DCollection(segments, colors=color, linewidths=1.8))
                ax.text(*anchor, label, color=color, fontsize=8)
                if graphics is not None:
                    graphics["lines"].append((segments, color))
                    graphics["labels"].append((anchor, label))

    nl_seen_on_node = {}
    nl_groups = {}
    max_nodal_force = max(
        (float(np.linalg.norm((nl.fx, nl.fy, nl.fz))) for nl in case.nodal_loads),
        default=0.0,
    )
    max_arrow_length = _LOAD_VIEW_ARROW_LENGTH
    for nl in case.nodal_loads:
        v = np.array([nl.fx, nl.fy, nl.fz])
        mag = float(np.linalg.norm(v))
        if mag <= 0.0 or max_nodal_force <= 0.0:
            continue
        axis = int(np.argmax(np.abs(v)))
        sign = "+" if v[axis] > 0 else "-"
        dname = "XYZ"[axis] + sign
        stack_idx = nl_seen_on_node.get(nl.node_id, 0)
        nl_seen_on_node[nl.node_id] = stack_idx + 1
        # push the arrow origin slightly along its own direction so the label
        # never covers the node ID text; extra loads on the same node also
        # fan out perpendicular to the load so they stay visually separate
        off = v / (mag + 1e-9) * 0.35
        if stack_idx:
            perp = np.cross(v, [0.0, 1.0, 0.0])
            perp_n = np.linalg.norm(perp)
            if perp_n > 1e-6:
                off = off + (perp / perp_n) * 0.40 * stack_idx
        arrow_length = float(
            _scale_display_values(
                np.asarray([mag]),
                max_nodal_force,
                max_arrow_length,
                scale=arrow_scale,
                max_length=_LOAD_VIEW_ARROW_MAX_LENGTH,
            )[0]
        )
        arrow_vector = v / mag * arrow_length
        load_glyph_color = color_for(DIR_COLOR[dname])
        _arrow(
            ax,
            np.array(NODES[nl.node_id]) + off,
            arrow_vector,
            load_glyph_color,
            headroom=0.0,
            lw=2.7,
            tip_ball=False,
            extent_points=load_arrow_points,
        )
        nl_groups.setdefault(dname, []).append((nl.node_id, mag))
    for direction, node_loads in nl_groups.items():
        direction_total = sum(magnitude for _node_id, magnitude in node_loads)
        legend_items.append(Line2D(
            [0], [0], color=color_for(DIR_COLOR[direction]), lw=2.4,
            label=f"{_fmt_kn(display_value(direction_total, 'kN', system))} {display_unit('kN', system)} "
                  f"{DIR_GLYPH[direction]} ({len(node_loads)} nodes; max {quantity(max_nodal_force, 'kN', '.3f')})",
        ))

    for line in extra_legend or []:
        legend_items.append(Line2D([0], [0], color=INK, lw=0.0,
                                   label=line))

    if legend_items:
        legend_items.append(Line2D([], [], color=INK, lw=0,
                                   label=f"Graphic scale ×{arrow_scale:g} · forces normalized by load type"))
    return legend_items, load_arrow_points


def draw_load_case(model: FrameModel, case: LoadCase, save_path: Optional[Path] = None,
                   show_grid: bool = True, title_override: str = "",
                   show_band: bool = True, extra_legend: Optional[list] = None,
                   load_color: Optional[str] = None, show_ids: bool = False,
                   show_nodes: bool = True, show_loads: bool = True, *,
                   graphics=None, arrow_scale=1.0, embedded=False, system=METRIC):
    """Render one load case; load_color optionally overrides its glyph colors."""
    if not show_loads:
        case = LoadCase(id=case.id, name="Bridge Structure", category="Structure")
    create_figure = Figure if embedded else plt.figure
    fig = create_figure(figsize=(16, 9.5), facecolor=WARM_CREAM)
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], projection="3d")
    ax._bridge_load_graphics = graphics
    ax.set_position([0, 0, 1, 1])
    ax.set_facecolor(WARM_CREAM)
    try:
        ax.patch.set_facecolor(WARM_CREAM)
        ax.patch.set_alpha(1.0)
    except Exception:
        pass
    _draw_structure(
        ax,
        model,
        show_ids=show_ids,
        show_grid=show_grid,
        base_member_color="#000000",
        show_nodes=show_nodes,
    )
    # force seamless background (no white 3D box)
    ax.set_facecolor(WARM_CREAM)
    try:
        ax.patch.set_facecolor(WARM_CREAM)
        ax.patch.set_alpha(1.0)
    except Exception:
        pass
    for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane.set_facecolor(WARM_CREAM)
        pane.set_alpha(1.0)
        pane.set_edgecolor(WARM_CREAM)


    legend_items, load_arrow_points = _draw_applied_glyphs(
        ax, case, show_band=show_band, load_color=load_color,
        arrow_scale=arrow_scale, extra_legend=extra_legend, system=system,
    )

    # Display axes: X = model X, Y = model Z, Z (vertical) = model Y.
    # Use each coordinate's actual span; using the bridge length on all three
    # axes made the short height and width nearly invisible.
    model_points = np.asarray(list(NODES.values()), dtype=float)
    x_min, y_min, z_min = model_points.min(axis=0)
    x_max, y_max, z_max = model_points.max(axis=0)
    x_span = max(x_max - x_min, 1.0)
    y_span = max(y_max - y_min, 1.0)
    z_span = max(z_max - z_min, 1.0)
    x_pad = max(2.6, x_span * 0.02)
    width_pad = max(1.5, z_span * 0.25)
    height_pad = max(2.6, y_span * 0.06)
    x_limits = [x_min - x_pad, x_max + x_pad]
    width_limits = [z_min - width_pad, z_max + width_pad]
    height_limits = [y_min - height_pad, y_max + height_pad]
    if load_arrow_points:
        arrow_points = np.asarray(load_arrow_points, dtype=float)
        x_limits[0] = min(x_limits[0], float(arrow_points[:, 0].min()))
        x_limits[1] = max(x_limits[1], float(arrow_points[:, 0].max()))
        width_limits[0] = min(width_limits[0], float(arrow_points[:, 2].min()))
        width_limits[1] = max(width_limits[1], float(arrow_points[:, 2].max()))
        height_limits[0] = min(height_limits[0], float(arrow_points[:, 1].min()))
        height_limits[1] = max(height_limits[1], float(arrow_points[:, 1].max()))
    ax.set_xlim(*x_limits)
    ax.set_ylim(*width_limits)
    ax.set_zlim(*height_limits)
    for axis_obj in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis_obj.set_major_locator(MaxNLocator(nbins=4, integer=True))
        if system == ENGLISH:
            axis_obj.set_major_formatter(FuncFormatter(lambda value, _: f"{display_value(value, 'm', system):g}"))
    diaph_leg = getattr(_draw_structure, "diaph_legend", None)
    if diaph_leg is not None:
        legend_items.append(diaph_leg)
    # Slightly exaggerate cross-bridge depth for a legible 3D view while
    # keeping the bridge's true length and tower height proportions.
    display_x_span = x_limits[1] - x_limits[0]
    display_width = max(width_limits[1] - width_limits[0], display_x_span * 0.12)
    display_height = height_limits[1] - height_limits[0]
    ax.set_box_aspect(
        [display_x_span, display_width, display_height],
        zoom=1.0,
    )
    ax.view_init(elev=22, azim=-50)
    unit = display_unit("m", system)
    ax.set_xlabel(f"X ({unit})", color=INK, fontsize=10, labelpad=12)
    ax.set_ylabel(f"Z ({unit})", color=INK, fontsize=10)
    ax.set_zlabel(f"Y ({unit}) \u2191", color=INK, fontsize=10, labelpad=8)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.set_rotate_label(False)  # keep axis labels horizontal / readable
    ax.tick_params(labelsize=8, colors="#6A5A8E", pad=1)
    # Title block: bold case line with a smaller, lighter subtitle placed
    # below it via fig.text so they never overlap the 3D axes.
    # Title block: bold case line centered over the 3D axes, with a lighter
    # subtitle beneath it, and the legend below BOTH so the three blocks can
    # never collide (case 5/7 legends are wide, so they get the full width).
    title_line = title_override or f"BRIDGE LOAD CASE {case.id} — {case.name}   ({case.category})"
    title_fontsize = min(14.0, max(8.0, fig.get_figwidth() * 1.6))
    subtitle_width = max(40, int(fig.get_figwidth() * 9))
    subtitle_fontsize = min(8.5, max(6.8, fig.get_figwidth() * 0.7))
    fig.text(0.5, 0.985, title_line,
             ha="center", va="top", fontsize=title_fontsize,
             fontweight="bold", color=INK, zorder=20)
    fig.text(0.5, 0.952,
             "\n".join(textwrap.wrap(case.description, width=subtitle_width)),
             ha="center", va="top", fontsize=subtitle_fontsize,
             color="#6A5A8E", zorder=20)
    if legend_items:
        n_items = len(legend_items)
        # scale columns/font to the item count so a heavily-loaded combination
        # (even after merging) still fits inside the figure instead of
        # spilling past the top edge of the canvas
        if n_items > 9:
            ncols, leg_fs = 3, 7
        elif n_items > 4:
            ncols, leg_fs = 2, 8
        else:
            ncols, leg_fs = 1, 8
        # figure-level legend pinned below the title block, top-left:
        # clear of title, subtitle, bottom axis labels, and the right panel
        leg = fig.legend(handles=legend_items,
                         title=f"BRIDGE LOADS — CASE {case.id}", title_fontsize=9,
                         loc="upper left", bbox_to_anchor=(0.015, 0.905), fontsize=leg_fs,
                         ncol=ncols, columnspacing=1.0,
                         handlelength=1.5, handletextpad=0.6,
                         facecolor=LIGHT_LINEN, edgecolor=MUTED_TAN, framealpha=0.94,
                         labelcolor=INK, borderpad=0.8, labelspacing=0.45)
        leg.get_title().set_fontweight("bold")
        leg.get_title().set_color(INK)
        leg.set_zorder(10)
    # Full case details are shown in the Load View sidebar; keep the plot area
    # free of a duplicate panel so the bridge and load numbers can be larger.
    if save_path:
        fig.savefig(save_path, dpi=200, bbox_inches="tight", facecolor=WARM_CREAM)
        print(f"Viewer figure saved: {save_path}")
    return fig


def _combination_load_view(model, combo):
    """Assemble the factored graphical case without changing the solver model."""
    import copy as _copy

    view = LoadCase(id=9000 + combo.id, name=combo.name,
                    category=f"Combination ({combo.design_method})",
                    description=f"{combo.name} \u2014 {combo.source}")
    by_id = {c.id: c for c in model.load_cases}

    dl_totals = {}      # (member_id, direction) -> [magnitude, unit, distribution_type]
    pl_totals = {}      # (member_id, direction, location) -> [magnitude, unit]
    nl_totals = {}      # node_id -> [fx, fy, fz, mx, my, mz, unit]
    sw_factor, sw_ref = 0.0, None

    for case_id, factor in combo.factors.items():
        case = by_id[case_id]
        if case.self_weight:
            sw_factor += case.self_weight.factor * factor
            sw_ref = case.self_weight
        for dl in case.distributed_loads:
            entry = dl_totals.setdefault((dl.member_id, dl.direction),
                                         [0.0, dl.unit, dl.distribution_type])
            entry[0] += dl.magnitude * factor
        for pl in case.point_loads:
            entry = pl_totals.setdefault(
                (pl.member_id, pl.direction, pl.location), [0.0, pl.unit])
            entry[0] += pl.magnitude * factor
        for nl in case.nodal_loads:
            entry = nl_totals.setdefault(nl.node_id, [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, nl.unit])
            entry[0] += nl.fx * factor; entry[1] += nl.fy * factor; entry[2] += nl.fz * factor
            entry[3] += nl.mx * factor; entry[4] += nl.my * factor; entry[5] += nl.mz * factor
        for tl in case.temperature_loads:
            view.temperature_loads.append(TemperatureLoad(
                tl.member_ids, tl.temperature_change * factor,
                tl.reference_temperature, tl.unit, tl.load_case_id))

    if sw_ref is not None and abs(sw_factor) > 1e-9:
        sw = _copy.copy(sw_ref)
        sw.factor = sw_factor
        view.self_weight = sw
    for (member_id, direction), (mag, unit, dist_type) in dl_totals.items():
        if abs(mag) < 1e-9:
            continue
        if mag < 0:
            direction, mag = direction[0] + ("-" if direction[1] == "+" else "+"), -mag
        view.distributed_loads.append(
            MemberDistributedLoad(member_id, direction, mag, dist_type, unit))
    for (member_id, direction, loc), (mag, unit) in pl_totals.items():
        if abs(mag) < 1e-9:
            continue
        if mag < 0:
            direction, mag = direction[0] + ("-" if direction[1] == "+" else "+"), -mag
        view.point_loads.append(MemberPointLoad(member_id, loc, direction, mag, unit))
    for node_id, (fx, fy, fz, mx, my, mz, unit) in nl_totals.items():
        if all(abs(v) < 1e-9 for v in (fx, fy, fz, mx, my, mz)):
            continue
        view.nodal_loads.append(NodalLoad(node_id, fx, fy, fz, mx, my, mz, "", unit))

    return view


def render_combination(model: FrameModel, combo: LoadCombination,
                       save_path: Optional[Path] = None, show_grid: bool = True,
                       show_band: bool = True, show_ids: bool = False,
                       show_nodes: bool = True, show_loads: bool = True,
                       title_override: str = "", *, graphics=None, arrow_scale=1.0,
                       embedded=False, system=METRIC):
    """Render a combination: each referenced case's loads scaled by its factor,
    then MERGED per member/node so the picture shows one net glyph per member
    or node — not one per contributing case stacked on top of each other.

    Combining first (instead of drawing dead, live, wind, ... as separate
    overlapping arrows on the same beam) is what keeps a combination
    readable: the drawing shows the combination's actual total load, which is
    what a combination represents. A beam carrying 1.2 x 5 kN/m dead plus
    1.6 x 3 kN/m live draws and labels ONE 10.8 kN/m band, not two stacked
    bands with duplicate legend lines.

    The MAGNITUDES shown are the factored, SUMMED totals. A viewer-only
    scaled/merged copy of each case is composed; the underlying load data is
    never modified.
    """
    view = _combination_load_view(model, combo)
    fig = draw_load_case(
        model,
        view,
        save_path,
        show_grid=show_grid,
        title_override=title_override or (
            f"Bridge combination \u2014 {combo.name} ({combo.design_method})"
        ),
        show_band=show_band,
        show_ids=show_ids,
        show_nodes=show_nodes,
        show_loads=show_loads,
        graphics=graphics, arrow_scale=arrow_scale, embedded=embedded, system=system,
    )
    return fig

def render_all(model: FrameModel):
    """Render one PNG per load case (req. 12)."""
    paths = []
    for case in model.load_cases:
        safe = case.name.replace(" ", "_").replace("/", "-")
        path = OUTPUT_DIR / f"rev3_loads_case{case.id}_{safe}.png"
        fig = draw_load_case(model, case, path)
        plt.close(fig)
        paths.append(path)
    return paths


_EXCEPTION_HOOK_ACTIVE = False


def _install_exception_hook() -> None:
    """Show unexpected errors in a dialog instead of letting PyQt abort the app."""
    previous = sys.excepthook

    def hook(exc_type, exc, tb) -> None:
        global _EXCEPTION_HOOK_ACTIVE
        if issubclass(exc_type, KeyboardInterrupt) or _EXCEPTION_HOOK_ACTIVE:
            previous(exc_type, exc, tb)
            return
        _EXCEPTION_HOOK_ACTIVE = True
        details = "".join(traceback.format_exception(exc_type, exc, tb))
        if sys.stderr is not None:
            sys.stderr.write(details)
        try:
            if QApplication.instance() is not None:
                box = QMessageBox(
                    QMessageBox.Icon.Critical,
                    "Unexpected error",
                    f"{exc_type.__name__}: {exc}\n\nThe application is still running.",
                )
                box.setDetailedText(details)
                box.exec()
        finally:
            _EXCEPTION_HOOK_ACTIVE = False

    sys.excepthook = hook


def main() -> None:
    _install_exception_hook()
    set_taskbar_identity()
    app = QApplication(sys.argv)
    app.setApplicationName(NAME)
    app.setApplicationDisplayName(NAME)
    app.setDesktopFileName(NAME)
    app.setWindowIcon(application_icon())
    app.setStyle("Fusion")
    apply_application_style(app, appearance_settings().value("appearance/theme", "Light", type=str))
    splash = QSplashScreen(QPixmap(str(STACKED_LOGO)).scaledToWidth(440, Qt.TransformationMode.SmoothTransformation))
    splash.setAccessibleName(f"{NAME} — {SUBTITLE}")
    splash.show()
    app.processEvents()
    window = SolverApp()
    splash.finish(window)
    if len(sys.argv) == 2 and Path(sys.argv[1]).suffix.lower() == PROJECT_SUFFIX:
        QTimer.singleShot(0, lambda: window._start_database(Path(sys.argv[1])))
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
