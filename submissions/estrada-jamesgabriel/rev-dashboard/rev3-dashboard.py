"""
Cube Solver Rev 3 - Dashboard   (single file: solver_rev3_dashboard.py)
======================================================================
6 m x 6 m x 6 m cube frame, RISA / STAAD style 3D model.

This is the Rev. 3 load framework (load cases, equivalent nodal loads, roof diaphragm, NSCP-style
combinations, temperature loads, load viewer, report, automated tests) with a DASHBOARD on top:
a PyQt6 desktop application. Everything from Rev. 1 and Rev. 2 is kept (pinned supports, beta
angle, local/global axes, 6 DOF per node, MZ end releases, Imperial / Metric units, material
library, AISC sections, Excel file, structure diagram).

The dashboard (python solver_rev3_dashboard.py)
-----------------------------------------------
  Ribbon + menus      Home, Select, View, Loads tabs. Every command is ONE QAction shared by the
                      menu, the ribbon, the buttons and the keyboard shortcut.
  Properties panel    Project information (saved in the report), model input / libraries
                      (source, workbook, unit system, library files, material / section counts,
                      Reload libraries), cube size, member sizes and material (editable: loads are
                      regenerated), details of the selection.
  Explorer tree       double-click Materials, Section Sets, Node Coordinates, Boundary Conditions,
                      Diaphragms, Members, Member Properties, Basic Load Cases, Nodal / Point /
                      Distributed / Temperature Loads, Load Combinations -> spreadsheet.
                      Results items are greyed out: they need the stiffness solution.
  Dashboard tab       cards (units, model, DOF, sections, self weight, load cases, load error,
                      tests), charts (resultant per load case, Fy per combination), case table.
  3D View tab         the structure: members, member / material / section labels, local axes,
                      releases, nodes, node labels, supports, global axes, grid. Camera: look from
                      +X -X +Y -Y +Z -Z, ISO, XY, XZ, YZ, rotate by a step angle, zoom, extents.
                      Click a node or member to select it (Select tab: All, None, Invert, Supports,
                      By group, By section, pick mode, Lock).
  Load View tab       any load case / LRFD / ASD combination, layer toggles, camera, load items.
  Warning log         assumptions and limitations that apply to the current model.
  Status bar / badge  selection counts, library counts, test status, LOADS VERIFIED badge.

Everything the dashboard shows comes from DashboardController (no Qt code) and a few drawing
functions; both are covered by the automated tests. The PyQt6 window is a thin layer on top.
If PyQt6 is not installed the program falls back to the matplotlib load viewer.

NOT included: the stiffness solution. No reactions, member forces or displacements are produced;
the diaphragm equations are generated but not enforced. Solve and the Results items are disabled.

How to run
----------
  Folder with this file, a sub-folder "library" holding the professor's 4 Excel files
  (Units_Imperial_Metric, RISA_Materials_Library_Imperial / _Metric, AISC shapes database).
  pip install numpy matplotlib openpyxl PyQt6

    python solver_rev3_dashboard.py                    dashboard (classic viewer if PyQt6 is missing)
    python solver_rev3_dashboard.py --units imperial   start the dashboard in Imperial units
    python solver_rev3_dashboard.py --input my.xlsx    start the dashboard with YOUR Excel model
    python solver_rev3_dashboard.py --classic          files + matplotlib viewer, no dashboard
    python solver_rev3_dashboard.py --verify-loads     no windows: Excel + report + PNG files + tests
    python solver_rev3_dashboard.py --test             run the automated tests
    python solver_rev3_dashboard.py --no-show          save files, open no window
  Results are written to the "output" folder.

Conventions
-----------
  Global axes : X and Z lateral, Y vertical (up). Gravity acts toward -Y.
  Load sign   : magnitude (positive) x direction factor (+1/-1) x global axis vector.
  Local axes  : x from node i to node j; y in the vertical plane, upward; z = x cross y.
  DOF order   : UX, UY, UZ, RX, RY, RZ ; number = (node - 1) x 6 + 1..6
  Loads       : always kN, kN/m, kN-m, degC (both unit systems); geometry follows the
                chosen system and is converted with the factors of the Units file.
"""

import argparse
import importlib.util
import io
import re
import sys
import unittest
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
from matplotlib.text import Text
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


##############################################################################
# 1. SETTINGS  (the things you are most likely to change)
##############################################################################

REV = 3
HERE = Path(__file__).resolve().parent

# ----------------------------------------------------------------------------
# Library files (provided by the professor) - kept in the ./library folder
# ----------------------------------------------------------------------------
# the four library files go in a folder called "library" next to this script
# (if there is no such folder, the script looks in its own folder instead)
LIB_DIR = HERE / "library" if (HERE / "library").is_dir() else HERE
UNITS_FILE = "Units_Imperial_Metric.xlsx"
SECTIONS_FILE = "aisc-shapes-database-v160-2.xlsx"
MATERIALS_FILE = {                      # one library per unit system
    "Imperial": "RISA_Materials_Library_Imperial.xlsx",
    "Metric": "RISA_Materials_Library_Metric.xlsx",
}

# ----------------------------------------------------------------------------
# Unit systems
# ----------------------------------------------------------------------------
SYSTEMS = ("Imperial", "Metric")
_WHERE = (f"\nPut the professor's library files in the folder: {HERE / 'library'}"
          "\n(Units_Imperial_Metric.xlsx, RISA_Materials_Library_Imperial.xlsx, "
          "RISA_Materials_Library_Metric.xlsx, aisc-shapes-database-v160-2.xlsx)")

DEFAULT_SYSTEM = "Metric"               # used when nothing is chosen

# ----------------------------------------------------------------------------
# Geometry
# ----------------------------------------------------------------------------
# The cube is defined by its PHYSICAL size in metres and converted to the
# selected unit system (6 m = 19.685 ft), so both systems describe the same
# structure and must give the same results. Set SIDE_M = 6.096 for a 20 ft cube.
SIDE_M = 6.0

# ----------------------------------------------------------------------------
# Member groups: beta angle, size, material
# ----------------------------------------------------------------------------
GROUPS = ("Tie Beam", "Roof Beam", "Column")
BETA_BY_GROUP = {"Tie Beam": 0.0, "Roof Beam": 0.0, "Column": 90.0}

# AISC Manual labels, looked up in the AISC Shapes Database v16.0
# Rev 3: sizes of the professor's reference model  (W310X38.7 = W12X26, W250X49.1 = W10X33)
SECTION_BY_GROUP = {"Tie Beam": "W12X26", "Roof Beam": "W12X26", "Column": "W10X33"}

# Material names are looked up in the RISA material library. For now every
# steel member is A36 (library label "A36 Gr.36"). To use another material,
# change the name here (or in the Excel file) - e.g. "A992" or "A572 Gr.50".
MATERIAL_BY_GROUP = {g: "A992" for g in GROUPS}      # Rev 3 handout: A992 (Rev 2 used "A36"; same E, weight, alpha)

# ----------------------------------------------------------------------------
# Degrees of freedom, supports
# ----------------------------------------------------------------------------
DOF_PER_NODE = 6
DOF_NAMES = ["UX", "UY", "UZ", "RX", "RY", "RZ"]           # nodal DOF
COMPONENT_NAMES = ["FX", "FY", "FZ", "MX", "MY", "MZ"]     # member-end force / moment
COMPONENT_TEXT = {
    "FX": "axial force along local x", "FY": "shear along local y",
    "FZ": "shear along local z", "MX": "torsion about local x",
    "MY": "moment about local y", "MZ": "moment about local z",
}

# restraint pattern per support type: (UX, UY, UZ, RX, RY, RZ), 1 = restrained
SUPPORT_TYPES = {
    "Free":   (0, 0, 0, 0, 0, 0),
    "Pinned": (1, 1, 1, 0, 0, 0),
    "Fixed":  (1, 1, 1, 1, 1, 1),
}

# ----------------------------------------------------------------------------
# Excel sheet names
# ----------------------------------------------------------------------------
UNITS_SHEET = "Units"
NODES_SHEET = "Nodes"
MEMBERS_SHEET = "Member Incidences"
MATERIALS_SHEET = "Materials"
SECTIONS_SHEET = "Sections"
PROPS_SHEET = "Member Properties"
NODE_DOF_SHEET = "Node DOF"
MEMBER_DOF_SHEET = "Member DOF"
AXES_SHEET = "Local Axes"
SUMMARY_SHEET = "Model Data"


##############################################################################
# 2. UNITS  (Imperial / Metric, read from Units_Imperial_Metric.xlsx)
##############################################################################

# kind -> row label in the 'Unit Systems' sheet of the Units file
QUANTITY = {
    "length": "Node coordinates",
    "section_length": "Section dimensions",
    "area": "Area",
    "inertia": "Moment of inertia",
    "force": "Force",
    "moment": "Moment",
    "stress": "Stress, modulus",
    "dist_load": "Distributed load",
    "area_load": "Area load",
    "unit_weight": "Unit weight (density)",
    "temperature": "Temperature change",
    "thermal": "Thermal coefficient",
    "deflection": "Deflection output",
    "rotation": "Rotation",
    "spring_t": "Spring stiffness (translational)",
    "spring_r": "Spring stiffness (rotational)",
}

# unit of every kind after conversion to the internal set
INTERNAL_LABEL = {
    "Imperial": {
        "length": "in", "section_length": "in", "area": "in²", "inertia": "in⁴",
        "force": "kip", "moment": "kip·in", "stress": "kip/in² (ksi)",
        "dist_load": "kip/in", "area_load": "kip/in²", "unit_weight": "kip/in³",
        "temperature": "°F", "thermal": "1/°F", "deflection": "in", "rotation": "rad",
        "spring_t": "kip/in", "spring_r": "kip·in/rad",
    },
    "Metric": {
        "length": "mm", "section_length": "mm", "area": "mm²", "inertia": "mm⁴",
        "force": "kN", "moment": "kN·mm", "stress": "kN/mm² (GPa)",
        "dist_load": "kN/mm", "area_load": "kN/mm²", "unit_weight": "kN/mm³",
        "temperature": "°C", "thermal": "1/°C", "deflection": "mm", "rotation": "rad",
        "spring_t": "kN/mm", "spring_r": "kN·mm/rad",
    },
}

_BASE_LABELS = {                        # text in the Units file -> key
    "1 inch in millimetres": "inch_mm",
    "1 pound-force in newtons": "lbf_n",
    "standard gravity": "g",
    "kip = 1000 lbf": "kip_lbf",
    "foot = 12 inches": "foot_in",
}


def normalize_system(name):
    """'imperial', 'IMPERIAL', 'Metric ' ... -> 'Imperial' / 'Metric'."""
    key = str(name).strip().lower()
    for s in SYSTEMS:
        if s.lower() == key or s.lower().startswith(key) and key:
            return s
    raise ValueError(f"Unknown unit system '{name}'. Choose one of {SYSTEMS}.")


