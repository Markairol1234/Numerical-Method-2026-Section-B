#!/usr/bin/env python3
"""
Solver 5 -- 3D space-frame solver (Millau Viaduct theme).
Based on rev5.py by Cyril John T. Jamison

Run:
    python SOLVER.py
"""

from builtins import float
import sys
import os
import json as _json
from dataclasses import dataclass, field
from typing import List, Optional, Dict
from enum import Enum

import time
import numpy as np

# pyright: reportMissingImports=false
try:
    from PyQt6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QSplitter, QComboBox, QLabel, QPushButton, QTableWidget, QTableWidgetItem,
        QTabWidget, QCheckBox, QMessageBox, QFileDialog,
        QStatusBar, QMenuBar, QMenu,
        QHeaderView, QFrame, QScrollArea, QAbstractItemView,
        QDialog, QDialogButtonBox, QToolTip,
        QTreeWidget, QTreeWidgetItem, QToolButton, QButtonGroup, QLineEdit, QTextBrowser, QDoubleSpinBox, QSlider
    )
    from PyQt6.QtGui import (QIcon, QAction, QKeySequence, QFont, QColor, QPalette, QPainter,
                             QPolygonF, QPen, QBrush, QPainterPath, QTransform, QFontMetricsF, QLinearGradient)
    from PyQt6.QtCore import Qt, QEvent, QObject, QPoint, QPointF, QRectF, QTimer
except ImportError:
    try:
        from PyQt5.QtWidgets import (
            QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
            QSplitter, QComboBox, QLabel, QPushButton, QTableWidget, QTableWidgetItem,
            QTabWidget, QCheckBox, QMessageBox, QFileDialog,
            QStatusBar, QMenuBar, QMenu,
            QHeaderView, QFrame, QScrollArea, QAbstractItemView,
            QDialog, QDialogButtonBox, QToolTip,
            QTreeWidget, QTreeWidgetItem, QToolButton, QButtonGroup, QLineEdit, QTextBrowser, QDoubleSpinBox, QSlider
        )
        from PyQt5.QtGui import (QIcon, QAction, QKeySequence, QFont, QColor, QPalette, QPainter,
                                 QPolygonF, QPen, QBrush, QPainterPath, QTransform, QFontMetricsF, QLinearGradient)
        from PyQt5.QtCore import Qt, QEvent, QObject, QPoint, QPointF, QRectF, QTimer
    except ImportError as exc:
        raise ImportError("PyQt6 or PyQt5 must be installed to run this application.") from exc

import matplotlib  # type: ignore[reportMissingModuleSource]
matplotlib.use('QtAgg')
try:
    from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas  # type: ignore[reportMissingModuleSource]
except ImportError:
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure  # type: ignore[reportMissingModuleSource]
from mpl_toolkits.mplot3d import proj3d
from mpl_toolkits.mplot3d.art3d import Poly3DCollection, Line3DCollection
from matplotlib.ticker import NullFormatter


CLIP_W = 0.02
class ClipPoly3D(Poly3DCollection):
    """Poly3DCollection with real near-plane clipping in perspective views.
    Stock matplotlib projects vertices that lie beside / behind the camera with w ~ 0 or negative, so big ground, cliff and road polygons
    explode across the whole screen whenever the camera is low or inside the scene - the driver and spectator cameras. Every polygon that
    crosses the near plane is clipped (Sutherland-Hodgman, in world space - w is affine in it) before matplotlib sees it."""
    def _prep(self):
        if hasattr(self, '_f0'): return
        f = np.asarray(self._faces, float); inv = np.asarray(self._invalid_vertices, bool)
        if f.ndim != 3 or f.shape[1] < 3: self._f0 = None; return
        if inv.ndim != 2: inv = np.zeros(f.shape[:2], bool)
        self._f0 = np.concatenate([f, f[:, -1:, :]], axis=1)                                    # one spare vertex slot for the clipped polygon
        self._i0 = np.concatenate([inv, inv[:, -1:]], axis=1); self._f_orig = f; self._i_orig = inv
    def do_3d_projection(self):
        persp = False
        try:
            ax = self.axes; persp = ax is not None and np.isfinite(getattr(ax, '_focal_length', np.inf))
        except Exception: pass
        if not persp:
            if hasattr(self, '_f_orig') and self._faces is not self._f_orig: self._faces = self._f_orig; self._invalid_vertices = self._i_orig
            return super().do_3d_projection()
        self._prep()
        if self._f0 is None: return super().do_3d_projection()
        M = np.asarray(ax.M); F = self._f0.copy(); I = self._i0.copy()
        w = F[..., 0] * M[3, 0] + F[..., 1] * M[3, 1] + F[..., 2] * M[3, 2] + M[3, 3]
        w[I] = 1.0
        near = CLIP_W; behind = w < near
        anyb = behind[:, :-1].any(axis=1)
        if anyb.any():
            allb = behind[:, :-1].all(axis=1)
            I[allb] = True
            for k in np.where(anyb & ~allb)[0]:
                nv = F.shape[1] - 1; P = F[k, :nv]; wk = w[k, :nv]; out = []
                for q in range(nv):
                    p0, p1, w0, w1 = P[q], P[(q + 1) % nv], wk[q], wk[(q + 1) % nv]
                    in0, in1 = w0 >= near, w1 >= near
                    if in0: out.append(p0)
                    if in0 != in1: out.append(p0 + (near - w0) / (w1 - w0) * (p1 - p0))
                out = out[:nv + 1]
                if len(out) < 3: I[k] = True; continue
                while len(out) < nv + 1: out.append(out[-1])
                F[k] = np.array(out)
        self._faces = F; self._invalid_vertices = I
        try: return super().do_3d_projection()
        finally: pass

class FastLine3D(Line3DCollection):
    """Line3DCollection that projects every segment with one numpy call and draws them as a single compound path
    (the stock class builds one Path object per segment on every frame, which dominates redraw time)."""
    def __init__(self, segs, **kw):
        kw.setdefault('facecolors', 'none')
        super().__init__(segs, **kw)
        self.set_facecolor('none')
        self._S = np.asarray(segs, float).reshape(-1, 2, 3)
    def do_3d_projection(self):
        from matplotlib.path import Path
        M = self.axes.M; pts = self._S.reshape(-1, 3)
        h = pts @ M[:3, :3].T + M[:3, 3]; w = pts @ M[3, :3] + M[3, 3]
        xy = h[:, :2] / w[:, None]; zz = h[:, 2] / w
        n = len(self._S)
        codes = np.tile(np.array([Path.MOVETO, Path.LINETO], np.uint8), n)
        if n > 1:                                   # two paths: keeps matplotlib off its filled single-path fast branch
            m = (n // 2) * 2
            self._paths = [Path(xy[:m], codes[:m]), Path(xy[m:], codes[m:])] if m < 2 * n else [Path(xy[:m], codes[:m])]
        else: self._paths = [Path(xy, codes)]
        self.stale = True
        return float(zz.min()) if len(zz) else 0.0

# =============================================================================
#                          SOLVER CORE
# =============================================================================
class Quantity(Enum):
    LENGTH_GEOM="length_geom"; LENGTH_SECTION="length_section"; AREA="area"
    INERTIA="inertia"; SECTION_MODULUS="section_modulus"; FORCE="force"
    MOMENT="moment"; STRESS="stress"; UNIT_WEIGHT="unit_weight"; THERMAL="thermal"

@dataclass(frozen=True)
class _Factor:
    to_metric: float; base_system: str; imperial_label: str; metric_label: str

_KIP_TO_KN=4.4482216152605; _FT_TO_M=0.3048
_CONVERSION_TABLE = {
    Quantity.LENGTH_GEOM:     _Factor(_FT_TO_M,             "metric",   "ft",     "m"),
    Quantity.LENGTH_SECTION:  _Factor(25.4,                 "imperial", "in",     "mm"),
    Quantity.AREA:            _Factor(645.16,               "imperial", "in^2",   "mm^2"),
    Quantity.INERTIA:         _Factor(416231.4256,          "imperial", "in^4",   "mm^4"),
    Quantity.SECTION_MODULUS: _Factor(16387.064,            "imperial", "in^3",   "mm^3"),
    Quantity.FORCE:           _Factor(_KIP_TO_KN,           "imperial", "kip",    "kN"),
    Quantity.MOMENT:          _Factor(_KIP_TO_KN*_FT_TO_M,  "imperial", "kip*ft", "kN*m"),
    Quantity.STRESS:          _Factor(6.894757293168361,    "imperial", "ksi",    "MPa"),
    Quantity.UNIT_WEIGHT:     _Factor(157.08746384624624,   "imperial", "k/ft^3", "kN/m^3"),
    Quantity.THERMAL:         _Factor(18.0,                 "imperial", "1e-5/F", "1e-6/C"),
}
_SI_PREFIX_ADJUST = {
    Quantity.LENGTH_GEOM:1.0, Quantity.LENGTH_SECTION:1e-3, Quantity.AREA:1e-6,
    Quantity.INERTIA:1e-12, Quantity.SECTION_MODULUS:1e-9, Quantity.FORCE:1e3,
    Quantity.MOMENT:1e3, Quantity.STRESS:1e6, Quantity.UNIT_WEIGHT:1e3,
    Quantity.THERMAL:1e-6,
}

class UnitSystem:
    def __init__(self, system: str = "metric"):
        if system not in ("imperial", "metric"): raise ValueError("Bad units.")
        self.system = system
    def convert(self, v, q):
        if v is None: return None
        f = _CONVERSION_TABLE[q]
        if self.system == f.base_system: return v
        if f.base_system == "imperial" and self.system == "metric": return v*f.to_metric
        if f.base_system == "metric"   and self.system == "imperial": return v/f.to_metric
        return v
    def label(self, q):
        f = _CONVERSION_TABLE[q]
        return f.metric_label if self.system == "metric" else f.imperial_label

def to_si(v: Optional[float], q: Quantity) -> Optional[float]:
    if v is None: return None
    f = _CONVERSION_TABLE[q]; a = _SI_PREFIX_ADJUST[q]
    if a is None: raise ValueError("No SI mapping.")
    return (v if f.base_system == "metric" else v*f.to_metric) * a

def from_si(v: Optional[float], q: Quantity) -> Optional[float]:
    if v is None: return None
    f = _CONVERSION_TABLE[q]; a = _SI_PREFIX_ADJUST[q]
    if a is None: raise ValueError("No SI mapping.")
    m = v/a
    return m if f.base_system == "metric" else m/f.to_metric

@dataclass(frozen=True)
class Material:
    key: str; category: str; E: float; G: float; nu: float
    Fy: float; Fu: Optional[float]; density: float; therm: float

class MaterialLibrary:
    def __init__(self):
        self._materials = {
            "A36 Gr.36":  Material("A36 Gr.36",  "Hot Rolled", 29000, 11154, 0.30, 36, 58,   0.49,  0.65),
            "A992":       Material("A992",       "Hot Rolled", 29000, 11154, 0.30, 50, 58,   0.49,  0.65),
            "A572 Gr.50": Material("A572 Gr.50", "Hot Rolled", 29000, 11154, 0.30, 50, 58,   0.49,  0.65),
            "Conc4000NW": Material("Conc4000NW", "Concrete",   3644,  1584,  0.15, 4,  None, 0.145, 0.60),
            "6061-T6":    Material("6061-T6",    "Aluminum",   10100, 3787.5, 0.33, 35, 38,  0.173, 1.30),
            "CableSteel": Material("CableSteel", "Cable",      28000, 11000, 0.30, 250, 300, 0.49,  0.65),
            "Conc8500HP": Material("Conc8500HP", "Concrete",   5255,  2285,  0.15, 8.5, None, 0.159, 0.55),
        }
    def get(self, k): return self._materials[k]
    def exists(self, k): return k in self._materials
    def keys(self): return sorted(self._materials.keys())

@dataclass(frozen=True)
class Section:
    label: str; A: float; d: float; Ix: float; Zx: float; Sx: float
    rx: float; Iy: float; Zy: float; Sy: float; ry: float; J: float

def _sec_m(label, A, Iv, Ih, J, depth, width):
    a = A / 6.4516e-4
    iv = Iv / 4.16231426e-7; ih = Ih / 4.16231426e-7; j = J / 4.16231426e-7
    d = depth * 39.3701; w = width * 39.3701
    sx = iv / (d / 2.0); sy = ih / (w / 2.0)
    return Section(label, a, d, iv, sx * 1.1, sx, (iv / a) ** 0.5,
                   ih, sy * 1.1, sy, (ih / a) ** 0.5, j)

class SectionLibrary:
    def __init__(self):
        self._sections = {
            "W6X9":   Section("W6X9",   2.68, 5.90, 16.4, 6.23, 5.56, 2.47, 2.20, 1.72, 1.11, 0.905, 0.0405),
            "W8X24":  Section("W8X24",  7.08, 7.93, 82.7, 23.1, 20.9, 3.42, 18.3, 8.57, 5.63, 1.61,  0.346),
            "W10X19": Section("W10X19", 5.62, 10.2, 96.3, 21.6, 18.8, 4.14, 4.29, 3.35, 2.14, 0.874, 0.233),
            "W12X40": Section("W12X40", 11.7, 11.9, 307,  57.0, 51.5, 5.13, 44.1, 16.8, 11.0, 1.94,  0.906),
            "W14X30": Section("W14X30", 8.85, 13.8, 291,  47.3, 42.0, 5.73, 19.6, 8.99, 5.82, 1.49,  0.380),
            "DeckBox":  _sec_m("DeckBox",  0.25,  0.05,  0.05,  0.02,  0.80, 1.00),
            "DeckEdge": _sec_m("DeckEdge", 0.15,  0.02,  0.02,  0.01,  0.60, 0.60),
            "DeckCross":_sec_m("DeckCross",0.06,  0.05,  0.50,  0.03,  1.00, 1.00),
            "DeckChord":_sec_m("DeckChord",0.55,  0.05,  0.05,  0.04,  1.00, 1.00),
            "DeckWeb":  _sec_m("DeckWeb",  0.08,  0.004, 0.004, 0.002, 0.50, 0.50),
            "DeckDiag": _sec_m("DeckDiag", 0.08,  0.004, 0.004, 0.002, 0.50, 0.50),
            "PylonChord":_sec_m("PylonChord",0.25, 0.02, 0.02,  0.01,  0.70, 0.70),
            "PylonBrace":_sec_m("PylonBrace",0.05, 0.002,0.002, 0.001, 0.35, 0.35),
            "PierShaft":_sec_m("PierShaft",25.0, 900.0, 1200.0, 1500.0, 16.0, 24.5),
            "PierLeg":  _sec_m("PierLeg",  10.0, 150.0,   20.0,   80.0, 11.0, 5.0),
            "PierChord":    _sec_m("PierChord",    6.75, 3.7969, 3.7969, 6.4243, 2.598, 2.598),   # 12 shaft chords, same total area as 4 x 4.5 m square
            "PierLegChord": _sec_m("PierLegChord", 5.76, 2.7648, 2.7648, 4.6777, 2.4, 2.4),
            "PierBrace":    _sec_m("PierBrace",    0.105984, 0.0054230, 0.0054230, 0.0080734, 0.6, 0.6),   # steel box tube 600 x 600 x 48 mm
            "PylonSec": _sec_m("PylonSec", 0.20,   0.10,   0.10,   0.05, 1.0, 1.0),
            "CableSec": _sec_m("CableSec", 0.010, 1e-7,   1e-7,   1e-7,  0.12, 0.12),
        }
    def get(self, k): return self._sections[k]
    def exists(self, k): return k in self._sections
    def keys(self): return sorted(self._sections.keys())

MILLAU_PIER_X = [204.0 + 342.0 * i for i in range(7)]
MILLAU_PIER_H = [94.501, 244.96, 221.05, 144.21, 136.42, 111.94, 77.56]
MILLAU_LENGTH = 2460.0
MILLAU_DECK_W = 32.05
MILLAU_SLOPE  = 0.03025
MILLAU_MAST_H = 87.0

def millau_deck_y(x):
    return -MILLAU_SLOPE * x

PIER_COVER = 0.6                      # cage inset from the concrete outline (m)
LEG_X_IN, LEG_X_OUT = 3.75, 7.75      # leg top corners, measured from the pier axis, at the deck underside
FORK_IN_X = 1.0                       # inner leg corners at the fork, from the pier axis

def millau_pier_dims(H):
    """(fork depth below deck, transverse concrete width at the fork) for a pier of height H."""
    df = min(90.0, 0.6 * H); tf = (H - df) / H
    return df, 27.0 - 17.0 * tf

def millau_shaft_half(t, zf):
    """Half widths (x, z) of the reinforcement cage at fraction t (0 base, 1 fork) up the shaft."""
    return (17.0 - 7.0 * t) / 2.0 - PIER_COVER, (27.0 + (zf - 27.0) * t) / 2.0 - PIER_COVER

def millau_shaft_ring(t, zf, o=0.0):
    """Shaft section at fraction t (0 base, 1 fork): 12 vertices (x from pier axis, z).
    Two hexagonal cells with a gap between them, tapering from base to fork, where each cell
    is exactly the section of the leg above.  o = outward offset (concrete outline outside the cage)."""
    hx, hz = millau_shaft_half(t, zf)
    X, Z, xi = hx + o, hz + o, FORK_IN_X - o
    xm = 0.5 * (FORK_IN_X + hx)
    zc = zn = Z - LEG_CHAMFER
    return [(X, -zc), (X, zc), (xm, Z), (xi, zn), (-xi, zn), (-xm, Z),
            (-X, zc), (-X, -zc), (-xm, -Z), (-xi, -zn), (xi, -zn), (xm, -Z)]

SHAFT_HALVES = {1: (0, 1, 2, 3, 10, 11), -1: (9, 4, 5, 6, 7, 8)}      # ring vertices under each leg, in millau_leg_hex order

LEG_X_MID = 0.5 * (LEG_X_IN + LEG_X_OUT)      # leg axis at the deck underside
LEG_HX_TOP = 0.5 * (LEG_X_OUT - LEG_X_IN)     # half width of the leg (along the bridge) at the deck
LEG_BOX_D, LEG_BOX_HW = 4.2, 6.0              # box-girder depth and half width the legs land on
LEG_CHAMFER = 3.0                             # length of the pointed ends of the hexagonal leg section

def millau_leg_hex(xp, s, H, o=0.0):
    """Hexagonal leg section: (bottom ring at the fork, top ring at the box girder), each 6 vertices [x, y(up), z].
    Order: (+x,-zc) (+x,+zc) (point,+z) (-x,+zc) (-x,-zc) (point,-z).  o = outward offset (concrete outline outside the cage)."""
    df, zf = millau_pier_dims(H); yf = millau_deck_y(xp) - df
    hxf, hzf = millau_shaft_half(1.0, zf)
    def hexv(xc, hx, hz, yfun):
        zc = hz - LEG_CHAMFER
        return [[xp + px, yfun(xp + px), pz] for px, pz in ((xc + hx, -zc), (xc + hx, zc), (xc, hz), (xc - hx, zc), (xc - hx, -zc), (xc, -hz))]
    bot = hexv(s * 0.5 * (FORK_IN_X + hxf), 0.5 * (hxf - FORK_IN_X) + o, hzf + o, lambda x: yf)
    top = hexv(s * LEG_X_MID, LEG_HX_TOP + o, LEG_BOX_HW + o, lambda x: millau_deck_y(x) - LEG_BOX_D)
    return bot, top

def generate_millau_viaduct():
    nodes, members, member_type, support_dofs = {}, {}, {}, {}

    def add_node(x, y, z):
        k = len(nodes) + 1
        nodes[k] = [float(x), float(y), float(z)]
        return k

    def add_member(a, b, t):
        m = f"M{len(members) + 1}"
        members[m] = [a, b]; member_type[m] = t

    half_w = MILLAU_DECK_W / 2.0
    breaks = [0.0] + MILLAU_PIER_X + [MILLAU_LENGTH]
    xs0 = [0.0]
    for k in range(len(breaks) - 1):
        nseg = 18 if k in (0, len(breaks) - 2) else 30
        for sidx in range(1, nseg + 1):
            xs0.append(breaks[k] + (breaks[k + 1] - breaks[k]) * sidx / nseg)
    xs = sorted(xs0 + [xp + s_ * d_ for xp in MILLAU_PIER_X for s_ in (-1.0, 1.0) for d_ in (LEG_X_IN, LEG_X_MID, LEG_X_OUT)])
    spos = {round(x, 6): i for i, x in enumerate(xs)}                       # station index by x
    newidx = [spos[round(x, 6)] for x in xs0]                               # original station index -> final index

    ctr, lft, rgt = [], [], []
    for x in xs:
        y = millau_deck_y(x)
        ctr.append(add_node(x, y, 0.0))
        lft.append(add_node(x, y, -half_w))
        rgt.append(add_node(x, y, half_w))
    for i in range(len(xs) - 1):
        add_member(ctr[i], ctr[i + 1], 'deck')
        add_member(lft[i], lft[i + 1], 'deck_edge')
        add_member(rgt[i], rgt[i + 1], 'deck_edge')
    for i in range(len(xs)):
        add_member(lft[i], ctr[i], 'deck_cross')
        add_member(ctr[i], rgt[i], 'deck_cross')

    # --- steel box-girder truss under the deck: bottom chords, cross-frame webs and Warren diagonals ---
    BOX_D, BOX_HW = LEG_BOX_D, LEG_BOX_HW
    bl, br = [], []
    for k, x in enumerate(xs):
        y = millau_deck_y(x) - BOX_D
        bl.append(add_node(x, y, -BOX_HW)); br.append(add_node(x, y, BOX_HW))
    for i in range(len(xs) - 1):
        add_member(bl[i], bl[i + 1], 'deck_chord'); add_member(br[i], br[i + 1], 'deck_chord')
        if i % 2 == 0: add_member(lft[i], bl[i + 1], 'deck_diag'); add_member(rgt[i], br[i + 1], 'deck_diag')
        else:          add_member(bl[i], lft[i + 1], 'deck_diag'); add_member(br[i], rgt[i + 1], 'deck_diag')
    leg_split = {spos[round(xp_ + s_ * d_, 6)]: None for xp_ in MILLAU_PIER_X for s_ in (-1.0, 1.0) for d_ in (LEG_X_IN, LEG_X_OUT)}
    for i in range(len(xs)):
        add_member(lft[i], bl[i], 'deck_web'); add_member(rgt[i], br[i], 'deck_web')
        add_member(ctr[i], bl[i], 'deck_web'); add_member(ctr[i], br[i], 'deck_web')
        if i in leg_split:                                   # cross web passes through the two hexagon corner nodes of the leg that lands here
            yb_ = nodes[bl[i]][1]
            vL = add_node(xs[i], yb_, -(BOX_HW - LEG_CHAMFER)); vR = add_node(xs[i], yb_, BOX_HW - LEG_CHAMFER)
            leg_split[i] = (vL, vR)
            add_member(bl[i], vL, 'deck_web'); add_member(vL, vR, 'deck_web'); add_member(vR, br[i], 'deck_web')
        else:
            add_member(bl[i], br[i], 'deck_web')

    support_dofs[ctr[0]] = {'UY', 'UZ', 'RX'}
    support_dofs[ctr[-1]] = {'UY', 'UZ', 'RX'}

    for xp, H in zip(MILLAU_PIER_X, MILLAU_PIER_H):
        ipo = min(range(len(xs0)), key=lambda i: abs(xs0[i] - xp)); ip = newidx[ipo]
        yd = millau_deck_y(xp)
        # --- pier = space truss: faceted shaft (12 chords + rings + face diagonals) forking into two leg trusses that land on the box girder ---
        df, zf = millau_pier_dims(H); yb = yd - H; yf = yd - df
        n_sh = max(2, int(round((yf - yb) / 14.0)))
        def ring_members(R, t_='pier_brace'):
            for q in range(len(R)): add_member(R[q], R[(q + 1) % len(R)], t_)
            add_member(R[3], R[10], t_); add_member(R[4], R[9], t_)             # ties across the central web
        def panel_members(lo, hi, k, chord_type):
            nn = len(lo)
            for q in range(nn): add_member(lo[q], hi[q], chord_type)
            for q in range(nn):
                a_, b_, c_, d_ = lo[q], lo[(q + 1) % nn], hi[q], hi[(q + 1) % nn]
                if (k + q) % 2 == 0: add_member(a_, d_, 'pier_brace')
                else:                add_member(b_, c_, 'pier_brace')
        R = []
        for k in range(n_sh + 1):
            t = k / n_sh; y = yb + (yf - yb) * t
            R.append([add_node(xp + px, y, pz) for px, pz in millau_shaft_ring(t, zf)])
        for n_ in R[0]: support_dofs[n_] = set(DOF_LABELS)                      # pier base: all twelve chords fixed
        for k in range(n_sh):
            ring_members(R[k]); panel_members(R[k], R[k + 1], k, 'pier')
        ring_members(R[n_sh], 'pier')                                           # the fork is a solid concrete block: concrete members
        # --- two hexagonal legs (elongated hexagon: flat broad faces, pointed ends), springing from the shaft top nodes ---
        bots = {s_: [R[n_sh][q] for q in SHAFT_HALVES[s_]] for s_ in (-1, 1)}
        n_leg = max(3, int(round(df / 14.0)))
        for s_ in (-1, 1):
            xct = xp + s_ * LEG_X_MID
            vA = leg_split[spos[round(xct + LEG_HX_TOP, 6)]]; vB = leg_split[spos[round(xct - LEG_HX_TOP, 6)]]
            iM = spos[round(xct, 6)]
            top_ring = [vA[0], vA[1], br[iM], vB[1], vB[0], bl[iM]]
            bot = bots[s_]; lv = [bot]
            for j_ in range(1, n_leg):
                u_ = j_ / n_leg
                lv.append([add_node(*(np.array(nodes[bot[q]]) + (np.array(nodes[top_ring[q]]) - np.array(nodes[bot[q]])) * u_)) for q in range(6)])
            lv.append(top_ring)
            for j_ in range(1, n_leg + 1):                          # the bottom ring is the shaft's top ring
                for q in range(6):
                    if j_ == n_leg and q in (0, 3): continue                        # those two sides are already deck cross-web members
                    add_member(lv[j_][q], lv[j_][(q + 1) % 6], 'pier_brace')
            for j_ in range(n_leg): panel_members(lv[j_], lv[j_ + 1], j_, 'pier_leg')
        prev = ctr[ip]; anchors = []
        heights = [47.0 * k / 6.0 for k in range(1, 7)] + [47.0 + 4.0 * k for k in range(1, 11)]     # 6 long panels + 10 anchor panels
        def corners(h, ycen):
            t = h / MILLAU_MAST_H; hx = 1.6 - 0.8 * t; hz = 1.75 - 0.85 * t
            return [add_node(xp + sx * hx, ycen, sz * hz) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        lv_core = [prev]; lv_cor = [corners(0.0, yd)]
        for q in lv_cor[0]: add_member(prev, q, 'pylon_brace')
        for k, h in enumerate(heights):
            a = add_node(xp, yd + h, 0.0)
            add_member(prev, a, 'pylon'); prev = a; lv_core.append(a)
            if h >= 47.0 - 1e-6: anchors.append(a)
            cs = corners(h, yd + h); lv_cor.append(cs)
            for q in cs: add_member(a, q, 'pylon_brace')
        for k in range(len(lv_cor) - 1):
            lo, hi = lv_cor[k], lv_cor[k + 1]
            for f in range(4):
                add_member(lo[f], hi[f], 'pylon_chord')
                add_member(lo[f], hi[(f + 1) % 4] if k % 2 == 0 else hi[(f - 1) % 4], 'pylon_brace')
        for cs in lv_cor[1:]:
            for f in range(4): add_member(cs[f], cs[(f + 1) % 4], 'pylon_brace')
        for j, a in enumerate(anchors):
            k = 3 + j
            for sgn in (-1, 1):
                add_member(a, ctr[newidx[ipo + sgn * k]], 'cable')

    return nodes, members, member_type, support_dofs

DEFAULT_ASSIGNMENT = {
    'deck':       {'material': 'A572 Gr.50', 'section': 'DeckBox'},
    'deck_edge':  {'material': 'A572 Gr.50', 'section': 'DeckEdge'},
    'deck_cross': {'material': 'A572 Gr.50', 'section': 'DeckCross'},
    'deck_chord': {'material': 'A572 Gr.50', 'section': 'DeckChord'},
    'deck_web':   {'material': 'A572 Gr.50', 'section': 'DeckWeb'},
    'deck_diag':  {'material': 'A572 Gr.50', 'section': 'DeckDiag'},
    'pylon_chord':{'material': 'A572 Gr.50', 'section': 'PylonChord'},
    'pylon_brace':{'material': 'A572 Gr.50', 'section': 'PylonBrace'},
    'pier':       {'material': 'Conc8500HP', 'section': 'PierChord'},
    'pier_brace': {'material': 'A572 Gr.50', 'section': 'PierBrace'},   # steel tube braces (NSCP Ch.5); pier chords and legs are concrete (NSCP Ch.4)
    'pier_leg':   {'material': 'Conc8500HP', 'section': 'PierLegChord'},
    'pylon':      {'material': 'A572 Gr.50', 'section': 'PylonSec'},
    'cable':      {'material': 'CableSteel', 'section': 'CableSec'},
}

DOF_LABELS = ['UX','UY','UZ','RX','RY','RZ']
LOCAL_DOF_INDEX = {l:k for k,l in enumerate(DOF_LABELS)}
GLOBAL_VERTICAL = np.array([0.0,1.0,0.0]); GLOBAL_Z_REF = np.array([0.0,0.0,1.0])

def rotate_about_axis(vec, axis, ang):
    t = np.radians(ang); axis = axis/np.linalg.norm(axis)
    return vec*np.cos(t) + np.cross(axis,vec)*np.sin(t) + axis*np.dot(axis,vec)*(1-np.cos(t))

def compute_local_axes(pi, pj, beta):
    pi = np.array(pi, float); pj = np.array(pj, float)
    lx = pj - pi; lx /= np.linalg.norm(lx)
    ref = GLOBAL_Z_REF if abs(np.dot(lx, GLOBAL_VERTICAL)) > 0.9 else GLOBAL_VERTICAL
    lz = np.cross(lx, ref); lz /= np.linalg.norm(lz)
    ly = np.cross(lz, lx); ly /= np.linalg.norm(ly)
    if beta:
        ly = rotate_about_axis(ly, lx, beta); lz = rotate_about_axis(lz, lx, beta)
    return lx, ly, lz

class StructuralModel:
    def __init__(self, unit_system="metric", assignment=None, geometry=None):
        self.units = UnitSystem(unit_system)
        self.materials = MaterialLibrary(); self.sections = SectionLibrary()
        self.assignment = {k: dict(v) for k, v in (assignment or DEFAULT_ASSIGNMENT).items()}
        if geometry:
            self.nodes, self.members, self.member_type, self.support_dofs = geometry
            self.support_nodes = sorted(self.support_dofs)
        else:
            raise ValueError("No geometry provided.")
        self.beta_angle = {m: 0.0 for m in self.members}
        self.pinned_members = [m for m, t in self.member_type.items() if t == 'cable']
        self._validate(); self._releases(); self._local()
        self.diaphragms = []

    def _validate(self):
        for mt, props in self.assignment.items():
            if mt not in ('deck','deck_edge','deck_cross','deck_chord','deck_web','deck_diag','pier','pier_leg','pier_brace','pylon','pylon_chord','pylon_brace','cable'): raise ValueError("Bad member type.")
            if not self.materials.exists(props['material']): raise ValueError("Unknown material.")
            if not self.sections.exists(props['section']): raise ValueError("Unknown section.")
    def member_material(self, m): return self.materials.get(self.assignment[self.member_type[m]]['material'])
    def member_section(self, m):  return self.sections.get(self.assignment[self.member_type[m]]['section'])
    def member_solver_properties(self, m):
        mat = self.member_material(m); sec = self.member_section(m)
        return {'E': to_si(mat.E, Quantity.STRESS), 'G': to_si(mat.G, Quantity.STRESS),
                'A': to_si(sec.A, Quantity.AREA), 'Iz': to_si(sec.Ix, Quantity.INERTIA),
                'Iy': to_si(sec.Iy, Quantity.INERTIA), 'J': to_si(sec.J, Quantity.INERTIA),
                'density': to_si(mat.density, Quantity.UNIT_WEIGHT)}
    def _releases(self):
        self.member_releases = {}
        for m in self.members:
            if m in self.pinned_members:
                self.member_releases[m] = {'Pinned': True, 'i_release': {'RX','RY','RZ'}, 'j_release': {'RX','RY','RZ'}}
            else:
                self.member_releases[m] = {'Pinned': False, 'i_release': set(), 'j_release': set()}
    def _local(self):
        self.member_local_axes = {}
        for m, (i, j) in self.members.items():
            lx, ly, lz = compute_local_axes(self.nodes[i], self.nodes[j], self.beta_angle[m])
            self.member_local_axes[m] = {'local_x': lx, 'local_y': ly, 'local_z': lz}
    def member_length(self, m):
        i, j = self.members[m]
        return float(np.linalg.norm(np.array(self.nodes[j], float) - np.array(self.nodes[i], float)))
    def member_length_display(self, m):
        return self.units.convert(self.member_length(m), Quantity.LENGTH_GEOM)

DIR_VECTORS = {'+X':(1,0,0),'-X':(-1,0,0),'+Y':(0,1,0),'-Y':(0,-1,0),'+Z':(0,0,1),'-Z':(0,0,-1)}
_FORCE_UNIT_TO_N  = {'N':1.0, 'kN':1e3, 'kip': to_si(1.0, Quantity.FORCE)}
_MOMENT_UNIT_TO_NM = {'N*m':1.0, 'kN*m':1e3, 'kip*ft': to_si(1.0, Quantity.MOMENT)}

@dataclass
class PointLoad:
    node: int; Fx: float=0.0; Fy: float=0.0; Fz: float=0.0
    Mx: float=0.0; My: float=0.0; Mz: float=0.0

@dataclass
class MemberDistributedLoad:
    member_id: str; magnitude: float; direction: str; distribution_type: str='uniform'

@dataclass
class MemberPointLoad:
    member_id: str; magnitude: float; direction: str; location: float=0.5

@dataclass
class TemperatureLoad:
    member_ids: List[str]; delta_T: float
    alpha: Optional[float]=None; reference_T: Optional[float]=None

@dataclass
class LoadCase:
    id: str; name: str; category: str='Dead'; description: str=''
    self_weight_factor: float=0.0
    nodal_loads: List[PointLoad] = field(default_factory=list)
    dist_loads: List[MemberDistributedLoad] = field(default_factory=list)
    point_loads: List[MemberPointLoad] = field(default_factory=list)
    temp_loads: List[TemperatureLoad] = field(default_factory=list)

@dataclass
class Diaphragm:
    id: str; name: str; master_node: int
    constrained_nodes: List[int]; dofs: List[str]

@dataclass
class LoadCombination:
    id: str; name: str; design_method: str; factors: Dict[str, float]

@dataclass
class ResolvedLoadCase:
    id: str; name: str
    point_loads_si: List[PointLoad]
    thermal_axial_si: List[tuple]
    meta: dict = field(default_factory=dict)

def _tributary(model):
    t = {}
    for m, (i, j) in model.members.items():
        d = t.setdefault(model.member_type[m], {})
        L = model.member_length(m)
        d[i] = d.get(i, 0.0) + L / 2.0
        d[j] = d.get(j, 0.0) + L / 2.0
    return t

def build_millau_load_cases(model):
    trib = _tributary(model)
    SDL, LIVE, Q = 55.0, 40.0, 2.0
    out = {}

    def deck_line_load(lc, w):
        for n, tl in trib.get('deck', {}).items():
            lc.nodal_loads.append(PointLoad(node=n, Fy=-0.5 * w * tl))
        for n, tl in trib.get('deck_edge', {}).items():
            lc.nodal_loads.append(PointLoad(node=n, Fy=-0.25 * w * tl))

    lc1 = LoadCase('LC1', 'DEAD / SELF WEIGHT', 'Dead',
        description='Self-weight + surfacing.',
        self_weight_factor=1.0)
    deck_line_load(lc1, SDL)
    out['LC1'] = lc1

    widths = {'Z': {'deck': 7.5, 'pier': 1.25, 'pier_leg': 2.5, 'pylon': 4.0},          # 'pier' width is per chord (12 per shaft)
              'X': {'deck': 0.8, 'pier': 4.0 / 3.0, 'pier_leg': 2.0,  'pylon': 4.0}}
    for lid, name, ax_ in (('LC2', 'WIND X', 'X'), ('LC3', 'WIND Z', 'Z')):
        lc = LoadCase(lid, name, 'Wind', description='Wind')
        for typ, w in widths[ax_].items():
            for n, tl in trib.get(typ, {}).items():
                f = Q * w * tl
                lc.nodal_loads.append(PointLoad(node=n, **({'Fx': f} if ax_ == 'X' else {'Fz': f})))
        out[lid] = lc

    lc4 = LoadCase('LC4', 'TRAFFIC LOAD', 'Live', description='Traffic')
    deck_line_load(lc4, LIVE)
    out['LC4'] = lc4
    return out

def build_nscp_combinations():
    return [
        LoadCombination('C01','1.4D','LRFD',{'LC1':1.4}),
        LoadCombination('C02','1.2D + 1.6L','LRFD',{'LC1':1.2,'LC4':1.6}),
        LoadCombination('C03','1.2D + 1.0W + 1.0L','LRFD',{'LC1':1.2,'LC2':1.0,'LC4':1.0}),
        LoadCombination('C04','0.9D + 1.0W','LRFD',{'LC1':0.9,'LC2':1.0}),
        LoadCombination('C05','D','ASD',{'LC1':1.0}),
        LoadCombination('C06','D + L','ASD',{'LC1':1.0,'LC4':1.0}),
        LoadCombination('C07','D + 0.6W','ASD',{'LC1':1.0,'LC2':0.6}),
    ]

def resolve_load_case(model, lc):
    fN = 1e3; mNm = 1e3
    pt = []
    if lc.self_weight_factor:
        totals = {n: 0.0 for n in model.nodes}
        for m, (i, j) in model.members.items():
            p = model.member_solver_properties(m)
            w = p['density'] * p['A'] * model.member_length(m) * lc.self_weight_factor
            totals[i] += w/2; totals[j] += w/2
        for n, w in totals.items():
            if w: pt.append(PointLoad(node=n, Fy=-w))
    for pl in lc.nodal_loads:
        pt.append(PointLoad(node=pl.node, Fx=pl.Fx*fN, Fy=pl.Fy*fN, Fz=pl.Fz*fN,
                            Mx=pl.Mx*mNm, My=pl.My*mNm, Mz=pl.Mz*mNm))
    return ResolvedLoadCase(lc.id, lc.name, pt, [], {'category': lc.category, 'description': lc.description})

def resolve_combination(model, comb, load_cases):
    pt, th = [], []
    for lc_id, factor in comb.factors.items():
        r = resolve_load_case(model, load_cases[lc_id])
        for p in r.point_loads_si:
            pt.append(PointLoad(node=p.node, Fx=p.Fx*factor, Fy=p.Fy*factor,
                                Fz=p.Fz*factor, Mx=p.Mx*factor, My=p.My*factor, Mz=p.Mz*factor))
    return ResolvedLoadCase(comb.id, comb.name, pt, th, {'category': comb.design_method, 'description': comb.name})

DOF_PER_NODE = 6

# ======================================================================
# Reinforced-concrete member check (NSCP 2015 Ch.4 = ACI 318-14 basis)
# Pure function, SI units (N, m, Pa).  Reinforcement is NOT in the model, so a cage is assumed
# (CONC_RHO, two faces, 420 MPa); change the constants below to match the real design.
# ======================================================================
CONC_FY_REBAR  = 420e6      # longitudinal / tie yield, Pa
CONC_ES        = 200e9      # steel modulus, Pa
CONC_RHO       = 0.02       # assumed gross longitudinal steel ratio (ACI 10.6.1.1: 1% to 8%)
CONC_BETA_DNS  = 1.0        # sustained-load ratio for slenderness stiffness (conservative)
CONC_ALPHA_BI  = 1.15       # PCA load-contour exponent (conservative end of 1.15-1.55)
CONC_RHO_STEPS = (0.01, 0.015, 0.02, 0.03, 0.04, 0.06, 0.08)
_conc_curve_cache = {}

def _conc_curve(b, h, fc, rho, fy=CONC_FY_REBAR, Es=CONC_ES):
    """Design interaction curve (phi*Pn, phi*Mn) for bending about the axis whose depth is h (width b); compression +."""
    key = (round(b, 5), round(h, 5), round(fc), round(rho, 5), round(fy))
    hit = _conc_curve_cache.get(key)
    if hit is not None: return hit
    Ag = b * h; Ast = rho * Ag
    dp = min(0.075, 0.12 * h)                                   # bar-group centroid from the face
    ys = np.array([dp, h - dp]); Ai = Ast / 2.0
    beta1 = 0.85 if fc <= 28e6 else max(0.65, 0.85 - 0.05 * (fc / 1e6 - 28.0) / 7.0)
    ecu = 0.003; ey = fy / Es
    c = np.geomspace(0.02 * h, 12.0 * h, 500)
    a = np.minimum(beta1 * c, h)
    Cc = 0.85 * fc * b * a
    eps = ecu * (c[:, None] - ys[None, :]) / c[:, None]         # + compression
    fs = np.clip(Es * eps, -fy, fy)
    Fi = Ai * (fs - np.where(ys[None, :] <= a[:, None], 0.85 * fc, 0.0))
    Pn = Cc + Fi.sum(1)
    Mn = Cc * (h / 2.0 - a / 2.0) + (Fi * (h / 2.0 - ys[None, :])).sum(1)
    et = -eps[:, 1]                                              # tension strain in the extreme bar layer
    phi = np.where(et <= ey, 0.65, np.where(et >= ey + 0.003, 0.90, 0.65 + 0.25 * (et - ey) / 0.003))
    Pd = np.concatenate([[-0.90 * fy * Ast], phi * Pn]); Md = np.concatenate([[0.0], np.maximum(phi * Mn, 0.0)])
    Pd = np.maximum.accumulate(Pd)
    Po = 0.85 * fc * (Ag - Ast) + fy * Ast
    out = (Pd, Md, 0.80 * 0.65 * Po, Po, Ast)
    _conc_curve_cache[key] = out
    return out

def _conc_phiMn(curve, Pc):
    Pd, Md, Pmax, _, _ = curve
    if Pc > Pmax: return 0.0
    return float(np.interp(Pc, Pd, Md))

def concrete_member_check(P, Vy, Vz, T, Mz_ij, My_ij, fc, E, b, h, L, K=1.0, rho=CONC_RHO,
                          beta_dns=CONC_BETA_DNS, fyt=CONC_FY_REBAR):
    """P: axial (+ tension). Vy/Vz/T: max |shear|, |torsion|. Mz_ij / My_ij: signed local end moments (i, j).
    b = width (local z), h = depth (local y). Returns rows [(label, demand, capacity, kind, uc)], notes, governing UC."""
    import math
    Pc = -P; Pu = max(Pc, 0.0); Ag = b * h
    rows, notes, ucs = [], [], []
    def one(rho_):
        rows.clear(); ucs.clear(); notes.clear()
        cur = {'z': _conc_curve(b, h, fc, rho_), 'y': _conc_curve(h, b, fc, rho_)}      # z-moment: depth h; y-moment: depth b
        dep = {'z': h, 'y': b}; Ig = {'z': b * h ** 3 / 12.0, 'y': h * b ** 3 / 12.0}
        ends = {'z': Mz_ij, 'y': My_ij}
        Pd, Md, Pmax, Po, Ast = cur['z']
        # --- axial ---
        if Pc >= 0:
            uc = Pc / Pmax if Pmax else 99.0
            rows.append(("Axial compression  Pu / (0.80 phi Po)   [ACI 22.4.2.1]", Pc, Pmax, 'F', uc)); ucs.append(uc)
        else:
            cap = 0.90 * fyt * Ast; uc = -Pc / cap
            rows.append(("Axial tension  Pu / (phi fy Ast)   [ACI 22.4.3.1]", -Pc, cap, 'F', uc)); ucs.append(uc)
        # --- slenderness + moment magnification, each axis (non-sway: members of a braced truss) ---
        Mc = {}; slmax = 0.0; mag_txt = []
        for ax in ('z', 'y'):
            mi, mj = ends[ax]; M2 = max(abs(mi), abs(mj)); M1 = min(abs(mi), abs(mj))
            ratio = 0.0 if M2 < 1e-9 else (-M1 / M2 if mi * mj < 0 else M1 / M2)     # negative = single curvature
            r = 0.3 * dep[ax]; sl = K * L / r; slmax = max(slmax, sl)
            M2min = Pu * (0.015 + 0.03 * dep[ax])
            M2d = max(M2, M2min); dns = 1.0
            if Pu > 0 and sl > min(40.0, 34.0 + 12.0 * ratio):
                EI = 0.4 * E * Ig[ax] / (1.0 + beta_dns); Pcr = math.pi ** 2 * EI / (K * L) ** 2
                Cm = max(0.4, 0.6 - 0.4 * ratio)
                dns = 1e3 if Pu >= 0.75 * Pcr else max(1.0, Cm / (1.0 - Pu / (0.75 * Pcr)))
                mag_txt.append(f"{ax}-axis: kL/r = {sl:.0f}, Pc = {Pcr/1e3:,.0f} kN, delta_ns = {dns:.2f}")
            Mc[ax] = dns * M2d
        if Pu > 0 and slmax > 100.0: notes.append(f"kL/r = {slmax:.0f} > 100: ACI 6.2.5.3 requires a second-order (P-delta) analysis; the moment-magnifier result is indicative only.")
        if Pu > 0 and any(('delta_ns = 1000' in t) for t in mag_txt): notes.append("Pu >= 0.75 Pc: elastic buckling governs (ACI 6.6.4.5.2) - more steel does not help; enlarge the section or shorten the unbraced length.")
        if mag_txt: notes.append("Slender member, moments magnified (ACI 6.6.4, non-sway): " + "; ".join(mag_txt) + ".")
        # --- biaxial flexure + axial (load contour at the same Pu) ---
        Mnz = _conc_phiMn(cur['z'], Pc); Mny = _conc_phiMn(cur['y'], Pc)
        ax_over = (Pc > Pmax) or (-Pc > 0.90 * fyt * Ast)
        if ax_over:                                                  # axial capacity already exceeded: P-M interaction is not meaningful
            az = ay = max(ucs[0], 1.0)
            notes.append("Axial capacity exceeded - flexure and biaxial ratios are set equal to the axial ratio (P-M interaction not evaluated).")
        else:
            az = Mc['z'] / Mnz if Mnz > 0 else (99.0 if Mc['z'] > 1e-6 else 0.0)
            ay = Mc['y'] / Mny if Mny > 0 else (99.0 if Mc['y'] > 1e-6 else 0.0)
        rows.append(("Flexure about z  Muz / (phi Mnz) at Pu   [P-M strain compatibility]", Mc['z'], Mnz, 'M', az))
        rows.append(("Flexure about y  Muy / (phi Mny) at Pu", Mc['y'], Mny, 'M', ay))
        al = CONC_ALPHA_BI; bi = min(99.0, (az ** al + ay ** al) ** (1.0 / al))
        rows.append((f"Biaxial combined  [(Muz/phiMnz)^{al:g} + (Muy/phiMny)^{al:g}]^(1/{al:g})   [PCA load contour]", "", "1.00", '-', bi))
        ucs.extend([min(az, 99.0), min(ay, 99.0), bi])
        # --- shear (concrete + ties designed to the limit) ---
        sig = Pc / Ag / 1e6; fcm = fc / 1e6
        fac = (1.0 + sig / 14.0) if Pc >= 0 else max(0.0, 1.0 + sig / 3.5)
        dpz = min(0.075, 0.12 * h); dpy = min(0.075, 0.12 * b)
        tie_msgs = []
        for lab, Vu, bw, dd in (("y (strong, with Mz)", Vy, b, h - dpz), ("z (with My)", Vz, h, b - dpy)):
            Vc = 0.17 * math.sqrt(fcm) * 1e6 * fac * bw * dd; Vsmax = 0.66 * math.sqrt(fcm) * 1e6 * bw * dd
            cap = 0.75 * (Vc + Vsmax); uc = Vu / cap if cap > 0 else 99.0
            rows.append((f"Shear {lab}  Vu / phi(Vc + Vs,max)   [ACI 22.5.1.2]", Vu, cap, 'F', uc)); ucs.append(uc)
            if Vu > 0.75 * Vc: tie_msgs.append(f"{lab.split()[0]}: Av/s >= {(Vu/0.75 - Vc)/(fyt*dd)*1e6:,.0f} mm2/m")
            elif Vu > 0.5 * 0.75 * Vc: tie_msgs.append(f"{lab.split()[0]}: minimum ties (ACI 10.6.2.2)")
        if tie_msgs: notes.append("Ties required - " + "; ".join(tie_msgs) + ".")
        # --- torsion threshold (ACI 22.7.4.1) ---
        Acp = b * h * 1e6; pcp = 2 * (b + h) * 1e3                      # mm2, mm
        sq = math.sqrt(max(0.0, 1.0 + (Pc / (Ag * 1e6)) / (0.33 * math.sqrt(fcm))))
        Tth = 0.75 * 0.083 * math.sqrt(fcm) * Acp ** 2 / pcp * sq / 1e3     # N*m
        if T <= Tth: rows.append(("Torsion below threshold, neglected (information only)  Tu / (phi Tth)   [ACI 22.7.4.1]", T, Tth, 'M', T / Tth if Tth > 0 else 0.0))
        else:
            # torsion above the threshold: check the combined shear + torsion section limit (ACI 22.7.7.1, solid section) and report the closed-tie demand (ACI 22.7.6.1, theta = 45 deg)
            cvr = min(0.075, 0.12 * min(b, h)); x1, y1 = b - 2 * cvr, h - 2 * cvr; Aoh = x1 * y1; ph = 2.0 * (x1 + y1)
            vmax = 0.0
            for Vu_, bw_, dd_ in ((Vy, b, h - dpz), (Vz, h, b - dpy)):
                tv = Vu_ / (bw_ * dd_) / 1e6; tt = T * ph / (1.7 * Aoh ** 2) / 1e6
                vmax = max(vmax, math.sqrt(tv ** 2 + tt ** 2))
            lim = 0.75 * (0.17 * fac + 0.66) * math.sqrt(fcm); uc_t = vmax / lim if lim > 0 else 99.0
            rows.append(("Shear + torsion section limit  sqrt[(Vu/bd)^2 + (Tu ph/1.7Aoh^2)^2] / phi(Vc/bd + 0.66 sqrt(fc'))   [ACI 22.7.7.1]", vmax * 1e6, lim * 1e6, 'S', uc_t)); ucs.append(uc_t)
            Ao = 0.85 * Aoh; Ats = T / (0.75 * 2.0 * Ao * fyt) * 1e6
            notes.append(f"Torsion {T/1e3:,.1f} kN*m exceeds the cracking threshold {Tth/1e3:,.1f} kN*m: closed ties At/s >= {Ats:,.0f} mm2/m per leg plus longitudinal torsion steel (ACI 22.7.6) are required in addition to the shear ties.")
        return max(ucs), Ast
    extra = []
    g, Ast = one(rho)
    if g > 1.0:
        for r2 in CONC_RHO_STEPS:
            if r2 <= rho: continue
            g2, _ = one(r2)
            if g2 <= 1.0: extra.append(f"Would pass with about {r2*100:.1f}% longitudinal steel (UC {g2:.2f})."); break
        else: extra.append("Does not pass even at 8% longitudinal steel - enlarge the section.")
        g, Ast = one(rho)                                   # restore rows/notes for the assumed cage
    notes.append(f"Assumed cage: {rho*100:.1f}% longitudinal steel ({Ast*1e4:,.1f} cm2) in two faces, fy = {fyt/1e6:.0f} MPa, bar centroid {min(0.075, 0.12*min(b, h))*1e3:.0f} mm from the face. "
                 "Reinforcement is not part of the model: confirm against the real cage.")
    notes.extend(extra)
    sl = K * L / (0.3 * min(b, h))
    return {'rows': rows[:], 'notes': notes[:], 'gov': g, 'slender': sl}

def local_stiffness_matrix(E, G, A, Iz, Iy, J, L):
    k = np.zeros((12, 12)); EAL = E*A/L; GJL = G*J/L; EIz = E*Iz; EIy = E*Iy
    k[0,0]=k[6,6]=EAL; k[0,6]=k[6,0]=-EAL
    k[3,3]=k[9,9]=GJL; k[3,9]=k[9,3]=-GJL
    k[1,1]=k[7,7]=12*EIz/L**3; k[1,7]=k[7,1]=-12*EIz/L**3
    k[1,5]=k[5,1]=6*EIz/L**2; k[1,11]=k[11,1]=6*EIz/L**2
    k[5,7]=k[7,5]=-6*EIz/L**2; k[7,11]=k[11,7]=-6*EIz/L**2
    k[5,5]=k[11,11]=4*EIz/L; k[5,11]=k[11,5]=2*EIz/L
    k[2,2]=k[8,8]=12*EIy/L**3; k[2,8]=k[8,2]=-12*EIy/L**3
    k[2,4]=k[4,2]=-6*EIy/L**2; k[2,10]=k[10,2]=-6*EIy/L**2
    k[4,8]=k[8,4]=6*EIy/L**2; k[8,10]=k[10,8]=6*EIy/L**2
    k[4,4]=k[10,10]=4*EIy/L; k[4,10]=k[10,4]=2*EIy/L
    return k

def transformation_matrix(lx, ly, lz):
    R = np.vstack([lx, ly, lz]); T = np.zeros((12, 12))
    for b in range(4): T[b*3:(b+1)*3, b*3:(b+1)*3] = R
    return T

def condense_released_dof(k_local, released):
    if not released: return k_local
    all_i = list(range(12)); free_i = [i for i in all_i if i not in released]
    Kff = k_local[np.ix_(free_i, free_i)]; Kfr = k_local[np.ix_(free_i, released)]
    Krf = k_local[np.ix_(released, free_i)]; Krr = k_local[np.ix_(released, released)]
    try: inv_Krr = np.linalg.inv(Krr)
    except np.linalg.LinAlgError: inv_Krr = np.linalg.pinv(Krr)
    Kff_c = Kff - Kfr @ inv_Krr @ Krf
    k_new = np.zeros((12, 12))
    for a, ia in enumerate(free_i):
        for b, ib in enumerate(free_i): k_new[ia, ib] = Kff_c[a, b]
    return k_new

def pier_axial_strains(model, result):
    """Axial strain (tension +) of every concrete shaft and leg chord, from the solved end forces."""
    out = {}
    for m, t in model.member_type.items():
        if t not in ('pier', 'pier_leg'): continue
        p = model.member_solver_properties(m); f = result.member_end_forces[m]
        out[m] = float(0.5 * (f['j']['UX'] - f['i']['UX']) / (p['E'] * p['A']))
    return out

def rebar_stress(a, b, chords):
    """Stress in one vertical shaft bar by strain compatibility (bar fully bonded, plane sections, uncracked concrete).
    a, b: bar ends (x, across, up).  chords: [(end i, end j, strain)] of the shaft members of the same cell.
    In each panel a strain plane e = c0 + c1 x + c2 z is fitted to the chords and read at the bar position.
    Returns [(height above bar base, stress in Pa, tension +)], one per panel, bottom to top."""
    items = sorted(((float(0.5 * (p[2] + q[2])), 0.5 * (np.asarray(p) + np.asarray(q)), e) for p, q, e in chords), key=lambda r: r[0])
    groups = []                                                  # one panel = chords whose mid heights lie within 2 m (leg chords are sloped, so heights differ slightly)
    for h_, c_, e_ in items:
        if groups and h_ - groups[-1][-1][0] <= 2.0: groups[-1].append((h_, c_, e_))
        else: groups.append([(h_, c_, e_)])
    panels = {float(np.mean([g_[0] for g_ in grp])): [(g_[1], g_[2]) for g_ in grp] for grp in groups}
    out = []
    for up, lst in sorted(panels.items()):
        M = np.array([[1.0, c[0] - a[0], c[1] - a[1]] for c, _ in lst])
        t = (up - a[2]) / (b[2] - a[2]); pos = a + (b - a) * t
        co = np.linalg.lstsq(M, np.array([e for _, e in lst]), rcond=None)[0]
        eps = co[0] + co[1] * (pos[0] - a[0]) + co[2] * (pos[1] - a[1])
        out.append((float(up - a[2]), float(np.clip(CONC_ES * eps, -CONC_FY_REBAR, CONC_FY_REBAR))))
    return out

class SolveResult:
    def __init__(self, model, d, r, f, name):
        self.model=model; self.displacements=d; self.reactions=r
        self.member_end_forces=f; self.load_case_name=name
    def reaction_sum_Y(self): return sum(r['UY'] for r in self.reactions.values())

def solve(model, load_case):
    node_ids = sorted(model.nodes); ni = {n:i for i,n in enumerate(node_ids)}
    n_dof = len(node_ids)*DOF_PER_NODE
    rows_, cols_, vals_ = [], [], []
    elem = {}
    for m, (i, j) in model.members.items():
        L = model.member_length(m)
        p = model.member_solver_properties(m)
        k_local = local_stiffness_matrix(p['E'],p['G'],p['A'],p['Iz'],p['Iy'],p['J'],L)
        rel = model.member_releases[m]
        rel_i = [LOCAL_DOF_INDEX[d] for d in rel['i_release']] + \
                [6 + LOCAL_DOF_INDEX[d] for d in rel['j_release']]
        k_local_c = condense_released_dof(k_local, rel_i)
        ax = model.member_local_axes[m]
        T = transformation_matrix(ax['local_x'], ax['local_y'], ax['local_z'])
        kg = T.T @ k_local_c @ T
        dm = []
        for node in (i, j):
            base = ni[node]*DOF_PER_NODE
            dm.extend(range(base, base+DOF_PER_NODE))
        dm_a = np.asarray(dm); rows_.append(np.repeat(dm_a, 12)); cols_.append(np.tile(dm_a, 12)); vals_.append(kg.ravel())
        elem[m] = dict(k_local=k_local_c, T=T, dof_map=dm, f_thermal_local=np.zeros(12), kg_flat=kg.ravel())
    F = np.zeros(n_dof)
    for load in load_case.point_loads_si:
        base = ni[load.node]*DOF_PER_NODE
        F[base:base+6] += [load.Fx, load.Fy, load.Fz, load.Mx, load.My, load.Mz]
    restr_base = set()
    for n, dofs in model.support_dofs.items():
        base = ni[n]*DOF_PER_NODE
        restr_base.update(base + LOCAL_DOF_INDEX[d] for d in dofs)
    free = [d for d in range(n_dof) if d not in restr_base]
    u = np.zeros(n_dof)
    rr, cc = np.concatenate(rows_), np.concatenate(cols_)
    order = list(elem.keys()); sizes = [len(v) for v in vals_]
    cable_idx = {m: k for k, m in enumerate(order) if model.member_type[m] == 'cable'}
    def assemble_and_solve(slack):
        vv = np.concatenate([(vals_[k] * 1e-9 if order[k] in slack else vals_[k]) for k in range(len(vals_))])   # a slack cable keeps a negligible stiffness so the matrix stays regular
        try:
            import scipy.sparse as _sp, scipy.sparse.linalg as _spl
            K = _sp.coo_matrix((vv, (rr, cc)), shape=(n_dof, n_dof)).tocsr()
            if free:
                Kff = K[free][:, free].tocsc()
                u[free] = _spl.spsolve(Kff, F[free])
            return K @ u - F
        except ImportError:                                   # no SciPy: dense fallback (slow for big models)
            K = np.zeros((n_dof, n_dof)); np.add.at(K, (rr, cc), vv)
            if free: u[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
            return K @ u - F
    # --- cables are tension-only: a cable pushed into compression goes slack (zero force) and the model is re-solved;
    # a slack cable whose ends move apart is put back to work.  Without this, a wind-only case (no dead-load pretension) shows
    # compressed cables that the code check then treats as columns.
    slack = set()
    for _it in range(25):
        reaction_full = assemble_and_solve(slack)
        changed = False
        for m in cable_idx:
            d_ = elem[m]; ue_l = d_['T'] @ u[d_['dof_map']]; stretch = ue_l[6] - ue_l[0]
            force = (d_['k_local'] @ ue_l)[6]                   # axial force at end j, tension +
            if m in slack:
                if stretch > 1e-12: slack.discard(m); changed = True
            elif force < 0.0:
                slack.add(m); changed = True
        if not changed: break
    disp, react = {}, {}
    for n, i in ni.items():
        base = i*DOF_PER_NODE
        disp[n] = {lb: float(u[base+k]) for k,lb in enumerate(DOF_LABELS)}
        if n in model.support_nodes:
            react[n] = {lb: float(reaction_full[base+k]) for k,lb in enumerate(DOF_LABELS)}
    mef = {}
    for m, data in elem.items():
        ue_g = u[data['dof_map']]; ue_l = data['T'] @ ue_g
        fe_l = np.zeros(12) if m in slack else data['k_local'] @ ue_l - data['f_thermal_local']
        mef[m] = {'i': dict(zip(DOF_LABELS, fe_l[0:6])),
                  'j': dict(zip(DOF_LABELS, fe_l[6:12]))}
    res_ = SolveResult(model, disp, react, mef, load_case.name); res_.slack_cables = sorted(slack)
    return res_

# =============================================================================
#            E A R T H Q U A K E   (modal time-history analysis)
# =============================================================================
# The bridge is shaken by a synthetic ground-acceleration record.  Its free-vibration modes (K, M from the same members the static
# solver uses; mass = self weight + surfacing = the DEAD load case) are extracted once, then the response of every mode is integrated
# in time (Newmark, average acceleration) and the modes are summed back into nodal displacements for each animation frame.
QUAKE_G = 9.80665
QUAKE_COLORS = ('#5AA9FF', '#3FD0E0', '#46E08A', '#B8E655', '#FFD23F', '#FF9F2E', '#FF5A36', '#FF2D55')    # calm -> violent
QUAKE_PRESETS = (
    # label, magnitude, peak ground acceleration (g), duration (s)
    ("Minor  ·  M 5.5  ·  PGA 0.10 g", 5.5, 0.10, 20.0),
    ("Moderate  ·  M 6.5  ·  PGA 0.25 g", 6.5, 0.25, 30.0),
    ("Strong  ·  M 7.0  ·  PGA 0.40 g", 7.0, 0.40, 36.0),
    ("Severe  ·  M 7.8  ·  PGA 0.60 g", 7.8, 0.60, 45.0),
)

def _assemble_stiffness(model):
    """Global sparse stiffness of the whole model (same member formulation as solve()), SI units."""
    import scipy.sparse as sp
    node_ids = sorted(model.nodes); ni = {n: i for i, n in enumerate(node_ids)}
    n_dof = len(node_ids) * DOF_PER_NODE
    rows_, cols_, vals_ = [], [], []
    for m, (i, j) in model.members.items():
        L = model.member_length(m); p = model.member_solver_properties(m)
        k_local = local_stiffness_matrix(p['E'], p['G'], p['A'], p['Iz'], p['Iy'], p['J'], L)
        rel = model.member_releases[m]
        rel_i = [LOCAL_DOF_INDEX[d] for d in rel['i_release']] + [6 + LOCAL_DOF_INDEX[d] for d in rel['j_release']]
        k_local = condense_released_dof(k_local, rel_i)
        ax = model.member_local_axes[m]; T = transformation_matrix(ax['local_x'], ax['local_y'], ax['local_z'])
        kg = T.T @ k_local @ T
        dm = np.concatenate([np.arange(ni[n] * DOF_PER_NODE, ni[n] * DOF_PER_NODE + DOF_PER_NODE) for n in (i, j)])
        rows_.append(np.repeat(dm, 12)); cols_.append(np.tile(dm, 12)); vals_.append(kg.ravel())
    K = sp.coo_matrix((np.concatenate(vals_), (np.concatenate(rows_), np.concatenate(cols_))), shape=(n_dof, n_dof)).tocsr()
    return K, node_ids, ni

def _nodal_mass(model, ni):
    """Seismic mass per node (kg): self weight + surfacing (the DEAD load case), lumped at the nodes."""
    res = resolve_load_case(model, build_millau_load_cases(model)['LC1'])
    m = np.zeros(len(ni))
    for p in res.point_loads_si: m[ni[p.node]] += -p.Fy / QUAKE_G
    return np.maximum(m, 1.0)

def make_accelerogram(pga_g, magnitude, duration, dt, seed):
    """Synthetic ground acceleration (m/s^2): Kanai-Tajimi / Clough-Penzien filtered noise under a Jennings envelope.
    A bigger magnitude gives longer, lower-frequency shaking.  The record is scaled so that its peak equals pga_g."""
    n = int(round(duration / dt)); rng = np.random.default_rng(seed)
    f = np.fft.rfftfreq(n, dt); w = 2 * np.pi * np.maximum(f, 1e-9)
    fg = float(np.clip(3.4 - 0.64 * (magnitude - 5.0), 0.7, 3.4)); wg = 2 * np.pi * fg; zg = 0.6        # dominant ground frequency
    kt = (wg**4 + 4 * zg**2 * wg**2 * w**2) / ((wg**2 - w**2)**2 + 4 * zg**2 * wg**2 * w**2)
    wf = 2 * np.pi * 0.15; cp = w**4 / ((wf**2 - w**2)**2 + 4 * 0.6**2 * wf**2 * w**2)                  # high-pass: no drifting ground
    spec = np.fft.rfft(rng.standard_normal(n)) * np.sqrt(kt * cp); spec[0] = 0.0
    a = np.fft.irfft(spec, n)
    t = np.arange(n) * dt; t1 = 0.18 * duration; t2 = 0.45 * duration                                    # build-up, strong phase, decay
    a *= np.where(t < t1, (t / t1)**2, np.where(t < t2, 1.0, np.exp(-3.2 * (t - t2) / (duration - t2))))
    return a / (np.abs(a).max() or 1.0) * pga_g * QUAKE_G

class QuakeModal:
    """Free-vibration modes of the bridge: computed once per model, reused for every earthquake."""
    def __init__(self, model, n_modes=90):
        import scipy.sparse as sp, scipy.sparse.linalg as spl
        K, node_ids, ni = _assemble_stiffness(model); self.node_ids = node_ids; self.ni = ni
        n_dof = len(node_ids) * DOF_PER_NODE
        mn = _nodal_mass(model, ni); self.total_mass = float(mn.sum())
        M = np.zeros(n_dof)
        for a in range(3): M[a::DOF_PER_NODE] = mn                                      # translational mass
        for a in range(3, 6): M[a::DOF_PER_NODE] = mn * 0.25                            # small rotary inertia (r = 0.5 m)
        fixed = set()
        for n, dofs in model.support_dofs.items():
            b = ni[n] * DOF_PER_NODE; fixed.update(b + LOCAL_DOF_INDEX[d] for d in dofs)
        free = np.array([d for d in range(n_dof) if d not in fixed])
        Kff = K[free][:, free].tocsc(); Mff = sp.diags(M[free]).tocsc()
        nm = int(min(n_modes, len(free) - 2))
        w2, phi = spl.eigsh(Kff, k=nm, M=Mff, sigma=0.0, which='LM')
        o = np.argsort(w2); w2 = np.maximum(w2[o], 1e-12); phi = phi[:, o]
        self.omega = np.sqrt(w2); self.freq = self.omega / (2 * np.pi); self.n_modes = nm
        full = np.zeros((n_dof, nm)); full[free] = phi                                    # mass-normalised mode shapes
        self.phi_t = np.stack([full[a::DOF_PER_NODE] for a in range(3)], axis=0)          # (X/Y/Z, nodes, modes)
        gam = []
        for a in range(3):                                                                # modal participation for ground motion along X, Y, Z
            r = np.zeros(n_dof); r[a::DOF_PER_NODE] = 1.0
            gam.append(phi.T @ (M[free] * r[free]))
        self.dir_gamma = np.array(gam)                                                    # (3, modes)
        self.mass_ratio = self.dir_gamma**2 / self.total_mass                             # effective modal mass fraction

class QuakeRun:
    """One earthquake: the ground record and the modal response to it (Newmark average acceleration, every mode decoupled)."""
    def __init__(self, modal, preset, direction, damping, seed=7):
        label, mag, pga, dur = preset; self.label = label; self.magnitude = mag; self.pga = pga; self.duration = dur
        self.dt = 0.01; n = int(round(dur / self.dt)); self.n = n
        self.dirs = {'X': (0,), 'Z': (2,), 'Y': (1,), 'XZ': (0, 2), 'XYZ': (0, 1, 2)}[direction]
        share = {0: 1.0, 2: 0.85, 1: 0.55}                                                # vertical shaking is weaker than horizontal
        self.acc = np.zeros((3, n))
        for a in self.dirs: self.acc[a] = make_accelerogram(pga * share[a], mag, dur, self.dt, seed + 11 * a)
        w = modal.omega; z = float(damping); nm = modal.n_modes; dt = self.dt; self.damping = z
        P = -(modal.dir_gamma.T @ self.acc)                                               # (modes, n) modal loads
        beta, gam = 0.25, 0.5
        kh = w**2 + gam / (beta * dt) * 2 * z * w + 1.0 / (beta * dt**2)
        q = np.zeros((n, nm)); v = np.zeros(nm); acc = P[:, 0].copy(); qq = np.zeros(nm)
        for k in range(1, n):
            c1 = v / (beta * dt) + acc / (2 * beta) + 2 * z * w * ((gam / (2 * beta) - 1.0) * dt * acc + (gam / beta) * v)
            dq = (P[:, k] - P[:, k - 1] + c1) / kh
            dv = gam / (beta * dt) * dq - gam / beta * v + dt * (1.0 - gam / (2 * beta)) * acc
            da = dq / (beta * dt**2) - v / (beta * dt) - acc / (2 * beta)
            qq = qq + dq; v = v + dv; acc = acc + da; q[k] = qq
        self.q = q
        self.ground = np.array([self._double_integrate(self.acc[a]) for a in range(3)])  # ground displacement (X, Y, Z), m
        self.peak = 1e-9; self.peak_node = None; self.node_peak = None; self.f_dom = float(modal.freq[0])
    def _double_integrate(self, a, fmin=0.08):
        f = np.fft.rfftfreq(len(a), self.dt); w = 2 * np.pi * f; A = np.fft.rfft(a)
        D = np.zeros_like(A); ok = f >= fmin; D[ok] = -A[ok] / w[ok]**2
        return np.fft.irfft(D, len(a))
    def displacement(self, modal, k):
        """Displacement of every node relative to the moving ground at time step k: (nodes, 3) in global X, Y, Z, metres."""
        qk = self.q[k]
        return np.stack([modal.phi_t[a] @ qk for a in range(3)], axis=1)
    def analyse(self, modal, step=4):
        """Peak displacement of every node over the whole record (colour scale, automatic amplification, summary)."""
        npk = np.zeros(len(modal.node_ids))
        for s in range(0, self.n, step): npk = np.maximum(npk, np.linalg.norm(self.displacement(modal, s), axis=1))
        self.node_peak = npk; self.peak = float(npk.max()) or 1e-9; self.peak_node = modal.node_ids[int(npk.argmax())]
        self.peak_ground = float(np.abs(self.ground).max()); self.peak_acc = float(np.abs(self.acc).max() / QUAKE_G)
        self.f_dom = float(modal.freq[int(modal.mass_ratio[list(self.dirs)].sum(axis=0).argmax())])
        return self

# =============================================================================
#                 E X C E L   E X P O R T   (every result of every case)
# =============================================================================
def export_results_xlsx(path, model, load_cases, combos, basis, active_id, check_fn, status_fn, modal=None, run=None, progress=None):
    """Write one workbook with everything: summary, cases, model, materials, loads, displacements, reactions, member end forces,
    moment / shear / axial diagrams, per-member envelope and code-check utilisation for EVERY load case and combination.
    basis = {load-case id: SolveResult}; combinations are superpositions of those.  check_fn(name, end_forces) -> code-check dict,
    status_fn(check) -> label.  Rows are streamed (write-only mode) so the 6,800-member model stays fast."""
    import datetime
    from openpyxl import Workbook
    from openpyxl.cell import WriteOnlyCell
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    P = progress or (lambda msg: None)
    u = model.units; fu = u.label(Quantity.FORCE); mu = u.label(Quantity.MOMENT); lu = u.label(Quantity.LENGTH_GEOM); su = u.label(Quantity.STRESS)
    kf = u.convert(from_si(1.0, Quantity.FORCE), Quantity.FORCE); km = u.convert(from_si(1.0, Quantity.MOMENT), Quantity.MOMENT); kl = u.convert(from_si(1.0, Quantity.LENGTH_GEOM), Quantity.LENGTH_GEOM)
    lab6 = ('UX', 'UY', 'UZ', 'RX', 'RY', 'RZ')
    node_ids = sorted(model.nodes); ni = {n: i for i, n in enumerate(node_ids)}; sup = list(model.support_nodes); mnames = list(model.members); nm = len(mnames)
    # ---- solved arrays for the base cases, then every case / combination by superposition ----
    base = {}
    for cid, r in basis.items():
        D = np.array([[r.displacements[n][k] for k in lab6] for n in node_ids], float)
        R = np.array([[r.reactions[n][k] for k in lab6] for n in sup], float)
        F = np.array([[r.member_end_forces[m][e][k] for e in ('i', 'j') for k in lab6] for m in mnames], float)
        L = np.zeros((len(node_ids), 6))
        for p in resolve_load_case(model, load_cases[cid]).point_loads_si: L[ni[p.node]] += [p.Fx, p.Fy, p.Fz, p.Mx, p.My, p.Mz]
        base[cid] = (D, R, F, L)
    cases = [(cid, lc.name, 'Load case', {cid: 1.0}, lc.category) for cid, lc in load_cases.items()]
    cases += [(cid, cb.name, 'Combination', dict(cb.factors), cb.design_method) for cid, cb in combos.items()]
    sol = {}
    for cid, name, kind, fac, cat in cases:
        z = [np.zeros_like(a) for a in base[next(iter(base))]]
        for k, f in fac.items():
            if k in base:
                for q in range(4): z[q] = z[q] + f * base[k][q]
        sol[cid] = tuple(z)
    case_label = {cid: f"{cid}  {name}" for cid, name, kind, fac, cat in cases}
    if active_id not in sol: active_id = cases[0][0]
    # ---- code-check utilisation of every member in every case ----
    P("Excel export · checking every member in every case…")
    UC = np.zeros((len(cases), nm))
    def es_of(f): return {'i': dict(zip(lab6, f[:6])), 'j': dict(zip(lab6, f[6:]))}
    for a, (cid, *_r) in enumerate(cases):
        F = sol[cid][2]
        for b, m in enumerate(mnames):
            try: UC[a, b] = float(check_fn(m, es_of(F[b]))['gov'])
            except Exception: UC[a, b] = 0.0
    gov_case = UC.argmax(axis=0)
    # ---- workbook helpers ----
    wb = Workbook(write_only=True)
    HF = Font(bold=True, color="FFFFFF"); HFILL = PatternFill("solid", fgColor="1F2A44"); TFONT = Font(bold=True, size=14, color="1F2A44")
    RED = PatternFill("solid", fgColor="F8CBAD"); AMB = PatternFill("solid", fgColor="FFE699"); GRN = PatternFill("solid", fgColor="C6E0B4"); SUB = Font(bold=True, color="1F2A44")
    def sheet(title, widths, header=None, note=None, freeze=True):
        ws = wb.create_sheet(title)
        for i, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(i)].width = w
        if header and freeze: ws.freeze_panes = f"A{(2 if note else 1) + 1}"                 # must be set before the first row is written
        if note: ws.append([WriteOnlyCell(ws, value=note)])
        if header: ws.append([_hc(ws, h) for h in header])
        return ws
    def _hc(ws, h):
        c = WriteOnlyCell(ws, value=h); c.font = HF; c.fill = HFILL; c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True); return c
    def ucell(ws, v):
        c = WriteOnlyCell(ws, value=round(float(v), 4))
        if v > 1.0: c.fill = RED
        elif v > 0.8: c.fill = AMB
        return c
    def r(v, d=6): return round(float(v), d)
    def tabrow(ws, vals): ws.append(vals)
    # ---------- 1. Summary ----------
    P("Excel export · summary & cases…")
    ws = sheet("Summary", [38, 26, 62], freeze=False)
    def kv(k, v, note=""):
        a = WriteOnlyCell(ws, value=k); a.font = SUB; ws.append([a, v, note])
    t = WriteOnlyCell(ws, value="SOLVER 5 — Millau Viaduct · Complete Analysis Results"); t.font = TFONT; ws.append([t]); ws.append([])
    kv("Exported", datetime.datetime.now().strftime("%Y-%m-%d %H:%M")); kv("Unit system", model.units.system, f"forces {fu} · moments {mu} · lengths {lu} · stress {su}")
    kv("Active case in the app", case_label[active_id]); ws.append([])
    h = WriteOnlyCell(ws, value="MODEL"); h.font = TFONT; ws.append([h])
    xs = np.array([model.nodes[n] for n in node_ids], float); span = xs.max(0) - xs.min(0)
    kv("Nodes", len(node_ids)); kv("Members", nm); kv("Supported nodes", len(sup)); kv("Degrees of freedom", len(node_ids) * DOF_PER_NODE)
    kv(f"Overall length ({lu})", r(span[0] * kl, 2)); kv(f"Overall width ({lu})", r(span[2] * kl, 2)); kv(f"Overall height ({lu})", r(span[1] * kl, 2))
    cnt = {}
    for m in mnames: cnt[model.member_type[m]] = cnt.get(model.member_type[m], 0) + 1
    kv("Members by type", ", ".join(f"{k} {v}" for k, v in sorted(cnt.items())))
    tm = 0.0
    try: tm = float(sum(-p.Fy for p in resolve_load_case(model, load_cases['LC1']).point_loads_si)) / 9.80665 / 1e3
    except Exception: pass
    if tm: kv("Dead-load mass (t)", r(tm, 0), "self weight + surfacing (LC1)")
    ws.append([])
    h = WriteOnlyCell(ws, value="ENVELOPE OVER ALL LOAD CASES & COMBINATIONS"); h.font = TFONT; ws.append([h])
    dm = {cid: np.linalg.norm(sol[cid][0][:, :3], axis=1) for cid, *_r in cases}
    wc = max(dm, key=lambda c: dm[c].max()); wn = node_ids[int(dm[wc].argmax())]
    kv(f"Largest displacement ({lu})", r(dm[wc].max() * kl, 4), f"node {wn} · {case_label[wc]}")
    mg = int(UC.max(axis=0).argmax()); mc = int(gov_case[mg])
    kv("Largest code-check ratio (D/C)", r(UC.max(), 3), f"member {mnames[mg]} · {case_label[cases[mc][0]]}")
    kv("Members with D/C > 1.0", int((UC.max(axis=0) > 1.0).sum()), "in at least one case / combination"); kv("Members with D/C ≤ 0.8", int((UC.max(axis=0) <= 0.8).sum()))
    kv("Cases solved", len(cases), "base load cases solved, combinations by superposition (the problem is linear)")
    ws.append([])
    h = WriteOnlyCell(ws, value="SHEETS IN THIS WORKBOOK"); h.font = TFONT; ws.append([h])
    index = [("Case Summary", "Equilibrium check, largest displacement, forces, moments and D/C of every case"), ("Load Cases", "Load cases and combination factors"),
             ("Nodes", "Coordinates and supports"), ("Members", "Connectivity, type, material, section, length"), ("Materials & Sections", "Properties of everything assigned"),
             ("Applied Loads", "Nodal loads of every case (global)"), ("Displacements", "UX UY UZ RX RY RZ of every node, every case"), ("Reactions", "Support reactions, every case"),
             ("End Forces", "Axial, shear, torsion, bending moments at both ends of every member, every case"),
             ("Moment Diagrams", f"Axial / shear / torsion / bending-moment values along every member (11 stations) for the active case"),
             ("Member Envelope", "Largest axial, shear, torsion and moments of every member over all cases"), ("Code Checks", "Demand/capacity of every member in every case (NSCP / AISC / ACI basis)")]
    if modal is not None: index.append(("Modal", "Natural frequencies, periods and modal mass participation"))
    if run is not None: index.append(("Earthquake", "Settings and results of the last earthquake simulation"))
    for k, d in index: kv(k, d)
    # ---------- 2. Case Summary ----------
    ws = sheet("Case Summary", [10, 34, 13] + [14] * 17, ["ID", "Name", "Type", f"ΣFx applied ({fu})", f"ΣFy applied ({fu})", f"ΣFz applied ({fu})", f"ΣRx ({fu})", f"ΣRy ({fu})", f"ΣRz ({fu})",
        f"Residual Fy ({fu})", f"Max |disp| ({lu})", "at node", f"Max |axial| ({fu})", f"Max |shear| ({fu})", f"Max |My| ({mu})", f"Max |Mz| ({mu})", f"Max |torsion| ({mu})", "Max D/C", "Governing member", "Members D/C>1"])
    for a, (cid, name, kind, fac, cat) in enumerate(cases):
        D, R, F, L = sol[cid]; sa = L[:, :3].sum(0) * kf; sr = R[:, :3].sum(0) * kf
        axl = np.maximum(np.abs(F[:, 0]), np.abs(F[:, 6])); shr = np.maximum(np.hypot(F[:, 1], F[:, 2]), np.hypot(F[:, 7], F[:, 8]))
        ws.append([cid, name, kind] + [r(x, 3) for x in (*sa, *sr)] + [r(sa[1] + sr[1], 6), r(dm[cid].max() * kl, 5), node_ids[int(dm[cid].argmax())], r(axl.max() * kf, 3), r(shr.max() * kf, 3),
                   r(max(abs(F[:, 4]).max(), abs(F[:, 10]).max()) * km, 3), r(max(abs(F[:, 5]).max(), abs(F[:, 11]).max()) * km, 3), r(max(abs(F[:, 3]).max(), abs(F[:, 9]).max()) * km, 3),
                   ucell(ws, UC[a].max()), mnames[int(UC[a].argmax())], int((UC[a] > 1.0).sum())])
    # ---------- 3. Load Cases ----------
    ws = sheet("Load Cases", [10, 34, 14, 16, 12, 12, 12, 12], ["ID", "Name", "Category / method", "Self-weight factor", "Applied nodes"] + [], freeze=False)
    for cid, lc in load_cases.items(): ws.append([cid, lc.name, lc.category, lc.self_weight_factor, int(np.count_nonzero(np.abs(base[cid][3]).sum(axis=1)))])
    ws.append([]); ws.append([_hc(ws, h) for h in ["Combination", "Name", "Method"] + [f"Factor {k}" for k in load_cases]])
    for cid, cb in combos.items(): ws.append([cid, cb.name, cb.design_method] + [cb.factors.get(k, 0.0) for k in load_cases])
    # ---------- 4. Nodes ----------
    ws = sheet("Nodes", [10, 14, 14, 14, 12, 26], ["Node", f"X ({lu})", f"Y vertical ({lu})", f"Z ({lu})", "Supported", "Restrained DOFs"])
    for n in node_ids:
        c = model.nodes[n]; ws.append([n, r(c[0] * kl, 4), r(c[1] * kl, 4), r(c[2] * kl, 4), "Yes" if n in model.support_dofs else "", ", ".join(sorted(model.support_dofs.get(n, ())))])
    # ---------- 5. Members ----------
    P("Excel export · model tables…")
    ws = sheet("Members", [12, 9, 9, 14, 14, 14, 14, 12], ["Member", "Node i", "Node j", "Type", "Material", "Section", f"Length ({lu})", "Pinned ends"])
    for m, (i, j) in model.members.items():
        a = model.assignment[model.member_type[m]]; ws.append([m, i, j, model.member_type[m], a['material'], a['section'], r(model.member_length_display(m), 4), "Yes" if model.member_releases[m]['Pinned'] else ""])
    # ---------- 6. Materials & Sections ----------
    ws = sheet("Materials & Sections", [16, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14], freeze=False)
    ws.append([_hc(ws, h) for h in ["Member type", "Material", "Section", "Members"]])
    for typ, a in model.assignment.items(): ws.append([typ, a['material'], a['section'], cnt.get(typ, 0)])
    ws.append([]); ws.append([_hc(ws, h) for h in ["Material", "Category", f"E ({su})", f"G ({su})", "Poisson ν", f"Fy ({su})", f"Fu ({su})", f"Unit weight ({u.label(Quantity.UNIT_WEIGHT)})", f"Thermal ({u.label(Quantity.THERMAL)})"]])
    used_m = sorted({a['material'] for a in model.assignment.values()}); used_s = sorted({a['section'] for a in model.assignment.values()})
    for k in used_m:
        mt = model.materials.get(k); ws.append([k, mt.category, r(u.convert(mt.E, Quantity.STRESS), 2), r(u.convert(mt.G, Quantity.STRESS), 2), mt.nu, r(u.convert(mt.Fy, Quantity.STRESS), 2),
                                                   (r(u.convert(mt.Fu, Quantity.STRESS), 2) if mt.Fu else ""), r(u.convert(mt.density, Quantity.UNIT_WEIGHT), 4), r(u.convert(mt.therm, Quantity.THERMAL), 3)])
    ws.append([]); la, lb, lc_, ld = (u.label(q) for q in (Quantity.AREA, Quantity.LENGTH_SECTION, Quantity.INERTIA, Quantity.SECTION_MODULUS))
    ws.append([_hc(ws, h) for h in ["Section", f"A ({la})", f"d ({lb})", f"Ix ({lc_})", f"Iy ({lc_})", f"Sx ({ld})", f"Sy ({ld})", f"Zx ({ld})", f"Zy ({ld})", f"rx ({lb})", f"ry ({lb})", f"J ({lc_})"]])
    for k in used_s:
        s = model.sections.get(k)
        ws.append([k, r(u.convert(s.A, Quantity.AREA), 2), r(u.convert(s.d, Quantity.LENGTH_SECTION), 2), r(u.convert(s.Ix, Quantity.INERTIA), 0), r(u.convert(s.Iy, Quantity.INERTIA), 0),
                   r(u.convert(s.Sx, Quantity.SECTION_MODULUS), 0), r(u.convert(s.Sy, Quantity.SECTION_MODULUS), 0), r(u.convert(s.Zx, Quantity.SECTION_MODULUS), 0), r(u.convert(s.Zy, Quantity.SECTION_MODULUS), 0),
                   r(u.convert(s.rx, Quantity.LENGTH_SECTION), 2), r(u.convert(s.ry, Quantity.LENGTH_SECTION), 2), r(u.convert(s.J, Quantity.INERTIA), 0)])
    # ---------- 7. Applied loads ----------
    P("Excel export · loads, displacements, reactions…")
    ws = sheet("Applied Loads", [30, 10, 14, 14, 14, 14, 14, 14], ["Case", "Node", f"Fx ({fu})", f"Fy ({fu})", f"Fz ({fu})", f"Mx ({mu})", f"My ({mu})", f"Mz ({mu})"])
    for cid, *_r in cases:
        L = sol[cid][3]
        for k in np.nonzero(np.abs(L).sum(axis=1))[0]: ws.append([case_label[cid], node_ids[k]] + [r(L[k, q] * (kf if q < 3 else km), 4) for q in range(6)])
    # ---------- 8. Displacements ----------
    ws = sheet("Displacements", [30, 10, 14, 14, 14, 14, 14, 14, 14], ["Case", "Node", f"UX ({lu})", f"UY ({lu})", f"UZ ({lu})", "RX (rad)", "RY (rad)", "RZ (rad)", f"Resultant ({lu})"])
    for cid, *_r in cases:
        D = sol[cid][0]
        for k, n in enumerate(node_ids): ws.append([case_label[cid], n] + [r(D[k, q] * kl, 7) for q in range(3)] + [r(D[k, q], 9) for q in range(3, 6)] + [r(dm[cid][k] * kl, 7)])
    # ---------- 9. Reactions ----------
    ws = sheet("Reactions", [30, 10, 14, 14, 14, 14, 14, 14], ["Case", "Node", f"Rx ({fu})", f"Ry ({fu})", f"Rz ({fu})", f"Mx ({mu})", f"My ({mu})", f"Mz ({mu})"])
    for cid, *_r in cases:
        R = sol[cid][1]
        for k, n in enumerate(sup): ws.append([case_label[cid], n] + [r(R[k, q] * (kf if q < 3 else km), 4) for q in range(6)])
    # ---------- 10. End forces ----------
    P("Excel export · member end forces (every member, every case)…")
    ws = sheet("End Forces", [30, 10, 8, 14, 14, 14, 14, 14, 14, 16], ["Case", "Member", "End", f"Axial Fx ({fu})", f"Shear Fy ({fu})", f"Shear Fz ({fu})", f"Torsion Mx ({mu})", f"Moment My ({mu})", f"Moment Mz ({mu})", f"Axial, tension + ({fu})"],
               note="Local member-axis end forces exactly as the solver reports them. Last column: axial force with tension positive.")
    for cid, *_r in cases:
        F = sol[cid][2]; lbl = case_label[cid]
        for b, m in enumerate(mnames):
            f = F[b]
            ws.append([lbl, m, "i"] + [r(f[q] * (kf if q < 3 else km), 4) for q in range(6)] + [r(-f[0] * kf, 4)])
            ws.append([lbl, m, "j"] + [r(f[6 + q] * (kf if q < 3 else km), 4) for q in range(6)] + [r(f[6] * kf, 4)])
    # ---------- 11. Moment diagrams (active case) ----------
    P("Excel export · moment diagrams…")
    ws = sheet("Moment Diagrams", [12, 9, 14, 10, 14, 14, 14, 14, 14, 14], ["Member", "Station", f"x ({lu})", "x / L", f"Axial ({fu})", f"Shear Vy ({fu})", f"Shear Vz ({fu})", f"Torsion ({mu})", f"Moment My ({mu})", f"Moment Mz ({mu})"],
               note=f"Internal forces along every member for: {case_label[active_id]}  (no loads act between the nodes, so shear is constant and moment varies linearly)")
    Fa = sol[active_id][2]; ns_ = 11
    for b, m in enumerate(mnames):
        f = Fa[b]; Lm = model.member_length(m)
        for s_ in range(ns_):
            xi = s_ / (ns_ - 1); x = xi * Lm
            ws.append([m, s_ + 1, r(x * kl, 4), r(xi, 3), r(-f[0] * kf, 4), r(-f[1] * kf, 4), r(-f[2] * kf, 4), r(-f[3] * km, 4), r((-f[4] - f[2] * x) * km, 4), r((-f[5] + f[1] * x) * km, 4)])
    # ---------- 12. Member envelope ----------
    P("Excel export · envelope & code checks…")
    ws = sheet("Member Envelope", [12, 14, 14, 18, 18, 16, 16, 16, 16, 16, 12, 28], ["Member", "Type", "Section", f"Max tension ({fu})", f"Max compression ({fu})", f"Max |Vy| ({fu})", f"Max |Vz| ({fu})", f"Max |torsion| ({mu})",
        f"Max |My| ({mu})", f"Max |Mz| ({mu})", "Max D/C", "Governing case"])
    allF = np.stack([sol[cid][2] for cid, *_r in cases])                                        # (cases, members, 12)
    Nt = np.maximum(-allF[:, :, 0], allF[:, :, 6]).max(axis=0); Nc = np.minimum(-allF[:, :, 0], allF[:, :, 6]).min(axis=0)
    ab = np.abs(allF); mx = lambda a_, b_: np.maximum(ab[:, :, a_], ab[:, :, b_]).max(axis=0)
    Vy, Vz, Tq, My, Mz = mx(1, 7), mx(2, 8), mx(3, 9), mx(4, 10), mx(5, 11)
    for b, m in enumerate(mnames):
        ws.append([m, model.member_type[m], model.assignment[model.member_type[m]]['section'], r(max(Nt[b], 0.0) * kf, 3), r(min(Nc[b], 0.0) * kf, 3), r(Vy[b] * kf, 3), r(Vz[b] * kf, 3), r(Tq[b] * km, 3),
                   r(My[b] * km, 3), r(Mz[b] * km, 3), ucell(ws, UC[:, b].max()), case_label[cases[int(gov_case[b])][0]]])
    # ---------- 13. Code checks ----------
    ws = sheet("Code Checks", [12, 14, 14] + [11] * len(cases) + [11, 28, 22], ["Member", "Type", "Section"] + [c[0] for c in cases] + ["Max D/C", "Governing case", "Status"],
               note="Demand / capacity ratio per case & combination.  Steel: AISC 360-10 (NSCP 2015 Ch.5).  Concrete: ACI 318-14 (NSCP 2015 Ch.4, assumed reinforcement).  Red > 1.0, amber > 0.8.  99 = ratio capped by the check (the member has no capacity for that action).")
    for b, m in enumerate(mnames):
        gcid = cases[int(gov_case[b])][0]
        try: stt = status_fn(check_fn(m, es_of(sol[gcid][2][b])))
        except Exception: stt = ""
        ws.append([m, model.member_type[m], model.assignment[model.member_type[m]]['section']] + [ucell(ws, UC[a, b]) for a in range(len(cases))] + [ucell(ws, UC[:, b].max()), case_label[gcid], stt])
    # ---------- 14/15. Modal & Earthquake ----------
    if modal is not None:
        P("Excel export · modal data…")
        ws = sheet("Modal", [8, 14, 12, 14, 14, 14, 14, 14, 14, 14], ["Mode", "Frequency (Hz)", "Period (s)", "ω (rad/s)", "Mass X (%)", "Mass Y (%)", "Mass Z (%)", "Cum. X (%)", "Cum. Y (%)", "Cum. Z (%)"],
                   note="Free-vibration modes of the bridge (mass = dead load).  Mass X = along the bridge, Y = vertical, Z = across.")
        cum = np.cumsum(modal.mass_ratio, axis=1) * 100.0
        for k in range(modal.n_modes):
            ws.append([k + 1, r(modal.freq[k], 5), r(1.0 / modal.freq[k], 4), r(modal.omega[k], 5)] + [r(modal.mass_ratio[a, k] * 100, 4) for a in range(3)] + [r(cum[a, k], 3) for a in range(3)])
    if run is not None and getattr(run, 'node_peak', None) is not None and modal is not None:
        ws = sheet("Earthquake", [40, 20, 16, 16, 16], freeze=False)
        def kv2(k, v, note=""):
            a = WriteOnlyCell(ws, value=k); a.font = SUB; ws.append([a, v, note])
        t = WriteOnlyCell(ws, value="Last earthquake simulation"); t.font = TFONT; ws.append([t]); ws.append([])
        kv2("Event", run.label); kv2("Magnitude", run.magnitude); kv2("Peak ground acceleration (g)", r(run.peak_acc, 3)); kv2("Duration (s)", run.duration)
        kv2("Shaking direction", "+".join({0: 'X', 1: 'Y', 2: 'Z'}[a] for a in run.dirs)); kv2("Damping ratio (%)", r(getattr(run, 'damping', 0.03) * 100, 2))
        kv2(f"Peak ground displacement ({lu})", r(run.peak_ground * kl, 4)); kv2(f"Peak structural displacement relative to ground ({lu})", r(run.peak * kl, 4), f"at node {run.peak_node}")
        kv2("Dominant frequency (Hz)", r(run.f_dom, 4)); kv2("Dominant period (s)", r(1.0 / run.f_dom, 3)); ws.append([])
        ws.append([_hc(ws, h) for h in ["Node", f"X ({lu})", f"Y ({lu})", f"Z ({lu})", f"Peak displacement ({lu})"]])
        for k, n in enumerate(modal.node_ids): ws.append([n] + [r(model.nodes[n][q] * kl, 3) for q in range(3)] + [r(run.node_peak[k] * kl, 5)])
    P("Excel export · saving the workbook…")
    wb.save(path)
    return dict(cases=len(cases), members=nm, nodes=len(node_ids), max_uc=float(UC.max()))

# =============================================================================
#              A U T O C A D   L I N E   D R A W I N G   (DXF)
# =============================================================================
# Written as an ASCII DXF (R12 / AC1009): opens in every AutoCAD version, and in BricsCAD, DraftSight, LibreCAD ...
CAD_CAT_COLOR = {'STEEL': 5, 'CONCRETE': 8, 'CABLE': 30, 'ALUMINUM': 4, 'OTHER': 7}                 # AutoCAD colour index per material family
CAD_CAT_OF = {'Hot Rolled': 'STEEL', 'Concrete': 'CONCRETE', 'Cable': 'CABLE', 'Aluminum': 'ALUMINUM'}

def write_dxf_line_drawing(path, model):
    """Every member as a LINE on a layer named MATERIAL-TYPE (STEEL-DECK_CHORD, CONCRETE-PIER_LEG, CABLE-CABLE ...), support symbols, pier labels
    and a title.  Metres.  CAD axes: X along the bridge, Y across, Z up (the model's own Y is the vertical axis, so it is swapped on the way out)."""
    layers = {}; lines = []
    def P(c): return (float(c[0]), float(c[2]), float(c[1]))                                       # model (x, y-up, z) -> CAD (x, y, z-up)
    def lay(name, col): layers.setdefault(name, col)
    def ln(layer, a, b): lines.append(f"0\nLINE\n8\n{layer}\n10\n{a[0]:.4f}\n20\n{a[1]:.4f}\n30\n{a[2]:.4f}\n11\n{b[0]:.4f}\n21\n{b[1]:.4f}\n31\n{b[2]:.4f}\n")
    def text(layer, p, h, s, rot=0.0): lines.append(f"0\nTEXT\n8\n{layer}\n10\n{p[0]:.4f}\n20\n{p[1]:.4f}\n30\n{p[2]:.4f}\n40\n{h:.3f}\n1\n{s}\n50\n{rot:.1f}\n")
    for m, (i, j) in model.members.items():
        typ = model.member_type[m]; cat = CAD_CAT_OF.get(model.member_material(m).category, 'OTHER'); name = f"{cat}-{typ.upper()}"
        lay(name, CAD_CAT_COLOR[cat]); ln(name, P(model.nodes[i]), P(model.nodes[j]))
    lay('SUPPORTS', 3); s = 4.0
    for n in model.support_nodes:
        x, y, z = P(model.nodes[n])
        ln('SUPPORTS', (x, y, z), (x - s, y, z - s * 1.6)); ln('SUPPORTS', (x, y, z), (x + s, y, z - s * 1.6)); ln('SUPPORTS', (x - s, y, z - s * 1.6), (x + s, y, z - s * 1.6))
        ln('SUPPORTS', (x, y - s, z - s * 1.6), (x, y + s, z - s * 1.6))
    lay('ANNOTATION', 7); xs = [model.nodes[n][0] for n in model.nodes]; zs = [model.nodes[n][1] for n in model.nodes]; lo, hi = min(xs), max(xs)
    for k, xp in enumerate(MILLAU_PIER_X, 1):
        base = min((model.nodes[n][1] for n in model.support_nodes if abs(model.nodes[n][0] - xp) < 30.0), default=min(zs))
        text('ANNOTATION', (xp - 8.0, 0.0, base - 30.0), 14.0, f"P{k}")
    text('ANNOTATION', (lo, 0.0, max(zs) + 40.0), 22.0, "MILLAU VIADUCT - SOLVER 5 LINE DRAWING"); text('ANNOTATION', (lo, 0.0, max(zs) + 12.0), 12.0, "Units: metres   |   Layers: MATERIAL-MEMBERTYPE   |   X along bridge, Y across, Z up")
    out = ["0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1009\n0\nENDSEC\n", "0\nSECTION\n2\nTABLES\n0\nTABLE\n2\nLTYPE\n70\n1\n0\nLTYPE\n2\nCONTINUOUS\n70\n0\n3\nSolid line\n72\n65\n73\n0\n40\n0.0\n0\nENDTAB\n",
           f"0\nTABLE\n2\nLAYER\n70\n{len(layers)}\n"]
    for name, col in sorted(layers.items()): out.append(f"0\nLAYER\n2\n{name}\n70\n0\n62\n{col}\n6\nCONTINUOUS\n")
    out.append("0\nENDTAB\n0\nENDSEC\n0\nSECTION\n2\nENTITIES\n"); out.extend(lines); out.append("0\nENDSEC\n0\nEOF\n")
    with open(path, 'w', encoding='ascii', newline='\r\n') as f: f.write("".join(out))
    counts = {}
    for m in model.members: counts[model.member_type[m]] = counts.get(model.member_type[m], 0) + 1
    return dict(members=len(model.members), layers=sorted(layers), entities=len(lines))

# =============================================================================
#              T U P   T H E M E
# =============================================================================
ACCENT      = "#6E0909"
ACCENT_HOV  = "#8B1010"
ACCENT_SOFT = "#F5E4E4"
GREEN       = "#15803D"
RED         = "#B91C1C"
BG          = "#E5E6E5"
PANEL       = "#FFFFFF"
PANEL_ALT   = "#F4F5F4"
BORDER      = "#C8CAC8"
BORDER_DARK = "#B0B2B0"
TEXT        = "#1A1A1A"
TEXT_MUTED  = "#6B6B6B"

# AutoCAD Dark Mode Colors
COLOR = {'deck':'#9EBDEB', 'deck_edge':'#9EBDEB', 'deck_cross':'#FA9E4D',
         'deck_chord':'#9EBDEB', 'deck_web':'#FA9E4D', 'deck_diag':'#FA9E4D',
         'pier':'#FA8029', 'pier_leg':'#FA8029', 'pier_brace':'#9E8CFF',
         'pylon':'#FAFAFF', 'pylon_chord':'#9EBDEB', 'pylon_brace':'#FA9E4D', 'cable':'#FFFFFF'}
CANVAS_BG = '#212836'
GRID_MINOR = '#2A3342'
GRID_MAJOR = '#344056'

APP_NAME   = "Solver 5 — Millau Viaduct"
APP_AUTHOR = "Cyril John T. Jamison"
APP_TAGLINE = "3D space-frame · AutoCAD-style View Controls"

STYLESHEET = f"""
QMainWindow, QWidget {{ background: {BG}; color: {TEXT}; font-size: 12px; font-family: "Segoe UI", sans-serif; }}
QMenuBar {{ background: {PANEL}; border-bottom: 1px solid {BORDER}; padding: 2px 8px; }}
QMenuBar::item {{ padding: 5px 12px; background: transparent; color: {TEXT}; }}
QMenuBar::item:selected {{ background: {ACCENT_SOFT}; color: {ACCENT}; border-radius: 4px; }}
QMenu {{ background: {PANEL}; border: 1px solid {BORDER}; padding: 4px; }}
QMenu::item {{ padding: 6px 24px 6px 20px; }}
QMenu::item:selected {{ background: {ACCENT_SOFT}; color: {ACCENT}; }}
QToolButton {{ background: {PANEL}; border: 1px solid {BORDER_DARK}; border-radius: 5px; padding: 5px 10px; color: {TEXT}; font-weight: 500; }}
QToolButton:hover {{ background: {ACCENT_SOFT}; border-color: {ACCENT}; color: {ACCENT}; }}
QToolButton:pressed, QToolButton:checked {{ background: {ACCENT}; color: #FFFFFF; border-color: {ACCENT}; }}
QTabWidget#resultTabs::pane {{ border: 1px solid {BORDER}; background: {PANEL}; border-radius: 6px; top: -1px; }}
QTabWidget#resultTabs QTabBar::tab {{ background: transparent; color: {TEXT_MUTED}; padding: 7px 16px; border: none; font-size: 11px; border-bottom: 2px solid transparent; }}
QTabWidget#resultTabs QTabBar::tab:hover {{ color: {TEXT}; }}
QTabWidget#resultTabs QTabBar::tab:selected {{ color: {ACCENT}; border-bottom-color: {ACCENT}; font-weight: 600; }}
QPushButton {{ background: {PANEL}; color: {TEXT}; border: 1px solid {BORDER_DARK}; border-radius: 5px; padding: 6px 12px; font-weight: 500; }}
QPushButton:hover {{ background: {ACCENT_SOFT}; border-color: {ACCENT}; color: {ACCENT}; }}
QPushButton:pressed {{ background: {ACCENT}; color: #FFFFFF; border-color: {ACCENT}; }}
QPushButton.primary {{ background: {ACCENT}; color: #FFFFFF; border-color: {ACCENT}; font-weight: 600; }}
QPushButton.primary:hover {{ background: {ACCENT_HOV}; border-color: {ACCENT_HOV}; color: #FFFFFF; }}
QComboBox, QLineEdit {{ background: {PANEL}; color: {TEXT}; border: 1px solid {BORDER_DARK}; border-radius: 5px; padding: 4px 8px; min-height: 18px; font-size: 11px; }}
QComboBox:hover, QLineEdit:hover {{ border-color: {ACCENT}; }}
QComboBox::drop-down {{ border: none; width: 18px; }}
QComboBox QAbstractItemView {{ background: {PANEL}; border: 1px solid {BORDER}; selection-background-color: {ACCENT_SOFT}; selection-color: {ACCENT}; outline: none; }}
QHeaderView::section {{ background: {PANEL_ALT}; color: {TEXT_MUTED}; padding: 6px 8px; border: none; border-bottom: 1px solid {BORDER}; border-right: 1px solid {BORDER}; font-weight: 600; font-size: 10px; text-transform: uppercase; }}
QTableWidget {{ background: {PANEL}; color: {TEXT}; gridline-color: {BORDER}; border: 1px solid {BORDER}; font-family: "Consolas", monospace; font-size: 11px; }}
QTableWidget::item:selected {{ background: {ACCENT_SOFT}; color: {ACCENT}; }}
QTreeWidget {{ background: {PANEL}; color: {TEXT}; border: 1px solid {BORDER}; outline: none; font-size: 11px; }}
QTreeWidget::item:hover {{ background: {ACCENT_SOFT}; }}
QTreeWidget::item:selected {{ background: {ACCENT_SOFT}; color: {ACCENT}; border-left: 2px solid {ACCENT}; }}
QFrame#sectionCard {{ background: {PANEL}; border: 1px solid {BORDER}; border-radius: 6px; }}
QFrame#sectionHeader {{ background: {PANEL_ALT}; border-bottom: 1px solid {BORDER}; border-top-left-radius: 6px; border-top-right-radius: 6px; }}
QLabel#sectionTitle {{ color: {ACCENT}; font-size: 10px; font-weight: 700; text-transform: uppercase; padding: 4px 2px; }}
QFrame#kpi {{ background: {PANEL}; border: 1px solid {BORDER}; border-radius: 8px; }}
QFrame#kpi:hover {{ border-color: {ACCENT}; }}
QFrame#kpi QLabel {{ background: transparent; }}
QLabel#kpiIcon  {{ font-size: 16px; }}
QLabel#kpiLabel {{ color: {TEXT_MUTED}; font-size: 9px; font-weight: 700; text-transform: uppercase; }}
QLabel#kpiValue {{ color: {TEXT}; font-size: 15px; font-weight: 700; font-family: "Consolas", monospace; }}
QLabel#kpiUnit  {{ color: {TEXT_MUTED}; font-size: 10px; }}
QLabel#helpBar {{ background: {ACCENT_SOFT}; color: {ACCENT}; padding: 6px 12px; border-bottom: 1px solid {BORDER}; font-size: 11px; }}
QLabel#hint {{ color: {TEXT_MUTED}; font-size: 10px; font-style: italic; }}
QLabel#mono {{ font-family: "Consolas", monospace; font-size: 11px; }}
QLabel#authorFoot {{ color: {TEXT_MUTED}; font-size: 10px; font-style: italic; padding: 6px 2px 2px 2px; }}
QStatusBar {{ background: {PANEL}; border-top: 1px solid {BORDER}; color: {TEXT_MUTED}; font-size: 11px; }}
QStatusBar::item {{ border: none; }}
QScrollBar:vertical {{ background: transparent; width: 8px; border: none; }}
QScrollBar::handle:vertical {{ background: #B8BAB8; border-radius: 4px; min-height: 24px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}
QScrollBar:horizontal {{ background: transparent; height: 8px; border: none; }}
QScrollBar::handle:horizontal {{ background: #B8BAB8; border-radius: 4px; min-width: 24px; }}
QCheckBox {{ color: {TEXT}; spacing: 6px; font-size: 11px; }}
QCheckBox::indicator {{ width: 14px; height: 14px; border-radius: 3px; border: 1px solid {BORDER_DARK}; background: {PANEL}; }}
QCheckBox::indicator:checked {{ background: {ACCENT}; border-color: {ACCENT}; }}
QDialog {{ background: {BG}; }}
QToolTip {{ background-color: #FFF8E7; color: {TEXT}; border: 1px solid {ACCENT}; padding: 4px; }}
"""

# =============================================================================
#                     S H A R E D   H E L P E R S
# =============================================================================
class HelpBus(QObject):
    def __init__(self, app):
        super().__init__(app)
        self.listeners: List = []
        app.installEventFilter(self)
    def add_listener(self, fn): self.listeners.append(fn)
    def eventFilter(self, a0, a1):
        if a0 is None or a1 is None: return False
        if a1.type() == QEvent.Type.Enter:
            try:
                text = a0.property("helpText") or (a0.toolTip() if isinstance(a0, QWidget) else "") or ""
            except Exception: text = ""
            if text:
                first = text.split("\n")[0].split("<br>")[0]
                for tag in ("<b>", "</b>", "<i>", "</i>"): first = first.replace(tag, "")
                for fn in self.listeners: fn(first.strip())
        elif a1.type() == QEvent.Type.Leave:
            for fn in self.listeners: fn("")
        return False

def attach_help(widget, short, long_help=None):
    tip = f"<b style='color:{ACCENT};'>{short}</b>"
    if long_help: tip += f"<br><span style='color:{TEXT_MUTED};'>{long_help}</span>"
    widget.setToolTip(tip)
    widget.setProperty("helpText", short + ((" — " + long_help) if long_help else ""))
    return widget

def section_card(title: str, collapsible: bool = True) -> tuple:
    frame = QFrame(); frame.setObjectName("sectionCard")
    outer = QVBoxLayout(frame); outer.setContentsMargins(0, 0, 0, 0); outer.setSpacing(0)
    header = QFrame(); header.setObjectName("sectionHeader")
    hl = QHBoxLayout(header); hl.setContentsMargins(8, 4, 8, 4)
    lbl = QLabel(title); lbl.setObjectName("sectionTitle"); hl.addWidget(lbl); hl.addStretch()
    chev = QLabel("▾"); chev.setStyleSheet(f"color:{TEXT_MUTED}; font-size:11px; background:transparent; border:none;")
    if collapsible: hl.addWidget(chev)
    outer.addWidget(header)
    body = QWidget(); body_lay = QVBoxLayout(body)
    body_lay.setContentsMargins(8, 6, 8, 8); body_lay.setSpacing(6)
    outer.addWidget(body)
    if collapsible:
        state = {'open': True}
        header.setCursor(Qt.CursorShape.PointingHandCursor)
        header.setToolTip("Click to collapse / expand")
        def toggle(_e=None):
            state['open'] = not state['open']
            body.setVisible(state['open']); chev.setText("▾" if state['open'] else "▸")
        header.mousePressEvent = toggle
    return frame, body_lay

class KPICard(QFrame):
    def __init__(self, icon, title, value="—", unit="", hint=""):
        super().__init__()
        self.setObjectName("kpi"); self.setMinimumHeight(58)
        lay = QVBoxLayout(self); lay.setContentsMargins(10, 6, 10, 6); lay.setSpacing(0)
        head = QHBoxLayout(); head.setSpacing(4)
        ico = QLabel(icon); ico.setObjectName("kpiIcon")
        lbl = QLabel(title.upper()); lbl.setObjectName("kpiLabel")
        head.addWidget(ico); head.addWidget(lbl); head.addStretch()
        self.lbl_value = QLabel(value); self.lbl_value.setObjectName("kpiValue")
        self.lbl_unit  = QLabel(unit); self.lbl_unit.setObjectName("kpiUnit")
        lay.addLayout(head); lay.addWidget(self.lbl_value); lay.addWidget(self.lbl_unit)
        if hint: attach_help(self, title, hint)
    def set(self, value, unit="", color=None):
        self.lbl_value.setText(str(value)); self.lbl_unit.setText(unit)
        if color: self.lbl_value.setStyleSheet(f"color: {color}; background: transparent;")

# =============================================================================
#                     M A T P L O T   V I E W
# =============================================================================
def _dist_to_segment(px, py, x1, y1, x2, y2):
    dx = x2 - x1; dy = y2 - y1
    if dx == 0 and dy == 0: return ((px - x1)**2 + (py - y1)**2) ** 0.5
    t = ((px - x1) * dx + (py - y1) * dy) / (dx*dx + dy*dy)
    t = max(0.0, min(1.0, t))
    cx = x1 + t * dx; cy = y1 + t * dy
    return ((px - cx)**2 + (py - cy)**2) ** 0.5

# =============================================================================
#              A U T O C A D - S T Y L E   N A V I G A T I O N
# =============================================================================
_FACE_DEFS = {'TOP': (2, 1), 'BOTTOM': (2, -1), 'FRONT': (1, -1), 'BACK': (1, 1), 'RIGHT': (0, 1), 'LEFT': (0, -1)}
_ZONE_RANGES = [(-1.0, -0.55), (-0.55, 0.55), (0.55, 1.0)]
def _event_pos(e):
    try: return QPointF(e.position())
    except AttributeError: return QPointF(e.pos())
_FACE_TEXT = {'FRONT': ((1, 0, 0), (0, 0, 1)),  'BACK': ((-1, 0, 0), (0, 0, 1)),
              'RIGHT': ((0, 1, 0), (0, 0, 1)),  'LEFT': ((0, -1, 0), (0, 0, 1)),
              'TOP':   ((1, 0, 0), (0, 1, 0)),  'BOTTOM': ((1, 0, 0), (0, -1, 0))}

class ViewCubeWidget(QWidget):
    W, H = 150, 178
    CX, CY = 75, 84
    R_OUT, R_IN, HALF = 66.0, 52.0, 24.0

    def __init__(self, canvas):
        super().__init__(canvas)
        self.canvas = canvas
        self.setFixedSize(self.W, self.H)
        self.setMouseTracking(True)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self._hover = None
        self._press = None

    def _angles(self): return float(self.canvas.ax.elev), float(self.canvas.ax.azim)
    def _basis(self):
        el, az = (np.radians(v) for v in self._angles())
        ro = np.radians(float(getattr(self.canvas, 'roll', 0.0)))
        r0 = np.array([-np.sin(az), np.cos(az), 0.0])
        u0 = np.array([-np.sin(el) * np.cos(az), -np.sin(el) * np.sin(az), np.cos(el)])
        return np.array([np.cos(ro) * r0 + np.sin(ro) * u0, -np.sin(ro) * r0 + np.cos(ro) * u0])
    def _eye(self):
        el, az = (np.radians(v) for v in self._angles())
        return np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])
    def _poly(self, name, Mn, ui=None, vi=None):
        a, s_ = _FACE_DEFS[name]; b, c = [i for i in range(3) if i != a]
        (u0, u1) = (-1.0, 1.0) if ui is None else _ZONE_RANGES[ui]
        (v0, v1) = (-1.0, 1.0) if vi is None else _ZONE_RANGES[vi]
        pts = []
        for (u, w) in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)):
            v = np.zeros(3); v[a] = s_; v[b] = u; v[c] = w
            q = Mn @ v * self.HALF
            pts.append(QPointF(self.CX + q[0], self.CY - q[1]))
        return QPolygonF(pts)
    def _visible(self, e):
        out = []
        for name, (a, s_) in _FACE_DEFS.items():
            n = np.zeros(3); n[a] = s_
            d = float(n @ e)
            if d > 1e-3: out.append((d, name))
        out.sort()
        return out
    def _roll_angle(self):
        el, az = (np.radians(v) for v in self._angles())
        r0 = np.array([-np.sin(az), np.cos(az), 0.0])
        u0 = np.array([-np.sin(el) * np.cos(az), -np.sin(el) * np.sin(az), np.cos(el)])
        M = self._basis()
        return float(np.arctan2(M[0] @ u0, M[0] @ r0))
    def _compass_pos(self):
        el, az = self._angles()
        f = np.arctan2(-np.sin(np.radians(az)), -np.cos(np.radians(az))) + self._roll_angle()
        r = (self.R_OUT + self.R_IN) / 2.0
        out = {}
        for L, alpha in (('N', 90.0), ('E', 0.0), ('S', -90.0), ('W', 180.0)):
            beta = np.radians(alpha) - f
            out[L] = (self.CX - r * np.sin(beta), self.CY - r * np.cos(beta))
        return out
    def _arrow_centers(self):
        d = 40.0
        return {'left': (self.CX - d, self.CY), 'right': (self.CX + d, self.CY), 'up': (self.CX, self.CY - d), 'down': (self.CX, self.CY + d)}
    def _hit(self, pos):
        x, y = pos.x(), pos.y()
        def near(cx, cy, r): return (x - cx) ** 2 + (y - cy) ** 2 <= r * r
        if near(16, 18, 11): return ('home',)
        if near(134, 18, 12): return ('roll',)
        if QRectF(124, 126, 22, 16).contains(pos): return ('menu',)
        if QRectF(self.CX - 27, 154, 54, 18).contains(pos): return ('wcs',)
        for k, (ax_, ay_) in self._arrow_centers().items():
            if near(ax_, ay_, 9): return ('arrow', k)
        Mn = self._basis(); e = self._eye()
        for _d, name in reversed(self._visible(e)):
            for ui in range(3):
                for vi in range(3):
                    if self._poly(name, Mn, ui, vi).containsPoint(pos, Qt.FillRule.OddEvenFill):
                        return ('zone', name, ui, vi)
        for L, (lx, ly) in self._compass_pos().items():
            if near(lx, ly, 12): return ('compass', L)
        if self.R_IN - 3 <= ((x - self.CX) ** 2 + (y - self.CY) ** 2) ** 0.5 <= self.R_OUT + 3: return ('ring',)
        return None
    def _draw_face_label(self, p, name, Mn, font):
        a, s_ = _FACE_DEFS[name]; n = np.zeros(3); n[a] = s_
        rt, up = (np.array(v, float) for v in _FACE_TEXT[name])
        c = Mn @ n * self.HALF; R = Mn @ rt; U = Mn @ up
        tw = QFontMetricsF(font).horizontalAdvance(name)
        k = min(1.0, 1.7 * self.HALF / max(tw, 1.0))
        p.save()
        p.setTransform(QTransform(R[0] * k, -R[1] * k, -U[0] * k, U[1] * k, self.CX + c[0], self.CY - c[1]))
        p.setFont(font); p.setPen(QColor(46, 52, 64))
        p.drawText(QRectF(-tw, -12.0, 2 * tw, 24.0), Qt.AlignmentFlag.AlignCenter, name)
        p.restore()
    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setOpacity(1.0 if (self.underMouse() or self._press is not None) else 0.82)
        Mn = self._basis(); e = self._eye()
        hov = self._hover or ()
        ring = QPainterPath()
        ring.addEllipse(QPointF(self.CX, self.CY), self.R_OUT, self.R_OUT)
        ring.addEllipse(QPointF(self.CX, self.CY), self.R_IN, self.R_IN)
        ring.setFillRule(Qt.FillRule.OddEvenFill)
        p.setPen(QPen(Qt.PenStyle.NoPen)); p.setBrush(QBrush(QColor(128, 136, 150, 150)))
        p.drawPath(ring)
        f = QFont("Segoe UI", 1); f.setBold(True); f.setPixelSize(15); p.setFont(f)
        for L, (lx, ly) in self._compass_pos().items():
            p.setPen(QColor(255, 255, 255) if hov[:2] == ('compass', L) else QColor(236, 240, 246))
            p.drawText(QRectF(lx - 11, ly - 11, 22, 22), Qt.AlignmentFlag.AlignCenter, L)
        for k, (ax_, ay_) in self._arrow_centers().items():
            dx, dy = {'left': (-1, 0), 'right': (1, 0), 'up': (0, -1), 'down': (0, 1)}[k]
            px, py = -dy, dx
            tri = QPolygonF([QPointF(ax_ + dx * 6, ay_ + dy * 6), QPointF(ax_ - dx * 5 + px * 6, ay_ - dy * 5 + py * 6), QPointF(ax_ - dx * 5 - px * 6, ay_ - dy * 5 - py * 6)])
            p.setPen(QPen(Qt.PenStyle.NoPen))
            p.setBrush(QBrush(QColor(255, 255, 255) if hov[:2] == ('arrow', k) else QColor(226, 230, 238)))
            p.drawPolygon(tri)
        f2 = QFont("Segoe UI", 1); f2.setBold(True); f2.setPixelSize(10); p.setFont(f2)
        for d, name in self._visible(e):
            poly = self._poly(name, Mn)
            sh = 0.78 + 0.22 * d
            p.setPen(QPen(QColor(104, 112, 128), 1.0))
            p.setBrush(QBrush(QColor(int(206 * sh), int(211 * sh), int(220 * sh))))
            p.drawPolygon(poly)
            if hov[:2] == ('zone', name):
                p.setPen(QPen(Qt.PenStyle.NoPen)); p.setBrush(QBrush(QColor(110, 186, 245, 235)))
                p.drawPolygon(self._poly(name, Mn, hov[2], hov[3]))
            if d > 0.2: self._draw_face_label(p, name, Mn, f2)
        col = QColor(255, 255, 255) if hov[:1] == ('home',) else QColor(196, 204, 216)
        p.setPen(QPen(col, 1.2)); p.setBrush(QBrush(col))
        p.drawPolygon(QPolygonF([QPointF(16, 9), QPointF(25, 17), QPointF(21, 17), QPointF(21, 25), QPointF(11, 25), QPointF(11, 17), QPointF(7, 17)]))
        col = QColor(255, 255, 255) if hov[:1] == ('roll',) else QColor(196, 204, 216)
        pen = QPen(col, 2.4); pen.setCapStyle(Qt.PenCapStyle.RoundCap); p.setPen(pen)
        p.setBrush(QBrush(Qt.BrushStyle.NoBrush)); p.drawArc(QRectF(124, 9, 20, 20), 40 * 16, 240 * 16)
        th = np.radians(280.0); ex = 134 + 10 * np.cos(th); ey = 19 - 10 * np.sin(th)
        p.setPen(QPen(Qt.PenStyle.NoPen)); p.setBrush(QBrush(col))
        p.drawPolygon(QPolygonF([QPointF(ex - 5, ey - 4), QPointF(ex + 5, ey - 4), QPointF(ex, ey + 4)]))
        col = QColor(255, 255, 255) if hov[:1] == ('menu',) else QColor(196, 204, 216)
        pen = QPen(col, 2.2); pen.setCapStyle(Qt.PenCapStyle.RoundCap); p.setPen(pen)
        p.drawLine(QPointF(131, 131), QPointF(136, 137)); p.drawLine(QPointF(136, 137), QPointF(141, 131))
        r = QRectF(self.CX - 27, 154, 54, 18)
        p.setPen(QPen(QColor(150, 160, 178), 1)); p.setBrush(QBrush(QColor(92, 102, 120, 235) if hov[:1] == ('wcs',) else QColor(64, 72, 88, 225)))
        p.drawRoundedRect(r, 5, 5)
        p.setPen(QColor(240, 244, 250)); p.drawText(QRectF(r.x(), r.y(), 40, r.height()), Qt.AlignmentFlag.AlignCenter, "WCS")
        p.setPen(QPen(Qt.PenStyle.NoPen)); p.setBrush(QBrush(QColor(240, 244, 250)))
        p.drawPolygon(QPolygonF([QPointF(r.right() - 14, r.y() + 7), QPointF(r.right() - 6, r.y() + 7), QPointF(r.right() - 10, r.y() + 12)]))
        p.end()
    def _ring_angle(self, pos): return float(np.degrees(np.arctan2(pos.x() - self.CX, -(pos.y() - self.CY))))
    @staticmethod
    def _tip_for(h):
        if not h: return ""
        k = h[0]
        if k == 'zone': return h[1].title() + (" view" if (h[2], h[3]) == (1, 1) else " (edge / corner)") + "  —  drag to orbit"
        if k == 'compass': return f"Look toward {h[1]}  —  drag to spin the view"
        if k == 'ring': return "Drag to spin the view about the vertical axis"
        if k == 'arrow': return "Rotate view 90°"
        if k == 'home': return "Home view  (right-click the menu to change it)"
        if k == 'roll': return "Roll view 90°  (Shift = other way)"
        if k == 'menu': return "ViewCube menu"
        if k == 'wcs': return "World Coordinate System"
        return ""
    def mouseMoveEvent(self, e):
        pos = _event_pos(e); st = self._press
        if st is not None and (e.buttons() & Qt.MouseButton.LeftButton):
            h0 = st['hit']
            if (not st['dragging'] and h0 and h0[0] in ('zone', 'ring', 'compass') and abs(pos.x() - st['pos'].x()) + abs(pos.y() - st['pos'].y()) > 5):
                st['dragging'] = True; self._hover = None; self.setToolTip(""); self.setCursor(Qt.CursorShape.ClosedHandCursor)
            if st['dragging']:
                if h0[0] in ('ring', 'compass'):
                    a = self._ring_angle(pos)
                    self.canvas.rotate_azimuth((a - st['ang'] + 180.0) % 360.0 - 180.0)
                    st['ang'] = a
                else:
                    self.canvas.orbit_pixels((pos.x() - st['last'].x()) * 2.2, -(pos.y() - st['last'].y()) * 2.2)
                st['last'] = pos; return
        h = self._hit(pos)
        if h != self._hover:
            self._hover = h
            self.setCursor(Qt.CursorShape.PointingHandCursor if h else Qt.CursorShape.ArrowCursor)
            self.setToolTip(self._tip_for(h)); self.update()
    def enterEvent(self, e): self.update()
    def leaveEvent(self, e): self._hover = None; self.update()
    def mousePressEvent(self, e):
        if e.button() != Qt.MouseButton.LeftButton: return
        pos = _event_pos(e)
        self._press = {'hit': self._hit(pos), 'pos': pos, 'last': pos, 'dragging': False, 'ang': self._ring_angle(pos)}
    def mouseReleaseEvent(self, e):
        if e.button() != Qt.MouseButton.LeftButton: return
        st, self._press = self._press, None
        if st is None: return
        if st['dragging']: self._hover = self._hit(_event_pos(e)); self.update(); return
        if st['hit']: self._click(st['hit'])
        self.update()
    def _click(self, hit):
        c = self.canvas; kind = hit[0]
        if kind == 'zone':
            _, name, ui, vi = hit
            a, s_ = _FACE_DEFS[name]; b, cc = [i for i in range(3) if i != a]
            d = np.zeros(3); d[a] = s_
            if ui != 1: d[b] = -1.0 if ui == 0 else 1.0
            if vi != 1: d[cc] = -1.0 if vi == 0 else 1.0
            c.look_from(d)
        elif kind == 'compass': c.look_toward(hit[1])
        elif kind == 'arrow': c.step_view(hit[1])
        elif kind == 'home': c.go_home()
        elif kind == 'roll':
            shift = bool(QApplication.keyboardModifiers() & Qt.KeyboardModifier.ShiftModifier)
            c.roll_by(-90 if shift else 90)
        elif kind == 'menu':
            m = QMenu(self)
            m.addAction("Go Home", c.go_home); m.addAction("Set Current View as Home", c.set_home_here); m.addSeparator()
            for label, el, az in (("Top", 90, -90), ("Bottom", -90, -90), ("Front", 0, -90), ("Back", 0, 90), ("Left", 0, 180), ("Right", 0, 0), ("Isometric", 25, -45)):
                m.addAction(label, lambda el=el, az=az: c.set_camera(el, az))
            m.addSeparator(); m.addAction("Zoom Extents", c.zoom_extents); m.addSeparator()
            ao = m.addAction("Orthographic"); ao.setCheckable(True); ao.setChecked(c.projection == 'ortho'); ao.triggered.connect(lambda _=False: c.set_projection('ortho'))
            ap = m.addAction("Perspective"); ap.setCheckable(True); ap.setChecked(c.projection == 'persp'); ap.triggered.connect(lambda _=False: c.set_projection('persp'))
            m.addSeparator()
            a = m.addAction("Animated View Transitions"); a.setCheckable(True); a.setChecked(c.animate); a.toggled.connect(lambda on: setattr(c, 'animate', bool(on)))
            m.exec(self.mapToGlobal(QPoint(int(self.W - 20), int(144))))
        elif kind == 'wcs':
            m = QMenu(self); act = m.addAction("WCS (World)"); act.setCheckable(True); act.setChecked(True)
            m.exec(self.mapToGlobal(QPoint(int(self.CX - 27), 174)))

class NavButton(QToolButton):
    def __init__(self, kind, tip, checkable=False):
        super().__init__()
        self.kind = kind; self.setCheckable(checkable); self.setToolTip(tip); self.setFixedSize(36, 36); self.setCursor(Qt.CursorShape.PointingHandCursor)
    @staticmethod
    def _head(p, x, y, dx, dy, size=4.5):
        px, py = -dy, dx
        p.drawLine(QPointF(x, y), QPointF(x - dx * size + px * size, y - dy * size + py * size))
        p.drawLine(QPointF(x, y), QPointF(x - dx * size - px * size, y - dy * size - py * size))
    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        on = self.isChecked(); hov = self.underMouse()
        bg = QColor(59, 130, 196, 240) if on else (QColor(76, 90, 112, 240) if hov else QColor(36, 44, 58, 220))
        p.setPen(QPen(QColor(96, 110, 134), 1)); p.setBrush(QBrush(bg))
        p.drawRoundedRect(QRectF(1, 1, 34, 34), 5, 5)
        col = QColor(255, 255, 255) if on else QColor(224, 231, 243)
        pen = QPen(col, 1.8); pen.setCapStyle(Qt.PenCapStyle.RoundCap); pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        p.setPen(pen); p.setBrush(QBrush(Qt.BrushStyle.NoBrush))
        k = self.kind
        if k == 'select': p.setBrush(QBrush(col)); p.drawPolygon(QPolygonF([QPointF(12, 8), QPointF(12, 26), QPointF(16.5, 21.5), QPointF(20, 28.5), QPointF(23, 27), QPointF(19.5, 20.5), QPointF(26, 20.5)]))
        elif k == 'pan': p.drawLine(QPointF(18, 7), QPointF(18, 29)); p.drawLine(QPointF(7, 18), QPointF(29, 18)); [self._head(p, x, y, dx, dy) for (x, y, dx, dy) in ((18, 7, 0, -1), (18, 29, 0, 1), (7, 18, -1, 0), (29, 18, 1, 0))]
        elif k == 'orbit': p.drawEllipse(QRectF(9, 9, 18, 18)); p.drawEllipse(QRectF(6, 14.5, 24, 7))
        elif k == 'zoom': p.drawEllipse(QRectF(8, 8, 15, 15)); p.drawLine(QPointF(21, 21), QPointF(28, 28)); p.drawLine(QPointF(15.5, 12.5), QPointF(15.5, 18.5)); p.drawLine(QPointF(12.5, 15.5), QPointF(18.5, 15.5))
        elif k == 'extents': [((p.drawLine(QPointF(x, y), QPointF(x + 7 * sx, y)), p.drawLine(QPointF(x, y), QPointF(x, y + 7 * sy)))) for (x, y, sx, sy) in ((8, 8, 1, 1), (28, 8, -1, 1), (8, 28, 1, -1), (28, 28, -1, -1))]; p.drawRect(QRectF(14, 14, 8, 8))
        p.end()

class NavBarWidget(QFrame):
    N, SZ, GAP = 5, 36, 4
    def __init__(self, canvas):
        super().__init__(canvas)
        self.canvas = canvas; self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True); self.setStyleSheet("background: transparent; border: none;")
        self.group = QButtonGroup(self); self.group.setExclusive(True); self.buttons = {}; self._order = []
        for tool, tip in (('select', "Select  (Esc)"), ('pan', "Pan  —  or hold the middle mouse button and drag"), ('zoom', "Zoom  —  drag up / down, or use the mouse wheel"), ('orbit', "Orbit  —  or hold Shift + middle mouse button and drag")):
            b = NavButton(tool, tip, True); b.setParent(self); self.group.addButton(b); self.buttons[tool] = b; self._order.append(b)
            b.clicked.connect(lambda _=False, t=tool: canvas.set_tool(t))
        ext = NavButton('extents', "Zoom Extents  —  or double-click the middle mouse button", False)
        ext.setParent(self); ext.clicked.connect(lambda _=False: canvas.zoom_extents()); self.buttons['extents'] = ext; self._order.append(ext)
        self.buttons['select'].setChecked(True); self.arrange(False)
    def arrange(self, horizontal):
        step = self.SZ + self.GAP
        for i, b in enumerate(self._order):
            b.move(i * step, 0) if horizontal else b.move(0, i * step); b.show()
        length = self.N * self.SZ + (self.N - 1) * self.GAP
        self.setFixedSize(*((length, self.SZ) if horizontal else (self.SZ, length)))
    def sync(self, tool):
        if tool in self.buttons: self.buttons[tool].setChecked(True)

class ToolIconButton(QToolButton):
    def __init__(self, kind, checkable=False):
        super().__init__(); self.kind = kind; self.setCheckable(checkable); self.setFixedSize(34, 30)
        self.setCursor(Qt.CursorShape.PointingHandCursor); self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        on, hov = self.isChecked(), self.underMouse()
        if on: bg, bd, col = QColor(ACCENT), QColor(ACCENT), QColor("#FFFFFF")
        elif hov: bg, bd, col = QColor(ACCENT_SOFT), QColor(ACCENT), QColor(ACCENT)
        else: bg, bd, col = QColor(0, 0, 0, 0), QColor(0, 0, 0, 0), QColor(TEXT)
        if not self.isEnabled(): col = QColor(TEXT_MUTED); col.setAlpha(110)
        p.setPen(QPen(bd, 1)); p.setBrush(QBrush(bg)); p.drawRoundedRect(QRectF(1, 1, self.width() - 2, self.height() - 2), 5, 5)
        p.translate(self.width() / 2.0, self.height() / 2.0)
        pen = QPen(col, 1.6); pen.setCapStyle(Qt.PenCapStyle.RoundCap); pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        p.setPen(pen); p.setBrush(QBrush(Qt.BrushStyle.NoBrush)); self._icon(p, col); p.end()
    def _icon(self, p, col):
        k = self.kind
        def line(a, b, c, d): p.drawLine(QPointF(a, b), QPointF(c, d))
        def head(x, y, dx, dy, s=3.4):
            px, py = -dy, dx
            line(x, y, x - dx * s + px * s, y - dy * s + py * s); line(x, y, x - dx * s - px * s, y - dy * s - py * s)
        def dot(x, y, r=1.9): p.save(); p.setBrush(QBrush(col)); p.drawEllipse(QPointF(x, y), r, r); p.restore()
        if k == 'fit':
            for (x, y, sx, sy) in ((-9, -9, 1, 1), (9, -9, -1, 1), (-9, 9, 1, -1), (9, 9, -1, -1)):
                line(x, y, x + 5 * sx, y); line(x, y, x, y + 5 * sy)
            p.drawRect(QRectF(-3, -3, 6, 6))
        elif k in ('zoom_in', 'zoom_out'):
            p.drawEllipse(QRectF(-9, -9, 13, 13)); line(2.1, 2.1, 9, 9); line(-5.5, -2.5, 0.5, -2.5)
            if k == 'zoom_in': line(-2.5, -5.5, -2.5, 0.5)
        elif k == 'pan':
            line(0, -9, 0, 9); line(-9, 0, 9, 0); [head(x, y, dx, dy) for (x, y, dx, dy) in ((0, -9, 0, -1), (0, 9, 0, 1), (-9, 0, -1, 0), (9, 0, 1, 0))]
        elif k == 'rotate': p.drawEllipse(QRectF(-6, -6, 12, 12)); p.drawEllipse(QRectF(-10, -3, 20, 6))
        elif k == 'home': p.setBrush(QBrush(col)); p.drawPolygon(QPolygonF([QPointF(0, -9), QPointF(9, 0), QPointF(5, 0), QPointF(5, 8), QPointF(-5, 8), QPointF(-5, 0), QPointF(-9, 0)]))
        elif k == 'persp': p.drawRect(QRectF(-9, -7, 18, 14)); p.drawRect(QRectF(-4, -3, 8, 6)); line(-9, -7, -4, -3); line(9, -7, 4, -3); line(-9, 7, -4, 3); line(9, 7, 4, 3)
        elif k == 'table': p.drawRect(QRectF(-9, -8, 18, 16)); line(-9, -3, 9, -3); line(-9, 2, 9, 2); line(-3, -8, -3, 8); line(3, -8, 3, 8)
        elif k == 'disp': q = QPen(col, 1.3); q.setStyle(Qt.PenStyle.DashLine); p.setPen(q); p.drawRect(QRectF(-9, -9, 6, 6)); p.setPen(pen_of(col)); p.drawRect(QRectF(3, 3, 6, 6)); line(-1.5, -1.5, 1.2, 1.2); head(1.5, 1.5, 0.707, 0.707, 2.6)
        elif k == 'react': p.drawPolygon(QPolygonF([QPointF(0, 1), QPointF(-6, 9), QPointF(6, 9)])); line(0, -1, 0, -9); head(0, -9, 0, -1)
        elif k == 'forces': line(-8, 3, 8, 3); dot(-8, 3); dot(8, 3); line(-8, -9, -8, 0); head(-8, 0, 0, 1); line(8, 9, 8, 6); head(8, 6, 0, -1)
        elif k == 'members': p.drawPolygon(QPolygonF([QPointF(-9, 7), QPointF(9, 7), QPointF(0, -8)])); line(0, -8, 0, 7); dot(-9, 7); dot(9, 7); dot(0, -8)
        elif k == 'render_full':
            p.drawRect(QRectF(-9, -9, 18, 18)); p.drawLine(QPointF(-9, 0), QPointF(9, 0)); p.drawLine(QPointF(0, -9), QPointF(0, 9))
            p.setBrush(QBrush(col)); p.setPen(QPen(Qt.PenStyle.NoPen)); p.drawRect(QRectF(-9, -9, 9, 9))
        elif k == 'render_steel':
            p.drawLine(QPointF(-8, -9), QPointF(8, -9)); p.drawLine(QPointF(-8, 9), QPointF(8, 9))
            p.drawLine(QPointF(-1.5, -9), QPointF(-1.5, 9)); p.drawLine(QPointF(1.5, -9), QPointF(1.5, 9))
        elif k == 'st_deck':
            p.drawLine(QPointF(-9, -4), QPointF(9, -4)); p.drawLine(QPointF(-9, 4), QPointF(9, 4))
            for x0 in (-9, -3, 3): p.drawLine(QPointF(x0, 4), QPointF(x0 + 3, -4)); p.drawLine(QPointF(x0 + 3, -4), QPointF(x0 + 6, 4))
        elif k == 'st_pier':
            p.drawLine(QPointF(-3, -9), QPointF(-1, 0)); p.drawLine(QPointF(3, -9), QPointF(1, 0))
            p.drawLine(QPointF(-1, 0), QPointF(-5, 9)); p.drawLine(QPointF(1, 0), QPointF(5, 9)); p.drawLine(QPointF(-8, 9), QPointF(8, 9))
        elif k == 'st_cable':
            for x1 in (-9, -5, 5, 9): p.drawLine(QPointF(0, -9), QPointF(x1, 6))
            p.drawLine(QPointF(0, -9), QPointF(0, 9)); p.drawLine(QPointF(-9, 7), QPointF(9, 7))
        elif k == 'st_pylon':
            p.drawLine(QPointF(-7, 9), QPointF(0, -9)); p.drawLine(QPointF(7, 9), QPointF(0, -9))
            p.drawLine(QPointF(-4, 1), QPointF(4, 1)); p.drawLine(QPointF(-5.5, 5), QPointF(5.5, 5))
        elif k == 'render_concrete':
            p.drawRect(QRectF(-9, -9, 18, 18))
            for i in range(-9, 9, 4): p.drawLine(QPointF(-9, i), QPointF(i + 9, -9)); p.drawLine(QPointF(i, 9), QPointF(9, -i))
        elif k == 'export': line(-8, 2, -8, 8); line(-8, 8, 8, 8); line(8, 8, 8, 2); line(0, -9, 0, 3); head(0, 3, 0, 1)

def pen_of(col, w=1.6):
    pen = QPen(col, w); pen.setCapStyle(Qt.PenCapStyle.RoundCap); pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin); return pen

class NumItem(QTableWidgetItem):
    @staticmethod
    def _key(t):
        try: return (0, float(t), "")
        except ValueError: return (1, 0.0, t.lower())
    def __lt__(self, other):
        try: return self._key(self.text()) < self._key(other.text())
        except Exception: return super().__lt__(other)

class ResultTable(QTableWidget):
    def __init__(self):
        super().__init__(); self._sort = (-1, Qt.SortOrder.AscendingOrder)
        h = self.horizontalHeader(); h.setSectionsClickable(True); h.sectionClicked.connect(self._header_clicked)
    def reset_sort(self):
        self._sort = (-1, Qt.SortOrder.AscendingOrder); self.horizontalHeader().setSortIndicatorShown(False)
    def _header_clicked(self, col):
        c0, o0 = self._sort
        order = (Qt.SortOrder.DescendingOrder if (c0 == col and o0 == Qt.SortOrder.AscendingOrder) else Qt.SortOrder.AscendingOrder)
        self._sort = (col, order); h = self.horizontalHeader(); h.setSortIndicatorShown(True); h.setSortIndicator(col, order); self.sortItems(col, order)
    def text_block(self, selection_only=True):
        rng = self.selectedRanges() if selection_only else []
        if rng:
            rows = sorted({r for g in rng for r in range(g.topRow(), g.bottomRow() + 1)})
            cols = sorted({c for g in rng for c in range(g.leftColumn(), g.rightColumn() + 1)})
            lines = []
        else:
            rows = list(range(self.rowCount())); cols = list(range(self.columnCount()))
            lines = ["\t".join((self.horizontalHeaderItem(c).text() if self.horizontalHeaderItem(c) else "") for c in cols)]
        for r in rows:
            if self.isRowHidden(r): continue
            lines.append("\t".join((self.item(r, c).text() if self.item(r, c) else "") for c in cols))
        return "\n".join(lines)
    def copy_to_clipboard(self, selection_only=True): QApplication.clipboard().setText(self.text_block(selection_only))
    def keyPressEvent(self, e):
        if (e.modifiers() & Qt.KeyboardModifier.ControlModifier) and e.key() == Qt.Key.Key_C: self.copy_to_clipboard(True); return
        super().keyPressEvent(e)

class SpectatorHUD(QWidget):
    """Transparent overlay: crosshair, aimed-member name and short hints. Never takes mouse input."""
    def __init__(self, parent):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True); self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)
        self._cross = False; self._aim = ''; self._msg = ''; self._msg_until = 0.0
        self._hint = "WASD move  \u00B7  Space up  \u00B7  Ctrl down  \u00B7  Shift fast  \u00B7  wheel speed  \u00B7  F10 cursor (use sensitivity slider)  \u00B7  [ ] sensitivity  \u00B7  F11 exit"
    def set_cross(self, on): self._cross = bool(on); self.update()
    def set_aim(self, t):
        if t != self._aim: self._aim = t; self.update()
    def set_text(self, t, secs):
        self._msg = t; self._msg_until = time.perf_counter() + secs; self.update(); QTimer.singleShot(int(secs * 1000) + 50, self.update)
    def paintEvent(self, ev):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        cx, cy = self.width() / 2.0, self.height() / 2.0
        if False:
            for col, w in ((QColor(0, 0, 0, 170), 4.0), (QColor(255, 255, 255, 235), 2.0)):
                p.setPen(QPen(col, w))
                for a, b, c, d in ((cx - 12, cy, cx - 4, cy), (cx + 4, cy, cx + 12, cy), (cx, cy - 12, cx, cy - 4), (cx, cy + 4, cx, cy + 12)): p.drawLine(QPointF(a, b), QPointF(c, d))
            if self._aim:
                f = QFont(); f.setPointSize(10); f.setBold(True); p.setFont(f)
                r = QRectF(cx - 150, cy + 22, 300, 22); p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor(20, 20, 20, 190)); p.drawRoundedRect(r, 4, 4)
                p.setPen(QColor(255, 255, 255)); p.drawText(r, Qt.AlignmentFlag.AlignCenter, self._aim)
        f = QFont(); f.setPointSize(9); p.setFont(f)
        tw = p.fontMetrics().horizontalAdvance(self._hint) + 24; r = QRectF((self.width() - tw) / 2.0, self.height() - 28, tw, 22); p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor(20, 20, 20, 190)); p.drawRoundedRect(r, 5, 5); p.setPen(QColor(255, 255, 255, 230)); p.drawText(r, Qt.AlignmentFlag.AlignCenter, self._hint)
        if self._msg and time.perf_counter() < self._msg_until:
            f = QFont(); f.setPointSize(11); f.setBold(True); p.setFont(f)
            r = QRectF(cx - 160, 20, 320, 26); p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor(20, 20, 20, 190)); p.drawRoundedRect(r, 5, 5)
            p.setPen(QColor(255, 255, 255)); p.drawText(r, Qt.AlignmentFlag.AlignCenter, self._msg)
        p.end()

class QuakeHUD(QWidget):
    """Transparent overlay while an earthquake plays: ground-acceleration record with a moving cursor, clock, peaks and colour key."""
    W, H = 404, 184
    TRACE = {0: ('#FFB347', 'X along'), 2: ('#5BD6FF', 'Z across'), 1: ('#7DFF9B', 'Y vertical')}
    def __init__(self, parent):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True); self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)
        self.resize(self.W, self.H); self._run = None; self._k = 0; self._now = 0.0; self._scale = 1.0; self._playing = False
        self._traces = {}; self._fac = 1.0; self._lu = 'm'
    def set_run(self, run, scale, fac=1.0, lu='m'):
        self._run = run; self._scale = scale; self._k = 0; self._now = 0.0; self._playing = True; self._fac = fac; self._lu = lu
        step = max(1, run.n // 380); amax = float(np.abs(run.acc).max()) or 1.0
        self._traces = {a: run.acc[a][::step] / amax for a in run.dirs}; self.update()
    def set_scale(self, s): self._scale = s; self.update()
    def set_frame(self, k, now, playing): self._k = k; self._now = now; self._playing = playing; self.update()
    def paintEvent(self, ev):
        r = self._run
        if r is None: return
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W, H = float(self.width()), float(self.height()); t_now = self._k * r.dt
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor(16, 20, 30, 218)); p.drawRoundedRect(QRectF(0.5, 0.5, W - 1, H - 1), 8, 8)
        f = QFont("Segoe UI", 9); f.setBold(True); p.setFont(f)
        on = self._playing and int(t_now * 3.0) % 2 == 0
        pill = QRectF(10, 9, 116, 20); p.setBrush(QColor(198, 40, 40, 235 if on else 150)); p.drawRoundedRect(pill, 10, 10)
        p.setPen(QColor(255, 255, 255)); p.drawText(pill, Qt.AlignmentFlag.AlignCenter, "●  EARTHQUAKE" if on else "○  EARTHQUAKE")
        f = QFont("Consolas", 9); p.setFont(f); p.setPen(QColor(235, 238, 245))
        p.drawText(QRectF(132, 9, W - 142, 20), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, f"M {r.magnitude:.1f}  ·  PGA {r.pga:.2f} g")
        p.setPen(QColor(200, 206, 218)); p.drawText(QRectF(12, 34, W - 24, 16), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, f"t = {t_now:5.1f} / {r.duration:.0f} s")
        p.drawText(QRectF(12, 34, W - 24, 16), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, f"now {self._now * self._fac:.2f}  ·  peak {r.peak * self._fac:.2f} {self._lu}")
        box = QRectF(12, 56, W - 24, 64); p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor(255, 255, 255, 16)); p.drawRoundedRect(box, 4, 4)
        mid = box.center().y(); p.setPen(QPen(QColor(255, 255, 255, 50), 1.0)); p.drawLine(QPointF(box.left(), mid), QPointF(box.right(), mid))
        for a, tr in self._traces.items():
            col = QColor(self.TRACE[a][0]); p.setPen(QPen(col, 1.1)); xs = np.linspace(box.left() + 2, box.right() - 2, len(tr))
            p.drawPolyline(QPolygonF([QPointF(float(x), float(mid - y * (box.height() / 2 - 4))) for x, y in zip(xs, tr)]))
        cx = box.left() + 2 + (box.width() - 4) * (self._k / max(r.n - 1, 1)); p.setPen(QPen(QColor(255, 255, 255, 230), 1.4)); p.drawLine(QPointF(cx, box.top() + 1), QPointF(cx, box.bottom() - 1))
        f = QFont("Segoe UI", 8); p.setFont(f); x = box.left() + 6
        for a in r.dirs:
            p.setPen(QColor(self.TRACE[a][0])); p.drawText(QPointF(x, box.top() + 11), self.TRACE[a][1]); x += p.fontMetrics().horizontalAdvance(self.TRACE[a][1]) + 12
        p.setPen(QColor(150, 158, 175)); p.drawText(QRectF(12, 120, W - 24, 14), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, "ground acceleration")
        p.drawText(QRectF(12, 120, W - 24, 14), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, f"±{r.peak_acc:.2f} g")
        p.setPen(QColor(200, 206, 218)); p.drawText(QRectF(12, 138, 150, 14), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, "Motion of the structure")
        sw = (W - 24 - 150) / len(QUAKE_COLORS)
        for i, c in enumerate(QUAKE_COLORS): p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor(c)); p.drawRect(QRectF(12 + 150 + i * sw, 140, sw + 0.5, 10))
        p.setPen(QColor(150, 158, 175)); f = QFont("Segoe UI", 7); p.setFont(f)
        p.drawText(QRectF(12 + 150, 151, 60, 12), Qt.AlignmentFlag.AlignLeft, "calm"); p.drawText(QRectF(W - 12 - 60, 151, 60, 12), Qt.AlignmentFlag.AlignRight, "most")
        f = QFont("Segoe UI", 8); p.setFont(f)
        p.drawText(QRectF(12, 164, W - 24, 14), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, f"Displacements exaggerated ×{self._scale:,.0f}  ·  dashed grey = undeformed bridge")
        p.end()

class SensPanel(QWidget):
    """Bottom-centre mouse-look sensitivity slider shown in spectator mode."""
    def __init__(self, parent, cb):
        super().__init__(parent)
        from PyQt6.QtWidgets import QSlider, QLabel, QHBoxLayout
        self._cb = cb
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet("SensPanel{background:rgba(20,20,20,200);border-radius:8px;} QLabel{color:white;background:transparent;font-size:12px;}")
        lay = QHBoxLayout(self); lay.setContentsMargins(12, 6, 12, 6); lay.setSpacing(10)
        lay.addWidget(QLabel("Mouse sensitivity"))
        self.sl = QSlider(Qt.Orientation.Horizontal); self.sl.setRange(2, 60); self.sl.setValue(12); self.sl.setFixedWidth(220)
        self.sl.setFocusPolicy(Qt.FocusPolicy.NoFocus); lay.addWidget(self.sl)
        self.lb = QLabel("1.00x"); self.lb.setFixedWidth(44); lay.addWidget(self.lb)
        self.sl.valueChanged.connect(self._ch); self.adjustSize()
    def _ch(self, v):
        self.lb.setText(f"{v / 12.0:.2f}x"); self._cb(v / 100.0)
    def set_value(self, v): self.sl.setValue(int(np.clip(round(v * 100), 2, 60)))

class MplCanvas(FigureCanvas):
    BASE_BOX_ZOOM = 0.92
    _quake = None; _quake_timer = None; _quake_hud = None
    def __init__(self):
        self.fig = Figure(figsize=(8, 6), dpi=100, facecolor=CANVAS_BG)
        super().__init__(self.fig)
        self.ax = self.fig.add_subplot(111, projection='3d')
        self.ax.set_axis_off(); self.ax.patch.set_alpha(0.0); self._sky = None
        self.show_grid = False; self.show_axes = True; self.show_loads = True; self.show_labels = False
        self._scene_cache = {}; self._fast_hide = []; self._fast = False; self._fast_timer = None; self._bgc = None; self._cars_art = None; self._coll_full = None; self._coll_lite = None; self._car_timer = None; self._pend = None; self._tick = None
        self.selected_member = None; self.member_pick_cb = None; self._press_xy = None; self.code_unverif = set()
        self.spectator = False; self._captured = False; self._user_free = False; self._keys = set(); self._sp_timer = None; self._sp_state = None; self._sp_speed = 30.0; self._sp_saved = None; self._sp_n = 0; self._sp_sens = 0.12; self._sens_panel = None
        self.result_view = None; self.show_deflected = False; self.show_reactions = False; self.contour = False; self.envelope = False
        self.zoom = 1.0; self.roll = 0.0; self.home = (25.0, -45.0); self.projection = 'ortho'
        self._auto_fit = True; self.animate = True; self._anim_timer = None; self.center = None; self._bounds = None
        self.tool = 'select'; self.render_mode = 'lines'; self.view_listeners = []; self._drag = None
        self._in_render = False; self._legend_artists = []
        self.bg = self.fig.add_axes((0, 0, 1, 1), zorder=-10); self.bg.set_axis_off()
        self._overlay_artists = []; self._apply_projection(); self._layout(); self._last_res = None
        self._hit_p1 = None; self._hit_p2 = None; self._hit_tips = []; self._last_hovered = None
        self._bars = []; self._n_member_hits = 0; self.selected_bar = None; self.bar_pick_cb = None; self._pcoord = {}
        self._disable_mpl_mouse()
        self.mpl_connect('draw_event', self._on_draw_cache)
        self.mpl_connect('scroll_event', self._on_scroll); self.mpl_connect('motion_notify_event', self._on_motion)
        self.mpl_connect('button_press_event', self._on_press); self.mpl_connect('button_release_event', self._on_release)
        self.mpl_connect('axes_leave_event', lambda e: self._clear_hover()); self.mpl_connect('resize_event', lambda e: self._on_resized())
        self.mpl_connect('key_press_event', lambda e: self.set_tool('select') if e.key == 'escape' else None)
        self.setFocusPolicy(Qt.FocusPolicy.ClickFocus); self._set_angles(25, -45, 0.0)
        self.cube = ViewCubeWidget(self); self.navbar = NavBarWidget(self); self.view_listeners.append(self.cube.update); self._place_overlays()

    def _disable_mpl_mouse(self):
        try: self.ax.disable_mouse_rotation()
        except Exception:
            try: self.ax.mouse_init(rotate_btn=[], pan_btn=[], zoom_btn=[])
            except Exception: pass
    def _place_overlays(self):
        if self._quake_hud is not None: self._quake_place_hud()
        w, h = self.width(), self.height(); self.cube.move(max(w - self.cube.width() - 6, 0), 6)
        top = 6 + self.cube.height() + 8; need = self.navbar.N * self.navbar.SZ + (self.navbar.N - 1) * self.navbar.GAP
        horizontal = (h - top - 6) < need; self.navbar.arrange(horizontal)
        x = (w - self.navbar.width() - 6) if horizontal else (w - self.navbar.width() - 14)
        self.navbar.move(max(x, 0), top)
        if getattr(self, 'spectator', False): self.cube.hide(); self.navbar.hide(); self._sp_place_hud(); return
        self.cube.show(); self.navbar.show(); self.cube.raise_(); self.navbar.raise_()
    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        if hasattr(self, 'cube'): self._place_overlays()
    def showEvent(self, ev):
        super().showEvent(ev)
        if hasattr(self, 'cube'): self._place_overlays()
    def _set_angles(self, elev, azim, roll=None):
        if roll is not None: self.roll = float(roll)
        elev = float(np.clip(elev, -90.0, 90.0))
        try: self.ax.view_init(elev=elev, azim=azim, roll=self.roll)
        except TypeError: self.ax.view_init(elev=elev, azim=azim)
    def _notify(self):
        for fn in self.view_listeners:
            try: fn()
            except Exception: pass
    FOCAL = 2.4
    def _apply_projection(self):
        try:
            if self.projection == 'persp': self.ax.set_proj_type('persp', focal_length=self.FOCAL)
            else: self.ax.set_proj_type('ortho')
        except Exception:
            try: self.ax.set_proj_type('ortho')
            except Exception: pass
    def set_projection(self, mode):
        mode = 'persp' if mode == 'persp' else 'ortho'
        if mode == self.projection: return
        self._anim_stop(); self.projection = mode; self._apply_projection()
        if self._auto_fit and self._bounds is not None and self.center is not None: self.zoom = self._fit_zoom(self.ax.elev, self.ax.azim, self.roll)
        self._refresh()
    def _on_resized(self):
        self._layout()
        if self._auto_fit and self._bounds is not None and self.center is not None and not self._in_render:
            self._anim_stop()
            try: self.zoom = self._fit_zoom(self.ax.elev, self.ax.azim, self.roll); self.center = self._model_centre()
            except Exception: return
            self._refresh(notify=False)
    def _layout(self):
        W, H = self.fig.get_size_inches() * self.fig.dpi
        W = max(float(W), 1.0); H = max(float(H), 1.0); side = max(W, H)
        w = side / W; h = side / H
        self.ax.set_position((0.5 - w / 2.0, 0.5 - h / 2.0, w, h))
        self.bg.set_xlim(0, W); self.bg.set_ylim(0, H)
        if not self._in_render: self._update_overlay()
    def _set_bounds(self, lo, hi):
        self._bounds = (np.asarray(lo, float), np.asarray(hi, float))
        if self.center is None: self.center = (self._bounds[0] + self._bounds[1]) / 2.0
    def _apply_view(self):
        if self._bounds is None: return
        lo, hi = self._bounds; span = float(max(hi - lo)) or 1.0
        half = (hi - lo) / 2.0 + span * 0.03; half[1] = max(half[1], 1e-3)
        c = self.center; ax = self.ax
        ax.set_xlim(c[0] - half[0], c[0] + half[0]); ax.set_ylim(c[1] - half[1], c[1] + half[1]); ax.set_zlim(c[2] - half[2], c[2] + half[2])
        asp = (2 * half[0], 2 * half[1], 2 * half[2])
        try: ax.set_box_aspect(asp, zoom=self.BASE_BOX_ZOOM * self.zoom)
        except TypeError: ax.set_box_aspect(asp)
    def _scr(self, P):
        P = np.atleast_2d(np.asarray(P, float))
        x2, y2, _ = proj3d.proj_transform(P[:, 0], P[:, 1], P[:, 2], self.ax.get_proj())
        return self.ax.transData.transform(np.column_stack([x2, y2]))
    def _screen_basis(self):
        c = np.asarray(self.center, float)
        s = self._scr(np.array([c, c + [1, 0, 0], c + [0, 1, 0], c + [0, 0, 1]]))
        return (s[1:] - s[0]).T
    def _refresh(self, notify=True):
        self._apply_view(); self._update_overlay(); self.draw_idle()
        if notify: self._notify()
    def _fit_zoom(self, elev, azim, roll=0.0):
        if self._bounds is None or self.center is None: return 1.0
        lo, hi = self._bounds
        el, az, ro = (np.radians(float(v)) for v in (elev, azim, roll))
        r0 = np.array([-np.sin(az), np.cos(az), 0.0]); u0 = np.array([-np.sin(el) * np.cos(az), -np.sin(el) * np.sin(az), np.cos(el)])
        r = np.cos(ro) * r0 + np.sin(ro) * u0; u = -np.sin(ro) * r0 + np.cos(ro) * u0
        c = (lo + hi) / 2.0
        corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) - c
        hx = max(float(np.abs(corners @ r).max()), 1e-6); hy = max(float(np.abs(corners @ u).max()), 1e-6)
        try:
            M = self._screen_basis(); s_now = float(np.sqrt((M @ M.T)[0, 0])) / max(self.zoom, 1e-9)
        except Exception: return 1.0
        W, H = self.fig.get_size_inches() * self.fig.dpi
        avail_w = max(W - 2 * 72.0, 80.0); avail_h = max(H - 2 * 40.0, 80.0)
        z = min(avail_w / (2 * hx), avail_h / (2 * hy)) / max(s_now, 1e-9)
        if self.projection == 'persp': z = self._refine_persp(elev, azim, roll, z, avail_w, avail_h)
        return float(np.clip(z, 0.12, 600.0))
    def _refine_persp(self, elev, azim, roll, z, avail_w, avail_h):
        lo, hi = self._bounds; c0 = (lo + hi) / 2.0
        corners = np.array([[x, y, zz] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for zz in (lo[2], hi[2])])
        W, H = self.fig.get_size_inches() * self.fig.dpi
        saved = (float(self.ax.elev), float(self.ax.azim), float(self.roll), float(self.zoom), np.array(self.center, float))
        try:
            for _ in range(5):
                self._set_angles(elev, azim, roll); self.zoom = z; self.center = c0; self._apply_view()
                P = self._scr(corners)
                hx = max(float(np.abs(P[:, 0] - W / 2.0).max()), 1e-6); hy = max(float(np.abs(P[:, 1] - H / 2.0).max()), 1e-6)
                f = min(avail_w / 2.0 / hx, avail_h / 2.0 / hy); z = float(np.clip(z * f, 0.12, 600.0))
                if abs(f - 1.0) < 0.01: break
        finally: self._set_angles(saved[0], saved[1], saved[2]); self.zoom = saved[3]; self.center = saved[4]; self._apply_view()
        return z
    def _model_centre(self): return (self._bounds[0] + self._bounds[1]) / 2.0 if self._bounds is not None else self.center
    def _anim_stop(self):
        t = self._anim_timer
        if t is not None: t.stop(); t.deleteLater(); self._anim_timer = None
    def _animate_to(self, el, az, ro, zoom, centre, ms=280):
        self._anim_stop(); el = float(np.clip(el, -90.0, 90.0))
        if not self.animate or self._bounds is None or self.center is None:
            self._set_angles(el, az, ro); self.zoom = zoom
            if centre is not None: self.center = np.asarray(centre, float)
            self._refresh(); return
        from time import perf_counter
        el0, az0, ro0 = float(self.ax.elev), float(self.ax.azim), float(self.roll)
        z0, c0 = float(self.zoom), np.array(self.center, float); c1 = np.array(centre if centre is not None else c0, float)
        daz = (az - az0 + 180.0) % 360.0 - 180.0; dro = (ro - ro0 + 180.0) % 360.0 - 180.0
        t0 = perf_counter(); timer = QTimer(self); self._anim_timer = timer
        def tick():
            t = min(1.0, (perf_counter() - t0) * 1000.0 / ms); k = 1.0 - (1.0 - t) ** 3
            if t >= 1.0: self._set_angles(el, az, ro); self.zoom = zoom; self.center = c1; self._anim_stop()
            else:
                self._set_angles(el0 + (el - el0) * k, az0 + daz * k, ro0 + dro * k)
                self.zoom = float(np.exp(np.log(z0) + (np.log(zoom) - np.log(z0)) * k)); self.center = c0 + (c1 - c0) * k
            self._refresh()
        timer.timeout.connect(tick); timer.start(15)
    def _is_framed(self):
        try:
            fit_now = self._fit_zoom(self.ax.elev, self.ax.azim, self.roll); mc = self._model_centre()
            return (abs(self.zoom - fit_now) <= 0.03 * fit_now and np.linalg.norm(np.asarray(self.center) - mc) < 1e-6 * (1 + np.linalg.norm(mc)))
        except Exception: return False
    def set_camera(self, elev, azim, fit=True):
        if fit is None: fit = self._is_framed()
        self._auto_fit = bool(fit)
        if fit: self._animate_to(elev, azim, 0.0, self._fit_zoom(elev, azim, 0.0), self._model_centre())
        else: self._animate_to(elev, azim, 0.0, self.zoom, self.center)
    def go_home(self): self.set_camera(*self.home)
    # ---------- spectator (free-fly) camera: WASD + mouse look, crosshair picking ----------
    _SP_KEYS = {Qt.Key.Key_W: 'w', Qt.Key.Key_A: 'a', Qt.Key.Key_S: 's', Qt.Key.Key_D: 'd', Qt.Key.Key_Space: 'up', Qt.Key.Key_Control: 'down', Qt.Key.Key_Shift: 'fast'}
    def _sp_vectors(self):
        y, p = np.radians(self._sp_state['yaw']), np.radians(self._sp_state['pitch'])
        fwd = np.array([np.cos(p) * np.cos(y), np.cos(p) * np.sin(y), np.sin(p)]); right = np.array([np.sin(y), -np.cos(y), 0.0])
        return fwd, right
    def spectator_enter(self):
        if self._bounds is None or self.spectator: return
        self._anim_stop()
        self._sp_saved = (float(self.ax.elev), float(self.ax.azim), float(self.roll), float(self.zoom), np.array(self.center, float), self.projection, self._auto_fit, self.tool)
        # start exactly where the current view is: same eye position, same look direction
        self.projection = 'persp'; self._apply_projection(); self._set_angles(self._sp_saved[0], self._sp_saved[1], 0.0); self._apply_view()
        try:
            Mx = np.asarray(self.ax.get_proj(), float)[[0, 1, 3]]; v = np.linalg.svd(Mx)[2][-1]; e0 = v[:3] / v[3]
            dist = float(np.linalg.norm(np.array(self.center, float) - e0))
        except Exception:
            e0 = np.array(self.center, float) + np.array([0.0, -600.0, 300.0]); dist = 700.0
        self._sp_state = {'pos': e0, 'yaw': (self._sp_saved[1] - 180.0) % 360.0, 'pitch': float(np.clip(-self._sp_saved[0], -85.0, 85.0))}
        self._sp_speed = float(np.clip(dist / 12.0, 3.0, 3000.0))
        self.spectator = True; self.tool = 'select'; self._drv = None; self._auto_fit = False
        self.projection = 'persp'; self._apply_projection()
        self.cube.hide(); self.navbar.hide()
        if getattr(self, '_hud', None) is None:
            self._hud = SpectatorHUD(self)
        if getattr(self, '_sens_panel', None) is None:
            self._sens_panel = SensPanel(self, self._set_sens); self._sens_panel.set_value(self._sp_sens)
        self._hud.show(); self._sens_panel.show(); self._sp_place_hud()
        self._user_free = False; self.set_look_capture(True)
        QApplication.instance().installEventFilter(self)
        self._sp_apply()
        self._sp_t = time.perf_counter()
        if self._sp_timer is None:
            self._sp_timer = QTimer(self); self._sp_timer.timeout.connect(self._sp_tick)
        self._sp_timer.start(16)
    def spectator_exit(self):
        if not self.spectator: return
        self.spectator = False; self._keys.clear(); self.set_look_capture(False)
        if self._sp_timer is not None: self._sp_timer.stop()
        try: QApplication.instance().removeEventFilter(self)
        except Exception: pass
        if getattr(self, '_hud', None) is not None: self._hud.hide()
        if getattr(self, '_sens_panel', None) is not None: self._sens_panel.hide()
        if self._sp_saved is not None:
            el, az, ro, z, c, proj, af, tool = self._sp_saved
            self.projection = proj; self._apply_projection(); self._set_angles(el, az, ro); self.zoom = z; self.center = c; self._auto_fit = af
        self._set_zsort(False); self.set_tool('select'); self._place_overlays(); self._fast_end()
    def _sp_place_hud(self):
        h = getattr(self, '_hud', None)
        if h is not None: h.setGeometry(0, 0, self.width(), self.height()); h.raise_()
        sp = getattr(self, '_sens_panel', None)
        if sp is not None:
            sp.adjustSize(); sp.move((self.width() - sp.width()) // 2, self.height() - sp.height() - 34); sp.raise_()
    def _set_sens(self, v):
        self._sp_sens = float(v)
        if getattr(self, '_hud', None) is not None: self._hud.set_text(f"mouse sensitivity {v / 0.12:.2f}x", 1.0)
    def _nudge_sens(self, d):
        v = float(np.clip(self._sp_sens + d, 0.02, 0.60)); self._sp_sens = v
        sp = getattr(self, '_sens_panel', None)
        if sp is not None: sp.set_value(v)
        self._set_sens(v)
    def _sp_show_speed(self):
        if getattr(self, '_hud', None) is not None: self._hud.set_text(f"speed {self._sp_speed:.0f} m/s", 1.2)
    def set_look_capture(self, on):
        on = bool(on) and self.spectator
        self._captured = on
        if on:
            self.setCursor(Qt.CursorShape.BlankCursor); self._clear_hover()
            from PyQt6.QtGui import QCursor
            QCursor.setPos(self.mapToGlobal(QPoint(self.width() // 2, self.height() // 2)))
        else: self.setCursor(Qt.CursorShape.ArrowCursor)
        if getattr(self, '_hud', None) is not None: self._hud.set_cross(on)
    def toggle_free_cursor(self):
        if not self.spectator: return
        self._user_free = not self._user_free; self.set_look_capture(not self._user_free)
        if getattr(self, '_hud', None) is not None: self._hud.set_text("cursor free  (F10 to look around)" if self._user_free else "mouse look  (F10 for cursor)", 1.5)
    def eventFilter(self, obj, ev):
        if not self.spectator: return False
        t = ev.type()
        if t in (QEvent.Type.KeyPress, QEvent.Type.KeyRelease):
            if QApplication.activeWindow() is not self.window(): return False
            k = ev.key()
            if k in self._SP_KEYS:
                if ev.isAutoRepeat(): return True
                (self._keys.add if t == QEvent.Type.KeyPress else self._keys.discard)(self._SP_KEYS[k]); return True
            if t == QEvent.Type.KeyPress and k in (Qt.Key.Key_BracketLeft, Qt.Key.Key_BracketRight):
                self._nudge_sens(-0.01 if k == Qt.Key.Key_BracketLeft else 0.01); return True
            if k == Qt.Key.Key_Escape and t == QEvent.Type.KeyPress and not self._user_free: self.toggle_free_cursor(); return True
        elif t == QEvent.Type.WindowDeactivate and obj is self.window():
            self._keys.clear()
            if self._captured: self.set_look_capture(False)
        elif t == QEvent.Type.WindowActivate and obj is self.window():
            if not self._user_free: self.set_look_capture(True)
        return False
    def _set_zsort(self, first_person):
        """First-person cameras: sort big polygons by their FARTHEST vertex, so huge terrain cells never paint over the road / structure near the lens."""
        for col in self.ax.collections:
            if isinstance(col, ClipPoly3D) and col.get_zorder() != 2:
                try: col.set_zsort('max' if first_person else 'average')
                except Exception: pass
    def _sp_apply(self):
        self._set_zsort(True)
        st = self._sp_state; fwd, _ = self._sp_vectors()
        self._set_angles(-st["pitch"], st["yaw"] + 180.0, 0.0); self.zoom = 0.9
        self.center = st['pos'] + fwd * 200.0; self._apply_view()
        try:
            Mx = np.asarray(self.ax.get_proj(), float)[[0, 1, 3]]
            v = np.linalg.svd(Mx)[2][-1]; e0 = v[:3] / v[3]
            self.center = self.center + (st['pos'] - e0); self._apply_view()
        except Exception: pass
        self._refresh(notify=False)
    def _sp_aim(self):
        W, H = self.fig.bbox.width, self.fig.bbox.height
        return self._pick_at(W / 2.0, H / 2.0)
    def _sp_click(self):
        return
        i = self._sp_aim()
        if i is None or self._last_res is None: return
        name = self._last_res['members'][i]['name']
        self.selected_member = name; self.set_look_capture(False)
        self.render(self._last_res)
        if self.member_pick_cb: self.member_pick_cb(name)
    def _sp_tick(self):
        if not self.spectator: return
        now = time.perf_counter(); dt = min(now - self._sp_t, 0.1); self._sp_t = now; self._sp_n += 1
        st = self._sp_state; changed = False
        if self._captured:
            from PyQt6.QtGui import QCursor
            ctr = self.mapToGlobal(QPoint(self.width() // 2, self.height() // 2)); p = QCursor.pos(); dx, dy = p.x() - ctr.x(), p.y() - ctr.y()
            if self._sp_n < 12: QCursor.setPos(ctr); dx = dy = 0
            if dx or dy:
                st['yaw'] = (st['yaw'] - dx * self._sp_sens) % 360.0; st['pitch'] = float(np.clip(st['pitch'] - dy * self._sp_sens, -85.0, 85.0))
                QCursor.setPos(ctr); changed = True
        k = self._keys
        if k:
            fwd, right = self._sp_vectors(); mv = np.zeros(3)
            if 'w' in k: mv += fwd
            if 's' in k: mv -= fwd
            if 'd' in k: mv += right
            if 'a' in k: mv -= right
            if 'up' in k: mv[2] += 1.0
            if 'down' in k: mv[2] -= 1.0
            n = float(np.linalg.norm(mv))
            if n > 1e-9:
                st['pos'] = st['pos'] + mv / n * self._sp_speed * (3.0 if 'fast' in k else 1.0) * dt; changed = True
        if changed: self._fast_begin(); self._sp_apply()
        elif False:
            i = self._sp_aim(); self._hud.set_aim(self._last_res['members'][i]['name'] + ' \u00B7 ' + self._last_res['members'][i]['type'].replace('_', ' ') if i is not None and i < self._n_member_hits else '')
    def view_preset(self, name):
        """Quick camera presets: default, driver (cab view), left / right side (whole bridge)."""
        if self._bounds is None: return
        self._anim_stop(); self._drv = None
        if name != 'driver': self._set_zsort(False)
        if name == 'driver':
            self.projection = 'persp'; self._apply_projection()
            xe = float(MILLAU_PIER_X[1]) - 90.0; lane = -6.9
            self._set_zsort(True)
            lo, hi = self._bounds
            self._auto_fit = False
            self._set_angles(3.0, 180.0, 0.0); self.zoom = 2.5
            c0 = np.array([xe + 200.0, lane, -MILLAU_SLOPE * (xe + 200.0)], float); self.center = c0; self._apply_view()
            try:
                Mx = np.asarray(self.ax.get_proj(), float)[[0, 1, 3]]                  # eye = null vector of the x, y, w rows of the projection
                v = np.linalg.svd(Mx)[2][-1]; e0 = v[:3] / v[3]
            except Exception: e0 = None
            if e0 is not None:
                want = np.array([xe, lane, -MILLAU_SLOPE * xe + 4.0], float)
                self.center = c0 + (want - e0); self._apply_view()
            self._refresh(); return
        self.projection = 'ortho'; self._apply_projection()
        if name == 'default': self.set_camera(*self.home)
        elif name in ('left', 'right'):
            el, az = (14.0, 112.0) if name == 'left' else (14.0, -112.0)            # three-quarter view from the side, a few spans filling the window
            lo, hi = self._bounds; xm = 0.5 * (lo[0] + hi[0])
            ctr = np.array([xm, 0.0, -MILLAU_SLOPE * xm - 35.0], float)
            self._auto_fit = False
            self._animate_to(el, az, 0.0, self._fit_zoom(el, az, 0.0) * 2.1, ctr)
    def set_home_here(self): self.home = (float(self.ax.elev), float(self.ax.azim))
    def look_from(self, d):
        d = np.asarray(d, float); d = d / np.linalg.norm(d)
        el = float(np.degrees(np.arcsin(np.clip(d[2], -1, 1))))
        az = float(self.ax.azim) if np.hypot(d[0], d[1]) < 1e-6 else float(np.degrees(np.arctan2(d[1], d[0]))); self.set_camera(el, az)
    def look_toward(self, letter):
        alpha = {'N': 90.0, 'E': 0.0, 'S': -90.0, 'W': 180.0}[letter]; self.set_camera(self.ax.elev, alpha + 180.0, fit=None)
    def step_view(self, direction):
        el, az = float(self.ax.elev), float(self.ax.azim)
        if abs(el) >= 89.0 and self._bounds is not None:
            M = self._screen_basis(); r, u = M[0], M[1]; v = {'left': -r, 'right': r, 'up': u, 'down': -u}[direction]
            k = int(np.argmax(np.abs(v[:2]))); d = np.zeros(3); d[k] = 1.0 if v[k] >= 0 else -1.0
            self.look_from(d); return
        if direction == 'left': az -= 90.0
        elif direction == 'right': az += 90.0
        elif direction == 'up': el = min(el + 90.0, 90.0)
        elif direction == 'down': el = max(el - 90.0, -90.0)
        self.set_camera(el, az, fit=None)
    def roll_by(self, deg):
        el, az, ro = float(self.ax.elev), float(self.ax.azim), (self.roll + deg) % 360.0
        zoom, centre = self.zoom, self.center
        if self._is_framed(): zoom, centre = self._fit_zoom(el, az, ro), self._model_centre()
        self._animate_to(el, az, ro, zoom, centre)
    def rotate_azimuth(self, deg):
        self._anim_stop(); self._set_angles(self.ax.elev, self.ax.azim + deg); self._refresh()
    def zoom_extents(self):
        self._auto_fit = True
        self._animate_to(self.ax.elev, self.ax.azim, self.roll, self._fit_zoom(self.ax.elev, self.ax.azim, self.roll), self._model_centre())
    def zoom_at(self, factor, px=None, py=None):
        self._fast_begin(); self._anim_stop(); self._auto_fit = False; new = float(np.clip(self.zoom * factor, 0.12, 600.0)); f = new / self.zoom
        if self._bounds is None: self.zoom = new; return
        s0 = self._scr(self.center)[0]; self.zoom = new; self._apply_view()
        if px is not None:
            d = np.array([px, py], float) - s0; M = self._screen_basis()
            self.center = np.asarray(self.center, float) - np.linalg.pinv(M) @ ((1.0 - f) * d)
        self._refresh(notify=False)
    def zoom_in(self): self.zoom_at(1.25)
    def zoom_out(self): self.zoom_at(1 / 1.25)
    def zoom_reset(self): self.zoom_extents()
    def pan_pixels(self, dx, dy):
        self._fast_begin(); self._anim_stop(); self._auto_fit = False
        if self._bounds is None: return
        M = self._screen_basis(); self.center = np.asarray(self.center, float) - np.linalg.pinv(M) @ np.array([dx, dy], float)
        self._refresh(notify=False)
    # ---------- animated traffic: only the vehicle layer is redrawn (blitted) ----------
    def _cars_visible(self):
        return (self._cars_art is not None and getattr(self, 'show_cars', True) and self.render_mode == 'full' and not self._fast and (float(self.ax.elev) > 1.0 or self.spectator))
    def set_show_cars(self, on):
        self.show_cars = bool(on); self._bgc = None
        try: self.draw()
        except Exception: self.draw_idle()
    def _on_draw_cache(self, event=None):
        if self._cars_art is None: self._bgc = None; return
        try:
            self._bgc = self.copy_from_bbox(self.fig.bbox)
            if self._cars_visible(): self.ax.draw_artist(self._cars_art)
        except Exception: self._bgc = None
    def _tick_cars(self):
        if not self._cars_visible() or self._bgc is None or not self.isVisible(): return
        try:
            self._cars_art.set_verts(self._car_verts(time.perf_counter() - self._cars_t0)); self._cars_art.do_3d_projection()
            self.restore_region(self._bgc); self.ax.draw_artist(self._cars_art); self.blit(self.fig.bbox)
        except Exception: self._bgc = None
    def _ensure_car_timer(self):
        if self._car_timer is None:
            self._car_timer = QTimer(self); self._car_timer.timeout.connect(self._tick_cars); self._car_timer.start(45)
    def _fast_begin(self):
        """Interaction in progress: skip grid/overlay work; restore full quality shortly after the last event."""
        self._fast = True
        if self._coll_full is not None: self._coll_full.set_visible(False); self._coll_lite.set_visible(True)
        for a in self._fast_hide: a.set_visible(False)
        if self._fast_timer is None:
            self._fast_timer = QTimer(self); self._fast_timer.setSingleShot(True); self._fast_timer.timeout.connect(self._fast_end)
        self._fast_timer.start(200)
    def _fast_end(self):
        self._fast = False
        if self._coll_full is not None: self._coll_full.set_visible(True); self._coll_lite.set_visible(False)
        for a in self._fast_hide: a.set_visible(True)
        self._refresh(notify=False)
    def orbit_pixels(self, dx, dy):
        self._fast_begin(); self._anim_stop(); self._set_angles(self.ax.elev - dy * 0.4, self.ax.azim - dx * 0.4); self._refresh()
    def set_tool(self, tool):
        self.tool = tool
        cur = {'select': Qt.CursorShape.ArrowCursor, 'pan': Qt.CursorShape.OpenHandCursor, 'orbit': Qt.CursorShape.SizeAllCursor, 'zoom': Qt.CursorShape.CrossCursor}[tool]
        self.setCursor(cur)
        if hasattr(self, 'navbar'): self.navbar.sync(tool)
        self._notify()
    # ---------- earthquake animation (modal time history, drawn on top of a cached background like the cars) ----------
    QUAKE_HEAVY = frozenset(('deck', 'deck_edge', 'deck_chord', 'pier', 'pier_leg', 'pylon', 'pylon_chord'))
    def quake_active(self): return self._quake is not None
    def quake_start(self, res, modal, run, scale, speed=1.0, on_frame=None, on_end=None, fac=1.0, lu='m'):
        """Shake the wireframe with `run`.  Static artists are hidden (render() brings them back when the quake ends); the undeformed
        bridge stays as a dashed ghost and every frame only redraws 16 line batches (8 colours x heavy/light) over the cached background."""
        if self._bounds is None or self.spectator or not res: return False
        self._quake_teardown('restarted', restore=False)
        ax = self.ax
        for coll in list(ax.collections): coll.set_visible(False)
        for ln in list(ax.lines): ln.set_visible(False)
        for tx in list(ax.texts): tx.set_visible(False)
        for t in self._legend_artists: t.set_visible(False)
        self._coll_full = self._coll_lite = None; self._fast_hide = []; self._cars_art = None; self._bgc = None
        self._set_sky('dark')
        P0 = np.array([self._p(res['nodes'][str(n)]) for n in modal.node_ids], float)
        mem = res['members']; I = np.array([modal.ni[m['i']] for m in mem]); J = np.array([modal.ni[m['j']] for m in mem])
        heavy = np.array([m['type'] in self.QUAKE_HEAVY for m in mem], int)
        def add(art):
            try: ax.add_collection3d(art, autolim=False)
            except TypeError: ax.add_collection3d(art)
        ghost = FastLine3D(np.stack([P0[I], P0[J]], axis=1), colors='#5A6782', linewidths=0.45, linestyles='--'); add(ghost)
        arts = []
        for b in range(len(QUAKE_COLORS)):
            for h in (0, 1):
                a = FastLine3D(np.zeros((1, 2, 3)), colors=QUAKE_COLORS[b], linewidths=(1.7 if h else 0.7)); a.set_animated(True); add(a); arts.append(a)
        if self._quake_hud is None: self._quake_hud = QuakeHUD(self)
        self._quake_hud.set_run(run, scale, fac, lu); self._quake_hud.show(); self._quake_place_hud()
        self._quake = dict(res=res, modal=modal, run=run, P0=P0, I=I, J=J, heavy=heavy, ghost=ghost, arts=arts, scale=float(scale), speed=float(speed),
                           tsim=0.0, last=time.perf_counter(), playing=True, done=False, bg=None, dirty=True, k=0, on_frame=on_frame, on_end=on_end, fac=fac)
        self._quake['cid'] = self.mpl_connect('draw_event', self._on_draw_quake)
        if self._quake_timer is None:
            self._quake_timer = QTimer(self); self._quake_timer.timeout.connect(self._quake_tick)
        self._quake_timer.start(30)
        self._quake_draw(0)
        return True
    def _on_draw_quake(self, event=None):
        q = self._quake
        if q is None: return
        try: q['bg'] = self.copy_from_bbox(self.fig.bbox)
        except Exception: q['bg'] = None; q['dirty'] = True; return
        try:                                                                              # paint the shaking bridge straight away (no flicker while orbiting)
            for art in q['arts']:
                if art.get_visible(): self.ax.draw_artist(art)
            q['dirty'] = False
        except Exception: q['dirty'] = True
    def _quake_draw(self, k):
        q = self._quake
        if q is None: return
        run, modal = q['run'], q['modal']; k = int(np.clip(k, 0, run.n - 1)); q['k'] = k
        rel = run.displacement(modal, k)                                                  # motion relative to the ground (global X, Y, Z)
        tot = rel + run.ground[:, k][None, :]                                             # + the ground itself
        Pd = q['P0'] + np.stack([tot[:, 0], tot[:, 2], tot[:, 1]], axis=1) * q['scale']   # plot axes are (X, Z, Y)
        mag = np.linalg.norm(rel, axis=1); f = np.clip(mag / run.peak, 0.0, 1.0) ** 0.6
        if getattr(self.ax, 'M', None) is None:
            try: self.ax.M = self.ax.get_proj()
            except Exception: pass
        nb = len(QUAKE_COLORS); I, J = q['I'], q['J']
        key = np.minimum((0.5 * (f[I] + f[J]) * nb).astype(int), nb - 1) * 2 + q['heavy']
        S = np.stack([Pd[I], Pd[J]], axis=1)
        for idx, art in enumerate(q['arts']):
            sel = key == idx; art.set_visible(bool(sel.any()))
            if art.get_visible(): art._S = S[sel]; art.do_3d_projection()
        if q['bg'] is None:
            try: self.draw()                                                              # the draw_event captures the background
            except Exception: pass
        if q['bg'] is not None:
            try:
                self.restore_region(q['bg'])
                for art in q['arts']:
                    if art.get_visible(): self.ax.draw_artist(art)
                self.blit(self.fig.bbox)
            except Exception: q['bg'] = None
        q['dirty'] = False
        if self._quake_hud is not None: self._quake_hud.set_frame(k, float(mag.max()), q['playing'])
        cb = q['on_frame']
        if cb is not None:
            try: cb(k)
            except Exception: pass
    def _quake_tick(self):
        q = self._quake
        if q is None: return
        if self.spectator: self._quake_teardown('aborted'); return                        # the full-screen spectator camera takes over
        now = time.perf_counter(); dt = now - q['last']; q['last'] = now
        if not self.isVisible(): return
        run = q['run']
        if q['playing'] and not q['done']:
            q['tsim'] += dt * q['speed']; k = int(q['tsim'] / run.dt)
            if k >= run.n - 1:
                q['playing'] = False; q['done'] = True; self._quake_draw(run.n - 1)
                cb = q['on_end']
                if cb is not None: cb('finished')
                return
            self._quake_draw(k)
        elif q['dirty']: self._quake_draw(q['k'])                                         # paused, but the view moved: put the bridge back
    def quake_set_playing(self, on):
        q = self._quake
        if q is None: return
        if on and q['done']: q['tsim'] = 0.0; q['done'] = False
        q['playing'] = bool(on); q['last'] = time.perf_counter(); q['dirty'] = True
    def quake_seek(self, k):
        q = self._quake
        if q is None: return
        q['tsim'] = k * q['run'].dt; q['done'] = False; self._quake_draw(k)
    def quake_set_speed(self, v):
        if self._quake is not None: self._quake['speed'] = float(v)
    def quake_set_scale(self, s):
        q = self._quake
        if q is None: return
        q['scale'] = float(s); q['dirty'] = True
        if self._quake_hud is not None: self._quake_hud.set_scale(float(s))
    def quake_playing(self): return self._quake is not None and self._quake['playing']
    def quake_stop(self): self._quake_teardown('stopped', restore=True)
    def _quake_teardown(self, reason, restore=True):
        q = self._quake
        if q is None: return
        self._quake = None
        if self._quake_timer is not None: self._quake_timer.stop()
        try: self.mpl_disconnect(q['cid'])
        except Exception: pass
        for art in [q['ghost']] + q['arts']:
            try: art.remove()
            except Exception: pass
        if self._quake_hud is not None: self._quake_hud.hide()
        self._bgc = None
        if restore and self._last_res is not None: self.render(self._last_res)           # brings the normal scene back
        cb = q['on_end']
        if cb is not None and reason != 'restarted': cb(reason)
    def _quake_place_hud(self):
        h = self._quake_hud
        if h is not None: h.move(10, max(self.height() - h.height() - 10, 0)); h.raise_()
    # ---------- result display (Deflected / Reactions / N / V / M / UC / Contour) ----------
    RESULT_TITLES = {'N': 'Axial force (N)', 'V': 'Shear force (V)', 'M': 'Bending moment (M)', 'UC': 'Design check (UC)', 'CODE': 'NSCP 2016 code status'}
    def set_result_view(self, key=None, deflected=None, reactions=None, contour=None, envelope=None):
        if envelope is not None: self.envelope = envelope
        if key is not None: self.result_view = key or None
        if deflected is not None: self.show_deflected = deflected
        if reactions is not None: self.show_reactions = reactions
        if contour is not None: self.contour = contour
        if self._last_res is not None:
            self.render(self._last_res)
    def _result_cmap(self, key):
        import matplotlib
        if key == 'N': return matplotlib.colormaps['coolwarm']
        from matplotlib.colors import ListedColormap          # jet without its near-black end, so ~zero-force members (braces) stay visible on the dark sky
        return ListedColormap(matplotlib.colormaps['jet'](np.linspace(0.16, 1.0, 256)))
    def _draw_results(self, ax, res, pcoord, span):
        key = self.result_view; P = pcoord; src = 'UC' if key == 'CODE' else key
        rv = res['env_vals'] if (self.envelope and res.get('env_vals')) else res['result_vals']
        from matplotlib.colors import Normalize
        keep = {'st_deck': {'deck', 'deck_edge', 'deck_cross', 'deck_chord', 'deck_web', 'deck_diag'}, 'st_pier': {'pier', 'pier_leg', 'pier_brace'}, 'st_cable': {'cable'}, 'st_pylon': {'pylon', 'pylon_chord', 'pylon_brace'},
                'concrete': {'pier', 'pier_leg', 'pier_brace'}}.get(self.render_mode)
        res = dict(res); res['members'] = [m for m in res['members'] if keep is None or m['type'] in keep]
        vals_i = np.array([rv[m['name']]['i'][src] for m in res['members']], float)
        vals_j = np.array([rv[m['name']]['j'][src] for m in res['members']], float)
        if key == 'N':
            vmax = max(np.abs(np.r_[vals_i, vals_j]).max(), 1e-12); norm = Normalize(-vmax, vmax)
        elif key in ('UC', 'CODE'):
            norm = Normalize(0.0, 1.0)
        else:
            vmax = max(np.r_[vals_i, vals_j].max(), 1e-12); norm = Normalize(0.0, vmax)
        cmap = self._result_cmap(key)
        from matplotlib.colors import to_rgba
        CC = {'green': to_rgba('#16A34A'), 'yellow': to_rgba('#EAB308'), 'orange': to_rgba('#F97316'), 'red': to_rgba('#DC2626')}
        def colour(m, val):
            if key != 'CODE': return cmap(norm(val))
            v = abs(val)
            if v > 1.0: return CC['red']
            if m['name'] in self.code_unverif: return CC['orange']
            return CC['yellow'] if v > 0.80 else CC['green']
        segs, cols, lw = [], [], []
        NS = 6 if self.contour else 1
        for m, a, b in zip(res['members'], vals_i, vals_j):
            p0 = np.asarray(P[str(m['i'])], float); p1 = np.asarray(P[str(m['j'])], float)
            if self.contour:
                t = np.linspace(0, 1, NS + 1)
                for k in range(NS):
                    segs.append((p0 + (p1 - p0) * t[k], p0 + (p1 - p0) * t[k + 1]))
                    cols.append(colour(m, a + (b - a) * (t[k] + t[k + 1]) / 2))
                    lw.append(0.5 if m['type'] == 'cable' else (0.7 if m['type'] == 'pier_brace' else 1.5))
            else:
                segs.append((p0, p1)); cols.append(colour(m, max(a, b, key=abs))); lw.append(0.4 if m['type'] == 'cable' else (0.5 if m['type'] == 'pier_brace' else 0.9))
        cols_a = np.array(cols); segs_a = np.array(segs, float); lw_a = np.array(lw, float)
        q = np.round(cols_a[:, :3] * 31).astype(int); code = (q[:, 0] * 1024 + q[:, 1] * 32 + q[:, 2]) * 1000 + np.round(lw_a * 100).astype(int)           # ~colour bins, split by line width so thin braces keep their own width
        for cd in np.unique(code):
            ix = np.where(code == cd)[0]
            ax.add_collection3d(FastLine3D(segs_a[ix], colors=[tuple(cols_a[ix[0]])], linewidths=float(lw_a[ix[0]]), zorder=40))
        # value labels on the most heavily stressed members
        mid = np.array([[(vals_i[k] + vals_j[k]) / 2.0] for k in range(len(vals_i))]).ravel()
        order = np.argsort(-np.abs(mid))[:24]
        for k in order:
            m = res['members'][k]
            c = (np.asarray(P[str(m['i'])], float) + np.asarray(P[str(m['j'])], float)) / 2.0
            txt = f"{mid[k]:.2f}"
            self._legend_artists.append(ax.text(c[0], c[1], c[2], txt, fontsize=6.5, color='#FFFFFF', ha='center', va='center', zorder=30,
                                                bbox=dict(boxstyle='round,pad=0.15', facecolor='#202020', edgecolor='none', alpha=0.8)))
        # colour bar + title
        unit = res['labels']['moment'] if key == 'M' else ('' if key in ('UC', 'CODE') else res['labels']['force'])
        if key == 'CODE':
            for n_, (kk, txt_) in enumerate((('green', 'Good  (UC \u2264 0.80)'), ('yellow', 'Okay  (0.80 < UC \u2264 1.00)'), ('orange', "Can't fully verify"), ('red', 'Fail  (UC > 1.00)'))):
                self._legend_artists.append(self.fig.text(0.015, 0.40 - 0.045 * n_, '\u25A0', ha='left', va='center', fontsize=13, color=CC[kk]))
                self._legend_artists.append(self.fig.text(0.035, 0.40 - 0.045 * n_, txt_, ha='left', va='center', fontsize=8, color='#FFFFFF'))
        else:
            cax = self.fig.add_axes([0.015, 0.12, 0.014, 0.32])
            grad = np.linspace(1, 0, 128).reshape(-1, 1)
            cax.imshow(grad, aspect='auto', cmap=cmap, extent=[0, 1, norm.vmin, norm.vmax])
            cax.set_xticks([]); cax.yaxis.tick_right()
            cax.tick_params(colors='#FFFFFF', labelsize=7, length=2)
            for sp in cax.spines.values(): sp.set_color('#FFFFFF'); sp.set_linewidth(0.5)
            cax.patch.set_alpha(0.0)
            self._legend_artists.append(cax)
        self._legend_artists.append(self.fig.text(0.015, 0.46, f"{self.RESULT_TITLES[key]}" + (" - envelope" if self.envelope and res.get('env_vals') else "") + (f"  [{unit}]" if unit else ""),
                                                  ha='left', va='bottom', fontsize=8, color='#FFFFFF', weight='bold'))
    def _draw_defl_react(self, ax, res, pcoord, span):
        P = pcoord
        if self.show_deflected:
            dv = res['disp_vec']
            mx = max((np.linalg.norm(v) for v in dv.values()), default=0.0) or 1e-12
            scale = 0.05 * span / mx
            dp = {}
            for k, c in P.items():
                d = dv.get(k, [0, 0, 0]); dp[k] = np.asarray(c, float) + scale * np.array([d[0], d[2], d[1]])
            segs = [(dp[str(m['i'])], dp[str(m['j'])]) for m in res['members']]
            ax.add_collection3d(FastLine3D(segs, colors='#FFB020', linewidths=1.3, linestyles='--', zorder=45))
            self._legend_artists.append(self.fig.text(0.855, 0.92, f"Deflected shape  (scale x{scale:,.0f})", ha='right', va='top',
                                                      fontsize=8, color='#FFB020'))
        if self.show_reactions:
            rv = res['react_vec']
            mags = {k: np.linalg.norm(v) for k, v in rv.items()}
            mxr = max(mags.values(), default=0.0) or 1e-12
            for k, v in rv.items():
                if mags[k] < 1e-9: continue
                c = np.asarray(P[k], float); d = np.array([v[0], v[2], v[1]]) / mxr * span * 0.06
                ax.quiver(c[0] - d[0], c[1] - d[1], c[2] - d[2], d[0], d[1], d[2], color='#33FF66', arrow_length_ratio=0.3, linewidth=1.2)
                self._legend_artists.append(ax.text(c[0] - d[0], c[1] - d[1], c[2] - d[2], f"{v[1]:.1f}", fontsize=6.5, color='#B8FFC8',
                                                    ha='center', va='top', zorder=30))
    def _set_render_mode(self, mode):
        mode = mode if mode in ('lines', 'full', 'steel', 'concrete', 'st_deck', 'st_pier', 'st_cable', 'st_pylon') else 'lines'
        if mode == self.render_mode: return
        self.render_mode = mode
        if self._last_res is not None:
            self.render(self._last_res); self.zoom_extents()
        else: self._refresh()
    def _on_scroll(self, event):
        if event.x is None: return
        if self.spectator:
            self._sp_speed = float(np.clip(self._sp_speed * (1.25 if event.step > 0 else 0.8), 3.0, 3000.0)); self._sp_show_speed(); return
        self.zoom_at(1.2 ** (1 if event.step > 0 else -1), event.x, event.y)
    def _on_press(self, event):
        if event.x is None: return
        if self.spectator: return
        btn = int(event.button) if event.button is not None else 0
        if btn == 2 and getattr(event, 'dblclick', False): self.zoom_extents(); return
        shift = bool(QApplication.keyboardModifiers() & Qt.KeyboardModifier.ShiftModifier)
        try:
            g = event.guiEvent
            if g is not None: shift = bool(g.modifiers() & Qt.KeyboardModifier.ShiftModifier)
        except Exception: pass
        if btn == 1 and self.tool == 'select': self._press_xy = (event.x, event.y)
        mode = None
        if btn == 2: mode = 'orbit' if shift else 'pan'
        elif btn == 1 and self.tool in ('pan', 'orbit', 'zoom'): mode = self.tool
        if mode:
            self._drag = (mode, event.x, event.y); self._clear_hover()
            self.setCursor(Qt.CursorShape.ClosedHandCursor if mode == 'pan' else (Qt.CursorShape.SizeAllCursor if mode == 'orbit' else Qt.CursorShape.CrossCursor))
    def _dpr(self):
        try: return float(self.devicePixelRatioF())
        except Exception: return 1.0
    def _pick_tol(self):
        return 10.0 * self._dpr()          # same tolerance for hover and click, so anything that shows a tooltip can be clicked
    def _bar_chords(self, members, pcoord, ident):
        """[(end i, end j, member name)] of the shaft chords in the same cell as a bar."""
        pier, cell = ident.split('-')[:2]
        xp = MILLAU_PIER_X[int(pier[1:]) - 1]; side = -1.0 if cell[-1] == 'A' else 1.0
        mtype = 'pier_leg' if cell[0] == 'L' else 'pier'                  # LA / LB = the two legs above the fork, A / B = shaft cells
        out = []
        for m in members:
            if m['type'] != mtype: continue
            p = pcoord[str(m['i'])]; q = pcoord[str(m['j'])]
            dx = 0.5 * (p[0] + q[0]) - xp
            if abs(q[2] - p[2]) > 0.5 and abs(dx) < 20.0 and dx * side > 0: out.append((p, q, m['name']))
        return out

    def _pick_at(self, x, y):
        if self._hit_p1 is None or not len(self._hit_p1): return None
        a = self._scr(self._hit_p1); b = self._scr(self._hit_p2); m = np.array([x, y], float)
        ab = b - a; den = (ab ** 2).sum(axis=1); den[den == 0] = 1.0
        t = np.clip(((m - a) * ab).sum(axis=1) / den, 0.0, 1.0); d = np.hypot(*(a + ab * t[:, None] - m).T)
        i = self._nearest(d)
        return i if d[i] <= self._pick_tol() else None
    def _nearest(self, d):
        i = int(np.argmin(d)); n = self._n_member_hits
        if i >= n > 0:
            j = int(np.argmin(d[:n]))
            if d[j] <= d[i] + 2.0 * self._dpr(): return j
        return i
    def _on_release(self, event):
        if self.spectator: self._press_xy = None; return
        if self._drag is None and self._press_xy is not None and event.x is not None:
            px, py = self._press_xy
            mv = 7.0 * self._dpr()
            if abs(event.x - px) < mv and abs(event.y - py) < mv and self._last_res is not None:
                i = self._pick_at(event.x, event.y)
                if i is not None and i >= self._n_member_hits:          # a reinforcing bar: highlight it and show its data
                    self.selected_bar = self._bars[i - self._n_member_hits][2]; self.selected_member = None
                    self.render(self._last_res)
                    if self.bar_pick_cb: self.bar_pick_cb(self.selected_bar)
                elif i is not None:
                    name = self._last_res['members'][i]['name']
                    self.selected_member = name; self.selected_bar = None
                    self.render(self._last_res)
                    if self.member_pick_cb: self.member_pick_cb(name)
        self._press_xy = None
        if self._drag is not None: self._drag = None; self.set_tool(self.tool)
    def _on_motion(self, event):
        if self.spectator: self._clear_hover(); return
        if self._drag is not None:
            if event.x is None: return
            mode, lx, ly = self._drag; dx, dy = event.x - lx, event.y - ly; self._drag = (mode, event.x, event.y)
            pm, pdx, pdy = self._pend if self._pend else (mode, 0.0, 0.0)
            self._pend = (mode, pdx + dx, pdy + dy)
            if self._tick is None:
                self._tick = QTimer(self); self._tick.setSingleShot(True); self._tick.timeout.connect(self._flush_drag)
            if not self._tick.isActive(): self._tick.start(12)
            return
        if event.inaxes != self.ax or self._hit_p1 is None: self._clear_hover(); return
        a = self._scr(self._hit_p1); b = self._scr(self._hit_p2); m = np.array([event.x, event.y], float)
        ab = b - a; den = (ab ** 2).sum(axis=1); den[den == 0] = 1.0
        t = np.clip(((m - a) * ab).sum(axis=1) / den, 0.0, 1.0); d = np.hypot(*(a + ab * t[:, None] - m).T)
        i = self._nearest(d)
        if d[i] > self._pick_tol(): self._clear_hover(); return
        if self._last_hovered == i: return
        self._last_hovered = i
        dpr = float(self.devicePixelRatioF()) if hasattr(self, 'devicePixelRatioF') else 1.0
        gp = self.mapToGlobal(QPoint(int(event.x / dpr), int((self.fig.bbox.height - event.y) / dpr) + 18))
        QToolTip.showText(gp, self._hit_tips[i], self)
    def _flush_drag(self):
        if not self._pend: return
        mode, dx, dy = self._pend; self._pend = None
        if mode == 'pan': self.pan_pixels(dx, dy)
        elif mode == 'orbit': self.orbit_pixels(dx, dy)
        elif mode == 'zoom': self.zoom_at(float(np.exp(dy * 0.01)))
    def _clear_hover(self):
        if self._last_hovered is not None: QToolTip.hideText(); self._last_hovered = None
    def _update_overlay(self):
        from matplotlib.collections import LineCollection
        for a in self._overlay_artists:
            try: a.remove()
            except Exception: pass
        self._overlay_artists = []
        if self._fast: return
        if self._bounds is None or self.center is None: return
        W, H = self.fig.get_size_inches() * self.fig.dpi
        try:
            M = self._screen_basis(); ppu = float(np.sqrt((M @ M.T)[0, 0]))
            if not np.isfinite(ppu) or ppu <= 1e-9: return
            origin = self._scr([0.0, 0.0, 0.0])[0]
        except Exception: return
        
        # Hide grid/axes in 3D modes to show the scenery properly
        if self.render_mode != 'lines':
            return

        if self.show_grid and not self.spectator:
            t = 24.0 / ppu; e = np.floor(np.log10(t)); mant = t / 10 ** e
            nice = 1 if mant <= 1 else 2 if mant <= 2 else 5 if mant <= 5 else 10; minor = nice * 10 ** e * ppu
            def idx(o, size): return np.arange(int(np.ceil((0 - o) / minor)), int(np.floor((size - o) / minor)) + 1)
            kx, ky = idx(origin[0], W), idx(origin[1], H); minor_segs, major_segs = [], []
            for k in kx:
                x = origin[0] + k * minor; (major_segs if k % 5 == 0 else minor_segs).append([(x, 0), (x, H)])
            for k in ky:
                y = origin[1] + k * minor; (major_segs if k % 5 == 0 else minor_segs).append([(0, y), (W, y)])
            lc1 = LineCollection(minor_segs, colors=GRID_MINOR, linewidths=0.6); lc2 = LineCollection(major_segs, colors=GRID_MAJOR, linewidths=0.9)
            self.bg.add_collection(lc1); self.bg.add_collection(lc2); self._overlay_artists += [lc1, lc2]
        if self.show_axes:
            o = np.array([46.0, 46.0]); L = 34.0
            for i, (colr, lab) in enumerate((('#FF5555', 'X'), ('#5555FF', 'Z'), ('#55FF55', 'Y'))):
                v = M[:, i] / ppu * L
                an = self.bg.annotate('', xy=tuple(o + v), xytext=tuple(o), arrowprops=dict(arrowstyle='-|>', color=colr, lw=1.6, shrinkA=0, shrinkB=0))
                tx = self.bg.text(o[0] + v[0] * 1.25, o[1] + v[1] * 1.25, lab, color=colr, fontsize=8, weight='bold', ha='center', va='center')
                self._overlay_artists += [an, tx]
    @staticmethod
    def _p(c): return (float(c[0]), float(c[2]), float(c[1]))

    # ---- 3D SOLID RENDER (true-to-scale Millau geometry) ----
    _SUN = np.array([0.40, -0.50, 0.77])

    @staticmethod
    def _face_shade(n):
        L = MplCanvas._SUN / np.linalg.norm(MplCanvas._SUN)
        return np.clip(0.62 + 0.40 * np.clip(n @ L, 0.0, 1.0) + 0.06 * n[:, 2], 0.45, 1.0)

    @staticmethod
    def _quad_normals(Q):
        n = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])
        ln = np.linalg.norm(n, axis=1, keepdims=True); ln[ln == 0] = 1.0
        return n / ln

    def _emit(self, polys, cols, Q, rgb, centre=None, two_sided=False, alpha=1.0):
        """Append quads with flat sun shading. Normals point away from `centre` (outward)
        or, for two-sided ribbons, toward the sun."""
        Q = np.asarray(Q, float)
        if Q.size == 0: return
        n = self._quad_normals(Q)
        if two_sided:
            L = self._SUN / np.linalg.norm(self._SUN)
            n = n * np.where((n @ L)[:, None] < 0, -1.0, 1.0)
        elif centre is not None:
            c = Q.mean(axis=1) - np.asarray(centre, float)
            n = n * np.where((n * c).sum(axis=1, keepdims=True) < 0, -1.0, 1.0)
        shade = self._face_shade(n)[:, None]
        rgb = np.asarray(rgb, float)
        if rgb.ndim == 1: rgb = np.broadcast_to(rgb, (len(Q), 3))
        polys.extend(Q); cols.extend(np.column_stack([np.clip(rgb * shade, 0.0, 1.0), np.full(len(Q), alpha)]))

    @staticmethod
    def _frame(u):
        ref = np.array([1.0, 0.0, 0.0])
        if abs(ref @ u) > 0.95: ref = np.array([0.0, 1.0, 0.0])
        a = ref - (ref @ u) * u; a /= np.linalg.norm(a)
        return a, np.cross(u, a)

    def _prism(self, polys, cols, A, B, rgb, alpha=1.0):
        """Convex prism between two rings of equal vertex count (render coordinates)."""
        A = np.asarray(A, float); B = np.asarray(B, float); n = len(A)
        idx = np.arange(n); j = (idx + 1) % n
        centre = 0.5 * (A.mean(axis=0) + B.mean(axis=0))
        self._emit(polys, cols, np.stack([A[idx], A[j], B[j], B[idx]], axis=1), rgb, centre, alpha=alpha)
        caps = []                                                   # hexagon caps as two quads each (every polygon in the scene is a quad)
        for R_ in (A, B):
            for q0 in range(0, n - 2, 2): caps.append([R_[q0], R_[q0 + 1], R_[q0 + 2], R_[(q0 + 3) % n]])
        self._emit(polys, cols, np.array(caps), rgb, centre, alpha=alpha)

    def _tapered_box(self, polys, cols, pA, pB, dimA, dimB, rgb, alpha=1.0):
        pA = np.asarray(pA, float); pB = np.asarray(pB, float)
        L = float(np.linalg.norm(pB - pA))
        if L < 1e-6: return
        u = (pB - pA) / L; a, b = self._frame(u)
        def ring(p, d):
            return np.array([p - a * d[0] / 2 - b * d[1] / 2, p + a * d[0] / 2 - b * d[1] / 2,
                             p + a * d[0] / 2 + b * d[1] / 2, p - a * d[0] / 2 + b * d[1] / 2])
        A = ring(pA, dimA); B = ring(pB, dimB)
        idx = np.arange(4); j = (idx + 1) % 4
        Q = np.concatenate([np.stack([A[idx], A[j], B[j], B[idx]], axis=1), A[None], B[None]], axis=0)
        fc = Q.mean(axis=1)
        centre = pA + np.outer((fc - pA) @ u, u)            # nearest point on the member axis
        centre[-2] = (pA + pB) / 2; centre[-1] = (pA + pB) / 2
        self._emit(polys, cols, Q, rgb, centre, alpha=alpha)

    @staticmethod
    def _tarn_z(x): return 28.0 * np.sin(np.asarray(x) / 210.0 + 0.6) + 10.0 * np.sin(np.asarray(x) / 67.0)

    def _terrain(self, polys, cols, supports, length, fine=False, nx=None):
        """Tarn gorge: height profile follows the pier bases (valley floor between P2 and P3),
        plateaus (causses) at both abutments, hazy fade-out with distance."""
        ctrl = {}
        for x, zp in supports:
            if zp > millau_deck_y(x) - 25.0: zp -= 4.5       # abutment: ground just under the deck
            ctrl[round(x, 3)] = min(zp, ctrl.get(round(x, 3), 1e9))
        cx = np.array(sorted(ctrl)); cy = np.array([ctrl[k] for k in cx])
        k = int(np.argmin(cy))                               # river bed between the two deepest piers
        nb = k + 1 if (k + 1 < len(cx) and (k == 0 or cy[k + 1] < cy[k - 1])) else k - 1
        if 0 <= nb < len(cx):
            xr = 0.5 * (cx[k] + cx[nb]); yr = min(cy[k], cy[nb]) - 8.0
            cx = np.append(cx, xr); cy = np.append(cy, yr)
            o = np.argsort(cx); cx, cy = cx[o], cy[o]
        river = float(cy.min()) + 4.0
        cx = np.concatenate([[cx[0] - 4000.0], cx, [cx[-1] + 4000.0]]); cy = np.concatenate([[cy[0]], cy, [cy[-1]]])

        def Bx(x):
            i = np.clip(np.searchsorted(cx, x) - 1, 0, len(cx) - 2)
            t = np.clip((x - cx[i]) / (cx[i + 1] - cx[i]), 0.0, 1.0)
            s = 0.55 * t + 0.45 * (0.5 - 0.5 * np.cos(np.pi * t))
            return cy[i] + (cy[i + 1] - cy[i]) * s

        xs = np.unique(np.concatenate([np.linspace(-900.0, length + 900.0, nx or (260 if fine else 90)), cx[1:-1]]))
        zh = np.array([-480, -340, -250, -185, -138, -104, -78, -56, -38, -24, -12])
        zs = np.concatenate([zh, [0.0], -zh[::-1]]).astype(float)
        if fine:
            zp = np.concatenate([np.geomspace(4.0, 480.0, 34), [650.0, 900.0]]); zs = np.concatenate([-zp[::-1], [0.0], zp])
        def Hf(X, Z):
            w = np.clip((np.abs(Z) - 22.0) / 55.0, 0.0, 1.0)
            noise = 3.5 * np.sin(X / 57 + Z / 43) + 2.0 * np.sin(X / 23 - Z / 19 + 1.3) + 1.0 * np.sin(X / 11 + Z / 13 + 0.4)
            return Bx(X) + 0.00018 * Z ** 2 + w * noise
        self._Hf = Hf; self._river_level = river
        X, Z = np.meshgrid(xs, zs)
        H = Hf(X, Z)
        P3 = np.stack([X, Z, H], axis=-1)
        Q = np.stack([P3[:-1, :-1], P3[:-1, 1:], P3[1:, 1:], P3[1:, :-1]], axis=2).reshape(-1, 4, 3)
        n = self._quad_normals(Q); n = n * np.where(n[:, 2:3] < 0, -1.0, 1.0)
        fc = Q.mean(axis=1)
        rock = np.clip((0.93 - n[:, 2]) / 0.22, 0.0, 1.0)[:, None]
        v = (0.5 + 0.5 * np.sin(fc[:, 0] / 37 + fc[:, 1] / 29) * np.sin(fc[:, 0] / 17 - fc[:, 1] / 23))[:, None]
        veg = np.array([0.30, 0.40, 0.20]) * (0.96 + 0.08 * v) + np.array([0.18, 0.12, 0.02]) * np.clip((fc[:, 2:3] + 120) / 200, 0, 1) * 0.0
        high = np.clip((fc[:, 2:3] - (river + 150)) / 250.0, 0.0, 1.0)      # dry causse grass on the plateaus
        veg = veg * (1 - high * 0.5) + np.array([0.58, 0.56, 0.34]) * high * 0.5
        if fine:
            fx, fz = fc[:, 0], fc[:, 1]
            fid = (np.floor(fx / 38 + 2 * np.sin(fz / 70)).astype(int) * 7 + np.floor(fz / 45 + 2 * np.sin(fx / 90)).astype(int) * 13) % 7
            pal = np.array([[0.30, 0.48, 0.18], [0.44, 0.58, 0.24], [0.66, 0.64, 0.30], [0.74, 0.66, 0.40],
                            [0.24, 0.40, 0.16], [0.52, 0.56, 0.22], [0.36, 0.52, 0.22]])
            fld = pal[fid] * (0.93 + 0.14 * v)
            mixf = 1.0 - high * 0.45
            veg = fld * mixf + veg * (1 - mixf)
            steep = (1.0 - n[:, 2])
            forest = ((steep > 0.06) & (np.sin(fx / 45) * np.sin(fz / 38 + 1.0) > -0.2) & (np.abs(fz) > 18))[:, None]
            veg = np.where(forest, np.array([0.12, 0.26, 0.11]) * (0.8 + 0.45 * v), veg)
        rgb = veg * (1 - rock) + np.array([0.60, 0.55, 0.47]) * (0.9 + 0.2 * v) * rock
        wet = ((fc[:, 2] < river) & (np.abs(fc[:, 1]) < 140))
        if fine:
            zc = self._tarn_z(fc[:, 0]); dz = np.abs(fc[:, 1] - zc); lowland = fc[:, 2] < river + 26
            bank = lowland & (dz < 30 + 6 * np.sin(fc[:, 0] / 95)) & ~wet
            wet = wet | (lowland & (dz < 13 + 5 * np.sin(fc[:, 0] / 95)))
            rgb = np.where(bank[:, None], np.array([0.62, 0.58, 0.46]) * (0.9 + 0.2 * v), rgb)
        wet = wet[:, None]
        rgb = np.where(wet, np.array([0.16, 0.40, 0.52]) * (0.92 + 0.16 * v), rgb)
        d = np.hypot(np.maximum(np.maximum(-fc[:, 0], fc[:, 0] - length), 0.0), fc[:, 1])
        fog = (np.clip((d - 320.0) / 520.0, 0.0, 1.0) ** 1.2 * 0.85)[:, None]
        rgb = rgb * (1 - fog) + np.array([0.80, 0.87, 0.94]) * fog
        if fine:
            e = 2.0
            gx = (Hf(fc[:, 0] + e, fc[:, 1]) - Hf(fc[:, 0] - e, fc[:, 1])) / (2 * e); gz = (Hf(fc[:, 0], fc[:, 1] + e) - Hf(fc[:, 0], fc[:, 1] - e)) / (2 * e)
            nn = np.stack([-gx, -gz, np.ones_like(gx)], axis=1); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
            shade = self._face_shade(nn)[:, None]
            hsh = np.modf(np.abs(np.sin(fc[:, 0] * 12.9898 + fc[:, 1] * 78.233) * 43758.5453))[0][:, None]
            rgb = rgb * (0.92 + 0.16 * hsh)
        else:
            shade = self._face_shade(n)[:, None]
        polys.extend(Q); cols.extend(np.column_stack([np.clip(rgb * (0.55 + 0.45 * shade), 0.0, 1.0), np.ones(len(Q))]))


    # ---------------------------------------------------------------------------------------
    #  Scenery detail (grass tufts, conifers) and animated traffic
    # ---------------------------------------------------------------------------------------
    def _scenery(self, polys, cols, supports, length):
        rng = np.random.default_rng(7); Hf = self._Hf; river = self._river_level
        def slope(x, z): return np.hypot(Hf(x + 3, z) - Hf(x - 3, z), Hf(x, z + 3) - Hf(x, z - 3)) / 6.0
        piers = np.array([sx for sx, sy in supports])
        def ok(x, z):
            m = np.ones(len(x), bool)
            m &= ~((Hf(x, z) < river + 1.5) & (np.abs(z) < 150))                    # not in the river
            for px in piers: m &= ~((np.abs(x - px) < 22) & (np.abs(z) < 24))       # not on pier footings
            return m
        # --- grass clumps: three crossed blades each, only within ~260 m of the viaduct ---
        n = 2300
        x = rng.uniform(-250, length + 250, n); z = rng.uniform(-260, 260, n) * rng.uniform(0.15, 1.0, n)
        m = ok(x, z) & (slope(x, z) < 0.55); x, z = x[m], z[m]
        h = Hf(x, z) - 0.15; ht = rng.uniform(1.8, 3.6, len(x)); wd = rng.uniform(0.7, 1.3, len(x))
        g = np.array([0.30, 0.52, 0.16]) * rng.uniform(0.75, 1.3, (len(x), 1))
        for ang in (0.0, np.pi / 2):
            dx, dz = np.cos(ang) * wd, np.sin(ang) * wd
            base0 = np.stack([x - dx, z - dz, h], axis=1); base1 = np.stack([x + dx, z + dz, h], axis=1)
            tip = np.stack([x + 0.15 * dx, z + 0.15 * dz, h + ht], axis=1)
            Q = np.stack([base0, base1, tip, tip], axis=1)
            polys.extend(Q); cols.extend(np.column_stack([np.clip(g * (0.85 + 0.2 * np.cos(ang)), 0, 1), np.ones(len(x))]))
        # --- conifers / holm oaks on the slopes and wooded flanks ---
        n = 900
        x = rng.uniform(-300, length + 300, n); z = rng.uniform(-340, 340, n)
        m = ok(x, z) & (np.abs(z) > 28) & (slope(x, z) > 0.06) & (slope(x, z) < 0.7)
        x, z = x[m], z[m]
        h = Hf(x, z) - 0.3; H0 = rng.uniform(9.0, 19.0, len(x)); R = H0 * rng.uniform(0.22, 0.32, len(x))
        tone = rng.uniform(0.7, 1.25, (len(x), 1))
        for lvl, (zf, rf, c0) in enumerate(((0.0, 1.0, (0.10, 0.27, 0.12)), (0.42, 0.66, (0.13, 0.33, 0.14)))):
            zb = h + H0 * zf; zt = h + H0 * (zf + 0.66 if lvl == 0 else 1.0)
            for k in range(5):
                a0 = 2 * np.pi * k / 5; a1 = 2 * np.pi * (k + 1) / 5
                b0 = np.stack([x + R * rf * np.cos(a0), z + R * rf * np.sin(a0), zb], axis=1)
                b1 = np.stack([x + R * rf * np.cos(a1), z + R * rf * np.sin(a1), zb], axis=1)
                tp = np.stack([x, z, zt], axis=1)
                Q = np.stack([b0, b1, tp, tp], axis=1)
                lit = 0.78 + 0.22 * np.cos((a0 + a1) / 2 - 0.9)
                polys.extend(Q); cols.extend(np.column_stack([np.clip(np.array(c0) * tone * lit, 0, 1), np.ones(len(x))]))
        # trunks as thin quads
        for k in range(2):
            ang = k * np.pi / 2; dx, dz = 0.35 * np.cos(ang), 0.35 * np.sin(ang)
            Q = np.stack([np.stack([x - dx, z - dz, h], 1), np.stack([x + dx, z + dz, h], 1),
                          np.stack([x + dx, z + dz, h + H0 * 0.35], 1), np.stack([x - dx, z - dz, h + H0 * 0.35], 1)], axis=1)
            polys.extend(Q); cols.extend(np.column_stack([np.tile([0.30, 0.20, 0.12], (len(x), 1)), np.ones(len(x))]))

    def _ground_quads(self, pts, width, lift):
        """Ribbon of constant width draped on the terrain along an (x, z) polyline."""
        pts = np.asarray(pts, float); d = np.gradient(pts, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
        nrm = np.stack([-d[:, 1], d[:, 0]], axis=1) * (width / 2.0)
        L = pts + nrm; R = pts - nrm
        def up(P): return np.column_stack([P[:, 0], P[:, 1], self._Hf(P[:, 0], P[:, 1]) + lift])
        l3, r3 = up(L), up(R)
        return np.stack([l3[:-1], l3[1:], r3[1:], r3[:-1]], axis=1)

    def _scenery_extra(self, polys, cols, supports, length):
        rng = np.random.default_rng(23); Hf = self._Hf; river = self._river_level
        tz = self._tarn_z
        def slope(x, z): return np.hypot(Hf(x + 3, z) - Hf(x - 3, z), Hf(x, z + 3) - Hf(x, z - 3)) / 6.0
        piers = np.array([sx for sx, sy in supports])
        def free(x, z):
            m = ~((Hf(x, z) < river + 3.0) & (np.abs(z - tz(x)) < 42))
            for px in piers: m &= ~((np.abs(x - px) < 24) & (np.abs(z) < 26))
            return m & (np.abs(z) > 24)
        # --- roads draped on the ground: valley road along the Tarn and a hairpin up the northern flank ---
        xr = np.arange(-850.0, length + 850.0, 12.0)
        for off, wd, col in ((52.0, 7.0, (0.30, 0.30, 0.32)), (-60.0, 5.0, (0.36, 0.34, 0.31))):
            Q = self._ground_quads(np.stack([xr, tz(xr) + off + 9 * np.sin(xr / 130.0)], 1), wd, 0.35)
            self._emit(polys, cols, Q, np.array(col), two_sided=True)
        t = np.linspace(0.0, 1.0, 140)
        hx = 1180.0 + 70.0 * np.sin(t * 15.0); hz = 90.0 + 330.0 * t
        self._emit(polys, cols, self._ground_quads(np.stack([hx, hz], 1), 5.5, 0.35), np.array([0.34, 0.32, 0.30]), two_sided=True)
        # --- villages: whitewashed walls, terracotta gable roofs ---
        def houses(cx, cz, n, rad, rot):
            a = rng.uniform(0, 2 * np.pi, n * 3); r = rad * np.sqrt(rng.uniform(0, 1, n * 3))
            x = cx + r * np.cos(a); z = cz + r * np.sin(a)
            m = free(x, z) & (slope(x, z) < 0.22); x, z = x[m][:n], z[m][:n]
            k = len(x)
            if k == 0: return
            w = rng.uniform(7, 13, k); dd = rng.uniform(6, 9, k); wh = rng.uniform(4.0, 6.5, k); rh = rng.uniform(2.2, 3.4, k)
            th = rot + rng.choice([0.0, np.pi / 2], k) + rng.normal(0, 0.06, k)
            h = Hf(x, z) - 0.4
            c, sn = np.cos(th), np.sin(th)
            def W(lx, lz, hh):
                return np.stack([x + lx * c - lz * sn, z + lx * sn + lz * c, h + hh], axis=1)
            z0 = np.zeros(k)
            corners = [(-w / 2, -dd / 2), (w / 2, -dd / 2), (w / 2, dd / 2), (-w / 2, dd / 2)]
            centre = np.stack([x, z, h + wh / 2], axis=1)
            wall = np.stack([np.array([0.95, 0.93, 0.86]), np.array([0.90, 0.84, 0.72]), np.array([0.97, 0.96, 0.92]), np.array([0.82, 0.76, 0.66])])[rng.integers(0, 4, k)]
            for i in range(4):
                (ax_, az_), (bx_, bz_) = corners[i], corners[(i + 1) % 4]
                self._emit(polys, cols, np.stack([W(ax_, az_, 0 * z0), W(bx_, bz_, 0 * z0), W(bx_, bz_, wh), W(ax_, az_, wh)], axis=1), wall, centre)
            roof = np.stack([np.array([0.72, 0.30, 0.18]), np.array([0.62, 0.26, 0.17]), np.array([0.78, 0.36, 0.22])])[rng.integers(0, 3, k)]
            rc = np.stack([x, z, h + wh + rh], axis=1) - np.stack([0 * x, 0 * x, np.full(k, 6.0)], axis=1)
            ov = 0.6
            self._emit(polys, cols, np.stack([W(-w / 2 - ov, -dd / 2 - ov, wh), W(w / 2 + ov, -dd / 2 - ov, wh), W(w / 2 + ov, 0 * z0, wh + rh), W(-w / 2 - ov, 0 * z0, wh + rh)], axis=1), roof, rc)
            self._emit(polys, cols, np.stack([W(-w / 2 - ov, dd / 2 + ov, wh), W(w / 2 + ov, dd / 2 + ov, wh), W(w / 2 + ov, 0 * z0, wh + rh), W(-w / 2 - ov, 0 * z0, wh + rh)], axis=1), roof, rc)
            for sg in (-1, 1):
                self._emit(polys, cols, np.stack([W(sg * w / 2, -dd / 2, wh), W(sg * w / 2, dd / 2, wh), W(sg * w / 2, 0 * z0, wh + rh), W(sg * w / 2, 0 * z0, wh + rh)], axis=1), wall, centre)
        houses(1260.0, 215.0, 150, 120.0, 0.35)      # Millau-side town on the valley floor
        houses(2340.0, 135.0, 55, 70.0, 0.1)         # plateau village
        houses(130.0, -150.0, 45, 65.0, 0.0)         # hamlet at the north abutment
        houses(720.0, -170.0, 28, 50.0, 0.5)
        houses(1710.0, 175.0, 22, 45.0, 0.2)
        # --- broadleaf trees in the fields and poplars along the Tarn ---
        n = 900
        x = rng.uniform(-300, length + 300, n); z = rng.uniform(-300, 300, n)
        m = free(x, z) & (slope(x, z) < 0.3); x, z = x[m], z[m]
        h = Hf(x, z) - 0.2; R = rng.uniform(3.5, 6.5, len(x)); Hh = R * rng.uniform(1.8, 2.5, len(x))
        tone = rng.uniform(0.75, 1.25, (len(x), 1))
        for band, (zf, rr, c0) in enumerate(((0.35, 0.8, (0.20, 0.40, 0.14)), (0.6, 0.55, (0.26, 0.48, 0.18)))):
            for k in range(6):
                a0 = 2 * np.pi * k / 6; a1 = 2 * np.pi * (k + 1) / 6
                zb = h + Hh * zf * 0.65; zt = h + Hh * (zf + 0.45)
                b0 = np.stack([x + R * rr * np.cos(a0), z + R * rr * np.sin(a0), zb], 1); b1 = np.stack([x + R * rr * np.cos(a1), z + R * rr * np.sin(a1), zb], 1)
                t0 = np.stack([x + R * rr * 0.45 * np.cos(a0), z + R * rr * 0.45 * np.sin(a0), zt], 1); t1 = np.stack([x + R * rr * 0.45 * np.cos(a1), z + R * rr * 0.45 * np.sin(a1), zt], 1)
                lit = 0.78 + 0.22 * np.cos((a0 + a1) / 2 - 0.9)
                polys.extend(np.stack([b0, b1, t1, t0], 1)); cols.extend(np.column_stack([np.clip(np.array(c0) * tone * lit, 0, 1), np.ones(len(x))]))
        xp = np.arange(-650.0, length + 650.0, 15.0)
        for side in (-1, 1):
            zp = tz(xp) + side * 24.0 + rng.normal(0, 2.0, len(xp)); xq = xp + rng.normal(0, 3.0, len(xp))
            ok_ = free(xq, zp) | (np.abs(zp - tz(xq)) < 80); xq, zp = xq[ok_], zp[ok_]
            hq = Hf(xq, zp) - 0.2; Rq = 2.2; Hp = rng.uniform(16, 24, len(xq))
            for k in range(5):
                a0 = 2 * np.pi * k / 5; a1 = 2 * np.pi * (k + 1) / 5
                b0 = np.stack([xq + Rq * np.cos(a0), zp + Rq * np.sin(a0), hq + 3], 1); b1 = np.stack([xq + Rq * np.cos(a1), zp + Rq * np.sin(a1), hq + 3], 1)
                tp = np.stack([xq, zp, hq + Hp], 1)
                polys.extend(np.stack([b0, b1, tp, tp], 1)); cols.extend(np.column_stack([np.tile(np.array([0.16, 0.36, 0.14]) * (0.8 + 0.2 * np.cos(a0)), (len(xq), 1)), np.ones(len(xq))]))
        # --- shadows of deck and piers, projected along the sun onto the terrain ---
        S = self._SUN / np.linalg.norm(self._SUN)
        def shadow(P):
            P = np.asarray(P, float); k = (P[:, 2] - Hf(P[:, 0], P[:, 1])) / S[2]
            for _ in range(5):
                Q = P - k[:, None] * S; k = (P[:, 2] - Hf(Q[:, 0], Q[:, 1])) / S[2]
            Q = P - k[:, None] * S; Q[:, 2] = Hf(Q[:, 0], Q[:, 1]) + 0.7
            return Q
        xs_ = np.arange(0.0, length + 1.0, 20.0); yd = -MILLAU_SLOPE * xs_
        for zl in (-1.0, 1.0):
            pass
        sl = shadow(np.stack([xs_, np.full_like(xs_, -16.0), yd], 1)); sr = shadow(np.stack([xs_, np.full_like(xs_, 16.0), yd - 4.2], 1))
        polys.extend(np.stack([sl[:-1], sl[1:], sr[1:], sr[:-1]], 1)); cols.extend(np.tile([0.02, 0.05, 0.02, 0.38], (len(xs_) - 1, 1)))
        for px, by in supports:
            if by > -MILLAU_SLOPE * px - 25.0: continue
            hs = np.linspace(by, -MILLAU_SLOPE * px, 6)
            a = shadow(np.stack([np.full(6, px), np.full(6, -8.0), hs], 1)); b = shadow(np.stack([np.full(6, px), np.full(6, 8.0), hs], 1))
            polys.extend(np.stack([a[:-1], a[1:], b[1:], b[:-1]], 1)); cols.extend(np.tile([0.02, 0.05, 0.02, 0.38], (5, 1)))

    # vehicle boxes in (travel, lateral, up) metres:  (u0, u1, l0, l1, h0, h1, role)
    _VEH = {'car':   [(-2.25, 2.25, -0.90, 0.90, 0.30, 0.95, 'body'), (-1.15, 1.05, -0.80, 0.80, 0.95, 1.45, 'glass'),
                      (-1.85, 1.85, -0.80, 0.80, 0.00, 0.32, 'under'), (-2.28, -2.25, -0.75, 0.75, 0.55, 0.72, 'tail'), (2.25, 2.28, -0.75, 0.75, 0.55, 0.70, 'head')],
            'van':   [(-2.80, 2.80, -1.00, 1.00, 0.35, 2.15, 'body'), (1.60, 2.80, -0.92, 0.92, 0.95, 1.65, 'glass'),
                      (-2.30, 2.30, -0.90, 0.90, 0.00, 0.37, 'under'), (-2.83, -2.80, -0.85, 0.85, 0.60, 0.80, 'tail'), (2.80, 2.83, -0.85, 0.85, 0.55, 0.75, 'head')],
            'truck': [(-13.0, 3.00, -1.25, 1.25, 0.75, 3.30, 'trailer'), (3.30, 5.60, -1.20, 1.20, 0.65, 2.70, 'cab'),
                      (-12.0, 5.20, -1.10, 1.10, 0.00, 0.80, 'under'), (-13.03, -13.0, -1.05, 1.05, 0.90, 1.10, 'tail'), (5.60, 5.63, -1.00, 1.00, 0.85, 1.05, 'head'),
                      (3.30, 5.60, -1.20, 1.20, 2.70, 2.85, 'cabroof')]}
    _CAR_COL = [(0.93, 0.93, 0.94), (0.75, 0.77, 0.80), (0.10, 0.10, 0.12), (0.78, 0.10, 0.10), (0.12, 0.26, 0.62),
                (0.95, 0.80, 0.10), (0.35, 0.38, 0.42), (0.16, 0.45, 0.28), (0.85, 0.85, 0.82)]
    _FACE_N = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float)

    def _build_cars(self, length):
        rng = np.random.default_rng(11)
        veh = []                                                   # (x0, dir, lateral, speed, kind, colour)
        lanes = [(-4.4, +1, 31.0), (-9.4, +1, 24.0), (4.4, -1, 31.0), (9.4, -1, 24.0)]
        for zc, dr, spd in lanes:
            x = rng.uniform(0, 70)
            while x < length:
                r = rng.random(); slow = abs(zc) > 7
                kind = 'truck' if (slow and r < 0.38) else ('van' if r < 0.50 else 'car')
                veh.append((x, dr, zc, spd * (1.0 + rng.uniform(-0.03, 0.03)), kind, self._CAR_COL[rng.integers(len(self._CAR_COL))], rng.random()))
                x += rng.uniform(55, 150) if kind != 'truck' else rng.uniform(80, 170)
        nv = len(veh); self._veh = veh
        U, Lz, Up, Col, VI, veh_idx = [], [], [], [], [], []
        face_u = [(1, 0), (0, 0), None, None, None, None]
        for (x0, dr, zc, spd, kind, col, rr) in veh:
            fu, fl, fh, fc = [], [], [], []
            for (u0, u1, l0, l1, h0, h1, role) in self._VEH[kind]:
                # 6 faces of the box, vertices ordered around each face
                F = [[(u1, l0, h0), (u1, l1, h0), (u1, l1, h1), (u1, l0, h1)], [(u0, l0, h0), (u0, l1, h0), (u0, l1, h1), (u0, l0, h1)],
                     [(u0, l1, h0), (u1, l1, h0), (u1, l1, h1), (u0, l1, h1)], [(u0, l0, h0), (u1, l0, h0), (u1, l0, h1), (u0, l0, h1)],
                     [(u0, l0, h1), (u1, l0, h1), (u1, l1, h1), (u0, l1, h1)], [(u0, l0, h0), (u1, l0, h0), (u1, l1, h0), (u0, l1, h0)]]
                rgb = {'body': np.array(col), 'glass': np.array([0.20, 0.28, 0.36]), 'trailer': np.array([0.90, 0.91, 0.92]) if rr < 0.6 else np.array([0.20, 0.38, 0.70]),
                       'cab': np.array([0.80, 0.12, 0.10]) if rr < 0.5 else np.array([0.12, 0.30, 0.62]),
                       'under': np.array([0.05, 0.05, 0.06]), 'tail': np.array([0.95, 0.12, 0.10]), 'head': np.array([0.98, 0.95, 0.75]),
                       'cabroof': np.array([0.85, 0.86, 0.88])}[role]
                for fi, face in enumerate(F):
                    a = np.array(face, float); fu.append(a[:, 0]); fl.append(a[:, 1]); fh.append(a[:, 2])
                    nrm = self._FACE_N[fi].copy(); nrm[0] *= dr                      # travel direction -> world x
                    nplot = np.array([nrm[0], nrm[1], nrm[2]])
                    sh = float(self._face_shade(nplot[None, :])[0])
                    c = rgb * (0.9 if (fi == 4 and role == 'glass') else 1.0)
                    fc.append(np.r_[np.clip(c * sh, 0, 1), 1.0])
            U.extend(fu); Lz.extend(fl); Up.extend(fh); Col.extend(fc); VI.extend([len(veh_idx)] * len(fu)); veh_idx.append(1)
        self._cU = np.array(U); self._cL = np.array(Lz); self._cH = np.array(Up); self._cC = np.array(Col); self._cvi = np.array(VI)   # flat per-face arrays
        self._cx0 = np.array([v[0] for v in veh])
        self._cdir = np.array([v[1] for v in veh], float); self._clat = np.array([v[2] for v in veh]); self._cspd = np.array([v[3] for v in veh])
        self._clen = length
    TRAFFIC_SPEEDUP = 2.5

    def _car_verts(self, t):
        L = self._clen + 40.0
        xc = (self._cx0 + self._cdir * self._cspd * self.TRAFFIC_SPEEDUP * t) % L - 20.0       # wraps beyond the abutments
        vi = self._cvi
        X = xc[vi][:, None] + self._cdir[vi][:, None] * self._cU
        Zl = self._clat[vi][:, None] + self._cL
        yc = -MILLAU_SLOPE * xc
        drv = getattr(self, '_drv', None)
        if drv is not None:                                                                        # driver view: keep vehicles out of the lens
            near = (xc > drv[0] - 14.0) & (xc < drv[0] + 22.0) & (np.abs(self._clat - drv[1]) < 6.0)
            yc = np.where(near, yc - 500.0, yc)
        Y = yc[vi][:, None] + 0.06 + self._cH
        V = np.stack([X, Zl, Y], axis=-1)                                                          # (faces, 4, 3)
        return V.reshape(-1, 4, 3)

    # ---------------------------------------------------------------------------------------
    #  Millau-specific geometry (dimensions from the published drawings)
    # ---------------------------------------------------------------------------------------
    @staticmethod
    def _pz(d):
        """Transverse (across-bridge) pier width at depth d below the deck: 27 m at the base of P2 -> 10 m at the deck."""
        return 10.0 + 17.0 * min(max(d / 244.8, 0.0), 1.3)

    def _pier_info(self, mem):
        piers = []
        mast = {}
        for a, b in mem.get('pylon', []):
            k = round(float(a[0]), 1)
            lo, hi = mast.get(k, (None, None))
            for p in (a, b):
                if lo is None or p[2] < lo[2]: lo = p
                if hi is None or p[2] > hi[2]: hi = p
            mast[k] = (lo, hi)
        for a, b in mem.get('pier', []):
            x = float(a[0]); yd = millau_deck_y(x)
            piers.append(dict(x=x, base=a, fork=b, yd=yd, H=yd - a[2], df=yd - b[2], mast=mast.get(round(x, 1))))
        return piers

    def _pier_parts(self, P):
        """(shaft, legs, cap, piles) of one pier as plain geometry specs."""
        x = P['x']; yb = P['base'][2]; yf = P['fork'][2]; yd = P['yd']; pz = self._pz
        shaft = (np.array([x, 0.0, yb]), np.array([x, 0.0, yf]), (17.0, pz(P['H'])), (13.0, pz(P['df'])))
        legs = [(np.array([x + s * 3.4, 0.0, yf]), np.array([x + s * 5.75, 0.0, yd - 2.0]), (6.4, pz(P['df'])), (4.5, pz(2.0))) for s in (-1, 1)]
        cap = (18.0, pz(P['H']) + 1.0, 3.5)
        px, pzz = cap[0] / 2 - 3.2, cap[1] / 2 - 3.2
        piles = [(x + sx * px, sz * pzz) for sx in (-1, 1) for sz in (-1, 1)]
        return shaft, legs, cap, piles

    def _mast_parts(self, P):
        if not P['mast']: return [], None
        lo, hi = P['mast']; x = P['x']
        legs = [(np.array([x + s * 5.75, 0.0, lo[2]]), np.array([x + s * 0.8, 0.0, hi[2]]), (4.5, 10.1), (1.8, 2.4)) for s in (-1, 1)]
        spire = (np.array([x, 0.0, hi[2] - 1.0]), np.array([x, 0.0, hi[2] + 11.0]), (1.8, 2.2), (0.35, 0.35))
        return legs, spire

    @staticmethod
    def _box_rings(pA, pB, dA, dB):
        pA = np.asarray(pA, float); pB = np.asarray(pB, float)
        u = (pB - pA) / np.linalg.norm(pB - pA)
        a, b = MplCanvas._frame(u)
        def ring(p, d):
            return np.array([p - a * d[0] / 2 - b * d[1] / 2, p + a * d[0] / 2 - b * d[1] / 2,
                             p + a * d[0] / 2 + b * d[1] / 2, p - a * d[0] / 2 + b * d[1] / 2])
        return ring(pA, dA), ring(pB, dB)

    def _box_wire(self, segs, pA, pB, dA, dB, rings=0):
        RA, RB = self._box_rings(pA, pB, dA, dB)
        for i in range(4): segs.append([RA[i], RB[i]])
        for t in np.linspace(0.0, 1.0, rings + 2):
            R = RA + (RB - RA) * t
            for i in range(4): segs.append([R[i], R[(i + 1) % 4]])

    def _cylinder(self, polys, cols, c, z0, z1, r, rgb, n=12):
        th = np.linspace(0, 2 * np.pi, n, endpoint=False); j = (np.arange(n) + 1) % n
        X = c[0] + r * np.cos(th); Y = c[1] + r * np.sin(th)
        lo = np.column_stack([X, Y, np.full(n, z0)]); hi = np.column_stack([X, Y, np.full(n, z1)])
        Q = np.stack([lo, lo[j], hi[j], hi], axis=1)
        self._emit(polys, cols, Q, rgb, np.array([c[0], c[1], (z0 + z1) / 2.0]))

    def _deck_nodes(self, St, f):
        """Cross-section nodes of the 32 m x 4.2 m steel box girder (drawing: 2.2 m wings, V-shaped bottom)."""
        def N(z, dy): return St + np.array([0.0, z * f, dy])
        return dict(TL=N(-16, -0.45), Wl=N(-13.8, 0.0), Il=N(-2, 0.0), Ir=N(2, 0.0), Wr=N(13.8, 0.0), TR=N(16, -0.45),
                    Bwl=N(-13.8, -0.9), Bml=N(-7.9, -2.55), Bcl=N(-2, -4.2), Bcr=N(2, -4.2), Bmr=N(7.9, -2.55), Bwr=N(13.8, -0.9))

    # ---------------------------------------------------------------------------------------
    def _draw_steel(self, ax, res, pcoord, mem, piers):
        """Steel only, drawn as a see-through framework: deck truss, masts, stays and the
        reinforcement cages hidden inside the concrete piers, pile caps and piles."""
        S = {k: [] for k in ('chord', 'frame', 'diag', 'rv', 'rh', 'cable', 'mast', 'tend', 'ghost')}
        deck = mem.get('deck', [])
        f = MILLAU_DECK_W / 2.0 / 16.0
        if deck:
            St = np.array([a for a, b in deck] + [deck[-1][1]], float); K = len(St)
            Nn = self._deck_nodes(St, f)
            fr = [('TL', 'Wl'), ('Wl', 'Il'), ('Il', 'Ir'), ('Ir', 'Wr'), ('Wr', 'TR'),
                  ('Bwl', 'Bml'), ('Bml', 'Bcl'), ('Bcl', 'Bcr'), ('Bcr', 'Bmr'), ('Bmr', 'Bwr'),
                  ('Wl', 'Bwl'), ('Il', 'Bcl'), ('Ir', 'Bcr'), ('Wr', 'Bwr'),
                  ('Wl', 'Bml'), ('Bml', 'Il'), ('Ir', 'Bmr'), ('Bmr', 'Wr'), ('Il', 'Bcr'), ('Ir', 'Bcl'), ('TL', 'Bwl'), ('TR', 'Bwr')]
            for a, b in fr: S['frame'].append(np.stack([Nn[a], Nn[b]], axis=1))
            for k in ('TL', 'Wl', 'Il', 'Ir', 'Wr', 'TR', 'Bwl', 'Bml', 'Bcl', 'Bcr', 'Bmr', 'Bwr'):
                S['chord'].append(np.stack([Nn[k][:-1], Nn[k][1:]], axis=1))
            ev = (np.arange(K - 1) % 2 == 0)[:, None]
            for t, bt in (('Il', 'Bcl'), ('Ir', 'Bcr'), ('Wl', 'Bml'), ('Wr', 'Bmr')):
                A = np.where(ev, Nn[t][:-1], Nn[bt][:-1]); B = np.where(ev, Nn[bt][1:], Nn[t][1:])
                S['diag'].append(np.stack([A, B], axis=1))
        for P in piers:
            x = P['x']; yb = P['base'][2]; yf = P['fork'][2]; yd = P['yd']; pz = self._pz
            shaft, legs, cap, piles = self._pier_parts(P)
            (_, _, dA, dB) = shaft
            # unit-square perimeter points for the bar layout
            def perim(nx, nz):
                pts = [(sx, s) for s in (-1, 1) for sx in np.linspace(-1, 1, nx)]
                pts += [(s, sz) for s in (-1, 1) for sz in np.linspace(-1, 1, nz)[1:-1]]
                return pts
            for ins in (0.9, 2.7):                                  # outer + inner layer of the hollow box wall
                for sx, sz in perim(9, 7):
                    A = (x + sx * (dA[0] / 2 - ins), sz * (dA[1] / 2 - ins), yb - 3.0)
                    B = (x + sx * (dB[0] / 2 - ins), sz * (dB[1] / 2 - ins), yf)
                    S['rv'].append([A, B])
                nh = max(3, int((yf - yb) / 12.0))
                for t in np.linspace(0.0, 1.0, nh + 1):
                    hx = (dA[0] + (dB[0] - dA[0]) * t) / 2 - ins; hz = (dA[1] + (dB[1] - dA[1]) * t) / 2 - ins; y = yb + (yf - yb) * t
                    c = [(x - hx, -hz, y), (x + hx, -hz, y), (x + hx, hz, y), (x - hx, hz, y)]
                    for i in range(4): S['rh'].append([c[i], c[(i + 1) % 4]])
            for (c0, c1, d0, d1) in legs:                          # the two flexible shafts
                for ins in (0.7,):
                    for sx, sz in perim(3, 5):
                        A = c0 + np.array([sx * (d0[0] / 2 - ins), sz * (d0[1] / 2 - ins), 0.0])
                        B = c1 + np.array([sx * (d1[0] / 2 - ins), sz * (d1[1] / 2 - ins), 0.0])
                        S['rv'].append([A, B])
                    nh = max(2, int(np.linalg.norm(c1 - c0) / 10.0))
                    for t in np.linspace(0.0, 1.0, nh + 1):
                        c = c0 + (c1 - c0) * t; hx = (d0[0] + (d1[0] - d0[0]) * t) / 2 - ins; hz = (d0[1] + (d1[1] - d0[1]) * t) / 2 - ins
                        q = [c + [-hx, -hz, 0], c + [hx, -hz, 0], c + [hx, hz, 0], c + [-hx, hz, 0]]
                        for i in range(4): S['rh'].append([q[i], q[(i + 1) % 4]])
                for zt in (-2.5, 2.5):                              # vertical prestressing tendons tying the deck down
                    S['tend'].append([c1 + [0.0, zt, 0.0], c0 + (c1 - c0) * 0.15 + [0.0, zt, 0.0]])
            cx, cz, ct = cap                                        # pile cap: two reinforcing mats
            for lvl in (yb - 3.0, yb - 0.6):
                for zp in np.arange(-cz / 2 + 0.8, cz / 2 - 0.7, 1.6):
                    S['rv'].append([(x - cx / 2 + 0.6, zp, lvl), (x + cx / 2 - 0.6, zp, lvl)])
                for xp in np.arange(-cx / 2 + 0.8, cx / 2 - 0.7, 1.6):
                    S['rh'].append([(x + xp, -cz / 2 + 0.6, lvl), (x + xp, cz / 2 - 0.6, lvl)])
            for (px, pz_) in piles:                                 # bored piles, 5 m dia, 12 m long
                th = np.linspace(0, 2 * np.pi, 11)
                for a in th[:-1]:
                    S['rv'].append([(px + 2.1 * np.cos(a), pz_ + 2.1 * np.sin(a), yb - 15.5), (px + 2.1 * np.cos(a), pz_ + 2.1 * np.sin(a), yb - 1.0)])
                for y in np.arange(yb - 15.0, yb - 3.4, 1.7):
                    for i in range(10):
                        S['rh'].append([(px + 2.1 * np.cos(th[i]), pz_ + 2.1 * np.sin(th[i]), y), (px + 2.1 * np.cos(th[i + 1]), pz_ + 2.1 * np.sin(th[i + 1]), y)])
            # concrete outline (ghost) so the cages read as sitting inside the piers
            self._box_wire(S['ghost'], shaft[0], shaft[1], shaft[2], shaft[3], 0)
            for (c0, c1, d0, d1) in legs: self._box_wire(S['ghost'], c0, c1, d0, d1, 0)
            self._box_wire(S['ghost'], (x, 0.0, yb), (x, 0.0, yb - cap[2]), (cap[0], cap[1]), (cap[0], cap[1]), 0)
            mlegs, spire = self._mast_parts(P)
            for (c0, c1, d0, d1) in mlegs: self._box_wire(S['mast'], c0, c1, d0, d1, 6)
            if spire is not None: self._box_wire(S['mast'], *spire, 0)
        for a, b in mem.get('cable', []): S['cable'].append([a, b])

        def add(key, color, lw, alpha=1.0):
            arr = S[key]
            if not arr: return
            arr = np.concatenate([np.asarray(a, float).reshape(-1, 2, 3) for a in arr], axis=0)
            ax.add_collection3d(Line3DCollection(arr, colors=color, linewidths=lw, alpha=alpha))
        add('ghost', '#B7BDC7', 0.7, 0.8)
        add('frame', '#D9825C', 1.0); add('diag', '#B4C2D8', 0.9); add('chord', '#CBD6E6', 1.7)
        add('rv', '#F59A4B', 0.55); add('rh', '#7B97FF', 0.5); add('tend', '#FFD24A', 1.5)
        add('mast', '#F2F6FF', 1.3); add('cable', '#FFFFFF', 1.0)
        if deck:                                                    # see-through road plate for orientation
            P0, P1 = St[:-1], St[1:]; hw = MILLAU_DECK_W / 2.0
            L0 = P0 + [0, -hw, 0]; R0 = P0 + [0, hw, 0]; L1 = P1 + [0, -hw, 0]; R1 = P1 + [0, hw, 0]
            polys, cols = [], []
            self._emit(polys, cols, np.stack([L0, R0, R1, L1], axis=1), np.array([0.20, 0.21, 0.23]), two_sided=True, alpha=0.22)
            coll = ClipPoly3D(polys, facecolors=cols, edgecolors='none')
            ax.add_collection3d(coll)

    # ---------------------------------------------------------------------------------------
    def _wire_add(self, A, B, w, rgb):
        """CAD wireframe mode: members are collected as real lines (open, see-through, zoom-independent)."""
        key = (tuple(np.round(np.asarray(rgb, float), 3)), round(float(np.clip(w * 2.6, 0.5, 2.8)), 2))
        self._wire.setdefault(key, []).append((np.asarray(A, float).reshape(-1, 3), np.asarray(B, float).reshape(-1, 3)))

    def _tubes(self, polys, cols, A, B, w, rgb):
        """Many square steel tubes A[i]->B[i] (4 long faces each), vectorised."""
        if getattr(self, '_wire', None) is not None: self._wire_add(A, B, w, rgb); return
        A = np.asarray(A, float).reshape(-1, 3); B = np.asarray(B, float).reshape(-1, 3)
        u = B - A; L = np.linalg.norm(u, axis=1, keepdims=True)
        ok = L[:, 0] > 1e-6
        if not ok.any(): return
        A, B, u, L = A[ok], B[ok], u[ok], L[ok]; u = u / L
        ref = np.where((np.abs(u[:, 0]) > 0.95)[:, None], np.array([0.0, 1.0, 0.0]), np.array([1.0, 0.0, 0.0]))
        a = ref - (ref * u).sum(1, keepdims=True) * u; a /= np.linalg.norm(a, axis=1, keepdims=True)
        b = np.cross(u, a); h = w / 2.0
        sg = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], float)
        off = h * (sg[None, :, 0:1] * a[:, None, :] + sg[None, :, 1:2] * b[:, None, :])
        RA = A[:, None, :] + off; RB = B[:, None, :] + off
        idx = np.arange(4); j = (idx + 1) % 4
        Q = np.stack([RA[:, idx], RA[:, j], RB[:, j], RB[:, idx]], axis=2)
        fc = Q.mean(axis=2)
        centre = A[:, None, :] + u[:, None, :] * ((fc - A[:, None, :]) * u[:, None, :]).sum(-1, keepdims=True)
        self._emit(polys, cols, Q.reshape(-1, 4, 3), rgb, centre.reshape(-1, 3))

    def _ribbons(self, polys, cols, A, B, w, rgb, cross=True, alpha=1.0):
        """Thin bars/wires A[i]->B[i] drawn as one or two crossed flat strips."""
        if getattr(self, '_wire', None) is not None: self._wire_add(A, B, w, rgb); return
        A = np.asarray(A, float).reshape(-1, 3); B = np.asarray(B, float).reshape(-1, 3)
        u = B - A; L = np.linalg.norm(u, axis=1, keepdims=True); ok = L[:, 0] > 1e-6
        if not ok.any(): return
        A, B, u, L = A[ok], B[ok], u[ok], L[ok]; u = u / L
        ref = np.where((np.abs(u[:, 0]) > 0.95)[:, None], np.array([0.0, 1.0, 0.0]), np.array([1.0, 0.0, 0.0]))
        e1 = ref - (ref * u).sum(1, keepdims=True) * u; e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
        h = w / 2.0
        Q = [np.stack([A + e1 * h, B + e1 * h, B - e1 * h, A - e1 * h], axis=1)]
        if cross:
            e2 = np.cross(u, e1)
            Q.append(np.stack([A + e2 * h, B + e2 * h, B - e2 * h, A - e2 * h], axis=1))
        self._emit(polys, cols, np.concatenate(Q, axis=0), rgb, two_sided=True, alpha=alpha)

    def _cylinder(self, polys, cols, p0, p1, r, rgb, nseg=10, alpha=1.0):
        t = np.linspace(0, 2 * np.pi, nseg, endpoint=False)
        ring = np.stack([np.cos(t) * r, np.sin(t) * r, np.zeros_like(t)], axis=1)
        A = np.asarray(p0, float) + ring; B = np.asarray(p1, float) + ring
        idx = np.arange(nseg); j = (idx + 1) % nseg
        Q = np.stack([A[idx], A[j], B[j], B[idx]], axis=1)
        centre = np.tile((np.asarray(p0, float) + np.asarray(p1, float)) / 2, (nseg, 1))
        centre[:, 2] = (Q.mean(axis=1))[:, 2]
        self._emit(polys, cols, Q, rgb, centre, alpha=alpha)

    def _cage(self, polys, cols, pA, pB, dimA, dimB, cover, nx, nz, hoop_every, bar_rgb, hoop_rgb, bar_w=0.45, hoop_w=0.35):
        """Reinforcement cage inside a tapered box: perimeter bars + rectangular hoops."""
        pA = np.asarray(pA, float); pB = np.asarray(pB, float)
        L = float(np.linalg.norm(pB - pA))
        if L < 1e-6: return
        u = (pB - pA) / L; a, b = self._frame(u)
        pts = []
        for k in range(nx): v = -0.5 + k / nx; pts += [(v, -0.5), (-v, 0.5)]
        for k in range(nz): v = -0.5 + k / nz; pts += [(0.5, v), (-0.5, -v)]
        pts = np.array(pts)
        def ring(p, d): return p + (pts[:, 0:1] * (d[0] - 2 * cover)) * a + (pts[:, 1:2] * (d[1] - 2 * cover)) * b
        self._ribbons(polys, cols, ring(pA, dimA), ring(pB, dimB), bar_w, bar_rgb)
        nh = int(L // hoop_every)
        c4 = np.array([(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)])
        HA, HB = [], []
        for k in range(1, nh + 1):
            t = k / (nh + 1.0); p = pA + u * L * t
            d = (dimA[0] + (dimB[0] - dimA[0]) * t, dimA[1] + (dimB[1] - dimA[1]) * t)
            r4 = p + (c4[:, 0:1] * (d[0] - 2 * cover)) * a + (c4[:, 1:2] * (d[1] - 2 * cover)) * b
            HA.append(r4); HB.append(np.roll(r4, -1, axis=0))
        if HA: self._ribbons(polys, cols, np.vstack(HA), np.vstack(HB), hoop_w, hoop_rgb, cross=False)

    def _lattice(self, polys, cols, pA, pB, dimA, dimB, panel, rgb, brace_rgb, w=0.4):
        """Steel lattice tower segment: 4 corner chords, square diaphragms, one diagonal per face and panel."""
        pA = np.asarray(pA, float); pB = np.asarray(pB, float)
        L = float(np.linalg.norm(pB - pA))
        if L < 1e-6: return
        u = (pB - pA) / L; a, b = self._frame(u)
        n = max(2, int(round(L / panel)))
        c4 = np.array([(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)])
        lv = []
        for k in range(n + 1):
            t = k / n; p = pA + u * L * t
            d = (dimA[0] + (dimB[0] - dimA[0]) * t, dimA[1] + (dimB[1] - dimA[1]) * t)
            lv.append(p + (c4[:, 0:1] * d[0] * 0.86) * a + (c4[:, 1:2] * d[1] * 0.86) * b)
        lv = np.array(lv)                                           # (n+1, 4, 3)
        self._ribbons(polys, cols, lv[:-1].reshape(-1, 3), lv[1:].reshape(-1, 3), w, rgb)            # corner chords
        self._ribbons(polys, cols, lv.reshape(-1, 3), np.roll(lv, -1, axis=1).reshape(-1, 3), w * 0.8, rgb, cross=False)  # diaphragms
        j = np.roll(np.arange(4), -1)
        dA, dB = [], []
        for k in range(n):
            flip = k % 2
            for f in range(4):
                if flip: dA.append(lv[k, f]); dB.append(lv[k + 1, j[f]])
                else:    dA.append(lv[k, j[f]]); dB.append(lv[k + 1, f])
        self._ribbons(polys, cols, np.array(dA), np.array(dB), w * 0.7, brace_rgb, cross=False)

    def _pier_inner_frames(self, polys, cols, xp, H, rgb):
        """Red lattice frames standing inside the hollow shaft (inner formwork steelwork). Drawing only, not analysed."""
        df, zf = millau_pier_dims(H); yd = millau_deck_y(xp)
        (hx0, hz0), (hx1, hz1) = millau_shaft_half(0.0, zf), millau_shaft_half(1.0, zf)
        for s_ in (-1.0, 1.0):
            for fz in (-0.30, 0.30):
                pA = (xp + s_ * 0.5 * (FORK_IN_X + hx0), fz * hz0, yd - H)                       # render coords (x, across, up)
                pB = (xp + s_ * 0.5 * (FORK_IN_X + hx1), fz * hz1, yd - df)
                self._lattice(polys, cols, pA, pB, (1.5, 2.4), (1.5, 2.4), 5.0, rgb, rgb, w=0.22)

    def _pier_rebar(self, polys, cols, xp, H, bar_rgb, hoop_rgb, pier='P?'):
        """Wall reinforcement of the two shaft cells: outer + inner layer of vertical bars and hoops. Drawing only."""
        df, zf = millau_pier_dims(H); yd = millau_deck_y(xp)
        def hexagon(t, s_, d):                                   # d = inset of the layer from the outer cage
            hx, hz = millau_shaft_half(t, zf)
            xm, a = s_ * 0.5 * (FORK_IN_X + hx), 0.5 * (hx - FORK_IN_X) - d
            zc = hz - LEG_CHAMFER - 0.5 * d
            y = yd - H + (H - df) * t
            return np.array([(xp + xm + px, pz, y) for px, pz in ((a, -zc), (a, zc), (0.0, hz - d), (-a, zc), (-a, -zc), (0.0, -(hz - d)))])
        levels = np.linspace(0.0, 1.0, max(3, int(round((H - df) / 3.0))) + 1)
        def register(a, b, ident, kind, where):
            self._bars.append((a, b, ident, [f"{ident}  ·  {kind}", f"Pier {pier}, {where}", f"Length {np.linalg.norm(b - a):.2f} m",
                                             "results"]))
        for s_ in (-1, 1):
            cell = 'cell A (toward start)' if s_ < 0 else 'cell B (toward end)'
            for d in (0.0, 0.7):
                layer = 'outer layer' if d == 0.0 else 'inner layer'
                tag = f"{pier}-{'A' if s_ < 0 else 'B'}-{'O' if d == 0.0 else 'I'}"
                lo, hi = hexagon(0.0, s_, d), hexagon(1.0, s_, d)
                A, B = [], []
                for q in range(6):
                    q1 = (q + 1) % 6
                    n = max(1, int(round(np.linalg.norm(lo[q1] - lo[q]) / 1.2)))     # about 1.2 m between drawn bars
                    for f in np.arange(n) / n:
                        A.append(lo[q] + (lo[q1] - lo[q]) * f); B.append(hi[q] + (hi[q1] - hi[q]) * f)
                self._ribbons(polys, cols, np.array(A), np.array(B), 0.12, bar_rgb, cross=False)
                for i_, (a_, b_) in enumerate(zip(A, B), 1):
                    register(a_, b_, f"{tag}-V{i_:02d}", 'vertical bar', f"{cell}, {layer}")
                R = np.array([hexagon(t, s_, d) for t in levels])
                self._ribbons(polys, cols, R.reshape(-1, 3), np.roll(R, -1, axis=1).reshape(-1, 3), 0.10, hoop_rgb, cross=False)
                for k_, ring in enumerate(R, 1):
                    height = levels[k_ - 1] * (H - df)
                    for q in range(6):
                        register(ring[q], ring[(q + 1) % 6], f"{tag}-H{k_:02d}.{q + 1}", 'hoop side',
                                 f"{cell}, {layer}, {height:.1f} m above base")

    def _leg_rebar(self, polys, cols, xp, H, bar_rgb, hoop_rgb, pier='P?'):
        """Wall reinforcement of the two hexagonal legs above the fork: outer + inner layer of vertical bars and hoops,
        same layout as the shaft cells so the cage runs unbroken from the foundation to the box girder. Drawing only."""
        df, zf = millau_pier_dims(H)
        yd = millau_deck_y(xp)
        def hexagon(s_, d, u):                                   # d = inset from the outer cage, u = 0 at the fork .. 1 at the girder
            hx, hz = millau_shaft_half(1.0, zf)                  # bottom ring = top ring of the shaft cell, so bars run on unbroken
            xm, a = s_ * 0.5 * (FORK_IN_X + hx), 0.5 * (hx - FORK_IN_X) - d
            zc = hz - LEG_CHAMFER - 0.5 * d; yf = yd - df
            bo = [(xp + xm + px, pz, yf) for px, pz in ((a, -zc), (a, zc), (0.0, hz - d), (-a, zc), (-a, -zc), (0.0, -(hz - d)))]
            _, to = millau_leg_hex(xp, s_, H, -d)
            return np.array([[bo[q][0] + (to[q][0] - bo[q][0]) * u, bo[q][1] + (to[q][2] - bo[q][1]) * u,
                              bo[q][2] + (to[q][1] - bo[q][2]) * u] for q in range(6)])      # render coords (x, across, up)
        levels = np.linspace(0.0, 1.0, max(3, int(round(df / 3.0))) + 1)
        def register(a, b, ident, kind, where):
            self._bars.append((a, b, ident, [f"{ident}  \u00b7  {kind}", f"Pier {pier}, {where}", f"Length {np.linalg.norm(b - a):.2f} m",
                                             "results"]))
        for s_ in (-1, 1):
            leg = 'leg A (toward start)' if s_ < 0 else 'leg B (toward end)'
            for d in (0.0, 0.7):
                layer = 'outer layer' if d == 0.0 else 'inner layer'
                tag = f"{pier}-L{'A' if s_ < 0 else 'B'}-{'O' if d == 0.0 else 'I'}"
                lo, hi = hexagon(s_, d, 0.0), hexagon(s_, d, 1.0)
                A, B = [], []
                for q in range(6):
                    q1 = (q + 1) % 6
                    n = max(1, int(round(np.linalg.norm(lo[q1] - lo[q]) / 1.2)))
                    for f in np.arange(n) / n:
                        A.append(lo[q] + (lo[q1] - lo[q]) * f); B.append(hi[q] + (hi[q1] - hi[q]) * f)
                self._ribbons(polys, cols, np.array(A), np.array(B), 0.12, bar_rgb, cross=False)
                for i_, (a_, b_) in enumerate(zip(A, B), 1):
                    register(a_, b_, f"{tag}-V{i_:02d}", 'vertical bar', f"{leg}, {layer}")
                R = np.array([hexagon(s_, d, u) for u in levels])
                self._ribbons(polys, cols, R.reshape(-1, 3), np.roll(R, -1, axis=1).reshape(-1, 3), 0.10, hoop_rgb, cross=False)
                for k_, ring in enumerate(R, 1):
                    height = levels[k_ - 1] * df
                    for q in range(6):
                        register(ring[q], ring[(q + 1) % 6], f"{tag}-H{k_:02d}.{q + 1}", 'hoop side',
                                 f"{leg}, {layer}, {height:.1f} m above the fork")

    def _draw_solid(self, ax, res, pcoord):
        mode = self.render_mode
        key = (mode, len(pcoord), round(float(sum(c[0] + 2.0 * c[1] + 3.0 * c[2] for c in pcoord.values())), 2))
        hit = self._scene_cache.get(key)
        if hit is not None:                                       # scene geometry unchanged: reuse the built collections
            for a in hit['arts']:
                try: ax.add_collection3d(a, autolim=False)
                except TypeError: ax.add_collection3d(a)
            self._coll_full, self._coll_lite = hit['full'], hit['lite']; self._cars_art = None
            if self._coll_full is not None:
                self._coll_full.set_visible(not self._fast); self._coll_lite.set_visible(self._fast)
            ax.computed_zorder = hit['czo']; self._wire = None
            self._bars = hit['bars']
            self._fast_hide += [a for a in hit['arts'] if getattr(a, '_fast_thin', False)]
            if hit['cars_len'] is not None: self._make_cars_artist(ax, hit['cars_len'])
            return
        _DECK_SUB = {'deck_edge', 'deck_cross', 'deck_chord', 'deck_web', 'deck_diag'}; _PYL_SUB = {'pylon_chord', 'pylon_brace'}
        want = {'full': {'deck', 'pylon', 'cable', 'pier', 'pier_leg', 'pier_brace'},
                'steel': {'deck', 'pylon', 'cable', 'pier', 'pier_leg', 'pier_brace'} | _DECK_SUB | _PYL_SUB,
                'st_deck': {'deck'} | _DECK_SUB, 'st_pier': {'pier', 'pier_leg', 'pier_brace'}, 'st_cable': {'cable'}, 'st_pylon': {'pylon'} | _PYL_SUB,
                'concrete': {'pier', 'pier_leg', 'pier_brace'}}[mode]
        steelish = mode in ('steel', 'st_deck', 'st_pier', 'st_cable', 'st_pylon')
        STEEL = np.array([0.62, 0.74, 0.92]); OXIDE = np.array([0.98, 0.62, 0.30]); MAST = np.array([0.98, 0.98, 1.00])
        self._wire = {} if steelish else None
        CONC = np.array([0.72, 0.70, 0.66]);  CABLE = np.array([0.98, 0.98, 0.97]); UNDER = np.array([0.88, 0.89, 0.90])
        REBAR = np.array([0.98, 0.50, 0.16]); HOOP = np.array([0.62, 0.55, 1.00]); TENDON = np.array([1.00, 0.85, 0.20])
        dk = millau_deck_y
        polys, cols = [], []
        mem = {t: [] for t in want}
        for m in res['members']:
            if m['type'] in want:
                mem[m['type']].append((np.array(pcoord[str(m['i'])], float), np.array(pcoord[str(m['j'])], float)))
        _sx = list(MILLAU_PIER_X) + [0.0, MILLAU_LENGTH]
        supports = sorted({(min(_sx, key=lambda q: abs(q - float(pcoord[str(n)][0]))), round(float(pcoord[str(n)][2]), 3)) for n in res['support_nodes']})
        length = max((p[0] for p in pcoord.values()), default=1.0)
        if mode == 'full':
            self._terrain(polys, cols, supports, length)

        hw = MILLAU_DECK_W / 2.0; f = hw / 16.0
        deck = mem.get('deck', [])
        if deck:
            St = np.array([a for a, b in deck] + [deck[-1][1]], float)          # spine stations (X, 0, Y)
        n_lite = len(polys)
        if deck and mode == 'full':
            # --- closed aerofoil box girder: flat road deck, shallow V underside -----------------
            top = [(-16, 0), (-14.2, 0), (-1.2, 0), (1.2, 0), (14.2, 0), (16, 0)]
            under = [(16, -0.35), (15, -0.85), (13, -1.15), (2, -4.2), (-2, -4.2), (-13, -1.15), (-15, -0.85), (-16, -0.35)]
            prof = np.array(top + under, float) * [f, 1.0]
            def rings(P):
                R = np.zeros((len(P), len(prof), 3))
                R[:, :, 0] = P[:, 0:1]; R[:, :, 1] = P[:, 1:2] + prof[None, :, 0]; R[:, :, 2] = P[:, 2:3] + prof[None, :, 1]
                return R
            A = rings(St[:-1]); B = rings(St[1:])
            idx = np.arange(len(prof)); j = (idx + 1) % len(prof)
            Q = np.stack([A[:, idx], A[:, j], B[:, j], B[:, idx]], axis=2).reshape(-1, 4, 3)
            centre = np.repeat((A.mean(axis=1) + B.mean(axis=1)) / 2.0, len(prof), axis=0)
            asphalt = np.array([0.20, 0.21, 0.23]); verge = np.array([0.80, 0.80, 0.78]); med = np.array([0.88, 0.88, 0.84])
            face_rgb = np.array([verge, asphalt, med, asphalt, verge] + [UNDER] * (len(prof) - 5))
            self._emit(polys, cols, Q, np.tile(face_rgb, (len(A), 1)), centre)
            for sd in (-1.0, 1.0):                         # transparent louvred wind screens
                zc = sd * hw * 0.975
                P0 = St[:-1].copy(); P1 = St[1:].copy(); P0[:, 1] = zc; P1[:, 1] = zc
                up = np.array([0.0, 0.0, 3.2])
                self._emit(polys, cols, np.stack([P0, P1, P1 + up, P0 + up], axis=1), np.array([0.80, 0.90, 0.97]), two_sided=True, alpha=0.22)
                rl = np.array([0.0, 0.0, 0.3])
                self._emit(polys, cols, np.stack([P0 + up - rl, P1 + up - rl, P1 + up, P0 + up], axis=1), np.array([0.97, 0.97, 0.97]), two_sided=True)
                Pp = St[::2].copy(); Pp[:, 1] = zc; dx = np.array([0.18, 0.0, 0.0])
                self._emit(polys, cols, np.stack([Pp - dx, Pp + dx, Pp + dx + up, Pp - dx + up], axis=1), np.array([0.97, 0.97, 0.97]), two_sided=True)
            self._strip_a = len(polys)
            # --- road furniture: edge lines, dashed lane dividers, median barriers ---
            Lx = float(St[-1, 0]); yv = lambda xx: -MILLAU_SLOPE * xx + 0.035
            def strip(z0, wlin, xa, xb):
                a = np.stack([xa, np.full_like(xa, z0 - wlin / 2), yv(xa)], 1); b = np.stack([xb, np.full_like(xb, z0 - wlin / 2), yv(xb)], 1)
                c = np.stack([xb, np.full_like(xb, z0 + wlin / 2), yv(xb)], 1); d = np.stack([xa, np.full_like(xa, z0 + wlin / 2), yv(xa)], 1)
                return np.stack([a, b, c, d], 1)
            white = np.array([0.95, 0.95, 0.92])
            xe = St[:, 0]
            for sd in (-1.0, 1.0):
                for zl in (2.2, 12.6):
                    self._emit(polys, cols, strip(sd * zl, 0.22, xe[:-1], xe[1:]), white, two_sided=True)
                xd = np.arange(2.0, Lx - 6.0, 12.0)
                self._emit(polys, cols, strip(sd * 7.0, 0.20, xd, xd + 4.0), white, two_sided=True)
                zc = sd * 1.35; up = np.array([0.0, 0.0, 0.85])
                P0 = St[:-1].copy(); P1 = St[1:].copy(); P0[:, 1] = zc; P1[:, 1] = zc
                self._emit(polys, cols, np.stack([P0, P1, P1 + up, P0 + up], axis=1), np.array([0.80, 0.80, 0.78]), two_sided=True)
            self._strip_b = len(polys)
        elif deck and steelish:
            # --- open steel box-truss girder after the drawings: Warren trusses in the web planes,
            #     cross-frames at every panel, plan bracing and the orthotropic deck stringers ----
            # the REAL model members, so every bar drawn here is solved, coloured by results and clickable
            for t, w_, rgb_ in (('deck', 1.0, STEEL), ('deck_edge', 0.8, STEEL), ('deck_chord', 0.8, STEEL), ('deck_cross', 0.5, OXIDE),
                                ('deck_web', 0.35, OXIDE), ('deck_diag', 0.35, OXIDE)):
                lst = mem.get(t, [])
                if lst: self._ribbons(polys, cols, np.vstack([x for x, y in lst]), np.vstack([y for x, y in lst]), w_, rgb_)
            P0 = St[:-1]; P1 = St[1:]
            L0 = P0 + np.array([0.0, -hw, 0.0]); R0 = P0 + np.array([0.0, hw, 0.0])
            L1 = P1 + np.array([0.0, -hw, 0.0]); R1 = P1 + np.array([0.0, hw, 0.0])
            self._emit(polys, cols, np.stack([L0, R0, R1, L1], axis=1), np.array([0.20, 0.21, 0.23]), two_sided=True, alpha=0.18)

        # --- concrete piers (after the design drawing): 17 x 27 m base, 10 m wide at the deck,
        #     one box shaft that splits into two flexible shafts over the last 90 m -----------
        ghost = steelish; calpha = 0.07 if ghost else 1.0
        if mode in ('full', 'steel', 'st_pier', 'concrete'):
            for xp_, Hh_ in zip(MILLAU_PIER_X, MILLAU_PIER_H):
                df_, zf_ = millau_pier_dims(Hh_)
                a = np.array([xp_, 0.0, dk(xp_) - Hh_]); b = np.array([xp_, 0.0, dk(xp_) - df_])
                lo_ = millau_shaft_ring(0.0, zf_, PIER_COVER); hi_ = millau_shaft_ring(1.0, zf_, PIER_COVER)
                for ids in (SHAFT_HALVES[1], SHAFT_HALVES[-1]):                    # two cells, open gap between them
                    self._prism(polys, cols, [(xp_ + lo_[q][0], lo_[q][1], a[2]) for q in ids],
                                [(xp_ + hi_[q][0], hi_[q][1], b[2]) for q in ids], CONC, alpha=calpha)
                cap0 = a - np.array([0.0, 0.0, 3.5])
                self._tapered_box(polys, cols, cap0, a, (18.0, 27.0), (18.0, 27.0), CONC * 0.92, alpha=calpha)
                pile_xy = [(a[0] + sx * 4.0, sy * 9.5) for sx in (-1, 1) for sy in (-1, 1)]
                for px, py in pile_xy:
                    self._cylinder(polys, cols, (px, py, a[2] - 3.5 - 12.0), (px, py, a[2] - 3.5), 2.5, CONC * 0.85, 12, alpha=calpha)
                if steelish: self._pier_inner_frames(polys, cols, xp_, Hh_, np.array([0.93, 0.24, 0.12]))
                if steelish: self._pier_rebar(polys, cols, xp_, Hh_, np.array([0.72, 0.42, 0.22]), np.array([0.58, 0.36, 0.24]),
                                              pier=f"P{MILLAU_PIER_X.index(xp_) + 1}")
                if steelish: self._leg_rebar(polys, cols, xp_, Hh_, np.array([0.72, 0.42, 0.22]), np.array([0.58, 0.36, 0.24]),
                                             pier=f"P{MILLAU_PIER_X.index(xp_) + 1}")
                if steelish:                                    # foundation reinforcement (decorative); the shaft and legs are drawn from their real members
                    gx = np.linspace(-8.2, 8.2, 6); gz = np.linspace(-12.6, 12.6, 9)
                    for zl in (a[2] - 3.0, a[2] - 0.6):
                        self._ribbons(polys, cols, [(a[0] - 8.6, z, zl) for z in gz], [(a[0] + 8.6, z, zl) for z in gz], 0.45, REBAR)
                        self._ribbons(polys, cols, [(a[0] + x, -13.0, zl + 0.3) for x in gx], [(a[0] + x, 13.0, zl + 0.3) for x in gx], 0.45, HOOP)
                    for px, py in pile_xy:
                        pb = np.array([px, py, a[2] - 3.5 - 12.0]); pt = np.array([px, py, a[2] - 2.0])
                        ang = np.linspace(0, 2 * np.pi, 8, endpoint=False); rr = 2.0
                        self._ribbons(polys, cols, [pb + np.array([np.cos(t) * rr, np.sin(t) * rr, 0]) for t in ang], [pt + np.array([np.cos(t) * rr, np.sin(t) * rr, 0]) for t in ang], 0.4, REBAR)
                        HA, HB = [], []
                        for zl in (a[2] - 14.0, a[2] - 9.0, a[2] - 4.5):
                            ring = [np.array([px + np.cos(t) * rr, py + np.sin(t) * rr, zl]) for t in ang]
                            HA += ring; HB += ring[1:] + ring[:1]
                        self._ribbons(polys, cols, HA, HB, 0.3, HOOP, cross=False)
                for sg in (-1, 1):                              # the two hexagonal legs, concrete outline = cage hexagon + cover
                    bv, tv = millau_leg_hex(xp_, sg, Hh_, PIER_COVER)
                    self._prism(polys, cols, [(v[0], v[2], v[1]) for v in bv], [(v[0], v[2], v[1]) for v in tv], CONC, alpha=calpha)

        # --- white steel pylons: inverted V up to the first anchorage, single mast above ----
        def mast_dims(p):
            t = float(np.clip((p[2] - dk(p[0])) / MILLAU_MAST_H, 0.0, 1.0))
            return (3.2 - 1.6 * t, 3.5 - 1.7 * t)
        tops = {}
        for a, b in mem.get('pylon', []):
            if a[2] - dk(a[0]) < 1.0:
                for sg in (-1.0, 1.0):
                    pa = np.array([a[0] + sg * 6.0, 0.0, dk(a[0] + sg * 6.0)]); pb = np.array([b[0] + sg * 0.9, 0.0, b[2]])
                    self._tapered_box(polys, cols, pa, pb, (4.0, 3.6), (1.8, 3.5), MAST, alpha=0.10 if steelish else 1.0)
            else:
                self._tapered_box(polys, cols, a, b, mast_dims(a), mast_dims(b), MAST, alpha=0.10 if steelish else 1.0)
            k = round(float(b[0]), 1)
            if k not in tops or b[2] > tops[k][2]: tops[k] = b
        for tp in tops.values():
            self._tapered_box(polys, cols, tp, tp + np.array([0.0, 0.0, 11.0]), (1.6, 1.6), (0.35, 0.35), MAST)

        if steelish:
            for t, w_, rgb_ in (('pylon', 0.6, STEEL), ('pylon_chord', 0.5, STEEL), ('pylon_brace', 0.3, OXIDE), ('pier', 0.7, REBAR), ('pier_leg', 0.6, REBAR), ('pier_brace', 0.25, HOOP)):
                lst = mem.get(t, [])
                if lst: self._ribbons(polys, cols, np.vstack([x for x, y in lst]), np.vstack([y for x, y in lst]), w_, rgb_)
        # --- stay cables: two crossed ribbons so they read from any angle ------------------
        self._cab_a = len(polys)
        Qc = []
        ey = np.array([0.0, 1.0, 0.0]); hwc = 0.17
        for a, b in mem.get('cable', []):
            u = b - a; L = np.linalg.norm(u)
            if L < 1e-6: continue
            u /= L; e2 = np.cross(u, ey); e2 /= (np.linalg.norm(e2) or 1.0)
            for e in (ey, e2):
                Qc.append([a + e * hwc, b + e * hwc, b - e * hwc, a - e * hwc])
        if Qc: self._emit(polys, cols, np.array(Qc), CABLE, two_sided=True)
        # anchor pylons on the median: every stay terminates in a visible white anchor sleeve standing on the deck
        seen_anc = set()
        for a, b in mem.get('cable', []):
            lo = a if a[2] < b[2] else b
            kk = round(float(lo[0]), 1)
            if kk in seen_anc: continue
            seen_anc.add(kk)
            self._tapered_box(polys, cols, lo + np.array([0.0, 0.0, -0.2]), lo + np.array([0.0, 0.0, 2.6]), (1.1, 1.1), (0.5, 0.5), MAST)
        self._cab_b = len(polys)

        self._coll_lite = self._coll_full = None; self._cars_art = None
        def mk(P, C):
            return ClipPoly3D(P, facecolors=C, edgecolors='none', linewidths=0, antialiaseds=False)
        arts = []; cars_len = None
        if mode == 'full':
            fp, fcl = [], []
            self._terrain(fp, fcl, supports, length, fine=True); nT = len(fp)
            self._scenery(fp, fcl, supports, length); self._scenery_extra(fp, fcl, supports, length)
            tp, tc = [], []; self._terrain(tp, tc, supports, length, fine=True, nx=56)      # lite view: coarser mesh, same colours, no vegetation/houses
            sa, sb = getattr(self, '_strip_a', len(polys)), getattr(self, '_strip_b', len(polys))
            ca, cb = getattr(self, '_cab_a', len(polys)), getattr(self, '_cab_b', len(polys))
            rest_p = polys[sb:ca] + polys[cb:]; rest_c = cols[sb:ca] + cols[cb:]               # everything except stays/anchors
            lp = tp + polys[n_lite:sa] + rest_p; lc_ = tc + cols[n_lite:sa] + rest_c
            fp += polys[n_lite:ca] + polys[cb:]; fcl += cols[n_lite:ca] + cols[cb:]
            cf = mk(fp, fcl); cl = mk(lp, lc_); cc3 = mk(polys[ca:cb], cols[ca:cb]); arts += [cf, cl, cc3]
            for cc in (cf, cl): cc.set_zorder(1)
            cc3.set_zorder(2)                                                                  # stays always drawn over the deck/terrain (depth sort put them under the road)
            for cc in (cf, cl, cc3):
                try: ax.add_collection3d(cc, autolim=False)
                except TypeError: ax.add_collection3d(cc)
            cf.set_visible(not self._fast); cl.set_visible(self._fast)
            self._coll_full, self._coll_lite = cf, cl
            if deck:
                cars_len = float(St[-1, 0]); self._make_cars_artist(ax, cars_len)
            coll = cf
        else:
            coll = ClipPoly3D(polys, facecolors=cols, edgecolors=cols, linewidths=0.25)
            try: ax.add_collection3d(coll, autolim=False)
            except TypeError: ax.add_collection3d(coll)
            arts.append(coll)
        if self._wire:
            ax.computed_zorder = False                      # wires always drawn over the shells -> see-through CAD look
            coll.set_zorder(1)
            for (rgb, lw), lst in self._wire.items():
                segs = np.stack([np.vstack([a for a, b in lst]), np.vstack([b for a, b in lst])], axis=1)
                lc = FastLine3D(segs, colors=[rgb + (1.0,)], linewidths=lw)
                lc.set_zorder(5); ax.add_collection3d(lc); arts.append(lc)
                if lw < 0.75: lc._fast_thin = True
        else:
            ax.computed_zorder = (mode != 'full')
        self._fast_hide += [a for a in arts if getattr(a, '_fast_thin', False)]
        self._scene_cache[key] = {'arts': arts, 'full': self._coll_full, 'lite': self._coll_lite, 'czo': ax.computed_zorder, 'cars_len': cars_len, 'bars': self._bars}
        if len(self._scene_cache) > 6: self._scene_cache.pop(next(iter(self._scene_cache)))
        self._wire = None

    def _make_cars_artist(self, ax, length):
        self._build_cars(length); self._cars_t0 = time.perf_counter()
        art = ClipPoly3D(self._car_verts(0.0), facecolors=self._cC, edgecolors='none', linewidths=0)
        art.set_animated(True)
        try: ax.add_collection3d(art, autolim=False)
        except TypeError: ax.add_collection3d(art)
        self._cars_art = art

    SKY_PAL = {'sky':  ([0.27, 0.49, 0.80], [0.55, 0.74, 0.92], [0.82, 0.89, 0.95]),
               'dark': ([0.09, 0.11, 0.15], [0.16, 0.19, 0.25], [0.26, 0.30, 0.38]),
               'light': ([0.97, 0.97, 0.98], [0.90, 0.91, 0.93], [0.76, 0.78, 0.82])}
    def _set_sky(self, kind):
        # gradient lives in the widget palette: Qt erases with it before blitting the transparent matplotlib buffer (no per-frame cost)
        self.fig.patch.set_alpha(0.0); self.bg.patch.set_alpha(0.0)
        if kind == getattr(self, '_sky_kind', None): return
        self._sky_kind = kind
        top, mid, bot = (QColor(*[int(v * 255) for v in c]) for c in self.SKY_PAL[kind])
        g = QLinearGradient(0, 0, 0, 1)
        try: g.setCoordinateMode(QLinearGradient.CoordinateMode.ObjectBoundingMode)
        except AttributeError: g.setCoordinateMode(QLinearGradient.ObjectBoundingMode)
        g.setColorAt(0.0, top); g.setColorAt(0.55, mid); g.setColorAt(1.0, bot)
        pal = self.palette(); pal.setBrush(QPalette.ColorRole.Window, QBrush(g)); self.setPalette(pal)
        self.update()

    def render(self, res):
        if self._quake is not None: self._quake_teardown('aborted', restore=False)        # a re-render wipes the axes, so the earthquake cannot go on
        self._fast_hide = []
        self._last_res = res
        ax = self.ax
        elev, azim = ax.elev, ax.azim
        self._in_render = True
        ax.clear()
        self._layout(); self._set_angles(elev, azim); self._disable_mpl_mouse(); self._apply_projection()
        for t in self._legend_artists:
            try: t.remove()
            except Exception: pass
        self._legend_artists = []
        ax.set_axis_off(); ax.patch.set_alpha(0.0)

        P = self._p
        pcoord = {k: P(v) for k, v in res['nodes'].items()}
        self._pcoord = pcoord
        solid = self.render_mode != 'lines'
        pn = np.asarray([pcoord[k] for k in sorted(pcoord, key=int)], dtype=float)
        lo, hi = pn.min(axis=0), pn.max(axis=0)
        span = float(max(hi - lo)) or 1.0

        self._set_sky({'full': 'sky', 'concrete': 'light'}.get(self.render_mode, 'dark'))
        self._bars = []
        if solid:
            self._draw_solid(ax, res, pcoord)
        else:
            groups = {t: [] for t in COLOR}
            for m in res['members']:
                groups[m['type']].append((pcoord[str(m['i'])], pcoord[str(m['j'])]))
            widths = {'cable': 0.45, 'deck_edge': 1.0, 'deck_cross': 0.9, 'deck': 2.0, 'deck_chord': 1.4, 'deck_web': 0.6, 'deck_diag': 0.6,
                      'pier': 1.5, 'pier_leg': 1.4, 'pier_brace': 0.7, 'pylon': 1.6, 'pylon_chord': 1.4, 'pylon_brace': 0.6}
            if self.result_view:
                self._draw_results(ax, res, pcoord, span)
            else:
                for t, segs in groups.items():
                    if segs:
                        lc = FastLine3D(segs, colors=COLOR[t], linewidths=widths.get(t, 1.5)); ax.add_collection3d(lc)
                        if t in ('deck_web', 'deck_diag', 'pylon_brace', 'deck_cross', 'pier_brace'): self._fast_hide.append(lc)

        if solid and (self.result_view or self.selected_member): ax.computed_zorder = False     # analysis overlay always above the shells
        if solid and self.result_view: self._draw_results(ax, res, pcoord, span)
        if self.show_deflected or self.show_reactions: self._draw_defl_react(ax, res, pcoord, span)

        # hover data (works in every render mode)
        p1, p2, tips = [], [], []
        for m in res['members']:
            a = pcoord[str(m['i'])]; b = pcoord[str(m['j'])]
            p1.append(a); p2.append(b)
            tips.append(f"<b>{m['name']}</b> &middot; {m['type'].title()}")
        self._n_member_hits = len(p1)                              # entries after this index are reinforcing bars
        for a, b, ident, info in self._bars:
            p1.append(a); p2.append(b)
            tips.append(f"<b>{ident}</b> &middot; {info[0].split('  ·  ')[1].title()}")
        self._hit_p1 = np.asarray(p1, float); self._hit_p2 = np.asarray(p2, float)
        self._hit_tips = tips; self._last_hovered = None
        bar = next((br for br in self._bars if br[2] == self.selected_bar), None) if self.selected_bar else None
        if bar:
            ax.computed_zorder = False
            ax.plot(*np.array([bar[0], bar[1]]).T, color='#FFFF00', linewidth=3.0, zorder=40)

        if not solid:      # white node dots + green support triangles belong to the line diagram only
            ps = np.asarray([pcoord[str(n)] for n in res['support_nodes']], dtype=float)
            ax.scatter(ps[:, 0], ps[:, 1], zs=ps[:, 2], c='#00FF00', s=70, marker='^', edgecolor='#FFFFFF', linewidth=0.7, depthshade=False, zorder=20)

        self._set_bounds(lo, hi)
        self._apply_view()
        if self._auto_fit:
            try:
                self.zoom = self._fit_zoom(ax.elev, ax.azim, self.roll)
                self.center = self._model_centre()
                self._apply_view()
            except Exception: pass

        if (not solid) and self.show_loads and res['load_arrows']:
            la = res['load_arrows']
            keys = [k for k, v in la.items() if np.linalg.norm(v) > 1e-9]
            if keys:
                V = np.asarray([[la[k][0], la[k][2], la[k][1]] for k in keys], float)
                C = np.asarray([pcoord[k] for k in keys], float)
                scale = (span * 0.03) / (np.linalg.norm(V, axis=1).max() or 1.0)
                D = V * scale
                ax.quiver(C[:, 0] - D[:, 0], C[:, 1] - D[:, 1], C[:, 2] - D[:, 2],
                          D[:, 0], D[:, 1], D[:, 2], color='#FF4040', arrow_length_ratio=0.25, linewidth=0.8)

        leg_lines = [f"Load Case: {res['kpi']['load_case']}",
                     f"ΣFy = {res['kpi']['fy_applied']:.3f} {res['labels']['force']}",
                     f"residual = {res['kpi']['residual']:.2e}"]
        for i, txt in enumerate(leg_lines):
            boxed = solid or i == 0
            self._legend_artists.append(self.fig.text(
                0.015, 0.975 - i * 0.055, txt, ha='left', va='top', fontsize=8, color='#FFFFFF',
                weight='bold' if i == 0 else 'normal',
                bbox=dict(boxstyle='round,pad=0.35', facecolor='#2B2B2B' if boxed else 'none', edgecolor='none',
                          alpha=0.85 if solid else 1.0)))
        if self.selected_member:
            mm = next((m for m in res['members'] if m['name'] == self.selected_member), None)
            if mm:
                import matplotlib as _mpl
                p0 = np.asarray(pcoord[str(mm['i'])], float); p1 = np.asarray(pcoord[str(mm['j'])], float)
                nseg = 24; tt = np.linspace(0, 1, nseg + 1)
                pts = p0[None, :] + (p1 - p0)[None, :] * tt[:, None]
                seg = np.stack([pts[:-1], pts[1:]], axis=1)
                cm_ = _mpl.colormaps['cool']                                     # cyan -> magenta, readable on dark and light skies
                core = [cm_((k + 0.5) / nseg) for k in range(nseg)]
                for lw_, al_ in ((11.0, 0.14), (7.5, 0.24)):                       # soft glow under the core line
                    ax.add_collection3d(Line3DCollection(seg, colors=[c_[:3] + (al_,) for c_ in core], linewidths=lw_, zorder=58))
                ax.add_collection3d(Line3DCollection(seg, colors=core, linewidths=3.4, zorder=60))
                ax.add_collection3d(Line3DCollection(seg, colors=[(1, 1, 1, 0.55)] * nseg, linewidths=1.0, zorder=61))
                for q_, c_ in ((p0, cm_(0.0)), (p1, cm_(1.0))):
                    ax.scatter([q_[0]], [q_[1]], [q_[2]], s=46, color=c_, edgecolors='white', linewidths=1.2, depthshade=False, zorder=62)
        if not solid and res.get('materials'):
            mt = "Material:  " + "   ".join(f"{k}" for k in res['materials'])
            self._legend_artists.append(self.fig.text(0.855, 0.975, mt, ha='right', va='top', fontsize=8, color='#FFFFFF',
                bbox=dict(boxstyle='round,pad=0.35', facecolor='#2B2B2B', edgecolor='none', alpha=0.85)))
        self._in_render = False
        self._update_overlay()
        self._bgc = None
        self.draw()
        self._ensure_car_timer()
        self._notify()

def _dialog_shell(parent, title, width=920, height=540):
    dlg = QDialog(parent); dlg.setWindowTitle(title)
    dlg.resize(width, height); dlg.setStyleSheet(STYLESHEET)
    v = QVBoxLayout(dlg); v.setContentsMargins(12, 12, 12, 12); v.setSpacing(8)
    return dlg, v

def _fill_table(tbl, headers, rows):
    tbl.clear(); tbl.setColumnCount(len(headers)); tbl.setHorizontalHeaderLabels(headers); tbl.setRowCount(len(rows))
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            it = QTableWidgetItem(str(val)); it.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter); tbl.setItem(r, c, it)
    tbl.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

def _mk_hint(text):
    l = QLabel(text); l.setObjectName("hint"); return l

class ResultsWindow(QWidget):
    def __init__(self, main, tabs):
        super().__init__(main, Qt.WindowType.Window)
        self.main = main; self.tabs = tabs; self.setWindowTitle("Results — Solver 5"); self.setStyleSheet(STYLESHEET)
        self.resize(1000, 460); self.setMinimumSize(560, 260)
        v = QVBoxLayout(self); v.setContentsMargins(10, 8, 10, 8); v.setSpacing(6)
        head = QHBoxLayout(); head.setSpacing(6)
        self.lbl_case = QLabel("No results yet."); self.lbl_case.setStyleSheet(f"color:{ACCENT}; font-weight:700; font-size:12px;")
        head.addWidget(self.lbl_case); head.addStretch()
        self.search = QLineEdit(); self.search.setPlaceholderText("Filter rows…"); self.search.setClearButtonEnabled(True); self.search.setFixedWidth(210)
        self.search.textChanged.connect(self._apply_filter); head.addWidget(self.search)
        self.btn_copy = QPushButton("Copy"); self.btn_copy.clicked.connect(self.copy_current); head.addWidget(self.btn_copy)
        self.btn_exp = QPushButton("Export Excel…"); self.btn_exp.clicked.connect(main.on_export_csv); head.addWidget(self.btn_exp)
        v.addLayout(head)
        self.empty = QLabel("No results yet. Press F5 (Solve)."); self.empty.setStyleSheet(f"color:{TEXT_MUTED}; font-size:12px; padding:6px 2px;")
        v.addWidget(self.empty); v.addWidget(tabs, 1); tabs.currentChanged.connect(lambda _i: self._apply_filter())
        foot = QHBoxLayout(); self.lbl_rows = QLabel(""); self.lbl_rows.setStyleSheet(f"color:{TEXT_MUTED}; font-size:10px;")
        hint = QLabel("Click a column header to sort · Ctrl+C copies"); hint.setStyleSheet(f"color:{TEXT_MUTED}; font-size:10px;")
        foot.addWidget(self.lbl_rows); foot.addSpacing(14); foot.addWidget(hint); foot.addStretch()
        b = QPushButton("Close"); b.clicked.connect(self.hide); foot.addWidget(b); v.addLayout(foot)
    def current_table(self): return self.tabs.currentWidget()
    def refresh(self):
        r = self.main.last_result; self.lbl_case.setText(f"Load case: {r['kpi']['load_case']}" if r else "No results yet.")
        self.empty.setVisible(not r); self._apply_filter()
    def _apply_filter(self, *_):
        t = self.current_table()
        if t is None: return
        needle = self.search.text().strip().lower(); shown = 0
        for r in range(t.rowCount()):
            hit = (not needle) or any((t.item(r, c) is not None and needle in t.item(r, c).text().lower()) for c in range(t.columnCount()))
            t.setRowHidden(r, not hit); shown += 1 if hit else 0
        total = t.rowCount(); self.lbl_rows.setText(f"{total} rows" if not needle else f"{shown} of {total} rows")
    def copy_current(self):
        t = self.current_table()
        if t is not None: t.copy_to_clipboard(True)
    def showEvent(self, e): super().showEvent(e); self.main._on_results_visibility(True)
    def hideEvent(self, e): super().hideEvent(e); self.main._on_results_visibility(False)

class _FSWindow(QWidget):
    def __init__(self, owner):
        super().__init__(None); self._owner = owner; self.setWindowTitle("Solver 5 - spectator")
    def closeEvent(self, ev):
        if self._owner._fs_win is self: ev.ignore(); self._owner.toggle_fullscreen()
        else: ev.accept()

class MainWindow(QMainWindow):
    def __init__(self, help_bus):
        super().__init__()
        self.help_bus = help_bus; self.setWindowTitle(f"{APP_NAME} — by {APP_AUTHOR}"); self.resize(1600, 980); self.setStyleSheet(STYLESHEET)
        self.model: Optional[StructuralModel] = None; self.load_cases: Dict[str, LoadCase] = {}
        self.combos = {c.id: c for c in build_nscp_combinations()}; self.last_result = None; self._quake_modal = None; self._quake_key = None; self._quake_last = None
        self._build_menu(); self._build_central(); self._build_statusbar(); self._rebuild_model(); self._refresh_case_list(); self._rebuild_explorer()
        help_bus.add_listener(self._on_help)
        from PyQt6.QtGui import QShortcut
        for key, fn in (('F11', self.toggle_fullscreen), ('F10', self.toggle_free_cursor)):
            sc = QShortcut(QKeySequence(key), self); sc.setContext(Qt.ShortcutContext.ApplicationShortcut); sc.activated.connect(fn)
    def _act(self, text, slot=None, shortcut=None, tip=None, checkable=False, checked=False):
        a = QAction(text, self)
        if shortcut: a.setShortcut(QKeySequence(shortcut))
        a.setToolTip(tip or text); a.setProperty("helpText", tip or text)
        if slot: a.triggered.connect(slot)
        a.setCheckable(checkable); a.setChecked(checked); return a
    def _build_menu(self):
        mb = self.menuBar()
        if mb is None: return
        m_file = mb.addMenu("&File")
        if m_file is None: return
        m_file.addAction(self._act("New Model", self.on_new, "Ctrl+N")); m_file.addAction(self._act("Export Results (Excel)…", self.on_export_csv, "Ctrl+E")); m_file.addAction(self._act("Export Line Drawing (AutoCAD DXF)…", self.on_export_dxf, "Ctrl+Shift+D", tip="Every member as a line on layers by material and member type, for AutoCAD (.dxf)"))
        m_file.addSeparator(); m_file.addAction(self._act("Exit", self.close, "Ctrl+Q"))
        m_edit = mb.addMenu("&Edit")
        if m_edit is None: return
        m_edit.addAction(self._act("Reset Member Assignment", self.on_reset_members))
        m_view = mb.addMenu("&View")
        if m_view is None: return
        self.act_grid = self._act("Show Grid", self.on_toggle_grid, "Ctrl+G", checkable=True, checked=False)
        self.act_axes = self._act("Show Global Axes", self.on_toggle_axes, checkable=True, checked=True)
        self.act_loads = self._act("Show Load Arrows", self.on_toggle_loads, checkable=True, checked=True)
        m_view.addAction(self.act_grid); m_view.addAction(self.act_axes); m_view.addAction(self.act_loads)
        m_view.addSeparator(); m_view.addAction(self._act("Zoom In", self.on_zoom_in, "Ctrl+=")); m_view.addAction(self._act("Zoom Out", self.on_zoom_out, "Ctrl+-"))
        m_view.addAction(self._act("Fit Model to Screen", self.on_zoom_reset, "Ctrl+0")); m_view.addSeparator()
        m_view.addAction(self._act("Default (Home) View", self.on_reset_view, "Ctrl+R"))
        m_view.addAction(self._act("Full-screen Spectator Camera", self.toggle_fullscreen, tip="F11: fly through the model with WASD + mouse; F10 frees the cursor"))
        self.act_persp = self._act("Perspective View", lambda c: self.canvas.set_projection('persp' if c else 'ortho'), tip="Perspective vs Ortho", checkable=True, checked=False)
        m_view.addAction(self.act_persp); m_view.addSeparator()
        self.act_sidebar = self._act("Show Left Sidebar", self.toggle_sidebar, "Ctrl+B", checkable=True, checked=True)
        m_view.addAction(self.act_sidebar); m_view.addAction(self._act("Results Window", self._show_results_dialog, "Ctrl+T"))
        m_panels = mb.addMenu("&Panels")
        if m_panels is None: return
        for lbl, slt in (("Members", self._show_members_dialog), ("Nodes", self._show_nodes_dialog), ("Boundary Conditions", self._show_boundary_dialog), ("Load Cases", self._show_load_cases_dialog), ("Combinations", self._show_combinations_dialog), ("Results", self._show_results_dialog)):
            m_panels.addAction(self._act(lbl, slt))
        m_an = mb.addMenu("&Analysis")
        if m_an is None: return
        m_an.addAction(self._act("Solve", self.on_solve, "F5")); m_an.addSeparator()
        m_an.addAction(self._act("Earthquake Simulation…", self.show_quake_bar, "Ctrl+Shift+E", tip="Shake the bridge with a synthetic earthquake and watch how it moves")); m_an.addSeparator()
        m_lc = m_an.addMenu("Load Cases")
        if m_lc is not None:
            for lc in build_millau_load_cases(StructuralModel(geometry=generate_millau_viaduct())).values():
                m_lc.addAction(self._act(f"{lc.id} · {lc.name}", lambda checked=False, i=lc.id: self.select_and_solve(i), tip=lc.description))
        m_cb = m_an.addMenu("NSCP Combinations")
        if m_cb is not None:
            lrfd = m_cb.addMenu("LRFD"); asd = m_cb.addMenu("ASD")
            for c in self.combos.values():
                tgt = lrfd if c.design_method == 'LRFD' else asd
                if tgt is None: continue
                factors = ", ".join(f"{k}×{v:g}" for k, v in c.factors.items())
                tgt.addAction(self._act(f"{c.id} · {c.name}", lambda checked=False, i=c.id: self.select_and_solve(i), tip=f"{c.design_method} — {factors}"))
        m_help = mb.addMenu("&Help")
        if m_help is not None: m_help.addAction(self._act(f"About {APP_NAME}", self.on_about, "F1"))
    def _build_central(self):
        central = QWidget(); self.setCentralWidget(central); outer = QVBoxLayout(central); outer.setContentsMargins(0, 0, 0, 0); outer.setSpacing(0)
        self.help_bar = QLabel("💡  Hover a member for details.  Wheel = zoom · middle-drag = pan · Shift + middle-drag = orbit · double-click middle = zoom extents · click or drag the ViewCube.  Press F5 to solve.")
        self.help_bar.setObjectName("helpBar"); self.help_bar.setFixedHeight(26); outer.addWidget(self.help_bar)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        self.left_panel = self._build_left_sidebar(); splitter.addWidget(self.left_panel); splitter.addWidget(self._build_center_column())
        splitter.setStretchFactor(0, 0); splitter.setStretchFactor(1, 1); splitter.setChildrenCollapsible(False); splitter.setSizes([290, 1200])
        self.splitter = splitter; outer.addWidget(splitter, 1)
        self._results_placed = False; self.results_win = ResultsWindow(self, self.result_tabs)
    def _support_text(self, n):
        d = self.model.support_dofs.get(n)
        if not d: return "Free"
        if len(d) == 6: return "Fixed (all 6 DOF)"
        return "Restrained (" + ",".join(l for l in DOF_LABELS if l in d) + ")"
    def _show_nodes_dialog(self):
        dlg, v = _dialog_shell(self, "Node Coordinates", 720, 460)
        v.addWidget(_mk_hint("Millau Viaduct node coordinates."))
        tbl = QTableWidget(); rows = [[f"N{n}", f"{self.model.nodes[n][0]:.2f}", f"{self.model.nodes[n][1]:.2f}", f"{self.model.nodes[n][2]:.2f}", self._support_text(n)] for n in sorted(self.model.nodes)]
        _fill_table(tbl, ["Node","X (m)","Y (m)","Z (m)","Boundary"], rows); v.addWidget(tbl)
        b = QPushButton("Close"); b.clicked.connect(dlg.accept); v.addWidget(b); dlg.exec()
    def _show_load_cases_dialog(self):
        dlg, v = _dialog_shell(self, "Load Cases", 900, 480); v.addWidget(_mk_hint("Double-click any row to solve."))
        tbl = QTableWidget(); ids = []; rows = []
        for lc in self.load_cases.values(): rows.append([lc.id, lc.name, lc.category, lc.description]); ids.append(lc.id)
        _fill_table(tbl, ["ID","Name","Category","Description"], rows)
        def dbl(r, _c):
            if 0 <= r < len(ids): dlg.accept(); self.select_and_solve(ids[r])
        tbl.cellDoubleClicked.connect(dbl); v.addWidget(tbl)
        row = QHBoxLayout(); row.addStretch()
        b1 = QPushButton("Solve selected"); b1.setProperty("class", "primary")
        b1.clicked.connect(lambda: (dlg.accept(), self.select_and_solve(ids[tbl.currentRow()])) if 0 <= tbl.currentRow() < len(ids) else None)
        b2 = QPushButton("Close"); b2.clicked.connect(dlg.accept); row.addWidget(b1); row.addWidget(b2); v.addLayout(row); dlg.exec()
    def _show_combinations_dialog(self):
        dlg, v = _dialog_shell(self, "NSCP Load Combinations", 900, 560); v.addWidget(_mk_hint("NSCP 2015 combinations. Double-click a row to solve."))
        tbl = QTableWidget(); ids = []; rows = []
        for c in self.combos.values():
            factors = ", ".join(f"{k}×{v:g}" for k, v in c.factors.items()); rows.append([c.id, c.name, c.design_method, factors]); ids.append(c.id)
        _fill_table(tbl, ["ID","Name","Method","Factors"], rows)
        def dbl(r, _c):
            if 0 <= r < len(ids): dlg.accept(); self.select_and_solve(ids[r])
        tbl.cellDoubleClicked.connect(dbl); v.addWidget(tbl)
        row = QHBoxLayout(); row.addStretch()
        b1 = QPushButton("Solve selected"); b1.setProperty("class", "primary")
        b1.clicked.connect(lambda: (dlg.accept(), self.select_and_solve(ids[tbl.currentRow()])) if 0 <= tbl.currentRow() < len(ids) else None)
        b2 = QPushButton("Close"); b2.clicked.connect(dlg.accept); row.addWidget(b1); row.addWidget(b2); v.addLayout(row); dlg.exec()
    def _show_results_dialog(self): self.open_results()
    def _show_members_dialog(self):
        model = self.model
        if model is None: return
        dlg, v = _dialog_shell(self, "Members", 900, 480); v.addWidget(_mk_hint("Members of the Millau Viaduct."))
        tbl = QTableWidget(); rows = []
        for name, (i, j) in model.members.items():
            mtype = model.member_type[name]
            rows.append([name, f"N{i}", f"N{j}", mtype, model.assignment[mtype]['material'], model.assignment[mtype]['section'], f"{model.member_length(name):.2f}", "Yes" if name in model.pinned_members else "No"])
        _fill_table(tbl, ["Member","i","j","Type","Material","Section","Length (m)","Pinned"], rows); v.addWidget(tbl)
        b = QPushButton("Close"); b.clicked.connect(dlg.accept); v.addWidget(b); dlg.exec()
    def _show_boundary_dialog(self):
        dlg, v = _dialog_shell(self, "Boundary Conditions", 720, 420); v.addWidget(_mk_hint("Support conditions at the pier bases."))
        tbl = QTableWidget(); rows = [[f"N{n}", "Pier base" if len(self.model.support_dofs[n]) == 6 else "Abutment"] + ["Fixed" if l in self.model.support_dofs[n] else "Free" for l in DOF_LABELS] for n in self.model.support_nodes]
        _fill_table(tbl, ["Node","Type","UX","UY","UZ","RX","RY","RZ"], rows); v.addWidget(tbl)
        b = QPushButton("Close"); b.clicked.connect(dlg.accept); v.addWidget(b); dlg.exec()
    def _build_left_sidebar(self):
        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setMinimumWidth(250); scroll.setMaximumWidth(480)
        inner = QWidget(); v = QVBoxLayout(inner); v.setContentsMargins(8, 8, 8, 8); v.setSpacing(8)
        card, lay = section_card("Model"); self.lbl_model_info = QLabel("Model info"); self.lbl_model_info.setStyleSheet(f"color:{TEXT}; font-size: 11px;")
        lay.addWidget(self.lbl_model_info); lay.addWidget(QLabel("Millau Viaduct", objectName="mono")); v.addWidget(card)
        card, lay = section_card("Libraries"); self.unit_combo = QComboBox()
        self.unit_combo.addItem("Metric (m, kN, MPa)", 'metric'); self.unit_combo.addItem("Imperial (ft, kip, ksi)", 'imperial')
        self.unit_combo.currentIndexChanged.connect(self.on_unit_changed); lay.addWidget(self.unit_combo); v.addWidget(card)
        card, lay = section_card("Members")
        for kind_label, mat_attr, sec_attr, key in (("Deck", 'mat_column', 'sec_column', 'deck'), ("Pier", 'mat_roof', 'sec_roof', 'pier'), ("Pylon", 'mat_tie', 'sec_tie', 'pylon'), ("Cable", 'mat_cable', 'sec_cable', 'cable')):
            small = QLabel(kind_label); small.setStyleSheet(f"color:{TEXT_MUTED}; font-size:10px; font-weight:600;"); lay.addWidget(small)
            mc = QComboBox(); mc.addItems(MaterialLibrary().keys()); mc.setCurrentText(DEFAULT_ASSIGNMENT[key]['material'])
            mc.currentIndexChanged.connect(self.on_assignment_changed); lay.addWidget(mc); setattr(self, mat_attr, mc)
            sc = QComboBox(); sc.addItems(SectionLibrary().keys()); sc.setCurrentText(DEFAULT_ASSIGNMENT[key]['section'])
            sc.currentIndexChanged.connect(self.on_assignment_changed); lay.addWidget(sc); setattr(self, sec_attr, sc)
        v.addWidget(card)
        card, lay = section_card("Supports"); self.lbl_supports_info = QLabel("Pier bases pinned\n(UX, UY, UZ fixed)"); self.lbl_supports_info.setStyleSheet(f"color:{TEXT}; font-size:11px;")
        lay.addWidget(self.lbl_supports_info); v.addWidget(card)
        card, lay = section_card("Explorer"); lay.addWidget(QLabel("Double-click any item to open.", objectName="hint"))
        self.explorer = QTreeWidget(); self.explorer.setHeaderHidden(True); self.explorer.setIndentation(14); self.explorer.setAnimated(True); self.explorer.setMinimumHeight(190)
        self.explorer.itemDoubleClicked.connect(self._on_explorer_double_click); lay.addWidget(self.explorer); v.addWidget(card)
        v.addStretch(); sep = QFrame(); sep.setFrameShape(QFrame.Shape.HLine); sep.setStyleSheet(f"color: {BORDER}; background: {BORDER}; max-height:1px;"); v.addWidget(sep)
        foot1 = QLabel(APP_AUTHOR, objectName="authorFoot"); foot1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        foot2 = QLabel(f"{APP_NAME} · v5", objectName="authorFoot"); foot2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v.addWidget(foot1); v.addWidget(foot2); scroll.setWidget(inner); return scroll
    def _tool_btn(self, kind, title, body, slot=None, checkable=False):
        b = ToolIconButton(kind, checkable); attach_help(b, title, body)
        if slot is not None: (b.toggled if checkable else b.clicked).connect(slot)
        return b
    @staticmethod
    def _vsep():
        f = QFrame(); f.setFrameShape(QFrame.Shape.VLine); f.setStyleSheet(f"color:{BORDER}; background:{BORDER}; max-width:1px;"); f.setFixedHeight(22); return f
    def _build_center_column(self):
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(8, 6, 8, 8); v.setSpacing(6)
        self.canvas = MplCanvas(); c = self.canvas
        top = QHBoxLayout(); top.setSpacing(2); top.setContentsMargins(0, 0, 0, 0)
        self.btn_zoom_reset = self._tool_btn('fit', "Fit Model to Screen", "Zoom extents", c.zoom_extents)
        self.btn_zoom_in  = self._tool_btn('zoom_in', "Zoom In", "Zoom in", c.zoom_in)
        self.btn_zoom_out = self._tool_btn('zoom_out', "Zoom Out", "Zoom out", c.zoom_out)
        self.btn_pan    = self._tool_btn('pan', "Pan", "Pan", lambda on: c.set_tool('pan' if on else 'select'), True)
        self.btn_rotate = self._tool_btn('rotate', "Rotate (Orbit)", "Rotate", lambda on: c.set_tool('orbit' if on else 'select'), True)
        self.btn_home   = self._tool_btn('home', "Default View", "Home", c.go_home)
        self.btn_persp  = self._tool_btn('persp', "Perspective / Orthographic", "Persp", lambda on: c.set_projection('persp' if on else 'ortho'), True)
        self.btn_results = self._tool_btn('table', "Results Table", "Results", lambda on: self.open_results() if on else self.results_win.hide(), True)
        self.btn_res_disp    = self._tool_btn('disp', "Displacements", "Disp", lambda: self.open_results(0))
        self.btn_res_react   = self._tool_btn('react', "Reactions", "React", lambda: self.open_results(1))
        self.btn_res_forces  = self._tool_btn('forces', "Member End Forces", "Forces", lambda: self.open_results(2))
        self.btn_res_members = self._tool_btn('members', "Members", "Members", lambda: self.open_results(3))
        self.btn_export = self._tool_btn('export', "Export Results", "Export", self.on_export_csv)
        
        # Lines default, Solid Render modes
        self.btn_render_lines = self._tool_btn('fit', "Line Diagram (AutoCAD)", "Default stick diagram", None, True)
        self.btn_render_full  = self._tool_btn('render_full', "Full 3D Render", "Full solid render (Poly3DCollection)", None, True)
        self.btn_render_steel = self._tool_btn('render_steel', "Steel Frame + Cables", "Steel only", None, True)
        self.btn_render_conc  = self._tool_btn('render_concrete', "Concrete Render", "Concrete only", None, True)
        
        self.btn_st_deck   = self._tool_btn('st_deck', "Steel: Deck + Cross Frames", "Only the deck truss girder and its cross frames", None, True)
        self.btn_st_pier   = self._tool_btn('st_pier', "Steel: Pier + Pier Legs", "Only the pier reinforcement, tendons and foundation steel", None, True)
        self.btn_st_cable  = self._tool_btn('st_cable', "Steel: Cables", "Only the stay cables", None, True)
        self.btn_st_pylon  = self._tool_btn('st_pylon', "Steel: Pylon", "Only the pylon steel lattice", None, True)
        self.render_group = QButtonGroup(self); self.render_group.setExclusive(True)
        for _b in (self.btn_render_lines, self.btn_render_full, self.btn_render_steel, self.btn_render_conc, self.btn_st_deck, self.btn_st_pier, self.btn_st_cable, self.btn_st_pylon): self.render_group.addButton(_b)
        self.btn_render_lines.setChecked(True)
        self.btn_render_lines.clicked.connect(lambda: c._set_render_mode('lines'))
        self.btn_render_full.clicked.connect(lambda: c._set_render_mode('full'))
        self.btn_render_steel.clicked.connect(lambda: c._set_render_mode('steel'))
        self.btn_render_conc.clicked.connect(lambda: c._set_render_mode('concrete'))
        self.btn_st_deck.clicked.connect(lambda: c._set_render_mode('st_deck'))
        self.btn_st_pier.clicked.connect(lambda: c._set_render_mode('st_pier'))
        self.btn_st_cable.clicked.connect(lambda: c._set_render_mode('st_cable'))
        self.btn_st_pylon.clicked.connect(lambda: c._set_render_mode('st_pylon'))
        
        for b in (self.btn_zoom_reset, self.btn_zoom_in, self.btn_zoom_out): top.addWidget(b)
        top.addSpacing(4); top.addWidget(self._vsep()); top.addSpacing(4)
        for b in (self.btn_pan, self.btn_rotate, self.btn_home, self.btn_persp): top.addWidget(b)
        top.addSpacing(4); top.addWidget(self._vsep()); top.addSpacing(4)
        for b in (self.btn_results, self.btn_res_disp, self.btn_res_react, self.btn_res_forces, self.btn_res_members, self.btn_export): top.addWidget(b)
        top.addSpacing(4); top.addWidget(self._vsep()); top.addSpacing(4)
        for b in (self.btn_render_lines, self.btn_render_full, self.btn_render_steel, self.btn_render_conc): top.addWidget(b)
        top.addSpacing(4); top.addWidget(self._vsep()); top.addSpacing(4)
        for b in (self.btn_st_deck, self.btn_st_pier, self.btn_st_cable, self.btn_st_pylon): top.addWidget(b)
        top.addSpacing(10); top.addWidget(self._vsep()); top.addSpacing(8)
        
        top.addWidget(QLabel("Load case:", styleSheet=f"color:{TEXT_MUTED};"))
        self.case_combo = QComboBox(); self.case_combo.setMinimumWidth(200); self.case_combo.currentIndexChanged.connect(self.on_case_changed); top.addWidget(self.case_combo, 1)
        top.addSpacing(4); self.btn_solve = QPushButton("▶  Solve (F5)"); self.btn_solve.setProperty("class", "primary"); self.btn_solve.clicked.connect(self.on_solve); top.addWidget(self.btn_solve)
        v.addLayout(top)
        kpi = QHBoxLayout(); kpi.setSpacing(6)
        self.kpi_case = KPICard("📋", "Load Case", "—"); self.kpi_fy_app = KPICard("⬇", "Applied ΣFy", "—"); self.kpi_fy_rea = KPICard("⬆", "Reaction ΣFy", "—"); self.kpi_residual = KPICard("⚖", "Residual", "—"); self.kpi_worst = KPICard("🎯", "Max |disp|", "—")
        for k in (self.kpi_case, self.kpi_fy_app, self.kpi_fy_rea, self.kpi_residual, self.kpi_worst): kpi.addWidget(k)
        v.addLayout(kpi)
        view_frame = QFrame(); view_frame.setObjectName("sectionCard"); vf = QVBoxLayout(view_frame); vf.setContentsMargins(0, 0, 0, 0); vf.setSpacing(0); vf.addWidget(c, 1)
        c.member_pick_cb = self.show_member_report
        c.bar_pick_cb = self.show_bar_report
        bar = QFrame(); bar.setObjectName("resultBar"); bl = QHBoxLayout(bar); bl.setContentsMargins(8, 4, 8, 4); bl.setSpacing(6)
        bar.setStyleSheet(f"QFrame#resultBar{{background:{PANEL_ALT};border-top:1px solid {BORDER};}}"
                          f"QPushButton{{background:{PANEL};border:1px solid {BORDER_DARK};border-radius:4px;padding:4px 12px;color:{TEXT};}}"
                          f"QPushButton:hover{{background:{ACCENT_SOFT};}}QPushButton:checked{{background:{ACCENT};color:#FFFFFF;border-color:{ACCENT};}}")
        bl.addWidget(QLabel("Results:"))
        self._res_btns = {}
        def _mk(label, key, tip):
            b = QPushButton(label); b.setCheckable(True); b.setToolTip(tip); b.setCursor(Qt.CursorShape.PointingHandCursor)
            self._res_btns[key] = b; bl.addWidget(b); return b
        def _to_lines(): pass      # results now overlay every render mode
        def _tog(key, setter):
            def f(on):
                _to_lines(); setter(on)
            self._res_btns[key].toggled.connect(f)
        _mk("Deflected", 'defl', "Show the deflected shape"); _tog('defl', lambda on: c.set_result_view(deflected=on))
        _mk("Reactions", 'react', "Show support reactions"); _tog('react', lambda on: c.set_result_view(reactions=on))
        bl.addSpacing(10)
        for lab, key, tip in (("Axial (N)", 'N', "Axial force, colour-coded"), ("Shear (V)", 'V', "Shear force, colour-coded"),
                              ("Moment (M)", 'M', "Bending moment, colour-coded"), ("Design (UC)", 'UC', "Utilisation ratio (screening check)"),
                              ("Code (NSCP)", 'CODE', "Pass/fail per NSCP 2016: steel members by Ch.5 (AISC 360-10), concrete members by Ch.4 (ACI 318-14): green good, yellow near limit, orange cannot verify, red fail")):
            _mk(lab, key, tip)
        def _pick(key):
            def f(on):
                if on:
                    for k in ('N', 'V', 'M', 'UC', 'CODE'):
                        if k != key and self._res_btns[k].isChecked():
                            self._res_btns[k].blockSignals(True); self._res_btns[k].setChecked(False); self._res_btns[k].blockSignals(False)
                    self.ensure_result_data(need_uc=(key in ('UC', 'CODE')), envelope=c.envelope); c.set_result_view(key=key)
                else:
                    c.set_result_view(key='')
            return f
        for k in ('N', 'V', 'M', 'UC', 'CODE'): self._res_btns[k].toggled.connect(_pick(k))
        bl.addSpacing(10)
        _mk("Contour", 'contour', "Smooth colour gradient along members"); _tog('contour', lambda on: c.set_result_view(contour=on))
        bl.addSpacing(10)
        _mk("Vehicles", 'cars', "Show / hide the animated traffic (Full render)"); self._res_btns['cars'].setChecked(True)
        self._res_btns['cars'].toggled.connect(lambda on: c.set_show_cars(on))
        _mk("Envelope", 'env', "Use the worst value over ALL load cases and combinations"); 
        def _env(on):
            self.ensure_result_data(need_uc=(c.result_view in ('UC', 'CODE')), envelope=on); c.set_result_view(envelope=on)
        self._res_btns['env'].toggled.connect(_env)
        bl.addStretch(1)
        self.btn_quake = QPushButton("🌍  Earthquake"); self.btn_quake.setCheckable(True); self.btn_quake.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_quake.setToolTip("Earthquake simulation: shake the bridge and watch how it moves (Ctrl+Shift+E)"); self.btn_quake.toggled.connect(self.set_quake_bar_visible); bl.addWidget(self.btn_quake)
        fb = QPushButton("Fullscreen (F11)"); fb.setToolTip("Full-screen spectator camera: WASD move, mouse look, Space up, Ctrl down, F10 cursor, F11 exit")
        fb.setCursor(Qt.CursorShape.PointingHandCursor); fb.clicked.connect(self.toggle_fullscreen); bl.addWidget(fb)
        self._build_quake_bar(v)
        vf.addWidget(bar); v.addWidget(view_frame, 1)
        self._view_v = v; self._view_frame = view_frame; self._res_bar = bar; self._fs_win = None
        c.view_listeners.append(self._sync_toolbar)
        self.result_tabs = QTabWidget(); self.result_tabs.setObjectName("resultTabs")
        self.tbl_disp = self._make_table(); self.tbl_react = self._make_table(); self.tbl_forces = self._make_table(); self.tbl_members = self._make_table()
        self.result_tabs.addTab(self.tbl_disp, "Displacements"); self.result_tabs.addTab(self.tbl_react, "Reactions"); self.result_tabs.addTab(self.tbl_forces, "Member End Forces"); self.result_tabs.addTab(self.tbl_members, "Members")
        return w
    def _sync_toolbar(self):
        c = getattr(self, 'canvas', None)
        if c is None or not hasattr(self, 'btn_pan'): return
        states = [(self.btn_pan, c.tool == 'pan'), (self.btn_rotate, c.tool == 'orbit'), (self.btn_persp, c.projection == 'persp')]
        if hasattr(self, 'act_persp'): states.append((self.act_persp, c.projection == 'persp'))
        for b, on in states:
            if b.isChecked() != on: b.blockSignals(True); b.setChecked(on); b.blockSignals(False)
    def _on_results_visibility(self, vis):
        b = getattr(self, 'btn_results', None)
        if b is not None and b.isChecked() != bool(vis): b.blockSignals(True); b.setChecked(bool(vis)); b.blockSignals(False)
    def open_results(self, tab=None):
        w = self.results_win
        if tab is not None: self.result_tabs.setCurrentIndex(int(tab))
        if not w.isVisible():
            if not self._results_placed:
                g = self.frameGeometry(); w.resize(int(g.width() * 0.62), int(g.height() * 0.46)); w.move(g.x() + (g.width() - w.width()) // 2, g.y() + g.height() - w.height() - 46); self._results_placed = True
            w.show()
        w.refresh(); w.raise_(); w.activateWindow()
    def toggle_sidebar(self, show): self.left_panel.setVisible(bool(show))
    def set_view(self, elev, azim): self.canvas.set_camera(elev, azim)
    def _rebuild_explorer(self):
        self.explorer.clear(); root = QTreeWidgetItem(["🗂  Project"]); self.explorer.addTopLevelItem(root); root.setExpanded(True)
        def add(parent, text, action=None):
            it = QTreeWidgetItem([text])
            if action: it.setData(0, Qt.ItemDataRole.UserRole, action)
            parent.addChild(it); it.setExpanded(False); return it
        model = add(root, "🧱  Model"); add(model, f"Members ({len(self.model.members)})", "members"); add(model, f"Nodes ({len(self.model.nodes)})", "nodes"); add(model, "Boundary Conditions", "boundary")
        lc = add(root, "📌  Load Cases"); add(lc, "All Load Cases", "load_cases"); comb = add(root, "🔗  Load Combinations"); add(comb, "All NSCP Combinations", "combinations"); res = add(root, "📈  Results"); add(res, "View all result tables", "results")
        for i in range(root.childCount()):
            child = root.child(i)
            if child is not None: child.setForeground(0, QColor(ACCENT))
    def _on_explorer_double_click(self, item, _column):
        action = item.data(0, Qt.ItemDataRole.UserRole)
        if   action == "members":      self._show_members_dialog()
        elif action == "nodes":        self._show_nodes_dialog()
        elif action == "boundary":     self._show_boundary_dialog()
        elif action == "load_cases":   self._show_load_cases_dialog()
        elif action == "combinations": self._show_combinations_dialog()
        elif action == "results":      self._show_results_dialog()
    def _build_statusbar(self):
        sb = QStatusBar(); self.setStatusBar(sb)
        self.lbl_status = QLabel("Ready."); self.lbl_residual = QLabel("residual —"); self.lbl_author = QLabel(f"by {APP_AUTHOR}")
        sb.addWidget(self.lbl_status, 1); sb.addPermanentWidget(self.lbl_author); sb.addPermanentWidget(self.lbl_residual)
    def _set_status(self, msg, kind="info"):
        self.lbl_status.setText(msg); color = {"info": TEXT, "ok": GREEN, "err": RED}.get(kind, TEXT); self.lbl_status.setStyleSheet(f"color:{color}; padding-left: 6px;")
    def _make_table(self):
        t = ResultTable(); t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers); t.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        vh = t.verticalHeader()
        if vh is not None: vh.setVisible(False)
        h = t.horizontalHeader()
        if h is not None: h.setSectionResizeMode(QHeaderView.ResizeMode.Stretch); h.setMinimumSectionSize(104)
        t.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel); t.setAlternatingRowColors(True); return t
    def _on_help(self, text):
        if text: self.help_bar.setText("💡  " + "  ".join(text.split()))
        else: self.help_bar.setText("💡  Hover a member for details.  Wheel = zoom · middle-drag = pan · Shift + middle-drag = orbit · double-click middle = zoom extents · click or drag the ViewCube.  Press F5 to solve.")
    def _rebuild_model(self):
        unit = self.unit_combo.currentData()
        assignment = {'deck': {'material': self.mat_column.currentText(), 'section': self.sec_column.currentText()}, 'pier': {'material': self.mat_roof.currentText(), 'section': self.sec_roof.currentText()}, 'pylon': {'material': self.mat_tie.currentText(), 'section': self.sec_tie.currentText()}, 'cable': {'material': self.mat_cable.currentText(), 'section': self.sec_cable.currentText()}}
        for t, parent in (('deck_edge', 'deck'), ('deck_cross', 'deck'), ('deck_chord', 'deck'), ('deck_web', 'deck'), ('deck_diag', 'deck'), ('pier_leg', 'pier'), ('pier_brace', 'pier'), ('pylon_chord', 'pylon'), ('pylon_brace', 'pylon')):
            # children follow the parent's material, except the pier braces: those are steel tubes (section PierBrace) whatever the concrete of the pier is,
            # otherwise a steel-sized tube gets concrete E and the slender-column concrete check, which fails every brace (UC 99)
            mat_ = DEFAULT_ASSIGNMENT[t]['material'] if t == 'pier_brace' else assignment[parent]['material']
            assignment[t] = {'material': mat_, 'section': DEFAULT_ASSIGNMENT[t]['section']}
        geo = generate_millau_viaduct(); self.model = StructuralModel(unit, assignment, geometry=geo); self.load_cases = build_millau_load_cases(self.model)
        self.setWindowTitle(f"{APP_NAME} [{self.model.units.system.title()}] — by {APP_AUTHOR}")
        self.lbl_model_info.setText(f"Members ({len(self.model.members)}) · Nodes ({len(self.model.nodes)}) · Supports ({len(self.model.support_nodes)})")
        self.lbl_supports_info.setText("7 pier bases fixed (all DOF)\n2 abutments (UY, UZ, RX)")
    def _refresh_case_list(self):
        self.case_combo.blockSignals(True); self.case_combo.clear()
        for lc in self.load_cases.values(): self.case_combo.addItem(f"{lc.id} · {lc.name}", lc.id)
        for c in self.combos.values(): self.case_combo.addItem(f"{c.id} · {c.name}  [{c.design_method}]", c.id)
        self.case_combo.blockSignals(False)
    def on_new(self):
        for cb, kind in ((self.mat_column, 'deck'), (self.mat_roof, 'pier'), (self.mat_tie, 'pylon'), (self.mat_cable, 'cable')): cb.setCurrentText(DEFAULT_ASSIGNMENT[kind]['material'])
        for cb, kind in ((self.sec_column, 'deck'), (self.sec_roof, 'pier'), (self.sec_tie, 'pylon'), (self.sec_cable, 'cable')): cb.setCurrentText(DEFAULT_ASSIGNMENT[kind]['section'])
        self._rebuild_model(); self._refresh_case_list(); self._rebuild_explorer(); self._set_status("New model ready.", "ok")
    def on_export_csv(self):
        if not self.last_result: QMessageBox.information(self, "Export", "Run Solve first (F5)."); return
        path, flt = QFileDialog.getSaveFileName(self, "Export Results", "millau_results.xlsx", "Excel workbook (*.xlsx);;CSV files (*.csv)")
        if not path: return
        if not path.lower().endswith(('.xlsx', '.csv')): path += '.csv' if 'csv' in (flt or '').lower() else '.xlsx'
        if path.lower().endswith('.xlsx'): self._export_excel(path); return
        try:
            lines = []
            for name, tbl in (("Displacements", self.tbl_disp), ("Reactions", self.tbl_react), ("Member End Forces", self.tbl_forces), ("Members", self.tbl_members)):
                lines.append(f"### {name}")
                headers = [item.text() if (item := tbl.horizontalHeaderItem(c)) is not None else "" for c in range(tbl.columnCount())]; lines.append(",".join(f'"{h}"' for h in headers))
                for r in range(tbl.rowCount()):
                    row = [(item.text() if (item := tbl.item(r, c)) is not None else "") for c in range(tbl.columnCount())]; lines.append(",".join(f'"{c}"' for c in row))
                lines.append("")
            with open(path, 'w', encoding='utf-8') as f: f.write("\n".join(lines))
            self._set_status(f"Exported {os.path.basename(path)}.", "ok")
        except Exception as e: QMessageBox.critical(self, "Export failed", str(e))
    def _export_excel(self, path):
        """Everything in one workbook: all load cases and combinations, displacements, reactions, end forces, moment diagrams, envelope, code checks, modes."""
        try: import openpyxl  # noqa: F401
        except ImportError:
            QMessageBox.critical(self, "Export", "The Excel export needs openpyxl.\n\nInstall it with:  pip install openpyxl"); return
        key = tuple(sorted((t, p['material'], p['section']) for t, p in self.model.assignment.items()))
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            def prog(msg): self._set_status(msg, "info"); QApplication.processEvents()
            prog("Excel export · solving every load case…"); basis = self._case_basis()
            modal = self._quake_modal if (self._quake_modal is not None and self._quake_key == key) else None
            if modal is None:
                try: prog("Excel export · extracting vibration modes…"); modal = QuakeModal(self.model, 90); self._quake_modal = modal; self._quake_key = key
                except Exception: modal = None                                            # no SciPy: the Modal sheet is simply left out
            ql = getattr(self, '_quake_last', None); run = ql[1] if (ql is not None and ql[0] == key and modal is not None) else None
            info = export_results_xlsx(path, self.model, self.load_cases, self.combos, basis, self.case_combo.currentData(),
                                       lambda m, es: self._member_check(m, es=es), lambda ck: self._code_status(ck)[1], modal, run, prog)
            mb = os.path.getsize(path) / 1e6
            self._set_status(f"Exported {os.path.basename(path)} · {info['cases']} cases, {info['members']:,} members, {mb:.1f} MB", "ok")
        except PermissionError:
            self._set_status("Could not write the file - is it open in Excel?", "err"); QMessageBox.critical(self, "Export failed", "Could not write the file.\nIf it is open in Excel, close it and try again.")
        except Exception as e:
            self._set_status(f"Export failed: {e}", "err"); QMessageBox.critical(self, "Export failed", str(e))
        finally: QApplication.restoreOverrideCursor()
    def on_export_dxf(self):
        """Line drawing of the bridge as a DXF file for AutoCAD: one LINE per member, layers by material and member type."""
        if self.model is None: return
        path, _ = QFileDialog.getSaveFileName(self, "Export Line Drawing (DXF)", "millau_line_drawing.dxf", "AutoCAD DXF (*.dxf)")
        if not path: return
        if not path.lower().endswith('.dxf'): path += '.dxf'
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            info = write_dxf_line_drawing(path, self.model)
            self._set_status(f"Exported {os.path.basename(path)} · {info['members']:,} members on {len(info['layers'])} layers", "ok")
        except Exception as e:
            self._set_status(f"Export failed: {e}", "err"); QMessageBox.critical(self, "Export failed", str(e))
        finally: QApplication.restoreOverrideCursor()
    def on_reset_members(self): self.on_new()
    def on_toggle_grid(self, c):
        self.canvas.show_grid = c
        if self.last_result: self.canvas.render(self.last_result)
    def on_toggle_axes(self, c):
        self.canvas.show_axes = c
        if self.last_result: self.canvas.render(self.last_result)
    def on_toggle_loads(self, c):
        self.canvas.show_loads = c
        if self.last_result: self.canvas.render(self.last_result)
    def on_zoom_in(self):    self.canvas.zoom_in()
    def on_zoom_out(self):   self.canvas.zoom_out()
    def on_zoom_reset(self): self.canvas.zoom_reset()
    def on_reset_view(self): self.canvas.go_home()
    def on_about(self):
        QMessageBox.information(self, f"About {APP_NAME}", f"{APP_NAME} — 3D space-frame solver\nby {APP_AUTHOR}\n\nTUP theme · NSCP LRFD / ASD.\nHover any member to see its details.\nUse standard AutoCAD view buttons at the top.")
    def on_unit_changed(self): self._rebuild_model(); self._refresh_case_list(); self._rebuild_explorer(); self._set_status(f"Units: {self.unit_combo.currentText()}", "ok")
    def on_assignment_changed(self):
        try: self._rebuild_model(); self._rebuild_explorer()
        except Exception as e: self._set_status(f"Assignment error: {e}", "err")
    def on_case_changed(self):
        cid = self.case_combo.currentData()
        if cid in self.load_cases:
            lc = self.load_cases[cid]; self._set_status(f"{lc.id} · {lc.name} — {lc.description}", "info")
        elif cid in self.combos:
            c = self.combos[cid]; factors = ", ".join(f"{k}×{v:g}" for k, v in c.factors.items()); self._set_status(f"{c.id} · {c.name} [{c.design_method}] — {factors}", "info")
        if cid is not None and self.model is not None: self.on_solve()      # auto-solve when a case is picked
    def select_and_solve(self, case_id):
        i = self.case_combo.findData(case_id)
        if i < 0: return
        if self.case_combo.currentIndex() == i: self.on_solve()
        else: self.case_combo.setCurrentIndex(i)
    def on_solve(self):
        assert self.model is not None
        cid = self.case_combo.currentData()
        if cid is None: return
        self._set_status("Solving…"); QApplication.processEvents()
        try:
            if cid in self.load_cases:
                lc = self.load_cases[cid]; resolved = resolve_load_case(self.model, lc); label = lc.name
            elif cid in self.combos:
                resolved = resolve_combination(self.model, self.combos[cid], self.load_cases); label = f"{self.combos[cid].name} ({self.combos[cid].design_method})"
            else: raise ValueError(f"Unknown case {cid!r}.")
            result = solve(self.model, resolved); res = self._build_result_payload(result, resolved, label)
            self.last_result = res
            self.ensure_result_data(need_uc=(self.canvas.result_view in ('UC', 'CODE')), envelope=self.canvas.envelope)
            self._render(res); self._set_status(f"Solved · {label}", "ok")
        except Exception as e:
            self._set_status(f"Solver error: {e}", "err"); QMessageBox.critical(self, "Solver error", str(e))
    # ---------- Member Detail Report + code check ----------
    # real W-shape flange/web dimensions (in): bf, tf, tw  (AISC Shapes Database values)
    W_DIMS = {"W6X9": (3.94, 0.215, 0.170), "W8X24": (6.495, 0.400, 0.245), "W10X19": (4.02, 0.395, 0.250),
              "W12X40": (8.005, 0.515, 0.295), "W14X30": (6.73, 0.385, 0.270)}
    # square box tubes (outer side B, wall t) in metres: checked as rectangular HSS (AISC 360-10 F7 / G4 / E7, the basis of NSCP 2015 Ch.5)
    BOX_DIMS = {"PierBrace": (0.60, 0.048)}
    def _member_check(self, name, K=1.0, Lb=None, Cb=1.0, es=None):
        """LRFD member check following AISC 360-10 Chapters B, D, E, F, G, H (the basis of NSCP 2015 Ch.5)."""
        import math
        res = self.last_result; mdl = self.model; u = mdl.units
        mat = mdl.member_material(name); sec = mdl.member_section(name)
        L = mdl.member_length(name); Lb = L if (Lb is None or Lb <= 0) else Lb
        E = to_si(mat.E, Quantity.STRESS); Fy = to_si(mat.Fy, Quantity.STRESS)
        A = to_si(sec.A, Quantity.AREA); Zx = to_si(sec.Zx, Quantity.SECTION_MODULUS); Zy = to_si(sec.Zy, Quantity.SECTION_MODULUS)
        Sx = to_si(sec.Sx, Quantity.SECTION_MODULUS); Sy = to_si(sec.Sy, Quantity.SECTION_MODULUS)
        Iy = to_si(sec.Iy, Quantity.INERTIA); J = to_si(sec.J, Quantity.INERTIA)
        rmin = to_si(min(sec.rx, sec.ry), Quantity.LENGTH_SECTION); ry = to_si(sec.ry, Quantity.LENGTH_SECTION)
        d = to_si(sec.d, Quantity.LENGTH_SECTION)
        es = es if es is not None else res['end_si'][name]
        P = es['j']['UX'] if abs(es['j']['UX']) >= abs(es['i']['UX']) else -es['i']['UX']   # + tension
        Mz = max(abs(es['i']['RZ']), abs(es['j']['RZ'])); My = max(abs(es['i']['RY']), abs(es['j']['RY']))
        Vz = max(abs(es['i']['UZ']), abs(es['j']['UZ'])); Vy = max(abs(es['i']['UY']), abs(es['j']['UY']))
        def F(x): return f"{u.convert(from_si(x, Quantity.FORCE), Quantity.FORCE):,.2f}"
        def Mo(x): return f"{u.convert(from_si(x, Quantity.MOMENT), Quantity.MOMENT):,.2f}"
        rows = []; notes = []; ucs = []
        dims = self.W_DIMS.get(sec.label) if mat.category == 'Hot Rolled' else None
        box = self.BOX_DIMS.get(sec.label) if mat.category == 'Hot Rolled' else None
        sl = K * L / rmin if rmin > 0 else 0.0
        if mat.category == 'Concrete':
            # real reinforced-concrete check (NSCP 2015 Ch.4 / ACI 318-14): P-M interaction, slenderness, shear, torsion threshold
            h_ = d; b_ = A / d if d else 0.0                      # depth along local y (Ix), width along local z
            cc = concrete_member_check(P, Vy, Vz, abs(es['j']['RX']) if abs(es['j']['RX']) >= abs(es['i']['RX']) else abs(es['i']['RX']),
                                       (es['i']['RZ'], es['j']['RZ']), (es['i']['RY'], es['j']['RY']),
                                       Fy, E, b_, h_, L, K=K)
            for lab, dem, cap, kind, uc in cc['rows']:
                fmt = F if kind == 'F' else (Mo if kind == 'M' else ((lambda x: f"{x/1e6:,.2f} MPa") if kind == 'S' else None))
                rows.append((lab, (fmt(dem) if (fmt and dem != "") else dem), (fmt(cap) if (fmt and not isinstance(cap, str)) else cap), uc))
            return {'rows': rows, 'gov': cc['gov'], 'slender': cc['slender'], 'notes': cc['notes'] + ["Slenderness length = member length between nodes, K as entered (non-sway, braced truss)."],
                    'basis': 'NSCP 2015 Ch.4 / ACI 318-14 (concrete, assumed reinforcement)'}
        phi = 0.90
        lam_r = math.sqrt(E / Fy)
        # ---- axial ----
        if P >= 0:
            cap = phi * Fy * A; uc_a = P / cap if cap else 0.0
            rows.append(("Tension yielding  Pu / (phi Fy Ag)   [D2-1]", F(P), F(cap), uc_a))
            notes.append("Tension rupture (D2-2) needs net-section data - not checked.")
        elif mat.category == 'Cable':
            rows.append(("Cable in compression - slack (tension-only member, carries no load)", F(abs(P)), "0", 0.0))
            notes.append("A cable cannot take compression: it goes slack. The solver already removes it from the load path; no buckling check applies.")
            return {'rows': rows, 'gov': 0.0, 'slender': 0.0, 'notes': notes + ["Cable: tension yielding only."], 'basis': 'AISC 360-10 Ch.D'}
        else:
            Fe = math.pi ** 2 * E / sl ** 2 if sl > 0 else 1e30
            Fcr = (0.658 ** (Fy / Fe)) * Fy if sl <= 4.71 * lam_r else 0.877 * Fe
            Qnote = ""
            if dims:
                bf, tf, tw = (to_si(x, Quantity.LENGTH_SECTION) for x in dims); h = d - 2 * tf
                if bf / (2 * tf) > 0.56 * lam_r or h / tw > 1.49 * lam_r:
                    Qnote = "slender element: Qs/Qa (E7) not applied"; notes.append("Section has slender elements in compression - E7 reduction not computed.")
            cap = phi * Fcr * A; uc_a = abs(P) / cap if cap else 0.0
            rows.append((f"Compression, flexural buckling  Pu / (phi Fcr Ag), KL/r = {sl:.1f}   [E3-1..E3-4]", F(abs(P)), F(cap), uc_a))
            if sl > 200: rows.append(("Slenderness KL/r <= 200   [E2]", f"{sl:.1f}", "200", sl / 200.0)); ucs.append(sl / 200.0)
        ucs.append(uc_a)
        if mat.category == 'Cable':
            return {'rows': rows, 'gov': max(ucs), 'slender': sl, 'notes': notes + ["Cable: tension yielding only."], 'basis': 'AISC 360-10 Ch.D'}
        # ---- flexure ----
        if box:                                              # square / rectangular HSS, AISC 360-10 F7 (no lateral-torsional buckling for a square box)
            B_, t_ = box; bi_ = B_ - 2 * t_; b_fl = B_ - 3 * t_; h_w = B_ - 3 * t_                   # flat widths (design wall thickness convention)
            Sx_ = (B_ ** 4 - bi_ ** 4) / (6.0 * B_); Zx_ = (B_ ** 3 - bi_ ** 3) / 4.0 * 1.0
            Zx_ = (B_ * B_ ** 2 - bi_ * bi_ ** 2) / 4.0
            Mp = Fy * Zx_; lam_f = b_fl / t_; lpf = 1.12 * lam_r; lrf = 1.40 * lam_r; lam_w = h_w / t_; lpw = 2.42 * lam_r; lrw = 5.70 * lam_r
            Mn_ = Mp; reg = "yielding F7.1"
            if lam_f > lpf:
                Mn_ = min(Mn_, Mp - (Mp - Fy * Sx_) * (3.57 * lam_f / lam_r - 4.0)); reg = "flange local buckling F7.2"
                if lam_f > lrf: notes.append("Slender flange (F7.2c) - effective-width reduction not computed.")
            if lam_w > lpw:
                Mn_ = min(Mn_, Mp - (Mp - Fy * Sx_) * (0.305 * lam_w / lam_r - 0.738)); reg += " + web local buckling F7.3"
                if lam_w > lrw: notes.append("Slender web (F7.3b) - not computed.")
            notes.append(f"Box tube {B_*1e3:.0f} x {B_*1e3:.0f} x {t_*1e3:.0f} mm: b/t = {lam_f:.1f} (compact limit {lpf:.1f}), h/t = {lam_w:.1f} (compact limit {lpw:.1f}).")
            Mnz = Mny_ = phi * Mn_
            Aw = 2.0 * h_w * t_; kv = 5.0; r1 = 1.10 * math.sqrt(kv * E / Fy)
            Cv = 1.0 if lam_w <= r1 else r1 / lam_w
            Vn_z = Vn_y = 0.90 * 0.6 * Fy * Aw * Cv
            shear_lab = "Shear  Vu / (phi 0.6 Fy Aw Cv), Aw = 2 h t   [G4]"
        elif dims:
            bf, tf, tw = (to_si(x, Quantity.LENGTH_SECTION) for x in dims); ho = d - tf; h = d - 2 * tf
            lam_f = bf / (2 * tf); lpf = 0.38 * lam_r; lrf = 1.0 * lam_r
            lam_w = h / tw; lpw = 3.76 * lam_r
            Mp = Fy * Zx; Mpy = Fy * Zy
            cls_f = 'compact' if lam_f <= lpf else ('noncompact' if lam_f <= lrf else 'slender')
            cls_w = 'compact' if lam_w <= lpw else 'noncompact/slender'
            # F2 lateral-torsional buckling (doubly symmetric compact I-shapes)
            Cw = Iy * ho ** 2 / 4.0; rts = math.sqrt(math.sqrt(Iy * Cw) / Sx); c = 1.0
            Lp = 1.76 * ry * lam_r
            t1 = J * c / (Sx * ho)
            Lr = 1.95 * rts * E / (0.7 * Fy) * math.sqrt(t1 + math.sqrt(t1 ** 2 + 6.76 * (0.7 * Fy / E) ** 2))
            if Lb <= Lp: Mnx = Mp; reg = "yielding F2-1"
            elif Lb <= Lr:
                Mnx = min(Mp, Cb * (Mp - (Mp - 0.7 * Fy * Sx) * (Lb - Lp) / (Lr - Lp))); reg = "inelastic LTB F2-2"
            else:
                Fcr_l = Cb * math.pi ** 2 * E / (Lb / rts) ** 2 * math.sqrt(1 + 0.078 * t1 * (Lb / rts) ** 2)
                Mnx = min(Mp, Fcr_l * Sx); reg = "elastic LTB F2-3"
            if cls_f == 'noncompact':
                Mnf = Mp - (Mp - 0.7 * Fy * Sx) * (lam_f - lpf) / (lrf - lpf); Mnx = min(Mnx, Mnf); reg += " + flange local F3-1"
            elif cls_f == 'slender': notes.append("Slender flange - F3.2 not computed; flexure may be unconservative.")
            if cls_w != 'compact': notes.append("Web is not compact - F4/F5 web reduction not computed.")
            Mny = min(Mpy, 1.6 * Fy * Sy)
            if cls_f == 'noncompact': Mny = min(Mny, Mpy - (Mpy - 0.7 * Fy * Sy) * (lam_f - lpf) / (lrf - lpf))
            notes.append(f"Lb = {Lb:.2f} m, Lp = {Lp:.2f} m, Lr = {Lr:.2f} m, Cb = {Cb:.2f}; flange {cls_f}, web {cls_w}.")
            Mnz, Mny_ = phi * Mnx, phi * Mny
            Aw = d * tw; h_tw = h / tw
            if h_tw <= 2.24 * lam_r: Cv = 1.0; phv = 1.0
            else:
                kv = 5.0; r1 = 1.10 * math.sqrt(kv * E / Fy); r2 = 1.37 * math.sqrt(kv * E / Fy)
                Cv = r1 / h_tw if h_tw <= r2 else 1.51 * kv * E / (h_tw ** 2 * Fy); phv = 0.9
            Vn_z = phv * 0.6 * Fy * Aw * Cv; Vn_y = 0.9 * 0.6 * Fy * (2 * bf * tf)
            shear_lab = "Shear (strong axis)  Vu / (phi 0.6 Fy Aw Cv)   [G2-1]"
        else:
            Mnz = phi * Fy * Zx; Mny_ = phi * Fy * Zy; Aw = 0.5 * A
            Vn_z = Vn_y = phi * 0.6 * Fy * Aw; reg = "plastic (assumed compact)"
            shear_lab = "Shear  Vu / (phi 0.6 Fy Aw), Aw ~ 0.5 Ag (no web dims in library)"
            notes.append("No flange/web dimensions in the section library for this shape: compactness, LTB and web shear use plastic-moment / Aw = 0.5 Ag approximations.")
        ucz = Mz / Mnz if Mnz else 0.0; ucy = My / Mny_ if Mny_ else 0.0
        rows.append((f"Flexure major  Mrx / (phi Mnx)   [{reg}]", Mo(Mz), Mo(Mnz), ucz))
        rows.append(("Flexure minor  Mry / (phi Mny)   [F6]", Mo(My), Mo(Mny_), ucy))
        ucv = Vz / Vn_z if Vn_z else 0.0; ucvy = Vy / Vn_y if Vn_y else 0.0
        rows.append((shear_lab, F(Vz), F(Vn_z), ucv))
        rows.append(("Shear (weak axis)   [G6]", F(Vy), F(Vn_y), ucvy))
        inter = (uc_a + 8.0 / 9.0 * (ucz + ucy)) if uc_a >= 0.2 else (uc_a / 2.0 + (ucz + ucy))
        rows.append((f"Combined axial + bending  [H1-1{'a' if uc_a >= 0.2 else 'b'}]", "", "1.00", inter))
        ucs += [ucz, ucy, ucv, ucvy, inter]
        return {'rows': rows, 'gov': max(ucs), 'slender': sl, 'notes': notes, 'basis': 'AISC 360-10 LRFD (NSCP 2015 Chapter 5)'}
    # ---------- result data for colouring: full code-check UC and the envelope over all cases ----------
    def _end_vals(self, f_i, f_j):
        """N (tension +), V, M at both ends from local end-force vectors (SI)."""
        u = self.model.units
        kf = u.convert(from_si(1.0, Quantity.FORCE), Quantity.FORCE); km = u.convert(from_si(1.0, Quantity.MOMENT), Quantity.MOMENT)
        out = {}
        for e, f, sg in (('i', f_i, -1.0), ('j', f_j, 1.0)):
            out[e] = {'N': sg * f[0] * kf, 'V': float(np.hypot(f[1], f[2])) * kf, 'M': float(np.hypot(f[4], f[5])) * km}
        return out
    CODE_COL = {'green': '#16A34A', 'yellow': '#EAB308', 'orange': '#F97316', 'red': '#DC2626'}
    @staticmethod
    def _unverifiable(ck):
        notes = " ".join(ck.get('notes', []))
        if ('screening only' in ck.get('basis', '')) or ('not computed' in notes): return True
        if 'No flange/web dimensions' in notes:            # plastic-moment fallback is unconservative: only trust it where bending is a minor part
            flex = max([r[3] for r in ck.get('rows', []) if str(r[0]).startswith('Flexure')] or [0.0])
            return flex > 0.30
        return False
    def _code_status(self, ck):
        """green: passes with margin | yellow: passes, close to the limit | orange: cannot be fully verified | red: fails."""
        g = float(ck['gov']); unv = self._unverifiable(ck)
        if g > 1.0: k, lab, txt = 'red', 'FAIL', f"Demand/capacity = {g:.2f} &gt; 1.0 - does not satisfy the check."
        elif unv: k, lab, txt = 'orange', 'CANNOT FULLY VERIFY', ("The check is incomplete for this member (torsion beyond the concrete threshold, bending-dominated steel with no flange/web dimensions in the library, or slender elements) - "
                                                                 f"the part that was checked gives {g:.2f}, but it needs a proper design check.")
        elif g > 0.80: k, lab, txt = 'yellow', 'OK - NEAR LIMIT', f"Passes with demand/capacity = {g:.2f} (above 0.80, little reserve)."
        else: k, lab, txt = 'green', 'GOOD', f"Passes with demand/capacity = {g:.2f} (0.80 or below)."
        return k, lab, txt
    def _status_banner(self, ck):
        k, lab, txt = self._code_status(ck); col = self.CODE_COL[k]
        return (f"<div style='border:2px solid {col};border-radius:6px;padding:6px 10px;margin:8px 0;'>"
                f"<span style='background:{col};color:#fff;padding:2px 10px;border-radius:10px;font-weight:bold'>{lab}</span> "
                f"&nbsp;<b>Code status ({'NSCP 2015 Ch.4 / ACI 318-14 basis' if 'concrete' in ck.get('basis', '').lower() else 'NSCP 2016, steel Ch.5 / AISC 360-10 basis'})</b><br>{txt}</div>")
    def _uc_of(self, name, f12):
        lab = ('UX', 'UY', 'UZ', 'RX', 'RY', 'RZ')
        es = {'i': dict(zip(lab, f12[:6])), 'j': dict(zip(lab, f12[6:]))}
        try:
            ck = self._member_check(name, es=es)
            if self._unverifiable(ck): self.canvas.code_unverif.add(name)
            return float(ck['gov'])
        except Exception: return 0.0
    def ensure_result_data(self, need_uc=False, envelope=False):
        res = self.last_result
        if res is None: return
        if need_uc and not res.get('_uc_full'):
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            try:
                for m, ends in res['result_vals'].items():
                    es = res['end_si'][m]; lab = ('UX', 'UY', 'UZ', 'RX', 'RY', 'RZ')
                    f12 = [es['i'][k] for k in lab] + [es['j'][k] for k in lab]
                    uc = self._uc_of(m, f12); ends['i']['UC'] = uc; ends['j']['UC'] = uc
                res['_uc_full'] = True
            finally: QApplication.restoreOverrideCursor()
        if envelope and res.get('env_vals') is None and getattr(self, '_env_cache', (None, None))[0] == id(self.model):
            res['env_vals'] = self._env_cache[1]
        if envelope and res.get('env_vals') is None:
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            try:
                basis = self._case_basis(); lab = ('UX', 'UY', 'UZ', 'RX', 'RY', 'RZ')
                cases = {}
                for cid, r in basis.items(): cases[cid] = r
                names = list(self.model.members)
                vec = {cid: {m: np.array([r.member_end_forces[m]['i'][k] for k in lab] + [r.member_end_forces[m]['j'][k] for k in lab], float) for m in names}
                       for cid, r in basis.items()}
                allv = dict(vec)
                for cid, cb in self.combos.items():
                    allv['__' + cid] = {m: sum((fac * vec[k][m] for k, fac in cb.factors.items() if k in vec), np.zeros(12)) for m in names}
                env = {}
                for m in names:
                    best = {'N': 0.0, 'V': 0.0, 'M': 0.0, 'UC': 0.0}
                    for cid, d in allv.items():
                        f = d[m]; ev = self._end_vals(f[:6], f[6:])
                        for e in ('i', 'j'):
                            if abs(ev[e]['N']) > abs(best['N']): best['N'] = ev[e]['N']
                            best['V'] = max(best['V'], ev[e]['V']); best['M'] = max(best['M'], ev[e]['M'])
                        best['UC'] = max(best['UC'], self._uc_of(m, f))
                    env[m] = {'i': dict(best), 'j': dict(best)}
                res['env_vals'] = env; self._env_cache = (id(self.model), env)
            finally: QApplication.restoreOverrideCursor()
    # ---------- member diagrams: envelope over every load case and combination ----------
    def _case_basis(self):
        """Solve each base load case once (cached); combinations are linear superpositions of them."""
        key = id(self.model)
        if getattr(self, '_basis_key', None) == key and self._basis: return self._basis
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            basis = {}
            for cid, lc in self.load_cases.items():
                self._set_status(f"Solving {lc.name} for diagram envelope...", "ok"); QApplication.processEvents()
                r = solve(self.model, resolve_load_case(self.model, lc))
                basis[cid] = r
            self._basis = basis; self._basis_key = key
        finally:
            QApplication.restoreOverrideCursor()
        return self._basis
    def _member_case_vectors(self, name):
        """{case label: (end_forces[12], local_disp[12])} for every load case and combination."""
        basis = self._case_basis(); mdl = self.model
        i, j = mdl.members[name]; ax = mdl.member_local_axes[name]
        R = np.vstack([ax['local_x'], ax['local_y'], ax['local_z']])
        lab = ('UX', 'UY', 'UZ', 'RX', 'RY', 'RZ')
        vec = {}
        for cid, r in basis.items():
            f = np.array([r.member_end_forces[name]['i'][k] for k in lab] + [r.member_end_forces[name]['j'][k] for k in lab], float)
            d = []
            for n in (i, j):
                dd = r.displacements[n]; d += list(R @ np.array([dd['UX'], dd['UY'], dd['UZ']])) + list(R @ np.array([dd['RX'], dd['RY'], dd['RZ']]))
            vec[cid] = (f, np.array(d, float))
        out = {}
        for cid, lc in self.load_cases.items(): out[f"{cid} {lc.name}"] = vec[cid]
        for cid, cb in self.combos.items():
            f = sum((fac * vec[k][0] for k, fac in cb.factors.items() if k in vec), np.zeros(12))
            d = sum((fac * vec[k][1] for k, fac in cb.factors.items() if k in vec), np.zeros(12))
            out[f"{cid} {cb.name}"] = (f, d)
        return out
    def _member_diagrams(self, name, ns=21):
        mdl = self.model; u = mdl.units; L = mdl.member_length(name)
        kf = u.convert(from_si(1.0, Quantity.FORCE), Quantity.FORCE); km = u.convert(from_si(1.0, Quantity.MOMENT), Quantity.MOMENT)
        xi = np.linspace(0.0, 1.0, ns); x = xi * L
        N1 = 1 - 3 * xi**2 + 2 * xi**3; N2 = xi - 2 * xi**2 + xi**3; N3 = 3 * xi**2 - 2 * xi**3; N4 = -xi**2 + xi**3
        series = {k: [] for k in ('Dy', 'Dz', 'N', 'Vy', 'Vz', 'T', 'My', 'Mz')}; names = []
        for case, (f, d) in self._member_case_vectors(name).items():
            names.append(case)
            series['Dy'].append(1000.0 * (N1 * d[1] + N2 * L * d[5] + N3 * d[7] + N4 * L * d[11]))
            series['Dz'].append(1000.0 * (N1 * d[2] - N2 * L * d[4] + N3 * d[8] - N4 * L * d[10]))
            series['N'].append(-f[0] * kf * np.ones(ns)); series['Vy'].append(-f[1] * kf * np.ones(ns)); series['Vz'].append(-f[2] * kf * np.ones(ns))
            series['T'].append(-f[3] * km * np.ones(ns))
            series['My'].append((-f[4] - f[2] * x) * km); series['Mz'].append((-f[5] + f[1] * x) * km)
        return x, names, {k: np.array(v) for k, v in series.items()}, L
    def _diagram_figure(self, name):
        x, names, S_, L = self._member_diagrams(name)
        u = self.model.units; fu = u.label(Quantity.FORCE); mu = u.label(Quantity.MOMENT); lu = u.label(Quantity.LENGTH_GEOM)
        fig = Figure(figsize=(10.5, 7.6), facecolor='white')
        spec = [('Dy', f"Dy Deflection (local y) (mm)"), ('Dz', f"Dz Deflection (local z) (mm)"), ('N', f"A Axial Force ({fu})"),
                ('Vy', f"Vy Shear Force ({fu})"), ('Vz', f"Vz Shear Force (z) ({fu})"), ('T', f"T Torsional Moment ({mu})"),
                ('My', f"My Bending Moment (y-y) ({mu})"), ('Mz', f"Mz Bending Moment (z-z) ({mu})")]
        for k, (key, title) in enumerate(spec):
            ax = fig.add_subplot(3, 3, k + 1); A = S_[key]
            hi = A.max(axis=0); lo = A.min(axis=0)
            ax.fill_between(x, lo, hi, color='#DCE8F7', zorder=1)
            ax.plot(x, hi, color='#2F5FA8', lw=1.4, zorder=3); ax.plot(x, lo, color='#2F5FA8', lw=1.4, zorder=3)
            ax.axhline(0, color='#9AA0A6', lw=0.7, zorder=2)
            ih = np.unravel_index(np.argmax(A), A.shape); il = np.unravel_index(np.argmin(A), A.shape)
            if max(abs(A.max()), abs(A.min())) < 1e-6: A = A * 0.0; hi = lo = A[0]; ax.set_ylim(-1, 1)
            else:
                pad = (A.max() - A.min()) * 0.45 or abs(A.max()) * 0.4
                ax.set_ylim(A.min() - pad, A.max() + pad)
            ax.ticklabel_format(axis='y', style='plain', useOffset=False)
            for (ci, si), va, dy in ((ih, 'bottom', 1), (il, 'top', -1)):
                if abs(A[ci, si]) < 1e-12 and abs(A.max()) + abs(A.min()) < 1e-9: continue
                ax.plot([x[si]], [A[ci, si]], 'o', color='#D32F2F', ms=3.5, zorder=5)
                case = names[ci]; case = case if len(case) <= 24 else case[:23] + '…'
                ax.annotate(f"{(A[ci, si] if abs(A[ci, si]) > 5e-7 else 0.0):,.3f} at {x[si]:.2f} {lu}\n{case}", (x[si], A[ci, si]), textcoords='offset points',
                            xytext=(0, 5 * dy), ha='right' if x[si] > L / 2 else 'left', va=va, fontsize=4.6, color='#333333')
            ax.set_title(title, fontsize=6.2, loc='left', color='#222222', pad=3)
            ax.set_xlim(0, L); ax.set_xticks([0, L]); ax.set_xticklabels(['i', 'j'], fontsize=5.5)
            ax.tick_params(axis='y', labelsize=4.8, length=2)
            for sp in ('top', 'right'): ax.spines[sp].set_visible(False)
            for sp in ('left', 'bottom'): ax.spines[sp].set_color('#C8CAC8')
        fig.subplots_adjust(left=0.07, right=0.98, top=0.95, bottom=0.05, hspace=0.5, wspace=0.3)
        return fig
    def _check_html(self, name, css, K, Lb, Cb):
        try:
            ck = self._member_check(name, K, Lb, Cb)
            g = ck['gov']; ok = g <= 1.0; col = '#15803D' if ok else '#B91C1C'; banner = self._status_banner(ck)
            fu = self.model.units.label(Quantity.FORCE); mu = self.model.units.label(Quantity.MOMENT)
            c = [css, f"<h2 style='margin:0'>Code check &mdash; {name}</h2><div>{ck['basis']} &middot; &phi; per chapter, K = {K:g}, KL/r = {ck['slender']:.1f}</div>", banner,
                 f"<h3>Governing ratio: <span style='color:{col}'>{g:.3f} &nbsp;{'OK' if ok else 'NG'}</span></h3>",
                 "<table><tr><th class='l'>Check</th><th>Demand</th><th>Capacity</th><th>Ratio</th><th>Status</th></tr>"]
            for lab, d, cap, r in ck['rows']:
                st = ('OK', '#15803D') if r <= 1.0 else ('NG', '#B91C1C')
                c.append(f"<tr><td class='l'>{lab}</td><td>{d}</td><td>{cap}</td><td><b>{r:.3f}</b></td><td style='color:{st[1]}'><b>{st[0]}</b></td></tr>")
            c.append("</table>")
            if ck['notes']: c.append("<h3>Notes</h3><ul>" + "".join(f"<li>{n}</li>" for n in ck['notes']) + "</ul>")
            c.append(f"<p style='color:#666;font-size:8.5pt'>Forces in {fu}, {mu}. Uses the forces of the selected load case/combination as given (no extra load factors). "
                     + ("Equations follow ACI 318-14, on which NSCP 2015 Chapter 4 is based; clause numbers are ACI's. Reinforcement is assumed, not modelled. Verify against the NSCP text before relying on it.</p>" if 'concrete' in ck['basis'].lower() else "Equations follow AISC 360-10, on which NSCP 2015 Chapter 5 is based; clause numbers are AISC's. Verify against the NSCP text before relying on it.</p>"))
            return "".join(c)
        except Exception as ex:
            return f"<p>Code check unavailable: {ex}</p>"
    def _bar_case_strains(self):
        """{case label: {shaft member: axial strain}} for every load case and combination."""
        base = {cid: pier_axial_strains(self.model, r) for cid, r in self._case_basis().items()}
        out = {f"{cid} {lc.name}": base[cid] for cid, lc in self.load_cases.items()}
        for cid, cb in self.combos.items():
            terms = [(fac, base[k]) for k, fac in cb.factors.items() if k in base]
            out[f"{cid} {cb.name}"] = {m: sum(fac * e[m] for fac, e in terms) for m in next(iter(base.values()))}
        return out
    def show_bar_report(self, ident):
        """Report window for one vertical reinforcing bar (or hoop side), laid out like the member report."""
        res = self.last_result; c = self.canvas
        bar = next((br for br in c._bars if br[2] == ident), None)
        if res is None or bar is None: return
        css = ("<style>body{font-family:Segoe UI,Arial;font-size:10pt;} h3{color:#6E0909;margin:10px 0 4px;}"
               "table{border-collapse:collapse;} td,th{border:1px solid #B0B2B0;padding:3px 8px;text-align:right;}"
               "th{background:#F4F5F4;} td.l,th.l{text-align:left;}</style>")
        head = f"<h2 style='margin:0'>Rebar {ident}</h2><div>" + " &middot; ".join(bar[3][1:3]) + f" &middot; load case: {res['kpi']['load_case']}</div>"
        dlg = QDialog(self._fs_win if getattr(self, '_fs_win', None) is not None else self); dlg.setWindowTitle(f"Rebar Detail Report - {ident}"); dlg.resize(820, 560)
        lay = QVBoxLayout(dlg); tabs = QTabWidget(); lay.addWidget(tabs)
        def text_tab(html, title):
            tb = QTextBrowser(); tb.setHtml(css + html); tabs.addTab(tb, title)
        if '-V' not in ident:
            text_tab(head + "<p><b>Hoop stress is not solved.</b> Select a vertical bar (V in its name) for stress results.</p>", "Rebar Detail")
        else:
            lim = 0.9 * CONC_FY_REBAR
            chords = c._bar_chords(res['members'], c._pcoord, ident)
            def profile(strains): return rebar_stress(bar[0], bar[1], [(p, q, strains[m]) for p, q, m in chords])
            def extremes(S): return max(0.0, max(v for _, v in S)) / 1e6, max(0.0, -min(v for _, v in S)) / 1e6
            def status(ratio): return "<b style='color:#15803D'>OK</b>" if ratio <= 1.0 else "<b style='color:#B91C1C'>NG</b>"
            now = profile(res['pier_strain']); t, cm = extremes(now); ratio = max(t, cm) * 1e6 / lim
            h = [head, f"<h3>Stress ratio: {ratio:.3f} &nbsp;{status(ratio)}</h3>",
                 f"<p>Max tension {t:.2f} MPa &middot; max compression {cm:.2f} MPa &middot; limit 0.9 fy = {lim / 1e6:.0f} MPa</p>",
                 f"<h3>Stress along the bar</h3><table><tr><th>Height above {'fork' if '-L' in ident else 'base'} (m)</th><th>Stress (MPa, tension +)</th><th>Ratio</th></tr>"]
            h += [f"<tr><td>{z:.1f}</td><td>{v / 1e6:+.2f}</td><td>{abs(v) / lim:.3f}</td></tr>" for z, v in now]
            h.append(f"</table><p style='color:#666;font-size:8.5pt'>Strain compatibility with the solved {'leg' if '-L' in ident else 'shaft'} chords of this {'leg' if '-L' in ident else 'cell'}: bonded bar, plane sections, uncracked concrete, "
                     f"Es = {CONC_ES / 1e9:.0f} GPa. Stress check only; it does not check the amount of reinforcement.</p>")
            text_tab("".join(h), "Rebar Detail")
            profiles = {case: profile(e) for case, e in self._bar_case_strains().items()}
            h = [head, "<h3>All load cases and combinations</h3><table><tr><th class='l'>Case</th><th>Max tension (MPa)</th><th>Max compression (MPa)</th><th>Ratio</th><th>Status</th></tr>"]
            for case, S in profiles.items():
                t, cm = extremes(S); r = max(t, cm) * 1e6 / lim
                h.append(f"<tr><td class='l'>{case}</td><td>{t:.2f}</td><td>{cm:.2f}</td><td>{r:.3f}</td><td>{status(r)}</td></tr>")
            text_tab("".join(h) + "</table>", "All Cases")
            fig = Figure(figsize=(9, 5), facecolor='white'); ax = fig.add_subplot(111)
            z = [v[0] for v in now]; A = np.array([[v[1] / 1e6 for v in S] for S in profiles.values()])
            ax.fill_betweenx(z, A.min(axis=0), A.max(axis=0), color='#DCE8F7', label='envelope of all cases')
            ax.plot([v[1] / 1e6 for v in now], z, color='#2F5FA8', marker='o', ms=3, label=res['kpi']['load_case'])
            ax.axvline(0, color='#9AA0A6', lw=0.8); ax.set_xlabel('Bar stress (MPa, tension +)'); ax.set_ylabel('Height above fork (m)' if '-L' in ident else 'Height above base (m)')
            ax.legend(fontsize=8); fig.tight_layout()
            tabs.addTab(FigureCanvas(fig), "Diagrams")
        dlg.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        old_dlg = getattr(self, '_member_dlg', None)
        if old_dlg is not None:
            try: old_dlg.finished.disconnect(); old_dlg.close()
            except Exception: pass
        def _closed(_=None):
            self._member_dlg = None
            if c.selected_bar is not None:
                c.selected_bar = None
                if c._last_res is not None: c.render(c._last_res)
        dlg.finished.connect(_closed)
        self._member_dlg = dlg; dlg.show()
    def show_member_report(self, name):
        if self.last_result is None or name not in self.model.members: return
        res = self.last_result; mdl = self.model; u = mdl.units
        fu = u.label(Quantity.FORCE); mu = u.label(Quantity.MOMENT); lu = u.label(Quantity.LENGTH_GEOM)
        i, j = mdl.members[name]; mtype = mdl.member_type[name]
        mat = mdl.member_material(name); sec = mdl.member_section(name)
        Ld = mdl.member_length_display(name)
        def F(x): return f"{u.convert(from_si(x, Quantity.FORCE), Quantity.FORCE):,.3f}"
        def Mo(x): return f"{u.convert(from_si(x, Quantity.MOMENT), Quantity.MOMENT):,.3f}"
        es = res['end_si'][name]
        css = ("<style>body{font-family:Segoe UI,Arial;font-size:10pt;} h3{color:#6E0909;margin:10px 0 4px;}"
               "table{border-collapse:collapse;} td,th{border:1px solid #B0B2B0;padding:3px 8px;text-align:right;}"
               "th{background:#F4F5F4;} td.l,th.l{text-align:left;}</style>")
        h = [css, f"<h2 style='margin:0'>Member {name}</h2><div>{mtype.replace('_',' ').title()} &middot; nodes {i} &rarr; {j} &middot; L = {Ld:,.3f} {lu}"
             f" &middot; load case: {res['kpi']['load_case']}</div>"]
        h.append("<h3>Material &amp; section</h3><table><tr><th class='l'>Material</th><th>E</th><th>Fy / f'c</th><th class='l'>Section</th><th>A</th><th>Ix</th><th>Iy</th><th>Zx</th><th>Zy</th><th>J</th></tr>"
                 f"<tr><td class='l'>{mdl.assignment[mtype]['material']}</td><td>{mat.E:,.0f}</td><td>{mat.Fy:g}</td><td class='l'>{sec.label}</td>"
                 f"<td>{sec.A:,.2f}</td><td>{sec.Ix:,.1f}</td><td>{sec.Iy:,.1f}</td><td>{sec.Zx:,.1f}</td><td>{sec.Zy:,.1f}</td><td>{sec.J:,.3f}</td></tr></table>"
                 "<div style='color:#666;font-size:8.5pt'>Library units (in, in&sup2;, in&#8308;, in&sup3;, ksi).</div>")
        try: h.append(self._status_banner(self._member_check(name)))
        except Exception: pass
        h.append(f"<h3>End forces (local axes)</h3><table><tr><th class='l'>End</th><th>Axial ({fu})</th><th>Shear-y ({fu})</th><th>Shear-z ({fu})</th><th>Torsion ({mu})</th><th>Moment-y ({mu})</th><th>Moment-z ({mu})</th></tr>")
        for e, nd in (('i', i), ('j', j)):
            f = es[e]
            h.append(f"<tr><td class='l'>{e} (node {nd})</td><td>{F(f['UX'])}</td><td>{F(f['UY'])}</td><td>{F(f['UZ'])}</td><td>{Mo(f['RX'])}</td><td>{Mo(f['RY'])}</td><td>{Mo(f['RZ'])}</td></tr>")
        h.append("</table>")
        dv = res['disp_vec']
        h.append(f"<h3>Node displacements (m)</h3><table><tr><th class='l'>Node</th><th>UX</th><th>UY</th><th>UZ</th></tr>"
                 + "".join(f"<tr><td class='l'>{n}</td>" + "".join(f"<td>{v:+.5f}</td>" for v in dv[str(n)]) + "</tr>" for n in (i, j)) + "</table>")
        detail = "".join(h)
        dlg = QDialog(self._fs_win if getattr(self, '_fs_win', None) is not None else self); dlg.setWindowTitle(f"Member Detail Report - {name}"); dlg.resize(820, 560)
        lay = QVBoxLayout(dlg); tabs = QTabWidget(); lay.addWidget(tabs)
        tb = QTextBrowser(); tb.setHtml(detail); tabs.addTab(tb, "Member Detail")
        cw = QWidget(); cl = QVBoxLayout(cw); cl.setContentsMargins(4, 4, 4, 4)
        prow = QHBoxLayout(); edits = {}
        for lab, key, dv_ in (("K", 'K', "1.0"), ("Lb (m) - blank = member length", 'Lb', ""), ("Cb", 'Cb', "1.0")):
            prow.addWidget(QLabel(lab)); e = QLineEdit(dv_); e.setMaximumWidth(80); prow.addWidget(e); edits[key] = e
        rb = QPushButton("Recheck"); prow.addWidget(rb); prow.addStretch(1); cl.addLayout(prow)
        ctb = QTextBrowser(); cl.addWidget(ctb); tabs.addTab(cw, "Code Check")
        def _num(e, dflt):
            try: return float(e.text())
            except Exception: return dflt
        def _recheck():
            ctb.setHtml(self._check_html(name, css, _num(edits['K'], 1.0), _num(edits['Lb'], None), _num(edits['Cb'], 1.0)))
        rb.clicked.connect(_recheck)
        for e in edits.values(): e.returnPressed.connect(_recheck)
        _recheck()
        dgw = QWidget(); dgl = QVBoxLayout(dgw); dgl.setContentsMargins(0, 0, 0, 0)
        dscroll = QScrollArea(); dscroll.setWidgetResizable(True); dgl.addWidget(dscroll); tabs.addTab(dgw, "Diagrams")
        _dg = {'done': False}
        def _tab_changed(ix):
            if ix == 2 and not _dg['done']:
                _dg['done'] = True
                try:
                    cv = FigureCanvas(self._diagram_figure(name)); cv.setMinimumHeight(640); dscroll.setWidget(cv)
                except Exception as ex:
                    lb = QLabel(f"Diagrams unavailable: {ex}"); dscroll.setWidget(lb)
        tabs.currentChanged.connect(_tab_changed)
        dlg.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        old_dlg = getattr(self, '_member_dlg', None)
        if old_dlg is not None:
            try: old_dlg.finished.disconnect(); old_dlg.close()
            except Exception: pass
        def _closed(_=None):
            self._member_dlg = None
            if self.canvas.selected_member is not None:
                self.canvas.selected_member = None
                if self.canvas._last_res is not None: self.canvas.render(self.canvas._last_res)
        dlg.finished.connect(_closed)
        self._member_dlg = dlg; dlg.show()
    # ---------- F11 full-screen spectator ----------
    def toggle_fullscreen(self):
        c = self.canvas
        if self._fs_win is None:
            if c._bounds is None or self.last_result is None:
                self.statusBar().showMessage('Solve the model first (F5), then press F11.', 4000); return
            fs = _FSWindow(self); fs.setStyleSheet(STYLESHEET); fs.setPalette(c.palette()); fs.setAutoFillBackground(True); lay = QVBoxLayout(fs); lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(0)
            self._fs_idx = self._view_v.indexOf(self._view_frame)
            lay.addWidget(self._view_frame, 1); self._res_bar.hide(); self._fs_win = fs
            fs.showFullScreen(); fs.activateWindow(); fs.raise_()
            QTimer.singleShot(60, c.spectator_enter)
        else:
            c.spectator_exit(); fs = self._fs_win; self._fs_win = None
            self._view_v.insertWidget(self._fs_idx, self._view_frame, 1); self._res_bar.show(); self._view_frame.show()
            fs.hide(); fs.deleteLater(); self.activateWindow()
    def toggle_free_cursor(self):
        if self._fs_win is not None: self.canvas.toggle_free_cursor()
    # ---------- earthquake simulation ----------
    def _build_quake_bar(self, parent_layout):
        bar = QFrame(); bar.setObjectName("quakeBar"); self.quake_bar = bar
        bar.setStyleSheet(f"QFrame#quakeBar{{background:{PANEL};border:1px solid {BORDER};border-radius:6px;}}QFrame#quakeBar QLabel{{background:transparent;}}")
        v = QVBoxLayout(bar); v.setContentsMargins(10, 6, 10, 6); v.setSpacing(5)
        def lab(s, tip=None):
            l = QLabel(s); l.setStyleSheet(f"color:{TEXT_MUTED}; font-size:10px; font-weight:600;")
            if tip: l.setToolTip(tip)
            return l
        r1 = QHBoxLayout(); r1.setSpacing(6)
        t = QLabel("🌍  EARTHQUAKE"); t.setStyleSheet(f"color:{ACCENT}; font-size:10px; font-weight:700;"); r1.addWidget(t); r1.addSpacing(6)
        self.q_int = QComboBox()
        for row in QUAKE_PRESETS: self.q_int.addItem(row[0])
        self.q_int.setCurrentIndex(2); self.q_int.setToolTip("Size of the earthquake: magnitude, peak ground acceleration and duration of the synthetic record")
        self.q_dir = QComboBox()
        for lbl, key in (("Across the bridge (Z)", 'Z'), ("Along the bridge (X)", 'X'), ("Vertical (Y)", 'Y'), ("Horizontal (X + Z)", 'XZ'), ("All three (X + Y + Z)", 'XYZ')): self.q_dir.addItem(lbl, key)
        self.q_dir.setCurrentIndex(3); self.q_dir.setToolTip("Direction(s) the ground shakes in")
        self.q_damp = QDoubleSpinBox(); self.q_damp.setRange(0.5, 15.0); self.q_damp.setSingleStep(0.5); self.q_damp.setValue(3.0); self.q_damp.setSuffix(" %"); self.q_damp.setToolTip("Damping ratio of every vibration mode")
        self.q_amp = QComboBox()
        for lbl, val in (("Auto (fits the view)", 0), ("×1  (true scale)", 1), ("×10", 10), ("×25", 25), ("×50", 50), ("×100", 100), ("×250", 250)): self.q_amp.addItem(lbl, val)
        self.q_amp.setToolTip("How much the displacements are exaggerated on screen (real displacements are only metres on a 2.4 km bridge)")
        self.q_speed = QComboBox()
        for lbl, val in (("1×  real time", 1.0), ("½×  slow motion", 0.5), ("¼×  slow motion", 0.25), ("2×  fast", 2.0)): self.q_speed.addItem(lbl, val)
        self.q_speed.setToolTip("Playback speed")
        for lb, w in (("Intensity", self.q_int), ("Shaking", self.q_dir), ("Damping", self.q_damp), ("Amplify", self.q_amp), ("Speed", self.q_speed)): r1.addWidget(lab(lb)); r1.addWidget(w)
        r1.addStretch(1)
        self.btn_q_start = QPushButton("▶  Start earthquake"); self.btn_q_start.setProperty("class", "primary"); self.btn_q_start.clicked.connect(self.quake_start)
        self.btn_q_pause = QPushButton("⏸  Pause"); self.btn_q_pause.clicked.connect(self.quake_toggle_pause)
        self.btn_q_stop = QPushButton("■  Stop"); self.btn_q_stop.setToolTip("End the earthquake and bring the normal view back"); self.btn_q_stop.clicked.connect(self.quake_stop)
        for b in (self.btn_q_start, self.btn_q_pause, self.btn_q_stop): r1.addWidget(b)
        bx = QPushButton("✕"); bx.setFixedWidth(30); bx.setToolTip("Close this panel"); bx.clicked.connect(lambda: self.btn_quake.setChecked(False)); r1.addWidget(bx)
        v.addLayout(r1)
        r2 = QHBoxLayout(); r2.setSpacing(8)
        self.q_time = QLabel("t = 0.0 / 0.0 s"); self.q_time.setObjectName("mono"); self.q_time.setMinimumWidth(130); r2.addWidget(self.q_time)
        self.q_slider = QSlider(Qt.Orientation.Horizontal); self.q_slider.setRange(0, 1); self.q_slider.setToolTip("Scrub through the earthquake"); self.q_slider.valueChanged.connect(self._quake_scrub); r2.addWidget(self.q_slider, 1)
        v.addLayout(r2)
        self.q_amp.currentIndexChanged.connect(self._quake_live_amp); self.q_speed.currentIndexChanged.connect(lambda _i: self.canvas.quake_set_speed(self.q_speed.currentData()))
        self._quake_run = None; self._quake_ui_state(False, False); bar.setVisible(False); parent_layout.addWidget(bar)
    def _quake_ui_state(self, active, playing):
        self.btn_q_pause.setEnabled(active); self.btn_q_stop.setEnabled(active); self.q_slider.setEnabled(active)
        self.btn_q_pause.setText("⏸  Pause" if playing else "▶  Resume"); self.btn_q_start.setText("↻  Restart" if active else "▶  Start earthquake")
    def set_quake_bar_visible(self, on):
        self.quake_bar.setVisible(bool(on))
        if not on: self.canvas.quake_stop()
    def show_quake_bar(self):
        if not self.btn_quake.isChecked(): self.btn_quake.setChecked(True)
    def _quake_amp(self, run):
        a = self.q_amp.currentData()
        if a: return float(a)
        lo, hi = self.canvas._bounds; span = float(max(hi - lo)) or 1.0
        return float(np.clip(0.04 * span / run.peak, 1.0, 500.0))                         # auto: biggest motion = 4 % of the bridge length
    def _quake_live_amp(self, *_):
        if self.canvas.quake_active() and self._quake_run is not None: self.canvas.quake_set_scale(self._quake_amp(self._quake_run))
    def quake_start(self):
        c = self.canvas
        if self.model is None or self.last_result is None or c._bounds is None: self._set_status("Solve the model first (F5), then start the earthquake.", "err"); return
        if self._fs_win is not None or c.spectator: self._set_status("Leave the full-screen camera (F11) before starting an earthquake.", "err"); return
        key = tuple(sorted((t, p['material'], p['section']) for t, p in self.model.assignment.items()))
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            if self._quake_modal is None or self._quake_key != key:
                self._set_status("Earthquake · extracting the vibration modes of the bridge…"); QApplication.processEvents()
                self._quake_modal = QuakeModal(self.model, 90); self._quake_key = key
            modal = self._quake_modal
            self._set_status("Earthquake · computing the response to the ground motion…"); QApplication.processEvents()
            run = QuakeRun(modal, QUAKE_PRESETS[self.q_int.currentIndex()], self.q_dir.currentData(), self.q_damp.value() / 100.0).analyse(modal)
        except ImportError:
            QApplication.restoreOverrideCursor(); self._set_status("The earthquake simulation needs SciPy (pip install scipy).", "err"); QMessageBox.critical(self, "Earthquake simulation", "The earthquake simulation needs SciPy.\n\nInstall it with:  pip install scipy"); return
        except Exception as e:
            QApplication.restoreOverrideCursor(); self._set_status(f"Earthquake error: {e}", "err"); QMessageBox.critical(self, "Earthquake simulation", str(e)); return
        QApplication.restoreOverrideCursor(); self._quake_last = (key, run)
        u = self.model.units; lu = u.label(Quantity.LENGTH_GEOM); fac = u.convert(from_si(1.0, Quantity.LENGTH_GEOM), Quantity.LENGTH_GEOM)
        scale = self._quake_amp(run); self._quake_run = run; self._quake_fac = (fac, lu)
        self.q_slider.blockSignals(True); self.q_slider.setRange(0, run.n - 1); self.q_slider.setValue(0); self.q_slider.blockSignals(False)
        if not c.quake_start(self.last_result, modal, run, scale, self.q_speed.currentData(), self._quake_frame, self._quake_ended, fac, lu):
            self._quake_run = None; self._set_status("Could not start the earthquake in the current view.", "err"); return
        self._quake_ui_state(True, True); self._quake_frame(0)
        self._set_status(f"Earthquake · {self._quake_summary(run, scale)}", "info")
    def _quake_summary(self, run, scale):
        fac, lu = self._quake_fac
        return (f"M {run.magnitude:.1f}, PGA {run.peak_acc:.2f} g · max structural displacement {run.peak * fac:.2f} {lu} at N{run.peak_node} · "
                f"dominant period {1.0 / run.f_dom:.1f} s · drawn x{scale:,.0f}")
    def quake_toggle_pause(self):
        c = self.canvas
        if not c.quake_active(): return
        on = not c.quake_playing(); c.quake_set_playing(on); self._quake_ui_state(True, on)
    def quake_stop(self):
        if self.canvas.quake_active(): self.canvas.quake_stop()
    def _quake_scrub(self, k):
        c = self.canvas
        if not c.quake_active(): return
        c.quake_set_playing(False); self._quake_ui_state(True, False); c.quake_seek(int(k))
    def _quake_frame(self, k):
        run = self._quake_run
        if run is None: return
        self.q_slider.blockSignals(True); self.q_slider.setValue(int(k)); self.q_slider.blockSignals(False)
        self.q_time.setText(f"t = {k * run.dt:5.1f} / {run.duration:.0f} s")
    def _quake_ended(self, reason):
        run = self._quake_run
        if reason == 'finished' and run is not None:
            self._quake_ui_state(True, False); self.btn_q_pause.setText("↺  Replay")
            self._set_status(f"Earthquake finished · {self._quake_summary(run, self._quake_amp(run))}", "ok"); return
        self._quake_run = None; self._quake_ui_state(False, False); self.q_time.setText("t = 0.0 / 0.0 s")
        self.q_slider.blockSignals(True); self.q_slider.setValue(0); self.q_slider.blockSignals(False)
        self._set_status("Earthquake stopped." if reason == 'stopped' else "Earthquake ended (view changed).", "info")
    def _build_result_payload(self, result, resolved, label):
        assert self.model is not None
        u = self.model.units; fu = u.label(Quantity.FORCE); mu = u.label(Quantity.MOMENT); lu = u.label(Quantity.LENGTH_GEOM)
        nodes_out = {str(n): list(map(float, c)) for n, c in self.model.nodes.items()}
        members_out = [{'name': name, 'i': i, 'j': j, 'type': self.model.member_type[name], 'length': self.model.member_length_display(name), 'material': self.model.assignment[self.model.member_type[name]]['material'], 'section': self.model.assignment[self.model.member_type[name]]['section']} for name, (i, j) in self.model.members.items()]
        load_arrows = {}
        for p in resolved.point_loads_si:
            v = load_arrows.setdefault(p.node, [0.0, 0.0, 0.0]); v[0] += p.Fx; v[1] += p.Fy; v[2] += p.Fz
        forces_by_name = {}
        for m in self.model.members:
            fi = result.member_end_forces[m]['i']; fj = result.member_end_forces[m]['j']
            axial_i = u.convert(from_si(fi['UX'], Quantity.FORCE), Quantity.FORCE); axial_j = u.convert(from_si(fj['UX'], Quantity.FORCE), Quantity.FORCE)
            shear_y = u.convert(from_si(max(abs(fi['UY']), abs(fj['UY'])), Quantity.FORCE), Quantity.FORCE); shear_z = u.convert(from_si(max(abs(fi['UZ']), abs(fj['UZ'])), Quantity.FORCE), Quantity.FORCE)
            mom_y  = u.convert(from_si(max(abs(fi['RY']), abs(fj['RY'])), Quantity.MOMENT), Quantity.MOMENT); mom_z  = u.convert(from_si(max(abs(fi['RZ']), abs(fj['RZ'])), Quantity.MOMENT), Quantity.MOMENT)
            tor    = u.convert(from_si(max(abs(fi['RX']), abs(fj['RX'])), Quantity.MOMENT), Quantity.MOMENT)
            forces_by_name[m] = (f"Axial: {axial_i:+.2f} / {axial_j:+.2f} {fu}<br>" f"|Vy|max: {shear_y:.2f} {fu}  |Vz|max: {shear_z:.2f} {fu}<br>" f"|My|max: {mom_y:.2f} {mu}  |Mz|max: {mom_z:.2f} {mu}<br>" f"|T|max: {tor:.2f} {mu}")
        disp_rows = [[str(n), self._fmt(u.convert(from_si(result.displacements[n]['UX'], Quantity.LENGTH_GEOM), Quantity.LENGTH_GEOM)), self._fmt(u.convert(from_si(result.displacements[n]['UY'], Quantity.LENGTH_GEOM), Quantity.LENGTH_GEOM)), self._fmt(u.convert(from_si(result.displacements[n]['UZ'], Quantity.LENGTH_GEOM), Quantity.LENGTH_GEOM)), self._fmt(result.displacements[n]['RX']), self._fmt(result.displacements[n]['RY']), self._fmt(result.displacements[n]['RZ'])] for n in sorted(result.displacements)]
        react_rows = [[str(n), self._fmt(u.convert(from_si(result.reactions[n]['UX'], Quantity.FORCE), Quantity.FORCE)), self._fmt(u.convert(from_si(result.reactions[n]['UY'], Quantity.FORCE), Quantity.FORCE)), self._fmt(u.convert(from_si(result.reactions[n]['UZ'], Quantity.FORCE), Quantity.FORCE)), self._fmt(u.convert(from_si(result.reactions[n]['RX'], Quantity.MOMENT), Quantity.MOMENT)), self._fmt(u.convert(from_si(result.reactions[n]['RY'], Quantity.MOMENT), Quantity.MOMENT)), self._fmt(u.convert(from_si(result.reactions[n]['RZ'], Quantity.MOMENT), Quantity.MOMENT))] for n in sorted(result.reactions)]
        force_rows = []
        for m in self.model.members:
            for end in ('i', 'j'):
                f = result.member_end_forces[m][end]
                force_rows.append([m, end, self._fmt(u.convert(from_si(f['UX'], Quantity.FORCE), Quantity.FORCE)), self._fmt(u.convert(from_si(f['UY'], Quantity.FORCE), Quantity.FORCE)), self._fmt(u.convert(from_si(f['UZ'], Quantity.FORCE), Quantity.FORCE)), self._fmt(u.convert(from_si(f['RX'], Quantity.MOMENT), Quantity.MOMENT)), self._fmt(u.convert(from_si(f['RY'], Quantity.MOMENT), Quantity.MOMENT)), self._fmt(u.convert(from_si(f['RZ'], Quantity.MOMENT), Quantity.MOMENT))])
        rv = {}
        for m in self.model.members:
            try:
                mat = self.model.member_material(m); sec = self.model.member_section(m)
                fy = to_si(mat.Fy, Quantity.STRESS); A = to_si(sec.A, Quantity.AREA)
                Sx = to_si(sec.Sx, Quantity.SECTION_MODULUS); Sy = to_si(sec.Sy, Quantity.SECTION_MODULUS)
            except Exception:
                fy = A = Sx = Sy = 0.0
            ends = {}
            for end in ('i', 'j'):
                f = result.member_end_forces[m][end]
                n_si = -f['UX'] if end == 'i' else f['UX']          # tension positive
                v_si = (f['UY']**2 + f['UZ']**2) ** 0.5
                m_si = (f['RY']**2 + f['RZ']**2) ** 0.5
                uc = 0.0
                if fy > 0 and A > 0:
                    uc = abs(n_si) / (fy * A)
                    if Sx > 0 and Sy > 0: uc += abs(f['RZ']) / (fy * Sx) + abs(f['RY']) / (fy * Sy)
                ends[end] = {'N': u.convert(from_si(n_si, Quantity.FORCE), Quantity.FORCE),
                             'V': u.convert(from_si(v_si, Quantity.FORCE), Quantity.FORCE),
                             'M': u.convert(from_si(m_si, Quantity.MOMENT), Quantity.MOMENT), 'UC': uc}
            rv[m] = ends
        end_si = {m: {e: {k: float(v) for k, v in result.member_end_forces[m][e].items()} for e in ('i', 'j')} for m in self.model.members}
        disp_vec = {str(n): [float(d['UX']), float(d['UY']), float(d['UZ'])] for n, d in result.displacements.items()}
        react_vec = {str(n): [u.convert(from_si(r[k], Quantity.FORCE), Quantity.FORCE) for k in ('UX', 'UY', 'UZ')] for n, r in result.reactions.items()}
        mats = []
        for t, pr in self.model.assignment.items():
            if pr['material'] not in mats: mats.append(pr['material'])
        members_rows = [[m['name'], str(m['i']), str(m['j']), m['type'], m['material'], m['section'], self._fmt(m['length'])] for m in members_out]
        fy_app = u.convert(from_si(sum(p.Fy for p in resolved.point_loads_si), Quantity.FORCE), Quantity.FORCE)
        fy_rea = u.convert(from_si(result.reaction_sum_Y(), Quantity.FORCE), Quantity.FORCE)
        worst_node, worst_mag = None, -1.0
        for n, d in result.displacements.items():
            mag = (d['UX']**2 + d['UY']**2 + d['UZ']**2) ** 0.5
            if mag > worst_mag: worst_mag, worst_node = mag, n
        worst_disp = u.convert(from_si(worst_mag, Quantity.LENGTH_GEOM), Quantity.LENGTH_GEOM)
        return {'pier_strain': pier_axial_strains(self.model, result), 'end_si': end_si, 'result_vals': rv, 'disp_vec': disp_vec, 'react_vec': react_vec, 'materials': mats, 'nodes': nodes_out, 'members': members_out, 'member_forces_by_name': forces_by_name, 'support_nodes': list(self.model.support_nodes), 'diaphragms': [], 'load_arrows': {str(k): v for k, v in load_arrows.items()}, 'labels': {'force': fu, 'moment': mu, 'length': lu}, 'tables': {'displacements': (['Node', f'UX ({lu})', f'UY ({lu})', f'UZ ({lu})', 'RX (rad)', 'RY (rad)', 'RZ (rad)'], disp_rows), 'reactions': (['Node', f'Rx ({fu})', f'Ry ({fu})', f'Rz ({fu})', f'Mx ({mu})', f'My ({mu})', f'Mz ({mu})'], react_rows), 'member_forces': (['Member','End', f'Axial ({fu})', f'Shear-y ({fu})', f'Shear-z ({fu})', f'Torsion ({mu})', f'Moment-y ({mu})', f'Moment-z ({mu})'], force_rows), 'members': (['Member','i','j','Type','Material','Section', f'Length ({lu})'], members_rows)}, 'kpi': {'label': label, 'load_case': label, 'n_points': len(resolved.point_loads_si), 'n_thermal': len(resolved.thermal_axial_si), 'fy_applied': fy_app, 'fy_reaction': fy_rea, 'residual': (fy_app or 0.0) + (fy_rea or 0.0), 'worst_node': worst_node, 'worst_mag': worst_disp}}
    def _fmt(self, v, digits=4):
        if v is None: return '—'
        if isinstance(v, str): return v
        if abs(v) < 1e-9: return '0'
        a = abs(v)
        if a >= 1e5 or a < 1e-3: return f"{v:.3e}"
        return f"{v:.{digits}f}"
    def _render(self, res):
        self.canvas.render(res)
        def fill(table, header, rows):
            table.clear(); table.reset_sort(); table.setColumnCount(len(header)); table.setHorizontalHeaderLabels(header); table.setRowCount(len(rows))
            for r, row in enumerate(rows):
                for c, val in enumerate(row):
                    it = NumItem(str(val)); it.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter); table.setItem(r, c, it)
            table.resizeColumnsToContents()
        for key, tbl in (('displacements', self.tbl_disp), ('reactions', self.tbl_react), ('member_forces', self.tbl_forces), ('members', self.tbl_members)):
            h, r = res['tables'][key]; fill(tbl, h, r)
        self.results_win.refresh()
        k = res['kpi']; lu = res['labels']['length']; fu = res['labels']['force']
        self.kpi_case.set(k['label']); self.kpi_fy_app.set(self._fmt(k['fy_applied']), fu); self.kpi_fy_rea.set(self._fmt(k['fy_reaction']), fu)
        ok = abs(k['residual']) < max(1e-3, 1e-7 * abs(k['fy_applied'] or 0.0)); self.kpi_residual.set(self._fmt(k['residual']), fu, color=GREEN if ok else RED); self.kpi_worst.set(self._fmt(k['worst_mag']), f"{lu}  at N{k['worst_node']}")
        self.lbl_residual.setText(f"residual = {k['residual']:.3e} {fu}"); self.lbl_residual.setStyleSheet(f"color:{GREEN if ok else RED}; padding-right: 12px; font-weight: 600;")

def main():
    app = QApplication(sys.argv); app.setApplicationName(APP_NAME); app.setStyle("Fusion")
    pal = QPalette()
    pal.setColor(QPalette.ColorRole.Window,          QColor(BG)); pal.setColor(QPalette.ColorRole.WindowText,      QColor(TEXT))
    pal.setColor(QPalette.ColorRole.Base,            QColor(PANEL)); pal.setColor(QPalette.ColorRole.AlternateBase,   QColor(PANEL_ALT))
    pal.setColor(QPalette.ColorRole.Text,            QColor(TEXT)); pal.setColor(QPalette.ColorRole.Button,          QColor(PANEL))
    pal.setColor(QPalette.ColorRole.ButtonText,      QColor(TEXT)); pal.setColor(QPalette.ColorRole.Highlight,       QColor(ACCENT))
    pal.setColor(QPalette.ColorRole.HighlightedText, QColor("#FFFFFF")); pal.setColor(QPalette.ColorRole.ToolTipBase,     QColor("#FFF8E7"))
    pal.setColor(QPalette.ColorRole.ToolTipText,     QColor(TEXT)); app.setPalette(pal); QToolTip.setFont(QFont("Segoe UI", 9))
    try:                                                   # window / taskbar icon; works from source and inside the PyInstaller exe
        _base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
        _ico = os.path.join(_base, 'solver_icon.ico')
        if os.path.exists(_ico): app.setWindowIcon(QIcon(_ico))
        if sys.platform == 'win32':
            import ctypes; ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('Solver5.MillauViaduct')
    except Exception: pass
    help_bus = HelpBus(app); win = MainWindow(help_bus); win.show()
    QTimer.singleShot(0, win.on_solve); sys.exit(app.exec())

if __name__ == '__main__':
    main()