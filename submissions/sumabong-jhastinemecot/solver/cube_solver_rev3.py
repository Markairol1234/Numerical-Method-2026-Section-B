"""
Cube Structural Solver -- Rev. 3  (one integrated application, one entry point)
================================================================================
Continues Rev. 2 (units, A36 material library, section library, supports, DOFs,
beta angles, local axes, member-end releases) and adds the Rev. 3 LOADS framework:

  * 9 load cases   (self-weight, roof dead, roof live, centre point, wind X/Z,
                    seismic X/Z, temperature)
  * load classes   NodalLoad, MemberDistributedLoad, MemberPointLoad,
                    TemperatureLoad, SelfWeight, LoadCase, Diaphragm, LoadCombination
  * load validation (intended vs computed totals, force AND moment equilibrium of
                    the equivalent nodal load vector)
  * diaphragm      (roof level, master node, generated constraint equations)
  * combinations   (LRFD + ASD, NSCP-style, incl. temperature) -- NOT code-verified
  * load viewer    (interactive: Prev / Next / Grid / Load band) + PNG per case
  * workbook-driven inputs (the output workbook can be edited and fed back in)

SCOPE: Rev. 3 is a LOADS framework.  There is NO stiffness analysis yet, so there
are no reactions, member forces or displacements.  Diaphragm equations are
generated and tested but not yet eliminated into an equation set.

RECONCILIATION STEP (engine <-> dashboard compatibility; nothing was removed):
  * PROJECT_FIELDS and ModelInputs.project (project information), saved in / read from
    a "Project" sheet of the workbook (old workbooks without it still open)
  * LAYER_NAMES / default_layers(): drawing layers (members, labels, local axes, releases,
    supports, DOF numbers, global axes, diaphragm, loads)
  * draw_page(), page_title(), page_legend_lines(), page_filename(), render_page_png()
    (PNG export that does not touch the GUI backend), build_report()
  * export_workbook() / verify_workbook() accept an optional project argument
  * --verify-loads now uses the model read from --input instead of always the default cube
  * --test prints a "N of M tests passed" summary line (read by the dashboard)

Run   python cube_solver_rev3.py                     (opens the viewer)
      python cube_solver_rev3.py --units imperial
      python cube_solver_rev3.py --verify-loads      (headless: workbook + report + images)
      python cube_solver_rev3.py --input cube_solver_rev3_Metric.xlsx   (edited workbook)
      python cube_solver_rev3.py --test              (self-tests)
      python cube_solver_rev3.py --aisc aisc-shapes-database-v16.0.xlsx  (real sections)

Requires: numpy, matplotlib, openpyxl   (pandas only for --aisc)

CONVENTIONS (single source of truth)
--------------------------------------------------------------------------------
Global axes : X lateral, Y VERTICAL (up), Z lateral; right-handed (X x Y = Z).
Internal    : SI base units (m, N, Pa, N/m, N*m, degC difference).  Units are
              converted ONLY at the boundaries (workbook, plots, console, loads input).
Local axes  : x from node i to node j.  Non-vertical: z = x cross Y, y = z cross x.
              Vertical: y = -X, z = x cross y.  Beta (deg): right-hand rotation of
              y,z about x:  y' = y cos b + z sin b ;  z' = -y sin b + z cos b.
Section     : Iz = STRONG axis (AISC Ix), Iy = WEAK axis (AISC Iy), J = torsion.
DOF         : node n owns DOFs 6(n-1)+1..6n = UX UY UZ RX RY RZ (global).
Member DOF  : end i = 1..6, end j = 7..12 = ux uy uz rx ry rz (local).
              Mx release -> 4 / 10, Mz release -> 6 / 12.  Releases are member-end
              conditions, NOT nodal supports.
LOAD SIGN   : a load has a magnitude (>= 0), a global DIRECTION (X, Y or Z) and a
              direction FACTOR (+1 / -1).  Factor -1 on Y = gravity (acts toward -Y).
              Member distributed loads are per unit member length (global direction).
EQUIVALENT NODAL LOADS: consistent (fixed-end) loads for the unreleased member.
              Releases will modify them once the solver (static condensation) exists.
TEMPERATURE : thermal STRAIN eps = alpha*dT (not a force).  Its finite-element load
              is the self-equilibrating axial pair  f_i = -EA*eps , f_j = +EA*eps.
"""
from __future__ import annotations

import argparse
import math
import sys
import tempfile
import textwrap
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

REV = "Rev. 3"

# ==============================================================================
# 1. UNIT SYSTEMS  (internal = SI base; factor converts INTERNAL -> DISPLAY)
# ==============================================================================
IN = 0.0254                   # m per inch (exact)
FT = 0.3048                   # m per foot (exact)
KIP = 4448.2216152605         # N per kip-force
KSI = KIP / IN ** 2           # Pa per ksi


@dataclass(frozen=True)
class Unit:
    label: str
    factor: float             # display_value = internal_value * factor


QUANTITY_USE = {
    "length": "Node coordinates, member lengths, plot axes",
    "dim": "Section dimensions (d, bf, tw, tf), thermal expansion dL",
    "area": "Cross-sectional area A",
    "inertia": "Moments of inertia Iz, Iy and torsional constant J",
    "force": "Forces",
    "moment": "Moments (also EI-type rotational stiffness)",
    "stress": "Yield and ultimate strength Fy, Fu",
    "modulus": "Young's modulus E and shear modulus G",
    "stiffness": "Axial stiffness EA/L (force per length)",
    "lineload": "Uniformly distributed member loads (force per length)",
    "temperature": "Temperature CHANGE dT",
    "density": "Unit (weight) density gamma = weight per volume (already includes g)",
    "alpha": "Coefficient of thermal expansion",
    "angle": "Beta angles",
    "ratio": "Poisson's ratio",
}


class UnitSystem:
    def __init__(self, name, table, ea_over_l_factor, description):
        self.name = name
        self.table = table
        self.ea_over_l_factor = ea_over_l_factor     # (area x modulus / length) -> stiffness unit
        self.description = description

    def unit(self, q):
        return self.table[q]

    def label(self, q):
        return self.table[q].label

    def out(self, q, v):              # internal -> display
        return v * self.table[q].factor

    def inn(self, q, v):              # display -> internal
        return v / self.table[q].factor

    def fmt(self, q, v, nd=3):
        return f"{self.out(q, v):.{nd}f} {self.label(q)}"


UNIT_SYSTEMS = {
    "Metric": UnitSystem("Metric", {
        "length": Unit("m", 1.0), "dim": Unit("mm", 1e3), "area": Unit("mm^2", 1e6),
        "inertia": Unit("mm^4", 1e12), "force": Unit("kN", 1e-3), "moment": Unit("kN-m", 1e-3),
        "stress": Unit("MPa", 1e-6), "modulus": Unit("GPa", 1e-9), "stiffness": Unit("kN/m", 1e-3),
        "lineload": Unit("kN/m", 1e-3), "temperature": Unit("degC", 1.0),
        "density": Unit("kN/m^3", 1e-3), "alpha": Unit("1e-6/degC", 1e6),
        "angle": Unit("deg", 1.0), "ratio": Unit("-", 1.0)},
        ea_over_l_factor=1.0, description="Metric (SI): m, mm, kN, MPa/GPa, degC"),
    "Imperial": UnitSystem("Imperial", {
        "length": Unit("ft", 1.0 / FT), "dim": Unit("in", 1.0 / IN), "area": Unit("in^2", 1.0 / IN ** 2),
        "inertia": Unit("in^4", 1.0 / IN ** 4), "force": Unit("kip", 1.0 / KIP),
        "moment": Unit("kip-ft", 1.0 / (KIP * FT)), "stress": Unit("ksi", 1.0 / KSI),
        "modulus": Unit("ksi", 1.0 / KSI), "stiffness": Unit("kip/in", IN / KIP),
        "lineload": Unit("kip/ft", FT / KIP), "temperature": Unit("degF", 1.8),
        "density": Unit("pcf", FT ** 3 * 1000.0 / KIP), "alpha": Unit("1e-6/degF", 1e6 / 1.8),
        "angle": Unit("deg", 1.0), "ratio": Unit("-", 1.0)},
        ea_over_l_factor=1.0 / 12.0, description="Imperial (US customary): ft, in, kip, ksi, degF"),
}


def _build_load_units():
    """unit label -> (kind, factor to SI).  Derived from UNIT_SYSTEMS: one source."""
    reg = {"N": ("force", 1.0), "N/m": ("lineload", 1.0), "N-m": ("moment", 1.0), "degC": ("temperature", 1.0)}
    for us in UNIT_SYSTEMS.values():
        for q in ("force", "lineload", "moment", "temperature"):
            u = us.table[q]
            reg[u.label] = (q, 1.0 / u.factor)
    reg["kN.m"] = reg["kN-m"]
    return reg


LOAD_UNITS = _build_load_units()


def to_internal(value, unit, expect):
    """Convert a load value with an explicit unit to SI, refusing unit-kind mismatches."""
    if unit not in LOAD_UNITS:
        raise ValueError(f"Unknown unit '{unit}'. Known: {sorted(LOAD_UNITS)}")
    kind, f = LOAD_UNITS[unit]
    if kind != expect:
        raise ValueError(f"Unit '{unit}' is a {kind} unit but a {expect} is required "
                         f"(e.g. a distributed load must be kN/m, a force kN, a moment kN-m, a temperature degC)")
    return float(value) * f


# ==============================================================================
# 2. MATERIAL LIBRARY  (stored in SI; add materials with MaterialLibrary.add)
# ==============================================================================
class MaterialLibrary:
    FIELDS = ("id", "name", "grade", "standard", "E", "G", "nu", "Fy", "Fu", "gamma", "alpha", "source")

    def __init__(self):
        self._items = {}

    def add(self, **p):
        missing = [k for k in self.FIELDS if k not in p]
        if missing:
            raise ValueError(f"Material is missing fields: {missing}")
        if p["id"] in self._items:
            raise ValueError(f"Duplicate material id {p['id']}")
        self._items[p["id"]] = dict(p)

    def get(self, mid):
        if mid not in self._items:
            raise KeyError(f"Material '{mid}' not in library. Available: {self.ids()}")
        return self._items[mid]

    def ids(self):
        return list(self._items)

    def __iter__(self):
        return iter(self._items.values())


def default_material_library():
    lib = MaterialLibrary()
    # ASTM A36 / A36M, Grade 36 -- US-native definitions converted exactly to SI:
    #   E = 29,000 ksi, G = 11,200 ksi (AISC), Fy = 36 ksi, Fu = 58 ksi,
    #   gamma = 490 lbf/ft^3 (weight density, includes g), alpha = 11.7e-6 /degC (RISA library value),
    #   nu = 0.30.  Metric display therefore shows E = 199.95 GPa, Fy = 248.2 MPa.
    # Sources disagree on nu (0.26-0.32) and G; this entry is the ONLY place they are defined
    # (or edit the Material Library sheet of the workbook and re-run with --input).
    lib.add(id="MAT-A36", name="ASTM A36", grade="Grade 36", standard="ASTM A36/A36M",
            E=29000 * KSI, G=11200 * KSI, nu=0.30, Fy=36 * KSI, Fu=58 * KSI,
            gamma=490.0 * (KIP / 1000.0) / FT ** 3, alpha=11.7e-6,
            source="ASTM A36/A36M; AISC (E, G); RISA library alpha 11.7e-6/degC; nu = 0.30 convention")
    return lib


# ==============================================================================
# 3. SECTION LIBRARY  (stored in SI; add sections with SectionLibrary.add)
# ==============================================================================
@dataclass
class Section:
    id: str
    name: str
    shape: str
    status: str                 # "UNVERIFIED (embedded)", "PROVISIONAL", "AISC v16.0 (US customary)"
    source: str
    A: float                    # m^2
    Iz: float                   # m^4 strong axis
    Iy: float                   # m^4 weak axis
    J: float                    # m^4
    d: float = None
    bf: float = None
    tw: float = None
    tf: float = None

    @property
    def verified(self):
        return self.status.startswith("AISC") or self.status.startswith("VERIFIED")


def idealized_i_section(sid, name, d_mm, bf_mm, tw_mm, tf_mm, status, source):
    """Doubly symmetric I-shape from dimensions (no fillets). Dimensions in mm."""
    d, bf, tw, tf = (v / 1000.0 for v in (d_mm, bf_mm, tw_mm, tf_mm))
    hw = d - 2 * tf
    A = 2 * bf * tf + hw * tw
    Iz = (bf * d ** 3 - (bf - tw) * hw ** 3) / 12.0
    Iy = (2 * tf * bf ** 3 + hw * tw ** 3) / 12.0
    J = (2 * bf * tf ** 3 + hw * tw ** 3) / 3.0
    return Section(sid, name, "I-shape (idealized)", status, source, A, Iz, Iy, J, d, bf, tw, tf)