def _num(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


@lru_cache(maxsize=None)
def _read_units_file(path):
    """Read the Units file once: base definitions, derived factors, unit labels."""
    wb = load_workbook(path, data_only=True)

    base, derived = {}, {}
    for row in wb["Conversion Factors"].iter_rows(values_only=True):
        a = str(row[0]).strip().lower() if row[0] is not None else ""
        if a in _BASE_LABELS and _num(row[1]) is not None:
            base[_BASE_LABELS[a]] = float(row[1])
        elif isinstance(row[1], str) and isinstance(row[2], str) and _num(row[3]) is not None:
            derived[(row[1].strip(), row[2].strip())] = (float(row[3]), _num(row[4]))
    missing = set(_BASE_LABELS.values()) - set(base)
    if missing:
        raise ValueError(f"{Path(path).name}: base definitions not found: {sorted(missing)}")

    table = {}
    rows = list(wb["Unit Systems"].iter_rows(values_only=True))
    start = next(i for i, r in enumerate(rows) if r[0] == "Quantity")
    for r in rows[start + 1:]:
        if r[0] is None:
            continue
        table[str(r[0]).strip()] = {"Imperial": r[1], "Metric": r[2], "internal": r[3], "note": r[4]}
    return base, derived, table


class Units:
    def __init__(self, system, lib_dir=LIB_DIR):
        self.system = normalize_system(system)
        self.path = Path(lib_dir) / UNITS_FILE
        if not self.path.exists():
            raise FileNotFoundError(f"Units file not found: {self.path}" + _WHERE)
        self.base, self.derived, self.table = _read_units_file(str(self.path))
        self._factor, self._how = self._build_factors()

    # -- factors DISPLAY -> INTERNAL ---------------------------------------------
    def _build_factors(self):
        ft = self.base["foot_in"]                    # 12 in per ft
        if self.system == "Imperial":                # internal: kip, in
            f = {
                "length": (ft, "ft to in: x 12"),
                "section_length": (1.0, "in (no change)"),
                "area": (1.0, "in² (no change)"),
                "inertia": (1.0, "in⁴ (no change)"),
                "force": (1.0, "kip (no change)"),
                "moment": (ft, "kip·ft to kip·in: x 12"),
                "stress": (1.0, "ksi = kip/in² (no change)"),
                "dist_load": (1 / ft, "kip/ft to kip/in: / 12"),
                "area_load": (1 / (self.base["kip_lbf"] * ft ** 2), "psf to kip/in²: / 1000 / 144"),
                "unit_weight": (1 / ft ** 3, "k/ft³ to k/in³: / 1728"),
                "temperature": (1.0, "°F (no change)"),
                "thermal": (1e-5, "1e-5 /°F to 1/°F: x 1e-5 (RISA stores the mantissa only)"),
                "deflection": (1.0, "in (no change)"),
                "rotation": (1.0, "rad"),
                "spring_t": (1.0, "kip/in (no change)"),
                "spring_r": (ft, "kip·ft/rad to kip·in/rad: x 12"),
            }
        else:                                        # internal: kN, mm
            f = {
                "length": (1e3, "m to mm: x 1000"),
                "section_length": (1.0, "mm (no change)"),
                "area": (1.0, "mm² (no change)"),
                "inertia": (1.0, "mm⁴ (no change)"),
                "force": (1.0, "kN (no change)"),
                "moment": (1e3, "kN·m to kN·mm: x 1000"),
                "stress": (1e-3, "MPa to kN/mm²: x 1e-3 (1 MPa = 1 N/mm²)"),
                "dist_load": (1e-3, "kN/m to kN/mm: x 1e-3"),
                "area_load": (1e-6, "kPa (kN/m²) to kN/mm²: x 1e-6"),
                "unit_weight": (1e-9, "kN/m³ to kN/mm³: x 1e-9"),
                "temperature": (1.0, "°C (no change)"),
                "thermal": (1e-6, "1e-6 /°C to 1/°C: x 1e-6"),
                "deflection": (1.0, "mm (no change)"),
                "rotation": (1.0, "rad"),
                "spring_t": (1e-3, "kN/m to kN/mm: x 1e-3"),
                "spring_r": (1e3, "kN·m/rad to kN·mm/rad: x 1000"),
            }
        return {k: v[0] for k, v in f.items()}, {k: v[1] for k, v in f.items()}

    def factor(self, kind):
        return self._factor[kind]

    def to_internal(self, kind, value):
        return None if value is None else value * self._factor[kind]

    def from_internal(self, kind, value):
        return None if value is None else value / self._factor[kind]

    # -- labels -------------------------------------------------------------------------
    def label(self, kind):
        """Full unit label from the Units file, e.g. 'MPa (N/mm²)'."""
        return str(self.table[QUANTITY[kind]][self.system]).strip()

    def short(self, kind):
        """Short label without the bracketed comment, e.g. 'MPa'."""
        return self.label(kind).split(" (")[0].strip()

    def internal_label(self, kind):
        return INTERNAL_LABEL[self.system][kind]

    @property
    def internal_set(self):
        """e.g. 'kN, mm' - the force and length units used inside the solver."""
        return f"{self.internal_label('force')}, {self.internal_label('length')}"

    # -- Imperial <-> Metric (used for geometry and for the cross-checks) ----------------------
    def derived_factor(self, imperial_unit, metric_unit):
        """'Multiply Imperial by' factor from the Conversion Factors sheet."""
        return self.derived[(imperial_unit, metric_unit)][0]

    def length_from_metres(self, metres):
        """Length in metres -> the display length unit of this system."""
        if self.system == "Metric":
            return float(metres)
        return metres / self.derived_factor("ft", "m")

    # -- rows for the Excel 'Units' sheet ---------------------------------------------------------
    def rows(self):
        return [(kind, QUANTITY[kind], self.label(kind), self.internal_label(kind),
                 self._factor[kind], self._how[kind]) for kind in QUANTITY]


##############################################################################
# 3. MATERIAL LIBRARY  (read from the RISA material library files)
##############################################################################

# header text (without the [unit]) -> attribute
_HEADERS = {
    "category": "category", "label": "label", "e": "E", "g": "G", "nu": "nu",
    "therm. coeff.": "alpha", "density": "gamma", "yield / f'c / f'm": "fy",
    "fu": "fu", "mass density": "rho",
}


def _num(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


@dataclass
class Material:
    category: str
    label: str
    E: float = None          # modulus of elasticity     (ksi | MPa)
    G: float = None          # shear modulus             (ksi | MPa)
    nu: float = None         # Poisson's ratio
    alpha: float = None      # thermal coefficient       (1e-5/degF | 1e-6/degC)
    gamma: float = None      # unit weight               (k/ft3 | kN/m3)
    fy: float = None         # yield strength            (ksi | MPa)
    fu: float = None         # ultimate strength         (ksi | MPa)
    rho: float = None        # mass density (metric library only, kg/m3)
    system: str = "Metric"
    g_from_library: bool = True
    units: dict = field(default_factory=dict)     # header unit text, e.g. {'E': 'MPa'}

    @property
    def is_structural(self):
        """True when the row has what a frame element needs (E and unit weight)."""
        return self.E is not None and self.gamma is not None and self.nu is not None

    def require_structural(self):
        if not self.is_structural:
            raise ValueError(
                f"Material '{self.label}' ({self.category}) has no E / unit weight in the "
                f"library, so it cannot be used for a frame member.")

    def internal(self, units):
        """Properties in the solver's internal units (see units.py)."""
        self.require_structural()
        G = self.G if self.G is not None else self.E / (2 * (1 + self.nu))
        return {
            "E": units.to_internal("stress", self.E),
            "G": units.to_internal("stress", G),
            "nu": self.nu,
            "alpha": units.to_internal("thermal", self.alpha),
            "gamma": units.to_internal("unit_weight", self.gamma),
            "fy": units.to_internal("stress", self.fy),
            "fu": units.to_internal("stress", self.fu),
        }

    @property
    def G_used(self):
        """G from the library, or E / (2(1+nu)) if the library leaves it blank."""
        if self.G is not None:
            return self.G
        return self.E / (2 * (1 + self.nu)) if self.is_structural else None


class MaterialLibrary:
    def __init__(self, system, lib_dir=LIB_DIR):
        self.system = normalize_system(system)
        self.path = Path(lib_dir) / MATERIALS_FILE[self.system]
        if not self.path.exists():
            raise FileNotFoundError(f"Material library not found: {self.path}" + _WHERE)
        self.materials = _read_library(str(self.path), self.system)

    # -- lookup ---------------------------------------------------------------------
    def get(self, name):
        """Case-insensitive; exact label first, then a unique prefix ('A36' -> 'A36 Gr.36')."""
        key = str(name).strip().lower()
        exact = [m for m in self.materials if m.label.lower() == key]
        if exact:
            return exact[0]
        starts = [m for m in self.materials if m.label.lower().startswith(key)] if key else []
        if len(starts) == 1:
            return starts[0]
        if len(starts) > 1:
            raise KeyError(f"Material '{name}' is ambiguous: {[m.label for m in starts]}")
        raise KeyError(f"Material '{name}' is not in {self.path.name}. "
                       f"Steel labels: {self.labels('Hot Rolled')}")

    def labels(self, category=None):
        return [m.label for m in self.materials if category in (None, m.category)]


@lru_cache(maxsize=None)
def _read_library(path, system):
    ws = load_workbook(path, data_only=True)["All Materials"]
    rows = list(ws.iter_rows(values_only=True))
    head = next(i for i, r in enumerate(rows) if r[0] == "Category")

    cols, units = {}, {}
    for c, text in enumerate(rows[head]):
        if text is None:
            continue
        name = str(text).split("[")[0].strip().lower()
        if name in _HEADERS:
            cols[_HEADERS[name]] = c
            m = re.search(r"\[(.*)\]", str(text))
            units[_HEADERS[name]] = m.group(1) if m else ""

    out = []
    for r in rows[head + 1:]:
        if r[0] is None or str(r[0]).startswith("Count"):
            break
        kw = {k: _num(r[c]) for k, c in cols.items() if k not in ("category", "label")}
        out.append(Material(category=str(r[cols["category"]]), label=str(r[cols["label"]]).strip(),
                            system=system, g_from_library=kw.get("G") is not None,
                            units=units, **kw))
    return out


##############################################################################
# 4. MEMBER SIZES  (read from the AISC Shapes Database v16.0)
##############################################################################

WEIGHT_UNIT = {"Imperial": "lb/ft", "Metric": "kg/m"}

# property -> multiplier that turns the metric column into plain mm units
_METRIC_SCALE = {"W": 1, "A": 1, "d": 1, "bf": 1, "tw": 1, "tf": 1, "rx": 1, "ry": 1,
                 "Ix": 1e6, "Iy": 1e6, "J": 1e3, "Sx": 1e3, "Sy": 1e3, "Zx": 1e3, "Zy": 1e3,
                 "Cw": 1e9}
PROPERTIES = list(_METRIC_SCALE)


def _num(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


@dataclass
class Section:
    label: str
    type: str
    props: dict            # {'Imperial': {...}, 'Metric': {...}}

    def get(self, system, name):
        return self.props[normalize_system(system)].get(name)

    def beam_props(self, system):
        """Properties a 3D frame element needs, in the section units of `system`
        (in, in2, in4 | mm, mm2, mm4), with AISC axes mapped to local axes."""
        p = self.props[normalize_system(system)]
        need = {"A": p["A"], "Iy": p["Iy"], "Iz": p["Ix"], "J": p["J"]}
        bad = [k for k, v in need.items() if v is None]
        if bad:
            raise ValueError(f"Section {self.label}: missing {bad} in the AISC database.")
        return need


class SectionLibrary:
    def __init__(self, lib_dir=LIB_DIR):
        self.path = Path(lib_dir) / SECTIONS_FILE
        if not self.path.exists():
            raise FileNotFoundError(f"AISC database not found: {self.path}" + _WHERE)
        self.sections = _read_database(str(self.path))

    def get(self, name):
        """AISC Manual label, case- and space-insensitive: 'w12x26' -> W12X26."""
        key = str(name).replace(" ", "").upper()
        try:
            return self.sections[key]
        except KeyError:
            near = [k for k in self.sections if k.startswith(key[:4])][:8]
            raise KeyError(f"Section '{name}' is not in {self.path.name}."
                           + (f" Similar: {near}" if near else "")) from None

    def labels(self, shape_type=None):
        return [s.label for s in self.sections.values() if shape_type in (None, s.type)]


@lru_cache(maxsize=None)
def _read_database(path):
    ws = load_workbook(path, read_only=True, data_only=True)["Database v16.0"]
    rows = ws.iter_rows(values_only=True)
    head = next(rows)

    # the header repeats itself: US block first, metric block second
    split = head.index("EDI_Std_Nomenclature", 2)
    idx = {"Imperial": {}, "Metric": {}}
    for name in PROPERTIES:
        idx["Imperial"][name] = head.index(name, 0, split)
        idx["Metric"][name] = head.index(name, split)
    label_col = head.index("AISC_Manual_Label")

    out = {}
    for r in rows:
        if r[label_col] is None:
            continue
        label = str(r[label_col]).replace(" ", "").upper()
        imp = {n: _num(r[c]) for n, c in idx["Imperial"].items()}
        met = {}
        for n, c in idx["Metric"].items():
            v = _num(r[c])
            met[n] = None if v is None else v * _METRIC_SCALE[n]
        out[label] = Section(label=label, type=str(r[0]), props={"Imperial": imp, "Metric": met})
    return out


##############################################################################
# 5. STRUCTURAL MODEL  (nodes, members, local axes, DOF, properties)
##############################################################################

# ----------------------------------------------------------------------------
# Nodes and members
# ----------------------------------------------------------------------------
@dataclass
class Node:
    id: int
    x: float
    y: float
    z: float
    support: str = "Free"

    @property
    def xyz(self):
        return np.array([self.x, self.y, self.z], dtype=float)

    @property
    def restraints(self):
        return SUPPORT_TYPES[self.support]

    @property
    def dofs(self):
        """Global DOF numbers of this node: (node - 1) x 6 + 1..6."""
        return [(self.id - 1) * DOF_PER_NODE + k for k in range(1, DOF_PER_NODE + 1)]


@dataclass
class Member:
    name: str
    i: int                      # start node
    j: int                      # end node
    group: str                  # Tie Beam / Roof Beam / Column
    beta: float = 0.0           # beta angle (deg)
    release_i: tuple = ()       # released components at end i, e.g. ("MZ",)
    release_j: tuple = ()       # released components at end j
    section: str = ""           # AISC label, e.g. "W12X26"
    material: str = ""          # material library label, e.g. "A36 Gr.36"

    @property
    def is_column(self):
        return self.group.lower() == "column"

    @property
    def is_pinned(self):
        return bool(self.release_i or self.release_j)


# ----------------------------------------------------------------------------
# Model
# ----------------------------------------------------------------------------
class Model:
    def __init__(self, nodes, members, units, materials, sections):
        self.nodes = {n.id: n for n in nodes}
        self.members = list(members)
        self.units = units              # units.Units
        self.materials = materials      # materials.MaterialLibrary
        self.sections = sections        # sections.SectionLibrary
        self.validate()

    # -- checks ----------------------------------------------------------------
    def validate(self):
        seen = set()
        for m in self.members:
            if m.i not in self.nodes or m.j not in self.nodes:
                raise ValueError(f"{m.name}: node {m.i} or {m.j} does not exist.")
            if m.i == m.j:
                raise ValueError(f"{m.name}: start and end node are the same.")
            key = frozenset((m.i, m.j))
            if key in seen:
                raise ValueError(f"{m.name}: duplicate member between {m.i} and {m.j}.")
            seen.add(key)
            if not m.section:
                raise ValueError(f"{m.name}: no section assigned.")
            if not m.material:
                raise ValueError(f"{m.name}: no material assigned.")
            try:
                self.section_of(m).beam_props(self.units.system)
                self.material_of(m).require_structural()
            except (KeyError, ValueError) as e:
                raise ValueError(f"{m.name}: {e.args[0]}") from None
        for n in self.nodes.values():
            if n.support not in SUPPORT_TYPES:
                raise ValueError(f"Node {n.id}: unknown support '{n.support}'.")

    # -- assignment lookups ---------------------------------------------------------------
    def section_of(self, m):
        return self.sections.get(m.section)

    def material_of(self, m):
        return self.materials.get(m.material)

    # -- geometry ----------------------------------------------------------------------------
    def end_points(self, m):
        return self.nodes[m.i].xyz, self.nodes[m.j].xyz

    def length(self, m):
        """Member length in DISPLAY units (m or ft)."""
        pi, pj = self.end_points(m)
        return float(np.linalg.norm(pj - pi))

    def length_internal(self, m):
        return self.units.to_internal("length", self.length(m))

    @property
    def edge(self):
        xs = [n.x for n in self.nodes.values()]
        return max(xs) - min(xs)

    def local_axes(self, m):
        """Unit vectors (x, y, z) of the member local axes in global components,
        including the beta rotation about local x."""
        pi, pj = self.end_points(m)
        x = (pj - pi) / np.linalg.norm(pj - pi)
        up = np.array([0.0, 1.0, 0.0])

        if abs(abs(x[1]) - 1.0) < 1e-9:          # vertical member
            z0 = np.array([0.0, 0.0, 1.0])       # limiting case: z parallel to global Z
            y0 = np.cross(z0, x)
        else:
            y0 = up - np.dot(up, x) * x          # global Y projected normal to x
            y0 /= np.linalg.norm(y0)
            z0 = np.cross(x, y0)

        b = np.radians(m.beta)
        y = np.cos(b) * y0 + np.sin(b) * z0
        z = -np.sin(b) * y0 + np.cos(b) * z0
        return x, y, z

    # -- member properties in INTERNAL units ------------------------------------------------------
    def properties(self, m):
        """Everything the element stiffness matrix needs, in internal units
        (kip & in for Imperial, kN & mm for Metric)."""
        u = self.units
        sp = self.section_of(m).beam_props(u.system)
        mp = self.material_of(m).internal(u)
        A = u.to_internal("area", sp["A"])
        Iy = u.to_internal("inertia", sp["Iy"])
        Iz = u.to_internal("inertia", sp["Iz"])
        J = u.to_internal("inertia", sp["J"])
        return {
            "L": self.length_internal(m), "A": A, "Iy": Iy, "Iz": Iz, "J": J,
            "E": mp["E"], "G": mp["G"], "nu": mp["nu"], "gamma": mp["gamma"],
            "EA": mp["E"] * A, "EIy": mp["E"] * Iy, "EIz": mp["E"] * Iz, "GJ": mp["G"] * J,
            "w": mp["gamma"] * A,                # self-weight per unit length (F/L)
        }

    # -- degrees of freedom ------------------------------------------------------------------------------
    @property
    def n_dof(self):
        return DOF_PER_NODE * len(self.nodes)

    def restrained_dofs(self):
        out = []
        for n in self.nodes.values():
            out += [d for d, r in zip(n.dofs, n.restraints) if r]
        return out

    def member_end_dofs(self, m):
        """12 member-end DOF: 6 at end i followed by 6 at end j."""
        rows = []
        for end, nid, rel in (("i", m.i, m.release_i), ("j", m.j, m.release_j)):
            for k in range(DOF_PER_NODE):
                rows.append({
                    "member": m.name, "end": end, "node": nid, "local": k + 1,
                    "direction": DOF_NAMES[k], "component": COMPONENT_NAMES[k],
                    "dof": (nid - 1) * DOF_PER_NODE + k + 1,
                    "released": COMPONENT_NAMES[k] in rel,
                })
        return rows

    # -- distinct assignments (used by the plot panel and Excel) -----------------------------------------------
    def used_materials(self):
        seen = {}
        for m in self.members:
            seen.setdefault(m.material, self.material_of(m))
        return list(seen.values())

    def used_sections(self):
        seen = {}
        for m in self.members:
            seen.setdefault(m.section, self.section_of(m))
        return list(seen.values())


# ----------------------------------------------------------------------------
# The 6 m cube (converted to the selected unit system)
# ----------------------------------------------------------------------------
def build_cube_model(units, materials, sections, side_m=SIDE_M, section_by_group=None, material_by_group=None):
    """Cube frame. Nodes 1-4 base (pinned supports), 5-8 roof, same plan order.
    Beams parallel to global X are pinned (MZ released) at both ends.
    Section and material of each group come from config.py unless section_by_group /
    material_by_group ({group: label}) are given (the dashboard uses this)."""
    section_by_group = {**SECTION_BY_GROUP, **(section_by_group or {})}
    material_by_group = {**MATERIAL_BY_GROUP, **(material_by_group or {})}
    s = units.length_from_metres(side_m)
    coords = [
        (1, 0, 0, 0), (2, s, 0, 0), (3, s, 0, s), (4, 0, 0, s),
        (5, 0, s, 0), (6, s, s, 0), (7, s, s, s), (8, 0, s, s),
    ]
    nodes = [Node(n, x, y, z, "Pinned" if y == 0 else "Free") for n, x, y, z in coords]

    pairs = [
        (1, 2, "Tie Beam"), (2, 3, "Tie Beam"), (3, 4, "Tie Beam"), (4, 1, "Tie Beam"),
        (5, 6, "Roof Beam"), (6, 7, "Roof Beam"), (7, 8, "Roof Beam"), (8, 5, "Roof Beam"),
        (1, 5, "Column"), (2, 6, "Column"), (3, 7, "Column"), (4, 8, "Column"),
    ]
    by_id = {n.id: n for n in nodes}
    members = []
    for k, (i, j, group) in enumerate(pairs, start=1):
        d = by_id[j].xyz - by_id[i].xyz
        along_x = abs(d[0]) > 0 and abs(d[1]) < 1e-9 and abs(d[2]) < 1e-9
        rel = ("MZ",) if (group != "Column" and along_x) else ()
        members.append(Member(
            f"M{k}", i, j, group, BETA_BY_GROUP[group], rel, rel,
            section=sections.get(section_by_group[group]).label,       # canonical AISC label
            material=materials.get(material_by_group[group]).label,    # canonical library label
        ))
    return Model(nodes, members, units, materials, sections)


##############################################################################
# 6. EXCEL OUTPUT / INPUT
##############################################################################

ARIAL = "Arial"
BLUE = "0000FF"                      # input cells
HEAD_FILL = PatternFill("solid", start_color="D9E1F2")
LEGEND = ["Blue = input (edit these cells).", "Black = formula / calculated."]


# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------
def _release_text(rel):
    return ",".join(rel) if rel else "-"


def _parse_release(value):
    if value is None:
        return ()
    s = str(value).upper().replace(" ", "")
    if s in ("", "-", "NONE"):
        return ()
    tokens = tuple(t for t in s.split(",") if t)
    for t in tokens:
        if t not in COMPONENT_NAMES:
            raise ValueError(f"Unknown release '{t}'. Use {COMPONENT_NAMES}.")
    return tokens


def _header(ws, headers, row=1, widths=None):
    for c, text in enumerate(headers, start=1):
        cell = ws.cell(row=row, column=c, value=text)
        cell.font = Font(name=ARIAL, bold=True)
        cell.fill = HEAD_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(c)].width = (widths or {}).get(c, 15)
    ws.row_dimensions[row].height = 32


def _sheet(ws, headers, widths=None):
    _header(ws, headers, 1, widths)
    ws.freeze_panes = "A2"


def _finish(ws, n_cols, input_cols=(), first_row=2, formats=None):
    """Arial everywhere, blue for input columns, optional number formats {col: fmt}."""
    for row in ws.iter_rows(min_row=first_row, max_col=n_cols):
        for cell in row:
            is_input = cell.column in input_cols
            cell.font = Font(name=ARIAL, color=BLUE if is_input else "000000")
            cell.alignment = Alignment(horizontal="center")
            if formats and cell.column in formats:
                cell.number_format = formats[cell.column]


def _note(ws, col, lines, row=1):
    for r, text in enumerate(lines, start=row):
        ws.cell(row=r, column=col, value=text).font = Font(name=ARIAL, italic=True, size=9)


def _table(ws, headers, rows, input_cols=(), formats=None, widths=None, note_col=None, notes=()):
    _sheet(ws, headers, widths)
    for r in rows:
        ws.append(list(r))
    _finish(ws, len(headers), input_cols, formats=formats)
    if note_col:
        _note(ws, note_col, list(notes))


# ----------------------------------------------------------------------------
# write
# ----------------------------------------------------------------------------
def write_excel(model, path):
    u = model.units
    nodes = list(model.nodes.values())
    members = model.members
    nN, nM = len(nodes), len(members)
    n_last, m_last = nN + 1, nM + 1
    mats = model.used_materials()
    secs = model.used_sections()
    mat_last, sec_last = len(mats) + 1, len(secs) + 1
    L = u.short("length")

    wb = Workbook()

    # ---- Units -------------------------------------------------------------------
    ws = wb.active
    ws.title = UNITS_SHEET
    _header(ws, ["Item", "Value", "Note"], 1, {1: 30, 2: 24, 3: 62, 4: 18, 5: 60})
    info = [
        ("Unit system", u.system, "Chosen with --units (or the prompt) when the file is generated. The solver reads it back."),
        ("Internal length unit", u.internal_label("length"), "All stiffness terms are formed in these internal units."),
        ("Internal force unit", u.internal_label("force"), ""),
        ("Materials library", MATERIALS_FILE[u.system], "Read from the library folder; add materials there."),
        ("Section database", SECTIONS_FILE, "AISC Shapes Database v16.0"),
        ("Units file", UNITS_FILE, "Source of every factor below."),
    ]
    for r in info:
        ws.append(list(r))
    ws.append([])
    thead = 9                                             # header row of the factor table
    _header(ws, ["Quantity", "Display unit", "Internal unit", "Factor display to internal", "Derivation"], thead)
    ws.column_dimensions["C"].width = 62
    fac = {}                                              # kind -> absolute cell address
    for r, (kind, name, disp, internal, f, how) in enumerate(u.rows(), start=thead + 1):
        ws.append([name, disp, internal, f, how])
        fac[kind] = f"{UNITS_SHEET}!$D${r}"
    for row in ws.iter_rows(min_row=2, max_col=5):
        for cell in row:
            if cell.row == thead:
                continue
            cell.font = Font(name=ARIAL, color=BLUE if cell.column == 4 and cell.row > thead else "000000")
            cell.alignment = Alignment(horizontal="left" if cell.column in (1, 3, 5) or cell.row < thead else "center")
    ws["B2"].font = Font(name=ARIAL, bold=True, color=BLUE)
    for r in range(thead + 1, thead + 1 + len(u.rows())):
        ws.cell(row=r, column=4).number_format = "0.000E+00"
    r0 = thead + len(u.rows()) + 3
    ws.cell(row=r0 - 1, column=1, value="Base definitions (exact), read from the Units file").font = Font(name=ARIAL, bold=True)
    for k, (label, key) in enumerate([("1 inch in millimetres", "inch_mm"), ("1 pound-force in newtons", "lbf_n"),
                                      ("Standard gravity (m/s²)", "g"), ("Kip in lbf", "kip_lbf"),
                                      ("Foot in inches", "foot_in")]):
        ws.cell(row=r0 + k, column=1, value=label).font = Font(name=ARIAL)
        c = ws.cell(row=r0 + k, column=2, value=u.base[key])
        c.font = Font(name=ARIAL, color=BLUE)
        c.alignment = Alignment(horizontal="center")
    ws.freeze_panes = "A2"

    # ---- Nodes -------------------------------------------------------------------------
    ws = wb.create_sheet(NODES_SHEET)
    heads = ["Node", f"X ({L})", f"Y ({L})", f"Z ({L})", "Support",
             "UX", "UY", "UZ", "RX", "RY", "RZ", "DOF from", "DOF to"]
    _sheet(ws, heads)
    for r, n in enumerate(nodes, start=2):
        ws.append([
            n.id, n.x, n.y, n.z, n.support,
            *[f'=IF(OR($E{r}="Pinned",$E{r}="Fixed"),1,0)'] * 3,
            *[f'=IF($E{r}="Fixed",1,0)'] * 3,
            f"=(A{r}-1)*{DOF_PER_NODE}+1", f"=A{r}*{DOF_PER_NODE}",
        ])
    _finish(ws, len(heads), input_cols=(1, 2, 3, 4, 5), formats={2: "0.000", 3: "0.000", 4: "0.000"})
    _note(ws, 15, LEGEND + [
        f"Coordinates in {L}. X and Z = global lateral, Y = global vertical.",
        "Support: Free / Pinned / Fixed.  Restraint flags: 1 = restrained.",
        "Pinned = UX, UY, UZ restrained.  Fixed = all six restrained.",
    ])

    # ---- Member Incidences ------------------------------------------------------------------
    ws = wb.create_sheet(MEMBERS_SHEET)
    heads = ["Member", "i (start node)", "j (end node)", "Group", "Beta (deg)",
             "Release i", "Release j", "Section", "Material", f"Length ({L})"]
    _sheet(ws, heads, widths={4: 14, 8: 12, 9: 14})
    nr = f"{NODES_SHEET}!$A$2:$A${n_last}"

    def coord(col, ref):
        return f"INDEX({NODES_SHEET}!${col}$2:${col}${n_last},MATCH({ref},{nr},0))"

    for r, m in enumerate(members, start=2):
        dx = f"({coord('B', f'$C{r}')}-{coord('B', f'$B{r}')})^2"
        dy = f"({coord('C', f'$C{r}')}-{coord('C', f'$B{r}')})^2"
        dz = f"({coord('D', f'$C{r}')}-{coord('D', f'$B{r}')})^2"
        ws.append([m.name, m.i, m.j, m.group, m.beta,
                   _release_text(m.release_i), _release_text(m.release_j),
                   m.section, m.material, f"=SQRT({dx}+{dy}+{dz})"])
    _finish(ws, len(heads), input_cols=tuple(range(1, 10)), formats={10: "0.000"})
    _note(ws, 12, LEGEND + [
        "i = start node, j = end node (node numbers from the Nodes tab).",
        "Beta = rotation of local y-z about local x (deg).",
        "Release: component(s) with zero moment/force at that end, e.g. MZ",
        "(pinned about local z). Use '-' for a fully connected end.",
        "Section = AISC Manual label (Sections tab). Material = RISA library label (Materials tab).",
        "Any shape in the AISC database and any material in the library can be typed here.",
    ])

    # ---- Materials -----------------------------------------------------------------------------
    ws = wb.create_sheet(MATERIALS_SHEET)
    heads = ["Label", "Category", f"E ({u.short('stress')})", f"G ({u.short('stress')})", "Nu",
             f"Thermal coeff. ({u.short('thermal')})", f"Unit weight ({u.short('unit_weight')})",
             f"Fy ({u.short('stress')})", f"Fu ({u.short('stress')})"]
    _table(ws, heads,
           [(m.label, m.category, m.E, m.G_used, m.nu, m.alpha, m.gamma, m.fy, m.fu) for m in mats],
           input_cols=tuple(range(1, 10)), widths={1: 16, 6: 20, 7: 20},
           formats={3: "#,##0.0", 4: "#,##0.0", 6: "0.00", 7: "0.00", 8: "0.0", 9: "0.0"},
           note_col=11, notes=LEGEND + [
               f"Copied from {MATERIALS_FILE[u.system]} (sheet 'All Materials'); one row per material used.",
               "If the library leaves G blank, G = E / (2(1+Nu)) is used.",
               "To add a material: use its label in the Material column of Member Incidences.",
           ])

    # ---- Sections -----------------------------------------------------------------------------------
    sysname = u.system
    wt = WEIGHT_UNIT[sysname]
    sl = u.short("section_length")
    heads = ["Label", "Type", f"Weight ({wt})", f"A ({u.short('area')})", f"d ({sl})", f"bf ({sl})",
             f"tw ({sl})", f"tf ({sl})", f"Ix strong ({u.short('inertia')})", f"Iy weak ({u.short('inertia')})",
             f"J ({u.short('inertia')})", f"Sx ({sl}³)", f"Sy ({sl}³)"]
    ws = wb.create_sheet(SECTIONS_SHEET)
    rows = [(s.label, s.type, *[s.get(sysname, k) for k in ("W", "A", "d", "bf", "tw", "tf", "Ix", "Iy", "J", "Sx", "Sy")])
            for s in secs]
    big = "#,##0" if sysname == "Metric" else "#,##0.00"
    _table(ws, heads, rows, input_cols=tuple(range(1, 14)), widths={9: 18, 10: 18},
           formats={3: "0.0", 4: big, 5: "0.00", 6: "0.00", 7: "0.000", 8: "0.000",
                    9: big, 10: big, 11: big, 12: big, 13: big},
           note_col=15, notes=LEGEND + [
               f"Copied from {SECTIONS_FILE} ({sysname} block, converted to plain {sl} units).",
               "AISC Ix (strong axis) is used as member Iz; AISC Iy (weak axis) as member Iy.",
               "See the Member Properties tab.",
           ])

    # ---- Member Properties (internal units, formulas) ------------------------------------------------------
    ws = wb.create_sheet(PROPS_SHEET)
    il = u.internal_label
    heads = ["Member", "Section", "Material", f"L ({il('length')})", f"A ({il('area')})",
             f"Iy ({il('inertia')})", f"Iz ({il('inertia')})", f"J ({il('inertia')})",
             f"E ({il('stress')})", f"G ({il('stress')})", f"Unit weight ({il('unit_weight')})",
             f"EA ({il('force')})", f"EIy ({il('force')}·{il('length')}²)", f"EIz ({il('force')}·{il('length')}²)",
             f"GJ ({il('force')}·{il('length')}²)", f"Self-weight ({il('dist_load')})"]
    _sheet(ws, heads, widths={i: 17 for i in range(4, 17)})
    ws.row_dimensions[1].height = 46
    sec_rng = f"{SECTIONS_SHEET}!$A$2:$A${sec_last}"
    mat_rng = f"{MATERIALS_SHEET}!$A$2:$A${mat_last}"

    def sec_col(col, r):
        return f"INDEX({SECTIONS_SHEET}!${col}$2:${col}${sec_last},MATCH($B{r},{sec_rng},0))"

    def mat_col(col, r):
        return f"INDEX({MATERIALS_SHEET}!${col}$2:${col}${mat_last},MATCH($C{r},{mat_rng},0))"

    mi = f"'{MEMBERS_SHEET}'"
    for r, m in enumerate(members, start=2):
        ws.append([
            f"={mi}!A{r}", f"={mi}!H{r}", f"={mi}!I{r}",
            f"={mi}!J{r}*{fac['length']}",
            f"={sec_col('D', r)}*{fac['area']}",
            f"={sec_col('J', r)}*{fac['inertia']}",       # local Iy = AISC Iy (weak)
            f"={sec_col('I', r)}*{fac['inertia']}",       # local Iz = AISC Ix (strong)
            f"={sec_col('K', r)}*{fac['inertia']}",       # J
            f"={mat_col('C', r)}*{fac['stress']}",
            f"={mat_col('D', r)}*{fac['stress']}",
            f"={mat_col('G', r)}*{fac['unit_weight']}",
            f"=I{r}*E{r}", f"=I{r}*F{r}", f"=I{r}*G{r}", f"=J{r}*H{r}",
            f"=K{r}*E{r}",
        ])
    _finish(ws, len(heads), formats={4: "#,##0.000", 5: "#,##0.000", 6: "0.000E+00", 7: "0.000E+00",
                                      8: "0.000E+00", 9: "#,##0.000", 10: "#,##0.000", 11: "0.000E+00",
                                      12: "#,##0.0", 13: "0.000E+00", 14: "0.000E+00", 15: "0.000E+00",
                                      16: "0.000E+00"})
    _note(ws, 18, [
        f"All values are in the INTERNAL units: {u.internal_set}.",
        "They are the section and material tables multiplied by the factors on the Units tab.",
        "Iy = AISC Iy (weak axis), Iz = AISC Ix (strong axis), so MZ is a strong-axis moment.",
        "EA, EIy, EIz, GJ are the stiffness terms of the element stiffness matrix.",
        "Self-weight per length = unit weight x A.",
    ])

    # ---- Node DOF ---------------------------------------------------------------------------------------
    ws = wb.create_sheet(NODE_DOF_SHEET)
    heads = ["Node", "Local DOF", "Direction", "Global DOF no.", "Restraint (1 = restrained)", "Status"]
    _sheet(ws, heads, widths={5: 24})
    for r, (n, k) in enumerate(((n, k) for n in nodes for k in range(1, 7)), start=2):
        ws.append([
            n.id, k, DOF_NAMES[k - 1], f"=(A{r}-1)*{DOF_PER_NODE}+B{r}",
            f"=INDEX({NODES_SHEET}!$F$2:$K${n_last},MATCH(A{r},{nr},0),B{r})",
            f'=IF(E{r}=1,"Restrained","Active")',
        ])
    _finish(ws, len(heads))
    _note(ws, 8, ["Global DOF no. = (node - 1) x 6 + local DOF.",
                  "UX, UY, UZ = translations along global X, Y, Z.",
                  "RX, RY, RZ = rotations about global X, Y, Z."])

    # ---- Member DOF ------------------------------------------------------------------------------------------
    ws = wb.create_sheet(MEMBER_DOF_SHEET)
    heads = ["Member", "End", "Node", "Local DOF", "Direction", "Component",
             "Global DOF no.", "Released (1 = yes)"]
    _sheet(ws, heads, widths={8: 20})
    mr = f"'{MEMBERS_SHEET}'!$A$2:$A${m_last}"
    for r, row in enumerate((d for m in members for d in model.member_end_dofs(m)), start=2):
        end_col = f'IF(B{r}="i",1,2)'
        ws.append([
            row["member"], row["end"],
            f"=INDEX('{MEMBERS_SHEET}'!$B$2:$C${m_last},MATCH(A{r},{mr},0),{end_col})",
            row["local"], row["direction"], row["component"],
            f"=(C{r}-1)*{DOF_PER_NODE}+D{r}",
            f"=IF(ISNUMBER(SEARCH(F{r},INDEX('{MEMBERS_SHEET}'!$F$2:$G${m_last},"
            f"MATCH(A{r},{mr},0),{end_col}))),1,0)",
        ])
    _finish(ws, len(heads))
    md_last = 1 + nM * 12
    _note(ws, 10, ["12 DOF per member: 6 at end i, then 6 at end j.",
                   "Released = 1 means that member-end force/moment is zero",
                   "(end is pinned for that component)."])

    # ---- Local Axes ---------------------------------------------------------------------------------------------------
    ws = wb.create_sheet(AXES_SHEET)
    heads = ["Member", "Group", "Beta (deg)",
             "x_local: X", "x_local: Y", "x_local: Z",
             "y_local: X", "y_local: Y", "y_local: Z",
             "z_local: X", "z_local: Y", "z_local: Z"]
    _sheet(ws, heads, widths={2: 14})
    for m in members:
        x, y, z = model.local_axes(m)
        ws.append([m.name, m.group, m.beta, *[round(float(v), 6) + 0.0 for v in (*x, *y, *z)]])
    _finish(ws, len(heads), formats={c: "0.000" for c in range(4, 13)})
    _note(ws, 14, ["Components of each local unit vector along global X, Y, Z",
                   "(direction cosines), including the beta rotation.",
                   "Calculated by the Python script (values, not formulas)."])

    # ---- Model Data ----------------------------------------------------------------------------------------------------------
    ws = wb.create_sheet(SUMMARY_SHEET)
    _sheet(ws, ["Item", "Value", "Note"], widths={1: 30, 2: 22, 3: 62})
    mem = f"'{MEMBERS_SHEET}'"
    items = [  # (key, label, value / formula with {key} placeholders, note)
        ("sys", "Unit system", f"={UNITS_SHEET}!B2", "Display units; solver works in the internal units"),
        ("int", "Solver internal units", u.internal_set, "force, length"),
        ("edge", f"Cube edge ({L})", f"=MAX({NODES_SHEET}!$B$2:$B${n_last})-MIN({NODES_SHEET}!$B$2:$B${n_last})", "Extent of X coordinates"),
        ("nn", "Nodes", f"=COUNT({NODES_SHEET}!$A$2:$A${n_last})", ""),
        ("nm", "Members", f"=COUNTA({mem}!$A$2:$A${m_last})", ""),
        ("axes", "Global X / Z", "lateral", ""),
        ("axy", "Global Y", "vertical (up)", ""),
        ("sup", "Support type (bottom nodes)", "Pinned", "UX, UY, UZ restrained; RX, RY, RZ released"),
        ("dpn", "DOF per node", DOF_PER_NODE, "3 translations + 3 rotations"),
        ("tot", "Total DOF", "={nn}*{dpn}", "Nodes x DOF per node"),
        ("res", "Restrained DOF", f"=SUM({NODES_SHEET}!$F$2:$K${n_last})", "Sum of restraint flags on the Nodes tab"),
        ("act", "Active DOF", "={tot}-{res}", "Total - restrained"),
        ("rel", "Released member-end DOF", f"=SUM('{MEMBER_DOF_SHEET}'!$H$2:$H${md_last})", "MZ at ends i and j of the X-direction beams"),
        ("med", "Member-end DOF", f"=COUNTA('{MEMBER_DOF_SHEET}'!$A$2:$A${md_last})", "12 per member"),
        ("nmat", "Materials used", f"=COUNTA({MATERIALS_SHEET}!$A$2:$A${mat_last})", "See Materials tab"),
        ("nsec", "Section sizes used", f"=COUNTA({SECTIONS_SHEET}!$A$2:$A${sec_last})", "See Sections tab"),
    ]
    for g in dict.fromkeys(m.group for m in members):
        rng_g = f"{mem}!$D$2:$D${m_last}"
        items.append((f"b_{g}", f"Beta - {g} (deg)", f'=INDEX({mem}!$E$2:$E${m_last},MATCH("{g}",{rng_g},0))', ""))
        items.append((f"s_{g}", f"Section - {g}", f'=INDEX({mem}!$H$2:$H${m_last},MATCH("{g}",{rng_g},0))', "AISC label"))
        items.append((f"m_{g}", f"Material - {g}", f'=INDEX({mem}!$I$2:$I${m_last},MATCH("{g}",{rng_g},0))', "Library label"))
    addr = {key: f"B{i}" for i, (key, *_rest) in enumerate(items, start=2)}
    for key, label, value, note in items:
        if isinstance(value, str) and value.startswith("="):
            value = value.format(**addr) if "{" in value and "INDEX" not in value else value
        ws.append([label, value, note])
    _finish(ws, 3)
    for r in range(2, len(items) + 2):
        ws.cell(row=r, column=1).alignment = Alignment(horizontal="left")
        ws.cell(row=r, column=3).alignment = Alignment(horizontal="left")
    ws[addr["dpn"]].font = Font(name=ARIAL, color=BLUE)     # the only hard-coded number on this tab
    ws[addr["edge"]].number_format = "0.000"

    wb.save(path)
    return path


# ----------------------------------------------------------------------------
# read
# ----------------------------------------------------------------------------
def _read_table(ws, n_cols):
    rows = []
    for row in ws.iter_rows(min_row=2, max_col=n_cols, values_only=True):
        if row[0] in (None, ""):
            break
        rows.append(row)
    return rows


def _canon(library, name):
    """'w14x48' -> 'W14X48', 'A36' -> 'A36 Gr.36'. Unknown names are returned unchanged
    so that Model.validate() reports them with a clear message."""
    name = str(name).strip()
    try:
        return library.get(name).label
    except KeyError:
        return name


def read_excel(path, lib_dir=LIB_DIR):
    """Build a Model from the input columns of the workbook. The unit system comes
    from Units!B2; materials and sections are looked up in the library files."""
    wb = load_workbook(path, data_only=True)
    system = wb[UNITS_SHEET]["B2"].value
    units = Units(system, lib_dir)
    materials = MaterialLibrary(units.system, lib_dir)
    sections = SectionLibrary(lib_dir)

    nodes = [Node(int(r[0]), float(r[1]), float(r[2]), float(r[3]), str(r[4]).strip().title())
             for r in _read_table(wb[NODES_SHEET], 5)]
    members = [Member(str(r[0]), int(r[1]), int(r[2]), str(r[3]).strip(), float(r[4] or 0.0),
                      _parse_release(r[5]), _parse_release(r[6]),
                      section=_canon(sections, r[7]), material=_canon(materials, r[8]))
               for r in _read_table(wb[MEMBERS_SHEET], 9)]
    return Model(nodes, members, units, materials, sections)


##############################################################################
# 7. DIAGRAM AND CONSOLE SUMMARY
##############################################################################

C_BEAM, C_COLUMN = "#1f4fd8", "#0b7a5a"
C_LX, C_LY, C_LZ = "#d62728", "#2ca02c", "#9467bd"
C_GX, C_GY, C_GZ = "#e07b00", "#0057b8", "#8b4513"
C_SUP, C_FREE = "#c00000", "#ff5050"
C_LABEL = "#12326e"


def _p(v):
    """Global (X, Y, Z) -> matplotlib 3D order (X, Z, Y) so that Y is vertical."""
    return v[0], v[2], v[1]


def _arrow(ax, origin, vec, color, lw=2.4, ratio=0.28, zorder=4):
    ox, oy, oz = _p(origin)
    vx, vy, vz = _p(vec)
    ax.quiver(ox, oy, oz, vx, vy, vz, color=color, linewidth=lw,
              arrow_length_ratio=ratio, zorder=zorder)


def _draw_pinned_support(ax, xyz, w, h):
    """Pyramid whose apex is on the node (pinned support symbol)."""
    x, y, z = xyz
    apex = (x, z, y)
    b = [(x - w, z - w, y - h), (x + w, z - w, y - h), (x + w, z + w, y - h), (x - w, z + w, y - h)]
    faces = [[apex, b[0], b[1]], [apex, b[1], b[2]], [apex, b[2], b[3]], [apex, b[3], b[0]], b]
    ax.add_collection3d(Poly3DCollection(faces, facecolors="#6a6a6a", edgecolors="black",
                                         linewidths=1.2, zorder=2))
    for f in (0.35, 0.65):                       # ground-hatch style rings
        ww, yy = w * f, y - h * f
        ring = [(x - ww, z - ww, yy), (x + ww, z - ww, yy), (x + ww, z + ww, yy),
                (x - ww, z + ww, yy), (x - ww, z - ww, yy)]
        ax.plot(*zip(*ring), color="#2b2b2b", lw=0.8, zorder=2)


# ----------------------------------------------------------------------------
# data panels (right side of the figure)
# ----------------------------------------------------------------------------
def _row(k, v=""):
    return f"    {k:<17}{v}"


def _panel_model(model):
    u = model.units
    nodes = list(model.nodes.values())
    members = model.members
    sup = [n for n in nodes if n.support != "Free"]
    sup_types = sorted({n.support for n in sup})
    pattern = SUPPORT_TYPES[sup_types[0]] if len(sup_types) == 1 else None
    restrained = ", ".join(d for d, r in zip(DOF_NAMES, pattern) if r) if pattern else "mixed"
    released = ", ".join(d for d, r in zip(DOF_NAMES, pattern) if not r) if pattern else "mixed"

    pinned = [m for m in members if m.is_pinned]
    comps = sorted({c for m in pinned for c in (*m.release_i, *m.release_j)})
    both = all(m.release_i and m.release_j for m in pinned)
    comp_text = f"{comps[0]}, {COMPONENT_TEXT[comps[0]]}" if len(comps) == 1 else (", ".join(comps) or "none")
    rel_dof = sum(len(m.release_i) + len(m.release_j) for m in members)
    n_res = len(model.restrained_dofs())

    lines = [f"MODEL DATA - REV. {REV}", "",
             "Units",
             _row("System", u.system),
             _row("Coordinates", u.short("length")),
             _row("Sections", u.short("section_length")),
             _row("Force / stress", f"{u.short('force')}, {u.short('stress')}"),
             _row("Solver internal", u.internal_set), "",
             "Geometry",
             _row("Cube edge", f"{model.edge:.4g} {u.short('length')}"),
             _row("Nodes / members", f"{len(nodes)} / {len(members)}"),
             _row("Global axes", "X, Z lateral; Y up"), "",
             "Supports",
             _row("Type", ", ".join(t.lower() for t in sup_types) or "none"),
             _row("Nodes", ", ".join(str(n.id) for n in sup)),
             _row("Restrained", restrained),
             _row("Released", released), "",
             "Nodal degrees of freedom",
             _row("DOF per node", DOF_PER_NODE),
             _row("Total / active", f"{model.n_dof} / {model.n_dof - n_res}"),
             _row("Restrained DOF", n_res),
             _row("Numbering", "(node - 1) x 6 + 1..6"), "",
             "Member end releases",
             _row("Pinned members", ", ".join(m.name.lstrip("M") for m in pinned) or "none"),
             _row("Pattern", "Pinned i and j" if both else "Pinned at one/both ends"),
             _row("Component", comp_text),
             _row("Released end DOF", rel_dof),
             _row("Member end DOF", f"{12 * len(members)} (12 per member)"),
             _row("Symbol", "hollow circle")]
    return "\n".join(lines)


def _panel_assign(model):
    u = model.units
    members = model.members
    groups = list(dict.fromkeys(m.group for m in members))
    first = {g: next(m for m in members if m.group == g) for g in groups}
    lines = ["MEMBER SIZES AND MATERIAL", "", "Sections (AISC v16.0)"]
    for g in groups:
        lines.append(_row(g, first[g].section))
    lines += ["", "Material"]
    mats = model.used_materials()
    for mat in mats:
        who = [g for g in groups if first[g].material == mat.label]
        lines.append(_row(mat.label, "all steel" if len(mats) == 1 else ", ".join(who)))
        lines.append(_row("E", f"{mat.E:,.0f} {u.short('stress')}"))
        lines.append(_row("Fy", f"{mat.fy:.4g} {u.short('stress')}"))
        lines.append(_row("Unit weight", f"{mat.gamma:.4g} {u.short('unit_weight')}"))
    lines += ["", "Beta angles"]
    for g in groups:
        lines.append(_row(g, f"{first[g].beta:g} deg"))
    lines += ["", "Local axes",
              "    x: node i to node j",
              "    y: vertical plane, upward",
              "    z: completes right-handed set",
              "    Columns (beta 0): z || global Z;",
              "    beta rotates y-z about local x"]
    return "\n".join(lines)


# ----------------------------------------------------------------------------
# main figure
# ----------------------------------------------------------------------------
BASE_FIG_SIZE = (21.0, 11.5)       # inches: the size the layout was designed for
SCREEN_FIG_SIZE = (16.0, 9.0)      # inches: size used for the on-screen window


def _scale_text(fig):
    """Scale every text in the figure with the window size. Font sizes are in points but
    positions are fractions of the window, so in a small window the side panels would grow
    into each other (and into the legend). Scaling the text keeps the proportions of the PNG."""
    w, h = fig.get_size_inches()
    factor = max(0.3, min(w / BASE_FIG_SIZE[0], h / BASE_FIG_SIZE[1], 1.6))
    for t in fig.findobj(Text):
        if not hasattr(t, "_base_fs"):
            t._base_fs = t.get_fontsize()
        t.set_fontsize(t._base_fs * factor)


def _show_fitted(fig):
    """Open the window at a size that fits a normal screen, keep the text proportional
    when the window is resized, and maximise it when the backend allows."""
    fig.set_size_inches(*SCREEN_FIG_SIZE)
    _scale_text(fig)
    fig.canvas.mpl_connect("resize_event", lambda ev: (_scale_text(fig), fig.canvas.draw_idle()))
    try:                                      # maximise (Tk or Qt window)
        mgr = plt.get_current_fig_manager()
        try:
            mgr.window.state("zoomed")
        except Exception:
            mgr.window.showMaximized()
    except Exception:
        pass
    plt.show()


def plot_structure(model, save_to=None, show=True):
    u = model.units
    L = u.short("length")
    k = model.edge / 6.0                     # drawing scale (1.0 for the 6 m cube)

    fig = plt.figure(figsize=(21, 11.5))
    ax = fig.add_axes([0.11, 0.0, 0.62, 0.93], projection="3d")
    ax.computed_zorder = False               # draw in the zorder set below

    axis_len = 1.0 * k
    pin_frac = 0.09                          # pinned circle sits 9 % of L from the end

    # ---- members, pinned circles, local axes, member labels ----------------------
    for m in model.members:
        pi, pj = model.end_points(m)
        color = C_COLUMN if m.is_column else C_BEAM
        ax.plot(*zip(_p(pi), _p(pj)), color=color, lw=4.2, solid_capstyle="round", zorder=1)

        for rel, pt, sign in ((m.release_i, pi, +1), (m.release_j, pj, -1)):
            if rel:
                pos = pt + sign * pin_frac * (pj - pi)
                ax.scatter(*_p(pos), s=120, facecolors="white", edgecolors="black",
                           linewidths=2.6, depthshade=False, zorder=6)

        mid = (pi + pj) / 2
        x, y, z = model.local_axes(m)
        _arrow(ax, mid, axis_len * x, C_LX)
        _arrow(ax, mid, axis_len * y, C_LY)
        _arrow(ax, mid, axis_len * z, C_LZ)

        label = m.name
        if m.is_pinned:
            label += " [" + ",".join(sorted({*m.release_i, *m.release_j})) + "]"
        if abs(m.beta) > 1e-9:
            label += f" (β={m.beta:g}°)"
        lx, ly, lz = _p(mid + k * np.array([0.08, 0.10, 0.0]))
        ax.text(lx, ly, lz, label, color=C_LABEL, fontsize=10.5, fontweight="bold",
                ha="left", va="bottom", zorder=9)

    # ---- supports -------------------------------------------------------------------
    for n in model.nodes.values():
        if n.support == "Pinned":
            _draw_pinned_support(ax, n.xyz, w=0.45 * k, h=0.8 * k)

    # ---- nodes and labels ---------------------------------------------------------------
    for n in model.nodes.values():
        supported = n.support != "Free"
        ax.scatter(*_p(n.xyz), s=110, color=C_SUP if supported else C_FREE,
                   edgecolors="black", linewidths=1.2, depthshade=False, zorder=5)
        d = n.dofs
        tx, ty, tz = _p(n.xyz + k * np.array([0.3, 0.0, 0.3]))
        ax.text(tx, ty, tz, f"N{n.id}\nDOF {d[0]}-{d[-1]}", fontsize=13, fontweight="bold",
                ha="left", va="bottom", zorder=10)

    ax.scatter(0, 0, 0, marker="*", s=330, color="green", edgecolors="darkgreen",
               depthshade=False, zorder=7)

    # ---- global axes triad -----------------------------------------------------------------------
    o = np.array([-1.0, -1.0, -1.0]) * k
    g = 1.7 * k
    for vec, col, name in ((np.array([g, 0, 0]), C_GX, "X"), (np.array([0, g, 0]), C_GY, "Y"),
                           (np.array([0, 0, g]), C_GZ, "Z")):
        _arrow(ax, o, vec, col, lw=4.5, ratio=0.22, zorder=8)
        tx, ty, tz = _p(o + vec * 1.12)
        ax.text(tx, ty, tz, name, color=col, fontsize=18, fontweight="bold",
                ha="center", va="center", zorder=10)
    tx, ty, tz = _p(o + k * np.array([-0.2, 0, 0.0]))
    ax.text(tx, ty, tz, "GLOBAL", color="#444444", fontsize=13, fontweight="bold", zorder=10)

    # ---- axes formatting ----------------------------------------------------------------------------
    lo, hi = -1.0 * k, 7.0 * k
    ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_zlim(lo, hi)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.set_major_locator(MaxNLocator(nbins=8, integer=True))
    ax.tick_params(labelsize=12)
    ax.set_xlabel(f"X ({L}) - lateral", fontsize=15, fontweight="bold", labelpad=14)
    ax.set_ylabel(f"Z ({L}) - lateral", fontsize=15, fontweight="bold", labelpad=14)
    ax.set_zlabel(f"Y ({L}) - vertical", fontsize=15, fontweight="bold", labelpad=10)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=20, azim=-65)

    # ---- legend -------------------------------------------------------------------------------------------
    def dot(c, label):
        return Line2D([], [], marker="o", ls="", markersize=12, markerfacecolor=c,
                      markeredgecolor="black", label=label)

    handles = [
        Line2D([], [], color=C_BEAM, lw=4, label="Beam"),
        Line2D([], [], color=C_COLUMN, lw=4, label="Column"),
        dot(C_SUP, "Supported node (pinned)"),
        dot(C_FREE, "Free node"),
        Line2D([], [], marker="o", ls="", markersize=13, markerfacecolor="white",
               markeredgecolor="black", markeredgewidth=2.4, label="Pinned member end (MZ released)"),
        Line2D([], [], marker="*", ls="", markersize=17, markerfacecolor="green",
               markeredgecolor="darkgreen", label="Origin (0, 0, 0)"),
        Line2D([], [], color=C_LX, lw=3, label="Local x axis"),
        Line2D([], [], color=C_LY, lw=3, label="Local y axis"),
        Line2D([], [], color=C_LZ, lw=3, label="Local z axis"),
        Line2D([], [], color=C_GX, lw=4, label="Global X axis"),
        Line2D([], [], color=C_GY, lw=4, label="Global Y axis"),
        Line2D([], [], color=C_GZ, lw=4, label="Global Z axis"),
    ]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.005, 0.925),
               fontsize=12, framealpha=0.95, borderpad=0.8, labelspacing=0.5)

    # ---- title and data panels ------------------------------------------------------------------------------------
    e = model.edge
    secs = " / ".join(dict.fromkeys(m.section for m in model.members))
    mats = " / ".join(dict.fromkeys(m.material for m in model.members))
    fig.suptitle(
        f"{e:.4g} {L} x {e:.4g} {L} x {e:.4g} {L} Cube - Structural Model, Rev. {REV}  ({u.system} units)\n"
        f"Pinned supports, local axes, beta angles, MZ end releases  |  sections {secs}  |  material {mats}",
        fontsize=18, fontweight="bold", y=0.985)
    box = dict(boxstyle="round,pad=0.6", fc="#f5f7fc", ec="#1f3a6e", lw=2)
    fig.text(0.745, 0.905, _panel_model(model), va="top", ha="left", family="monospace",
             fontsize=10, linespacing=1.25, bbox=box)
    fig.text(0.745, 0.405, _panel_assign(model), va="top", ha="left", family="monospace",
             fontsize=10, linespacing=1.25, bbox=box)

    if save_to:
        fig.savefig(save_to, dpi=130)            # saved at the full design size
    if show:
        _show_fitted(fig)
    return fig


# ----------------------------------------------------------------------------
# console summary
# ----------------------------------------------------------------------------
def print_summary(model):
    u = model.units
    n_res = len(model.restrained_dofs())
    print(f"\n=== Structural model, Rev. {REV} - {u.system} units "
          f"(solver internal: {u.internal_set}) ===")
    print(f"Nodes: {len(model.nodes)}   Members: {len(model.members)}   "
          f"Total DOF: {model.n_dof}   Restrained: {n_res}   Active: {model.n_dof - n_res}")

    print(f"\nNode  Support   X({u.short('length')})   Y   Z     DOF")
    for n in model.nodes.values():
        print(f"{n.id:>4}  {n.support:<8}{n.x:>8.3f}{n.y:>8.3f}{n.z:>8.3f}   {n.dofs[0]}-{n.dofs[-1]}")

    print("\nMaterials used:")
    for mat in model.used_materials():
        print(f"  {mat.label:<12} E = {mat.E:,.0f} {u.short('stress')}   G = {mat.G_used:,.0f}   "
              f"Fy = {mat.fy:g}   unit weight = {mat.gamma:g} {u.short('unit_weight')}")

    print(f"\nMember properties in internal units ({u.internal_set}):")
    print("Member  i-j   Group      Section   Beta  Rel i/j   L          A          Iy          "
          "Iz          J           EA           EIz")
    for m in model.members:
        p = model.properties(m)
        print(f"{m.name:<7}{m.i}-{m.j:<4} {m.group:<10} {m.section:<8} {m.beta:>4g}  "
              f"{'MZ' if m.release_i else '-':>2}/{'MZ' if m.release_j else '-':<2}  "
              f"{p['L']:>9.1f}  {p['A']:>9.2f}  {p['Iy']:>10.4g}  {p['Iz']:>10.4g}  "
              f"{p['J']:>10.4g}  {p['EA']:>11.4g}  {p['EIz']:>11.4g}")


##############################################################################
# 9. LOAD FRAMEWORK  (Rev. 3: load cases, member/nodal/temperature loads, application)
##############################################################################

# Rev. 3 is a LOAD FRAMEWORK. It defines, applies, checks, combines and displays loads.
# It does NOT solve K u = F yet: no reactions, member forces or displacements are produced.
#
# Loads are always defined and reported in kN, kN/m, kN-m and degC (as in the handout),
# in BOTH unit systems. The model geometry follows the selected unit system; the helper
# `si_factors()` converts the solver's internal units (kip & in | kN & mm) to kN and m.
#
# Sign convention: a load is  magnitude x direction_factor x unit vector of the GLOBAL axis.
# Magnitudes are positive numbers; direction_factor = -1 means "toward -Y" (gravity).

AXIS_VECTORS = {"X": np.array([1.0, 0.0, 0.0]), "Y": np.array([0.0, 1.0, 0.0]),
                "Z": np.array([0.0, 0.0, 1.0])}
LOAD_UNIT = {"force": "kN", "line": "kN/m", "moment": "kN·m", "temperature": "°C"}
CATEGORY_CODE = {"Dead": "D", "Live": "L", "Wind": "W", "Seismic": "E", "Temperature": "T"}
_UNIT_ALIASES = {"kn": "kN", "kn/m": "kN/m", "kn.m": "kN·m", "kn-m": "kN·m", "kn·m": "kN·m",
                 "kn*m": "kN·m", "knm": "kN·m", "degc": "°C", "°c": "°C", "c": "°C"}


class LoadUnitError(ValueError):
    """A load was given with a unit that does not belong to its quantity."""


def normalize_load_unit(unit):
    return _UNIT_ALIASES.get(str(unit).strip().lower().replace(" ", ""), str(unit).strip())


def check_load_unit(what, quantity, unit):
    """Raise LoadUnitError unless `unit` is the unit of `quantity` (force/line/moment/temperature)."""
    got, want = normalize_load_unit(unit), LOAD_UNIT[quantity]
    if got != want:
        hint = ""
        if quantity == "line" and got == "kN·m":
            hint = " (kN·m is a moment; a distributed LINE load is kN/m)"
        raise LoadUnitError(f"{what}: unit '{unit}' is not valid for a {quantity} quantity; "
                            f"expected '{want}'{hint}.")
    return want


def check_direction(what, direction, factor):
    if str(direction).upper() not in AXIS_VECTORS:
        raise ValueError(f"{what}: direction '{direction}' must be one of X, Y, Z (global axes).")
    if factor not in (-1, 1, -1.0, 1.0):
        raise ValueError(f"{what}: direction factor must be +1 or -1, got {factor}.")


def direction_text(direction, factor):
    return ("+" if factor > 0 else "-") + str(direction).upper()


@dataclass
class NodalLoad:
    """Force (kN) and moment (kN·m) at a node, GLOBAL components."""
    node_id: int
    fx: float = 0.0
    fy: float = 0.0
    fz: float = 0.0
    mx: float = 0.0
    my: float = 0.0
    mz: float = 0.0
    force_unit: str = "kN"
    moment_unit: str = "kN·m"

    def __post_init__(self):
        check_load_unit(f"Nodal load at N{self.node_id}", "force", self.force_unit)
        check_load_unit(f"Nodal load at N{self.node_id}", "moment", self.moment_unit)

    @property
    def vector6(self):
        return np.array([self.fx, self.fy, self.fz, self.mx, self.my, self.mz], dtype=float)


@dataclass
class MemberDistributedLoad:
    """Uniform line load (kN/m) along the whole member, in a GLOBAL direction."""
    member_id: str
    direction: str
    magnitude: float                 # kN/m, positive
    direction_factor: float = -1.0   # -1 = toward -direction axis
    distribution_type: str = "uniform"
    unit: str = "kN/m"

    def __post_init__(self):
        check_load_unit(f"Distributed load on {self.member_id}", "line", self.unit)
        check_direction(f"Distributed load on {self.member_id}", self.direction, self.direction_factor)
        if self.distribution_type != "uniform":
            raise NotImplementedError("Only uniform distributed loads are supported in Rev. 3.")

    @property
    def vector(self):
        return self.direction_factor * self.magnitude * AXIS_VECTORS[self.direction.upper()]


@dataclass
class MemberPointLoad:
    """Concentrated force (kN) on a member at `location` = fraction of the length from end i
    (0.5 = mid-span). No extra node is created; the load is converted to equivalent nodal loads."""
    member_id: str
    location: float                  # 0 < location < 1, from end i
    direction: str
    magnitude: float                 # kN, positive
    direction_factor: float = -1.0
    unit: str = "kN"

    def __post_init__(self):
        check_load_unit(f"Point load on {self.member_id}", "force", self.unit)
        check_direction(f"Point load on {self.member_id}", self.direction, self.direction_factor)
        if not 0.0 < self.location < 1.0:
            raise ValueError(f"Point load on {self.member_id}: location {self.location} must be "
                             f"a fraction of the length between 0 and 1.")

    @property
    def vector(self):
        return self.direction_factor * self.magnitude * AXIS_VECTORS[self.direction.upper()]


@dataclass
class TemperatureLoad:
    """Uniform temperature CHANGE (degC) on members; produces thermal strain alpha*dT."""
    member_ids: tuple
    temperature_change: float        # degC (positive = heating)
    reference_temperature: float = 0.0
    unit: str = "°C"
    formulation: str = "uniform axial"

    def __post_init__(self):
        check_load_unit("Temperature load", "temperature", self.unit)
        self.member_ids = tuple(self.member_ids)
        if not self.member_ids:
            raise ValueError("Temperature load: no members selected.")


@dataclass
class LoadCase:
    id: int
    name: str
    category: str                    # Dead / Live / Wind / Seismic / Temperature
    description: str = ""
    self_weight_factor: float = 0.0  # -1.0 = member weight acting toward -self_weight_direction
    self_weight_direction: str = "Y"
    loads: list = field(default_factory=list)
    symbol: str = ""                 # short name used in combination names (Wx, Ez ...)

    def __post_init__(self):
        if self.category not in CATEGORY_CODE:
            raise ValueError(f"Load case {self.id}: category '{self.category}' must be one of "
                             f"{list(CATEGORY_CODE)}.")
        self.symbol = self.symbol or CATEGORY_CODE[self.category]

    @property
    def code(self):
        return CATEGORY_CODE[self.category]

    @property
    def has_self_weight(self):
        return abs(self.self_weight_factor) > 0


# ----------------------------------------------------------------------------
# SI conversion helpers
# ----------------------------------------------------------------------------
def si_factors(model):
    """(force_to_kN, length_to_m) for the solver's INTERNAL units."""
    u = model.units
    if u.system == "Metric":
        return 1.0, 1e-3                              # kN, mm
    return u.base["kip_lbf"] * u.base["lbf_n"] / 1000.0, u.base["inch_mm"] / 1000.0   # kip, in


def node_xyz_m(model):
    """Node coordinates in metres (the model stores them in the display length unit)."""
    _, l_si = si_factors(model)
    k = model.units.factor("length") * l_si
    return {n.id: n.xyz * k for n in model.nodes.values()}


def member_si(model, m):
    """Member quantities in kN and m: length, weight per length (gamma*A), EA."""
    f_si, l_si = si_factors(model)
    p = model.properties(m)
    return {"L": p["L"] * l_si, "w": p["w"] * f_si / l_si, "EA": p["EA"] * f_si}


def member_by_name(model, name):
    for m in model.members:
        if m.name == name:
            return m
    raise KeyError(f"Member '{name}' does not exist in the model.")


# ----------------------------------------------------------------------------
# Applied loads container (nodal, global, kN and kN·m)
# ----------------------------------------------------------------------------
class LoadVector:
    def __init__(self, model):
        self.model = model
        self.nodal = {nid: np.zeros(6) for nid in model.nodes}

    def add(self, nid, vec6, scale=1.0):
        self.nodal[nid] = self.nodal[nid] + scale * np.asarray(vec6, dtype=float)

    def scaled(self, s):
        out = LoadVector(self.model)
        for nid, v in self.nodal.items():
            out.nodal[nid] = s * v
        return out

    def __add__(self, other):
        out = LoadVector(self.model)
        for nid in self.nodal:
            out.nodal[nid] = self.nodal[nid] + other.nodal[nid]
        return out

    def dof_vector(self):
        """Full vector of length n_dof, DOF number = (node - 1) x 6 + k."""
        v = np.zeros(self.model.n_dof)
        for nid, f in self.nodal.items():
            v[(nid - 1) * DOF_PER_NODE:(nid - 1) * DOF_PER_NODE + 6] = f
        return v

    def resultant(self):
        """(sum of forces, sum of moments about the origin) in kN and kN·m."""
        xyz = node_xyz_m(self.model)
        F, M = np.zeros(3), np.zeros(3)
        for nid, f in self.nodal.items():
            F += f[:3]
            M += np.cross(xyz[nid], f[:3]) + f[3:]
        return F, M

    def max_abs(self):
        return max((np.abs(v).max() for v in self.nodal.values()), default=0.0)


# ----------------------------------------------------------------------------
# Equivalent nodal loads of a member (consistent, with end releases)
# ----------------------------------------------------------------------------
_T_SIGN = np.diag([1.0, -1.0, 1.0, -1.0])


def _bending_stiffness(L):
    """Unit-EI beam stiffness for DOF [v_i, rz_i, v_j, rz_j] (x-y plane) and the x-z plane."""
    k = 1.0 / L ** 3
    kxy = k * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L],
                        [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]])
    return kxy, _T_SIGN @ kxy @ _T_SIGN


def _condense(K, f, released):
    """Static condensation of released rotations: the released end carries no moment."""
    if not released:
        return f
    r = list(released)
    out = f - K[:, r] @ np.linalg.solve(K[np.ix_(r, r)], f[r])
    out[r] = 0.0
    return out


def _release_indices(member):
    """Indices (in the 4-DOF bending vectors) released by MZ (x-y plane) and MY (x-z plane)."""
    xy, xz = [], []
    for end, rel in ((0, member.release_i), (2, member.release_j)):
        for tok in rel:
            if tok == "MZ":
                xy.append(end + 1)
            elif tok == "MY":
                xz.append(end + 1)
            else:
                raise NotImplementedError(
                    f"{member.name}: end release '{tok}' is not supported by the load generator "
                    f"(only MY and MZ moment releases).")
    return xy, xz


def member_equivalent_loads(model, member, w_global=None, point=None):
    """Equivalent nodal loads (global components, kN & kN·m) of ONE member load.
    w_global : uniform line load vector (kN/m, global)
    point    : (ratio, P_global) concentrated force P (kN) at ratio*L from end i
    Returns (vec6_at_i, vec6_at_j)."""
    ms = member_si(model, member)
    L = ms["L"]
    x, y, z = model.local_axes(member)
    R = np.array([x, y, z])
    kxy, kxz = _bending_stiffness(L)
    rel_xy, rel_xz = _release_indices(member)

    if w_global is not None:
        w = R @ np.asarray(w_global, dtype=float)             # local components
        fx_i = fx_j = w[0] * L / 2
        base = lambda q: np.array([q * L / 2, q * L * L / 12, q * L / 2, -q * L * L / 12])
    else:
        ratio, P = point
        P = R @ np.asarray(P, dtype=float)
        a = ratio * L
        b = L - a
        fx_i, fx_j = P[0] * b / L, P[0] * a / L
        base = lambda q: np.array([q * b * b * (3 * a + b) / L ** 3, q * a * b * b / L ** 2,
                                   q * a * a * (3 * b + a) / L ** 3, -q * a * a * b / L ** 2])
        w = P

    f_xy = _condense(kxy, base(w[1]), rel_xy)
    f_xz = _condense(kxz, _T_SIGN @ base(w[2]), rel_xz)
    loc_i = np.array([fx_i, f_xy[0], f_xz[0], 0.0, f_xz[1], f_xy[1]])
    loc_j = np.array([fx_j, f_xy[2], f_xz[2], 0.0, f_xz[3], f_xy[3]])

    def to_global(v):
        return np.concatenate([R.T @ v[:3], R.T @ v[3:]])
    return to_global(loc_i), to_global(loc_j)


def thermal_data(model, member, dT):
    """Thermal quantities of a member for a uniform temperature change dT (degC)."""
    ms = member_si(model, member)
    alpha = model.material_of(member).internal(model.units)["alpha"]
    if model.units.system == "Imperial":
        alpha *= model.units.derived_factor("/°F", "/°C")       # 1/degF -> 1/degC
    eps = alpha * dT
    return {"alpha": alpha, "eps": eps, "L": ms["L"], "EA": ms["EA"],
            "dL_mm": eps * ms["L"] * 1000.0, "N_restrained": ms["EA"] * eps}   # N: kN (+ tension)


def member_thermal_loads(model, member, dT):
    """Equivalent nodal loads of the thermal strain: an axial pair  -/+ EA*alpha*dT  along
    local x (end i pushed toward -x, end j toward +x): self-equilibrating, zero net force."""
    th = thermal_data(model, member, dT)
    x, _, _ = model.local_axes(member)
    n = th["N_restrained"] * x
    return np.concatenate([-n, np.zeros(3)]), np.concatenate([n, np.zeros(3)])


# ----------------------------------------------------------------------------
# Assembly of one load case
# ----------------------------------------------------------------------------
def assemble_case(model, case):
    """Equivalent nodal load vector (kN, kN·m) of a load case."""
    lv = LoadVector(model)
    if case.has_self_weight:
        e = AXIS_VECTORS[case.self_weight_direction.upper()]
        for m in model.members:
            fi, fj = member_equivalent_loads(model, m, w_global=case.self_weight_factor *
                                             member_si(model, m)["w"] * e)
            lv.add(m.i, fi)
            lv.add(m.j, fj)
    for ld in case.loads:
        if isinstance(ld, NodalLoad):
            if ld.node_id not in model.nodes:
                raise KeyError(f"Load case {case.id}: node {ld.node_id} does not exist.")
            lv.add(ld.node_id, ld.vector6)
        elif isinstance(ld, MemberDistributedLoad):
            m = member_by_name(model, ld.member_id)
            fi, fj = member_equivalent_loads(model, m, w_global=ld.vector)
            lv.add(m.i, fi)
            lv.add(m.j, fj)
        elif isinstance(ld, MemberPointLoad):
            m = member_by_name(model, ld.member_id)
            fi, fj = member_equivalent_loads(model, m, point=(ld.location, ld.vector))
            lv.add(m.i, fi)
            lv.add(m.j, fj)
        elif isinstance(ld, TemperatureLoad):
            for name in ld.member_ids:
                m = member_by_name(model, name)
                fi, fj = member_thermal_loads(model, m, ld.temperature_change)
                lv.add(m.i, fi)
                lv.add(m.j, fj)
        else:
            raise TypeError(f"Load case {case.id}: unknown load object {ld!r}.")
    return lv


def intended_resultant(model, case):
    """Resultant force and moment about the origin computed DIRECTLY from the load definitions
    (independent of the equivalent-nodal-load path). Used to verify the application."""
    xyz = node_xyz_m(model)
    F, M = np.zeros(3), np.zeros(3)

    def line(m, w):
        nonlocal F, M
        L = member_si(model, m)["L"]
        mid = (xyz[m.i] + xyz[m.j]) / 2
        F += w * L
        M += np.cross(mid, w * L)

    if case.has_self_weight:
        e = AXIS_VECTORS[case.self_weight_direction.upper()]
        for m in model.members:
            line(m, case.self_weight_factor * member_si(model, m)["w"] * e)
    for ld in case.loads:
        if isinstance(ld, NodalLoad):
            F += ld.vector6[:3]
            M += np.cross(xyz[ld.node_id], ld.vector6[:3]) + ld.vector6[3:]
        elif isinstance(ld, MemberDistributedLoad):
            line(member_by_name(model, ld.member_id), ld.vector)
        elif isinstance(ld, MemberPointLoad):
            m = member_by_name(model, ld.member_id)
            pos = xyz[m.i] + ld.location * (xyz[m.j] - xyz[m.i])
            F += ld.vector
            M += np.cross(pos, ld.vector)
        # a temperature load is self-equilibrating: no resultant force or moment
    return F, M


##############################################################################
# 10. DIAPHRAGM, REFERENCE LOADS, VALIDATION, TEMPERATURE, COMBINATIONS
##############################################################################

# ----------------------------------------------------------------------------
# Rigid roof diaphragm
# ----------------------------------------------------------------------------
@dataclass
class ConstraintEquation:
    terms: list              # [(node_id, dof_name, coefficient)] ; equation:  sum(coef * dof) = 0
    description: str


@dataclass
class Diaphragm:
    """Rigid floor/roof diaphragm in the global X-Z plane (Y vertical).
    master_node moves freely; constrained_nodes follow it as a rigid plate.
    Constrained DOF: UX, UZ (in-plane translations) and RY (in-plane rotation).
    UY, RX, RZ are NOT constrained. In Rev. 3 the equations are only GENERATED and
    checked; nothing enforces them yet because there is no solver."""
    id: int
    name: str
    master_node: int
    constrained_nodes: tuple
    degrees_of_freedom: tuple = ("UX", "UZ", "RY")
    elevation: float = 0.0   # roof level, display length unit

    @property
    def all_nodes(self):
        return (self.master_node,) + tuple(self.constrained_nodes)

    def equations(self, model, internal_length=False):
        """Rigid-body relations for a rotation RY about the global Y axis (right-hand rule):
            UX_s - UX_m - (Z_s - Z_m) * RY_m = 0
            UZ_s - UZ_m + (X_s - X_m) * RY_m = 0
            RY_s - RY_m                       = 0
        Coefficients are lengths: display unit by default, solver-internal length if asked."""
        f = model.units.factor("length") if internal_length else 1.0
        mst = model.nodes[self.master_node]
        eqs = []
        for sid in self.constrained_nodes:
            s = model.nodes[sid]
            dx, dz = (s.x - mst.x) * f, (s.z - mst.z) * f
            m_ = self.master_node
            eqs.append(ConstraintEquation(
                [(sid, "UX", 1.0), (m_, "UX", -1.0), (m_, "RY", -dz)],
                f"UX(N{sid}) - UX(N{m_}) - ({dz:.4g}) RY(N{m_}) = 0"))
            eqs.append(ConstraintEquation(
                [(sid, "UZ", 1.0), (m_, "UZ", -1.0), (m_, "RY", dx)],
                f"UZ(N{sid}) - UZ(N{m_}) + ({dx:.4g}) RY(N{m_}) = 0"))
            eqs.append(ConstraintEquation(
                [(sid, "RY", 1.0), (m_, "RY", -1.0)], f"RY(N{sid}) - RY(N{m_}) = 0"))
        return eqs

    def constraint_matrix(self, model):
        """C (n_equations x n_dof) in solver-internal length units, so that  C u = 0."""
        eqs = self.equations(model, internal_length=True)
        C = np.zeros((len(eqs), model.n_dof))
        for r, eq in enumerate(eqs):
            for nid, dof, c in eq.terms:
                C[r, (nid - 1) * DOF_PER_NODE + DOF_NAMES.index(dof)] += c
        return C


def find_roof_level(model, tol=1e-6):
    """Roof level from the geometry: the end nodes of the 'Roof Beam' members must be
    coplanar (same Y). Returns (elevation, sorted node ids). Raises if they are not."""
    roof = [m for m in model.members if m.group.lower() == "roof beam"]
    if not roof:
        raise ValueError("No members of group 'Roof Beam': cannot identify the roof level.")
    ids = sorted({n for m in roof for n in (m.i, m.j)})
    ys = [model.nodes[n].y for n in ids]
    if max(ys) - min(ys) > tol * max(1.0, abs(max(ys))):
        raise ValueError(f"Roof beams are not at one elevation (Y from {min(ys)} to {max(ys)}).")
    return ys[0], ids


def define_roof_diaphragm(model):
    """ROOF DIAPHRAGM: master = lowest node number at the roof level, others constrained."""
    elev, ids = find_roof_level(model)
    return Diaphragm(1, "ROOF DIAPHRAGM", ids[0], tuple(ids[1:]), elevation=elev)


# ----------------------------------------------------------------------------
# The nine reference load cases of the Rev. 3 handout
# ----------------------------------------------------------------------------
def define_rev3_loads(model, wind_total=10.0, seismic_total=15.0, dT=15.0):
    """Build the 9 load cases for the model. Everything is selected from the GEOMETRY
    (roof beams by group, lateral-load nodes = roof-level nodes), not by hard-coded numbers.
    Returns (cases, diaphragm)."""
    dia = define_roof_diaphragm(model)
    roof = [m.name for m in model.members if m.group.lower() == "roof beam"]
    all_members = [m.name for m in model.members]
    nodes = list(dia.all_nodes)

    def nodal(total, axis):
        per = total / len(nodes)
        comp = {"X": "fx", "Y": "fy", "Z": "fz"}[axis]
        return [NodalLoad(n, **{comp: per}) for n in nodes]

    cases = [
        LoadCase(1, "DEAD / SELF WEIGHT", "Dead",
                 "Self weight of every member (unit weight x A), gravity toward -Y",
                 self_weight_factor=-1.0, symbol="D"),
        LoadCase(2, "ROOF DEAD", "Dead", "5 kN/m uniform on the roof beams, toward -Y",
                 loads=[MemberDistributedLoad(n, "Y", 5.0, -1) for n in roof], symbol="D"),
        LoadCase(3, "ROOF LIVE", "Live", "3 kN/m uniform on the roof beams, toward -Y",
                 loads=[MemberDistributedLoad(n, "Y", 3.0, -1) for n in roof], symbol="L"),
        LoadCase(4, "ROOF BEAM CENTER LOAD", "Dead",
                 "5 kN concentrated at mid-span of each roof beam, toward -Y",
                 loads=[MemberPointLoad(n, 0.5, "Y", 5.0, -1) for n in roof], symbol="D"),
        LoadCase(5, "WIND X", "Wind", f"{wind_total:g} kN total toward +X, shared by the roof nodes",
                 loads=nodal(wind_total, "X"), symbol="Wx"),
        LoadCase(6, "WIND Z", "Wind", f"{wind_total:g} kN total toward +Z, shared by the roof nodes",
                 loads=nodal(wind_total, "Z"), symbol="Wz"),
        LoadCase(7, "SEISMIC X", "Seismic", f"{seismic_total:g} kN total toward +X, shared by the roof nodes",
                 loads=nodal(seismic_total, "X"), symbol="Ex"),
        LoadCase(8, "SEISMIC Z", "Seismic", f"{seismic_total:g} kN total toward +Z, shared by the roof nodes",
                 loads=nodal(seismic_total, "Z"), symbol="Ez"),
        LoadCase(9, f"TEMPERATURE +{dT:g}C", "Temperature",
                 f"Uniform +{dT:g} degC on all {len(all_members)} members (reference 0 degC)",
                 loads=[TemperatureLoad(all_members, dT, 0.0)], symbol="T"),
    ]
    return cases, dia


# ----------------------------------------------------------------------------
# Validation of a load case
# ----------------------------------------------------------------------------
def validate_case(model, case):
    """Compare the load actually assembled with the load intended by the definition.
    This checks that the LOAD was applied correctly (not structural equilibrium)."""
    lv = assemble_case(model, case)
    F_c, M_c = lv.resultant()
    F_i, M_i = intended_resultant(model, case)
    loaded_nodes = [n for n, v in lv.nodal.items() if np.abs(v).max() > 1e-12]
    nodal_defs = [ld for ld in case.loads if isinstance(ld, NodalLoad)]
    member_defs = [ld for ld in case.loads if not isinstance(ld, NodalLoad)]
    loaded_members = sorted({ld.member_id for ld in member_defs if hasattr(ld, "member_id")} |
                            {n for ld in member_defs if isinstance(ld, TemperatureLoad) for n in ld.member_ids} |
                            ({m.name for m in model.members} if case.has_self_weight else set()))
    info = {"case": case, "intended_F": F_i, "intended_M": M_i, "computed_F": F_c, "computed_M": M_c,
            "force_error": float(np.linalg.norm(F_c - F_i)), "moment_error": float(np.linalg.norm(M_c - M_i)),
            "loaded_nodes": loaded_nodes, "loaded_members": loaded_members,
            "n_nodal_defs": len(nodal_defs), "max_nodal": lv.max_abs()}
    if nodal_defs:
        info["per_node"] = float(np.linalg.norm(nodal_defs[0].vector6[:3]))
    return info


def case_summary_lines(model, case):
    """Human readable verification block, e.g. for load case 5 (WIND X)."""
    v = validate_case(model, case)
    fm = lambda a: "(" + ", ".join(f"{x:+.3f}" for x in a) + ")"
    out = [f"Load Case {case.id} - {case.name}   [{case.category}]",
           f"  Intended resultant force : {fm(v['intended_F'])} kN   |F| = {np.linalg.norm(v['intended_F']):.3f} kN"]
    if case.has_self_weight:
        out.append(f"  Members carrying weight  : {len(v['loaded_members'])}")
    elif v["n_nodal_defs"]:
        out.append(f"  Number of loaded nodes   : {len(v['loaded_nodes'])}   load per node: {v['per_node']:.3f} kN")
    elif any(isinstance(ld, TemperatureLoad) for ld in case.loads):
        out.append(f"  Members with temperature : {len(v['loaded_members'])}   (net force is zero: self-straining)")
        out.append(f"  Largest equivalent nodal force: {v['max_nodal']:.3f} kN   (vector is NOT empty)")
    else:
        out.append(f"  Number of loaded members : {len(v['loaded_members'])}")
    out += [f"  Computed resultant force : {fm(v['computed_F'])} kN",
            f"  Equilibrium error        : force {v['force_error']:.3e} kN, moment {v['moment_error']:.3e} kN·m"]
    return out


# ----------------------------------------------------------------------------
# Self weight cross-check and temperature restraint logic
# ----------------------------------------------------------------------------
def self_weight_check(model):
    """Total weight by unit weight x A x L  versus  section mass (kg/m) x g x L."""
    g = model.units.base["g"]
    total = sum(member_si(model, m)["w"] * member_si(model, m)["L"] for m in model.members)
    check = sum(model.section_of(m).get("Metric", "W") * member_si(model, m)["L"] * g / 1000.0
                for m in model.members)
    return total, check, (total / check - 1.0) * 100.0


def restraint_state(model, member):
    """Axial restraint state of a member for thermal expansion:
      'fully restrained'      both end nodes are supported against the member's axial direction
      'free'                  an end node has no support and no other member (it can expand)
      'partially restrained'  otherwise: the restraint depends on the stiffness of the structure
                              (indeterminate without a stiffness analysis)"""
    x, _, _ = model.local_axes(member)
    need = [k for k in range(3) if abs(x[k]) > 1e-9]          # global translations along the axis

    def supported(nid):
        r = model.nodes[nid].restraints
        return all(r[k] for k in need)

    def dangling(nid):
        return (not any(model.nodes[nid].restraints[:3]) and
                sum(1 for m in model.members if nid in (m.i, m.j)) == 1)

    if supported(member.i) and supported(member.j):
        return "fully restrained"
    if dangling(member.i) or dangling(member.j):
        return "free"
    return "partially restrained"


def temperature_rows(model, case):
    """One row per member with a temperature load: expansion, EA, restrained force, state."""
    rows = []
    for ld in case.loads:
        if not isinstance(ld, TemperatureLoad):
            continue
        for name in ld.member_ids:
            m = member_by_name(model, name)
            th = thermal_data(model, m, ld.temperature_change)
            state = restraint_state(model, m)
            fi, fj = member_thermal_loads(model, m, ld.temperature_change)
            rows.append({"member": name, "group": m.group, "dT": ld.temperature_change,
                         "T_ref": ld.reference_temperature, "state": state,
                         "N_full": th["N_restrained"], "N_vector": float(np.linalg.norm(fj[:3])),
                         "N_actual": (-th["N_restrained"] if state == "fully restrained" else
                                      0.0 if state == "free" else None), **th})
    return rows