def us_section(sid, name, status, source, d, bf, tw, tf, A, Ix, Iy, J):
    """Section from AISC US-customary numbers (in, in^2, in^4) -> SI."""
    return Section(sid, name, "W", status, source, A * IN ** 2, Ix * IN ** 4, Iy * IN ** 4, J * IN ** 4,
                   d * IN, bf * IN, tw * IN, tf * IN)


# metric designation (professor's Appendix A) -> AISC US designation in the shapes database
SECTION_ALIAS = {"W310X38.7": "W12X26", "W250X49.1": "W10X33"}


class SectionLibrary:
    def __init__(self):
        self._items = {}

    def add(self, section, replace=False):
        if section.id in self._items and not replace:
            raise ValueError(f"Duplicate section id {section.id}")
        self._items[section.id] = section

    def get(self, sid):
        if sid not in self._items:
            raise KeyError(f"Section '{sid}' not in library. Available: {self.ids()}")
        return self._items[sid]

    def ids(self):
        return list(self._items)

    def __iter__(self):
        return iter(self._items.values())

    def load_aisc(self, path, designations, alias=None):
        """
        Import ONLY the requested designations from the AISC Shapes Database xlsx
        (US-customary columns; in, in^2, in^4 -> SI).  A requested id such as 'W310X38.7'
        is looked up under its alias ('W12X26') but stored under the requested id,
        REPLACING any embedded entry.  Needs pandas.
        """
        import pandas as pd
        alias = alias or SECTION_ALIAS
        xl = pd.ExcelFile(path)
        need = ["A", "d", "bf", "tw", "tf", "Ix", "Iy", "J"]
        table, label_cols = None, []
        for sheet in xl.sheet_names:
            raw = xl.parse(sheet, header=None, nrows=15)
            for r in range(len(raw)):
                row = [str(v).strip() for v in raw.iloc[r].tolist()]
                if "Ix" in row and ("AISC_Manual_Label" in row or "EDI_Std_Nomenclature" in row):
                    table = xl.parse(sheet, header=r)
                    table.columns = [str(c).strip() for c in table.columns]
                    label_cols = [c for c in ("AISC_Manual_Label", "EDI_Std_Nomenclature") if c in table.columns]
                    break
            if table is not None:
                break
        if table is None:
            raise ValueError("No AISC shapes table (columns 'AISC_Manual_Label'/'Ix') found in the workbook.")
        norm = lambda s: str(s).replace(" ", "").upper()
        for want in dict.fromkeys(norm(d) for d in designations):
            hit = None
            for key in (want, norm(alias.get(want, want))):
                for col in label_cols:
                    m = table[table[col].map(norm) == key]
                    if len(m):
                        hit = m.iloc[0]
                        break
                if hit is not None:
                    break
            if hit is None:
                raise KeyError(f"Section '{want}' (alias '{alias.get(want)}') not found in {Path(path).name}")
            vals = {k: float(hit[k]) for k in need}
            if any(math.isnan(v) for v in vals.values()):
                raise ValueError(f"Section '{want}' has missing property values")
            self.add(us_section(want, want, "AISC v16.0 (US customary)", Path(path).name, vals["d"], vals["bf"],
                                vals["tw"], vals["tf"], vals["A"], vals["Ix"], vals["Iy"], vals["J"]), replace=True)


def default_section_library():
    lib = SectionLibrary()
    src = ("Embedded fallback: AISC Manual values for the US equivalent (W12X26 / W10X33) as recalled by the "
           "solver author - NOT checked against your Member Size workbook. Use --aisc or the workbook to verify.")
    lib.add(us_section("W310X38.7", "W310X38.7 (US W12X26)", "UNVERIFIED (embedded)", src,
                       12.2, 6.49, 0.230, 0.380, 7.65, 204.0, 17.3, 0.300))
    lib.add(us_section("W250X49.1", "W250X49.1 (US W10X33)", "UNVERIFIED (embedded)", src,
                       9.73, 7.96, 0.290, 0.435, 9.71, 171.0, 36.6, 0.583))
    return lib


# ==============================================================================
# 4. STRUCTURAL INPUT DATA  (defaults; the workbook can replace all of this)
# ==============================================================================
CUBE_SIZE_M = 6.0
L = CUBE_SIZE_M

NODE_COORDS = {1: (0.0, 0.0, 0.0), 2: (L, 0.0, 0.0), 3: (L, 0.0, L), 4: (0.0, 0.0, L),
               5: (0.0, L, 0.0), 6: (L, L, 0.0), 7: (L, L, L), 8: (0.0, L, L)}
MEMBER_INCIDENCE = {1: (1, 2), 2: (2, 3), 3: (3, 4), 4: (4, 1),
                    5: (5, 6), 6: (6, 7), 7: (7, 8), 8: (8, 5),
                    9: (1, 5), 10: (2, 6), 11: (3, 7), 12: (4, 8)}
CATEGORIES = ("Column", "Roof Beam", "Tie Beam")
MEMBER_CATEGORY = {**{m: "Tie Beam" for m in (1, 2, 3, 4)},
                   **{m: "Roof Beam" for m in (5, 6, 7, 8)},
                   **{m: "Column" for m in (9, 10, 11, 12)}}

DOF_NAMES = ("UX", "UY", "UZ", "RX", "RY", "RZ")
DOF_DESC = ("Translation along global X", "Translation along global Y (vertical)", "Translation along global Z",
            "Rotation about global X", "Rotation about global Y", "Rotation about global Z")

SUPPORT_TYPES = {"Pinned": (True, True, True, False, False, False)}     # add types here
NODE_SUPPORTS = {1: "Pinned", 2: "Pinned", 3: "Pinned", 4: "Pinned"}

BETA_DEG = {m: 0.0 for m in MEMBER_INCIDENCE}
BETA_DEG[9] = 90.0                                                      # demonstration value
MEMBER_RELEASES = {(5, "j"): ("Mz",), (6, "i"): ("Mx", "Mz")}           # demonstration values
RELEASE_LOCAL_DOF = {"Mx": 3, "Mz": 5}

# category -> (section id, material id).  Professor's Appendix A: W310X38.7 beams, W250X49.1 columns.
# ASSUMPTION: tie beams use the beam section too.
CATEGORY_ASSIGNMENT = {"Column": ("W250X49.1", "MAT-A36"),
                       "Roof Beam": ("W310X38.7", "MAT-A36"),
                       "Tie Beam": ("W310X38.7", "MAT-A36")}
MEMBER_OVERRIDES = {}                                                   # e.g. {9: ("W310X38.7", "MAT-A36")}

# Project information fields (dashboard form, workbook "Project" sheet, report header).
PROJECT_FIELDS = ("Model name", "Company", "Designer", "Project number", "Project notes", "Checked by")


@dataclass
class ModelInputs:
    nodes: dict                 # id -> (x, y, z) metres
    members: dict               # id -> (i, j)
    categories: dict            # id -> category
    supports: dict              # node -> support type
    beta: dict                  # member -> degrees
    releases: dict              # (member, end) -> tuple of moments
    assignment: dict            # member -> (section id, material id)
    sections: SectionLibrary = None
    materials: MaterialLibrary = None
    project: dict = None        # PROJECT_FIELDS -> text (None = not set)


def default_inputs():
    assign = {mid: MEMBER_OVERRIDES.get(mid, CATEGORY_ASSIGNMENT[MEMBER_CATEGORY[mid]]) for mid in MEMBER_INCIDENCE}
    return ModelInputs(dict(NODE_COORDS), dict(MEMBER_INCIDENCE), dict(MEMBER_CATEGORY), dict(NODE_SUPPORTS),
                       dict(BETA_DEG), dict(MEMBER_RELEASES), assign)


# ==============================================================================
# 5. MODEL (all internal SI)
# ==============================================================================
@dataclass
class Node:
    id: int
    xyz: np.ndarray
    support: str
    restraints: tuple
    dofs: tuple


@dataclass
class Member:
    id: int
    i: int
    j: int
    category: str
    section_id: str
    material_id: str
    beta_deg: float
    length: float
    axes: np.ndarray                     # rows = local x, y, z in global components
    axes_rule: str
    releases: dict


AXIS_VEC = {"X": np.array([1.0, 0, 0]), "Y": np.array([0, 1.0, 0]), "Z": np.array([0, 0, 1.0])}
CATEGORY_NAMES = {"D": "Dead", "L": "Live", "W": "Wind", "E": "Seismic", "T": "Temperature"}


@dataclass
class NodalLoad:
    node_id: int
    force: np.ndarray                    # N  (global X, Y, Z)
    moment: np.ndarray                   # N*m


@dataclass
class MemberDistributedLoad:
    member_id: int
    direction: str                       # global axis "X" | "Y" | "Z"
    factor: float                        # direction factor (+1 / -1)
    magnitude: float                     # N per metre of member (>= 0)
    distribution: str = "uniform"

    @property
    def vec(self):
        return self.factor * self.magnitude * AXIS_VEC[self.direction]


@dataclass
class MemberPointLoad:
    member_id: int
    location: float                      # fraction of member length from end i (0 < a < 1)
    direction: str
    factor: float
    magnitude: float                     # N (>= 0)

    @property
    def vec(self):
        return self.factor * self.magnitude * AXIS_VEC[self.direction]


@dataclass
class TemperatureLoad:
    member_ids: tuple
    delta_T: float                       # degC (temperature CHANGE)
    reference_T: float = None            # degC, None = not defined (dT given directly)
    alpha: float = None                  # 1/degC override; None = read from the member's material


@dataclass
class SelfWeight:
    direction: str = "Y"
    factor: float = -1.0                 # -1 = gravity toward -Y
    scale: float = 1.0


@dataclass
class LoadCase:
    id: int
    name: str
    category: str                        # combination category D, L, W, E, T
    type_label: str
    description: str
    self_weight: SelfWeight = None
    loads: list = field(default_factory=list)
    intended_total: float = None         # N; None = not applicable
    sign_note: str = ""


@dataclass
class Diaphragm:
    id: int
    name: str
    master_node: int
    constrained_nodes: tuple
    dofs: tuple
    level_y: float


@dataclass
class LoadCombination:
    id: int
    name: str
    method: str                          # "LRFD" | "ASD"
    factors: dict                        # {load_case_id: factor}
    provision: str
    verified: bool = False


@dataclass
class Model:
    nodes: dict
    members: dict
    materials: MaterialLibrary
    sections: SectionLibrary
    cube_size: float
    load_cases: dict = field(default_factory=dict)
    diaphragms: list = field(default_factory=list)
    combinations: list = field(default_factory=list)


def dof_number(node_id, k):
    return 6 * (node_id - 1) + k + 1


def member_dof_number(end, moment):
    return (0 if end == "i" else 6) + RELEASE_LOCAL_DOF[moment] + 1


def compute_local_axes(pi, pj, beta_deg):
    v = np.asarray(pj, float) - np.asarray(pi, float)
    length = float(np.linalg.norm(v))
    x = v / length
    up = np.array([0.0, 1.0, 0.0])
    if abs(x @ up) > 1.0 - 1e-9:
        y0 = np.array([-1.0, 0.0, 0.0])
        z0 = np.cross(x, y0)
        rule = "Vertical member: y = -X(global), z = x cross y"
    else:
        z0 = np.cross(x, up)
        z0 /= np.linalg.norm(z0)
        y0 = np.cross(z0, x)
        rule = "y in plane of x and global Y (upward), z = x cross Y"
    b = math.radians(beta_deg)
    y = y0 * math.cos(b) + z0 * math.sin(b)
    z = -y0 * math.sin(b) + z0 * math.cos(b)
    return np.array([x, y, z]), rule, length


def transformation_matrix_12(axes):
    T = np.zeros((12, 12))
    for k in range(4):
        T[3 * k:3 * k + 3, 3 * k:3 * k + 3] = axes
    return T


def build_model(inputs=None, sections=None, materials=None):
    inputs = inputs or default_inputs()
    sections = sections or inputs.sections or default_section_library()
    materials = materials or inputs.materials or default_material_library()

    nodes = {}
    for nid, xyz in inputs.nodes.items():
        sup = inputs.supports.get(nid)
        if sup and sup not in SUPPORT_TYPES:
            raise ValueError(f"Node {nid}: unknown support type '{sup}'. Known: {list(SUPPORT_TYPES)}")
        restr = SUPPORT_TYPES[sup] if sup else (False,) * 6
        nodes[nid] = Node(nid, np.array(xyz, float), sup, restr, tuple(dof_number(nid, k) for k in range(6)))

    members = {}
    for mid, (i, j) in inputs.members.items():
        if i not in nodes or j not in nodes:
            raise ValueError(f"Member {mid} references an unknown node")
        cat = inputs.categories[mid]
        if cat not in CATEGORIES:
            raise ValueError(f"Member {mid}: unknown category '{cat}'. Known: {CATEGORIES}")
        sec_id, mat_id = inputs.assignment[mid]
        sections.get(sec_id)
        materials.get(mat_id)
        axes, rule, length = compute_local_axes(nodes[i].xyz, nodes[j].xyz, inputs.beta.get(mid, 0.0))
        members[mid] = Member(mid, i, j, cat, sec_id, mat_id, float(inputs.beta.get(mid, 0.0)), length, axes, rule,
                              {"i": set(), "j": set()})
    for (mid, end), moments in inputs.releases.items():
        if mid not in members or end not in ("i", "j"):
            raise ValueError(f"Bad release key {(mid, end)}")
        for mom in moments:
            if mom not in RELEASE_LOCAL_DOF:
                raise ValueError(f"Release '{mom}' not supported (use Mx or Mz)")
            members[mid].releases[end].add(mom)

    coords = np.array([n.xyz for n in nodes.values()])
    model = Model(nodes, members, materials, sections, float(np.ptp(coords, axis=0).max()))
    model.load_cases = {c.id: c for c in define_load_cases(model)}
    model.diaphragms = define_diaphragms(model)
    model.combinations = generate_combinations(model)
    return model


def member_props(model, m):
    sec, mat = model.sections.get(m.section_id), model.materials.get(m.material_id)
    E, G, Lm = mat["E"], mat["G"], m.length
    return dict(sec=sec, mat=mat, A=sec.A, Iz=sec.Iz, Iy=sec.Iy, J=sec.J, E=E, G=G,
                gamma=mat["gamma"], alpha=mat["alpha"], EA=E * sec.A,
                EA_L=E * sec.A / Lm, EIz4_L=4 * E * sec.Iz / Lm)


# ==============================================================================
# 6. LOAD CASE DEFINITIONS  (edit LOAD_SETUP; units are explicit and validated)
# ==============================================================================
LOAD_SETUP = {
    "roof_dead": (5.0, "kN/m"),          # uniformly distributed (interpreted as kN/m, NOT a moment)
    "roof_live": (3.0, "kN/m"),
    "center_point": (5.0, "kN"),
    "wind_total": (10.0, "kN"),          # split equally over the roof-level nodes
    "seismic_total": (15.0, "kN"),
    "delta_T": (15.0, "degC"),
}
TEMPERATURE_MEMBERS = None               # None = all members; or e.g. (1, 2, 3, 4)
CENTER_LOAD_COMBO_CATEGORY = "L"         # ASSUMPTION: roof-beam centre point load is treated as live load


def roof_level_nodes(model):
    """Nodes at the roof elevation = end nodes of the 'Roof Beam' members (derived from geometry)."""
    ids = sorted({n for m in model.members.values() if m.category == "Roof Beam" for n in (m.i, m.j)})
    return tuple(ids)


def define_load_cases(model, setup=None):
    S = setup or LOAD_SETUP
    roof_m = sorted(m.id for m in model.members.values() if m.category == "Roof Beam")
    roof_n = roof_level_nodes(model)
    Lsum = sum(model.members[i].length for i in roof_m)
    cases = []

    sw_total = sum(member_props(model, m)["gamma"] * member_props(model, m)["A"] * m.length
                   for m in model.members.values())
    cases.append(LoadCase(1, "DEAD / SELF WEIGHT", "D", "Dead Load",
                          "Self-weight of all members: w = gamma * A per metre of member, acting along global Y.",
                          self_weight=SelfWeight("Y", -1.0), intended_total=sw_total,
                          sign_note="Direction Y, factor -1: gravity acts toward -Y."))
    w = to_internal(*S["roof_dead"], "lineload")
    cases.append(LoadCase(2, "ROOF DEAD", "D", "Dead Load",
                          "Uniform line load on roof beams (interpreted as kN/m, not a moment).",
                          loads=[MemberDistributedLoad(i, "Y", -1.0, w) for i in roof_m],
                          intended_total=w * Lsum, sign_note="Direction Y, factor -1: acts toward -Y."))
    w = to_internal(*S["roof_live"], "lineload")
    cases.append(LoadCase(3, "ROOF LIVE", "L", "Live Load", "Uniform live line load on roof beams.",
                          loads=[MemberDistributedLoad(i, "Y", -1.0, w) for i in roof_m],
                          intended_total=w * Lsum, sign_note="Direction Y, factor -1: acts toward -Y."))
    P = to_internal(*S["center_point"], "force")
    cases.append(LoadCase(4, "ROOF BEAM CENTER LOAD", CENTER_LOAD_COMBO_CATEGORY, "Member Point Load",
                          "Point load at the centre (0.5 L) of each roof beam; no extra node is created.",
                          loads=[MemberPointLoad(i, 0.5, "Y", -1.0, P) for i in roof_m],
                          intended_total=P * len(roof_m),
                          sign_note="Direction Y, factor -1. Treated as live load in combinations (assumption)."))
    for cid, (name, cat, key, d) in enumerate([("WIND X", "W", "wind_total", "X"), ("WIND Z", "W", "wind_total", "Z"),
                                               ("SEISMIC X", "E", "seismic_total", "X"),
                                               ("SEISMIC Z", "E", "seismic_total", "Z")], start=5):
        tot = to_internal(*S[key], "force")
        per = tot / len(roof_n)
        cases.append(LoadCase(cid, name, cat, CATEGORY_NAMES[cat],
                              f"Total {tot / 1e3:.3f} kN in +{d}, shared equally by the {len(roof_n)} roof-level nodes.",
                              loads=[NodalLoad(n, per * AXIS_VEC[d], np.zeros(3)) for n in roof_n],
                              intended_total=tot, sign_note=f"Positive = toward +{d}."))
    dT = to_internal(*S["delta_T"], "temperature")
    tmem = tuple(sorted(model.members)) if TEMPERATURE_MEMBERS is None else tuple(TEMPERATURE_MEMBERS)
    cases.append(LoadCase(9, f"TEMPERATURE {dT:+.0f} degC", "T", "Temperature",
                          "Uniform temperature change: thermal STRAIN alpha*dT, not a mechanical force.",
                          loads=[TemperatureLoad(tmem, dT)], intended_total=0.0,
                          sign_note="Positive dT = heating = expansion (self-straining, zero net force)."))
    return cases


# ==============================================================================
# 7. DIAPHRAGM (defined constraint + generated equations; not yet enforced by a solver)
# ==============================================================================
DIAPHRAGM_DOFS = ("UX", "UZ", "RY")      # in-plane rigid body motion of a horizontal (XZ) plane


def define_diaphragms(model):
    nodes = roof_level_nodes(model)
    if len(nodes) < 2:
        return []
    ys = {round(float(model.nodes[n].xyz[1]), 9) for n in nodes}
    if len(ys) != 1:
        raise ValueError(f"Roof-level nodes are not at one elevation: {sorted(ys)}")
    return [Diaphragm(1, "ROOF DIAPHRAGM", min(nodes), nodes, DIAPHRAGM_DOFS, ys.pop())]


def diaphragm_equations(model, dia):
    """Rigid in-plane motion, small rotation about Y (right-hand):
         UX_s - UX_m - (Z_s - Z_m)*RY_m = 0 ;  UZ_s - UZ_m + (X_s - X_m)*RY_m = 0 ;  RY_s - RY_m = 0"""
    m = model.nodes[dia.master_node]
    eqs = []
    for s in dia.constrained_nodes:
        if s == dia.master_node:
            continue
        sn = model.nodes[s]
        dx, dz = sn.xyz[0] - m.xyz[0], sn.xyz[2] - m.xyz[2]
        d = lambda n, k: dof_number(n, k)
        eqs.append(dict(slave=s, dof="UX", coeffs={d(s, 0): 1.0, d(m.id, 0): -1.0, d(m.id, 4): -dz},
                        text=f"UX_N{s} - UX_N{m.id} - ({dz:+.4f} m)*RY_N{m.id} = 0"))
        eqs.append(dict(slave=s, dof="UZ", coeffs={d(s, 2): 1.0, d(m.id, 2): -1.0, d(m.id, 4): dx},
                        text=f"UZ_N{s} - UZ_N{m.id} + ({dx:+.4f} m)*RY_N{m.id} = 0"))
        eqs.append(dict(slave=s, dof="RY", coeffs={d(s, 4): 1.0, d(m.id, 4): -1.0},
                        text=f"RY_N{s} - RY_N{m.id} = 0"))
    return eqs


# ==============================================================================
# 8. EQUIVALENT NODAL LOADS, ASSEMBLY, VALIDATION
# ==============================================================================
def fe_uniform_local(Lm, w):
    wx, wy, wz = w
    f = np.zeros(12)
    f[0] = f[6] = wx * Lm / 2
    f[1] = f[7] = wy * Lm / 2
    f[5], f[11] = wy * Lm ** 2 / 12, -wy * Lm ** 2 / 12
    f[2] = f[8] = wz * Lm / 2
    f[4], f[10] = -wz * Lm ** 2 / 12, wz * Lm ** 2 / 12
    return f


def fe_point_local(Lm, loc, P):
    a = loc * Lm
    b = Lm - a
    Px, Py, Pz = P
    f = np.zeros(12)
    f[0], f[6] = Px * b / Lm, Px * a / Lm
    f[1], f[7] = Py * b ** 2 * (3 * a + b) / Lm ** 3, Py * a ** 2 * (a + 3 * b) / Lm ** 3
    f[5], f[11] = Py * a * b ** 2 / Lm ** 2, -Py * a ** 2 * b / Lm ** 2
    f[2], f[8] = Pz * b ** 2 * (3 * a + b) / Lm ** 3, Pz * a ** 2 * (a + 3 * b) / Lm ** 3
    f[4], f[10] = -Pz * a * b ** 2 / Lm ** 2, Pz * a ** 2 * b / Lm ** 2
    return f


def thermal_alpha(model, m, tl):
    return tl.alpha if tl.alpha is not None else model.materials.get(m.material_id)["alpha"]


def fe_thermal_local(EA, eps):
    f = np.zeros(12)
    f[0], f[6] = -EA * eps, EA * eps
    return f


def selfweight_loads(model, sw):
    """Expand SelfWeight into per-member distributed loads (gamma*A per metre)."""
    out = []
    for m in model.members.values():
        p = member_props(model, m)
        out.append(MemberDistributedLoad(m.id, sw.direction, sw.factor * sw.scale, p["gamma"] * p["A"]))
    return out


def member_loads_of(model, case):
    """All member loads of a case, with self-weight expanded (for assembly/validation)."""
    out = list(case.loads)
    if case.self_weight:
        out += selfweight_loads(model, case.self_weight)
    return out


def _add_member_vector(model, F, m, f_local):
    f_global = transformation_matrix_12(m.axes).T @ f_local
    dofs = list(model.nodes[m.i].dofs) + list(model.nodes[m.j].dofs)
    F[np.array(dofs) - 1] += f_global


def case_load_vector(model, case, scale=1.0):
    """Equivalent nodal load vector (6*nodes, global DOFs, SI) of one load case."""
    F = np.zeros(6 * len(model.nodes))
    for ld in member_loads_of(model, case):
        if isinstance(ld, NodalLoad):
            d = model.nodes[ld.node_id].dofs
            F[np.array(d[:3]) - 1] += ld.force
            F[np.array(d[3:]) - 1] += ld.moment
        elif isinstance(ld, MemberDistributedLoad):
            m = model.members[ld.member_id]
            _add_member_vector(model, F, m, fe_uniform_local(m.length, m.axes @ ld.vec))
        elif isinstance(ld, MemberPointLoad):
            m = model.members[ld.member_id]
            _add_member_vector(model, F, m, fe_point_local(m.length, ld.location, m.axes @ ld.vec))
        elif isinstance(ld, TemperatureLoad):
            for mid in ld.member_ids:
                m = model.members[mid]
                eps = thermal_alpha(model, m, ld) * ld.delta_T
                _add_member_vector(model, F, m, fe_thermal_local(member_props(model, m)["EA"], eps))
    return F * scale


def combination_load_vector(model, combo):
    """Assembled from the referenced load cases; loads are never duplicated."""
    F = np.zeros(6 * len(model.nodes))
    for cid, fac in combo.factors.items():
        F += fac * case_load_vector(model, model.load_cases[cid])
    return F


def applied_resultant(model, case):
    """Resultant force and moment ABOUT THE ORIGIN of the loads as DEFINED (not the nodal vector)."""
    Fr, Mr = np.zeros(3), np.zeros(3)
    for ld in member_loads_of(model, case):
        if isinstance(ld, NodalLoad):
            Fr += ld.force
            Mr += np.cross(model.nodes[ld.node_id].xyz, ld.force) + ld.moment
        elif isinstance(ld, MemberDistributedLoad):
            m = model.members[ld.member_id]
            Ft = ld.vec * m.length
            Fr += Ft
            Mr += np.cross((model.nodes[m.i].xyz + model.nodes[m.j].xyz) / 2, Ft)
        elif isinstance(ld, MemberPointLoad):
            m = model.members[ld.member_id]
            pt = model.nodes[m.i].xyz + ld.location * (model.nodes[m.j].xyz - model.nodes[m.i].xyz)
            Fr += ld.vec
            Mr += np.cross(pt, ld.vec)
    return Fr, Mr                                     # temperature: self-equilibrating -> zero