def bar_thermal_benchmark(EA, L, eps, k1=None, k2=None):
    """Axial force N (kN, + tension) of a bar with thermal strain eps whose ends rest on springs
    k1, k2 (kN/m; None = rigid support, 0 = free). Solved from the 2-DOF bar equations with the
    equivalent thermal load. Used to check the thermal load vector against closed-form results."""
    kb = EA / L
    F = EA * eps * np.array([-1.0, 1.0])
    K = kb * np.array([[1.0, -1.0], [-1.0, 1.0]])
    free, rigid_dofs = [], []
    for d, ks in enumerate((k1, k2)):
        if ks is None:
            rigid_dofs.append(d)
        else:
            K[d, d] += ks
            free.append(d)
    u = np.zeros(2)
    if free:
        u[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
    return float(kb * (u[1] - u[0]) - EA * eps)         # N = EA (du/dx - eps)


# ----------------------------------------------------------------------------
# Load combinations (NSCP 2015 style) - UNVERIFIED factors, see the report
# ----------------------------------------------------------------------------
@dataclass
class LoadCombination:
    id: int
    name: str                # e.g. "1.4D", "1.2D + 1.0Wx + 1.0L"
    method: str              # LRFD / ASD
    factors: dict            # {load_case_id: factor}
    reference: str = ""      # provision the formula comes from
    status: str = "UNVERIFIED"


# (method, factors by CATEGORY CODE, provision). W and E expand over every case of that category.
# D = dead (cases 1, 2, 4), L = live (3), W = wind (5, 6), E = seismic (7, 8), T = temperature (9).
COMBINATION_TEMPLATES = [
    ("LRFD", {"D": 1.4}, "NSCP 2015 203-1  1.4(D+F), F absent"),
    ("LRFD", {"D": 1.2, "L": 1.6}, "203-2 without T, H, Lr/R (simplified, handout form)"),
    ("LRFD", {"D": 1.2, "W": 1.0, "L": 1.0}, "203-4  1.2D+1.0W+f1 L, f1=1.0, Lr omitted"),
    ("LRFD", {"D": 1.2, "E": 1.0, "L": 1.0}, "203-5  1.2D+1.0E+f1 L, f1=1.0"),
    ("LRFD", {"D": 0.9, "W": 1.0}, "203-6  0.9D+1.0W"),
    ("LRFD", {"D": 0.9, "E": 1.0}, "203-7  0.9D+1.0E"),
    ("LRFD", {"D": 1.2, "T": 1.2, "L": 1.6}, "203-2  1.2(D+F+T)+1.6(L+H)+0.5(Lr or R), Lr omitted"),
    ("LRFD", {"D": 1.2, "T": 1.2}, "203-2 with live load absent (pattern variant)"),
    ("ASD", {"D": 1.0}, "203-8  D+F"),
    ("ASD", {"D": 1.0, "L": 1.0}, "ASD counterpart of the simplified LRFD form"),
    ("ASD", {"D": 1.0, "W": 1.0}, "ASD counterpart (handout: non-factored)"),
    ("ASD", {"D": 1.0, "E": 1.0}, "ASD counterpart (handout: non-factored)"),
    ("ASD", {"D": 1.0, "W": 1.0, "L": 1.0}, "ASD counterpart (handout: non-factored)"),
    ("ASD", {"D": 1.0, "E": 1.0, "L": 1.0}, "ASD counterpart (handout: non-factored)"),
    ("ASD", {"D": 1.0, "L": 1.0, "T": 1.0}, "203-9  D+H+F+L+T"),
    ("ASD", {"D": 1.0, "T": 1.0}, "203-9 with live load absent (pattern variant)"),
]


def _term(method, code, factor, symbol):
    if method == "ASD" and abs(factor - 1.0) < 1e-12:
        return symbol
    return f"{factor:g}{symbol}" if code != "D" or factor != 1.0 else symbol


def _term_lrfd(code, factor, symbol):
    return f"{factor:.1f}{symbol}" if code in ("W", "E", "L") and abs(factor - 1.0) < 1e-12 \
        else f"{factor:g}{symbol}"


def generate_combinations(cases, templates=COMBINATION_TEMPLATES):
    """Expand the templates over the load cases that exist. A template is skipped when a
    category it needs has no load case, so combinations are never assumed to apply universally.
    LRFD combinations are numbered first, then ASD (continuing the numbering)."""
    by_code = {}
    for c in cases:
        by_code.setdefault(c.code, []).append(c)
    combos = []
    for method in ("LRFD", "ASD"):
        for tmpl_method, factors, ref in templates:
            if tmpl_method != method or any(code not in by_code for code in factors):
                continue
            # expand over W / E cases (a combination uses ONE lateral case at a time)
            variants = [{}]
            for code in factors:
                if code in ("W", "E"):
                    variants = [dict(v, **{code: c}) for v in variants for c in by_code[code]]
            for var in variants:
                f, parts = {}, []
                for code, fac in factors.items():
                    sel = var.get(code)
                    syms = [sel] if sel else by_code[code]
                    for c in syms:
                        f[c.id] = f.get(c.id, 0.0) + fac
                    symbol = sel.symbol if sel else code
                    parts.append(_term_lrfd(code, fac, symbol) if method == "LRFD"
                                 else _term(method, code, fac, symbol))
                combos.append(LoadCombination(len(combos) + 1, " + ".join(parts), method, f, ref))
    return combos


def assemble_combination(model, cases, combo):
    """Combined equivalent nodal load vector: sum of factor x load-case vector."""
    by_id = {c.id: c for c in cases}
    lv = LoadVector(model)
    for cid, fac in combo.factors.items():
        lv = lv + assemble_case(model, by_id[cid]).scaled(fac)
    return lv


##############################################################################
# 11. LOAD VIEWER  (glyph data, renderer, interactive window)
##############################################################################

# The picture of a load case is built from GLYPH DATA first (type, magnitude, location,
# direction, label) and only then drawn. The data can be tested without any graphics, and
# the same glyphs feed the PNG files and the interactive window.

C_BEAM_V, C_COLUMN_V = "#3a63e0", "#2b8a7b"
C_SELFW, C_DIST, C_POINT = "#0f766e", "#ea580c", "#7c3aed"
C_NODAL, C_TEMP, C_DIAPH = "#dc2626", "#b45309", "#2563eb"
C_NODE_V, C_NODE_ID, C_MEMBER_ID = "#f87171", "#8b1a1a", "#1e3a8a"
KIND_NAME = {"distributed": "distributed", "nodal": "nodal", "point": "point",
             "selfweight": "self weight", "temperature": "temperature", "moment": "moment"}
KIND_COLOR = {"selfweight": C_SELFW, "distributed": C_DIST, "point": C_POINT,
              "nodal": C_NODAL, "moment": C_NODAL, "temperature": C_TEMP}
VIEW_DEFAULTS = {"grid": True, "band": True, "node_ids": True, "member_ids": True,
                 "diaphragm": True, "axes": True}
BAND_ALPHA = {"distributed": 0.30, "selfweight": 0.18}      # filled load band transparency


@dataclass
class Glyph:
    kind: str                       # selfweight | distributed | point | nodal | moment | temperature
    case_id: int
    case_name: str
    direction: np.ndarray           # unit vector of the action (signed); member axis for temperature
    dir_text: str                   # "-Y", "+X" ...
    magnitude: float                # factored, positive: kN/m, kN, kN·m or degC
    unit: str
    member: str = None
    node: int = None
    p0: np.ndarray = None           # member end i (display units)
    p1: np.ndarray = None           # member end j
    pos: np.ndarray = None          # point-load position or node position
    factor: float = 1.0
    along_axis: bool = False        # load parallel to the member: no band can be drawn
    label: str = ""


def _dir_text(v):
    v = np.asarray(v, dtype=float)
    for name, e in AXIS_VECTORS.items():
        if abs(np.dot(v, e) - 1) < 1e-9:
            return "+" + name
        if abs(np.dot(v, e) + 1) < 1e-9:
            return "-" + name
    return "(" + ", ".join(f"{c:.2f}" for c in v) + ")"


def case_glyphs(model, case, factor=1.0):
    """Glyph list of one load case, magnitudes multiplied by `factor` (used by combinations)."""
    out, sgn = [], (1.0 if factor >= 0 else -1.0)

    def line_glyph(kind, m, w_vec_unit, mag):
        pi, pj = model.end_points(m)
        ax_ = (pj - pi) / np.linalg.norm(pj - pi)
        d = sgn * w_vec_unit
        return Glyph(kind, case.id, case.name, d, _dir_text(d), abs(mag * factor), "kN/m",
                     member=m.name, p0=pi, p1=pj, factor=factor,
                     along_axis=abs(abs(np.dot(d, ax_)) - 1.0) < 1e-9)

    if case.has_self_weight:
        e = np.sign(case.self_weight_factor) * AXIS_VECTORS[case.self_weight_direction.upper()]
        for m in model.members:
            out.append(line_glyph("selfweight", m, e, abs(case.self_weight_factor) * member_si(model, m)["w"]))
    for ld in case.loads:
        if isinstance(ld, MemberDistributedLoad):
            m = member_by_name(model, ld.member_id)
            out.append(line_glyph("distributed", m, np.sign(ld.direction_factor) *
                                  AXIS_VECTORS[ld.direction.upper()], ld.magnitude))
        elif isinstance(ld, MemberPointLoad):
            m = member_by_name(model, ld.member_id)
            pi, pj = model.end_points(m)
            d = sgn * np.sign(ld.direction_factor) * AXIS_VECTORS[ld.direction.upper()]
            mag = abs(ld.magnitude * factor)
            dt = _dir_text(d)
            out.append(Glyph("point", case.id, case.name, d, dt, mag, "kN", member=m.name, p0=pi, p1=pj,
                             pos=pi + ld.location * (pj - pi), factor=factor, label=f"{mag:.3f} kN {dt}"))
        elif isinstance(ld, NodalLoad):
            pos = model.nodes[ld.node_id].xyz
            f = sgn * ld.vector6[:3]
            if np.linalg.norm(f) > 1e-12:
                d = f / np.linalg.norm(f)
                mag = abs(factor) * float(np.linalg.norm(ld.vector6[:3]))
                dt = _dir_text(d)
                out.append(Glyph("nodal", case.id, case.name, d, dt, mag, "kN", node=ld.node_id,
                                 pos=pos, factor=factor, label=f"{mag:.3f} kN {dt}"))
            mom = sgn * ld.vector6[3:]
            if np.linalg.norm(mom) > 1e-12:
                d = mom / np.linalg.norm(mom)
                mag = abs(factor) * float(np.linalg.norm(ld.vector6[3:]))
                out.append(Glyph("moment", case.id, case.name, d, _dir_text(d), mag, "kN·m", node=ld.node_id,
                                 pos=pos, factor=factor, label=f"{mag:.3f} kN·m {_dir_text(d)}"))
        elif isinstance(ld, TemperatureLoad):
            for name in ld.member_ids:
                m = member_by_name(model, name)
                pi, pj = model.end_points(m)
                ax_ = (pj - pi) / np.linalg.norm(pj - pi)
                dT = ld.temperature_change * factor
                out.append(Glyph("temperature", case.id, case.name, ax_, "axial", abs(dT), "°C", member=name,
                                 p0=pi, p1=pj, pos=(pi + pj) / 2, factor=factor,
                                 label=f"{dT:+g} °C"))
    return out


def view_glyphs(model, cases, view):
    kind, obj = view
    if kind == "case":
        return case_glyphs(model, obj, 1.0)
    by_id = {c.id: c for c in cases}
    out = []
    for cid in sorted(obj.factors):
        out += case_glyphs(model, by_id[cid], obj.factors[cid])
    return out


def view_titles(view):
    kind, obj = view
    if kind == "case":
        return f"Load Case {obj.id} - {obj.name}", f"Load Case {obj.id} - {obj.name} [{obj.category}]"
    return f"{obj.method} Combination {obj.id} - {obj.name}", f"Combination {obj.id} [{obj.method}]"


def legend_texts(glyphs):
    """Legend lines, e.g. 'self weight: 0.3802, 0.4818 kN/m -Y'. Kinds in alphabetical order."""
    groups = {}
    for g in glyphs:
        groups.setdefault((KIND_NAME[g.kind], g.kind, "" if g.kind == "temperature" else g.dir_text), []).append(g)
    lines = []
    for (name, kind, dtext), gs in sorted(groups.items()):
        if kind == "temperature":
            dts = sorted({g.label.replace(" °C", "") for g in gs})
            lines.append((kind, f"temperature: {', '.join(dts)} °C on {len({g.member for g in gs})} members"))
        else:
            mags = ", ".join(f"{v:.4g}" for v in sorted({round(g.magnitude, 9) for g in gs}))
            lines.append((kind, f"{name}: {mags} {gs[0].unit} {dtext}"))
    return lines


def _set_grid(ax, on):
    for a in (ax.xaxis, ax.yaxis, ax.zaxis):
        a.pane.set_visible(on)
    if on:
        ax.grid(True, alpha=0.5)            # passing a keyword to grid() would force it visible
    else:
        ax.grid(False)


def draw_view(ax, model, cases, dia, view, opts=None):
    """Draw one load case / combination on a 3D axes. Returns a dict with what was drawn."""
    o = dict(VIEW_DEFAULTS)
    o.update(opts or {})
    again = getattr(ax, "_drawn_once", False)
    elev, azim = (ax.elev, ax.azim) if again else (28, -58)
    lims = (ax.get_xlim(), ax.get_ylim(), ax.get_zlim()) if again else None      # keep the zoom
    ax.clear()
    ax._drawn_once = True
    ax.computed_zorder = False
    k = model.edge / 6.0
    L_unit = model.units.short("length")
    glyphs = view_glyphs(model, cases, view)

    # ---- members and nodes ---------------------------------------------------------------
    for m in model.members:
        pi, pj = model.end_points(m)
        ax.plot(*zip(_p(pi), _p(pj)), color=C_COLUMN_V if m.is_column else C_BEAM_V, lw=3.2,
                solid_capstyle="round", zorder=1)
        if o["member_ids"]:
            x, y, z = _p((pi + pj) / 2 + k * np.array([0.1, 0.05, 0.0]))
            ax.text(x, y, z, m.name, color=C_MEMBER_ID, fontsize=8, fontweight="bold", zorder=9)
    for n in model.nodes.values():
        ax.scatter(*_p(n.xyz), s=55, color=C_NODE_V, edgecolors="black", linewidths=0.6,
                   depthshade=False, zorder=5)
        if o["node_ids"]:
            x, y, z = _p(n.xyz + k * np.array([0.12, 0.0, 0.12]))
            ax.text(x, y, z, f"N{n.id}", color=C_NODE_ID, fontsize=8, fontweight="bold", zorder=9)

    # ---- diaphragm ----------------------------------------------------------------------------
    if dia is not None and o["diaphragm"]:
        pts = np.array([_p(model.nodes[n].xyz) for n in dia.all_nodes])
        ax.scatter(pts[:, 0], pts[:, 1], pts[:, 2], marker="s", s=170, facecolors="none",
                   edgecolors=C_DIAPH, linewidths=2.0, depthshade=False, zorder=6)
        x, y, z = _p(model.nodes[dia.master_node].xyz + k * np.array([0.1, 0.0, 0.1]))
        ax.text(x, y, z, f"{dia.name} master N{dia.master_node}", color=C_DIAPH, fontsize=8,
                fontweight="bold", zorder=9)

    # ---- load glyphs ---------------------------------------------------------------------------
    max_w = max([g.magnitude for g in glyphs if g.kind in ("selfweight", "distributed")], default=1.0)
    max_p = max([g.magnitude for g in glyphs if g.kind == "point"], default=1.0)
    max_f = max([g.magnitude for g in glyphs if g.kind == "nodal"], default=1.0)
    stack = {}
    for g in glyphs:
        col = KIND_COLOR[g.kind]
        if g.kind in ("selfweight", "distributed"):
            L = float(np.linalg.norm(g.p1 - g.p0))
            n = max(3, int(round(L / (0.33 * k))) + 1)
            t = np.linspace(0, 1, n)[:, None]
            pts = g.p0 + t * (g.p1 - g.p0)
            if g.along_axis:                                   # load parallel to the member axis
                d = g.direction * 0.22 * k
                x, y, z = zip(*[_p(p) for p in pts])
                dx, dy, dz = _p(d)
                ax.quiver(x, y, z, [dx] * n, [dy] * n, [dz] * n, color=col, linewidth=0.9,
                          arrow_length_ratio=0.5, pivot="middle", zorder=4)
                continue
            up = -g.direction
            base = 0.10 * k + stack.get(g.member, 0.0)
            h = max(0.04 * k, 1.0 * k * g.magnitude / max_w)
            a0, a1 = g.p0 + up * base, g.p1 + up * base
            b0, b1 = g.p0 + up * (base + h), g.p1 + up * (base + h)
            if o["band"]:
                ax.add_collection3d(Poly3DCollection([[_p(a0), _p(a1), _p(b1), _p(b0)]],
                                                     facecolors=col, edgecolors="none",
                                                     alpha=BAND_ALPHA[g.kind], zorder=2))
                for u, v in ((a0, b0), (b0, b1), (b1, a1)):
                    ax.plot(*zip(_p(u), _p(v)), color=col, lw=1.2, zorder=3)
            tips = pts + up * base
            x, y, z = zip(*[_p(p) for p in tips])
            dx, dy, dz = _p(g.direction * min(h, 0.30 * k))      # short arrows, tip on the member side
            ax.quiver(x, y, z, [dx] * n, [dy] * n, [dz] * n, color=col, linewidth=0.8,
                      arrow_length_ratio=0.35, pivot="tip", zorder=4)
            stack[g.member] = base + h + 0.05 * k
        elif g.kind == "point":
            Lp = max(0.35 * k, 1.0 * k * g.magnitude / max_p)
            x, y, z = _p(g.pos)
            dx, dy, dz = _p(g.direction * Lp)
            ax.quiver(x, y, z, dx, dy, dz, color=col, linewidth=2.2, arrow_length_ratio=0.3,
                      pivot="tip", zorder=7)
            tx, ty, tz = _p(g.pos - g.direction * (Lp + 0.15 * k))
            ax.text(tx, ty, tz, g.label, color=col, fontsize=8, fontweight="bold", ha="center", zorder=9)
        elif g.kind == "nodal":
            Ln = max(0.5 * k, 1.4 * k * g.magnitude / max_f)
            x, y, z = _p(g.pos)
            dx, dy, dz = _p(g.direction * Ln)
            ax.quiver(x, y, z, dx, dy, dz, color=col, linewidth=2.2, arrow_length_ratio=0.3,
                      pivot="tip", zorder=7)
            tx, ty, tz = _p(g.pos - g.direction * (Ln + 0.1 * k) + np.array([0, 0.15 * k, 0]))
            ax.text(tx, ty, tz, g.label, color=col, fontsize=8, fontweight="bold", ha="center", zorder=9)
        elif g.kind == "moment":
            x, y, z = _p(g.pos + np.array([0, 0.5 * k, 0]))
            ax.text(x, y, z, g.label, color=col, fontsize=8, fontweight="bold", zorder=9)
        elif g.kind == "temperature":
            x, y, z = _p(g.pos)
            half = g.direction * 0.62 * k
            for s in (+1, -1):
                dx, dy, dz = _p(s * half)
                ax.quiver(x, y, z, dx, dy, dz, color=col, linewidth=2.0, arrow_length_ratio=0.28,
                          pivot="tail", zorder=7)
            tx, ty, tz = _p(g.pos + k * np.array([0.12, 0.12, 0.0]))
            ax.text(tx, ty, tz, g.label, color=col, fontsize=8, fontweight="bold", zorder=9)

    # ---- global axes triad ---------------------------------------------------------------------------
    if o["axes"]:
        org = np.array([-1.0, -1.0, -1.0]) * k
        for vec, c, name in ((np.array([2.0, 0, 0]), "#e8590c", "X"), (np.array([0, 2.0, 0]), "#1d4ed8", "Y"),
                             (np.array([0, 0, 2.0]), "#8b4513", "Z")):
            _arrow(ax, org, vec * k, c, lw=2.6, ratio=0.25, zorder=8)
            x, y, z = _p(org + vec * k * 1.18)
            ax.text(x, y, z, name, color=c, fontsize=12, fontweight="bold", ha="center", zorder=9)

    # ---- axes, title, legend --------------------------------------------------------------------------------
    ax.set_xlim(*(lims[0] if lims else (-k, 7 * k)))
    ax.set_ylim(*(lims[1] if lims else (-k, 7 * k)))
    ax.set_zlim(*(lims[2] if lims else (-k, 7 * k)))
    for a in (ax.xaxis, ax.yaxis, ax.zaxis):
        a.set_major_locator(MaxNLocator(nbins=8, integer=True))
    ax.tick_params(labelsize=10)
    ax.set_xlabel(f"X ({L_unit})", fontsize=11)
    ax.set_ylabel(f"Z ({L_unit})", fontsize=11)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev, azim)
    _set_grid(ax, o["grid"])
    title, ltitle = view_titles(view)
    ax.set_title(title, fontsize=13, fontweight="bold")

    handles, labels = [], []
    for kind, text in legend_texts(glyphs):
        handles.append(Line2D([], [], color=KIND_COLOR[kind], lw=2.6))
        labels.append(text)
    if dia is not None and o["diaphragm"]:
        handles.append(Line2D([], [], color=C_DIAPH, lw=2.6))
        labels.append(f"Diaphragm nodes ({len(dia.all_nodes)})")
    if view[0] == "combo":
        for cid in sorted(view[1].factors):
            case = next(c for c in cases if c.id == cid)
            handles.append(Line2D([], [], linestyle="none"))
            labels.append(f"{case.name} x {view[1].factors[cid]:g}")
    leg = ax.legend(handles, labels, loc="upper left", bbox_to_anchor=(0.0, 1.0), fontsize=8,
                    title=ltitle, title_fontsize=9, framealpha=0.95)
    return {"glyphs": glyphs, "legend_labels": labels, "title": title, "legend_title": ltitle,
            "n_glyphs": len(glyphs)}


def render_view_png(model, cases, dia, view, path, opts=None, dpi=100):
    """Save one view as a PNG (880 x 910 px at dpi 100, like the reference images)."""
    fig = plt.figure(figsize=(8.8, 9.1))
    ax = fig.add_axes([0.0, 0.04, 1.0, 0.91], projection="3d")
    info = draw_view(ax, model, cases, dia, view, opts)
    if view[0] == "case" and any(isinstance(ld, TemperatureLoad) for ld in view[1].loads):
        rows = temperature_rows(model, view[1])
        r0 = rows[0]
        fig.text(0.02, 0.02,
                 f"alpha = {r0['alpha']:.3g} /°C   dT = {r0['dT']:+g} °C   T_ref = {r0['T_ref']:g} °C   "
                 f"strain = alpha*dT = {r0['eps']:.4e}\n"
                 f"arrows show the free thermal expansion direction (both ends move outward); "
                 f"restrained force EA*alpha*dT = {r0['N_full']:.3f} kN (beams)",
                 fontsize=7.5, color=C_TEMP, va="bottom")
    if path:
        fig.savefig(path, dpi=dpi)
    plt.close(fig)
    return info


def all_views(cases, combos):
    return ([("case", c) for c in cases] + [("combo", c) for c in combos if c.method == "LRFD"] +
            [("combo", c) for c in combos if c.method == "ASD"])


class LoadViewer:
    """Interactive window: choose a load case / combination, toggle layers, save a view.
    Mouse: left-drag rotates, right-drag zooms (middle-drag pans, matplotlib >= 3.7).
    Keys : left / right arrow = previous / next view, g = grid, b = load band."""
    GROUPS = ("Load cases", "LRFD combinations", "ASD combinations")
    TOGGLES = (("Grid", "grid"), ("Load band", "band"), ("Node IDs", "node_ids"),
               ("Member IDs", "member_ids"), ("Diaphragm", "diaphragm"), ("Global axes", "axes"))

    def __init__(self, model, cases, combos, dia):
        from matplotlib.widgets import Button, CheckButtons, RadioButtons
        self.model, self.cases, self.combos, self.dia = model, cases, combos, dia
        self.items = {self.GROUPS[0]: [("case", c) for c in cases],
                      self.GROUPS[1]: [("combo", c) for c in combos if c.method == "LRFD"],
                      self.GROUPS[2]: [("combo", c) for c in combos if c.method == "ASD"]}
        self.group, self.index = self.GROUPS[0], 0
        self.opts = dict(VIEW_DEFAULTS)
        self.fig = plt.figure(figsize=(14, 8.8))
        self.ax = self.fig.add_axes([0.0, 0.0, 0.68, 0.94], projection="3d")
        self.radio = RadioButtons(self.fig.add_axes([0.71, 0.82, 0.27, 0.13]), self.GROUPS)
        self.radio.on_clicked(self._on_group)
        self.b_prev = Button(self.fig.add_axes([0.71, 0.75, 0.12, 0.05]), "< Previous")
        self.b_next = Button(self.fig.add_axes([0.86, 0.75, 0.12, 0.05]), "Next >")
        self.b_prev.on_clicked(lambda e: self.step(-1))
        self.b_next.on_clicked(lambda e: self.step(+1))
        self.name = self.fig.text(0.71, 0.715, "", fontsize=10, fontweight="bold")
        self.checks = CheckButtons(self.fig.add_axes([0.71, 0.47, 0.27, 0.22]),
                                   [t[0] for t in self.TOGGLES], [self.opts[t[1]] for t in self.TOGGLES])
        self.checks.on_clicked(self._on_check)
        self.info = self.fig.text(0.71, 0.44, "", va="top", family="monospace", fontsize=7.6)
        self.b_save = Button(self.fig.add_axes([0.71, 0.02, 0.27, 0.04]), "Save this view as PNG")
        self.b_save.on_clicked(lambda e: self.save_current())
        self.fig.canvas.mpl_connect("key_press_event", self._on_key)
        self.redraw()

    # -- state ------------------------------------------------------------------------------
    @property
    def view(self):
        return self.items[self.group][self.index]

    def select(self, group, index=0):
        self.group, self.index = group, index % len(self.items[group])
        self.redraw()

    def step(self, d):
        self.index = (self.index + d) % len(self.items[self.group])
        self.redraw()

    def toggle(self, key):
        self.opts[key] = not self.opts[key]
        self.redraw()

    def _on_group(self, label):
        self.select(label, 0)

    def _on_check(self, label):
        key = dict(self.TOGGLES)[label]
        self.opts[key] = not self.opts[key]
        self.redraw()

    def _on_key(self, ev):
        if ev.key == "right":
            self.step(+1)
        elif ev.key == "left":
            self.step(-1)
        elif ev.key == "g":
            self.toggle("grid")
        elif ev.key == "b":
            self.toggle("band")

    # -- drawing ---------------------------------------------------------------------------------
    def info_lines(self):
        kind, obj = self.view
        if kind == "case":
            return case_summary_lines(self.model, obj)
        lv = assemble_combination(self.model, self.cases, obj)
        F, M = lv.resultant()
        by_id = {c.id: c for c in self.cases}
        lines = [f"{obj.method} Combination {obj.id}:  {obj.name}", f"  {obj.reference}", f"  status: {obj.status}"]
        lines += [f"  {f:>5g} x LC{cid} {by_id[cid].name}" for cid, f in sorted(obj.factors.items())]
        lines += [f"  resultant F = ({F[0]:+.2f}, {F[1]:+.2f}, {F[2]:+.2f}) kN"]
        return lines

    def redraw(self):
        draw_view(self.ax, self.model, self.cases, self.dia, self.view, self.opts)
        n = len(self.items[self.group])
        self.name.set_text(f"{self.group}: {self.index + 1} of {n}")
        self.info.set_text("\n".join(self.info_lines()))
        self.fig.canvas.draw_idle()

    def save_current(self, path=None):
        title = view_titles(self.view)[0].replace(" ", "_").replace("/", "-")
        path = path or (HERE / "output" / f"view_{title}.png")
        render_view_png(self.model, self.cases, self.dia, self.view, path, self.opts)
        print(f"View saved: {path}")
        return path

    def show(self):
        plt.show()


##############################################################################
# 12. EXCEL LOAD TABS, CONSOLE SUMMARY, VERIFICATION REPORT
##############################################################################

LOAD_SHEETS = ("Load Cases", "Load Items", "Diaphragm", "Load Combinations", "Load Validation", "Temperature")
NSCP_NOTE = ("Combination factors are taken from the handout and from secondary NSCP 2015 sources "
             "(Sec. 203.3.1 / 203.4.1). They have NOT been checked against the printed code.")


def _r6(a):
    return [round(float(v), 6) + 0.0 for v in a]


def write_load_sheets(path, model, cases, dia, combos):
    """Add the Rev. 3 tabs to the workbook written by write_excel(). Values are calculated by
    the script (they document the loads; the loads themselves are defined in the script)."""
    wb = load_workbook(path)
    for name in LOAD_SHEETS:
        if name in wb.sheetnames:
            del wb[name]
    note = ["Calculated by the Python script (values, not formulas).", "Loads: kN, kN/m, kN·m, °C (both unit systems)."]

    # ---- Load Cases ---------------------------------------------------------------------------
    ws = wb.create_sheet("Load Cases")
    rows = []
    for c in cases:
        F, _ = intended_resultant(model, c)
        rows.append([c.id, c.name, c.category, c.code, c.symbol, c.self_weight_factor,
                     c.self_weight_direction if c.has_self_weight else "-", c.description, *_r6(F)])
    _table(ws, ["Case", "Name", "Category", "Code", "Symbol", "Self-weight factor", "Self-weight dir.",
                "Description", "Fx (kN)", "Fy (kN)", "Fz (kN)"], rows,
           widths={2: 28, 3: 13, 8: 64, 9: 11, 10: 11, 11: 11}, formats={9: "0.000", 10: "0.000", 11: "0.000"},
           note_col=13, notes=note + ["Fx, Fy, Fz = resultant of the case (global axes)."])

    # ---- Load Items ---------------------------------------------------------------------------
    ws = wb.create_sheet("Load Items")
    rows = []
    for c in cases:
        if c.has_self_weight:
            for m in model.members:
                rows.append([c.id, c.name, "Self weight", m.name, c.self_weight_direction,
                             int(np.sign(c.self_weight_factor)), round(abs(c.self_weight_factor) * member_si(model, m)["w"], 6),
                             "kN/m", "-"])
        for ld in c.loads:
            if isinstance(ld, MemberDistributedLoad):
                rows.append([c.id, c.name, "Distributed", ld.member_id, ld.direction, int(ld.direction_factor),
                             ld.magnitude, ld.unit, "uniform, full length"])
            elif isinstance(ld, MemberPointLoad):
                rows.append([c.id, c.name, "Member point", ld.member_id, ld.direction, int(ld.direction_factor),
                             ld.magnitude, ld.unit, f"at {ld.location:g} L from end i"])
            elif isinstance(ld, NodalLoad):
                for lab, v in zip(("FX", "FY", "FZ"), ld.vector6[:3]):
                    if abs(v) > 0:
                        rows.append([c.id, c.name, "Nodal force", f"N{ld.node_id}", lab[1], int(np.sign(v)), abs(v), "kN", "-"])
                for lab, v in zip(("MX", "MY", "MZ"), ld.vector6[3:]):
                    if abs(v) > 0:
                        rows.append([c.id, c.name, "Nodal moment", f"N{ld.node_id}", lab[1], int(np.sign(v)), abs(v), "kN·m", "-"])
            elif isinstance(ld, TemperatureLoad):
                for name in ld.member_ids:
                    rows.append([c.id, c.name, "Temperature", name, "axial", 1, ld.temperature_change, "°C",
                                 f"reference {ld.reference_temperature:g} °C"])
    _table(ws, ["Case", "Name", "Type", "Target", "Direction", "Dir. factor", "Magnitude", "Unit", "Detail"], rows,
           widths={2: 28, 3: 14, 9: 24}, formats={7: "0.0000"}, note_col=11,
           notes=note + ["Direction factor -1 = toward the negative axis (gravity: Y, -1)."])

    # ---- Diaphragm ---------------------------------------------------------------------------
    ws = wb.create_sheet("Diaphragm")
    eqs = dia.equations(model)
    rows = [[i + 1, e.description] for i, e in enumerate(eqs)]
    _table(ws, ["Equation", f"Constraint equation (coefficients in {model.units.short('length')})"], rows,
           widths={1: 11, 2: 62}, note_col=4,
           notes=note + [f"{dia.name}: master N{dia.master_node}, constrained nodes {list(dia.constrained_nodes)}, "
                         f"elevation Y = {dia.elevation:g} {model.units.short('length')}.",
                         f"Constrained DOF: {', '.join(dia.degrees_of_freedom)}.  Free: UY, RX, RZ.",
                         "Rigid in the X-Z plane (rotation RY about the vertical axis).",
                         "Generated and tested in Rev. 3; NOT enforced (no solver yet)."])

    # ---- Load Combinations ----------------------------------------------------------------
    ws = wb.create_sheet("Load Combinations")
    ids = [c.id for c in cases]
    rows = [[c.id, c.method, c.name, c.status, c.reference, *[c.factors.get(i, 0.0) for i in ids]] for c in combos]
    _table(ws, ["Combo", "Method", "Name", "Status", "Reference", *[f"LC{i}" for i in ids]], rows,
           widths={3: 26, 4: 13, 5: 54}, formats={6 + j: "0.0" for j in range(len(ids))}, note_col=7 + len(ids),
           notes=note + [NSCP_NOTE, "Columns LC1..LC9 = factor applied to that load case (0 = not used)."])

    # ---- Load Validation --------------------------------------------------------------------------
    ws = wb.create_sheet("Load Validation")
    rows = []
    for c in cases:
        v = validate_case(model, c)
        rows.append([c.id, c.name, *_r6(v["intended_F"]), *_r6(v["computed_F"]), v["force_error"], v["moment_error"],
                     len(v["loaded_nodes"]), len(v["loaded_members"])])
    _table(ws, ["Case", "Name", "Intended Fx", "Intended Fy", "Intended Fz", "Computed Fx", "Computed Fy",
                "Computed Fz", "Force error (kN)", "Moment error (kN·m)", "Loaded nodes", "Loaded members"], rows,
           widths={2: 28}, formats={c_: "0.000" for c_ in range(3, 9)} | {9: "0.0E+00", 10: "0.0E+00"},
           note_col=14, notes=note + ["Intended = from the load definition; computed = from the equivalent nodal loads.",
                                      "This verifies that the LOAD was applied correctly (not structural equilibrium)."])

    # ---- Temperature ---------------------------------------------------------------------------------
    ws = wb.create_sheet("Temperature")
    rows = []
    for c in cases:
        for r in temperature_rows(model, c):
            rows.append([c.id, r["member"], r["group"], r["dT"], r["T_ref"], r["alpha"] * 1e6, r["eps"], r["L"],
                         r["dL_mm"], r["EA"], r["N_full"], r["state"],
                         "indeterminate" if r["N_actual"] is None else round(r["N_actual"], 4)])
    _table(ws, ["Case", "Member", "Group", "dT (°C)", "T ref (°C)", "alpha (1e-6/°C)", "Strain", "L (m)",
                "Free expansion (mm)", "EA (kN)", "EA·alpha·dT (kN)", "Restraint state", "Axial force (kN, + tension)"],
           rows, widths={4: 9, 12: 21, 13: 24, 9: 19, 11: 17},
           formats={6: "0.000", 7: "0.0000E+00", 8: "0.000", 9: "0.0000", 10: "#,##0.0", 11: "0.000"},
           note_col=15, notes=note + ["EA·alpha·dT = axial force if the member were FULLY restrained (compression for heating).",
                                      "Partially restrained members depend on the stiffness of the whole structure:",
                                      "they are indeterminate until the stiffness solution exists."])
    wb.save(path)
    return path


def print_load_summary(model, cases, dia, combos):
    tot, chk, diff = self_weight_check(model)
    print(f"\n=== Rev. {REV} load framework ===")
    print(f"Self weight: {tot:.3f} kN  (section-mass check {chk:.3f} kN, {diff:+.2f} %)")
    print(f"{dia.name}: master N{dia.master_node}, constrained nodes {list(dia.constrained_nodes)}, "
          f"DOF {', '.join(dia.degrees_of_freedom)}, {len(dia.equations(model))} equations")
    print("\nCase  Name                       Category      Resultant force (kN)           Force err")
    for c in cases:
        v = validate_case(model, c)
        f = v["computed_F"]
        print(f"{c.id:>4}  {c.name:<26} {c.category:<12}  ({f[0]:+9.3f}, {f[1]:+9.3f}, {f[2]:+9.3f})   {v['force_error']:.1e}")
    print(f"\n{len(combos)} load combinations ({sum(c.method == 'LRFD' for c in combos)} LRFD, "
          f"{sum(c.method == 'ASD' for c in combos)} ASD) - factors UNVERIFIED against the printed NSCP")


def _table_text(headers, rows, widths=None, left=2):
    """Fixed-width text table; the first `left` columns are left-aligned, the rest right-aligned."""
    widths = widths or [max(len(str(h)), *(len(str(r[i])) for r in rows)) for i, h in enumerate(headers)]
    line = lambda r: "  ".join(str(v).ljust(w) if i < left else str(v).rjust(w) for i, (v, w) in enumerate(zip(r, widths)))
    return [line(headers), "  ".join("-" * w for w in widths)] + [line(r) for r in rows]