def nodal_vector_resultant(model, F):
    Fr, Mr = np.zeros(3), np.zeros(3)
    for n in model.nodes.values():
        f, mm = F[np.array(n.dofs[:3]) - 1], F[np.array(n.dofs[3:]) - 1]
        Fr += f
        Mr += np.cross(n.xyz, f) + mm
    return Fr, Mr


def validate_case(model, case):
    F = case_load_vector(model, case)
    Fa, Ma = applied_resultant(model, case)
    Fn, Mn = nodal_vector_resultant(model, F)
    loads = member_loads_of(model, case)
    nodes_loaded = sorted({l.node_id for l in loads if isinstance(l, NodalLoad)})
    members_loaded = sorted({l.member_id for l in loads if isinstance(l, (MemberDistributedLoad, MemberPointLoad))}
                            | {mid for l in loads if isinstance(l, TemperatureLoad) for mid in l.member_ids})
    computed = float(np.linalg.norm(Fa)) if not any(isinstance(l, TemperatureLoad) for l in loads) else 0.0
    nodal_each = None
    if nodes_loaded:
        nodal_each = float(np.linalg.norm([l.force for l in loads if isinstance(l, NodalLoad)][0]))
    return dict(id=case.id, name=case.name, category=case.category, intended=case.intended_total,
                computed=computed, nodes=nodes_loaded, members=members_loaded, per_node=nodal_each,
                applied_F=Fa, assembled_F=Fn, force_error=float(np.linalg.norm(Fa - Fn)),
                moment_error=float(np.linalg.norm(Ma - Mn)), nonzero_vector=bool(np.any(np.abs(F) > 0)),
                total_error=abs((case.intended_total or 0.0) - computed))


# ==============================================================================
# 9. TEMPERATURE VERIFICATION
# ==============================================================================
def axial_support(model, node_id, axis):
    n = model.nodes[node_id]
    return all(n.restraints[k] for k in range(3) if abs(axis[k]) > 1e-9)


def member_restraint_state(model, m):
    """'FREE' | 'PARTIAL' | 'FULL' from supports and connectivity (no stiffness analysis needed)."""
    deg = lambda n: sum(1 for mm in model.members.values() if n in (mm.i, mm.j))
    si, sj = axial_support(model, m.i, m.axes[0]), axial_support(model, m.j, m.axes[0])
    if si and sj:
        return "FULL"
    if si or sj:
        return "FREE" if deg(m.j if si else m.i) == 1 else "PARTIAL"
    return "FREE" if deg(m.i) == 1 and deg(m.j) == 1 else "PARTIAL"


RESTRAINT_TEXT = {"FULL": "fully restrained (axially, between supports)",
                  "FREE": "free thermal expansion (no restraint)",
                  "PARTIAL": "partially restrained by the frame (indeterminate until analysed)"}


def temperature_rows(model, case):
    rows = []
    for tl in (l for l in case.loads if isinstance(l, TemperatureLoad)):
        for mid in tl.member_ids:
            m = model.members[mid]
            p = member_props(model, m)
            alpha = thermal_alpha(model, m, tl)
            eps = alpha * tl.delta_T
            state = member_restraint_state(model, m)
            rows.append(dict(member=mid, ref_T=tl.reference_T, dT=tl.delta_T, material=p["mat"]["name"],
                             alpha=alpha, eps=eps, length=m.length, dL=eps * m.length, EA=p["EA"], state=state,
                             N=(-p["EA"] * eps if state == "FULL" else (0.0 if state == "FREE" else None))))
    return rows


# ==============================================================================
# 10. LOAD COMBINATIONS  (NSCP-style; factors NOT verified against the printed code)
# ==============================================================================
NSCP_STATUS = ("Transcribed in the pattern of NSCP 2015 sec. 203.3.1 (LRFD) / 203.4.1 (ASD), which follow ASCE 7-10. "
               "NOT verified against the printed code - check every factor (especially E, T and the ASD wind/seismic "
               "factors) before design use.")
COMBO_TEMPLATES = [
    ("LRFD", "1.4D", {"D": 1.4}, "203.3.1 (1)"),
    ("LRFD", "1.2D + 1.6L", {"D": 1.2, "L": 1.6}, "203.3.1 (2)"),
    ("LRFD", "1.2D + 1.0W + 1.0L", {"D": 1.2, "W": 1.0, "L": 1.0}, "203.3.1 (4)"),
    ("LRFD", "1.2D + 1.0E + 1.0L", {"D": 1.2, "E": 1.0, "L": 1.0}, "203.3.1 (5)"),
    ("LRFD", "0.9D + 1.0W", {"D": 0.9, "W": 1.0}, "203.3.1 (6)"),
    ("LRFD", "0.9D + 1.0E", {"D": 0.9, "E": 1.0}, "203.3.1 (7)"),
    ("LRFD", "1.2D + 1.2T + 1.6L", {"D": 1.2, "T": 1.2, "L": 1.6}, "203.3.1 (2), 1.2(D+F+T) term"),
    ("ASD", "D", {"D": 1.0}, "203.4.1 (1)"),
    ("ASD", "D + L", {"D": 1.0, "L": 1.0}, "203.4.1 (2)"),
    ("ASD", "D + 0.6W", {"D": 1.0, "W": 0.6}, "203.4.1 (5)"),
    ("ASD", "D + 0.7E", {"D": 1.0, "E": 0.7}, "203.4.1 (5)"),
    ("ASD", "D + 0.75L + 0.75(0.6W)", {"D": 1.0, "L": 0.75, "W": 0.45}, "203.4.1 (6)"),
    ("ASD", "0.6D + 0.6W", {"D": 0.6, "W": 0.6}, "203.4.1 (7)"),
    ("ASD", "0.6D + 0.7E", {"D": 0.6, "E": 0.7}, "203.4.1 (8)"),
    ("ASD", "D + L + T", {"D": 1.0, "L": 1.0, "T": 1.0}, "203.4.1 (2), T term"),
    ("ASD", "D + 0.75L + 0.75T", {"D": 1.0, "L": 0.75, "T": 0.75}, "203.4.1 (4), 0.75(L+T) term"),
]


def generate_combinations(model):
    by_cat = {}
    for c in model.load_cases.values():
        by_cat.setdefault(c.category, []).append(c)
    combos, counter = [], {"LRFD": 0, "ASD": 0}
    for method, text, fac, prov in COMBO_TEMPLATES:
        if any(cat not in by_cat for cat in fac):                  # not applicable to this model
            continue
        split = [cat for cat in fac if cat in ("W", "E")]           # one lateral case at a time
        options = [[(c,) for c in by_cat[split[0]]]] if split else [[()]]
        for opt in options[0]:
            factors = {}
            for cat, f in fac.items():
                for c in (by_cat[cat] if cat not in split else opt):
                    factors[c.id] = f
            counter[method] += 1
            suffix = f" [{opt[0].name}]" if opt else ""
            combos.append(LoadCombination(len(combos) + 1, f"{method}-{counter[method]}: {text}{suffix}", method,
                                          factors, f"NSCP 2015 {prov} (unverified)", verified=False))
    return combos


# ==============================================================================
# 11. CHECKS
# ==============================================================================
def check_model(model, us):
    out = []
    add = lambda n, ok, d="": out.append((n, bool(ok), d))
    nn, nm = len(model.nodes), len(model.members)
    add("8 nodes and 12 members (cube model)", nn == 8 and nm == 12, f"{nn} nodes, {nm} members")
    add("Node 1 at global origin", np.allclose(model.nodes[1].xyz, 0))
    bad = [m.id for m in model.members.values() if not math.isclose(m.length, model.cube_size, rel_tol=1e-9)]
    add("All member lengths equal the cube edge", not bad, f"mismatch: {bad}" if bad else us.fmt("length", model.cube_size, 4))
    total = 6 * nn
    restr = sum(sum(n.restraints) for n in model.nodes.values())
    add("DOF numbering is 1..6*nodes without gaps",
        sorted(d for n in model.nodes.values() for d in n.dofs) == list(range(1, total + 1)))
    add("DOF counts (total / restrained / free)", restr > 0, f"{total} / {restr} / {total - restr}")
    ok = True
    for m in model.members.values():
        ok &= np.allclose(m.axes @ m.axes.T, np.eye(3), atol=1e-12) and math.isclose(np.linalg.det(m.axes), 1.0, abs_tol=1e-12)
    add("Local axes orthonormal and right-handed", ok)
    tors = [m.id for m in model.members.values() if "Mx" in m.releases["i"] and "Mx" in m.releases["j"]]
    add("No member has torsion (Mx) released at both ends", not tors, f"members: {tors}" if tors else "")
    props_ok, G_ok, x_ok = True, True, True
    for m in model.members.values():
        p = member_props(model, m)
        props_ok &= all(p[k] > 0 for k in ("A", "Iz", "Iy", "J", "E", "G", "gamma", "alpha"))
        G_ok &= abs(p["G"] - p["E"] / (2 * (1 + p["mat"]["nu"]))) / p["G"] < 0.01
        direct = us.out("area", p["A"]) * us.out("modulus", p["E"]) / us.out("length", m.length)
        x_ok &= math.isclose(direct * us.ea_over_l_factor, us.out("stiffness", p["EA_L"]), rel_tol=1e-12)
    add("Section/material properties retrieved and positive", props_ok)
    add("G consistent with E/(2(1+nu)) within 1 %", G_ok)
    add(f"EA/L identical when computed in {us.name} display units", x_ok)
    add("Unit conversion round-trip for every quantity",
        all(math.isclose(us.inn(q, us.out(q, 123.456)), 123.456, rel_tol=1e-12) for q in us.table))
    for c in model.load_cases.values():
        v = validate_case(model, c)
        add(f"LC{c.id} {c.name}: load total and force/moment equilibrium",
            v["total_error"] < 1e-6 and v["force_error"] < 1e-6 and v["moment_error"] < 1e-6,
            f"force err {us.out('force', v['force_error']):.6f} {us.label('force')}")
    tv = [validate_case(model, c) for c in model.load_cases.values() if c.category == "T"]
    add("Temperature loads: non-empty vector, zero net force", all(v["nonzero_vector"] and v["force_error"] < 1e-6 for v in tv))
    refs_ok = all(cid in model.load_cases for c in model.combinations for cid in c.factors)
    add("All load combinations reference existing load cases", refs_ok, f"{len(model.combinations)} combinations")
    unv = sorted({m.section_id for m in model.members.values() if not model.sections.get(m.section_id).verified})
    if unv:
        add("Section properties verified against the AISC database", False, "UNVERIFIED sections in use: " + ", ".join(unv))
    add("NSCP combination factors verified against the printed code", False, "NOT verified - see report")
    return out


# ==============================================================================
# 12. EXCEL (input AND output): export, verify, read back
# ==============================================================================
HEAD_FONT = Font(name="Arial", size=10, bold=True, color="FFFFFF")
BODY_FONT = Font(name="Arial", size=10)
HEAD_FILL = PatternFill("solid", start_color="1F4E78")
HIT_FILL = PatternFill("solid", start_color="FCE4D6")
WARN_FILL = PatternFill("solid", start_color="FFF2CC")


def clean(v):
    if isinstance(v, (float, np.floating)):
        return round(float(v), 10) + 0.0
    if isinstance(v, np.integer):
        return int(v)
    return v


def make_sheet(wb, title, headers, rows, widths=None):
    ws = wb.create_sheet(title)
    ws.append(headers)
    for r in rows:
        ws.append([clean(v) for v in r])
    for row in ws.iter_rows():
        for c in row:
            c.font = BODY_FONT
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for c in ws[1]:
        c.font, c.fill = HEAD_FONT, HEAD_FILL
    for k in range(1, len(headers) + 1):
        ws.column_dimensions[get_column_letter(k)].width = widths[k - 1] if widths and k - 1 < len(widths) else 16
    ws.freeze_panes = "A2"
    return ws


def export_workbook(model, us, path, project=None):
    L_ = us.label
    wb = Workbook()
    wb.remove(wb.active)
    nn = len(model.nodes)

    rows = [["Selected unit system", us.name, "", ""], ["Description", us.description, "", ""],
            ["Internal storage", "SI base units (m, N, Pa); converted only for output", "", ""], ["", "", "", ""]]
    rows += [[q, u.label, u.factor, QUANTITY_USE[q]] for q, u in us.table.items()]
    make_sheet(wb, "Unit Settings", ["Quantity / Item", "Display unit / value", "Factor (internal -> display)", "Used for"],
               rows, [26, 48, 26, 60])

    proj = {k: "" for k in PROJECT_FIELDS}
    proj.update({k: str(v) for k, v in (project or {}).items() if k in PROJECT_FIELDS and v is not None})
    make_sheet(wb, "Project", ["Field", "Value"], [[k, proj[k]] for k in PROJECT_FIELDS], [24, 60])

    make_sheet(wb, "Nodes", ["Node ID", f"X ({L_('length')})", f"Y ({L_('length')}) vertical", f"Z ({L_('length')})"],
               [[n.id, *(us.out("length", c) for c in n.xyz)] for n in model.nodes.values()])

    def idx(col, ref):
        return f"INDEX(Nodes!${col}$2:${col}${nn + 1},MATCH({ref},Nodes!$A$2:$A${nn + 1},0))"
    rows = []
    for r, m in enumerate(model.members.values(), start=2):
        fml = "=SQRT(" + "+".join(f"({idx(c, f'D{r}')}-{idx(c, f'C{r}')})^2" for c in "BCD") + ")"
        rows.append([m.id, m.category, m.i, m.j, fml])
    make_sheet(wb, "Member Incidences", ["Member ID", "Category", "Start node (i)", "End node (j)", f"Length ({L_('length')})"], rows)

    rows = [[n.id, n.support, *["Restrained" if r else "Free" for r in n.restraints], f"{n.dofs[0]}-{n.dofs[-1]}",
             ", ".join(str(d) for d, r in zip(n.dofs, n.restraints) if r)] for n in model.nodes.values() if n.support]
    make_sheet(wb, "Supports", ["Node ID", "Support type", *DOF_NAMES, "Node DOF range", "Restrained DOF numbers"],
               rows, [10, 14] + [13] * 6 + [16, 22])

    rows = []
    for n in model.nodes.values():
        for k in range(6):
            rows.append([n.id, n.dofs[k], DOF_NAMES[k], "Translation" if k < 3 else "Rotation", DOF_DESC[k],
                         "Restrained" if n.restraints[k] else "Free",
                         f"Nodal support: {n.support}" if n.restraints[k] else "-"])
    ws = make_sheet(wb, "Degrees of Freedom", ["Node ID", "DOF number", "DOF", "Type", "Global direction", "Status", "Cause"],
                    rows, [10, 12, 8, 13, 36, 13, 24, 4, 20, 10])
    last = len(rows) + 1
    for r, (lab, fml) in enumerate([("Total DOFs", f"=COUNTA(B2:B{last})"),
                                    ("Restrained DOFs", f'=COUNTIF(F2:F{last},"Restrained")'),
                                    ("Free DOFs", f'=COUNTIF(F2:F{last},"Free")')], start=1):
        ws.cell(r, 9, lab).font = Font(name="Arial", size=10, bold=True)
        ws.cell(r, 10, fml).font = BODY_FONT

    ws = make_sheet(wb, "Beta Angles", ["Member ID", "Category", "Beta (deg)"],
                    [[m.id, m.category, m.beta_deg] for m in model.members.values()], [12, 14, 12, 4, 70])
    ws["E1"], ws["E2"] = "Convention", "Right-hand rotation of local y and z about local x, on top of the reference orientation."
    ws["E1"].font = Font(name="Arial", size=10, bold=True)
    ws["E2"].font = BODY_FONT

    hdr = ["Member ID", "Category", "Beta (deg)"] + [f"local {a} -> global {g}" for a in "xyz" for g in "XYZ"] + ["Reference rule"]
    make_sheet(wb, "Local Axes", hdr, [[m.id, m.category, m.beta_deg, *m.axes.flatten(), m.axes_rule]
                                       for m in model.members.values()], [11, 12, 10] + [11] * 9 + [58])

    rows = []
    for m in model.members.values():
        for end in ("i", "j"):
            rel = m.releases[end]
            dofs = ", ".join(f"{k} = member DOF {member_dof_number(end, k)}" for k in ("Mx", "Mz") if k in rel)
            rows.append([m.id, end, m.i if end == "i" else m.j, "Released" if "Mx" in rel else "Fixed",
                         "Released" if "Mz" in rel else "Fixed", dofs or "-",
                         "Member-end release (local axes) - NOT a nodal support" if rel else "-"])
    ws = make_sheet(wb, "Member-End Releases", ["Member ID", "End", "Node", "Mx (torsion, about local x)",
                                                "Mz (bending, about local z)", "Released local member DOF", "Note"],
                    rows, [11, 8, 8, 22, 22, 36, 48])
    for row in ws.iter_rows(min_row=2, min_col=4, max_col=5):
        for c in row:
            if c.value == "Released":
                c.fill = HIT_FILL


    rows = [[mt["id"], mt["name"], mt["grade"], mt["standard"], us.out("modulus", mt["E"]), us.out("modulus", mt["G"]),
             mt["nu"], us.out("stress", mt["Fy"]), us.out("stress", mt["Fu"]), us.out("density", mt["gamma"]),
             us.out("alpha", mt["alpha"]), mt["source"]] for mt in model.materials]
    make_sheet(wb, "Material Library",
               ["Material ID", "Name", "Grade", "Standard", f"E ({L_('modulus')})", f"G ({L_('modulus')})", "Poisson ratio",
                f"Fy ({L_('stress')})", f"Fu ({L_('stress')})", f"Unit weight ({L_('density')})",
                f"Thermal coeff alpha ({L_('alpha')})", "Source"], rows, [13, 14, 12, 18, 12, 12, 10, 12, 12, 14, 18, 60])

    o = lambda q, v: None if v is None else us.out(q, v)
    rows = [[s.id, s.name, s.shape, s.status, o("dim", s.d), o("dim", s.bf), o("dim", s.tw), o("dim", s.tf),
             us.out("area", s.A), us.out("inertia", s.Iz), us.out("inertia", s.Iy), us.out("inertia", s.J), s.source]
            for s in model.sections]
    ws = make_sheet(wb, "Section Library",
                    ["Section ID", "Name", "Shape", "Status", f"d ({L_('dim')})", f"bf ({L_('dim')})", f"tw ({L_('dim')})",
                     f"tf ({L_('dim')})", f"A ({L_('area')})", f"Iz strong ({L_('inertia')})", f"Iy weak ({L_('inertia')})",
                     f"J ({L_('inertia')})", "Source"], rows, [12, 32, 14, 24, 10, 10, 10, 10, 13, 16, 16, 14, 60])
    for row in ws.iter_rows(min_row=2, min_col=4, max_col=4):
        for c in row:
            if not c.value.startswith("AISC"):
                c.fill = WARN_FILL

    rows = []
    for m in model.members.values():
        p = member_props(model, m)
        rows.append([m.id, m.category, m.section_id, p["sec"].name, p["sec"].status, m.material_id, p["mat"]["name"],
                     us.out("length", m.length), us.out("area", p["A"]), us.out("inertia", p["Iz"]),
                     us.out("inertia", p["Iy"]), us.out("inertia", p["J"]), us.out("modulus", p["E"]),
                     us.out("modulus", p["G"]), us.out("stiffness", p["EA_L"]), us.out("moment", p["EIz4_L"])])
    ws = make_sheet(wb, "Member Properties",
                    ["Member ID", "Category", "Section ID", "Section name", "Section status", "Material ID", "Material",
                     f"Length ({L_('length')})", f"A ({L_('area')})", f"Iz ({L_('inertia')})", f"Iy ({L_('inertia')})",
                     f"J ({L_('inertia')})", f"E ({L_('modulus')})", f"G ({L_('modulus')})", f"EA/L ({L_('stiffness')})",
                     f"4EIz/L ({L_('moment')}/rad)"], rows, [10, 12, 12, 32, 24, 12, 12, 12, 12, 14, 14, 12, 11, 11, 14, 16])
    for row in ws.iter_rows(min_row=2, min_col=5, max_col=5):
        for c in row:
            if not c.value.startswith("AISC"):
                c.fill = WARN_FILL

    # ---- Rev. 3 load sheets --------------------------------------------------------------------
    rows = []
    for c in model.load_cases.values():
        sw = c.self_weight
        rows.append([c.id, c.name, c.category, CATEGORY_NAMES[c.category], c.type_label, c.description,
                     "Yes" if sw else "No", sw.direction if sw else "-", sw.factor if sw else "-",
                     us.out("force", c.intended_total) if c.intended_total else 0.0, c.sign_note])
    make_sheet(wb, "Load Cases", ["Load case", "Name", "Combo category", "Category name", "Type", "Description",
                                  "Self-weight", "SW direction", "SW direction factor",
                                  f"Intended total ({L_('force')})", "Sign convention"],
               rows, [10, 26, 10, 14, 18, 60, 10, 10, 12, 16, 50])

    rows = []
    for c in model.load_cases.values():
        for l in c.loads:
            if isinstance(l, NodalLoad):
                rows.append([c.id, l.node_id, *(us.out("force", v) for v in l.force), *(us.out("moment", v) for v in l.moment)])
    make_sheet(wb, "Nodal Loads", ["Load case", "Node", f"FX ({L_('force')})", f"FY ({L_('force')})", f"FZ ({L_('force')})",
                                   f"MX ({L_('moment')})", f"MY ({L_('moment')})", f"MZ ({L_('moment')})"], rows)


    rows = []
    for c in model.load_cases.values():
        for l in member_loads_of(model, c):
            if isinstance(l, MemberDistributedLoad):
                m = model.members[l.member_id]
                rows.append([c.id, l.member_id, "Self-weight" if (c.self_weight and l in selfweight_loads(model, c.self_weight))
                                                  else "Uniform",
                             l.direction, l.factor, us.out("lineload", l.magnitude), L_("lineload"), "-",
                             us.out("force", l.magnitude * m.length)])
            elif isinstance(l, MemberPointLoad):
                m = model.members[l.member_id]
                rows.append([c.id, l.member_id, "Point", l.direction, l.factor, us.out("force", l.magnitude), L_("force"),
                             l.location, us.out("force", l.magnitude)])
    make_sheet(wb, "Member Loads", ["Load case", "Member", "Type", "Global direction", "Direction factor", "Magnitude", "Unit",
                                    "Location (fraction of L from i)", f"Total ({L_('force')})"], rows)

    rows = []
    for c in model.load_cases.values():
        for r in temperature_rows(model, c):
            rows.append([c.id, r["member"], "not defined" if r["ref_T"] is None else us.out("temperature", r["ref_T"]),
                         us.out("temperature", r["dT"]), r["material"], us.out("alpha", r["alpha"]), r["eps"],
                         us.out("length", r["length"]), us.out("dim", r["dL"]), us.out("force", r["EA"]),
                         RESTRAINT_TEXT[r["state"]],
                         "Indeterminate" if r["N"] is None else us.out("force", r["N"])])
    make_sheet(wb, "Temperature Loads",
               ["Load case", "Member", f"Reference T ({L_('temperature')})", f"dT ({L_('temperature')})", "Material",
                f"alpha ({L_('alpha')})", "Thermal strain eps = alpha*dT (-)", f"Length ({L_('length')})",
                f"Free expansion dL ({L_('dim')})", f"EA ({L_('force')})", "Restraint state",
                f"Fully-restrained force N=-EA*eps ({L_('force')}, - = compression)"], rows,
               [10, 9, 14, 12, 14, 16, 22, 12, 16, 14, 44, 26])

    rows = [[d.id, d.name, d.master_node, ", ".join(f"N{n}" for n in d.constrained_nodes), us.out("length", d.level_y),
             ", ".join(d.dofs), ", ".join(x for x in DOF_NAMES if x not in d.dofs), len(diaphragm_equations(model, d))]
            for d in model.diaphragms]
    make_sheet(wb, "Diaphragms", ["ID", "Name", "Master node", "Constrained nodes", f"Level Y ({L_('length')})",
                                  "Constrained DOFs", "Free DOFs", "Equations"], rows, [6, 20, 12, 22, 14, 18, 18, 10])
    rows = [[d.id, k, e["slave"], e["dof"], e["text"]] for d in model.diaphragms
            for k, e in enumerate(diaphragm_equations(model, d), start=1)]
    make_sheet(wb, "Diaphragm Equations", ["Diaphragm", "Eq #", "Slave node", "DOF", "Constraint equation"], rows,
               [10, 8, 11, 8, 60])

    rows = []
    for c in model.load_cases.values():
        v = validate_case(model, c)
        rows.append([c.id, c.name, us.out("force", v["intended"] or 0.0), len(v["nodes"]), len(v["members"]),
                     us.out("force", v["per_node"]) if v["per_node"] is not None else "-", us.out("force", v["computed"]),
                     us.out("force", v["force_error"]), us.out("moment", v["moment_error"]),
                     "Yes" if v["nonzero_vector"] else "No"])
    make_sheet(wb, "Load Validation", ["Load case", "Name", f"Intended total ({L_('force')})", "Loaded nodes",
                                       "Loaded members", f"Load / node ({L_('force')})", f"Computed total ({L_('force')})",
                                       f"Force equilibrium error ({L_('force')})", f"Moment equilibrium error ({L_('moment')})",
                                       "Non-empty load vector"], rows, [10, 26, 18, 12, 14, 16, 18, 22, 24, 14])

    ids = list(model.load_cases)
    rows = [[c.id, c.name, c.method, c.provision, "No" if not c.verified else "Yes", *[c.factors.get(i, 0.0) for i in ids]]
            for c in model.combinations]
    make_sheet(wb, "Load Combinations", ["ID", "Name", "Method", "Provision", "Verified vs printed code",
                                         *[f"LC{i} factor" for i in ids]], rows, [6, 52, 8, 44, 14] + [10] * len(ids))

    rows = [[n, "PASS" if ok else "ATTENTION", d] for n, ok, d in check_model(model, us)]
    make_sheet(wb, "Checks", ["Check", "Result", "Detail"], rows, [66, 12, 60])
    wb.save(path)