def build_report(model, cases, dia, combos, test_result=None, files=(), project=None):
    """Plain-text audit of the load framework (10 sections)."""
    u = model.units
    L = []
    H = lambda n, t: L.extend(["", "=" * 78, f"{n}. {t}", "=" * 78])
    L += ["STRUCTURAL SOLVER Rev. %d - LOAD FRAMEWORK VERIFICATION REPORT" % REV,
          f"Unit system: {u.system} (geometry)   |   loads: kN, kN/m, kN·m, °C   |   solver internal: {u.internal_set}"]
    info = [f"{k}: {v}" for k, v in (project or {}).items() if str(v).strip()]
    if info:
        L.append("Project - " + "   |   ".join(info))

    H(1, "SCOPE AND STATUS")
    L += ["Implemented : load cases, load application (equivalent nodal loads incl. end releases), self weight,",
          "              roof diaphragm definition, NSCP-style combinations, temperature loads, load viewer, tests.",
          "NOT implemented: the stiffness solution. No reactions, member forces or displacements exist yet.",
          "                 The diaphragm equations are generated and tested, not enforced.",
          "'Equilibrium error' below compares the APPLIED load with its definition; it is not structural equilibrium."]

    H(2, "MODEL")
    groups = list(dict.fromkeys(m.group for m in model.members))
    for g in groups:
        m = next(x for x in model.members if x.group == g)
        names = ", ".join(x.name for x in model.members if x.group == g)
        L.append(f"  {g:<10} {m.section:<8} {m.material:<8} beta {m.beta:g}   members {names}")
    L.append(f"  Nodes {len(model.nodes)}, members {len(model.members)}, DOF {model.n_dof} "
             f"(restrained {len(model.restrained_dofs())}, active {model.n_dof - len(model.restrained_dofs())})")

    H(3, "LOAD CASE DEFINITIONS")
    for c in cases:
        L.append(f"  LC{c.id}  {c.name:<26} [{c.category}]  {c.description}")

    H(4, "LOAD VALIDATION (applied load versus definition)")
    for c in cases:
        L += case_summary_lines(model, c) + [""]

    H(5, "SELF-WEIGHT VERIFICATION")
    tot, chk, diff = self_weight_check(model)
    L += [f"  Unit weight x A x L          : {tot:.3f} kN",
          f"  Section mass (kg/m) x g x L  : {chk:.3f} kN   (difference {diff:+.2f} %)",
          "  The library 'Density' is a WEIGHT density (kN/m3): using rho x V x g would give 9.81x too much."]

    H(6, "ROOF DIAPHRAGM")
    L += [f"  {dia.name}: master N{dia.master_node}; constrained nodes {list(dia.constrained_nodes)}; "
          f"elevation Y = {dia.elevation:g} {u.short('length')}",
          f"  Constrained DOF: {', '.join(dia.degrees_of_freedom)}   Free: UY, RX, RZ",
          f"  Global DOF of the master: UX={(dia.master_node - 1) * 6 + 1}, UZ={(dia.master_node - 1) * 6 + 3}, "
          f"RY={(dia.master_node - 1) * 6 + 5}", "  Equations (rigid motion in the X-Z plane):"]
    L += ["    " + e.description for e in dia.equations(model)]

    H(7, "LOAD COMBINATIONS")
    L.append("  " + NSCP_NOTE)
    L += ["  Observations: the roof live load is treated as L (as in the handout); the printed NSCP treats it as Lr with",
          "  different factors. ASD counterparts here are non-factored (handout); the code uses 0.6W / 0.7E / 0.75 factors.",
          "  Wind and seismic act in +X / +Z only; reversed directions are not generated."]
    rows = [[c.id, c.method, c.name, " ".join(f"LC{i}x{f:g}" for i, f in sorted(c.factors.items()))] for c in combos]
    L += ["  Status of every combination: UNVERIFIED (see the Load Combinations tab for the provision each one follows)."]
    L += ["  " + s for s in _table_text(["No", "Method", "Name", "Factors"], rows, left=4)]

    H(8, "TEMPERATURE LOADS")
    for c in cases:
        rows = temperature_rows(model, c)
        if not rows:
            continue
        r0 = rows[0]
        L += [f"  LC{c.id}: dT = {r0['dT']:+g} °C, reference {r0['T_ref']:g} °C, alpha = {r0['alpha'] * 1e6:.2f}e-6 /°C "
              f"(from the material library), strain = {r0['eps']:.4e}",
              "  Thermal DEFORMATION (free expansion) and thermal FORCE (if restrained) are separate quantities."]
        tab = [[r["member"], r["group"], f"{r['dL_mm']:.4f}", f"{r['EA']:,.1f}", f"{r['N_full']:.3f}", r["state"],
                "indeterminate" if r["N_actual"] is None else f"{r['N_actual']:+.3f}"] for r in rows]
        L += ["  " + s for s in _table_text(["Member", "Group", "dL (mm)", "EA (kN)", "EA a dT (kN)", "Restraint", "N (kN)"], tab)]
        EA, Lm, eps = r0["EA"], r0["L"], r0["eps"]
        L += [f"  Bar benchmark (EA={EA:,.1f} kN, L={Lm:g} m): fixed-fixed N = {bar_thermal_benchmark(EA, Lm, eps):+.3f} kN; "
              f"free end N = {bar_thermal_benchmark(EA, Lm, eps, 0.0, None):+.3f} kN",
              "  Equivalent nodal load: axial pair -/+ EA alpha dT along local x, zero net force (self-straining).",
              "  Fully restrained: both ends supported along the axis. Partially restrained: needs the stiffness solution."]

    H(9, "AUTOMATED TESTS")
    if test_result is None:
        L.append("  Not run in this session. Run:  python solver_rev3.py --test")
    else:
        L.append(f"  Tests run: {test_result.testsRun}   failures: {len(test_result.failures)}   "
                 f"errors: {len(test_result.errors)}   -> {'PASS' if test_result.wasSuccessful() else 'FAIL'}")

    H(10, "ASSUMPTIONS AND ITEMS REQUIRING MANUAL VERIFICATION")
    L += ["  1. NSCP 2015 combination factors and applicability: verify against the printed code (see section 7).",
          "  2. Roof live load treated as L; check whether Lr factors are required by your professor.",
          "  3. ROOF BEAM CENTER LOAD is a DEAD load (reference views show [Dead]).",
          "  4. Wind and seismic nodal loads act on the roof-level nodes, +X and +Z only.",
          "  5. Temperature +15 °C is applied to all members, reference temperature 0 °C.",
          "  6. Partially restrained thermal forces are reported as indeterminate (no stiffness solution yet).",
          "  7. Loads are defined in SI in both unit systems; geometry follows the selected system.",
          "  8. End releases other than MY / MZ are not supported by the load generator."]
    if files:
        L += ["", "Files written:"] + [f"  {f}" for f in files]
    return "\n".join(L) + "\n"


##############################################################################
# 13. AUTOMATED TESTS  (python solver_rev3.py --test)
##############################################################################

_FIX = {}


def _fix(system="Metric"):
    """(model, cases, diaphragm, combinations) built once per unit system."""
    if system not in _FIX:
        u = Units(system)
        model = build_cube_model(u, MaterialLibrary(u.system), SectionLibrary())
        cases, dia = define_rev3_loads(model)
        _FIX[system] = (model, cases, dia, generate_combinations(cases))
    return _FIX[system]


def _dof(lv, node, k):
    return lv.nodal[node][k]


class TestSelfWeight(unittest.TestCase):
    def setUp(self):
        self.model, self.cases, self.dia, self.combos = _fix()
        self.lc = self.cases[0]

    def test_direction_is_minus_y(self):
        F, _ = assemble_case(self.model, self.lc).resultant()
        self.assertLess(F[1], 0)
        self.assertAlmostEqual(F[0], 0, 9)
        self.assertAlmostEqual(F[2], 0, 9)
        for g in case_glyphs(self.model, self.lc):
            self.assertEqual(g.dir_text, "-Y")

    def test_total_matches_handout(self):
        self.assertAlmostEqual(self_weight_check(self.model)[0], 29.815, 3)

    def test_crosscheck_with_section_mass(self):
        tot, chk, diff = self_weight_check(self.model)
        self.assertAlmostEqual(chk, 29.773, 3)
        self.assertLess(abs(diff), 0.2)

    def test_is_weight_density_not_mass_density(self):
        self.assertLess(self_weight_check(self.model)[0], 35.0)          # rho*V*g would give ~292 kN

    def test_unit_weight_per_length(self):
        w = {m.name: member_si(self.model, m)["w"] for m in self.model.members}
        self.assertAlmostEqual(w["M1"], 0.3802, 4)
        self.assertAlmostEqual(w["M5"], 0.3802, 4)
        self.assertAlmostEqual(w["M9"], 0.4818, 4)

    def test_every_member_carries_weight(self):
        self.assertEqual(len(case_glyphs(self.model, self.lc)), 12)

    def test_column_weight_is_axial(self):
        for g in case_glyphs(self.model, self.lc):
            self.assertEqual(g.along_axis, g.member in ("M9", "M10", "M11", "M12"))

    def test_column_weight_split_between_ends(self):
        m = member_by_name(self.model, "M9")
        fi, fj = member_equivalent_loads(self.model, m, w_global=np.array([0, -0.4818, 0]))
        self.assertAlmostEqual(fi[1], -0.4818 * 3, 6)
        self.assertAlmostEqual(fj[1], -0.4818 * 3, 6)
        self.assertAlmostEqual(np.abs(fi[3:]).max(), 0, 9)


class TestRoofLoads(unittest.TestCase):
    def setUp(self):
        self.model, self.cases, self.dia, self.combos = _fix()

    def test_roof_dead(self):
        c = self.cases[1]
        self.assertEqual([ld.member_id for ld in c.loads], ["M5", "M6", "M7", "M8"])
        self.assertTrue(all(ld.magnitude == 5.0 and ld.direction_factor == -1 and ld.direction == "Y" for ld in c.loads))
        self.assertAlmostEqual(assemble_case(self.model, c).resultant()[0][1], -120.0, 9)

    def test_roof_live(self):
        c = self.cases[2]
        self.assertEqual(c.category, "Live")
        self.assertTrue(all(ld.magnitude == 3.0 for ld in c.loads))
        self.assertAlmostEqual(assemble_case(self.model, c).resultant()[0][1], -72.0, 9)

    def test_nothing_on_tie_beams_or_base(self):
        for c in self.cases[1:4]:
            lv = assemble_case(self.model, c)
            for n in (1, 2, 3, 4):
                self.assertAlmostEqual(np.abs(lv.nodal[n]).max(), 0, 12, f"LC{c.id} node {n}")

    def test_center_load_location_and_total(self):
        c = self.cases[3]
        self.assertEqual(c.category, "Dead")
        self.assertTrue(all(ld.location == 0.5 and ld.magnitude == 5.0 for ld in c.loads))
        self.assertAlmostEqual(assemble_case(self.model, c).resultant()[0][1], -20.0, 9)
        for g in case_glyphs(self.model, c):
            np.testing.assert_allclose(g.pos, (g.p0 + g.p1) / 2)

    def test_center_load_creates_no_node(self):
        assemble_case(self.model, self.cases[3])
        self.assertEqual(len(self.model.nodes), 8)

    def test_fixed_end_moments_udl(self):
        w = np.array([0, -5.0, 0])
        for name, expect in (("M5", 0.0), ("M7", 0.0), ("M6", 15.0), ("M8", 15.0)):
            fi, fj = member_equivalent_loads(self.model, member_by_name(self.model, name), w_global=w)
            self.assertAlmostEqual(np.linalg.norm(fi[3:]), expect, 6, name)
            self.assertAlmostEqual(np.linalg.norm(fj[3:]), expect, 6, name)
            self.assertAlmostEqual(fi[1], -15.0, 6)

    def test_fixed_end_moments_center_point(self):
        P = np.array([0, -5.0, 0])
        for name, expect in (("M5", 0.0), ("M6", 3.75), ("M7", 0.0), ("M8", 3.75)):
            fi, fj = member_equivalent_loads(self.model, member_by_name(self.model, name), point=(0.5, P))
            self.assertAlmostEqual(np.linalg.norm(fi[3:]), expect, 6, name)
            self.assertAlmostEqual(fi[1], -2.5, 6, name)

    def test_one_end_released_gives_propped_cantilever(self):
        import dataclasses
        m = dataclasses.replace(member_by_name(self.model, "M6"), release_j=("MZ",))
        fi, fj = member_equivalent_loads(self.model, m, w_global=np.array([0, -5.0, 0]))
        self.assertAlmostEqual(fi[1], -5 * 6 * 5 / 8, 6)           # 5wL/8
        self.assertAlmostEqual(fj[1], -5 * 6 * 3 / 8, 6)           # 3wL/8
        self.assertAlmostEqual(np.linalg.norm(fi[3:]), 5 * 36 / 8, 6)
        self.assertAlmostEqual(np.linalg.norm(fj[3:]), 0, 9)

    def test_unsupported_release_is_rejected(self):
        import dataclasses
        m = dataclasses.replace(member_by_name(self.model, "M6"), release_i=("FX",))
        with self.assertRaises(NotImplementedError):
            member_equivalent_loads(self.model, m, w_global=np.array([0, -5.0, 0]))


class TestLateralLoads(unittest.TestCase):
    def setUp(self):
        self.model, self.cases, self.dia, self.combos = _fix()

    def _check(self, idx, per_node, axis, name):
        c = self.cases[idx]
        self.assertEqual(c.name, name)
        lv = assemble_case(self.model, c)
        k = {"X": 0, "Z": 2}[axis]
        for n in (5, 6, 7, 8):
            v = lv.nodal[n]
            self.assertAlmostEqual(v[k], per_node, 9)
            self.assertAlmostEqual(np.abs(np.delete(v, k)).max(), 0, 12)
        for n in (1, 2, 3, 4):
            self.assertAlmostEqual(np.abs(lv.nodal[n]).max(), 0, 12)
        self.assertAlmostEqual(lv.resultant()[0][k], 4 * per_node, 9)
        for g in case_glyphs(self.model, c):
            self.assertEqual(g.dir_text, "+" + axis)

    def test_wind_x(self): self._check(4, 2.5, "X", "WIND X")
    def test_wind_z(self): self._check(5, 2.5, "Z", "WIND Z")
    def test_seismic_x(self): self._check(6, 3.75, "X", "SEISMIC X")
    def test_seismic_z(self): self._check(7, 3.75, "Z", "SEISMIC Z")

    def test_totals(self):
        self.assertAlmostEqual(assemble_case(self.model, self.cases[4]).resultant()[0][0], 10.0)
        self.assertAlmostEqual(assemble_case(self.model, self.cases[6]).resultant()[0][0], 15.0)

    def test_loaded_nodes_come_from_roof_geometry(self):
        elev, ids = find_roof_level(self.model)
        self.assertEqual(ids, [5, 6, 7, 8])
        self.assertEqual(sorted(ld.node_id for ld in self.cases[4].loads), ids)

    def test_wind_and_seismic_are_different_cases(self):
        self.assertNotEqual(self.cases[4].category, self.cases[6].category)
        self.assertNotAlmostEqual(self.cases[4].loads[0].fx, self.cases[6].loads[0].fx)


class TestEquilibrium(unittest.TestCase):
    def setUp(self):
        self.model, self.cases, self.dia, self.combos = _fix()

    def test_every_case_balances(self):
        for c in self.cases:
            v = validate_case(self.model, c)
            self.assertLess(v["force_error"], 1e-9, c.name)
            self.assertLess(v["moment_error"], 1e-9, c.name)

    def test_random_member_loads_balance_with_releases(self):
        rng = np.random.default_rng(7)
        xyz = node_xyz_m(self.model)
        for m in self.model.members:
            for _ in range(10):
                ratio, P, w = float(rng.uniform(0.05, 0.95)), rng.normal(size=3) * 10, rng.normal(size=3) * 5
                L = member_si(self.model, m)["L"]
                for kw, F_in, M_in in (
                        ({"point": (ratio, P)}, P, np.cross(xyz[m.i] + ratio * (xyz[m.j] - xyz[m.i]), P)),
                        ({"w_global": w}, w * L, np.cross((xyz[m.i] + xyz[m.j]) / 2, w * L))):
                    fi, fj = member_equivalent_loads(self.model, m, **kw)
                    F = fi[:3] + fj[:3]
                    M = np.cross(xyz[m.i], fi[:3]) + fi[3:] + np.cross(xyz[m.j], fj[:3]) + fj[3:]
                    self.assertLess(np.linalg.norm(F - F_in), 1e-9)
                    self.assertLess(np.linalg.norm(M - M_in), 1e-9)

    def test_summary_text(self):
        t = "\n".join(case_summary_lines(self.model, self.cases[4]))
        self.assertIn("Number of loaded nodes   : 4", t)
        self.assertIn("load per node: 2.500 kN", t)
        self.assertIn("Equilibrium error", t)

    def test_dof_vector_layout(self):
        lv = assemble_case(self.model, self.cases[4])
        v = lv.dof_vector()
        self.assertEqual(v.size, 48)
        self.assertAlmostEqual(v[(5 - 1) * 6 + 0], 2.5)      # UX of N5 is DOF 25
        self.assertAlmostEqual(v[24], 2.5)
        self.assertAlmostEqual(v.sum(), 10.0)


class TestDiaphragm(unittest.TestCase):
    def setUp(self):
        self.model, self.cases, self.dia, self.combos = _fix()

    def test_master_and_slaves(self):
        self.assertEqual(self.dia.master_node, 5)
        self.assertEqual(self.dia.constrained_nodes, (6, 7, 8))
        self.assertEqual(self.dia.elevation, 6.0)

    def test_constrained_dof(self):
        self.assertEqual(self.dia.degrees_of_freedom, ("UX", "UZ", "RY"))

    def test_nine_equations(self):
        self.assertEqual(len(self.dia.equations(self.model)), 9)

    def test_only_constrained_dof_appear(self):
        for e in self.dia.equations(self.model):
            for _, dof, _ in e.terms:
                self.assertIn(dof, ("UX", "UZ", "RY"))

    def test_master_dof_numbers(self):
        C = self.dia.constraint_matrix(self.model)
        self.assertEqual(C.shape, (9, 48))
        self.assertEqual(np.linalg.matrix_rank(C), 9)
        used = set(np.nonzero(np.abs(C).sum(axis=0))[0] + 1)
        for dof in (25, 27, 29):                                       # N5: UX, UZ, RY
            self.assertIn(dof, used)
        for dof in (26, 28, 30):                                       # N5: UY, RX, RZ stay free
            self.assertNotIn(dof, used)

    def _rigid(self, ux, uz, th):
        u = np.zeros(48)
        m = self.model.nodes[5]
        f = self.model.units.factor("length")
        for nid in self.dia.all_nodes:
            n = self.model.nodes[nid]
            dx, dz = (n.x - m.x) * f, (n.z - m.z) * f
            b = (nid - 1) * 6
            u[b], u[b + 2], u[b + 4] = ux + th * dz, uz - th * dx, th
        return u

    def test_rigid_body_motion_satisfies_equations(self):
        C = self.dia.constraint_matrix(self.model)
        rng = np.random.default_rng(3)
        for _ in range(20):
            u = self._rigid(*rng.normal(size=3))
            self.assertLess(np.abs(C @ u).max(), 1e-9)

    def test_non_rigid_motion_violates(self):
        C = self.dia.constraint_matrix(self.model)
        u = self._rigid(1.0, 2.0, 0.01)
        u[(7 - 1) * 6] += 0.5
        self.assertGreater(np.abs(C @ u).max(), 0.1)

    def test_vertical_motion_is_free(self):
        C = self.dia.constraint_matrix(self.model)
        u = np.zeros(48)
        for nid in self.dia.all_nodes:
            u[(nid - 1) * 6 + 1] = np.random.default_rng(nid).normal()
        self.assertAlmostEqual(np.abs(C @ u).max(), 0, 12)

    def test_non_coplanar_roof_is_rejected(self):
        import dataclasses
        nodes = [dataclasses.replace(n, y=n.y + 0.5) if n.id == 7 else n for n in self.model.nodes.values()]
        bad = Model(nodes, self.model.members, self.model.units, self.model.materials, self.model.sections)
        with self.assertRaises(ValueError):
            find_roof_level(bad)


class TestCombinations(unittest.TestCase):
    def setUp(self):
        self.model, self.cases, self.dia, self.combos = _fix()

    def test_count_and_numbering(self):
        self.assertEqual(len(self.combos), 24)
        self.assertEqual([c.id for c in self.combos], list(range(1, 25)))
        self.assertEqual({c.method for c in self.combos[:12]}, {"LRFD"})
        self.assertEqual({c.method for c in self.combos[12:]}, {"ASD"})
        self.assertEqual(len({c.name for c in self.combos if c.method == "LRFD"}), 12)

    def test_first_lrfd_and_first_asd(self):
        c1, c13 = self.combos[0], self.combos[12]
        self.assertEqual((c1.method, c1.name), ("LRFD", "1.4D"))
        self.assertEqual(c1.factors, {1: 1.4, 2: 1.4, 4: 1.4})
        self.assertEqual((c13.method, c13.name), ("ASD", "D"))
        self.assertEqual(c13.factors, {1: 1.0, 2: 1.0, 4: 1.0})

    def test_vector_is_sum_of_factored_cases(self):
        by_id = {c.id: c for c in self.cases}
        for combo in self.combos:
            expect = sum(f * assemble_case(self.model, by_id[i]).dof_vector() for i, f in combo.factors.items())
            got = assemble_combination(self.model, self.cases, combo).dof_vector()
            np.testing.assert_allclose(got, expect, atol=1e-9, err_msg=combo.name)

    def test_worked_example(self):
        c = next(x for x in self.combos if x.name == "1.2D + 1.0Wx + 1.0L")
        F, _ = assemble_combination(self.model, self.cases, c).resultant()
        self.assertAlmostEqual(F[0], 10.0, 9)
        self.assertAlmostEqual(F[1], -(1.2 * (29.815 + 120 + 20) + 72), 2)
        self.assertAlmostEqual(F[2], 0.0, 9)

    def test_dead_includes_center_load(self):
        self.assertIn(4, self.combos[0].factors)

    def test_one_lateral_case_at_a_time(self):
        for c in self.combos:
            self.assertLessEqual(len({5, 6} & set(c.factors)), 1)
            self.assertLessEqual(len({7, 8} & set(c.factors)), 1)

    def test_not_universally_applicable(self):
        no_t = generate_combinations([c for c in self.cases if c.category != "Temperature"])
        self.assertEqual(len(no_t), 20)
        self.assertFalse(any(9 in c.factors for c in no_t))
        no_w = generate_combinations([c for c in self.cases if c.category != "Wind"])
        self.assertFalse(any({5, 6} & set(c.factors) for c in no_w))
        self.assertEqual(generate_combinations([c for c in self.cases if c.category == "Dead"])[0].name, "1.4D")

    def test_all_flagged_unverified(self):
        self.assertTrue(all(c.status == "UNVERIFIED" and c.reference for c in self.combos))

    def test_temperature_combinations(self):
        t = [c for c in self.combos if 9 in c.factors]
        self.assertEqual(len(t), 4)
        self.assertEqual(sorted((c.method, c.name) for c in t),
                         [("ASD", "D + L + T"), ("ASD", "D + T"), ("LRFD", "1.2D + 1.2T"), ("LRFD", "1.2D + 1.2T + 1.6L")])


class TestUnitChecks(unittest.TestCase):
    def test_temperature_cannot_be_kN(self):
        with self.assertRaises(LoadUnitError):
            TemperatureLoad(("M1",), 15.0, unit="kN")

    def test_distributed_kNm_is_rejected_with_hint(self):
        with self.assertRaises(LoadUnitError) as cm:
            MemberDistributedLoad("M5", "Y", 5.0, unit="kN-m")
        self.assertIn("moment", str(cm.exception))

    def test_force_unit_wrong(self):
        with self.assertRaises(LoadUnitError):
            NodalLoad(5, fx=1.0, force_unit="kN/m")
        with self.assertRaises(LoadUnitError):
            MemberPointLoad("M5", 0.5, "Y", 5.0, unit="kN/m")

    def test_moment_unit_wrong(self):
        with self.assertRaises(LoadUnitError):
            NodalLoad(5, mx=1.0, moment_unit="kN")

    def test_aliases_accepted(self):
        NodalLoad(5, mx=1.0, moment_unit="kN-m")
        MemberDistributedLoad("M5", "Y", 5.0, unit="kn/m")
        TemperatureLoad(("M1",), 15.0, unit="degC")

    def test_bad_direction_and_location(self):
        with self.assertRaises(ValueError):
            MemberDistributedLoad("M5", "W", 5.0)
        with self.assertRaises(ValueError):
            MemberDistributedLoad("M5", "Y", 5.0, direction_factor=0.5)
        with self.assertRaises(ValueError):
            MemberPointLoad("M5", 1.0, "Y", 5.0)

    def test_unknown_category_and_member(self):
        with self.assertRaises(ValueError):
            LoadCase(1, "X", "Snow")
        model = _fix()[0]
        with self.assertRaises(KeyError):
            assemble_case(model, LoadCase(1, "X", "Dead", loads=[MemberDistributedLoad("M99", "Y", 1.0)]))
        with self.assertRaises(KeyError):
            assemble_case(model, LoadCase(1, "X", "Wind", loads=[NodalLoad(99, fx=1.0)]))

    def test_non_uniform_distribution_not_supported(self):
        with self.assertRaises(NotImplementedError):
            MemberDistributedLoad("M5", "Y", 5.0, distribution_type="triangular")


class TestTemperature(unittest.TestCase):
    def setUp(self):
        self.model, self.cases, self.dia, self.combos = _fix()
        self.case = self.cases[8]
        self.rows = {r["member"]: r for r in temperature_rows(self.model, self.case)}

    def test_alpha_and_strain(self):
        r = self.rows["M1"]
        self.assertAlmostEqual(r["alpha"], 11.7e-6, 12)
        self.assertAlmostEqual(r["eps"], 1.755e-4, 9)

    def test_free_expansion(self):
        self.assertAlmostEqual(self.rows["M1"]["dL_mm"], 1.053, 3)

    def test_axial_rigidity(self):
        self.assertAlmostEqual(self.rows["M1"]["EA"], 987743.1, 0)

    def test_restrained_force(self):
        self.assertAlmostEqual(self.rows["M1"]["N_full"], 173.349, 3)
        self.assertAlmostEqual(self.rows["M1"]["N_actual"], -173.349, 3)       # compression when heated

    def test_nodal_vector_is_axial_pair(self):
        m = member_by_name(self.model, "M2")
        fi, fj = member_thermal_loads(self.model, m, 15.0)
        x, _, _ = self.model.local_axes(m)
        np.testing.assert_allclose(fi[:3], -173.349 * x, atol=1e-3)
        np.testing.assert_allclose(fj[:3], 173.349 * x, atol=1e-3)
        np.testing.assert_allclose(fi + fj, 0, atol=1e-12)

    def test_vector_not_empty_but_net_zero(self):
        lv = assemble_case(self.model, self.case)
        self.assertGreater(lv.max_abs(), 100.0)
        F, M = lv.resultant()
        self.assertLess(np.abs(F).max(), 1e-9)
        self.assertLess(np.abs(M).max(), 1e-9)

    def test_applies_to_all_twelve_members(self):
        self.assertEqual(len(self.rows), 12)
        self.assertEqual(len({g.member for g in case_glyphs(self.model, self.case)}), 12)

    def test_restraint_states(self):
        for n in ("M1", "M2", "M3", "M4"):
            self.assertEqual(self.rows[n]["state"], "fully restrained", n)
        for n in ("M5", "M6", "M7", "M8", "M9", "M10", "M11", "M12"):
            self.assertEqual(self.rows[n]["state"], "partially restrained", n)
            self.assertIsNone(self.rows[n]["N_actual"], n)

    def test_free_member(self):
        u = Units("Metric")
        nodes = [Node(1, 0, 0, 0, "Pinned"), Node(2, 6, 0, 0, "Free")]
        mem = [Member("M1", 1, 2, "Tie Beam", 0.0, section="W12X26", material="A992")]
        model = Model(nodes, mem, u, MaterialLibrary("Metric"), SectionLibrary())
        self.assertEqual(restraint_state(model, mem[0]), "free")

    def test_bar_benchmark(self):
        r = self.rows["M1"]
        EA, L, eps = r["EA"], r["L"], r["eps"]
        self.assertAlmostEqual(bar_thermal_benchmark(EA, L, eps), -173.349, 3)
        self.assertAlmostEqual(bar_thermal_benchmark(EA, L, eps, 0.0, None), 0.0, 9)
        self.assertAlmostEqual(bar_thermal_benchmark(EA, L, eps, 1e5, 1e5), -EA * eps / (1 + EA / L * 2e-5), 6)
        big = bar_thermal_benchmark(EA, L, eps, 1e12, 1e12)
        self.assertAlmostEqual(big, -173.349, 2)

    def test_partial_restraint_lies_between_limits(self):
        r = self.rows["M5"]
        n = bar_thermal_benchmark(r["EA"], r["L"], r["eps"], 5e4, 5e4)
        self.assertTrue(-r["N_full"] < n < 0)

    def test_sign_and_linearity(self):
        m = member_by_name(self.model, "M1")
        a = thermal_data(self.model, m, 15.0)["N_restrained"]
        self.assertAlmostEqual(thermal_data(self.model, m, -15.0)["N_restrained"], -a, 9)
        self.assertAlmostEqual(thermal_data(self.model, m, 30.0)["N_restrained"], 2 * a, 9)
        self.assertEqual(thermal_data(self.model, m, 0.0)["N_restrained"], 0.0)

    def test_view_has_no_force_labels(self):
        info = draw_view(plt.figure().add_subplot(111, projection="3d"), self.model, self.cases, self.dia,
                         ("case", self.case))
        plt.close("all")
        self.assertTrue(all("°C" in g.label and "kN" not in g.label for g in info["glyphs"]))
        self.assertIn("temperature: +15 °C on 12 members", info["legend_labels"])

    def test_imperial_gives_same_strain(self):
        model_i, cases_i, _, _ = _fix("Imperial")
        r = {x["member"]: x for x in temperature_rows(model_i, cases_i[8])}["M1"]
        self.assertAlmostEqual(r["eps"], 1.755e-4, 6)
        self.assertAlmostEqual(r["dL_mm"], 1.053, 2)


class TestViewerData(unittest.TestCase):
    def setUp(self):
        self.model, self.cases, self.dia, self.combos = _fix()

    def _kinds(self, idx):
        gs = case_glyphs(self.model, self.cases[idx])
        return {g.kind for g in gs}, len(gs)

    def test_glyph_kinds_and_counts(self):
        expect = [({"selfweight"}, 12), ({"distributed"}, 4), ({"distributed"}, 4), ({"point"}, 4),
                  ({"nodal"}, 4), ({"nodal"}, 4), ({"nodal"}, 4), ({"nodal"}, 4), ({"temperature"}, 12)]
        for i, e in enumerate(expect):
            self.assertEqual(self._kinds(i), e, f"LC{i + 1}")

    def test_magnitudes_locations_directions(self):
        for g in case_glyphs(self.model, self.cases[1]):
            self.assertEqual((g.magnitude, g.dir_text, g.unit), (5.0, "-Y", "kN/m"))
            self.assertIn(g.member, ("M5", "M6", "M7", "M8"))
        for g in case_glyphs(self.model, self.cases[3]):
            self.assertEqual((g.magnitude, g.dir_text, g.label), (5.0, "-Y", "5.000 kN -Y"))
            self.assertAlmostEqual(g.pos[1], 6.0)
        for g in case_glyphs(self.model, self.cases[4]):
            self.assertEqual(g.label, "2.500 kN +X")
            self.assertIn(g.node, (5, 6, 7, 8))

    def test_legend_matches_reference(self):
        t = lambda i: [x[1] for x in legend_texts(case_glyphs(self.model, self.cases[i]))]
        self.assertEqual(t(0), ["self weight: 0.3802, 0.4818 kN/m -Y"])
        self.assertEqual(t(1), ["distributed: 5 kN/m -Y"])
        self.assertEqual(t(2), ["distributed: 3 kN/m -Y"])
        self.assertEqual(t(3), ["point: 5 kN -Y"])
        self.assertEqual(t(4), ["nodal: 2.5 kN +X"])
        self.assertEqual(t(7), ["nodal: 3.75 kN +Z"])
        self.assertEqual(t(8), ["temperature: +15 °C on 12 members"])

    def test_combination_scaling_and_legend(self):
        gs = view_glyphs(self.model, self.cases, ("combo", self.combos[0]))
        labels = [x[1] for x in legend_texts(gs)]
        self.assertEqual(labels, ["distributed: 7 kN/m -Y", "point: 7 kN -Y", "self weight: 0.5323, 0.6746 kN/m -Y"])

    def test_titles(self):
        self.assertEqual(view_titles(("case", self.cases[0]))[0], "Load Case 1 - DEAD / SELF WEIGHT")
        self.assertEqual(view_titles(("combo", self.combos[0]))[0], "LRFD Combination 1 - 1.4D")
        self.assertEqual(view_titles(("combo", self.combos[12]))[0], "ASD Combination 13 - D")
        self.assertEqual(view_titles(("case", self.cases[0]))[1], "Load Case 1 - DEAD / SELF WEIGHT [Dead]")
        self.assertEqual(view_titles(("combo", self.combos[12]))[1], "Combination 13 [ASD]")

    def _draw(self, view, **opts):
        fig = plt.figure(figsize=(6, 6))
        ax = fig.add_subplot(111, projection="3d")
        info = draw_view(ax, self.model, self.cases, self.dia, view, opts)
        return fig, ax, info

    def test_band_toggle_keeps_glyphs(self):
        f1, a1, i1 = self._draw(("case", self.cases[1]), band=True)
        f2, a2, i2 = self._draw(("case", self.cases[1]), band=False)
        n = lambda ax: sum(isinstance(c, Poly3DCollection) for c in ax.collections)
        self.assertEqual(i1["n_glyphs"], i2["n_glyphs"])
        self.assertEqual(n(a1), 4)
        self.assertEqual(n(a2), 0)
        plt.close("all")

    def test_grid_toggle(self):
        f1, a1, _ = self._draw(("case", self.cases[0]), grid=True)
        f2, a2, _ = self._draw(("case", self.cases[0]), grid=False)
        self.assertTrue(a1.xaxis.pane.get_visible())
        self.assertFalse(a2.xaxis.pane.get_visible())
        plt.close("all")

    def test_layer_toggles_remove_text(self):
        _, ax_on, _ = self._draw(("case", self.cases[4]))
        _, ax_off, _ = self._draw(("case", self.cases[4]), node_ids=False, member_ids=False, diaphragm=False, axes=False)
        texts = lambda ax: [t.get_text() for t in ax.texts]
        self.assertIn("N5", texts(ax_on))
        self.assertIn("M1", texts(ax_on))
        self.assertNotIn("N5", texts(ax_off))
        self.assertNotIn("M1", texts(ax_off))
        self.assertFalse(any("DIAPHRAGM" in t for t in texts(ax_off)))
        plt.close("all")

    def test_every_case_and_sample_combinations_render(self):
        for v in [("case", c) for c in self.cases] + [("combo", self.combos[i]) for i in (0, 2, 10, 12, 22)]:
            info = render_view_png(self.model, self.cases, self.dia, v, None)
            self.assertGreater(info["n_glyphs"], 0)

    def test_png_size(self):
        import tempfile
        p = Path(tempfile.mkdtemp()) / "t.png"
        render_view_png(self.model, self.cases, self.dia, ("case", self.cases[0]), p)
        img = plt.imread(str(p))
        self.assertEqual(img.shape[:2], (910, 880))

    def test_viewer_navigation(self):
        v = LoadViewer(self.model, self.cases, self.combos, self.dia)
        self.assertEqual(len(v.items[v.GROUPS[0]]), 9)
        self.assertEqual(len(v.items[v.GROUPS[1]]), 12)
        self.assertEqual(len(v.items[v.GROUPS[2]]), 12)
        v.select(v.GROUPS[1], 0)
        self.assertEqual(view_titles(v.view)[0], "LRFD Combination 1 - 1.4D")
        v.step(-1)
        self.assertEqual(v.index, 11)
        v.select(v.GROUPS[2], 0)
        self.assertEqual(view_titles(v.view)[0], "ASD Combination 13 - D")
        v.toggle("grid")
        self.assertFalse(v.opts["grid"])
        self.assertTrue(any("resultant" in s for s in v.info_lines()))
        plt.close("all")


class TestCompatibility(unittest.TestCase):
    def setUp(self):
        self.model, self.cases, self.dia, self.combos = _fix()

    def test_rev2_dof_bookkeeping(self):
        m = self.model
        self.assertEqual((m.n_dof, len(m.restrained_dofs()), m.n_dof - len(m.restrained_dofs())), (48, 12, 36))
        self.assertEqual(sum(len(x) for x in (m.member_end_dofs(k) for k in m.members)), 144)
        self.assertEqual(sum(d["released"] for k in m.members for d in m.member_end_dofs(k)), 8)

    def test_rev2_local_axes_and_releases(self):
        m = member_by_name(self.model, "M9")
        x, y, z = self.model.local_axes(m)
        np.testing.assert_allclose(y, [0, 0, 1], atol=1e-12)
        np.testing.assert_allclose(z, [1, 0, 0], atol=1e-12)
        self.assertEqual([k.name for k in self.model.members if k.is_pinned], ["M1", "M3", "M5", "M7"])

    def test_rev3_sections_and_material(self):
        got = {m.group: (m.section, m.material) for m in self.model.members}
        self.assertEqual(got["Tie Beam"], ("W12X26", "A992"))
        self.assertEqual(got["Roof Beam"], ("W12X26", "A992"))
        self.assertEqual(got["Column"], ("W10X33", "A992"))

    def test_excel_round_trip(self):
        import tempfile
        p = Path(tempfile.mkdtemp()) / "m.xlsx"
        write_excel(self.model, p)
        write_load_sheets(p, self.model, self.cases, self.dia, self.combos)
        back = read_excel(p)
        self.assertEqual([(m.name, m.section, m.material, m.release_i) for m in back.members],
                         [(m.name, m.section, m.material, m.release_i) for m in self.model.members])
        wb = load_workbook(p)
        for name in LOAD_SHEETS:
            self.assertIn(name, wb.sheetnames)
        self.assertEqual(wb["Load Combinations"].max_row, 25)

    def test_imperial_matches_metric(self):
        mi, ci, di, _ = _fix("Imperial")
        self.assertAlmostEqual(assemble_case(mi, ci[1]).resultant()[0][1], -120.0, 6)
        self.assertAlmostEqual(assemble_case(mi, ci[4]).resultant()[0][0], 10.0, 9)
        self.assertLess(abs(self_weight_check(mi)[0] / 29.815 - 1), 0.003)
        self.assertEqual((di.master_node, di.constrained_nodes), (5, (6, 7, 8)))
        for c in ci:
            self.assertLess(validate_case(mi, c)["force_error"], 1e-9)

    def test_report_has_ten_sections(self):
        txt = build_report(self.model, self.cases, self.dia, self.combos)
        for n in range(1, 11):
            self.assertRegex(txt, rf"(?m)^{n}\. [A-Z]")
        self.assertIn("NOT implemented", txt)
        self.assertIn("UNVERIFIED", txt)


def run_tests(verbosity=1):
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules.get(__name__, sys.modules['__main__']))
    stream = sys.stdout if verbosity else io.StringIO()
    return unittest.TextTestRunner(stream=stream, verbosity=verbosity).run(suite)


##############################################################################
# 14. DASHBOARD LOGIC  (no Qt: controller, model view, picking, spreadsheets)
##############################################################################

# Design rule: everything the dashboard SHOWS or DOES lives in this section, which has no Qt
# code and is covered by the automated tests. The PyQt6 window (next section) only asks the
# controller for data (rows, text, figures) and displays it. PyQt6 is imported lazily, so the
# file still runs (classic mode) on a computer where PyQt6 is not installed.

VIEW_GROUPS = LoadViewer.GROUPS
SEL_COLOR = "#f59e0b"

MODEL_VIEW_LABELS = [("members", "Members"), ("member_labels", "Member labels"),
                     ("material_labels", "Material labels"), ("section_labels", "Section labels"),
                     ("local_axes", "Local axes"), ("releases", "Releases"), ("nodes", "Nodes"),
                     ("node_labels", "Node labels"), ("supports", "Supports"),
                     ("global_axes", "Global axes"), ("grid", "Grid")]
MODEL_VIEW_DEFAULTS = {k: (k != "material_labels" and k != "section_labels") for k, _ in MODEL_VIEW_LABELS}
LOAD_VIEW_LABELS = [("grid", "Grid"), ("band", "Load band"), ("node_ids", "Node IDs"),
                    ("member_ids", "Member IDs"), ("diaphragm", "Diaphragm"), ("axes", "Global axes")]

# camera presets (elevation, azimuth) of matplotlib. Our global Y is the vertical axis; matplotlib
# draws (X, Z, Y), so "from +Z" means the camera sits on matplotlib's +y side.
CAMERA_PRESETS = {"ISO": (28, -58), "XY": (0, -90), "XZ": (90, -90), "YZ": (0, 0),
                  "+X": (0, 0), "-X": (0, 180), "+Z": (0, 90), "-Z": (0, -90), "+Y": (90, -90), "-Y": (-90, -90)}

DATA_ENTRY_ITEMS = ["Materials", "Section Sets", "Node Coordinates", "Boundary Conditions", "Diaphragms",
                    "Members", "Member Properties", "Basic Load Cases", "Nodal Loads", "Point Loads",
                    "Distributed Loads", "Temperature Loads", "Load Combinations"]
RESULT_ITEMS = ["Node Reactions", "Node Deflections", "Story Drift", "Member Forces", "Member Stresses",
                "Member Torsions", "Member Deflections", "Suggested Design", "Code Check"]
PROJECT_FIELDS = ["Model name", "Company", "Designer", "Project number", "Project notes", "Checked by"]


def view_info_lines(model, cases, view):
    """Text shown under the viewer: validation of a case, or the factors of a combination."""
    kind, obj = view
    if kind == "case":
        return case_summary_lines(model, obj)
    F, M = assemble_combination(model, cases, obj).resultant()
    by_id = {c.id: c for c in cases}
    lines = [f"{obj.method} Combination {obj.id}:  {obj.name}", f"  provision : {obj.reference}",
             f"  status    : {obj.status}"]
    lines += [f"  {f:>5g} x LC{cid} {by_id[cid].name}" for cid, f in sorted(obj.factors.items())]
    lines.append(f"  resultant force = ({F[0]:+.3f}, {F[1]:+.3f}, {F[2]:+.3f}) kN")
    return lines


# ----------------------------------------------------------------------------
# Model view (the structure itself: members, nodes, supports, releases, local axes ...)
# ----------------------------------------------------------------------------
def draw_model_view(ax, model, opts=None, sel_nodes=(), sel_members=()):
    """Draw the structural model on a 3D axes. Returns what was drawn (for tests)."""
    from mpl_toolkits.mplot3d import proj3d    # noqa: F401  (registers the 3D projection helpers)
    o = dict(MODEL_VIEW_DEFAULTS)
    o.update(opts or {})
    again = getattr(ax, "_drawn_once", False)
    elev, azim = (ax.elev, ax.azim) if again else (28, -58)
    lims = (ax.get_xlim(), ax.get_ylim(), ax.get_zlim()) if again else None
    ax.clear()
    ax._drawn_once = True
    ax.computed_zorder = False
    k = model.edge / 6.0
    L_unit = model.units.short("length")
    pin_frac = 0.09
    n_lines = 0

    for m in model.members:
        pi, pj = model.end_points(m)
        sel = m.name in sel_members
        if o["members"]:
            ax.plot(*zip(_p(pi), _p(pj)), color=SEL_COLOR if sel else (C_COLUMN_V if m.is_column else C_BEAM_V),
                    lw=5.5 if sel else 3.2, solid_capstyle="round", zorder=1)
            n_lines += 1
        mid = (pi + pj) / 2
        parts = [t for flag, t in ((o["member_labels"], m.name), (o["section_labels"], m.section),
                                   (o["material_labels"], m.material)) if flag]
        if parts:
            x, y, z = _p(mid + k * np.array([0.12, 0.05, 0.0]))
            ax.text(x, y, z, "\n".join(parts), color=C_MEMBER_ID, fontsize=8, fontweight="bold", zorder=9)
        if o["local_axes"]:
            ex, ey, ez = model.local_axes(m)
            for vec, col in ((ex, C_LX), (ey, C_LY), (ez, C_LZ)):
                _arrow(ax, mid, 0.7 * k * vec, col, lw=1.8, ratio=0.3, zorder=4)
        if o["releases"]:
            for rel, pt, sign in ((m.release_i, pi, +1), (m.release_j, pj, -1)):
                if rel:
                    ax.scatter(*_p(pt + sign * pin_frac * (pj - pi)), s=90, facecolors="white", edgecolors="black",
                               linewidths=2.2, depthshade=False, zorder=6)

    for n in model.nodes.values():
        sel = n.id in sel_nodes
        if o["supports"] and n.support == "Pinned":
            _draw_pinned_support(ax, n.xyz, w=0.45 * k, h=0.8 * k)
        elif o["supports"] and n.support == "Fixed":
            ax.scatter(*_p(n.xyz - np.array([0, 0.35 * k, 0])), marker="s", s=140, color="#374151",
                       depthshade=False, zorder=3)
        if o["nodes"] or sel:
            ax.scatter(*_p(n.xyz), s=150 if sel else 70, color=SEL_COLOR if sel else (C_SUP if n.support != "Free" else C_FREE),
                       edgecolors="black", linewidths=0.8, depthshade=False, zorder=5)
        if o["node_labels"]:
            d = n.dofs
            x, y, z = _p(n.xyz + k * np.array([0.25, 0.0, 0.25]))
            ax.text(x, y, z, f"N{n.id}\nDOF {d[0]}-{d[-1]}", fontsize=9, fontweight="bold", zorder=10)

    if o["global_axes"]:
        org = np.array([-1.0, -1.0, -1.0]) * k
        for vec, c, name in ((np.array([2.0, 0, 0]), "#e8590c", "X"), (np.array([0, 2.0, 0]), "#1d4ed8", "Y"),
                             (np.array([0, 0, 2.0]), "#8b4513", "Z")):
            _arrow(ax, org, vec * k, c, lw=2.6, ratio=0.25, zorder=8)
            x, y, z = _p(org + vec * k * 1.18)
            ax.text(x, y, z, name, color=c, fontsize=12, fontweight="bold", ha="center", zorder=9)

    ax.set_xlim(*(lims[0] if lims else (-k, 7 * k)))
    ax.set_ylim(*(lims[1] if lims else (-k, 7 * k)))
    ax.set_zlim(*(lims[2] if lims else (-k, 7 * k)))
    for a in (ax.xaxis, ax.yaxis, ax.zaxis):
        a.set_major_locator(MaxNLocator(nbins=8, integer=True))
    ax.tick_params(labelsize=9)
    ax.set_xlabel(f"X ({L_unit}) - lateral", fontsize=10, fontweight="bold")
    ax.set_ylabel(f"Z ({L_unit}) - lateral", fontsize=10, fontweight="bold")
    ax.set_zlabel(f"Y ({L_unit}) - vertical", fontsize=10, fontweight="bold")
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev, azim)
    _set_grid(ax, o["grid"])
    ax.set_title(f"Structural model - {model.units.system} units", fontsize=12, fontweight="bold")
    return {"members_drawn": n_lines, "texts": [t.get_text() for t in ax.texts]}


def set_camera(ax, name):
    """Move the camera to a named preset (ISO, XY, XZ, YZ, +X ... -Y)."""
    elev, azim = CAMERA_PRESETS[name]
    ax.view_init(elev, azim)


def rotate_camera(ax, d_elev, d_azim):
    ax.view_init(max(-90, min(90, ax.elev + d_elev)), ax.azim + d_azim)


def zoom_axes(ax, factor):
    """factor < 1 zooms in, > 1 zooms out (about the centre of the current limits)."""
    for get, setter in ((ax.get_xlim, ax.set_xlim), (ax.get_ylim, ax.set_ylim), (ax.get_zlim, ax.set_zlim)):
        lo, hi = get()
        c, h = (lo + hi) / 2, (hi - lo) / 2 * factor
        setter(c - h, c + h)


def fit_extents(ax, model):
    k = model.edge / 6.0
    ax.set_xlim(-k, 7 * k)
    ax.set_ylim(-k, 7 * k)
    ax.set_zlim(-k, 7 * k)


def project_to_pixels(ax, points):
    """Display (pixel) coordinates of global points. The figure must have been drawn once."""
    from mpl_toolkits.mplot3d import proj3d
    M = ax.get_proj()
    out = []
    for p in points:
        x, y, z = _p(p)
        x2, y2, _ = proj3d.proj_transform(x, y, z, M)
        out.append(ax.transData.transform((x2, y2)))
    return np.array(out)


def pick_item(ax, model, px, py, mode="node", tol=12.0):
    """Nearest node ('node' mode) or member ('member' mode) to the pixel (px, py), or None."""
    click = np.array([px, py], dtype=float)
    if mode == "node":
        ids = list(model.nodes)
        pix = project_to_pixels(ax, [model.nodes[i].xyz for i in ids])
        d = np.linalg.norm(pix - click, axis=1)
        j = int(np.argmin(d))
        return ids[j] if d[j] <= tol else None
    best, best_d = None, tol
    for m in model.members:
        a, b = project_to_pixels(ax, list(model.end_points(m)))
        ab = b - a
        t = 0.0 if np.dot(ab, ab) == 0 else float(np.clip(np.dot(click - a, ab) / np.dot(ab, ab), 0, 1))
        dist = float(np.linalg.norm(click - (a + t * ab)))
        if dist <= best_d:
            best, best_d = m.name, dist
    return best


# ----------------------------------------------------------------------------
# Controller
# ----------------------------------------------------------------------------
class DashboardController:
    """State and data of the dashboard (no Qt): model, loads, selection, view options."""

    def __init__(self, system=DEFAULT_SYSTEM, path=None):
        self.opts = dict(VIEW_DEFAULTS)                  # load view layers
        self.model_opts = dict(MODEL_VIEW_DEFAULTS)      # 3D model view layers
        self.project = {k: "" for k in PROJECT_FIELDS}
        self.project["Model name"] = "Cube 6 m"
        self.side_m = SIDE_M
        self.section_by_group = dict(SECTION_BY_GROUP)
        self.material_by_group = dict(MATERIAL_BY_GROUP)
        self.pick_mode, self.locked = "node", False
        self.sel_nodes, self.sel_members = set(), set()
        self.test_result = None
        self.source = None
        if path:
            self.load_excel(path)
        else:
            self.set_system(system)

    # -- model ------------------------------------------------------------------------------------
    def _build(self, model):
        self.model = model
        self.cases, self.dia = define_rev3_loads(model)
        self.combos = generate_combinations(self.cases)
        self.items = {VIEW_GROUPS[0]: [("case", c) for c in self.cases],
                      VIEW_GROUPS[1]: [("combo", c) for c in self.combos if c.method == "LRFD"],
                      VIEW_GROUPS[2]: [("combo", c) for c in self.combos if c.method == "ASD"]}
        self.group, self.index = VIEW_GROUPS[0], 0
        self.test_result = None
        self.sel_nodes, self.sel_members = set(), set()
        self.refresh_validation()

    def refresh_validation(self):
        """Re-check every load case against its definition and recompute the combination resultants."""
        self._validation = {c.id: validate_case(self.model, c) for c in self.cases}
        self._combo_F = {c.id: assemble_combination(self.model, self.cases, c).resultant()[0] for c in self.combos}

    def set_system(self, system, side_m=None, section_by_group=None, material_by_group=None):
        """Rebuild the built-in cube (unit system, size, sections and material can all be chosen)."""
        if side_m is not None:
            if not 0.5 <= float(side_m) <= 100.0:
                raise ValueError(f"Cube size {side_m} m is outside 0.5 - 100 m.")
            self.side_m = float(side_m)
        if section_by_group:
            self.section_by_group.update(section_by_group)
        if material_by_group:
            self.material_by_group.update(material_by_group)
        units = Units(system)
        model = build_cube_model(units, MaterialLibrary(units.system), SectionLibrary(), self.side_m,
                                 self.section_by_group, self.material_by_group)
        self.source = None
        self._build(model)

    def apply_assignment(self, side_m, section_by_group, material_by_group):
        """Cube size, member sizes and material of the built-in cube (same unit system)."""
        old = (self.side_m, dict(self.section_by_group), dict(self.material_by_group))
        try:
            self.set_system(self.system, side_m, section_by_group, material_by_group)
        except Exception:
            self.side_m, self.section_by_group, self.material_by_group = old
            raise

    def load_excel(self, path):
        """Read a model from an Excel file (unit system comes from its Units tab)."""
        model = read_excel(path)
        self.source = Path(path)
        self._build(model)

    def reload(self):
        if self.source:
            self.load_excel(self.source)
        else:
            self.set_system(self.model.units.system)

    def reload_libraries(self):
        """Clear the library caches and read the four library files again."""
        for fn in (_read_library, _read_database, _read_units_file):
            fn.cache_clear()
        self.reload()

    @property
    def system(self):
        return self.model.units.system

    def library_info(self):
        m = self.model
        return {"system": m.units.system, "materials_file": m.materials.path.name, "sections_file": m.sections.path.name,
                "units_file": m.units.path.name, "n_materials": len(m.materials.materials),
                "n_sections": len(m.sections.sections)}

    def library_text(self):
        i = self.library_info()
        return f"{i['n_materials']} materials · {i['n_sections']} sections · {i['system']}"

    def available_sections(self, shape_type="W"):
        return sorted(self.model.sections.labels(shape_type))

    def available_materials(self):
        return self.model.materials.labels("Hot Rolled")

    def groups(self):
        return list(dict.fromkeys(m.group for m in self.model.members))

    # -- project information ------------------------------------------------------------------------------
    def set_project(self, **fields):
        for k, v in fields.items():
            if k not in self.project:
                raise KeyError(f"Unknown project field '{k}'. Use one of {PROJECT_FIELDS}.")
            self.project[k] = str(v)

    # -- view selection (load view) ----------------------------------------------------------------------------
    @property
    def view(self):
        return self.items[self.group][self.index]

    def select_group(self, group, index=0):
        if group not in self.items:
            raise KeyError(f"Unknown group '{group}'. Use one of {list(self.items)}.")
        self.group = group
        self.index = index % len(self.items[group])

    def select_index(self, index):
        self.index = index % len(self.items[self.group])

    def step(self, d):
        """Next / previous view, moving on to the next group at the end of a list."""
        n = len(self.items[self.group])
        if 0 <= self.index + d < n:
            self.index += d
        else:
            g = (VIEW_GROUPS.index(self.group) + (1 if d > 0 else -1)) % len(VIEW_GROUPS)
            self.group = VIEW_GROUPS[g]
            self.index = 0 if d > 0 else len(self.items[self.group]) - 1

    def set_option(self, key, value):
        if key not in VIEW_DEFAULTS:
            raise KeyError(f"Unknown view option '{key}'. Use one of {list(VIEW_DEFAULTS)}.")
        self.opts[key] = bool(value)

    def set_model_option(self, key, value):
        if key not in MODEL_VIEW_DEFAULTS:
            raise KeyError(f"Unknown model view option '{key}'. Use one of {list(MODEL_VIEW_DEFAULTS)}.")
        self.model_opts[key] = bool(value)

    def view_title(self):
        return view_titles(self.view)[0]

    def view_names(self, group=None):
        """Names shown in the list for a group, e.g. 'LC1   DEAD / SELF WEIGHT', ' 1   1.4D'."""
        out = []
        for kind, obj in self.items[group or self.group]:
            out.append(f"LC{obj.id}   {obj.name}" if kind == "case" else f"{obj.id:>2}   {obj.name}")
        return out

    def info_lines(self):
        return view_info_lines(self.model, self.cases, self.view)

    def draw(self, ax):
        """Draw the selected load case / combination (load view)."""
        return draw_view(ax, self.model, self.cases, self.dia, self.view, self.opts)

    def draw_model(self, ax):
        """Draw the structural model with the current selection highlighted (3D view)."""
        return draw_model_view(ax, self.model, self.model_opts, self.sel_nodes, self.sel_members)

    def save_png(self, path):
        render_view_png(self.model, self.cases, self.dia, self.view, path, self.opts)
        return Path(path)

    # -- selection ----------------------------------------------------------------------------------------------------
    def selection_counts(self):
        return len(self.sel_members), len(self.sel_nodes)

    def select_all(self):
        if not self.locked:
            self.sel_nodes, self.sel_members = set(self.model.nodes), {m.name for m in self.model.members}

    def select_none(self):
        if not self.locked:
            self.sel_nodes, self.sel_members = set(), set()

    def select_invert(self):
        if not self.locked:
            self.sel_nodes = set(self.model.nodes) - self.sel_nodes
            self.sel_members = {m.name for m in self.model.members} - self.sel_members

    def select_supports(self):
        if not self.locked:
            self.sel_nodes = {n.id for n in self.model.nodes.values() if n.support != "Free"}
            self.sel_members = set()

    def select_by_group(self, group):
        if group not in self.groups():
            raise KeyError(f"Unknown group '{group}'. Use one of {self.groups()}.")
        if not self.locked:
            self.sel_members = {m.name for m in self.model.members if m.group == group}
            self.sel_nodes = set()

    def select_by_section(self, label):
        names = {m.name for m in self.model.members if m.section.upper() == str(label).upper()}
        if not names:
            raise KeyError(f"No member uses section '{label}'.")
        if not self.locked:
            self.sel_members, self.sel_nodes = names, set()

    def set_pick_mode(self, mode):
        if mode not in ("node", "member"):
            raise ValueError("Pick mode must be 'node' or 'member'.")
        self.pick_mode = mode

    def toggle_pick(self, item):
        """Add / remove a clicked node id or member name (ignored while the selection is locked)."""
        if self.locked or item is None:
            return False
        target = self.sel_nodes if isinstance(item, int) else self.sel_members
        target.symmetric_difference_update({item})
        return True

    def selection_lines(self):
        m, u = self.model, self.model.units
        L = u.short("length")
        lines = []
        for nid in sorted(self.sel_nodes):
            n = m.nodes[nid]
            lines.append(f"N{nid}  ({n.x:.3f}, {n.y:.3f}, {n.z:.3f}) {L}  support {n.support}  DOF {n.dofs[0]}-{n.dofs[-1]}")
        for name in sorted(self.sel_members, key=lambda s: int(s[1:]) if s[1:].isdigit() else 0):
            x = member_by_name(m, name)
            rel = ",".join(sorted({*x.release_i, *x.release_j})) or "-"
            lines.append(f"{x.name}  N{x.i}-N{x.j}  {x.group}  {x.section}  {x.material}  L={m.length(x):.3f} {L}  "
                         f"beta {x.beta:g}  releases {rel}")
        return lines or ["Nothing selected. Click a node or member in the 3D view, or use the Select tools."]

    # -- tests and report -------------------------------------------------------------------------------------------------
    def run_tests(self):
        self.test_result = run_tests(0)
        return self.test_result

    def test_status(self):
        r = self.test_result
        if r is None:
            return "not run"
        return f"{r.testsRun - len(r.failures) - len(r.errors)} of {r.testsRun} passed"

    def test_text(self):
        r = self.test_result
        if r is None:
            return "Tests have not been run in this session (Run > Run automated tests, F6)."
        lines = [f"Tests run: {r.testsRun}   failures: {len(r.failures)}   errors: {len(r.errors)}   "
                 f"-> {'PASS' if r.wasSuccessful() else 'FAIL'}"]
        for name, tb in list(r.failures) + list(r.errors):
            lines += ["", f"FAILED: {name}", tb]
        return "\n".join(lines)

    def report_text(self):
        return build_report(self.model, self.cases, self.dia, self.combos, self.test_result, project=self.project)

    # -- numbers for the dashboard -------------------------------------------------------------------------------------------
    def max_force_error(self):
        return max(v["force_error"] for v in self._validation.values())

    def badge(self):
        """(text, tone) of the status badge: load verification and tests."""
        if self.max_force_error() >= 1e-9:
            return "CHECK LOADS", "bad"
        r = self.test_result
        if r is not None and not r.wasSuccessful():
            return "TESTS FAILED", "bad"
        return ("LOADS VERIFIED", "good")

    def warnings(self):
        """Messages for the warning log: (level, text) with level info / warning / error."""
        w = [("info", "No stiffness solution in this revision: Solve and the Results items are disabled."),
             ("warning", NSCP_NOTE),
             ("warning", "The roof live load is treated as L (handout); the printed NSCP uses Lr with other factors."),
             ("info", f"{self.dia.name}: constraint equations are generated and tested, not enforced (no solver).")]
        partial = sum(1 for c in self.cases for r in temperature_rows(self.model, c) if r["state"] == "partially restrained")
        if partial:
            w.append(("warning", f"{partial} member(s) are partially restrained: their thermal force is indeterminate "
                                 f"until the stiffness solution exists."))
        if self.model.units.system == "Imperial":
            w.append(("info", "Loads are defined in kN, kN/m and °C; the geometry is in feet and inches."))
        if self.max_force_error() >= 1e-9:
            w.append(("error", f"Load application error {self.max_force_error():.2e} kN exceeds 1e-9 kN."))
        if self.test_result is not None and not self.test_result.wasSuccessful():
            w.append(("error", f"Automated tests: {self.test_status()}."))
        return w

    def warning_text(self):
        return "\n".join(f"[{lvl.upper():<7}] {txt}" for lvl, txt in self.warnings())

    def kpis(self):
        """Cards: (title, value, detail, tone) with tone in good / warn / bad / info."""
        m, u = self.model, self.model.units
        tot, chk, diff = self_weight_check(m)
        secs = ", ".join(dict.fromkeys(x.section for x in m.members))
        mats = ", ".join(dict.fromkeys(x.material for x in m.members))
        n_res = len(m.restrained_dofs())
        err = self.max_force_error()
        r = self.test_result
        t_tone = "info" if r is None else ("good" if r.wasSuccessful() else "bad")
        return [
            ("Unit system", u.system, f"solver internal: {u.internal_set}", "info"),
            ("Model", f"{len(m.nodes)} nodes, {len(m.members)} members", f"cube edge {m.edge:.4g} {u.short('length')}", "info"),
            ("Degrees of freedom", f"{m.n_dof} total", f"{n_res} restrained, {m.n_dof - n_res} active", "info"),
            ("Sections / material", secs, mats, "info"),
            ("Self weight", f"{tot:.3f} kN", f"section-mass check {chk:.3f} kN ({diff:+.2f} %)",
             "good" if abs(diff) < 0.5 else "warn"),
            ("Load cases", f"{len(self.cases)} cases", f"{len(self.combos)} combinations "
             f"({sum(c.method == 'LRFD' for c in self.combos)} LRFD, {sum(c.method == 'ASD' for c in self.combos)} ASD)", "info"),
            ("Load application error", f"{err:.1e} kN", "applied load vs definition (all cases)",
             "good" if err < 1e-9 else "bad"),
            ("Automated tests", self.test_status(), "Run > Run automated tests (F6)", t_tone),
        ]

    CASE_HEADERS = ["LC", "Name", "Category", "Fx (kN)", "Fy (kN)", "Fz (kN)", "Force error", "Moment error",
                    "Members", "Nodes"]

    def case_rows(self):
        rows = []
        for c in self.cases:
            v = self._validation[c.id]
            F = v["computed_F"]
            rows.append([c.id, c.name, c.category, f"{F[0]:+.3f}", f"{F[1]:+.3f}", f"{F[2]:+.3f}",
                         f"{v['force_error']:.1e}", f"{v['moment_error']:.1e}", len(v["loaded_members"]),
                         len(v["loaded_nodes"])])
        return rows

    def node_rows(self):
        return [[n.id, f"{n.x:.3f}", f"{n.y:.3f}", f"{n.z:.3f}", n.support, f"{n.dofs[0]}-{n.dofs[-1]}"]
                for n in self.model.nodes.values()]

    def node_headers(self):
        L = self.model.units.short("length")
        return ["Node", f"X ({L})", f"Y ({L})", f"Z ({L})", "Support", "DOF"]

    MEMBER_HEADERS = ["Member", "i", "j", "Group", "Section", "Material", "Beta", "Releases", "Length"]

    def member_rows(self):
        L = self.model.units.short("length")
        return [[m.name, m.i, m.j, m.group, m.section, m.material, f"{m.beta:g}",
                 ",".join(sorted({*m.release_i, *m.release_j})) or "-", f"{self.model.length(m):.3f} {L}"]
                for m in self.model.members]

    COMBO_HEADERS = ["No", "Method", "Name", "Status", "Factors"]

    def combo_rows(self):
        return [[c.id, c.method, c.name, c.status,
                 "  ".join(f"LC{i} x{f:g}" for i, f in sorted(c.factors.items()))] for c in self.combos]

    def combo_forces(self):
        """Resultant force (Fx, Fy, Fz) per combination id, kN."""
        return dict(self._combo_F)

    ITEM_HEADERS = ["Case", "Type", "Target", "Direction", "Magnitude", "Unit", "Detail"]

    def load_item_rows(self):
        """Load items of the selected case (or of every case in the selected combination)."""
        kind, obj = self.view
        cases = [obj] if kind == "case" else [c for c in self.cases if c.id in obj.factors]
        rows = []
        for c in cases:
            fac = 1.0 if kind == "case" else obj.factors[c.id]
            tag = f"LC{c.id}" + ("" if kind == "case" else f" x{fac:g}")
            if c.has_self_weight:
                rows.append([tag, "Self weight", "all members", direction_text(c.self_weight_direction,
                             np.sign(c.self_weight_factor)), f"{abs(c.self_weight_factor) * fac:g}", "x gamma*A", "per member"])
            for ld in c.loads:
                if isinstance(ld, MemberDistributedLoad):
                    rows.append([tag, "Distributed", ld.member_id, direction_text(ld.direction, ld.direction_factor),
                                 f"{ld.magnitude * fac:.4g}", ld.unit, "uniform"])
                elif isinstance(ld, MemberPointLoad):
                    rows.append([tag, "Point", ld.member_id, direction_text(ld.direction, ld.direction_factor),
                                 f"{ld.magnitude * fac:.4g}", ld.unit, f"at {ld.location:g} L"])
                elif isinstance(ld, NodalLoad):
                    f = ld.vector6[:3] * fac
                    if np.linalg.norm(f) > 0:
                        rows.append([tag, "Nodal", f"N{ld.node_id}", _dir_text(f / np.linalg.norm(f)),
                                     f"{np.linalg.norm(f):.4g}", "kN", "-"])
                elif isinstance(ld, TemperatureLoad):
                    rows.append([tag, "Temperature", f"{len(ld.member_ids)} members", "axial",
                                 f"{ld.temperature_change * fac:+g}", ld.unit, f"reference {ld.reference_temperature:g} °C"])
        return rows

    TEMP_HEADERS = ["Member", "Group", "dT (°C)", "Strain", "Free expansion (mm)", "EA (kN)", "EA·alpha·dT (kN)",
                    "Restraint", "Axial force (kN)"]

    def temperature_table(self):
        rows = []
        for c in self.cases:
            for r in temperature_rows(self.model, c):
                rows.append([r["member"], r["group"], f"{r['dT']:+g}", f"{r['eps']:.4e}", f"{r['dL_mm']:.4f}",
                             f"{r['EA']:,.1f}", f"{r['N_full']:.3f}", r["state"],
                             "indeterminate" if r["N_actual"] is None else f"{r['N_actual']:+.3f}"])
        return rows

    # -- spreadsheets of the Explorer tree ---------------------------------------------------------------------------------------
    def spreadsheet(self, key):
        """(title, headers, rows, note) of an Explorer item."""
        m, u = self.model, self.model.units
        L, S = u.short("length"), u.short("stress")
        note = ""
        if key == "Materials":
            h = ["Label", "Category", f"E ({S})", f"G ({S})", "Nu", f"Alpha ({u.short('thermal')})",
                 f"Unit weight ({u.short('unit_weight')})", f"Fy ({S})", f"Fu ({S})"]
            r = [[x.label, x.category, f"{x.E:,.0f}", f"{x.G_used:,.0f}", x.nu, x.alpha, x.gamma, x.fy, x.fu]
                 for x in m.used_materials()]
            note = f"From {m.materials.path.name}; only the materials used by the model."
        elif key == "Section Sets":
            sl, sysn = u.short("section_length"), u.system
            h = ["Label", "Type", f"Weight ({WEIGHT_UNIT[sysn]})", f"A ({u.short('area')})", f"d ({sl})", f"bf ({sl})",
                 f"tw ({sl})", f"tf ({sl})", f"Ix ({u.short('inertia')})", f"Iy ({u.short('inertia')})", f"J ({u.short('inertia')})"]
            r = [[s.label, s.type, *[s.get(sysn, k) for k in ("W", "A", "d", "bf", "tw", "tf", "Ix", "Iy", "J")]]
                 for s in m.used_sections()]
            note = f"From {m.sections.path.name} (AISC Shapes Database v16.0), {sysn} block."
        elif key == "Node Coordinates":
            h, r = self.node_headers(), self.node_rows()
        elif key == "Boundary Conditions":
            h = ["Node", "Support", *DOF_NAMES]
            r = [[n.id, n.support, *["Restrained" if f else "Free" for f in n.restraints]]
                 for n in m.nodes.values() if n.support != "Free"]
        elif key == "Diaphragms":
            d = self.dia
            h = ["Diaphragm", "Master", "Constrained nodes", "Constrained DOF", "Equation"]
            r = [[d.name, f"N{d.master_node}", ",".join(f"N{i}" for i in d.constrained_nodes),
                  ",".join(d.degrees_of_freedom), e.description] for e in d.equations(m)]
            note = "Generated and tested, not enforced (no solver in this revision)."
        elif key == "Members":
            h, r = self.MEMBER_HEADERS, self.member_rows()
        elif key == "Member Properties":
            il = u.internal_label
            h = ["Member", "Section", "Material", f"L ({il('length')})", f"A ({il('area')})", f"Iy ({il('inertia')})",
                 f"Iz ({il('inertia')})", f"J ({il('inertia')})", f"E ({il('stress')})", f"G ({il('stress')})",
                 f"Weight ({il('dist_load')})"]
            r = []
            for x in m.members:
                p = m.properties(x)
                r.append([x.name, x.section, x.material, f"{p['L']:,.2f}", f"{p['A']:,.2f}", f"{p['Iy']:.4g}", f"{p['Iz']:.4g}",
                          f"{p['J']:.4g}", f"{p['E']:.5g}", f"{p['G']:.5g}", f"{p['w']:.5g}"])
            note = f"Solver-internal units: {u.internal_set}. Iy = AISC weak axis, Iz = AISC strong axis."
        elif key == "Basic Load Cases":
            h, r = self.CASE_HEADERS, self.case_rows()
        elif key == "Nodal Loads":
            h = ["LC", "Case", "Node", "FX", "FY", "FZ", "MX", "MY", "MZ"]
            r = [[c.id, c.name, f"N{ld.node_id}", *[f"{v:g}" for v in ld.vector6]]
                 for c in self.cases for ld in c.loads if isinstance(ld, NodalLoad)]
            note = "kN and kN·m, global axes."
        elif key == "Point Loads":
            h = ["LC", "Case", "Member", "Direction", "Magnitude (kN)", "Location (fraction of L)"]
            r = [[c.id, c.name, ld.member_id, direction_text(ld.direction, ld.direction_factor), ld.magnitude, ld.location]
                 for c in self.cases for ld in c.loads if isinstance(ld, MemberPointLoad)]
        elif key == "Distributed Loads":
            h = ["LC", "Case", "Member", "Direction", "Magnitude (kN/m)", "Distribution"]
            r = [[c.id, c.name, ld.member_id, direction_text(ld.direction, ld.direction_factor), ld.magnitude,
                  ld.distribution_type] for c in self.cases for ld in c.loads if isinstance(ld, MemberDistributedLoad)]
            r += [[c.id, c.name, "all members", direction_text(c.self_weight_direction, np.sign(c.self_weight_factor)),
                   "gamma*A", "self weight"] for c in self.cases if c.has_self_weight]
        elif key == "Temperature Loads":
            h = ["LC", "Case", "Members", "dT (°C)", "Reference (°C)", "Formulation"]
            r = [[c.id, c.name, ",".join(ld.member_ids), ld.temperature_change, ld.reference_temperature, ld.formulation]
                 for c in self.cases for ld in c.loads if isinstance(ld, TemperatureLoad)]
        elif key == "Load Combinations":
            h, r = self.COMBO_HEADERS, self.combo_rows()
            note = NSCP_NOTE
        else:
            raise KeyError(f"No spreadsheet for '{key}'.")
        return key, h, r, note

    # -- export ------------------------------------------------------------------------------------------------------------------------
    def export_outputs(self, outdir, all_combinations=False):
        """Excel (model + load tabs), structure PNG, load PNGs and the report. Returns the file list."""
        out = Path(outdir)
        out.mkdir(parents=True, exist_ok=True)
        tag = f"rev{REV}_{self.system.lower()}"
        excel = out / f"structural_model_{tag}.xlsx"
        write_excel(self.model, excel)
        write_load_sheets(excel, self.model, self.cases, self.dia, self.combos)
        files = [excel]
        plot_file = out / f"structural_model_{tag}.png"
        plot_structure(self.model, plot_file, show=False)
        files.append(plot_file)
        for v in [("case", c) for c in self.cases] + [("combo", c) for c in self.combos
                                                       if all_combinations or c.id in (1, 13)]:
            kind, obj = v
            name = f"rev{REV}_load_case_{obj.id}.png" if kind == "case" else f"rev{REV}_combination_{obj.id}.png"
            render_view_png(self.model, self.cases, self.dia, v, out / name, self.opts)
            files.append(out / name)
        report = out / f"{tag}_verification_report.txt"
        files.append(report)
        report.write_text(build_report(self.model, self.cases, self.dia, self.combos, self.test_result, files,
                                       project=self.project), encoding="utf-8")
        return files