def verify_workbook(model, us, path, project=None):
    """Read the saved workbook back and compare it with the Python model."""
    wb = load_workbook(path)
    errs = []
    need = ["Unit Settings", "Nodes", "Member Incidences", "Supports", "Degrees of Freedom", "Beta Angles", "Local Axes",
            "Member-End Releases", "Material Library", "Section Library", "Member Properties", "Load Cases", "Nodal Loads",
            "Member Loads", "Temperature Loads", "Diaphragms", "Diaphragm Equations", "Load Validation",
            "Load Combinations", "Checks"]
    for s in need:
        if s not in wb.sheetnames:
            errs.append(f"missing sheet {s}")
    if errs:
        return errs
    if wb["Unit Settings"]["B2"].value != us.name:
        errs.append("unit system name mismatch")
    if project is not None:
        if "Project" not in wb.sheetnames:
            errs.append("missing sheet Project")
        else:
            want = {k: ("" if project.get(k) is None else str(project.get(k))) for k in PROJECT_FIELDS}
            got = {r[0]: ("" if r[1] is None else str(r[1]))
                   for r in wb["Project"].iter_rows(min_row=2, max_col=2, values_only=True) if r[0]}
            for k in PROJECT_FIELDS:
                if got.get(k, "") != want[k]:
                    errs.append(f"project field '{k}' mismatch")
    for row in wb["Nodes"].iter_rows(min_row=2, values_only=True):
        for v, c in zip(row[1:4], model.nodes[row[0]].xyz):
            if not math.isclose(v, us.out("length", c), rel_tol=1e-9, abs_tol=1e-9):
                errs.append(f"node {row[0]} coordinate mismatch")
    inc = {r[0]: r for r in wb["Member Incidences"].iter_rows(min_row=2, values_only=True)}
    for m in model.members.values():
        if tuple(inc[m.id][1:4]) != (m.category, m.i, m.j):
            errs.append(f"member {m.id} incidence mismatch")
    dof_rows = [r for r in wb["Degrees of Freedom"].iter_rows(min_row=2, max_col=7, values_only=True) if r[0] is not None]
    if len(dof_rows) != 6 * len(model.nodes):
        errs.append("DOF row count mismatch")
    if sum(1 for r in dof_rows if r[5] == "Restrained") != sum(sum(n.restraints) for n in model.nodes.values()):
        errs.append("restrained DOF count mismatch")
    for r in wb["Beta Angles"].iter_rows(min_row=2, max_col=3, values_only=True):
        if r[0] is not None and not math.isclose(r[2], model.members[r[0]].beta_deg, abs_tol=1e-9):
            errs.append(f"beta mismatch member {r[0]}")
    for r in wb["Local Axes"].iter_rows(min_row=2, max_col=12, values_only=True):
        if not np.allclose(np.array(r[3:12], float).reshape(3, 3), model.members[r[0]].axes, atol=1e-9):
            errs.append(f"local axes mismatch member {r[0]}")
    for r in wb["Member-End Releases"].iter_rows(min_row=2, max_col=5, values_only=True):
        rel = model.members[r[0]].releases[r[1]]
        if (r[3] == "Released") != ("Mx" in rel) or (r[4] == "Released") != ("Mz" in rel):
            errs.append(f"release mismatch member {r[0]} end {r[1]}")
    for r in wb["Member Properties"].iter_rows(min_row=2, max_col=8, values_only=True):
        m = model.members[r[0]]
        if (r[1], r[2], r[5]) != (m.category, m.section_id, m.material_id):
            errs.append(f"member property mapping mismatch {m.id}")
    if wb["Load Cases"].max_row - 1 != len(model.load_cases):
        errs.append("load case count mismatch")
    if wb["Load Combinations"].max_row - 1 != len(model.combinations):
        errs.append("load combination count mismatch")
    for r in wb["Nodal Loads"].iter_rows(min_row=2, max_col=8, values_only=True):
        ld = next(l for l in model.load_cases[r[0]].loads if isinstance(l, NodalLoad) and l.node_id == r[1])
        if not np.allclose(r[2:5], [us.out("force", v) for v in ld.force], atol=1e-8):
            errs.append(f"nodal load mismatch LC{r[0]} N{r[1]}")
    return errs


def read_inputs_workbook(path):
    """Build ModelInputs (+ the workbook's unit system) from a workbook written by export_workbook."""
    wb = load_workbook(path)
    for s in ("Unit Settings", "Nodes", "Member Incidences", "Supports", "Beta Angles", "Member-End Releases",
              "Member Properties", "Material Library", "Section Library"):
        if s not in wb.sheetnames:
            raise ValueError(f"Input workbook lacks the '{s}' sheet")
    name = wb["Unit Settings"]["B2"].value
    if name not in UNIT_SYSTEMS:
        raise ValueError(f"Unit Settings!B2 must be one of {list(UNIT_SYSTEMS)}, found '{name}'")
    us = UNIT_SYSTEMS[name]
    rows = lambda sheet, **kw: [r for r in wb[sheet].iter_rows(min_row=2, values_only=True, **kw) if r[0] is not None]

    nodes = {int(r[0]): tuple(us.inn("length", float(v)) for v in r[1:4]) for r in rows("Nodes")}
    members, cats = {}, {}
    for r in rows("Member Incidences"):
        members[int(r[0])] = (int(r[2]), int(r[3]))
        cats[int(r[0])] = r[1]
    supports = {int(r[0]): r[1] for r in rows("Supports")}
    beta = {int(r[0]): float(r[2]) for r in rows("Beta Angles")}
    rel = {}
    for r in rows("Member-End Releases"):
        moms = tuple(k for k, flag in (("Mx", r[3]), ("Mz", r[4])) if flag == "Released")
        if moms:
            rel[(int(r[0]), r[1])] = moms
    assign = {int(r[0]): (r[2], r[5]) for r in rows("Member Properties")}

    mats = MaterialLibrary()
    for r in rows("Material Library"):
        mats.add(id=r[0], name=r[1], grade=r[2], standard=r[3], E=us.inn("modulus", r[4]), G=us.inn("modulus", r[5]),
                 nu=float(r[6]), Fy=us.inn("stress", r[7]), Fu=us.inn("stress", r[8]), gamma=us.inn("density", r[9]),
                 alpha=us.inn("alpha", r[10]), source=r[11] or "")
    secs = SectionLibrary()
    i = lambda q, v: None if v is None else us.inn(q, float(v))
    for r in rows("Section Library"):
        secs.add(Section(r[0], r[1], r[2], r[3], r[12] or "", us.inn("area", r[8]), us.inn("inertia", r[9]),
                         us.inn("inertia", r[10]), us.inn("inertia", r[11]), i("dim", r[4]), i("dim", r[5]),
                         i("dim", r[6]), i("dim", r[7])))
    project = {k: "" for k in PROJECT_FIELDS}
    if "Project" in wb.sheetnames:                      # older workbooks have no Project sheet
        for r in rows("Project"):
            if r[0] in project:
                project[r[0]] = "" if r[1] is None else str(r[1])
    return ModelInputs(nodes, members, cats, supports, beta, rel, assign, secs, mats, project), us


# ==============================================================================
# 13. VIEWER: glyphs (authoritative load data -> drawing), structure drawing, pages
# ==============================================================================
CAT_COLORS = {"Column": "#1b7f5c", "Roof Beam": "#c2571a", "Tie Beam": "#2a6fb0"}
AXIS_COLORS = ("#d62728", "#2ca02c", "#1f4fd8")
LOAD_COLORS = {"D": "#4b5d73", "L": "#00897b", "W": "#7b3fb3", "E": "#c2185b", "T": "#e5372b"}
BAND_ALPHA = 0.30              # distributed-load band opacity (tuned in one place)
SELF_WEIGHT_ALPHA = 0.18       # self-weight bands every member, so lighter
ARROW_SPACING_M = 0.33         # distance between distributed-load arrows (density independent of length)

# Drawing layers (dashboard Layers tab / load-page check boxes).  default_layers() gives the starting state.
LAYER_NAMES = {
    "members": "Members",
    "member_labels": "Member labels",
    "material_labels": "Material labels",
    "section_labels": "Section labels",
    "nodes": "Nodes",
    "node_labels": "Node labels",
    "supports": "Supports",
    "local_axes": "Local axes",
    "releases": "Member-end releases",
    "dof_labels": "DOF numbers and support DOFs",
    "global_axes": "Global axes",
    "diaphragm": "Diaphragm",
    "loads": "Loads",
}


def default_layers(mode="full"):
    """Initial layer visibility.  'full' = structure page; 'loads' = clean base for the load pages."""
    on = {k: True for k in LAYER_NAMES}
    on.update(material_labels=False, section_labels=False)      # opt-in labels (as in the reference solver)
    if mode == "loads":
        on.update(local_axes=False, releases=False, dof_labels=False)
    else:
        on.update(diaphragm=False, loads=False)          # these two only exist on the load pages
    return on


@dataclass
class Glyph:
    kind: str                  # "nodal" | "udl" | "point" | "temp"
    case_id: int
    category: str
    factor: float = 1.0        # combination factor (1.0 for a plain load case)
    member_id: int = None
    node_id: int = None
    vec: np.ndarray = None     # SI signed vector: N (nodal, point) or N/m (udl)
    moment: np.ndarray = None
    loc: float = None
    dT: float = None
    members: tuple = ()
    selfweight: bool = False


def case_glyphs(model, case, factor=1.0):
    g = []
    for l in case.loads:
        if isinstance(l, NodalLoad):
            g.append(Glyph("nodal", case.id, case.category, factor, node_id=l.node_id, vec=factor * l.force,
                           moment=factor * l.moment))
        elif isinstance(l, MemberDistributedLoad):
            g.append(Glyph("udl", case.id, case.category, factor, member_id=l.member_id, vec=factor * l.vec))
        elif isinstance(l, MemberPointLoad):
            g.append(Glyph("point", case.id, case.category, factor, member_id=l.member_id, vec=factor * l.vec, loc=l.location))
        elif isinstance(l, TemperatureLoad):
            g.append(Glyph("temp", case.id, case.category, factor, dT=factor * l.delta_T, members=tuple(l.member_ids)))
    if case.self_weight:
        for l in selfweight_loads(model, case.self_weight):
            g.append(Glyph("udl", case.id, case.category, factor, member_id=l.member_id, vec=factor * l.vec, selfweight=True))
    return g


def page_list(model):
    return ([("structure", None)] + [("case", i) for i in model.load_cases] +
            [("combo", c.id) for c in model.combinations])


def page_glyphs(model, page):
    kind, pid = page
    if kind == "case":
        return case_glyphs(model, model.load_cases[pid])
    if kind == "combo":
        combo = next(c for c in model.combinations if c.id == pid)
        out = []
        for cid, f in combo.factors.items():
            out += case_glyphs(model, model.load_cases[cid], f)
        return out
    return []


def dir_label(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v)
    if n == 0:
        return "0"
    u = v / n
    for k, a in enumerate("XYZ"):
        if abs(abs(u[k]) - 1) < 1e-9:
            return ("+" if u[k] > 0 else "-") + a
    return "(%.2f,%.2f,%.2f)" % tuple(u)


def set_grid(ax, on):
    """Grid + shaded panes together.  (Axes3D.grid forces visible=True when any kwarg is passed.)"""
    ax.grid(bool(on))
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        try:
            axis.pane.set_visible(bool(on))
        except Exception:
            pass


def P(v):
    """Structural (X,Y,Z) -> Matplotlib (Z,X,Y): keeps Y vertical and the system right-handed."""
    v = np.asarray(v, float)
    return np.array([v[2], v[0], v[1]])


def draw_structure(ax, model, us, mode="full", grid=True, layers=None):
    """mode 'full': beta labels; mode 'loads': clean base for load drawings.
    layers: optional {layer key: bool} (see LAYER_NAMES); missing keys use default_layers(mode)."""
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    layers = {**default_layers(mode), **(layers or {})}
    f = us.unit("length").factor
    Lc = model.cube_size * f
    ctr = np.array([Lc / 2.0] * 3)
    full = mode == "full"
    for m in model.members.values():
        a, b = model.nodes[m.i].xyz * f, model.nodes[m.j].xyz * f
        if layers["members"]:
            ax.plot(*zip(P(a), P(b)), color=CAT_COLORS[m.category], lw=2.8 if full else 2.2, zorder=2)
        label_parts = []
        if layers["member_labels"]:
            label_parts.append(f"M{m.id}\n\u03b2={m.beta_deg:g}\u00b0" if full else f"M{m.id}")
        if layers["section_labels"]:
            label_parts.append(m.section_id)
        if layers["material_labels"]:
            label_parts.append(m.material_id)
        if label_parts:
            txt = "\n".join(label_parts)
            ax.text(*P((a + b) / 2 + (0 if full else np.array([0, 0.0, 0]))), txt, fontsize=8 if full else 7,
                    fontweight="bold", ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=CAT_COLORS[m.category], alpha=0.9))
        if layers["local_axes"]:
            o, al = a + 0.22 * (b - a), 0.12 * Lc
            for vec, col, nm in zip(m.axes, AXIS_COLORS, "xyz"):
                ax.quiver(*P(o), *P(vec * al), color=col, linewidth=1.5, arrow_length_ratio=0.35)
                ax.text(*P(o + vec * al * 1.4), nm, color=col, fontsize=7, fontweight="bold")
        if layers["releases"]:
            for end in ("i", "j"):
                rel = m.releases[end]
                if not rel:
                    continue
                pt = a + (0.09 if end == "i" else 0.91) * (b - a)
                mk = "s" if len(rel) == 2 else ("o" if "Mz" in rel else "D")
                ax.scatter(*P(pt), marker=mk, s=80, facecolor="white", edgecolor="black", linewidth=1.8, depthshade=False, zorder=10)
                ax.text(*P(pt + m.axes[1] * 0.07 * Lc), "+".join(sorted(rel)), fontsize=7, ha="center", va="center",
                        bbox=dict(boxstyle="round,pad=0.1", fc="#fff2cc", ec="none", alpha=0.9))
    s = 0.05 * Lc
    for n in model.nodes.values():
        p = n.xyz * f
        if layers["nodes"]:
            ax.scatter(*P(p), color="#222222", s=32, depthshade=False, zorder=8)
        if layers["node_labels"]:
            top = p[1] > ctr[1]
            off = 0.12 * (p - ctr)
            off[1] = 0.07 * Lc if top else -0.19 * Lc
            label = f"N{n.id}" + (f"\nDOF {n.dofs[0]}-{n.dofs[-1]}" if layers["dof_labels"] else "")
            if layers["dof_labels"] and n.support:
                label += "\n" + n.support + ": " + " ".join(d for d, r in zip(DOF_NAMES, n.restraints) if r)
            ax.text(*P(p + off), label, fontsize=8, fontweight="bold", color="#8b0000", ha="center", va="center")
        if layers["supports"] and n.support:
            X, Y, Z = p
            for tri in ([(X, Y, Z), (X - s, Y - 1.5 * s, Z), (X + s, Y - 1.5 * s, Z)],
                        [(X, Y, Z), (X, Y - 1.5 * s, Z - s), (X, Y - 1.5 * s, Z + s)]):
                ax.add_collection3d(Poly3DCollection([[P(v) for v in tri]], facecolors="#9aa0a6", edgecolors="black",
                                                     linewidths=1.2, alpha=0.95))
            for d in ((1.4 * s, 0, 0), (0, 0, 1.4 * s)):
                ax.plot(*zip(P((X - d[0], Y - 1.5 * s, Z - d[2])), P((X + d[0], Y - 1.5 * s, Z + d[2]))), color="black", lw=2)
    if layers["global_axes"]:
        g0, gl = np.array([-0.30 * Lc, 0.0, -0.30 * Lc]), 0.24 * Lc
        for k, (nm, col) in enumerate(zip("XYZ", AXIS_COLORS)):
            v = np.zeros(3)
            v[k] = gl
            ax.quiver(*P(g0), *P(v), color=col, linewidth=3, arrow_length_ratio=0.2)
            ax.text(*P(g0 + v * 1.25), nm, color=col, fontsize=14, fontweight="bold")
        ax.text(*P(g0 + np.array([0, -0.06 * Lc, 0])), "GLOBAL", fontsize=9, fontweight="bold", color="#444444", ha="center")
    lo, hi = -0.38 * Lc, 1.15 * Lc
    ax.set_xlim(lo, hi), ax.set_ylim(lo, hi), ax.set_zlim(lo, hi)
    ax.set_box_aspect((1, 1, 1))
    u = us.label("length")
    ax.set_xlabel(f"Z ({u}) - lateral", labelpad=12)
    ax.set_ylabel(f"X ({u}) - lateral", labelpad=12)
    ax.set_zlabel(f"Y ({u}) - vertical", labelpad=12)
    set_grid(ax, grid)

# ==============================================================================
# 13b. REV. 3 COMPLETION: PLOTS, LOAD VIEWER, EXPORT/VERIFY, CLI
# ==============================================================================
def draw_loads(ax, model, us, page, grid=True, show_band=True, layers=None):
    """Draw a clear schematic of loads. Arrow sizes are visual only, not to scale."""
    layers = {**default_layers("loads"), **(layers or {})}
    draw_structure(ax, model, us, mode="loads", grid=grid, layers=layers)
    glyphs = page_glyphs(model, page) if layers["loads"] else []
    scale = max(model.cube_size, 1.0) * us.unit("length").factor
    if layers["diaphragm"] and model.diaphragms:
        f = us.unit("length").factor
        for d in model.diaphragms:
            pts = [model.nodes[n].xyz * f for n in d.constrained_nodes]
            c = np.mean(pts, axis=0)
            order = sorted(range(len(pts)), key=lambda k: math.atan2(pts[k][2] - c[2], pts[k][0] - c[0]))
            ring = [pts[k] for k in order] + [pts[order[0]]]
            ax.plot(*zip(*[P(p) for p in ring]), color="#7b3fb3", lw=1.3, ls="--", zorder=3)
            mp = model.nodes[d.master_node].xyz * f
            ax.scatter(*P(mp), marker="*", s=170, color="#7b3fb3", edgecolor="black", depthshade=False, zorder=12)
            ax.text(*P(mp + np.array([0.0, 0.08 * scale, 0.0])), f"{d.name} (master N{d.master_node})",
                    color="#7b3fb3", fontsize=7, ha="center")
    # Draw force arrows in structural coordinates, mapped through P().
    for g in glyphs:
        color = LOAD_COLORS.get(g.category, "#c2185b")
        if g.kind == "nodal" and g.node_id in model.nodes:
            p = model.nodes[g.node_id].xyz * us.unit("length").factor
            vec = np.asarray(g.vec if g.vec is not None else np.zeros(3), float)
            if np.linalg.norm(vec) > 0:
                v = vec / np.linalg.norm(vec) * 0.22 * scale
                ax.quiver(*P(p), *P(v), color=color, linewidth=2.5, arrow_length_ratio=.25)
                ax.text(*P(p + v * 1.12), f"N{g.node_id} {dir_label(vec)}", color=color, fontsize=8)
        elif g.kind in ("udl", "point") and g.member_id in model.members:
            m = model.members[g.member_id]
            pi = model.nodes[m.i].xyz * us.unit("length").factor
            pj = model.nodes[m.j].xyz * us.unit("length").factor
            if g.kind == "point":
                loc = 0.5 if g.loc is None else float(g.loc)
                p = pi + loc * (pj - pi)
                vec = np.asarray(g.vec, float)
                if np.linalg.norm(vec):
                    v = vec / np.linalg.norm(vec) * 0.22 * scale
                    ax.quiver(*P(p + v), *P(-v), color=color, linewidth=2.5, arrow_length_ratio=.25)
                    ax.text(*P(p + v * 1.25), f"P M{m.id}", color=color, fontsize=8)
            else:
                vec = np.asarray(g.vec, float)
                if np.linalg.norm(vec):
                    v = vec / np.linalg.norm(vec) * 0.17 * scale
                    # A load band is schematic and intentionally not a force scale.
                    for frac in np.linspace(.12, .88, 5):
                        p = pi + frac * (pj - pi)
                        ax.quiver(*P(p + v), *P(-v), color=color, linewidth=1.4,
                                  arrow_length_ratio=.28, alpha=.9)
                    if show_band:
                        ax.plot(*zip(P(pi + v), P(pj + v)), color=color, lw=2, alpha=.75)
                    ax.text(*P((pi + pj) / 2 + v * 1.5), f"w M{m.id}", color=color, fontsize=8)
        elif g.kind == "temp":
            for mid in g.members:
                if mid not in model.members:
                    continue
                m = model.members[mid]
                pi, pj = model.nodes[m.i].xyz, model.nodes[m.j].xyz
                ax.text(*P((pi + pj) / 2 * us.unit("length").factor),
                        f"{g.dT:+g}°", color=color, fontsize=7)
    ax.set_title("Load view (schematic arrows; not to scale)", pad=14)


def page_title(model, page):
    kind, pid = page
    if kind == "structure":
        return f"Structural model - {REV}"
    if kind == "case":
        return model.load_cases[pid].name
    return next(c.name for c in model.combinations if c.id == pid)


def page_filename(page):
    """File name for the PNG of one page (structure / case / combination)."""
    kind, pid = page
    if kind == "structure":
        return "00_structure.png"
    return f"{kind}_{pid:02d}.png"


def page_legend_lines(model, us, page):
    """Plain-text legend / description shown beside a drawing (dashboard legend box)."""
    kind, pid = page
    lines = []
    if kind == "structure":
        lines += ["STRUCTURAL MODEL", f"Nodes: {len(model.nodes)}   Members: {len(model.members)}", "",
                  "Member colours: Column = green, Roof Beam = orange, Tie Beam = blue",
                  "Local axes: x = red, y = green, z = blue (drawn at 22 % of member length)",
                  "Release markers: circle = Mz, diamond = Mx, square = Mx + Mz",
                  "Supports: grey triangles; node labels show global DOF numbers",
                  f"Global axes: X lateral, Y vertical, Z lateral   (length unit: {us.label('length')})"]
        return lines
    glyphs = page_glyphs(model, page)
    if kind == "case":
        c = model.load_cases[pid]
        v = validate_case(model, c)
        lines += [f"LOAD CASE {c.id}: {c.name}", f"Type: {c.type_label}   category: {c.category} ({CATEGORY_NAMES[c.category]})",
                  c.description, c.sign_note, "",
                  f"Intended total : {us.fmt('force', v['intended'] or 0.0)}",
                  f"Computed total : {us.fmt('force', v['computed'])}",
                  f"Force equilibrium error  : {us.out('force', v['force_error']):.6f} {us.label('force')}",
                  f"Moment equilibrium error : {us.out('moment', v['moment_error']):.6f} {us.label('moment')}"]
    else:
        cb = next(x for x in model.combinations if x.id == pid)
        lines += [f"COMBINATION {cb.id}: {cb.name}", cb.provision, "NOT verified against the printed code", ""]
        lines += [f"  {f:g} x LC{i} {model.load_cases[i].name}" for i, f in cb.factors.items()]
    counts = {}
    for g in glyphs:
        counts[g.kind] = counts.get(g.kind, 0) + 1
    names = {"nodal": "nodal loads", "udl": "distributed loads", "point": "member point loads", "temp": "temperature loads"}
    lines += ["", "Drawn: " + (", ".join(f"{n} {names[k]}" for k, n in counts.items()) or "nothing"),
              "Arrow colour = load category: D slate, L teal, W purple, E pink, T red",
              "Arrow and band sizes are schematic; they are not force diagrams.",
              "Applied loads only - no structural response is calculated in Rev. 3."]
    return lines


def draw_page(ax, model, us, page, band=True, grid=True, layers=None):
    """Clear ax and draw one page.  Returns (title, legend_lines, glyphs)."""
    ax.clear()
    kind, _pid = page
    if kind == "structure":
        draw_structure(ax, model, us, mode="full", grid=grid, layers=layers)
    else:
        draw_loads(ax, model, us, page, grid=grid, show_band=band, layers=layers)
    ax.set_title("")
    return page_title(model, page), page_legend_lines(model, us, page), page_glyphs(model, page)


def project_to_pixels(ax, points):
    """Structural points (already in DISPLAY length units, like the drawing) -> display pixel coordinates of ax.
    Valid for the camera currently set on ax (view angles, zoom) once the figure size is known."""
    from mpl_toolkits.mplot3d import proj3d
    pts = np.array([P(p) for p in points], float)
    xs, ys, _zs = proj3d.proj_transform(pts[:, 0], pts[:, 1], pts[:, 2], ax.get_proj())
    return ax.transData.transform(np.column_stack([xs, ys]))


def pick_entity(ax, model, us, x, y, node_tol=14.0, member_tol=8.0):
    """Mouse picking by projection: (x, y) are display pixels (matplotlib event.x / event.y).
    A node within node_tol pixels wins; otherwise the nearest member segment within member_tol pixels.
    Returns ("node", id), ("member", id) or None."""
    f = us.unit("length").factor
    ids = list(model.nodes)
    if not ids:
        return None
    pix = project_to_pixels(ax, [model.nodes[i].xyz * f for i in ids])
    pos = {i: pix[k] for k, i in enumerate(ids)}
    q = np.array([x, y], float)
    d_node, nid = min((float(np.linalg.norm(pos[i] - q)), i) for i in ids)
    if d_node <= node_tol:
        return ("node", nid)
    best = None
    for m in model.members.values():
        a, b = pos[m.i], pos[m.j]
        ab = b - a
        den = float(ab @ ab)
        t = 0.0 if den == 0 else max(0.0, min(1.0, float((q - a) @ ab) / den))
        d = float(np.linalg.norm(a + t * ab - q))
        if best is None or d < best[0]:
            best = (d, m.id)
    if best is not None and best[0] <= member_tol:
        return ("member", best[1])
    return None