def draw_dashboard_charts(fig, ctrl):
    """Two charts on a matplotlib Figure: resultant force components per load case, and the
    vertical resultant of every combination (LRFD / ASD)."""
    fig.clear()
    a1 = fig.add_subplot(1, 2, 1)
    a2 = fig.add_subplot(1, 2, 2)
    ids = [c.id for c in ctrl.cases]
    res = np.array([ctrl._validation[i]["computed_F"] for i in ids])
    x = np.arange(len(ids))
    for k, (lab, col) in enumerate((("Fx", "#dc2626"), ("Fy", "#2563eb"), ("Fz", "#16a34a"))):
        a1.bar(x + (k - 1) * 0.27, res[:, k], 0.27, label=lab, color=col)
    a1.set_xticks(x)
    a1.set_xticklabels([f"LC{i}" for i in ids], fontsize=8)
    a1.axhline(0, color="black", lw=0.6)
    a1.set_title("Resultant force per load case (kN)", fontsize=10, fontweight="bold")
    a1.legend(fontsize=8, ncol=3)
    a1.grid(axis="y", alpha=0.3)

    forces = ctrl.combo_forces()
    cid = [c.id for c in ctrl.combos]
    cols = ["#7c3aed" if c.method == "LRFD" else "#ea580c" for c in ctrl.combos]
    a2.bar(range(len(cid)), [forces[i][1] for i in cid], color=cols)
    a2.set_xticks(range(len(cid)))
    a2.set_xticklabels([str(i) for i in cid], fontsize=8)
    a2.axhline(0, color="black", lw=0.6)
    a2.set_title("Vertical resultant Fy per combination (kN)", fontsize=10, fontweight="bold")
    a2.legend(handles=[Line2D([], [], color="#7c3aed", lw=6, label="LRFD"),
                       Line2D([], [], color="#ea580c", lw=6, label="ASD")], fontsize=8)
    a2.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    return fig


##############################################################################
# 15. DASHBOARD WINDOW  (PyQt6)
##############################################################################

ABOUT_TEXT = (f"Cube Solver Rev {REV} - Dashboard\n\n"
              "Load framework for a 3D steel frame: load cases, combinations, roof diaphragm,\n"
              "temperature loads and verification. No stiffness solution yet (no reactions,\n"
              "member forces or displacements).\n\nBuilt with PyQt6 and Matplotlib.")
SHORTCUTS_TEXT = ("Ctrl+O  Open Excel model        Ctrl+R  Reload model\nCtrl+S  Save current view as PNG   Ctrl+E  Export all outputs\n"
                  "Ctrl+Q  Quit\n\nCtrl+A  Select all     Esc  Select none     Ctrl+I  Invert selection\n"
                  "Home  ISO camera     Ctrl+=  Zoom in     Ctrl+-  Zoom out\n"
                  "Ctrl+G  Grid (3D view)     Ctrl+B  Load band (load view)\n\n"
                  "Alt+Left / Alt+Right  Previous / next load case or combination\n"
                  "F5  Refresh load verification     F6  Run automated tests\n\n"
                  "Mouse in a 3D view: left-drag rotates, right-drag zooms, a short left click\n"
                  "selects the nearest node or member (see Select > Pick mode).")
CARD_COLORS = {"good": ("#dcfce7", "#15803d"), "warn": ("#fef3c7", "#b45309"),
               "bad": ("#fee2e2", "#b91c1c"), "info": ("#eef2ff", "#1e3a8a")}
BADGE_STYLE = {"good": "background:#16a34a; color:white;", "bad": "background:#dc2626; color:white;",
               "warn": "background:#d97706; color:white;", "info": "background:#2563eb; color:white;"}
RIBBON_PAGES = [
    ("Home", [("Model", ["open", "reload", "export", "save_png"]), ("Units", ["units_Metric", "units_Imperial"]),
              ("Show", ["lay_members", "lay_nodes", "lay_supports", "lay_local_axes"]),
              ("Solve", ["verify", "tests", "solve", "stop"])]),
    ("Select", [("Selection", ["sel_all", "sel_none", "sel_inv", "sel_sup"]),
                ("Pick mode", ["pick_node", "pick_member", "sel_lock"]), ("Find", ["sel_group", "sel_section"])]),
    ("View", [("Camera", ["cam_iso", "cam_xy", "cam_xz", "cam_yz", "cam_extents"]),
              ("Look from", ["cam_+X", "cam_-X", "cam_+Y", "cam_-Y", "cam_+Z", "cam_-Z"]),
              ("Zoom / rotate", ["zoom_in", "zoom_out", "rot_left", "rot_right", "rot_up", "rot_down"]),
              ("Layers", ["lay_grid", "lay_member_labels", "lay_node_labels", "lay_global_axes"])]),
    ("Loads", [("Load view", ["prev", "next"]), ("Show", ["lv_band", "lv_diaphragm", "lv_grid"]),
               ("Check", ["verify", "warnings"])]),
]


def run_dashboard(system=DEFAULT_SYSTEM, path=None):
    """Open the PyQt6 dashboard. Raises SystemExit with install help if PyQt6 is missing."""
    try:
        from PyQt6.QtCore import QSize, Qt
        from PyQt6.QtGui import QAction, QActionGroup, QCursor, QFontDatabase, QKeySequence
        from PyQt6.QtWidgets import (QAbstractItemView, QApplication, QComboBox, QDockWidget, QDoubleSpinBox,
                                     QFileDialog, QFormLayout, QFrame, QGridLayout, QGroupBox, QHBoxLayout,
                                     QInputDialog, QLabel, QLineEdit, QMainWindow, QMessageBox, QPlainTextEdit,
                                     QPushButton, QScrollArea, QSplitter, QStatusBar, QStyle, QTabWidget,
                                     QTableWidget, QTableWidgetItem, QToolBar, QToolButton, QTreeWidget,
                                     QTreeWidgetItem, QVBoxLayout, QWidget, QListWidget)
        from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
        from matplotlib.figure import Figure
    except ImportError as exc:
        raise SystemExit(f"The dashboard needs PyQt6 ({exc}).\nInstall it with:  pip install PyQt6\n"
                         f"or run the classic matplotlib viewer with:  python {Path(sys.argv[0]).name} --classic")
    plt.switch_backend("Agg")        # pyplot figures (PNG export, tests) must never open windows

    def is_number(text):
        try:
            float(str(text).replace(",", ""))
            return True
        except ValueError:
            return False

    def fill_table(table, headers, rows):
        table.clear()
        table.setColumnCount(len(headers))
        table.setRowCount(len(rows))
        table.setHorizontalHeaderLabels([str(h) for h in headers])
        for r, row in enumerate(rows):
            for c, val in enumerate(row):
                item = QTableWidgetItem(str(val))
                if is_number(val):
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                table.setItem(r, c, item)
        table.resizeColumnsToContents()

    def make_table():
        t = QTableWidget()
        t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        t.setAlternatingRowColors(True)
        t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        t.verticalHeader().setVisible(False)
        return t

    class DashboardWindow(QMainWindow):
        def __init__(self, ctrl):
            super().__init__()
            self.ctrl = ctrl
            self.A = {}                      # every QAction, by key: menus, ribbon and buttons share them
            self._syncing = False
            self._press = None
            self.setWindowTitle(f"Cube Solver Rev {REV}")
            self.resize(1700, 960)
            self.mono = QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont)
            self._make_actions()
            self._make_docks()
            self._make_menus()
            self._make_ribbon()
            self._make_tabs()
            self.setStatusBar(QStatusBar(self))
            self.lbl_sel, self.lbl_lib, self.lbl_tests = QLabel(), QLabel(), QLabel()
            for w in (self.lbl_sel, self.lbl_lib, self.lbl_tests):
                w.setContentsMargins(10, 0, 10, 0)
                self.statusBar().addPermanentWidget(w)
            self.badge = QLabel()
            self.menuBar().setCornerWidget(self.badge, Qt.Corner.TopRightCorner)
            self.refresh_all()
            self.say("Ready. Click a node or member in the 3D view, use the ribbon, or open the Explorer items.", 10000)

        # ------------------------------------------------------------------------------------------
        # actions: defined once, reused by the menus, the ribbon, the buttons and the shortcuts
        # ------------------------------------------------------------------------------------------
        def _std_icon(self, name):
            try:
                return self.style().standardIcon(getattr(QStyle.StandardPixmap, name))
            except Exception:
                return None

        def _add(self, key, text, slot, shortcut=None, tip="", icon=None, checkable=False, checked=False, enabled=True):
            act = QAction(text, self)
            ic = self._std_icon(icon) if icon else None
            if ic is not None:
                act.setIcon(ic)
            if shortcut:
                act.setShortcut(QKeySequence(shortcut))
            act.setStatusTip(tip or text.replace("&", ""))
            act.setToolTip(tip or text.replace("&", ""))
            act.setCheckable(checkable)
            if checkable:
                act.setChecked(checked)
                act.toggled.connect(slot)
            else:
                act.triggered.connect(slot)
            act.setEnabled(enabled)
            self.A[key] = act
            return act

        def _make_actions(self):
            c, add = self.ctrl, self._add
            add("open", "Open model...", self.on_open, "Ctrl+O", "Read a model from an Excel workbook", "SP_DialogOpenButton")
            add("reload", "Reload", self.on_reload, "Ctrl+R", "Rebuild the model from its source", "SP_BrowserReload")
            add("save_png", "Save view...", self.on_save_png, "Ctrl+S", "Save the current 3D view as a PNG image", "SP_DialogSaveButton")
            add("export", "Export...", self.on_export, "Ctrl+E", "Excel file, report and images into a folder", "SP_DirOpenIcon")
            add("quit", "Quit", lambda *_: self.close(), "Ctrl+Q", "Close the dashboard")
            self.unit_group = QActionGroup(self)
            self.unit_group.setExclusive(True)
            for s in SYSTEMS:
                a = add(f"units_{s}", s, lambda *_, s=s: self.on_units(s), None, f"Use {s} units (rebuilds the built-in cube)",
                        checkable=False)
                a.setCheckable(True)
                self.unit_group.addAction(a)
            add("verify", "Validate", self.on_verify, "F5", "Re-check every load case against its definition", "SP_DialogApplyButton")
            add("tests", "Run tests", self.on_tests, "F6", "Run the automated test suite (takes a few seconds)", "SP_MediaPlay")
            add("solve", "Solve", self.on_solve, None, "Stiffness solution: not available in this revision", "SP_ComputerIcon", enabled=False)
            add("stop", "Stop", lambda *_: None, None, "Nothing is running", "SP_BrowserStop", enabled=False)
            add("sel_all", "All", lambda *_: self.on_select("select_all"), "Ctrl+A", "Select every node and member")
            add("sel_none", "None", lambda *_: self.on_select("select_none"), "Escape", "Clear the selection")
            add("sel_inv", "Invert", lambda *_: self.on_select("select_invert"), "Ctrl+I", "Invert the selection")
            add("sel_sup", "Supports", lambda *_: self.on_select("select_supports"), None, "Select the supported nodes")
            self.pick_group = QActionGroup(self)
            self.pick_group.setExclusive(True)
            for key, text, mode in (("pick_node", "Nodes", "node"), ("pick_member", "Members", "member")):
                a = add(key, text, lambda checked, m=mode: checked and self.on_pick_mode(m), None,
                        f"A click in the 3D view selects the nearest {mode}", checkable=True, checked=(mode == c.pick_mode))
                self.pick_group.addAction(a)
            add("sel_lock", "Lock", self.on_lock, None, "Lock the selection (clicks and Select tools are ignored)", "SP_DialogYesButton",
                checkable=True, checked=c.locked)
            add("sel_group", "By group...", self.on_select_group, None, "Select all members of a group (Column, Roof Beam ...)")
            add("sel_section", "By section...", self.on_select_section, None, "Select all members with a given section")
            for name, text in (("ISO", "ISO"), ("XY", "XY"), ("XZ", "XZ (plan)"), ("YZ", "YZ")):
                add(f"cam_{name.lower()}", text, lambda *_, n=name: self.on_camera(n), "Home" if name == "ISO" else None,
                    f"{text} view")
            for name in ("+X", "-X", "+Y", "-Y", "+Z", "-Z"):
                add(f"cam_{name}", name, lambda *_, n=name: self.on_camera(n), None, f"Look from the {name} side")
            add("cam_extents", "Extents", self.on_extents, None, "Show the whole model")
            add("zoom_in", "Zoom +", lambda *_: self.on_zoom(0.8), "Ctrl+=", "Zoom in")
            add("zoom_out", "Zoom -", lambda *_: self.on_zoom(1.25), "Ctrl+-", "Zoom out")
            for key, text, de, da in (("rot_left", "Rotate <", 0, -1), ("rot_right", "Rotate >", 0, 1),
                                      ("rot_up", "Rotate ^", 1, 0), ("rot_down", "Rotate v", -1, 0)):
                add(key, text, lambda *_, de=de, da=da: self.on_rotate(de, da), None, "Rotate the camera by the step angle")
            for key, label in MODEL_VIEW_LABELS:
                add(f"lay_{key}", label, lambda checked, k=key: self.on_model_option(k, checked),
                    "Ctrl+G" if key == "grid" else None, f"3D view layer: {label}", checkable=True, checked=c.model_opts[key])
            for key, label in LOAD_VIEW_LABELS:
                add(f"lv_{key}", label, lambda checked, k=key: self.on_load_option(k, checked),
                    "Ctrl+B" if key == "band" else None, f"Load view layer: {label}", checkable=True, checked=c.opts[key])
            add("prev", "< Previous", lambda *_: self.on_step(-1), "Alt+Left", "Previous load case / combination", "SP_ArrowLeft")
            add("next", "Next >", lambda *_: self.on_step(+1), "Alt+Right", "Next load case / combination", "SP_ArrowRight")
            add("about", "About", self.on_about, None, "About this dashboard")
            add("shortcuts", "Keyboard shortcuts", self.on_shortcuts, None, "List of shortcuts")

        # ------------------------------------------------------------------------------------------
        # docks: Properties (left), Explorer (right), Warning log (bottom)
        # ------------------------------------------------------------------------------------------
        def _make_docks(self):
            # ---- Properties ----------------------------------------------------------------------
            dock = QDockWidget("Properties", self)
            body = QWidget()
            lay = QVBoxLayout(body)
            g = QGroupBox("Project information")
            f = QFormLayout(g)
            self.ed_project = {}
            for name in PROJECT_FIELDS:
                ed = QLineEdit()
                ed.editingFinished.connect(self.on_project_edit)
                f.addRow(name, ed)
                self.ed_project[name] = ed
            lay.addWidget(g)

            g = QGroupBox("Model input / libraries")
            f = QFormLayout(g)
            self.lbl_source = QLabel()
            self.ed_workbook = QLineEdit()
            self.ed_workbook.setReadOnly(True)
            btn = QPushButton("...")
            btn.setMaximumWidth(34)
            btn.clicked.connect(self.on_open)
            row = QHBoxLayout()
            row.addWidget(self.ed_workbook)
            row.addWidget(btn)
            self.cmb_units = QComboBox()
            self.cmb_units.addItems(list(SYSTEMS))
            self.cmb_units.currentTextChanged.connect(self.on_units)
            self.lbl_mat, self.lbl_sec, self.lbl_uf, self.lbl_libinfo = QLabel(), QLabel(), QLabel(), QLabel()
            self.lbl_libinfo.setStyleSheet("color: #1d4ed8;")
            btn2 = QPushButton("Reload libraries")
            btn2.clicked.connect(self.on_reload_libs)
            f.addRow("Source", self.lbl_source)
            f.addRow("Workbook", row)
            f.addRow("Unit system", self.cmb_units)
            f.addRow("Materials", self.lbl_mat)
            f.addRow("Sections", self.lbl_sec)
            f.addRow("Units", self.lbl_uf)
            f.addRow(btn2, self.lbl_libinfo)
            lay.addWidget(g)

            self.grp_assign = QGroupBox("Cube size and member sizes")
            f = QFormLayout(self.grp_assign)
            self.spin_side = QDoubleSpinBox()
            self.spin_side.setRange(0.5, 100.0)
            self.spin_side.setDecimals(2)
            self.spin_side.setSingleStep(0.5)
            self.spin_side.setSuffix(" m")
            f.addRow("Cube size", self.spin_side)
            self.cmb_sections = {}
            for grp in GROUPS:
                cb = QComboBox()
                cb.setEditable(True)
                f.addRow(grp, cb)
                self.cmb_sections[grp] = cb
            self.cmb_material = QComboBox()
            f.addRow("Material", self.cmb_material)
            btn3 = QPushButton("Apply")
            btn3.clicked.connect(self.on_assign)
            f.addRow(btn3)
            lay.addWidget(self.grp_assign)

            g = QGroupBox("Selection")
            v = QVBoxLayout(g)
            self.txt_selection = QPlainTextEdit()
            self.txt_selection.setReadOnly(True)
            self.txt_selection.setFont(self.mono)
            self.txt_selection.setMinimumHeight(110)
            v.addWidget(self.txt_selection)
            lay.addWidget(g)
            lay.addStretch(1)
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setWidget(body)
            dock.setWidget(scroll)
            dock.setMinimumWidth(360)
            self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, dock)
            self.dock_props = dock

            # ---- Explorer ---------------------------------------------------------------------------
            dock = QDockWidget("Explorer", self)
            self.tree = QTreeWidget()
            self.tree.setHeaderHidden(True)
            top = QTreeWidgetItem(self.tree, ["Data Entry"])
            for name in DATA_ENTRY_ITEMS:
                QTreeWidgetItem(top, [name])
            res = QTreeWidgetItem(self.tree, ["Results (need the stiffness solution)"])
            for name in RESULT_ITEMS:
                it = QTreeWidgetItem(res, [name])
                it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEnabled)
                it.setToolTip(0, "Available after the stiffness solution is implemented")
            self.tree.expandAll()
            self.tree.itemDoubleClicked.connect(self.on_explorer)
            dock.setWidget(self.tree)
            self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, dock)
            self.dock_explorer = dock

            # ---- Warning log ---------------------------------------------------------------------------
            dock = QDockWidget("Warning log", self)
            self.txt_warn = QPlainTextEdit()
            self.txt_warn.setReadOnly(True)
            self.txt_warn.setFont(self.mono)
            dock.setWidget(self.txt_warn)
            self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, dock)
            self.dock_warn = dock
            for key, d, text in (("dock_props", self.dock_props, "Properties panel"),
                                 ("dock_explorer", self.dock_explorer, "Explorer panel"),
                                 ("warnings", self.dock_warn, "Warning log")):
                a = d.toggleViewAction()
                a.setText(text)
                self.A[key] = a

        # ------------------------------------------------------------------------------------------
        def _make_menus(self):
            mb = self.menuBar()
            layers = [f"lay_{k}" for k, _ in MODEL_VIEW_LABELS]
            load_layers = [f"lv_{k}" for k, _ in LOAD_VIEW_LABELS]
            menus = [("&File", ["open", "reload", None, "save_png", "export", None, "quit"]),
                     ("&Select", ["sel_all", "sel_none", "sel_inv", "sel_sup", None, "pick_node", "pick_member", "sel_lock",
                                  None, "sel_group", "sel_section"]),
                     ("&View", ["cam_iso", "cam_xy", "cam_xz", "cam_yz", "cam_extents", None, "zoom_in", "zoom_out", None]
                      + layers + [None] + load_layers + [None, "dock_props", "dock_explorer", "warnings"]),
                     ("&Units", ["units_Metric", "units_Imperial"]),
                     ("&Loads", ["prev", "next", None, "warnings"]),
                     ("&Run", ["verify", "tests", None, "solve", "stop"]),
                     ("&Help", ["shortcuts", "about"])]
            for title, keys in menus:
                m = mb.addMenu(title)
                for key in keys:
                    m.addSeparator() if key is None else m.addAction(self.A[key])

        def _make_ribbon(self):
            ribbon = QTabWidget()
            ribbon.setDocumentMode(True)
            ribbon.setFixedHeight(132)
            for title, groups in RIBBON_PAGES:
                page = QWidget()
                h = QHBoxLayout(page)
                h.setContentsMargins(4, 2, 4, 2)
                for gtitle, keys in groups:
                    frame = QFrame()
                    frame.setFrameShape(QFrame.Shape.StyledPanel)
                    v = QVBoxLayout(frame)
                    v.setContentsMargins(4, 2, 4, 2)
                    row = QHBoxLayout()
                    for key in keys:
                        b = QToolButton()
                        b.setDefaultAction(self.A[key])
                        b.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
                        b.setIconSize(QSize(22, 22))
                        b.setAutoRaise(True)
                        row.addWidget(b)
                    v.addLayout(row)
                    cap = QLabel(gtitle)
                    cap.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    cap.setStyleSheet("color: #475569; font-size: 10px;")
                    v.addWidget(cap)
                    h.addWidget(frame)
                h.addStretch(1)
                ribbon.addTab(page, title)
            tb = QToolBar("Ribbon")
            tb.setMovable(False)
            tb.addWidget(ribbon)
            self.addToolBar(Qt.ToolBarArea.TopToolBarArea, tb)

        def button_row(self, keys):
            row = QHBoxLayout()
            for key in keys:
                b = QToolButton()
                b.setDefaultAction(self.A[key])
                b.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
                row.addWidget(b)
            return row

        # ------------------------------------------------------------------------------------------
        def _make_tabs(self):
            tabs = QTabWidget()
            self.tabs = tabs
            self.setCentralWidget(tabs)

            # ---- Dashboard ------------------------------------------------------------------------
            page = QWidget()
            v = QVBoxLayout(page)
            self.card_grid = QGridLayout()
            v.addLayout(self.card_grid)
            self.fig_dash = Figure(figsize=(10, 3.2))
            self.canvas_dash = FigureCanvasQTAgg(self.fig_dash)
            self.canvas_dash.setMinimumHeight(240)
            v.addWidget(self.canvas_dash, 2)
            self.tbl_cases = make_table()
            v.addWidget(self.tbl_cases, 2)
            tabs.addTab(page, "Dashboard")

            # ---- 3D View (structure) ------------------------------------------------------------------
            self.page_model = QWidget()
            v = QVBoxLayout(self.page_model)
            cam = self.button_row(["cam_+X", "cam_-X", "cam_+Y", "cam_-Y", "cam_+Z", "cam_-Z"])
            self.spin_step = QDoubleSpinBox()
            self.spin_step.setRange(1.0, 90.0)
            self.spin_step.setValue(11.25)
            self.spin_step.setSuffix(" °")
            cam.addWidget(QLabel("Step"))
            cam.addWidget(self.spin_step)
            for key in ("cam_iso", "cam_xy", "cam_xz", "cam_yz", "zoom_in", "zoom_out", "cam_extents"):
                b = QToolButton()
                b.setDefaultAction(self.A[key])
                cam.addWidget(b)
            cam.addStretch(1)
            v.addLayout(cam)
            self.fig_model = Figure(figsize=(8, 7))
            self.canvas_model = FigureCanvasQTAgg(self.fig_model)
            self.ax_model = self.fig_model.add_axes([0.0, 0.0, 1.0, 0.95], projection="3d")
            self.nav = NavigationToolbar2QT(self.canvas_model, self.page_model)
            v.addWidget(self.nav)
            lrow = self.button_row([f"lay_{k}" for k, _ in MODEL_VIEW_LABELS])
            lrow.insertWidget(0, QLabel("Layers"))
            lrow.addStretch(1)
            v.addLayout(lrow)
            srow = self.button_row(["sel_all", "sel_none", "sel_inv", "sel_sup", "pick_node", "pick_member", "sel_lock"])
            srow.insertWidget(0, QLabel("Select"))
            srow.addStretch(1)
            v.addLayout(srow)
            v.addWidget(self.canvas_model, 1)
            self.canvas_model.mpl_connect("button_press_event", self.on_canvas_press)
            self.canvas_model.mpl_connect("button_release_event", self.on_canvas_release)
            tabs.addTab(self.page_model, "3D View")

            # ---- Load View ---------------------------------------------------------------------------------
            self.page_load = QSplitter(Qt.Orientation.Horizontal)
            left = QWidget()
            lv = QVBoxLayout(left)
            self.cmb_group = QComboBox()
            self.cmb_group.addItems(list(VIEW_GROUPS))
            self.cmb_group.currentTextChanged.connect(self.on_group)
            self.lst_views = QListWidget()
            self.lst_views.setFont(self.mono)
            self.lst_views.currentRowChanged.connect(self.on_row)
            lv.addWidget(self.cmb_group)
            lv.addWidget(self.lst_views)
            right = QSplitter(Qt.Orientation.Vertical)
            top = QWidget()
            tv = QVBoxLayout(top)
            trow = self.button_row(["prev", "next"] + [f"lv_{k}" for k, _ in LOAD_VIEW_LABELS])
            trow.addStretch(1)
            tv.addLayout(trow)
            self.fig_load = Figure(figsize=(8, 8))
            self.canvas_load = FigureCanvasQTAgg(self.fig_load)
            self.ax_load = self.fig_load.add_axes([0.0, 0.0, 1.0, 0.95], projection="3d")
            tv.addWidget(self.canvas_load, 1)
            self.txt_info = QPlainTextEdit()
            self.txt_info.setReadOnly(True)
            self.txt_info.setFont(self.mono)
            right.addWidget(top)
            right.addWidget(self.txt_info)
            right.setStretchFactor(0, 5)
            right.setStretchFactor(1, 1)
            self.page_load.addWidget(left)
            self.page_load.addWidget(right)
            self.page_load.setStretchFactor(1, 6)
            tabs.addTab(self.page_load, "Load View")

            # ---- Spreadsheet, load items, report, tests -----------------------------------------------------
            self.page_sheet = QWidget()
            sv = QVBoxLayout(self.page_sheet)
            self.lbl_sheet = QLabel("Open an item of the Explorer (double-click).")
            self.lbl_sheet.setStyleSheet("font-weight: bold; font-size: 14px;")
            self.lbl_sheet_note = QLabel("")
            self.tbl_sheet = make_table()
            sv.addWidget(self.lbl_sheet)
            sv.addWidget(self.lbl_sheet_note)
            sv.addWidget(self.tbl_sheet, 1)
            tabs.addTab(self.page_sheet, "Spreadsheet")
            self.tbl_items = make_table()
            tabs.addTab(self.tbl_items, "Load items")
            self.tbl_temp = make_table()
            tabs.addTab(self.tbl_temp, "Temperature")
            self.txt_report = QPlainTextEdit()
            self.txt_report.setReadOnly(True)
            self.txt_report.setFont(self.mono)
            tabs.addTab(self.txt_report, "Report")
            self.txt_tests = QPlainTextEdit()
            self.txt_tests.setReadOnly(True)
            self.txt_tests.setFont(self.mono)
            tabs.addTab(self.txt_tests, "Tests")

        # ------------------------------------------------------------------------------------------
        # refreshing
        # ------------------------------------------------------------------------------------------
        def reset_axes(self):
            for ax in (self.ax_model, self.ax_load):
                ax._drawn_once = False               # forget camera and zoom of the previous model

        def make_card(self, title, value, detail, tone):
            bg, fg = CARD_COLORS[tone]
            frame = QFrame()
            frame.setStyleSheet(f"QFrame {{ background: {bg}; border-radius: 8px; }}")
            lay = QVBoxLayout(frame)
            t, val, d = QLabel(title), QLabel(value), QLabel(detail)
            t.setStyleSheet("color: #475569; font-size: 11px; background: transparent;")
            val.setStyleSheet(f"color: {fg}; font-size: 18px; font-weight: bold; background: transparent;")
            d.setStyleSheet("color: #64748b; font-size: 11px; background: transparent;")
            d.setWordWrap(True)
            for w in (t, val, d):
                lay.addWidget(w)
            return frame

        def refresh_cards(self):
            while self.card_grid.count():
                item = self.card_grid.takeAt(0)
                if item.widget() is not None:
                    item.widget().deleteLater()
            for i, (title, value, detail, tone) in enumerate(self.ctrl.kpis()):
                self.card_grid.addWidget(self.make_card(title, value, detail, tone), i // 4, i % 4)

        def refresh_properties(self):
            c = self.ctrl
            i = c.library_info()
            self._syncing = True
            for name, ed in self.ed_project.items():
                ed.setText(c.project[name])
            self.lbl_source.setText("Excel workbook" if c.source else "Built-in cube")
            self.ed_workbook.setText(str(c.source) if c.source else "")
            self.cmb_units.setCurrentText(c.system)
            self.A[f"units_{c.system}"].setChecked(True)
            self.lbl_mat.setText(i["materials_file"])
            self.lbl_sec.setText(i["sections_file"])
            self.lbl_uf.setText(i["units_file"])
            self.lbl_libinfo.setText(c.library_text())
            self.grp_assign.setEnabled(c.source is None)
            self.spin_side.setValue(c.side_m)
            secs = c.available_sections()
            for grp, cb in self.cmb_sections.items():
                cb.clear()
                cb.addItems(secs)
                cb.setCurrentText(c.section_by_group.get(grp, ""))
            self.cmb_material.clear()
            self.cmb_material.addItems(c.available_materials())
            self.cmb_material.setCurrentText(next(iter(c.material_by_group.values())))
            self._syncing = False

        def refresh_dashboard(self):
            c = self.ctrl
            self.refresh_cards()
            draw_dashboard_charts(self.fig_dash, c)
            self.canvas_dash.draw_idle()
            fill_table(self.tbl_cases, c.CASE_HEADERS, c.case_rows())
            fill_table(self.tbl_temp, c.TEMP_HEADERS, c.temperature_table())
            self.txt_report.setPlainText(c.report_text())
            self.txt_tests.setPlainText(c.test_text())
            self.txt_warn.setPlainText(c.warning_text())

        def refresh_model_view(self):
            self.ctrl.draw_model(self.ax_model)
            self.canvas_model.draw_idle()

        def fill_list(self):
            self._syncing = True
            self.cmb_group.setCurrentText(self.ctrl.group)
            self.lst_views.clear()
            self.lst_views.addItems(self.ctrl.view_names())
            self.lst_views.setCurrentRow(self.ctrl.index)
            self._syncing = False

        def refresh_load_view(self):
            c = self.ctrl
            c.draw(self.ax_load)
            self.canvas_load.draw_idle()
            self.txt_info.setPlainText("\n".join(c.info_lines()))
            fill_table(self.tbl_items, c.ITEM_HEADERS, c.load_item_rows())

        def refresh_selection(self):
            self.txt_selection.setPlainText("\n".join(self.ctrl.selection_lines()))
            nm, nn = self.ctrl.selection_counts()
            self.lbl_sel.setText(f"Selected: {nm} members, {nn} nodes" + ("  (locked)" if self.ctrl.locked else ""))
            self.refresh_model_view()

        def refresh_status(self):
            c = self.ctrl
            text, tone = c.badge()
            self.badge.setText(f"  {text}  ")
            self.badge.setStyleSheet(BADGE_STYLE[tone] + " font-weight: bold; padding: 3px; border-radius: 4px;")
            self.lbl_lib.setText(c.library_text())
            self.lbl_tests.setText(f"tests: {c.test_status()}")
            src = c.source.name if c.source else "built-in cube"
            self.setWindowTitle(f"Cube Solver Rev {REV} - {c.project.get('Model name') or src} - {src} - {c.system}")

        def refresh_all(self):
            self.refresh_properties()
            self.refresh_dashboard()
            self.fill_list()
            self.refresh_load_view()
            self.refresh_selection()
            self.refresh_status()

        def say(self, text, ms=6000):
            self.statusBar().showMessage(text, ms)

        def error(self, title, exc):
            QMessageBox.critical(self, title, f"{type(exc).__name__}: {exc}")

        def current_axes(self):
            """(axes, canvas) of the visible 3D tab; the 3D View tab is shown if another tab is open."""
            if self.tabs.currentWidget() is self.page_load:
                return self.ax_load, self.canvas_load
            if self.tabs.currentWidget() is not self.page_model:
                self.tabs.setCurrentWidget(self.page_model)
            return self.ax_model, self.canvas_model

        # ------------------------------------------------------------------------------------------
        # slots
        # ------------------------------------------------------------------------------------------
        def on_open(self, *_):
            path, _f = QFileDialog.getOpenFileName(self, "Open Excel model", str(HERE / "output"), "Excel files (*.xlsx)")
            if not path:
                return
            try:
                self.ctrl.load_excel(path)
            except Exception as exc:
                self.error("Cannot open the model", exc)
                return
            self.reset_axes()
            self.refresh_all()
            self.say(f"Model loaded from {path}")

        def on_reload(self, *_):
            try:
                self.ctrl.reload()
            except Exception as exc:
                self.error("Cannot reload the model", exc)
                return
            self.reset_axes()
            self.refresh_all()
            self.say("Model reloaded.")

        def on_reload_libs(self, *_):
            try:
                self.ctrl.reload_libraries()
            except Exception as exc:
                self.error("Cannot read the libraries", exc)
                return
            self.reset_axes()
            self.refresh_all()
            self.say(f"Libraries reloaded: {self.ctrl.library_text()}")

        def on_units(self, system, *_):
            if self._syncing or (system == self.ctrl.system and self.ctrl.source is None):
                return
            try:
                self.ctrl.set_system(system)
            except Exception as exc:
                self.error("Cannot change units", exc)
                return
            self.reset_axes()
            self.refresh_all()
            self.say(f"{system} units: built-in cube rebuilt.")

        def on_assign(self, *_):
            try:
                self.ctrl.apply_assignment(self.spin_side.value(),
                                           {g: cb.currentText().strip() for g, cb in self.cmb_sections.items()},
                                           {g: self.cmb_material.currentText() for g in self.cmb_sections})
            except Exception as exc:
                self.error("Cannot apply the sizes", exc)
                self.refresh_properties()
                return
            self.reset_axes()
            self.refresh_all()
            self.say("Cube size, sections and material applied; loads regenerated.")

        def on_project_edit(self, *_):
            if self._syncing:
                return
            self.ctrl.set_project(**{k: ed.text() for k, ed in self.ed_project.items()})
            self.txt_report.setPlainText(self.ctrl.report_text())
            self.refresh_status()

        def on_group(self, group, *_):
            if self._syncing or not group:
                return
            self.ctrl.select_group(group)
            self.fill_list()
            self.refresh_load_view()

        def on_row(self, row, *_):
            if self._syncing or row < 0:
                return
            self.ctrl.select_index(row)
            self.refresh_load_view()

        def on_step(self, d):
            self.ctrl.step(d)
            self.fill_list()
            self.refresh_load_view()
            if self.tabs.currentWidget() is not self.page_load:
                self.tabs.setCurrentWidget(self.page_load)

        def on_model_option(self, key, checked):
            self.ctrl.set_model_option(key, checked)
            self.refresh_model_view()

        def on_load_option(self, key, checked):
            self.ctrl.set_option(key, checked)
            self.refresh_load_view()

        def redraw_current(self):
            if self.tabs.currentWidget() is self.page_load:
                self.refresh_load_view()
            else:
                self.refresh_model_view()

        def on_camera(self, name):
            ax, canvas = self.current_axes()
            set_camera(ax, name)
            canvas.draw_idle()

        def on_zoom(self, factor):
            ax, canvas = self.current_axes()
            zoom_axes(ax, factor)
            canvas.draw_idle()

        def on_rotate(self, d_elev, d_azim):
            ax, canvas = self.current_axes()
            step = self.spin_step.value()
            rotate_camera(ax, d_elev * step, d_azim * step)
            canvas.draw_idle()

        def on_extents(self, *_):
            ax, canvas = self.current_axes()
            fit_extents(ax, self.ctrl.model)
            canvas.draw_idle()

        def on_select(self, method):
            getattr(self.ctrl, method)()
            self.refresh_selection()

        def on_pick_mode(self, mode):
            self.ctrl.set_pick_mode(mode)
            self.say(f"Pick mode: {mode}s")

        def on_lock(self, checked):
            self.ctrl.locked = bool(checked)
            self.refresh_selection()

        def on_select_group(self, *_):
            groups = self.ctrl.groups()
            text, ok = QInputDialog.getItem(self, "Select by group", "Group:", groups, 0, False)
            if ok and text:
                self.ctrl.select_by_group(text)
                self.refresh_selection()

        def on_select_section(self, *_):
            secs = list(dict.fromkeys(m.section for m in self.ctrl.model.members))
            text, ok = QInputDialog.getItem(self, "Select by section", "Section:", secs, 0, False)
            if ok and text:
                self.ctrl.select_by_section(text)
                self.refresh_selection()

        def on_canvas_press(self, ev):
            self._press = (ev.x, ev.y, ev.button) if ev.inaxes is self.ax_model else None

        def on_canvas_release(self, ev):
            p, self._press = self._press, None
            if not p or ev.button != 1 or str(getattr(self.nav, "mode", "")):
                return
            if abs(ev.x - p[0]) > 4 or abs(ev.y - p[1]) > 4:          # it was a drag (rotation), not a click
                return
            item = pick_item(self.ax_model, self.ctrl.model, ev.x, ev.y, self.ctrl.pick_mode)
            if item is not None and self.ctrl.toggle_pick(item):
                self.refresh_selection()
                self.say(f"Toggled {'N' + str(item) if isinstance(item, int) else item}.")

        def on_explorer(self, item, column=0):
            key = item.text(0)
            if key not in DATA_ENTRY_ITEMS:
                self.say("This item needs the stiffness solution, which is not part of this revision.")
                return
            title, headers, rows, note = self.ctrl.spreadsheet(key)
            self.lbl_sheet.setText(f"{title}   ({len(rows)} rows)")
            self.lbl_sheet_note.setText(note)
            fill_table(self.tbl_sheet, headers, rows)
            self.tabs.setCurrentWidget(self.page_sheet)

        def on_save_png(self, *_):
            on_model = self.tabs.currentWidget() is self.page_model
            name = "structural_model" if on_model else self.ctrl.view_title().replace(" ", "_").replace("/", "-")
            path, _f = QFileDialog.getSaveFileName(self, "Save view as PNG", str(HERE / "output" / (name + ".png")),
                                                   "PNG image (*.png)")
            if not path:
                return
            if on_model:
                self.fig_model.savefig(path, dpi=130)
            else:
                self.ctrl.save_png(path)
            self.say(f"View saved: {path}")

        def on_export(self, *_):
            folder = QFileDialog.getExistingDirectory(self, "Export all outputs to a folder", str(HERE / "output"))
            if not folder:
                return
            QApplication.setOverrideCursor(QCursor(Qt.CursorShape.WaitCursor))
            try:
                files = self.ctrl.export_outputs(folder)
            except Exception as exc:
                self.error("Export failed", exc)
                return
            finally:
                QApplication.restoreOverrideCursor()
            self.say(f"{len(files)} files exported to {folder}")
            QMessageBox.information(self, "Export finished", f"{len(files)} files written to:\n{folder}")

        def on_verify(self, *_):
            self.ctrl.refresh_validation()
            self.refresh_dashboard()
            self.refresh_load_view()
            self.refresh_status()
            self.say(f"Load verification refreshed: largest force error {self.ctrl.max_force_error():.1e} kN.")

        def on_tests(self, *_):
            self.say("Running automated tests ... (the window may pause for a few seconds)", 0)
            QApplication.setOverrideCursor(QCursor(Qt.CursorShape.WaitCursor))
            QApplication.processEvents()
            try:
                self.ctrl.run_tests()
            finally:
                QApplication.restoreOverrideCursor()
            self.refresh_dashboard()
            self.refresh_status()
            self.tabs.setCurrentWidget(self.txt_tests)
            self.say(f"Tests finished: {self.ctrl.test_status()}.")

        def on_solve(self, *_):
            QMessageBox.information(self, "Solve", "The stiffness solution is not part of this revision.")

        def on_about(self, *_):
            QMessageBox.about(self, "About", ABOUT_TEXT)

        def on_shortcuts(self, *_):
            QMessageBox.information(self, "Keyboard shortcuts", SHORTCUTS_TEXT)

    app = QApplication.instance() or QApplication(sys.argv)
    ctrl = DashboardController(system, path)
    win = DashboardWindow(ctrl)
    win.show()
    sys.exit(app.exec())


##############################################################################
# 15. DASHBOARD TESTS  (controller and charts; the Qt window itself needs a display)
##############################################################################

class TestDashboardController(unittest.TestCase):
    def setUp(self):
        self.c = DashboardController("Metric")

    def test_initial_state(self):
        c = self.c
        self.assertEqual((c.system, c.source, c.group, c.index), ("Metric", None, VIEW_GROUPS[0], 0))
        self.assertEqual((len(c.cases), len(c.combos)), (9, 24))
        self.assertEqual(c.view_title(), "Load Case 1 - DEAD / SELF WEIGHT")

    def test_cards(self):
        cards = {t: (v, d, tone) for t, v, d, tone in self.c.kpis()}
        self.assertEqual(len(cards), 8)
        self.assertEqual(cards["Unit system"][0], "Metric")
        self.assertEqual(cards["Model"][0], "8 nodes, 12 members")
        self.assertEqual(cards["Degrees of freedom"][:2], ("48 total", "12 restrained, 36 active"))
        self.assertEqual(cards["Self weight"][0], "29.815 kN")
        self.assertEqual(cards["Self weight"][2], "good")
        self.assertEqual(cards["Sections / material"][:2], ("W12X26, W10X33", "A992"))
        self.assertEqual(cards["Load cases"][0], "9 cases")
        self.assertIn("24 combinations", cards["Load cases"][1])
        self.assertEqual(cards["Load application error"][2], "good")
        self.assertEqual(cards["Automated tests"][0], "not run")

    def test_test_status_text(self):
        r = unittest.TestResult()
        r.testsRun = 5
        self.c.test_result = r
        self.assertEqual(self.c.test_status(), "5 of 5 passed")
        self.assertIn("PASS", self.c.test_text())
        self.assertEqual({t: tone for t, _, _, tone in self.c.kpis()}["Automated tests"], "good")
        r.failures.append(("test_x (T)", "Traceback ..."))
        self.assertEqual(self.c.test_status(), "4 of 5 passed")
        self.assertIn("FAILED: test_x", self.c.test_text())
        self.assertEqual({t: tone for t, _, _, tone in self.c.kpis()}["Automated tests"], "bad")
        self.assertIn("UNVERIFIED", self.c.report_text())

    def test_tables(self):
        c = self.c
        rows = c.case_rows()
        self.assertEqual((len(rows), len(rows[0]), len(c.CASE_HEADERS)), (9, 10, 10))
        self.assertEqual((rows[1][1], rows[1][4]), ("ROOF DEAD", "-120.000"))
        self.assertEqual(len(c.node_rows()), 8)
        self.assertEqual(len(c.node_headers()), len(c.node_rows()[0]))
        mrows = c.member_rows()
        self.assertEqual((len(mrows), len(mrows[0]), len(c.MEMBER_HEADERS)), (12, 9, 9))
        self.assertEqual(mrows[0][7], "MZ")
        self.assertEqual(mrows[8][7], "-")
        crows = c.combo_rows()
        self.assertEqual((len(crows), crows[0][2], crows[12][2]), (24, "1.4D", "D"))
        self.assertEqual(len(c.temperature_table()), 12)
        self.assertEqual(len(c.TEMP_HEADERS), len(c.temperature_table()[0]))

    def test_load_item_rows(self):
        c = self.c
        c.select_index(1)
        rows = c.load_item_rows()
        self.assertEqual([r[1] for r in rows], ["Distributed"] * 4)
        c.select_group(VIEW_GROUPS[1], 0)
        tags = {r[0] for r in c.load_item_rows()}
        self.assertEqual(tags, {"LC1 x1.4", "LC2 x1.4", "LC4 x1.4"})
        self.assertEqual(len(c.ITEM_HEADERS), len(c.load_item_rows()[0]))

    def test_navigation_wraps_through_groups(self):
        c = self.c
        c.step(+1); self.assertEqual((c.group, c.index), (VIEW_GROUPS[0], 1))
        c.select_index(8); c.step(+1); self.assertEqual((c.group, c.index), (VIEW_GROUPS[1], 0))
        c.select_index(11); c.step(+1); self.assertEqual((c.group, c.index), (VIEW_GROUPS[2], 0))
        c.select_index(11); c.step(+1); self.assertEqual((c.group, c.index), (VIEW_GROUPS[0], 0))
        c.step(-1); self.assertEqual((c.group, c.index), (VIEW_GROUPS[2], 11))
        self.assertEqual(view_titles(c.view)[0], "ASD Combination 24 - D + T")
        c.select_group(VIEW_GROUPS[2], 0)
        self.assertEqual(c.view_title(), "ASD Combination 13 - D")

    def test_invalid_selections(self):
        with self.assertRaises(KeyError):
            self.c.select_group("Nope")
        with self.assertRaises(KeyError):
            self.c.set_option("sparkles", True)

    def test_list_names_and_options(self):
        c = self.c
        self.assertEqual(c.view_names()[0], "LC1   DEAD / SELF WEIGHT")
        self.assertEqual(len(c.view_names(VIEW_GROUPS[1])), 12)
        c.set_option("grid", False)
        self.assertFalse(c.opts["grid"])
        self.assertTrue(VIEW_DEFAULTS["grid"])                # the module defaults are not modified

    def test_info_lines(self):
        c = self.c
        self.assertIn("Equilibrium error", "\n".join(c.info_lines()))
        c.select_group(VIEW_GROUPS[1], 2)
        txt = "\n".join(c.info_lines())
        self.assertIn("1.2D + 1.0Wx + 1.0L", txt)
        self.assertIn("UNVERIFIED", txt)
        self.assertIn("resultant force = (+10.000", txt)

    def test_draw_and_png(self):
        import tempfile
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        from matplotlib.figure import Figure
        fig = Figure(figsize=(6, 6))
        FigureCanvasAgg(fig)
        ax = fig.add_axes([0, 0, 1, 0.95], projection="3d")
        info = self.c.draw(ax)
        self.assertEqual(info["title"], "Load Case 1 - DEAD / SELF WEIGHT")
        p = self.c.save_png(Path(tempfile.mkdtemp()) / "v.png")
        self.assertEqual(plt.imread(str(p)).shape[:2], (910, 880))

    def test_charts(self):
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        from matplotlib.figure import Figure
        fig = Figure(figsize=(10, 3.2))
        FigureCanvasAgg(fig)
        draw_dashboard_charts(fig, self.c)
        self.assertEqual(len(fig.axes), 2)
        self.assertEqual(len(fig.axes[0].patches), 27)        # 9 cases x (Fx, Fy, Fz)
        self.assertEqual(len([p for p in fig.axes[1].patches]), 24)
        heights = [p.get_height() for p in fig.axes[1].patches]
        self.assertAlmostEqual(heights[0], -1.4 * (29.815 + 120 + 20), 2)      # combination 1 = 1.4D

    def test_units_switch_and_excel_source(self):
        import tempfile
        c = self.c
        c.set_system("Imperial")
        self.assertEqual(c.system, "Imperial")
        self.assertEqual(c.node_rows()[1][1], "19.685")
        self.assertEqual(c.node_headers()[1], "X (ft)")
        self.assertEqual(c.kpis()[0][2], "solver internal: kip, in")
        c.set_system("Metric")
        p = Path(tempfile.mkdtemp()) / "m.xlsx"
        write_excel(c.model, p)
        c.load_excel(p)
        self.assertEqual(c.source, p)
        self.assertEqual(len(c.cases), 9)
        c.select_index(3)
        c.reload()
        self.assertEqual((c.group, c.index), (VIEW_GROUPS[0], 0))      # reload resets the selection
        c.set_system("Metric")
        self.assertIsNone(c.source)

    def test_export_outputs(self):
        import tempfile
        out = Path(tempfile.mkdtemp()) / "exports"
        files = self.c.export_outputs(out)
        self.assertEqual(len(files), 14)                       # xlsx, structure png, 9 cases, 2 combos, report
        for f in files:
            self.assertTrue(Path(f).exists(), f)
        names = {Path(f).name for f in files}
        self.assertIn(f"rev{REV}_combination_13.png", names)
        wb = load_workbook(out / f"structural_model_rev{REV}_metric.xlsx")
        self.assertIn("Load Combinations", wb.sheetnames)

    def test_refresh_validation(self):
        self.c.refresh_validation()
        self.assertLess(self.c.max_force_error(), 1e-9)
        self.assertEqual(len(self.c.combo_forces()), 24)

    @unittest.skipIf(__import__("importlib").util.find_spec("PyQt6") is not None, "PyQt6 is installed")
    def test_missing_pyqt6_gives_install_help(self):
        with self.assertRaises(SystemExit) as cm:
            run_dashboard()
        self.assertIn("pip install PyQt6", str(cm.exception))


class TestDashboardWorkflow(unittest.TestCase):
    """Project info, libraries, editable cube/sections/material, selection, camera, picking, spreadsheets."""

    def setUp(self):
        self.c = DashboardController("Metric")

    def _axes(self, model_view=True):
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        from matplotlib.figure import Figure
        fig = Figure(figsize=(7, 7))
        FigureCanvasAgg(fig)
        ax = fig.add_axes([0, 0, 1, 0.95], projection="3d")
        if model_view:
            self.c.draw_model(ax)
        fig.canvas.draw()
        return fig, ax

    # -- project information and libraries ---------------------------------------------------------
    def test_project_information(self):
        self.c.set_project(**{"Designer": "J. Estrada", "Company": "Lab"})
        self.assertEqual(self.c.project["Designer"], "J. Estrada")
        with self.assertRaises(KeyError):
            self.c.set_project(Nope="x")
        txt = self.c.report_text()
        self.assertIn("Designer: J. Estrada", txt)
        self.assertIn("Model name: Cube 6 m", txt)

    def test_library_info_and_lists(self):
        i = self.c.library_info()
        self.assertEqual((i["system"], i["materials_file"]), ("Metric", "RISA_Materials_Library_Metric.xlsx"))
        self.assertGreater(i["n_materials"], 20)
        self.assertGreater(i["n_sections"], 2000)
        self.assertIn("·", self.c.library_text())
        self.assertIn("W12X26", self.c.available_sections())
        self.assertIn("A992", self.c.available_materials())
        self.assertEqual(self.c.groups(), ["Tie Beam", "Roof Beam", "Column"])

    def test_reload_libraries(self):
        n = len(self.c.cases)
        self.c.reload_libraries()
        self.assertEqual((self.c.system, len(self.c.cases)), ("Metric", n))

    # -- editable cube size, sections, material ---------------------------------------------------------
    def test_apply_assignment(self):
        self.c.apply_assignment(4.0, {"Column": "W12X50", "Tie Beam": "W10X22"}, {"Column": "A36"})
        m = self.c.model
        self.assertAlmostEqual(m.edge, 4.0, 9)
        self.assertEqual(member_by_name(m, "M9").section, "W12X50")
        self.assertEqual(member_by_name(m, "M1").section, "W10X22")
        self.assertEqual(member_by_name(m, "M9").material, "A36 Gr.36")
        self.assertAlmostEqual(assemble_case(m, self.c.cases[1]).resultant()[0][1], -80.0, 9)       # 5 kN/m x 4 m x 4 beams
        self.assertLess(self.c.max_force_error(), 1e-9)

    def test_failed_assignment_restores_state(self):
        before = (self.c.side_m, dict(self.c.section_by_group), dict(self.c.material_by_group))
        with self.assertRaises(KeyError):
            self.c.apply_assignment(5.0, {"Column": "W99X99"}, {})
        with self.assertRaises(ValueError):
            self.c.apply_assignment(500.0, {}, {})
        self.assertEqual((self.c.side_m, self.c.section_by_group, self.c.material_by_group), before)
        self.assertEqual(self.c.model.edge, 6.0)

    def test_units_switch_keeps_size_and_sections(self):
        self.c.apply_assignment(4.0, {"Column": "W12X50"}, {})
        self.c.set_system("Imperial")
        self.assertAlmostEqual(self.c.model.edge, 4.0 / 0.3048, 6)
        self.assertEqual(member_by_name(self.c.model, "M9").section, "W12X50")

    # -- selection ---------------------------------------------------------------------------------------------
    def test_selection_tools(self):
        c = self.c
        self.assertEqual(c.selection_counts(), (0, 0))
        self.assertIn("Nothing selected", c.selection_lines()[0])
        c.select_all(); self.assertEqual(c.selection_counts(), (12, 8))
        c.select_none(); self.assertEqual(c.selection_counts(), (0, 0))
        c.select_supports(); self.assertEqual(c.sel_nodes, {1, 2, 3, 4})
        c.select_invert(); self.assertEqual((c.sel_nodes, len(c.sel_members)), ({5, 6, 7, 8}, 12))
        c.select_by_group("Column"); self.assertEqual(c.sel_members, {"M9", "M10", "M11", "M12"})
        c.select_by_section("w12x26"); self.assertEqual(len(c.sel_members), 8)
        with self.assertRaises(KeyError):
            c.select_by_group("Roof")
        with self.assertRaises(KeyError):
            c.select_by_section("W1X1")
        with self.assertRaises(ValueError):
            c.set_pick_mode("plate")

    def test_toggle_and_lock(self):
        c = self.c
        self.assertTrue(c.toggle_pick(3)); self.assertTrue(c.toggle_pick("M2"))
        self.assertEqual((c.sel_nodes, c.sel_members), ({3}, {"M2"}))
        lines = c.selection_lines()
        self.assertTrue(lines[0].startswith("N3") and lines[1].startswith("M2"))
        self.assertIn("W12X26", lines[1])
        c.locked = True
        c.select_all(); c.select_none()
        self.assertFalse(c.toggle_pick(5))
        self.assertEqual((c.sel_nodes, c.sel_members), ({3}, {"M2"}))
        c.locked = False
        c.toggle_pick(3)
        self.assertEqual(c.sel_nodes, set())

    def test_new_model_clears_selection(self):
        self.c.select_all()
        self.c.set_system("Imperial")
        self.assertEqual(self.c.selection_counts(), (0, 0))

    # -- model view, camera, picking ----------------------------------------------------------------------------
    def test_model_view_contents(self):
        fig, ax = self._axes()
        t = self.c.draw_model(ax)
        self.assertEqual(t["members_drawn"], 12)
        self.assertIn("N1\nDOF 1-6", t["texts"])
        self.assertIn("M1", t["texts"])
        self.c.set_model_option("member_labels", False)
        self.c.set_model_option("node_labels", False)
        t = self.c.draw_model(ax)
        self.assertNotIn("M1", t["texts"])
        self.assertFalse(any(s.startswith("N1") for s in t["texts"]))
        self.c.set_model_option("section_labels", True)
        self.c.set_model_option("material_labels", True)
        t = self.c.draw_model(ax)
        self.assertIn("W12X26\nA992", t["texts"])                  # section and material share one label
        self.assertEqual(sum(s.startswith("W12X26") for s in t["texts"]), 8)
        self.assertEqual(sum(s.startswith("W10X33") for s in t["texts"]), 4)
        self.c.set_model_option("members", False)
        self.assertEqual(self.c.draw_model(ax)["members_drawn"], 0)
        with self.assertRaises(KeyError):
            self.c.set_model_option("sparkles", True)

    def test_model_view_selection_and_grid(self):
        fig, ax = self._axes()
        self.c.select_by_group("Column")
        self.c.draw_model(ax)
        sel = [l for l in ax.lines if l.get_color() == SEL_COLOR]
        self.assertEqual(len(sel), 4)
        self.c.set_model_option("grid", False)
        self.c.draw_model(ax)
        self.assertFalse(ax.xaxis.pane.get_visible())

    def test_camera_functions(self):
        fig, ax = self._axes()
        for name, (e, a) in CAMERA_PRESETS.items():
            set_camera(ax, name)
            self.assertEqual((ax.elev, ax.azim), (e, a), name)
        set_camera(ax, "ISO")
        rotate_camera(ax, 11.25, -11.25)
        self.assertAlmostEqual(ax.elev, 28 + 11.25)
        self.assertAlmostEqual(ax.azim, -58 - 11.25)
        rotate_camera(ax, 200, 0)
        self.assertEqual(ax.elev, 90)
        w0 = ax.get_xlim()[1] - ax.get_xlim()[0]
        zoom_axes(ax, 0.5)
        self.assertAlmostEqual(ax.get_xlim()[1] - ax.get_xlim()[0], w0 / 2)
        fit_extents(ax, self.c.model)
        self.assertEqual(ax.get_xlim(), (-1.0, 7.0))

    def test_zoom_survives_redraw_but_not_new_model(self):
        fig, ax = self._axes()
        zoom_axes(ax, 0.5)
        lim = ax.get_xlim()
        self.c.draw_model(ax)
        self.assertEqual(ax.get_xlim(), lim)
        ax._drawn_once = False
        self.c.draw_model(ax)
        self.assertEqual(ax.get_xlim(), (-1.0, 7.0))

    def test_picking_nodes_and_members(self):
        fig, ax = self._axes()
        m = self.c.model
        pix = project_to_pixels(ax, [n.xyz for n in m.nodes.values()])
        for nid, (px, py) in zip(m.nodes, pix):
            self.assertEqual(pick_item(ax, m, px + 2, py - 2, "node"), nid)
        self.assertIsNone(pick_item(ax, m, pix[0][0] + 80, pix[0][1] + 80, "node"))
        for name in ("M1", "M6", "M9"):
            mem = member_by_name(m, name)
            a, b = project_to_pixels(ax, list(m.end_points(mem)))
            mid = (a + b) / 2
            self.assertEqual(pick_item(ax, m, mid[0], mid[1] + 1, "member"), name)
        self.assertIsNone(pick_item(ax, m, 3.0, 3.0, "member"))

    # -- spreadsheets, warnings, badge -------------------------------------------------------------------------------
    def test_every_explorer_spreadsheet(self):
        for key in DATA_ENTRY_ITEMS:
            title, headers, rows, note = self.c.spreadsheet(key)
            self.assertEqual(title, key)
            self.assertGreater(len(rows), 0, key)
            for r in rows:
                self.assertEqual(len(r), len(headers), key)
        with self.assertRaises(KeyError):
            self.c.spreadsheet("Node Reactions")

    def test_spreadsheet_contents(self):
        s = lambda k: self.c.spreadsheet(k)[2]
        self.assertEqual(len(s("Materials")), 1)
        self.assertEqual(sorted(r[0] for r in s("Section Sets")), ["W10X33", "W12X26"])
        self.assertEqual(len(s("Boundary Conditions")), 4)
        self.assertEqual(len(s("Diaphragms")), 9)
        self.assertEqual(len(s("Nodal Loads")), 16)
        self.assertEqual(len(s("Point Loads")), 4)
        self.assertEqual(len(s("Temperature Loads")), 1)
        self.assertEqual(len(s("Load Combinations")), 24)
        self.assertEqual(len(s("Member Properties")), 12)
        self.assertTrue(any(r[-1] == "self weight" for r in s("Distributed Loads")))
        self.assertEqual(self.c.spreadsheet("Basic Load Cases")[2][0][1], "DEAD / SELF WEIGHT")

    def test_warnings_and_badge(self):
        w = self.c.warnings()
        text = "\n".join(t for _, t in w)
        self.assertIn("stiffness solution", text)
        self.assertIn("NOT been checked", text)
        self.assertIn("8 member(s) are partially restrained", text)
        self.assertEqual(self.c.badge(), ("LOADS VERIFIED", "good"))
        self.assertIn("[WARNING]", self.c.warning_text())
        r = unittest.TestResult(); r.testsRun = 2; r.failures.append(("t", "tb"))
        self.c.test_result = r
        self.assertEqual(self.c.badge(), ("TESTS FAILED", "bad"))
        self.assertTrue(any(lvl == "error" for lvl, _ in self.c.warnings()))
        self.c.set_system("Imperial")
        self.assertTrue(any("feet and inches" in t for _, t in self.c.warnings()))

    def test_export_includes_project(self):
        import tempfile
        self.c.set_project(Designer="J. Estrada")
        files = self.c.export_outputs(Path(tempfile.mkdtemp()))
        report = next(f for f in files if str(f).endswith("verification_report.txt"))
        self.assertIn("Designer: J. Estrada", Path(report).read_text(encoding="utf-8"))


##############################################################################
# 16. MAIN PROGRAM
##############################################################################

def choose_units(arg):
    """Unit system from --units, else ask (when run from a terminal), else default."""
    if arg:
        return arg
    if sys.stdin is not None and sys.stdin.isatty():
        print("Select the unit system:")
        print("  1) Imperial  (ft, in, kip, ksi)")
        print("  2) Metric    (m, mm, kN, MPa)")
        pick = input(f"Enter 1 or 2 [default {DEFAULT_SYSTEM}]: ").strip().lower()
        return {"1": "Imperial", "2": "Metric", "": DEFAULT_SYSTEM}.get(pick, pick)
    return DEFAULT_SYSTEM


def qt_available():
    return importlib.util.find_spec("PyQt6") is not None


def run_classic(args, headless):
    """Rev. 3 behaviour: write the outputs and open the matplotlib load viewer."""
    out = HERE / "output"
    out.mkdir(exist_ok=True)

    # ---- model: from the cube definition (config) or from the Excel file --------------------------
    if args.input:
        src = Path(args.input)
        if not src.exists():
            sys.exit(f"Input file not found: {src}")
        if args.units:
            print("Note: --units is ignored with --input; the unit system is read from the Units tab.")
        model = read_excel(src)
        tag = f"rev{REV}_{model.units.system.lower()}_{src.stem}"
        excel_file = out / f"{tag}_checked.xlsx"
        write_excel(model, excel_file)
        print(f"\nModel read from : {src}\nRefreshed Excel : {excel_file}   (your input file is not modified)")
    else:
        units = Units(choose_units(args.units))
        materials, sections = MaterialLibrary(units.system), SectionLibrary()
        tag = f"rev{REV}_{units.system.lower()}"
        excel_file = out / f"structural_model_{tag}.xlsx"
        write_excel(build_cube_model(units, materials, sections), excel_file)
        print(f"\nExcel file saved: {excel_file}")
        model = read_excel(excel_file)                 # the Excel file is read back as the input

    u = model.units
    print(f"Unit system     : {u.system}   (solver internal units: {u.internal_set})")
    print(f"Material library: {model.materials.path.name}")
    print(f"Section library : {model.sections.path.name}")

    # ---- Rev. 2 output (structure) ------------------------------------------------------------------
    print_summary(model)
    plot_file = out / f"structural_model_{tag}.png"
    plot_structure(model, plot_file, show=args.structure and not headless)

    # ---- Rev. 3: loads ------------------------------------------------------------------------------------
    cases, dia = define_rev3_loads(model)
    combos = generate_combinations(cases)
    write_load_sheets(excel_file, model, cases, dia, combos)
    print_load_summary(model, cases, dia, combos)

    files = [excel_file, plot_file]
    views = [("case", c) for c in cases]
    views += [("combo", c) for c in combos if args.all_combinations or c.id in (1, 13)]
    for v in views:
        kind, obj = v
        name = f"rev{REV}_load_case_{obj.id}.png" if kind == "case" else f"rev{REV}_combination_{obj.id}.png"
        render_view_png(model, cases, dia, v, out / name)
        files.append(out / name)
    print(f"\n{len(views)} load images saved in {out}")

    test_result = None
    if args.verify_loads:
        print("\nRunning the automated tests ...")
        test_result = run_tests(0)
        print(f"Tests run: {test_result.testsRun}  failures: {len(test_result.failures)}  "
              f"errors: {len(test_result.errors)}  -> {'PASS' if test_result.wasSuccessful() else 'FAIL'}")
    report_file = out / f"{tag}_verification_report.txt"
    files.append(report_file)
    report_file.write_text(build_report(model, cases, dia, combos, test_result, files), encoding="utf-8")
    print(f"Verification report: {report_file}")

    if not headless:
        LoadViewer(model, cases, combos, dia).show()


def main():
    parser = argparse.ArgumentParser(description=f"Structural solver, Rev. {REV}: load framework + dashboard")
    parser.add_argument("--units", help=f"unit system: {' or '.join(SYSTEMS)}")
    parser.add_argument("--input", metavar="FILE.xlsx",
                        help="read the model from an Excel file you edited (unit system read from the file)")
    parser.add_argument("--dashboard", action="store_true", help="open the PyQt6 dashboard (default when PyQt6 is installed)")
    parser.add_argument("--classic", action="store_true", help="Rev. 3 behaviour: files + matplotlib viewer, no dashboard")
    parser.add_argument("--no-show", action="store_true", help="save files, open no window")
    parser.add_argument("--verify-loads", action="store_true",
                        help="headless audit: Excel, report, all load images and the test suite")
    parser.add_argument("--test", action="store_true", help="run the automated tests and exit")
    parser.add_argument("--structure", action="store_true", help="(classic mode) also open the Rev. 2 structure window")
    parser.add_argument("--all-combinations", action="store_true", help="save a PNG for every combination")
    args = parser.parse_args()

    if args.test:
        sys.exit(0 if run_tests(2).wasSuccessful() else 1)
    headless = args.no_show or args.verify_loads
    if headless:
        plt.switch_backend("Agg")

    if not headless and not args.classic:
        if args.dashboard or qt_available():
            if args.input and not Path(args.input).exists():
                sys.exit(f"Input file not found: {args.input}")
            system = normalize_system(args.units) if args.units else DEFAULT_SYSTEM
            run_dashboard(system, args.input)            # does not return
            return
        print("PyQt6 is not installed: opening the classic viewer. For the dashboard run:  pip install PyQt6\n")
    run_classic(args, headless)


if __name__ == "__main__":
    main()