def render_page_png(model, us, page, path, band=True, grid=True, layers=None):
    """Write one page as a PNG using a private Agg canvas (safe to call while a Qt/other GUI backend is active)."""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401  (registers the 3d projection)
    fig = Figure(figsize=(9, 7), facecolor="white")
    FigureCanvasAgg(fig)
    ax = fig.add_subplot(111, projection="3d")
    title, _lines, _glyphs = draw_page(ax, model, us, page, band, grid, layers)
    ax.set_title(title + ("" if page[0] == "structure" else "\nLoad view (schematic; not structural analysis)"))
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    return Path(path)


def render_page(model, us, page, output_path=None, grid=True, show_band=True):
    import matplotlib
    if output_path:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(9, 7))
    ax = fig.add_subplot(111, projection="3d")
    if page[0] == "structure":
        draw_structure(ax, model, us, mode="full", grid=grid)
        ax.set_title("Cube Structural Model — Rev. 3")
    else:
        draw_loads(ax, model, us, page, grid=grid, show_band=show_band)
        kind, pid = page
        if kind == "case":
            title = model.load_cases[pid].name
        else:
            title = next(c.name for c in model.combinations if c.id == pid)
        ax.set_title(title + "\nLoad view (schematic; not structural analysis)")
    fig.tight_layout()
    if output_path:
        fig.savefig(output_path, dpi=180, bbox_inches="tight")
        plt.close(fig)
    return fig


def save_all_images(model, us, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for idx, page in enumerate(page_list(model), start=1):
        kind, pid = page
        if kind == "structure":
            name = "00_structure.png"
        elif kind == "case":
            name = f"{idx:02d}_case_{pid:02d}.png"
        else:
            name = f"{idx:02d}_combo_{pid:02d}.png"
        path = folder / name
        render_page(model, us, page, path)
        paths.append(path)
    return paths


def build_report(model, us, tests_summary="not run", project=None):
    """Plain-text engineering report of the CURRENT model (project, units, model, supports, members, libraries,
    load cases, combinations, checks, assumptions and scope limits).  No structural results exist in Rev. 3."""
    p = {k: "" for k in PROJECT_FIELDS}
    p.update({k: str(v) for k, v in (project or {}).items() if k in PROJECT_FIELDS and v is not None})
    checks = check_model(model, us)
    lab = us.label
    restr = sum(sum(n.restraints) for n in model.nodes.values())
    out = [f"CUBE STRUCTURAL SOLVER -- {REV.upper()} LOAD FRAMEWORK REPORT", "=" * 66, "",
           "PROJECT INFORMATION"]
    out += [f"  {k:<15}: {v or '-'}" for k, v in p.items()]
    out += ["", "UNITS", f"  Display system : {us.description}",
            "  Internal storage: SI base units (m, N, Pa); values converted only for display.", "",
            "MODEL SUMMARY",
            f"  Nodes: {len(model.nodes)}   Members: {len(model.members)}   Load cases: {len(model.load_cases)}   "
            f"Combinations: {len(model.combinations)}",
            f"  DOFs: {6 * len(model.nodes)} total, {restr} restrained, {6 * len(model.nodes) - restr} free",
            f"  Largest model extent: {us.fmt('length', model.cube_size, 3)}", "",
            "SUPPORTS"]
    sup = [n for n in model.nodes.values() if n.support]
    out += [f"  N{n.id}: {n.support} (restrained: {', '.join(d for d, r in zip(DOF_NAMES, n.restraints) if r)})" for n in sup] or ["  none"]
    out += ["", f"MEMBERS (length in {lab('length')})"]
    for m in model.members.values():
        rel = "; ".join(f"{e}:{'+'.join(sorted(r))}" for e, r in m.releases.items() if r) or "none"
        out.append(f"  M{m.id:<3} {m.category:<10} N{m.i}->N{m.j}  L={us.out('length', m.length):.3f}  "
                   f"{m.section_id:<10} {m.material_id:<8} beta={m.beta_deg:g} deg  releases: {rel}")
    out += ["", "SECTIONS"]
    for s in model.sections:
        out.append(f"  {s.id}: {s.status}; A={us.out('area', s.A):.2f} {lab('area')}, Iz(strong)={us.out('inertia', s.Iz):.4g} "
                   f"{lab('inertia')}, Iy(weak)={us.out('inertia', s.Iy):.4g} {lab('inertia')}, J={us.out('inertia', s.J):.4g} {lab('inertia')}")
    out += ["", "MATERIALS"]
    for x in model.materials:
        out.append(f"  {x['id']}: {x['name']}; E={us.out('modulus', x['E']):.1f} {lab('modulus')}, G={us.out('modulus', x['G']):.1f} "
                   f"{lab('modulus')}, nu={x['nu']:.2f}, Fy={us.out('stress', x['Fy']):.1f} {lab('stress')}, "
                   f"unit weight={us.out('density', x['gamma']):.3f} {lab('density')}, alpha={us.out('alpha', x['alpha']):.3f} {lab('alpha')}")
    out += ["", "LOAD CASES (applied loads only)"]
    for c in model.load_cases.values():
        v = validate_case(model, c)
        out.append(f"  LC{c.id} {c.name} [{c.category}] intended {us.fmt('force', v['intended'] or 0.0)}, computed "
                   f"{us.fmt('force', v['computed'])}, force-equilibrium error {us.out('force', v['force_error']):.6f} {lab('force')}")
        out.append(f"      {c.sign_note}")
    out += ["", f"LOAD COMBINATIONS ({len(model.combinations)}; NOT verified against the printed code)"]
    out += [f"  {c.name}: " + " + ".join(f"{f:g}*LC{i}" for i, f in c.factors.items()) for c in model.combinations]
    out += ["", "MODEL CHECKS"]
    out += [f"  [{'PASS' if ok else 'CHECK'}] {n}" + (f" -- {d}" if d else "") for n, ok, d in checks]
    out += ["", "SELF-TESTS", f"  {tests_summary}", "", "ASSUMPTIONS AND WARNINGS",
            f"  - {NSCP_STATUS}",
            "  - Embedded section properties marked UNVERIFIED must be checked against the AISC database (--aisc / Section Library).",
            "  - Tie beams use the beam section; the roof-beam centre point load is treated as live load (assumptions).",
            "  - Equivalent nodal loads are for unreleased members; member-end releases are not yet applied to them.", "",
            "SCOPE LIMITATION",
            "  This revision defines, validates, combines and visualizes loads.  It does not solve global stiffness",
            "  equations; therefore it does not calculate displacements, reactions, or member forces."]
    return "\n".join(out) + "\n"


def run_self_tests():
    results = []
    for name, us in UNIT_SYSTEMS.items():
        model = build_model()
        checks = check_model(model, us)
        failed = [(n, d) for n, ok, d in checks if not ok]
        results.append((name, len(checks), failed))
    hard_failures = 0
    total_all = warn_all = 0
    for name, total, failed in results:
        warnings = [(n, d) for n, d in failed
                    if "UNVERIFIED" in d.upper() or "NOT VERIFIED" in d.upper()]
        hard = [(n, d) for n, d in failed if (n, d) not in warnings]
        hard_failures += len(hard)
        total_all += total
        warn_all += len(warnings)
        print(f"{name}: {total} checks; {len(hard)} failed; {len(warnings)} engineering-review warnings")
        for n, detail in hard:
            print(f"  FAIL: {n} — {detail}")
        for n, detail in warnings:
            print(f"  REVIEW: {n} — {detail}")
    passed = total_all - hard_failures - warn_all
    print(f"SUMMARY: {passed} of {total_all} tests passed; {hard_failures} failed; "
          f"{warn_all} flagged for engineering review")
    return hard_failures == 0


def run_verification(units="Metric", outdir=".", model=None, project=None):
    us = UNIT_SYSTEMS[units.capitalize()]
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    model = model if model is not None else build_model()
    xlsx = out / f"cube_solver_rev3_{units.capitalize()}.xlsx"
    export_workbook(model, us, xlsx, project)
    workbook_errors = verify_workbook(model, us, xlsx, project)
    checks = check_model(model, us)
    images = save_all_images(model, us, out / "rev3_images")
    report = out / "cube_solver_rev3_report.txt"
    with report.open("w", encoding="utf-8") as f:
        f.write("CUBE STRUCTURAL SOLVER — REV. 3 LOAD FRAMEWORK REPORT\n")
        f.write("=" * 58 + "\n")
        f.write(f"Units: {us.name}\nNodes: {len(model.nodes)}\nMembers: {len(model.members)}\n")
        f.write(f"Load cases: {len(model.load_cases)}\nCombinations: {len(model.combinations)}\n\n")
        f.write("MODEL CHECKS\n")
        for name, ok, detail in checks:
            f.write(f"[{'PASS' if ok else 'CHECK'}] {name}" + (f" — {detail}" if detail else "") + "\n")
        f.write("\nWORKBOOK ROUND-TRIP\n")
        f.write("PASS: no workbook differences found\n" if not workbook_errors else "ISSUES:\n" + "\n".join(workbook_errors))
        f.write("\n\nSCOPE LIMITATION\n")
        f.write("This revision validates and visualizes loads. It does not solve global stiffness equations; ")
        f.write("therefore it does not calculate displacements, reactions, or member forces.\n")
        f.write("Load combinations are templates and are not code-verified.\n")
    print(f"Workbook: {xlsx}")
    print(f"Report:   {report}")
    print(f"Images:   {len(images)} saved to {out / 'rev3_images'}")
    if workbook_errors:
        print("Workbook verification issues:")
        for err in workbook_errors:
            print(" -", err)
    return model, us, checks, workbook_errors


def open_load_viewer(model, us):
    import matplotlib.pyplot as plt
    pages = page_list(model)
    state = {"idx": 0, "grid": True, "band": True}
    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection="3d")
    plt.subplots_adjust(bottom=.17)

    def draw():
        ax.clear()
        page = pages[state["idx"]]
        if page[0] == "structure":
            draw_structure(ax, model, us, "full", state["grid"])
            title = "Structural model"
        else:
            draw_loads(ax, model, us, page, state["grid"], state["band"])
            title = (model.load_cases[page[1]].name if page[0] == "case" else
                     next(c.name for c in model.combinations if c.id == page[1]))
        ax.set_title(f"{state['idx']+1}/{len(pages)} — {title}\nLoads are schematic; no stiffness analysis")
        fig.canvas.draw_idle()

    from matplotlib.widgets import Button, CheckButtons
    ax_prev = fig.add_axes([.08, .05, .12, .06])
    ax_next = fig.add_axes([.22, .05, .12, .06])
    ax_grid = fig.add_axes([.43, .035, .16, .09])
    ax_band = fig.add_axes([.62, .035, .20, .09])
    b_prev, b_next = Button(ax_prev, "Prev"), Button(ax_next, "Next")
    checks_grid = CheckButtons(ax_grid, ["Grid"], [True])
    checks_band = CheckButtons(ax_band, ["Load band"], [True])
    b_prev.on_clicked(lambda _e: (state.update(idx=(state["idx"] - 1) % len(pages)), draw()))
    b_next.on_clicked(lambda _e: (state.update(idx=(state["idx"] + 1) % len(pages)), draw()))
    checks_grid.on_clicked(lambda _x: (state.update(grid=not state["grid"]), draw()))
    checks_band.on_clicked(lambda _x: (state.update(band=not state["band"]), draw()))
    draw()
    plt.show()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Cube Structural Solver Rev. 3 — load framework")
    parser.add_argument("--units", choices=["metric", "imperial"], default=None)
    parser.add_argument("--verify-loads", action="store_true", help="export workbook, checks, and load images")
    parser.add_argument("--input", help="edited solver workbook (nodes/member properties are read)")
    parser.add_argument("--test", action="store_true", help="run model checks")
    parser.add_argument("--aisc", help="AISC shape database workbook (pandas required)")
    parser.add_argument("--outdir", default="rev3_output")
    args = parser.parse_args(argv)
    units = (args.units or "metric").capitalize()
    us = UNIT_SYSTEMS[units]
    project = None
    try:
        if args.input:
            inputs, file_us = read_inputs_workbook(args.input)
            us = file_us
            project = inputs.project
            model = build_model(inputs=inputs)
        else:
            model = build_model()
        if args.aisc:
            raise NotImplementedError("--aisc database import needs a database-specific mapping; use the Section Library workbook for now.")
        if args.test:
            return 0 if run_self_tests() else 1
        if args.verify_loads:
            run_verification(units=us.name, outdir=args.outdir, model=model, project=project)
            return 0
        open_load_viewer(model, us)
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())