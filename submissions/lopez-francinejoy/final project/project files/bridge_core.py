"""Unified CSV geometry, load definitions, and sparse structural solver."""
from __future__ import annotations

import csv
import math
import os
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from statistics import median
from time import perf_counter
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from model_database import DRAWN_FRAME, FLAGS, DatabaseError, fingerprint, load_database
from load_configuration import CONFIG_KEYS, validate_load_configuration
from project_workspace import RECOVERY, project_settings
from solver_diagnostics import (
    Equilibrium, StabilityError, check_equilibrium, check_linear_solution,
    restraint_check, scaled_stiffness_condition,
)


# --- CSV-backed geometry and member properties ---
MODEL_SCALE = 1.0
GLOBAL_DOFS = ("DX", "DY", "DZ", "RX", "RY", "RZ")
RESTRAINED = ("DX", "DY", "DZ")
DATA_DIR = Path(os.environ.get("FORTH_BRIDGE_MODEL_DATA",
                               Path(__file__).resolve().parent / "model_data")).resolve()


_SECTION_DATA = {
    "MAIN_TOWER_LEG": (0.60, 0.80, 0.80, 1.00),
    "PIER": (1.00, 2.00, 2.00, 3.00),
    "UPPER_CHORD": (0.35, 0.30, 0.30, 0.40),
    "LOWER_CHORD": (0.30, 0.25, 0.25, 0.35),
    "MAIN_DIAGONAL": (0.15, 0.05, 0.05, 0.08),
    "MAIN_POST": (0.30, 0.10, 0.10, 0.15),
    "DECK_CHORD": (0.08, 0.02, 0.02, 0.03),
    "DECK_WEB": (0.04, 0.005, 0.005, 0.008),
    "DECK_POST": (0.04, 0.005, 0.005, 0.008),
    "FLOOR_BEAM": (0.05, 0.01, 0.01, 0.015),
    "DECK_PLAN_BRACE": (0.02, 0.002, 0.002, 0.003),
    "BOTTOM_TRANSVERSE": (0.05, 0.01, 0.01, 0.015),
    "TOP_TRANSVERSE": (0.05, 0.01, 0.01, 0.015),
    "TOP_LATERAL": (0.03, 0.004, 0.004, 0.006),
}
GROUP_TO_SECTION = {group: group for group in _SECTION_DATA}
_LEGACY_SECTIONS = {
    group: {
        "type": "assumed built-up steel",
        "A": area,
        "Iy": iy,
        "Iz": iz,
        "J": torsion,
        "A_mm2": area * 1e6,
        "Ix_1e6mm4": iz * 1e6,
        "Iy_1e6mm4": iy * 1e6,
        "A_in2": area / (0.0254**2),
        "Ix_in4": iz / (0.0254**4),
        "label_metric": f"Assumed-{group}",
        "W_kgm": None,
    }
    for group, (area, iy, iz, torsion) in _SECTION_DATA.items()
}
_LEGACY_MATERIALS = {
    "BridgeSteel": {
        "type": "ASTM A709",
        "E_MPa": 200_000.0,
        "G_MPa": 76_923.0,
        "Nu": 0.30,
        "therm_1e-6_C": 12.0,
        "density_kNm3": 77.0,
        "Fy_MPa": 345.0,
        "Fu_MPa": 450.0,
    }
}
MEMBER_SECTION = dict(GROUP_TO_SECTION)
MEMBER_MATERIAL = {group: "BridgeSteel" for group in GROUP_TO_SECTION}
def load_model_database(directory: Path, *, allow_incomplete=False):
    """Validate a project directory without replacing the running project."""
    return load_database(directory, _LEGACY_SECTIONS, _LEGACY_MATERIALS,
                         GROUP_TO_SECTION, MEMBER_MATERIAL, allow_incomplete=allow_incomplete)


if (DATA_DIR / RECOVERY).exists():
    raise DatabaseError(f"{DATA_DIR}: interrupted save; recover before opening")
_database = load_model_database(DATA_DIR)
DATABASE_FINGERPRINT = fingerprint(DATA_DIR)
DATABASE_WARNINGS = _database.warnings
NODES = _database.nodes
MEMBERS = _database.members
MEMBER_GROUPS = _database.groups
SUPPORTS = _database.supports
SUPPORT_STATUS = _database.support_status
SECTIONS = _database.sections
MATERIALS = _database.materials
MEMBER_SECTION_IDS = _database.section_ids
MEMBER_MATERIAL_IDS = _database.material_ids
VISUAL_CONTEXT = _database.visual_context
MEMBER_SECTION_METRIC = {
    group: _LEGACY_SECTIONS[group]["label_metric"] for group in GROUP_TO_SECTION
}


def member_section_id(member_id: str) -> str:
    if member_id in MEMBER_SECTION_IDS:
        return MEMBER_SECTION_IDS[member_id]
    # Standalone analytical benchmarks supply synthetic members by group.
    return MEMBER_SECTION[MEMBER_GROUPS[member_id]]


def member_material_id(member_id: str) -> str:
    if member_id in MEMBER_MATERIAL_IDS:
        return MEMBER_MATERIAL_IDS[member_id]
    return MEMBER_MATERIAL[MEMBER_GROUPS[member_id]]


@dataclass(frozen=True)
class TorsionProperties:
    section_id: str
    convention: str
    polar_m4: float
    catalog_m4: float
    effective_m4: float
    source: str
    status: str


@lru_cache(maxsize=None)
def _torsion_properties(section_id, convention, iy, iz, catalog, solver_y, solver_z,
                        source, status):
    if convention not in {"legacy_polar", "catalog_J"}:
        raise DatabaseError(f"sections.csv: {section_id}: unsupported torsion_basis {convention!r}")
    values = {"Iy_m4": iy, "Iz_m4": iz, "J_m4": catalog,
              "solver Iy": solver_y, "solver Iz": solver_z}
    for label, value in values.items():
        if not math.isfinite(value) or value <= 0:
            raise DatabaseError(f"sections.csv: {section_id}: {label} must be finite and positive")
    polar = iy + iz
    # Preserve the previous solver's metric round trip and summation order.
    effective = solver_z + solver_y if convention == "legacy_polar" else catalog
    if not math.isfinite(polar) or not math.isfinite(effective):
        raise DatabaseError(f"sections.csv: {section_id}: nonfinite polar or effective J")
    return TorsionProperties(section_id, convention, polar, catalog, effective, source, status)


def resolve_torsion(section_id: str) -> TorsionProperties:
    """Resolve catalog, polar and effective J in m^4 for the active section."""
    try:
        section = SECTIONS[section_id]
        iy = section["Iy"]
        iz = section["Iz"]
        catalog = section["J"]
    except KeyError as error:
        raise DatabaseError(f"sections.csv: {section_id}: missing section or property {error}") from error
    return _torsion_properties(
        section_id, section.get("torsion_basis", "legacy_polar"), iy, iz, catalog,
        section.get("Iy_1e6mm4", iy * 1e6) * 1e-6,
        section.get("Ix_1e6mm4", iz * 1e6) * 1e-6,
        section.get("source", "Legacy academic section catalog"),
        section.get("verification_status", "PROVISIONAL_ACADEMIC"),
    )


def torsion_disclosure(properties) -> str:
    conventions = {entry.convention for entry in properties}
    notes = []
    if "legacy_polar" in conventions:
        notes.append("Provisional torsion (legacy_polar): analysis uses Iy + Iz as effective J. "
                     "Catalog J is recorded separately and remains physically unverified for the bridge.")
    if "catalog_J" in conventions:
        notes.append("Catalog convention (catalog_J): analysis uses the supplied catalog J. "
                     "Check each section's property verification status.")
    return " ".join(notes)


def support_description(node_id: int) -> str:
    flags = SUPPORTS.get(node_id)
    if flags is None:
        return "free"
    kind = "pinned" if flags == (1, 1, 1, 0, 0, 0) else "restrained"
    return f"{kind} ({', '.join(name for name, flag in zip(FLAGS, flags) if flag)})"


def require_current_database() -> None:
    if (DATA_DIR / RECOVERY).exists():
        raise DatabaseError(f"{DATA_DIR}: save in progress or interrupted; reopen after recovery")
    try:
        unchanged = fingerprint(DATA_DIR) == DATABASE_FINGERPRINT
    except OSError as error:
        raise DatabaseError(f"{DATA_DIR}: could not read model inputs: {error}") from error
    if not unchanged:
        raise DatabaseError(f"{DATA_DIR}: model files changed. Reopen the database before analysis.")
L = max(x for x, _, _ in NODES.values())
DECK_MEMBER_IDS = [
    member_id
    for member_id, _, _ in MEMBERS
    if MEMBER_GROUPS[member_id] in {"DECK_CHORD", "FLOOR_BEAM"}
]
_deck_member_id_set = set(DECK_MEMBER_IDS)
DECK_NODE_IDS = sorted({
    node_id
    for member_id, node_i, node_j in MEMBERS
    if member_id in _deck_member_id_set
    for node_id in (node_i, node_j)
})
ROOF_ELEVATION = median(NODES[node_id][1] for node_id in DECK_NODE_IDS) if DECK_NODE_IDS else 0.0
RELEASES: dict[str, tuple[str, str]] = {}
GROUP_COLORS = {
    "MAIN_TOWER_LEG": "#6c5b7b",
    "PIER": "#5b6573",
    "UPPER_CHORD": "#247ba0",
    "LOWER_CHORD": "#19324f",
    "MAIN_DIAGONAL": "#e76f51",
    "MAIN_POST": "#f4a261",
    "DECK_CHORD": "#2a9d8f",
    "DECK_WEB": "#61a5c2",
    "DECK_POST": "#e9c46a",
    "FLOOR_BEAM": "#90be6d",
    "DECK_PLAN_BRACE": "#577590",
    "BOTTOM_TRANSVERSE": "#8d99ae",
    "TOP_TRANSVERSE": "#bc6c25",
    "TOP_LATERAL": "#6d597a",
}
if DRAWN_FRAME in MEMBER_GROUPS.values():
    GROUP_COLORS[DRAWN_FRAME] = "#748256"


def member_type(name: str, ni: int, nj: int) -> str:
    """Return the CSV member group through the solver callback API."""
    del ni, nj
    try:
        return MEMBER_GROUPS[name]
    except KeyError:
        raise KeyError(f"Unknown bridge member ID: {name!r}") from None


def local_axes(ni: int, nj: int, beta: float = 0.0, *, nodes=None):
    """Return member length and three local unit axes in global coordinates."""
    nodes = NODES if nodes is None else nodes
    start = np.asarray(nodes[ni], dtype=float)
    end = np.asarray(nodes[nj], dtype=float)
    direction = end - start
    length = float(np.linalg.norm(direction))
    if not math.isfinite(beta) or not math.isfinite(length) or length <= 0.0:
        raise ValueError(f"Member between nodes {ni} and {nj}: invalid orientation or zero length")

    axis_1 = direction / length
    reference = np.array([0.0, 1.0, 0.0])
    if abs(float(np.dot(axis_1, reference))) > 0.999:
        reference = np.array([0.0, 0.0, 1.0])
    axis_3 = np.cross(axis_1, reference)
    axis_3 /= np.linalg.norm(axis_3)
    axis_2 = np.cross(axis_3, axis_1)

    angle = math.radians(beta)
    cosine, sine = math.cos(angle), math.sin(angle)
    return (
        length,
        axis_1,
        axis_2 * cosine + axis_3 * sine,
        -axis_2 * sine + axis_3 * cosine,
    )


def validate_model() -> None:
    """Raise ValueError if CSV geometry, supports, or section maps are invalid."""
    if not NODES or not MEMBERS or not SUPPORTS:
        raise ValueError("Bridge geometry, members, and supports must be nonempty")
    for node_id in SUPPORTS:
        if node_id not in NODES:
            raise ValueError(f"Support node {node_id} does not exist")
    for member_id, node_i, node_j in MEMBERS:
        if node_i not in NODES or node_j not in NODES or node_i == node_j:
            raise ValueError(f"Member {member_id} has invalid node references")
        if (member_section_id(member_id) not in SECTIONS or
                member_material_id(member_id) not in MATERIALS):
            raise DatabaseError(f"members.csv: {member_id} has no valid section or material")


validate_model()

# --- Loads and load combinations ---
# Global direction unit vectors: (axis, sign) -> explicit sign convention
DIRECTIONS: Dict[str, Tuple[int, int, int]] = {
    "X+": (1, 0, 0), "X-": (-1, 0, 0),
    "Y+": (0, 1, 0), "Y-": (0, -1, 0),
    "Z+": (0, 0, 1), "Z-": (0, 0, -1),
}

# Allowed unit per load type — requirement 11 validation table
_UNIT_FOR_TYPE = {
    "nodal": "kN",
    "moment": "kN.m",
    "distributed": "kN/m",
    "point": "kN",
    "self_weight": "kN/m^3",   # magnitude is the unit weight (density * g / 1000 for kN)
    "temperature": "degC",     # temperature change — NEVER a mechanical force unit
}


class UnitValidationError(ValueError):
    """Raised when a load's unit is incompatible with its type (req. 11)."""


def validate_unit(load_type: str, unit: str) -> None:
    expected = _UNIT_FOR_TYPE.get(load_type)
    if expected and unit.strip() != expected:
        raise UnitValidationError(
            f"Load type {load_type!r} requires unit {expected!r}, got {unit!r}. "
            "kN = force, kN/m = distributed line load, kN.m = moment — do not mix them."
        )


# ----------------------------------------------------------------------
# Load primitives
# ----------------------------------------------------------------------
@dataclass
class NodalLoad:
    """Concentrated force(s)/moment(s) at a node, in global axes.

    Units: fx, fy, fz in kN; mx, my, mz in kN.m.
    """
    node_id: int
    fx: float = 0.0
    fy: float = 0.0
    fz: float = 0.0
    mx: float = 0.0
    my: float = 0.0
    mz: float = 0.0
    description: str = ""
    unit: str = "kN"
    moment_unit: str = "kN.m"

    def __post_init__(self):
        validate_unit("nodal", self.unit)
        # moments carry their own unit so a force can never be labelled kN.m
        validate_unit("moment", self.moment_unit)

    def vector(self) -> Tuple[float, ...]:
        return (self.fx, self.fy, self.fz, self.mx, self.my, self.mz)


@dataclass
class MemberDistributedLoad:
    """Uniformly distributed line load along a member, in a GLOBAL direction.

    Units: magnitude in kN/m. `direction` uses global axes with explicit sign
    (e.g. 'Y-' = downward in the negative global-Y direction).
    distribution_type: 'uniform' (the only type Rev. 3 needs; extensible).
    """
    member_id: str
    direction: str
    magnitude: float
    distribution_type: str = "uniform"
    unit: str = "kN/m"

    def __post_init__(self):
        validate_unit("distributed", self.unit)
        if self.direction not in DIRECTIONS:
            raise ValueError(f"Unknown global direction {self.direction!r}; "
                             f"expected one of {sorted(DIRECTIONS)}")
        if self.distribution_type != "uniform":
            raise ValueError("Rev. 3 supports 'uniform' distributed loads only")


@dataclass
class MemberPointLoad:
    """Concentrated load applied ALONG a member at `location` (0..1, from end i).

    The load conceptually stays at its application location (e.g. member center,
    location=0.5). No physical node is created; the analysis module converts it
    to consistent/equivalent end forces on the existing element nodes.

    Units: magnitude in kN; direction is a global axis with explicit sign.
    """
    member_id: str
    location: float
    direction: str
    magnitude: float
    unit: str = "kN"

    def __post_init__(self):
        validate_unit("point", self.unit)
        if self.direction not in DIRECTIONS:
            raise ValueError(f"Unknown global direction {self.direction!r}")
        if not (0.0 <= self.location <= 1.0):
            raise ValueError("location must be a fraction of span in [0, 1]")


@dataclass
class SelfWeight:
    """Self-weight generator flag for a load case.

    direction/factor give gravity's global direction; the magnitude is derived
    from member density x volume in the analysis module (NOT stored here, to
    avoid duplicating material/property data).
    """
    direction: str = "Y"
    factor: float = -1.0

    def __post_init__(self):
        # Self-weight uses a BARE axis name ("X"/"Y"/"Z"); the sign of the
        # gravity action is carried explicitly by `factor` (e.g. -1 = -Y).
        if self.direction not in ("X", "Y", "Z"):
            raise ValueError(f"Unknown self-weight direction {self.direction!r}; "
                             "expected bare axis 'X', 'Y' or 'Z' (sign goes in factor)")


# ----------------------------------------------------------------------
# Temperature load (self-straining effect — NOT a mechanical force)
# ----------------------------------------------------------------------
@dataclass
class TemperatureLoad:
    """Uniform temperature change on members — a strain effect, not a force.

    eps_T = alpha * dT (1/degC); alpha comes from the RISA material library
    ('Therm. Coeff.' column, stored in 1e-6/degC and scaled by 1e-6).
    The unit is degC and CANNOT be declared in kN, kN/m or kN.m (req. 11).
    """
    member_ids: List[str]
    temperature_change: float          # degC, + = heating (expansion)
    reference_temperature: float = 0.0 # degC
    unit: str = "degC"
    load_case_id: Optional[int] = None

    def __post_init__(self):
        validate_unit("temperature", self.unit)


# ----------------------------------------------------------------------
# Diaphragm constraint (Phase 4)
# ----------------------------------------------------------------------
@dataclass
class Diaphragm:
    """Rigid diaphragm constraint group (a real constraint, not a visual group).

    For a horizontal diaphragm at elevation `elevation` (global Y), the coupled
    degrees of freedom for each constrained node (slave) relative to the master
    node are, per rigid-body motion of the plane:

        UX(s) = UX(m) + RY(m) * (z_s - z_m)
        UZ(s) = UZ(m) - RY(m) * (x_s - x_m)
        RY(s) = RY(m)

    i.e. in-plane translations UX, UZ and the in-plane rotation RY are slaved to
    the master node via constraint equations. Out-of-plane DOFs (UY, RX, RZ)
    are NOT constrained. This is enforced by master-slave
    elimination, not by merely grouping nodes for display.
    """
    id: str
    name: str
    elevation: float
    master_node: int
    constrained_nodes: List[int] = field(default_factory=list)
    degrees_of_freedom: Tuple[str, ...] = ("UX", "UZ", "RY")

    def describe(self) -> str:
        if not self.constrained_nodes:
            return "Diaphragm: none (deck is not rigid in-plane)"
        return (f"Diaphragm {self.id} '{self.name}': elevation Y = {self.elevation} m, "
                f"master node {self.master_node}, slaved nodes {self.constrained_nodes}, "
                f"coupled DOFs {', '.join(self.degrees_of_freedom)} "
                "(rigid in-plane translation + rotation about vertical axis; "
                "UY, RX, RZ left free)")


def find_diaphragm_nodes(nodes: Dict[int, Tuple[float, float, float]],
                         elevation: float,
                         tol: float = 1e-6) -> List[int]:
    """Requirement 5.2 — identify diaphragm nodes from ROOF-LEVEL GEOMETRY.

    Nodes belong to the diaphragm if their global-Y coordinate matches the
    roof elevation. No node is picked arbitrarily.
    """
    return sorted(nid for nid, (x, y, z) in nodes.items() if abs(y - elevation) < tol)


# ----------------------------------------------------------------------
# Load cases
# ----------------------------------------------------------------------
@dataclass
class LoadCase:
    """A load case = definition + the loads applied within it."""
    id: int
    name: str
    category: str                      # Dead / Live / Wind / Seismic / ...
    description: str = ""
    self_weight: Optional[SelfWeight] = None
    nodal_loads: List[NodalLoad] = field(default_factory=list)
    distributed_loads: List[MemberDistributedLoad] = field(default_factory=list)
    point_loads: List[MemberPointLoad] = field(default_factory=list)
    temperature_loads: List[TemperatureLoad] = field(default_factory=list)
    target_member_types: List[str] = field(default_factory=list)   # e.g. ['Roof Beam']
    target_nodes: List[int] = field(default_factory=list)          # for pattern nodal cases
    # NSCP load-effect symbol used by the combination engine (D, L, W, E, T)
    # and the lateral variant ('X' / 'Z') so W and E expand per direction.
    symbol: str = ""
    variant: str = ""
    # Design intent declared with the case (e.g. 10 kN total wind). Audited
    # against the loads actually generated — see load_case_audit.
    intended_total_kN: Optional[float] = None

    def loads_summary(self) -> str:
        parts = []
        if self.self_weight:
            parts.append("self-weight")
        if self.nodal_loads:
            parts.append(f"nodal x{len(self.nodal_loads)}")
        if self.distributed_loads:
            parts.append(f"distributed x{len(self.distributed_loads)}")
        if self.point_loads:
            parts.append(f"point x{len(self.point_loads)}")
        if self.temperature_loads:
            parts.append("temperature")
        return ", ".join(parts) if parts else "none"


# ----------------------------------------------------------------------
# Load combinations (Phase 6) — reference load cases by id, never duplicate
# ----------------------------------------------------------------------
@dataclass
class LoadCombination:
    """NSCP combination: factors map load_case_id -> factor.

    The analysis module assembles the combined load vector from the REFERENCED
    cases — loads are never physically duplicated.
    """
    id: int
    name: str
    design_method: str                 # 'LRFD' or 'ASD'
    factors: Dict[int, float] = field(default_factory=dict)
    source: str = ""                   # NSCP clause reference / documentation


# ----------------------------------------------------------------------
# NSCP 2015 (7th edition) — §203.3.1 (LRFD) and §203.4.1 (ASD)
#
# STATUS: transcribed for NSCP 2015 but NOT verified against the printed
# code. Every combination carries its clause in `source`. Check §203.3.1 and
# §203.4.1 before any design use.
#
# Symbols -> load cases (from LoadCase.symbol):
#   D = cases 1, 2, 4   (self-weight, deck dead, deck-member centre load*)
#   L = case 3          (railway live load, classed as L per the Rev. 3 spec)
#   W = case 5 (X) / 6 (Z),  E = case 7 (X) / 8 (Z),  T = case 9
#   * case 4 has type "Member Point Load"; it is combined as D — assumption,
#     flagged in the verification report.
# Terms with no load case in this model (F, H, Lr, R, S) are zero, which is
# why some code equations collapse or are not generated (see
# NOT_GENERATED_COMBINATIONS). W and E are expanded per direction (X, Z).
# Numbering: LRFD 1-12, ASD 13-26, temperature 27-30.
# ----------------------------------------------------------------------
NSCP_EDITION = "NSCP 2015 (7th ed.), Vol. I"
NSCP_UNVERIFIED = ("transcribed, NOT verified against the printed code — "
                   "check §203.3.1 / §203.4.1 before design use")

# (name template, [(symbol, factor), ...], clause) ; '{d}' = lateral direction
_LRFD_TEMPLATES = [
    ("1.4D", [("D", 1.4)], "§203.3.1 eq. 203-1: 1.4(D + F), F = 0"),
    ("1.2D + 1.6L", [("D", 1.2), ("L", 1.6)],
     "§203.3.1 eq. 203-2: 1.2(D + F + T) + 1.6(L + H) + 0.5(Lr or R); F = H = Lr = R = 0, "
     "T in separate combination 27"),
    ("1.2D + 0.5W{d}", [("D", 1.2), ("W", 0.5)],
     "§203.3.1 eq. 203-3: 1.2D + 1.6(Lr or R) + (f1L or 0.5W); 0.5W branch, Lr = R = 0"),
    ("1.2D + 1.0W{d} + 1.0L", [("D", 1.2), ("W", 1.0), ("L", 1.0)],
     "§203.3.1 eq. 203-4: 1.2D + 1.0W + f1L + 0.5(Lr or R); f1 = 1.0 per Rev. 3 spec"),
    ("1.2D + 1.0E{d} + 1.0L", [("D", 1.2), ("E", 1.0), ("L", 1.0)],
     "§203.3.1 eq. 203-5: 1.2D + 1.0E + f1L; f1 = 1.0 per Rev. 3 spec"),
    ("0.9D + 1.0W{d}", [("D", 0.9), ("W", 1.0)],
     "§203.3.1 eq. 203-6: 0.9D + 1.0W + 1.6H; H = 0"),
    ("0.9D + 1.0E{d}", [("D", 0.9), ("E", 1.0)],
     "§203.3.1 eq. 203-7: 0.9D + 1.0E + 1.6H; H = 0"),
]

_ASD_TEMPLATES = [
    ("D", [("D", 1.0)], "§203.4.1 eq. 203-8: D + F; F = 0"),
    ("D + L", [("D", 1.0), ("L", 1.0)],
     "§203.4.1 eq. 203-9: D + H + F + L + T; H = F = 0, T in separate combination 29"),
    ("D + 0.6W{d}", [("D", 1.0), ("W", 0.6)],
     "§203.4.1 eq. 203-12: D + H + F + (0.6W or 0.7E); 0.6W branch"),
    ("D + 0.7E{d}", [("D", 1.0), ("E", 0.7)],
     "§203.4.1 eq. 203-12: D + H + F + (0.6W or 0.7E); 0.7E branch "
     "(verify whether the edition writes E/1.4)"),
    ("D + 0.45W{d} + 0.75L", [("D", 1.0), ("W", 0.45), ("L", 0.75)],
     "§203.4.1 eq. 203-13: D + H + F + 0.75[0.6W + L + (Lr or R)]"),
    ("D + 0.525E{d} + 0.75L", [("D", 1.0), ("E", 0.525), ("L", 0.75)],
     "§203.4.1 eq. 203-14: D + H + F + 0.75[0.7E + L + S]; S = 0"),
    ("0.6D + 0.6W{d}", [("D", 0.6), ("W", 0.6)], "§203.4.1 eq. 203-15: 0.6D + 0.6W + H; H = 0"),
    ("0.6D + 0.7E{d}", [("D", 0.6), ("E", 0.7)], "§203.4.1 eq. 203-16: 0.6D + 0.7E + H; H = 0"),
]

_TEMPERATURE_TEMPLATES = [
    ("LRFD", "1.2D + 1.2T + 1.6L", [("D", 1.2), ("T", 1.2), ("L", 1.6)],
     "§203.3.1 eq. 203-2: 1.2(D + F + T) + 1.6(L + H) + 0.5(Lr or R)"),
    ("LRFD", "1.2D + 1.2T", [("D", 1.2), ("T", 1.2)],
     "§203.3.1 eq. 203-2 with L absent (live load not present)"),
    ("ASD", "D + L + T", [("D", 1.0), ("L", 1.0), ("T", 1.0)],
     "§203.4.1 eq. 203-9: D + H + F + L + T"),
    ("ASD", "D + 0.75L + 0.75T", [("D", 1.0), ("L", 0.75), ("T", 0.75)],
     "§203.4.1 eq. 203-11: D + H + F + 0.75[L + T + (Lr or R)]"),
]

# Code equations deliberately not generated (documented, not silently dropped)
NOT_GENERATED_COMBINATIONS = [
    ("§203.4.1 eq. 203-10: D + H + F + (Lr or R)",
     "no Lr / R load case in the model (railway live load is classed L)"),
    ("§203.4.1 eq. 203-11 without T: D + 0.75L",
     "enveloped by D + L when Lr = R = 0; T variant is combination 30"),
]

LATERAL_DIRECTIONS = ("X", "Z")


def _symbol_case_ids(cases: Sequence["LoadCase"], symbol: str,
                     variant: Optional[str] = None) -> List[int]:
    return [c.id for c in cases
            if c.symbol == symbol and (variant is None or c.variant == variant)]


def _make_combination(combo_id: int, name: str, method: str, terms, source: str,
                      cases: Sequence["LoadCase"], variant: Optional[str]) -> LoadCombination:
    factors: Dict[int, float] = {}
    for symbol, factor in terms:
        ids = _symbol_case_ids(cases, symbol, variant if symbol in ("W", "E") else None)
        if not ids:
            raise ValueError(f"Combination {name!r}: no load case has symbol {symbol!r}"
                             + (f" variant {variant!r}" if variant else ""))
        for case_id in ids:
            factors[case_id] = factors.get(case_id, 0.0) + factor
    return LoadCombination(combo_id, name, method, factors,
                           f"{NSCP_EDITION} {source} [{NSCP_UNVERIFIED}]")


def _expand(templates, method: str, start_id: int, cases) -> List[LoadCombination]:
    combos: List[LoadCombination] = []
    for name, terms, source in templates:
        variants = LATERAL_DIRECTIONS if "{d}" in name else (None,)
        for variant in variants:
            combos.append(_make_combination(start_id + len(combos),
                                            name.format(d=variant or ""), method,
                                            terms, source, cases, variant))
    return combos


def _default_cases(cases):
    return list(cases) if cases is not None else build_rev3_load_cases()


def nscp_lrfd_combinations(cases: Optional[Sequence["LoadCase"]] = None) -> List[LoadCombination]:
    """NSCP 2015 §203.3.1 (LRFD / factored) — combinations 1-12."""
    return _expand(_LRFD_TEMPLATES, "LRFD", 1, _default_cases(cases))


def nscp_asd_combinations(cases: Optional[Sequence["LoadCase"]] = None) -> List[LoadCombination]:
    """NSCP 2015 §203.4.1 (ASD / allowable stress) — combinations 13-26."""
    return _expand(_ASD_TEMPLATES, "ASD", 13, _default_cases(cases))


def nscp_temperature_combinations(cases: Optional[Sequence["LoadCase"]] = None) -> List[LoadCombination]:
    """Combinations including T (self-straining temperature) — 27-30, SEPARATE entries.

    T is its own load category. It is never merged into the base sets because
    a self-straining effect only matters where the members are restrained.
    """
    cases = _default_cases(cases)
    return [_make_combination(27 + i, name, method, terms, source, cases, None)
            for i, (method, name, terms, source) in enumerate(_TEMPERATURE_TEMPLATES)]


def all_combinations(cases: Optional[Sequence["LoadCase"]] = None) -> List[LoadCombination]:
    """All 30 combinations, ids 1-30 (LRFD, ASD, temperature)."""
    cases = _default_cases(cases)
    return (nscp_lrfd_combinations(cases) + nscp_asd_combinations(cases)
            + nscp_temperature_combinations(cases))


# ----------------------------------------------------------------------
# The eight physical Rev. 3 load cases (spec sections 1-9)
# ----------------------------------------------------------------------

# Preliminary site reference for the Forth Bridge at Queensferry. The wind
# velocity is an approximate interpolation of the UK National Annex map and
# must be checked against the adopted edition before engineering use.
BRIDGE_SITE = "Forth Bridge, Queensferry, Scotland"
BRIDGE_SITE_COORDINATES_DEG = (56.0004, -3.3886)
WIND_BASIC_VELOCITY_MPS = 24.8
WIND_AIR_DENSITY_KG_M3 = 1.25
WIND_BASIC_PRESSURE_KPA = (
    0.5 * WIND_AIR_DENSITY_KG_M3 * WIND_BASIC_VELOCITY_MPS ** 2 / 1000.0
)
CF_WIND = 1.3
WIND_X_REDUCTION_FACTOR = 0.25
CS_ILLUSTRATIVE = 0.10
WIND_SITE_REFERENCE = (
    "BS EN 1991-1-4 UK National Annex Figure NA.1; approximate map "
    "interpolation, verify with the adopted National Annex"
)

def top_node_at_station(x_station: float,
                       nodes: Dict[int, Tuple[float, float, float]] = NODES,
                       roof_elevation: float = ROOF_ELEVATION,
                       tol: float = 1e-6) -> int:
   """Return the highest node at a deck X station, above the deck elevation."""
   candidates = [
       (nid, point[1])
       for nid, point in nodes.items()
       if abs(point[0] - x_station) <= tol and point[1] > roof_elevation + tol
   ]
   if not candidates:
       raise ValueError(
           f"No top-chord node above roof elevation at X={x_station:g} m"
       )
   return max(candidates, key=lambda item: item[1])[0]


def deck_station_tributaries(
   nodes: Dict[int, Tuple[float, float, float]] = NODES,
   deck_node_ids: Sequence[int] = DECK_NODE_IDS,
) -> List[Tuple[float, float, float, List[int]]]:
   """Return (X, tributary length, exposed height, deck nodes) per station."""
   grouped: Dict[float, List[int]] = {}
   for node_id in deck_node_ids:
       if node_id not in nodes:
           raise ValueError(f"Unknown deck node {node_id}")
       x_station = round(float(nodes[node_id][0]), 8)
       grouped.setdefault(x_station, []).append(node_id)

   stations = sorted(grouped)
   if not stations:
       raise ValueError("No deck nodes were provided for tributary distribution")
   tributaries: List[Tuple[float, float, float, List[int]]] = []
   for index, x_station in enumerate(stations):
       adjacent = []
       if index:
           adjacent.append(x_station - stations[index - 1])
       if index + 1 < len(stations):
           adjacent.append(stations[index + 1] - x_station)
       tributary_length = sum(adjacent) / 2.0
       deck_nodes = sorted(grouped[x_station], key=lambda nid: nodes[nid][2])
       top_node = top_node_at_station(x_station, nodes)
       exposed_height = nodes[top_node][1] - ROOF_ELEVATION
       tributaries.append(
           (x_station, tributary_length, exposed_height, deck_nodes)
       )
   return tributaries


def tributary_node_weights(
   nodes: Dict[int, Tuple[float, float, float]] = NODES,
   deck_node_ids: Sequence[int] = DECK_NODE_IDS,
) -> Dict[int, float]:
   """Map each deck node to half its station tributary length."""
   weights: Dict[int, float] = {}
   for _x, length, _height, station_nodes in deck_station_tributaries(
       nodes, deck_node_ids
   ):
       per_node = length / len(station_nodes)
       weights.update((node_id, per_node) for node_id in station_nodes)
   return weights


def wind_z_total_kN(cf_wind: float = CF_WIND) -> float:
   """Transverse wind resultant using assumed CF_WIND over exposed deck area."""
   return WIND_BASIC_PRESSURE_KPA * cf_wind * sum(
       length * exposed_height
       for _x, length, exposed_height, _nodes in deck_station_tributaries()
   )


def wind_x_total_kN(cf_wind: float = CF_WIND) -> float:
   """Longitudinal wind resultant: assumed quarter of transverse wind."""
   return WIND_X_REDUCTION_FACTOR * wind_z_total_kN(cf_wind)


def seismic_weight_kN(
   deck_member_ids: Sequence[str] = DECK_MEMBER_IDS,
   deck_dead_load_kN_per_m: float = 5.0,
) -> float:
   """Return structural self-weight plus deck dead-load resultant in kN."""
   self_weight = sum(
       member_properties(member_id)["density"]
       * member_properties(member_id)["A"]
       * member_length_m(member_id)
       for member_id, _ni, _nj in MEMBERS
   )
   deck_dead = sum(
       deck_dead_load_kN_per_m * member_length_m(member_id)
       for member_id in deck_member_ids
   )
   return self_weight + deck_dead


def seismic_base_shear_kN(
   deck_member_ids: Sequence[str] = DECK_MEMBER_IDS,
   deck_dead_load_kN_per_m: float = 5.0,
   *,
   cs: float = CS_ILLUSTRATIVE,
) -> float:
   """Illustrative seismic base shear using the supplied teaching coefficient."""
   return cs * seismic_weight_kN(
       deck_member_ids, deck_dead_load_kN_per_m
   )


def build_rev3_load_cases(
    roof_beam_members: Optional[Sequence[str]] = None,
    center_load_members: Optional[Sequence[str]] = None,
    *,
    deck_dead_kNm: float = 5.0,
    railway_live_kNm: float = 3.0,
    point_total_kN: float = 20.0,
    cf_wind: float = CF_WIND,
    cs: float = CS_ILLUSTRATIVE,
    self_weight_factor: float = -1.0,
    temperature_change_C: float = 15.0,
) -> List[LoadCase]:
    """Define the Rev. 3 teaching load cases for the active model geometry."""
    for name, value in (
        ("deck_dead_kNm", deck_dead_kNm),
        ("railway_live_kNm", railway_live_kNm),
        ("point_total_kN", point_total_kN),
        ("cf_wind", cf_wind),
        ("cs", cs),
    ):
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"{name} must be finite and nonnegative")
    if not math.isfinite(self_weight_factor) or self_weight_factor > 0:
        raise ValueError("self_weight_factor must be finite and nonpositive")
    if not math.isfinite(temperature_change_C):
        raise ValueError("temperature_change_C must be finite")
    if roof_beam_members is None:
        roof_beam_members = DECK_MEMBER_IDS
    if center_load_members is None:
        center_load_members = DECK_MEMBER_IDS
    valid_member_ids = {member_id for member_id, _, _ in MEMBERS}
    unknown_members = (
        set(roof_beam_members) | set(center_load_members)
    ) - valid_member_ids
    if unknown_members:
        raise ValueError(
            f"Load case configuration references unknown members: "
            f"{sorted(unknown_members)}"
        )
    center_load_member_ids = set(center_load_members)
    cases: List[LoadCase] = []

    # 1 — BRIDGE SELF-WEIGHT
    cases.append(LoadCase(
        id=1, name="BRIDGE SELF-WEIGHT", category="Dead Load",
        description=f"Gravity self-weight of all members, global Y, factor {self_weight_factor:g} "
                    "(W = gamma x A x L; gamma is the library WEIGHT density, g already included)",
        self_weight=SelfWeight(direction="Y", factor=self_weight_factor),
        symbol="D",
    ))

    # 2 — BRIDGE DECK DEAD LOAD (downward on deck members)
    cases.append(LoadCase(
        id=2, name="BRIDGE DECK DEAD LOAD", category="Dead Load",
        description=f"{deck_dead_kNm:g} kN/m uniformly distributed dead load on bridge deck members, global Y-",
        distributed_loads=[MemberDistributedLoad(mid, "Y-", deck_dead_kNm) for mid in roof_beam_members],
        symbol="D",
    ))

    # 3 — RAILWAY LIVE LOAD (simplified as a deck-member UDL)
    cases.append(LoadCase(
        id=3, name="RAILWAY LIVE LOAD", category="Live Load",
        description=f"{railway_live_kNm:g} kN/m uniformly distributed railway live load on bridge deck members, global Y-",
        distributed_loads=[MemberDistributedLoad(mid, "Y-", railway_live_kNm) for mid in roof_beam_members],
        symbol="L",
    ))

    # 4 — Point load distributed by deck-member tributary length.
    #     This preserves the legacy case resultant without targeting fixed IDs.
    member_lengths = {
        member_id: float(np.linalg.norm(
            np.asarray(NODES[node_j]) - np.asarray(NODES[node_i])
        ))
        for member_id, node_i, node_j in MEMBERS
        if member_id in center_load_member_ids
    }
    total_point_length = sum(member_lengths.values())
    if total_point_length <= 0.0:
        raise ValueError("Point-load distribution requires positive deck-member length")
    cases.append(LoadCase(
        id=4, name="BRIDGE DECK POINT LOAD", category="Member Point Load",
        description=f"{point_total_kN:g} kN point load distributed across the bridge deck by member "
                    "tributary length, global Y-",
        point_loads=[
            MemberPointLoad(
                member_id, 0.5, "Y-",
                point_total_kN * length / total_point_length,
            )
            for member_id, length in member_lengths.items()
        ],
        symbol="D", intended_total_kN=point_total_kN,
    ))

    tributaries = deck_station_tributaries()
    node_weights = tributary_node_weights()
    total_weight = sum(node_weights.values())
    target_nodes = sorted(node_weights)
    total_wind_z = wind_z_total_kN(cf_wind)
    total_wind_x = WIND_X_REDUCTION_FACTOR * total_wind_z

    # 5/6 — simplified wind actions from station-specific tributary exposed area.
    cases.append(LoadCase(
        id=5, name="BRIDGE WIND X", category="Wind",
        description=f"Longitudinal +X wind distributed over all {len(target_nodes)} "
                    f"deck nodes by tributary length; total = {WIND_X_REDUCTION_FACTOR:g} "
                    f"of transverse wind, CF_WIND={cf_wind:g} assumed. "
                    f"Site reference: v_b≈{WIND_BASIC_VELOCITY_MPS:.1f} m/s, "
                    f"q_b≈{WIND_BASIC_PRESSURE_KPA:.3f} kN/m² at {BRIDGE_SITE}. "
                    "(sign convention: +X = positive global X)",
        target_nodes=target_nodes,
        symbol="W", variant="X", intended_total_kN=total_wind_x,
    ))
    cases[-1].nodal_loads = [
        NodalLoad(
            nid,
            fx=total_wind_x * node_weights[nid] / total_weight,
            description="Bridge wind X tributary share",
        )
        for nid in target_nodes
    ]

    cases.append(LoadCase(
        id=6, name="BRIDGE WIND Z", category="Wind",
        description=f"Transverse +Z wind distributed over all {len(target_nodes)} "
                    f"deck nodes by station tributary area; CF_WIND={cf_wind:g} "
                    f"assumed. Site reference: v_b≈{WIND_BASIC_VELOCITY_MPS:.1f} m/s, "
                    f"q_b≈{WIND_BASIC_PRESSURE_KPA:.3f} kN/m² at {BRIDGE_SITE}. "
                    "(sign convention: +Z = positive global Z)",
        target_nodes=target_nodes,
        symbol="W", variant="Z", intended_total_kN=total_wind_z,
    ))
    cases[-1].nodal_loads = [
        NodalLoad(
            node_id,
            fz=WIND_BASIC_PRESSURE_KPA * cf_wind
               * length * height / len(station_nodes),
            description="Bridge wind Z station tributary share",
        )
        for _x, length, height, station_nodes in tributaries
        for node_id in station_nodes
    ]

    # 7/8 — illustrative seismic base shear distributed by deck tributary length.
    base_shear = seismic_base_shear_kN(roof_beam_members, deck_dead_kNm, cs=cs)
    cases.append(LoadCase(
        id=7, name="BRIDGE SEISMIC X", category="Seismic",
        description=f"Illustrative base shear distributed over all {len(target_nodes)} "
                    f"deck nodes by tributary length; Cs={cs:g} assumed, "
                    "not NSCP-derived or site-specific.",
        target_nodes=target_nodes,
        symbol="E", variant="X", intended_total_kN=base_shear,
    ))
    cases[-1].nodal_loads = [
        NodalLoad(
            nid,
            fx=base_shear * node_weights[nid] / total_weight,
            description="Bridge seismic X tributary share",
        )
        for nid in target_nodes
    ]

    cases.append(LoadCase(
        id=8, name="BRIDGE SEISMIC Z", category="Seismic",
        description=f"Illustrative base shear distributed over all {len(target_nodes)} "
                    f"deck nodes by tributary length; Cs={cs:g} assumed, "
                    "not NSCP-derived or site-specific.",
        target_nodes=target_nodes,
        symbol="E", variant="Z", intended_total_kN=base_shear,
    ))
    cases[-1].nodal_loads = [
        NodalLoad(
            nid,
            fz=base_shear * node_weights[nid] / total_weight,
            description="Bridge seismic Z tributary share",
        )
        for nid in target_nodes
    ]

    # 9 — TEMPERATURE +15 degC (self-straining; strain effect, not a force)
    all_members = [m for m, _, _ in MEMBERS]
    thermal_description = (
        "Uniform +15 degC temperature rise on all members"
        if temperature_change_C == 15.0 else
        f"Uniform {temperature_change_C:+g} degC temperature change on all members"
    )
    cases.append(LoadCase(
        id=9, name=f"BRIDGE TEMPERATURE {temperature_change_C:+g}", category="Temperature",
        description=f"{thermal_description}; thermal strain "
                    "eps_T = alpha x dT (alpha from each assigned material)",
        temperature_loads=[TemperatureLoad(all_members, temperature_change_C, load_case_id=9)],
        symbol="T", intended_total_kN=0.0,   # self-straining: zero net force
    ))

    return cases


def default_diaphragm(nodes: Dict[int, Tuple[float, float, float]],
                      elevation: float = ROOF_ELEVATION,
                      master_node: Optional[int] = None) -> Diaphragm:
    """Return the bridge's default, unconstrained diaphragm configuration."""
    members_at_level = find_diaphragm_nodes(nodes, elevation)
    if not members_at_level:
        members_at_level = sorted(nodes)
    master = master_node if master_node is not None else members_at_level[0]
    return Diaphragm(id="D1", name="BRIDGE DECK DIAPHRAGM", elevation=elevation,
                     master_node=master, constrained_nodes=[])

# --- Sparse analysis and validation ---
# Material/section properties come from the existing Rev. 2/4 libraries (no
# duplication). Self-weight uses W = unit weight x volume, unit weight in kN/m^3.
UNIT_WEIGHT_FALLBACK = 77.0   # kN/m^3 structural steel, if library value missing
IN2_TO_M2 = 0.0254 ** 2
IN4_TO_M4 = 0.0254 ** 4
KSI_TO_KPA = 6.894757e3       # 1 ksi = 6894.757 kPa = kN/m^2
KCF_TO_KNM3 = 0.157087        # 1 lb/ft^3 = 0.157087 kN/m^3
# NOTE: after the material-library column-shift fix (report item 1) the RISA
# 'density_kNm3' column now parses as UNIT WEIGHT in kN/m^3 (A36 Gr.36 ->
# 76.97 kN/m^3) and is used AS-IS. A stale kg/m^3->kN/m^3 conversion here
# (multiply by g/1000 = 0.0098) previously shrank every member weight by
# ~100x, making the whole frame "weigh" 0.29 kN instead of ~29 kN.

GLOBAL_DOFS = ["DX", "DY", "DZ", "RX", "RY", "RZ"]
RESTRAINED_TRANSLATIONS = {"DX", "DY", "DZ"}

# member_id -> (i-node, j-node); used by _member_eqs so member topology is
# looked up once instead of scanning MEMBERS on every call.
_MEMBER_NODE_MAP = {m: (ni, nj) for m, ni, nj in MEMBERS}


class _CondensedView:
    """Bundle of the static-condensation operator with its master mask.

    cm    : Cm — rows of the constraint matrix projected onto master DOFs
            (u_slave = cm @ u_master)
    T_sel : same matrix exposed for F_red = f_master + T_sel @ f_slave
            (transpose-superposition, identical to Cm.T projection here).
    """

    def __init__(self, C: np.ndarray, master_mask: np.ndarray):
        self.cm = C[:, master_mask]
        self.T_sel = self.cm


def _density_from_kcf(kcf: float) -> float:
    return float(kcf) * KCF_TO_KNM3


@lru_cache(maxsize=None)
def member_properties(member_id: str) -> Dict[str, float]:
    """A (m^2), Ix/Iy (m^4), E/G (kPa), density (kN/m^3) — from Rev. 2/4 libraries."""
    ni, nj = next((ni, nj) for m, ni, nj in MEMBERS if m == member_id)
    kind = member_type(member_id, ni, nj)
    sec = SECTIONS[member_section_id(member_id)]
    material_id = member_material_id(member_id)
    mat = MATERIALS[material_id]
    e_ksi = mat.get("E_ksi") or 29000.0
    g_ksi = mat.get("G_ksi") or 11345.0
    dens = mat.get("density_kNm3")
    if dens:
        dens = float(dens)                      # already kN/m^3 (WEIGHT density, g included)
    elif mat.get("density_kcf"):
        dens = _density_from_kcf(mat["density_kcf"])
    # Metric half of the AISC row (mm², 10^6 mm^4). Imperial in²·(0.0254)² is
    # 0.45% off the metric designation the spec names (W310X38.7, W250X49.1).
    if sec.get("A_mm2"):
        area = float(sec["A_mm2"]) * 1e-6
        ix = float(sec["Ix_1e6mm4"]) * 1e-6
        iy = float(sec["Iy_1e6mm4"]) * 1e-6
    else:
        area = sec["A_in2"] * IN2_TO_M2
        ix = sec["Ix_in4"] * IN4_TO_M4
        iy = sec["Iy_in4"] * IN4_TO_M4
    # E stored as MPa in the library; analysis unit is kPa so EA comes out in kN.
    modulus = float(mat["E_MPa"]) * 1e3 if mat.get("E_MPa") else e_ksi * KSI_TO_KPA
    shear = float(mat["G_MPa"]) * 1e3 if mat.get("G_MPa") else g_ksi * KSI_TO_KPA
    return {
        "A": area,
        "Ix": ix,   # strong axis inertia -> local bending z
        "Iy": iy,   # weak axis inertia  -> local bending y
        "E": modulus,
        "G": shear,
        "density": float(dens) if dens else UNIT_WEIGHT_FALLBACK,
        "weight_kg_m": float(sec["W_kgm"]) if sec.get("W_kgm") else None,
        "kind": kind,
        # thermal expansion from the RISA material library 'Therm. Coeff.' column
        # (stored as 1e-6/degC, e.g. 11.7) — MUST be scaled by 1e-6, never used raw
        "alpha": float(mat["therm_1e-6_C"]) * 1e-6,
        "material": material_id,
    }

# ----------------------------------------------------------------------
# Thermal load mechanics (self-straining effect — strain first, then force)
# ----------------------------------------------------------------------
def thermal_strain(alpha: float, dT: float) -> float:
    """eps_T = alpha x dT  (dimensionless, 1/1)."""
    return alpha * dT

def free_expansion(member_id: str, dT: float) -> float:
    """dL = eps_T x L  (m) — deformation if the member is FREE to expand."""
    p = member_properties(member_id)
    ni, nj = next((ni, nj) for m, ni, nj in MEMBERS if m == member_id)
    length, *_ = local_axes(ni, nj, 0.0)
    return thermal_strain(p["alpha"], dT) * length

def axial_rigidity(member_id: str) -> float:
    """EA in kN."""
    p = member_properties(member_id)
    return p["E"] * p["A"]              # kPa.m^2 = kN (no /1000 — E already in kPa)

def restrained_thermal_force(member_id: str, dT: float) -> float:
    """N = EA x alpha x dT (kN, COMPRESSION) if the member is FULLY restrained.

    Distinction preserved (req. 7):
      free                -> zero force, pure deformation dL = eps*L
      fully restrained    -> zero deformation, force N = EA*eps (compression)
      partially restrained-> STATICALLY INDETERMINATE: reported as indeterminate,
                             never guessed (needs the full stiffness solve).
    """
    return axial_rigidity(member_id) * thermal_strain(member_properties(member_id)["alpha"], dT)


def thermal_load_vector(member_id: str, dT: float) -> np.ndarray:
    """12-vector global equivalent thermal load: a SELF-EQUILIBRATING axial pair.

    Suppressing a +dT expansion requires an axial compressive pair in the LOCAL
    member axis:  F_i = -N on end i,  F_j = +N on end j  (N = EA*alpha*dT).
    Transformed to global axes the pair cancels exactly: net force = 0.
    """
    ni, nj = next((ni, nj) for m, ni, nj in MEMBERS if m == member_id)
    kind = member_type(member_id, ni, nj)
    beta = 90.0 if kind == "Column" else 0.0
    N = restrained_thermal_force(member_id, dT)
    f = np.zeros(12)
    f[0] = -N       # local axial at end i (compression pair)
    f[6] = +N       # local axial at end j
    return _embed(_rotation_matrix(ni, nj, beta)).T @ f


def build_dof_map() -> Tuple[Dict[Tuple[int, str], int], int]:
    """(node, dof_label) -> active equation number; all restrained DOFs map to -1.

    Support restraint flags, not node elevation, determine active degrees of
    freedom. Pinned supports restrain translations and leave rotations free.
    """
    dof_index: Dict[Tuple[int, str], int] = {}
    count = 0
    for nid in NODES:
        restraints = SUPPORTS.get(nid, (0, 0, 0, 0, 0, 0))
        for dof_number, label in enumerate(GLOBAL_DOFS):
            if restraints[dof_number]:
                dof_index[(nid, label)] = -1
            else:
                dof_index[(nid, label)] = count
                count += 1
    return dof_index, count


@lru_cache(maxsize=None)
def _rotation_matrix(ni: int, nj: int, beta: float) -> np.ndarray:
    """3x3 local->global direction cosines, reusing Rev. 2/4 local_axes()."""
    _, a1, a2, a3 = local_axes(ni, nj, beta)
    return np.vstack([a1, a2, a3])


def _frame_stiffness_local(E: float, G: float, A: float, Lx: float,
                           Iy_local: float, Iz_local: float, J: float) -> np.ndarray:
    """Standard 3D frame 12x12 local stiffness.

    DOF order per node: [ux, uy, uz, rx, ry, rz].
    Local bending about z (drives uy, rz) uses Iz_local = strong-axis Ix.
    Local bending about y (drives uz, ry) uses Iy_local = weak-axis Iy.
    J is supplied by the caller in m^4.
    """
    k = np.zeros((12, 12))
    ea = E * A / Lx
    k[0, 0] = k[6, 6] = ea
    k[0, 6] = k[6, 0] = -ea
    gj = G * J / Lx
    k[3, 3] = k[9, 9] = gj
    k[3, 9] = k[9, 3] = -gj
    # bending about local z: uy & rz  (standard beam FEF sign convention)
    bz = E * Iz_local / Lx
    k[1, 1] = k[7, 7] = 12 * bz / Lx ** 2
    k[1, 5] = k[5, 1] = k[1, 11] = k[11, 1] = 6 * bz / Lx
    k[5, 5] = k[11, 11] = 4 * bz
    k[5, 11] = k[11, 5] = 2 * bz
    k[1, 7] = k[7, 1] = -12 * bz / Lx ** 2
    k[5, 7] = k[7, 5] = k[7, 11] = k[11, 7] = -6 * bz / Lx
    # bending about local y: uz & ry (ry sign convention flips coupling terms)
    by = E * Iy_local / Lx
    k[2, 2] = k[8, 8] = 12 * by / Lx ** 2
    k[2, 4] = k[4, 2] = k[2, 10] = k[10, 2] = -6 * by / Lx
    k[4, 4] = k[10, 10] = 4 * by
    k[4, 8] = k[8, 4] = k[8, 10] = k[10, 8] = 6 * by / Lx
    k[2, 8] = k[8, 2] = -12 * by / Lx ** 2
    k[4, 10] = k[10, 4] = 2 * by
    return k


def _embed(R3: np.ndarray) -> np.ndarray:
    """Expand a 3x3 rotation to the 12x12 element transform."""
    T = np.zeros((12, 12))
    for block in range(4):
        T[block * 3:block * 3 + 3, block * 3:block * 3 + 3] = R3
    return T


def element_stiffness_global(member_id: str) -> Tuple[np.ndarray, np.ndarray]:
    """(12x12 global stiffness, 12x12 transform) for the active torsion convention."""
    return _element_stiffness_for_torsion(member_id, resolve_torsion(member_section_id(member_id)))


@lru_cache(maxsize=None)
def _element_stiffness_for_torsion(member_id: str, torsion: TorsionProperties):
    ni, nj = next((ni, nj) for m, ni, nj in MEMBERS if m == member_id)
    kind = member_type(member_id, ni, nj)
    beta = 90.0 if kind == "Column" else 0.0
    length, *_ = local_axes(ni, nj, beta)
    p = member_properties(member_id)
    J = torsion.effective_m4
    kl = _frame_stiffness_local(p["E"], p["G"], p["A"], length,
                                Iy_local=p["Iy"], Iz_local=p["Ix"], J=J)
    R = _rotation_matrix(ni, nj, beta)
    T = _embed(R)
    kg = T.T @ kl @ T
    kg.flags.writeable = False   # cached: callers must not mutate
    return kg, T


element_stiffness_global.cache_clear = _element_stiffness_for_torsion.cache_clear
element_stiffness_global.cache_info = _element_stiffness_for_torsion.cache_info
_element_stiffness_readonly = element_stiffness_global


# ----------------------------------------------------------------------
# Equivalent nodal loads (requirement 4 — consistent formulation)
# ----------------------------------------------------------------------
def _global_dir(direction: str) -> np.ndarray:
    return np.array(DIRECTIONS[direction], dtype=float)


def equivalent_nodal_forces_distributed(member_id: str,
                                        load: MemberDistributedLoad) -> np.ndarray:
    """Uniform line load in a GLOBAL direction -> 12-vector of equivalent nodal loads (kN, kN.m).

    Standard fixed-end-force formulas in local coordinates, transformed back to
    global. Translational resultant per end = w*L/2 (exact for uniform loads).
    """
    ni, nj = next((ni, nj) for m, ni, nj in MEMBERS if m == member_id)
    kind = member_type(member_id, ni, nj)
    beta = 90.0 if kind == "Column" else 0.0
    length, a1, a2, a3 = local_axes(ni, nj, beta)
    w = load.magnitude * _global_dir(load.direction)
    wl = np.array([np.dot(w, a1), np.dot(w, a2), np.dot(w, a3)])
    f = np.zeros(12)
    # Consistent fixed-end forces (positive local load). Axial resultant is wL,
    # not a self-cancelling pair. Moments match the stiffness sign convention:
    # Mz_i = +w_y L^2/12, Mz_j = -w_y L^2/12; My flips with the ry coupling.
    f[0] = f[6] = wl[0] * length / 2
    fy, fz = wl[1], wl[2]
    f[1] = f[7] = fy * length / 2
    f[5] = fy * length ** 2 / 12
    f[11] = -fy * length ** 2 / 12
    f[2] = f[8] = fz * length / 2
    f[4] = -fz * length ** 2 / 12
    f[10] = fz * length ** 2 / 12
    return _embed(_rotation_matrix(ni, nj, beta)).T @ f


def equivalent_nodal_forces_point(member_id: str, load: MemberPointLoad) -> np.ndarray:
    """Point load P at a = location*L -> equivalent end forces (no new node).

    FEF formulas: transverse end reactions P*b^2(3a+b)/L^3 etc.; the load's
    conceptual location (e.g. member center) is preserved for the viewer.
    """
    ni, nj = next((ni, nj) for m, ni, nj in MEMBERS if m == member_id)
    kind = member_type(member_id, ni, nj)
    beta = 90.0 if kind == "Column" else 0.0
    length, a1, a2, a3 = local_axes(ni, nj, beta)
    a = load.location * length
    b = length - a
    p = load.magnitude * _global_dir(load.direction)
    pl = np.array([np.dot(p, a1), np.dot(p, a2), np.dot(p, a3)])
    f = np.zeros(12)
    L2, L3 = length ** 2, length ** 3
    f[0] = pl[0] * b / length
    f[6] = pl[0] * a / length
    fy, fz = pl[1], pl[2]
    f[1] = fy * b ** 2 * (3 * a + b) / L3
    f[7] = fy * a ** 2 * (3 * b + a) / L3
    f[5] = fy * a * b ** 2 / L2
    f[11] = -fy * a ** 2 * b / L2
    f[2] = fz * b ** 2 * (3 * a + b) / L3
    f[8] = fz * a ** 2 * (3 * b + a) / L3
    f[4] = -fz * a * b ** 2 / L2
    f[10] = fz * a ** 2 * b / L2
    return _embed(_rotation_matrix(ni, nj, beta)).T @ f


def self_weight_force(member_id: str, case: LoadCase) -> Tuple[np.ndarray, float]:
    """Self-weight equivalent nodal loads for one member.

    W = unit weight x A x L (kN), applied in the case's gravity direction
    (global Y- times factor -1 -> downward). Returned: (12-vector global, weight kN).
    """
    ni, nj = next((ni, nj) for m, ni, nj in MEMBERS if m == member_id)
    kind = member_type(member_id, ni, nj)
    beta = 90.0 if kind == "Column" else 0.0
    length, a1, a2, a3 = local_axes(ni, nj, beta)
    p = member_properties(member_id)
    weight = p["density"] * p["A"] * length
    # direction is a bare axis name ("Y"); factor carries the sign explicitly
    g = np.array({"X": (1.0, 0, 0), "Y": (0, 1.0, 0), "Z": (0, 0, 1.0)}[case.self_weight.direction]) * case.self_weight.factor
    wl = np.array([np.dot(g * weight, a1), np.dot(g * weight, a2), np.dot(g * weight, a3)])
    f = np.zeros(12)
    f[0] = f[6] = wl[0] / 2
    f[1] = f[7] = wl[1] / 2
    f[2] = f[8] = wl[2] / 2
    # W*L/12, not W*L/8. L/8 is the simple-span moment, not the fixed-end moment.
    f[5] = wl[1] * length / 12
    f[11] = -wl[1] * length / 12
    f[4] = -wl[2] * length / 12
    f[10] = wl[2] * length / 12
    return _embed(_rotation_matrix(ni, nj, beta)).T @ f, weight


# ----------------------------------------------------------------------
# FrameModel — assembler + solver with diaphragm constraints
# ----------------------------------------------------------------------
@dataclass
class AnalysisResult:
    load_case_id: int
    load_case_name: str
    displacements: np.ndarray
    reactions: Dict[int, np.ndarray]
    totals: Dict[str, float]
    equilibrium_error: float
    summary: str = ""
    reaction_moments: Dict[int, np.ndarray] = field(default_factory=dict)
    equilibrium: Optional[Equilibrium] = None


class FrameModel:
    """CSV-backed structural model with loads and an optional diaphragm."""

    def __init__(self, load_cases: Sequence[LoadCase],
                 diaphragm: Optional[Diaphragm] = None):
        self.load_cases = list(load_cases)
        self.diaphragm = (
            diaphragm if diaphragm is not None else default_diaphragm(NODES)
        )
        self.dof_map, self.n_active = build_dof_map()
        self._node_index = {node: i for i, node in enumerate(sorted(NODES))}
        self._validate_references()
        self.diagnostic_warnings: list[str] = []
        self.timings: dict[str, float] = {}
        self.scaled_condition: Optional[float] = None
        self.combination_equilibrium: dict[int, Equilibrium] = {}
        self.torsion_sections = tuple(
            resolve_torsion(section_id)
            for section_id in sorted({member_section_id(mid) for mid, _, _ in MEMBERS})
        )
        # Performance caches (structure is immutable after __init__):
        self._K_cache = None                                  # active-DOF CSR K
        self._K_full_cache = None                             # full-DOF CSR K
        self._Kred_cache: Optional[tuple] = None              # reduced system
        self._Kred_factor_cache: Optional[object] = None      # factorization of K_red
        self._member_eqs_cache: Dict[str, List[int]] = {}     # member -> active DOF eqs
        self._load_vector_cache: Dict[int, Tuple[str, np.ndarray, np.ndarray, Dict[str, float]]] = {}

    # ---------------- stiffness assembly ----------------
    def _verify_torsion_snapshot(self):
        if any(resolve_torsion(entry.section_id) != entry for entry in self.torsion_sections):
            raise DatabaseError("Torsional properties changed; reopen or create a new analysis model")

    def assemble_stiffness(self):
        """Assemble the active-DOF CSR stiffness matrix (cached per model)."""
        self._verify_torsion_snapshot()
        if self._K_cache is not None:
            return self._K_cache
        from scipy.sparse import coo_matrix

        rows, columns, values = [], [], []
        for member_id, ni, nj in MEMBERS:
            kg, _ = element_stiffness_global(member_id)
            idx = self._member_eqs(member_id)
            pos = [i for i, e in enumerate(idx) if e >= 0]
            active_eqs = [e for e in idx if e >= 0]
            sub = kg[np.ix_(pos, pos)]
            rr, cc = np.meshgrid(active_eqs, active_eqs, indexing="ij")
            rows.extend(rr.ravel())
            columns.extend(cc.ravel())
            values.extend(sub.ravel())
        K = coo_matrix(
            (values, (rows, columns)), shape=(self.n_active, self.n_active)
        ).tocsr()
        K.sum_duplicates()
        K.eliminate_zeros()
        self._K_cache = K
        return K

    # ---------------- validation (requirement 13) ----------------
    def _validate_references(self):
        member_ids = {m for m, _, _ in MEMBERS}
        for case in self.load_cases:
            for dl in case.distributed_loads + case.point_loads:
                if dl.member_id not in member_ids:
                    raise ValueError(f"Load case {case.id} ({case.name}): unknown member {dl.member_id}")
            for nl in case.nodal_loads:
                if nl.node_id not in NODES:
                    raise ValueError(f"Load case {case.id} ({case.name}): unknown node {nl.node_id}")
        d = self.diaphragm
        if d.master_node not in NODES or any(n not in NODES for n in d.constrained_nodes):
            raise ValueError(f"Diaphragm {d.id}: unknown node reference")
        if d.master_node in d.constrained_nodes or len(set(d.constrained_nodes)) != len(d.constrained_nodes):
            raise ValueError(f"Diaphragm {d.id}: duplicate slave or master listed as slave")
        if RELEASES:
            raise ValueError("Member end releases are unsupported")

    # ---------------- member equation indices ----------------
    def _member_eqs(self, member_id: str) -> List[int]:
        cached = self._member_eqs_cache.get(member_id)
        if cached is not None:
            return cached
        ni, nj = _MEMBER_NODE_MAP[member_id]
        eqs = [self.dof_map[(ni, lab)] for lab in GLOBAL_DOFS] + \
              [self.dof_map[(nj, lab)] for lab in GLOBAL_DOFS]
        self._member_eqs_cache[member_id] = eqs
        return eqs

    # ---------------- load vector assembly ----------------
    @staticmethod
    def _case_load_signature(case):
        # Dataclass load fields contain scalar inputs and thermal member ID lists.
        # Capture values, including in-place edits, without holding mutable references.
        return repr((case.self_weight, case.nodal_loads, case.distributed_loads,
                     case.point_loads, case.temperature_loads))

    def _load_vectors(self, case: LoadCase) -> Tuple[np.ndarray, np.ndarray, Dict[str, float]]:
        """Assemble the load vectors for one load case.

        Returns (f, f_full, totals):
          f       — active-DOF load vector used by the stiffness solve;
          f_full  — the COMPLETE 6-DOF-per-node applied-load vector, including
                    loads that act directly on restrained (pinned) support DOFs.
                    Those loads deform nothing, but they MUST enter the reaction
                    equation R = K u − F and the global equilibrium sum; otherwise
                    self-weight on base beams / column bottoms silently vanishes
                    and the structure only carries ~half its own weight.
          totals  — component magnitudes in kN for the validation summary (req. 13).
        """
        signature = self._case_load_signature(case)
        cached = self._load_vector_cache.get(id(case))
        if cached is not None and cached[0] == signature:
            return cached[1].copy(), cached[2].copy(), dict(cached[3])
        f = np.zeros(self.n_active)
        f_full = np.zeros(len(NODES) * 6)
        totals = {"self_weight": 0.0, "distributed": 0.0, "point": 0.0, "nodal": 0.0,
                  "thermal": 0.0}

        def add_member_vector(member_id: str, vec: np.ndarray, key: str, weight: float = 0.0):
            for eq, val in zip(self._member_eqs(member_id), vec):
                if eq >= 0:
                    f[eq] += val
            ni, nj = _MEMBER_NODE_MAP[member_id]
            full_slots = [self._node_index[ni] * 6 + d for d in range(6)] + [self._node_index[nj] * 6 + d for d in range(6)]
            for slot, val in zip(full_slots, vec):
                f_full[slot] += val
            trans = vec[[0, 1, 2, 6, 7, 8]].reshape(2, 3).sum(axis=0)
            if key in ("self_weight", "thermal"):
                totals[key] += weight      # report the physical magnitude
            else:
                totals[key] += float(np.linalg.norm(trans))

        if case.self_weight:
            for member_id, _, _ in MEMBERS:
                vec, weight = self_weight_force(member_id, case)
                add_member_vector(member_id, vec, "self_weight", weight)
        for dl in case.distributed_loads:
            add_member_vector(dl.member_id,
                              equivalent_nodal_forces_distributed(dl.member_id, dl), "distributed")
        for pl in case.point_loads:
            add_member_vector(pl.member_id,
                              equivalent_nodal_forces_point(pl.member_id, pl), "point")
        for nl in case.nodal_loads:
            base = self._node_index[nl.node_id] * 6
            for d, (label, val) in enumerate(zip(GLOBAL_DOFS, nl.vector())):
                eq = self.dof_map[(nl.node_id, label)]
                if eq >= 0:
                    f[eq] += val
                f_full[base + d] += val
            totals["nodal"] += float(np.linalg.norm(np.array(nl.vector()[:3])))
        # temperature loads: self-equilibrating axial pairs — net force stays 0
        for tl in case.temperature_loads:
            for member_id in tl.member_ids:
                vec = thermal_load_vector(member_id, tl.temperature_change)
                add_member_vector(member_id, vec, "thermal",
                                  weight=restrained_thermal_force(
                                      member_id, tl.temperature_change))
        self._transfer_diaphragm_loads(f)
        f.flags.writeable = False
        f_full.flags.writeable = False
        self._load_vector_cache[id(case)] = (signature, f, f_full, totals)
        return f.copy(), f_full.copy(), dict(totals)

    def load_vector(self, case: LoadCase) -> Tuple[np.ndarray, Dict[str, float]]:
        """Active-DOF load vector + component totals for one load case (public API)."""
        f, _f_full, totals = self._load_vectors(case)
        return f, dict(totals)

    # ---------------- diaphragm (Phase 4) ----------------
    def _diaphragm_constraints(self) -> List[Tuple[Tuple[int, str], List[Tuple[Tuple[int, str], float]]]]:
        """Rigid-plane constraint equations, u_slave = sum(coef * u_master).

        Kinematics about the vertical axis through the master node:
            UX(s) = UX(m) + ( z_s - z_m ) * RY(m)
            UZ(s) = UZ(m) - ( x_s - x_m ) * RY(m)
            RY(s) = RY(m)
        Coupled DOFs: UX, UZ, RY (documented in Diaphragm.degrees_of_freedom).
        """
        d = self.diaphragm
        xm, ym, zm = NODES[d.master_node]
        # dof_map labels translations as DX/DY/DZ; diaphragm kinematics uses UX/UZ
        label = {"UX": "DX", "UZ": "DZ", "RY": "RY"}
        constraints = []
        for nid in d.constrained_nodes:
            x, y, z = NODES[nid]
            constraints.append(((nid, label["UX"]), [((d.master_node, label["UX"]), 1.0),
                                                      ((d.master_node, label["RY"]), z - zm)]))
            constraints.append(((nid, label["UZ"]), [((d.master_node, label["UZ"]), 1.0),
                                                      ((d.master_node, label["RY"]), -(x - xm))]))
            constraints.append(((nid, label["RY"]), [((d.master_node, label["RY"]), 1.0)]))
        return constraints

    def _transfer_diaphragm_loads(self, f: np.ndarray):
        """Equivalent load transfer: F_master = T^T F_slave (linearity)."""
        for (slave_dof, terms) in self._diaphragm_constraints():
            s_eq = self.dof_map[slave_dof]
            if s_eq < 0:
                continue
            acc = f[s_eq]
            f[s_eq] = 0.0
            for (m_dof, coef) in terms:
                m_eq = self.dof_map[m_dof]
                if m_eq >= 0:
                    f[m_eq] += acc * coef

    def _constraint_matrix(self):
        """Sparse C (n_slave x n_active): u_slave = C u_master."""
        from scipy.sparse import coo_matrix

        rows, columns, values, labels = [], [], [], []
        constraints = sorted(self._diaphragm_constraints(), key=lambda item: self.dof_map[item[0]])
        for slave_dof, terms in constraints:
            s_eq = self.dof_map[slave_dof]
            if s_eq < 0:
                continue
            row = len(labels)
            rows.append(row)
            columns.append(s_eq)
            values.append(-1.0)
            for (m_dof, coef) in terms:
                m_eq = self.dof_map[m_dof]
                if m_eq >= 0:
                    rows.append(row)
                    columns.append(m_eq)
                    values.append(coef)
            labels.append(slave_dof)
        C = coo_matrix(
            (values, (rows, columns)), shape=(len(labels), self.n_active)
        ).tocsr()
        C.sum_duplicates()
        return C, labels

    def _reduced_system_cached(self):
        """Condensed (K_red, master_mask, slave_eqs, C-view) — computed once.

        K is fixed for the model, so the condensation and its factorization
        inputs are identical for every load case and combination.
        """
        self._verify_torsion_snapshot()
        if self._Kred_cache is not None:
            return self._Kred_cache
        start = perf_counter()
        if not self.diaphragm.constrained_nodes:
            self.diagnostic_warnings.extend(restraint_check(NODES, MEMBERS, SUPPORTS))
        self.timings["restraint_check_s"] = perf_counter() - start
        start = perf_counter()
        K = self.assemble_stiffness()
        self.timings["active_assembly_s"] = perf_counter() - start
        K_red, _F_red, master_mask, slave_eqs, C, labels = self._reduced_system(
            K, np.zeros(self.n_active)
        )
        diagonal = K_red.diagonal()
        if not len(diagonal) or not np.isfinite(K_red.data).all():
            raise StabilityError("Empty or nonfinite reduced stiffness matrix")
        if np.any(diagonal <= 0):
            nodes = self._instability_node_ids(np.array([], dtype=int), None, master_mask, K_red)
            raise StabilityError(f"Unsupported zero stiffness DOFs or mechanism near nodes {nodes}")
        start = perf_counter()
        try:
            from scipy.sparse.linalg import splu
            factor = splu(K_red.tocsc())
            pivots = np.abs(factor.U.diagonal())
            largest = float(pivots.max()) if pivots.size else 0.0
            weak_pivots = np.flatnonzero(
                pivots <= max(largest * 1e-12, np.finfo(float).tiny)
            )
            if largest == 0.0 or weak_pivots.size:
                nodes = self._instability_node_ids(
                    weak_pivots, factor, master_mask, K_red
                )
                raise RuntimeError(
                    "Structural mechanism detected: near-zero stiffness pivot; "
                    f"inspect node IDs {nodes}."
                )
        except RuntimeError as error:
            if "Structural mechanism detected" in str(error):
                raise
            nodes = self._instability_node_ids(
                np.array([], dtype=int), None, master_mask, K_red
            )
            raise RuntimeError(
                "Structural mechanism detected during sparse factorization; "
                f"inspect node IDs {nodes}. Original solver error: {error}"
            ) from error
        self.timings["factorization_s"] = perf_counter() - start
        start = perf_counter()
        self._matrix_norm = float(abs(K_red).sum(axis=1).max())
        self.scaled_condition = scaled_stiffness_condition(K_red, factor)
        if not np.isfinite(self.scaled_condition):
            raise StabilityError("Nonfinite scaled stiffness condition estimate")
        if self.scaled_condition > 1e10:
            self.diagnostic_warnings.append(
                f"Ill-conditioned scaled stiffness (one-norm estimate {self.scaled_condition:.3g})"
            )
        self.timings["conditioning_s"] = perf_counter() - start
        self._Kred_cache = (K_red, master_mask, slave_eqs,
                            _CondensedView(C, master_mask))
        self._Kred_factor_cache = factor
        try:
            self._smoke_solve_case1(master_mask, slave_eqs, C)
        except (RuntimeError, ValueError):
            self._Kred_cache = self._Kred_factor_cache = None
            raise
        return self._Kred_cache

    def _instability_node_ids(self, weak_pivots, factor, master_mask, K_red):
        active_eqs = np.flatnonzero(master_mask)
        if len(weak_pivots) and factor is not None:
            reduced_eqs = np.argsort(factor.perm_c)[weak_pivots]
            active_eqs = active_eqs[reduced_eqs]
        else:
            diagonal = np.abs(K_red.diagonal())
            if diagonal.size:
                lowest = np.argsort(diagonal)[: min(12, diagonal.size)]
                active_eqs = active_eqs[lowest]
        eq_to_node = {}
        for (node_id, _label), equation in self.dof_map.items():
            if equation >= 0:
                eq_to_node[equation] = node_id
        node_ids = sorted({eq_to_node[int(eq)] for eq in active_eqs if int(eq) in eq_to_node})
        return node_ids[:20] or sorted(SUPPORTS)

    def _smoke_solve_case1(self, master_mask, slave_eqs, C):
        case1 = next((case for case in self.load_cases if case.id == 1), None)
        if case1 is None:
            return
        try:
            force, _full_force, _totals = self._load_vectors(case1)
            cm = C[:, master_mask]
            reduced_force = force[master_mask]
            if slave_eqs:
                reduced_force = reduced_force + cm.T @ force[slave_eqs]
            displacement = self._Kred_factor_cache.solve(
                np.asarray(reduced_force).reshape(-1)
            )
            if not np.all(np.isfinite(displacement)):
                raise RuntimeError("smoke solve produced non-finite displacements")
        except (RuntimeError, ValueError, np.linalg.LinAlgError) as error:
            nodes = self._instability_node_ids(
                np.array([], dtype=int), None, master_mask, self._Kred_cache[0]
            )
            raise RuntimeError(
                "Case 1 self-weight stability smoke solve failed; "
                f"inspect node IDs {nodes}. Original solver error: {error}"
            ) from error

    def _reduced_system(self, K, f: np.ndarray):
        """Static condensation of slave DOFs using the constraint matrix."""
        C, labels = self._constraint_matrix()
        slave_eqs = sorted({self.dof_map[d] for d in labels if self.dof_map[d] >= 0})
        master_mask = np.ones(self.n_active, dtype=bool)
        master_mask[slave_eqs] = False
        if not slave_eqs:
            return K, f.copy(), master_mask, [], C, labels
        Cm = C[:, master_mask]
        K_mm = K[master_mask, :][:, master_mask]
        K_ms = K[master_mask, :][:, slave_eqs]
        K_sm = K[slave_eqs, :][:, master_mask]
        K_ss = K[slave_eqs, :][:, slave_eqs]
        # Kred = T^T K T with T = [I; Cm]  (slave = Cm on masters):
        #   K_mm + K_ms Cm + Cm^T K_sm + Cm^T K_ss Cm
        K_red = (K_mm + K_ms @ Cm + Cm.T @ K_sm + Cm.T @ K_ss @ Cm).tocsr()
        F_red = f[master_mask] + Cm.T @ f[slave_eqs]
        return K_red, F_red, master_mask, slave_eqs, C, labels

    # ---------------- per-case analysis ----------------
    def solve_case(self, case: LoadCase) -> AnalysisResult:
        """Solve K u = F for one load case with diaphragm constraints enforced."""
        f, f_full, totals = self._load_vectors(case)
        K_red, master_mask, slave_eqs, C = self._reduced_system_cached()
        Cm = C.cm
        F_red = f[master_mask] + (Cm.T @ f[slave_eqs] if slave_eqs else 0.0)
        u_m = self._Kred_factor_cache.solve(
            np.asarray(F_red).reshape(-1)
        )
        u = np.zeros(self.n_active)
        backward = check_linear_solution(K_red, u_m, np.asarray(F_red).ravel(), self._matrix_norm)
        u[master_mask] = u_m
        if slave_eqs:
            u[slave_eqs] = np.asarray(Cm @ u_m).reshape(-1)
        actions = self._compute_reactions(u, f_full, include_moments=True)
        reactions = {node: action[:3] for node, action in actions.items()}
        reaction_moments = {node: action[3:] for node, action in actions.items()
                            if any(SUPPORTS[node][3:])}
        total_applied = sum(totals.values())
        reaction_sum = np.zeros(3)
        for r in reactions.values():
            reaction_sum += r
        # Global equilibrium check (req. 17): sum(reactions) must balance the FULL
        # applied force vector, i.e. the translational components at EVERY node —
        # including loads applied directly on the pinned supports (self-weight on
        # base beams / column bottoms), which deform nothing but still load the
        # supports and must appear in the equilibrium sum.
        applied_sum = f_full.reshape(len(NODES), 6)[:, :3].sum(axis=0)
        eq_err = float(np.abs(reaction_sum + applied_sum).max())
        summary = (f"Load Case {case.id} / '{case.name}' | self-weight "
                   f"{totals['self_weight']:.3f} kN | distributed "
                   f"{totals['distributed']:.3f} kN | point {totals['point']:.3f} kN | "
                   f"nodal {totals['nodal']:.3f} kN | total applied {total_applied:.3f} kN | "
                   f"|sum reactions| {np.linalg.norm(reaction_sum):.3f} kN | "
                   f"equilibrium error {eq_err:.2e} kN")
        equilibrium = self.equilibrium(u, f_full, actions=actions, backward_error=backward)
        return AnalysisResult(case.id, case.name, u, reactions, totals, eq_err, summary,
                              reaction_moments, equilibrium)

    def _compute_reactions(self, u: np.ndarray, f_full: np.ndarray, *,
                           include_moments: bool = False) -> Dict[int, np.ndarray]:
        """Support forces, with optional moments, from R = K_full u - F_full.

        F_full is the COMPLETE applied nodal-load vector (all 6 DOFs of every
        node), so loads applied directly on the pinned supports contribute to the
        reactions instead of being silently dropped.
        """
        matrix, displacement = self._full_system(u)
        constraints = self._constraint_actions(matrix @ displacement - f_full)
        reactions: Dict[int, np.ndarray] = {}
        for nid, restraints in SUPPORTS.items():
            slot = self._node_index[nid] * 6
            residual = np.asarray(matrix[slot:slot + 6, :] @ displacement).ravel() - f_full[slot:slot + 6]
            if constraints is not None:
                residual -= constraints[self._node_index[nid]]
            reactions[nid] = np.asarray([
                residual[dof] if restraints[dof] else 0.0
                for dof in range(6 if include_moments else 3)
            ])
        return reactions

    def _full_system(self, u):
        n_total = len(NODES) * 6
        if self._K_full_cache is None:
            start = perf_counter()
            from scipy.sparse import coo_matrix

            rows, columns, values = [], [], []
            for member_id, ni, nj in MEMBERS:
                kg, _ = element_stiffness_global(member_id)
                idx = [self._node_index[ni] * 6 + d for d in range(6)] + [self._node_index[nj] * 6 + d for d in range(6)]
                rr, cc = np.meshgrid(idx, idx, indexing="ij")
                rows.extend(rr.ravel())
                columns.extend(cc.ravel())
                values.extend(kg.ravel())
            K_full = coo_matrix(
                (values, (rows, columns)), shape=(n_total, n_total)
            ).tocsr()
            K_full.sum_duplicates()
            K_full.eliminate_zeros()
            self._K_full_cache = K_full
            self.timings["full_assembly_s"] = perf_counter() - start
        K_full = self._K_full_cache
        u_full = np.zeros(n_total)
        for (nid, label), eq in self.dof_map.items():
            slot = self._node_index[nid] * 6 + GLOBAL_DOFS.index(label)
            if eq >= 0:
                u_full[slot] = u[eq]
        return K_full, u_full

    def _constraint_actions(self, residual):
        if not self.diaphragm.constrained_nodes:
            return None
        actions = np.zeros((len(NODES), 6))
        raw = residual.reshape(-1, 6)
        for slave, terms in self._diaphragm_constraints():
            if self.dof_map[slave] < 0:
                continue
            node, label = slave
            slot = GLOBAL_DOFS.index(label)
            force = raw[self._node_index[node], slot]
            actions[self._node_index[node], slot] += force
            for (master, axis), coefficient in terms:
                actions[self._node_index[master], GLOBAL_DOFS.index(axis)] -= coefficient * force
        return actions

    def equilibrium(self, u, f_full, *, actions=None, backward_error=0.0,
                    reference=(0.0, 0.0, 0.0)):
        start = perf_counter()
        if actions is None:
            actions = self._compute_reactions(u, f_full, include_moments=True)
        matrix, displacement = self._full_system(u)
        internal = matrix @ displacement
        result = check_equilibrium(NODES, f_full, actions, internal, backward_error,
                                   reference, self._constraint_actions(internal - f_full))
        self.timings["equilibrium_s"] = self.timings.get("equilibrium_s", 0.0) + perf_counter() - start
        if result.status == "fail":
            raise StabilityError(
                f"Equilibrium check failed: force {result.force_norm:.3g} kN, "
                f"moment {result.moment_norm:.3g} kN.m; joint forces at N{result.joint_force_node}, "
                f"joint moments at N{result.joint_moment_node}"
            )
        return result

    # ---------------- combinations (requirement 15: reference, not duplicate) --
    def combination_load_vector(self, combo: LoadCombination) -> np.ndarray:
        # superposition of cached per-case vectors — no load duplication (req. 15)
        cases_by_id = {c.id: c for c in self.load_cases}
        F = np.zeros(self.n_active)
        for case_id, factor in combo.factors.items():
            if case_id not in cases_by_id:
                raise ValueError(f"Combination {combo.name}: references missing load case {case_id}")
            F += factor * self.load_vector(cases_by_id[case_id])[0]
        return F

    def load_vector_cached_combo(self, combo: LoadCombination):
        """combination_load_vector memoized per combination (F is identical every solve)."""
        if not hasattr(self, "_combo_vec_cache"):
            self._combo_vec_cache = {}
        cases = {case.id: case for case in self.load_cases}
        key = tuple((case_id, factor, self._case_load_signature(cases[case_id]))
                    for case_id, factor in combo.factors.items() if case_id in cases)
        if len(key) != len(combo.factors):
            missing = next(case_id for case_id in combo.factors if case_id not in cases)
            raise ValueError(f"Combination {combo.name}: references missing load case {missing}")
        cached = self._combo_vec_cache.get(combo.id)
        if cached is None or cached[0] != key:
            force = self.combination_load_vector(combo)
            force.flags.writeable = False
            cached = self._combo_vec_cache[combo.id] = (key, force)
        return cached[1]

    def solve_combination(self, combo: LoadCombination) -> Tuple[np.ndarray, np.ndarray]:
        """(combined load vector, displacement vector) for one combination."""
        F = self.load_vector_cached_combo(combo)
        K_red, master_mask, slave_eqs, Cv = self._reduced_system_cached()
        F_red = F[master_mask]
        if slave_eqs:
            F_red = F_red + Cv.T_sel.T @ F[slave_eqs]
        u_m = self._Kred_factor_cache.solve(np.asarray(F_red).reshape(-1))
        backward = check_linear_solution(K_red, u_m, np.asarray(F_red).ravel(), self._matrix_norm)
        u = np.zeros(self.n_active)
        u[master_mask] = u_m
        if slave_eqs:
            u[slave_eqs] = Cv.cm @ u_m
        full = np.zeros(len(NODES) * 6)
        cases = {case.id: case for case in self.load_cases}
        for case_id, factor in combo.factors.items():
            full += factor * self._load_vectors(cases[case_id])[1]
        self.combination_equilibrium[combo.id] = self.equilibrium(u, full, backward_error=backward)
        return F.copy(), u


# ----------------------------------------------------------------------
# Validation report (requirement 13) + workflow driver (requirement 16)
# ----------------------------------------------------------------------
def member_length_m(member_id: str) -> float:
    ni, nj = _MEMBER_NODE_MAP[member_id]
    length, *_ = local_axes(ni, nj, 0.0)
    return length


def structural_self_weight() -> float:
    """Total frame weight W = gamma * A * L (kN). gamma is a WEIGHT density."""
    total = 0.0
    for member_id, _, _ in MEMBERS:
        p = member_properties(member_id)
        total += p["density"] * p["A"] * member_length_m(member_id)
    return total


def shape_weight_crosscheck() -> float:
    """Same weight from the shape table (kg/m) times g. Independent of gamma*A."""
    g = 9.80665
    total = 0.0
    for member_id, _, _ in MEMBERS:
        p = member_properties(member_id)
        if not p.get("weight_kg_m"):
            raise ValueError(f"{member_id} has no kg/m shape weight")
        total += p["weight_kg_m"] * member_length_m(member_id) * g / 1000.0
    return total


def applied_resultant(case: LoadCase) -> np.ndarray:
    """Global force resultant of every equivalent nodal load, including supports.

    Restrained DOFs are omitted from the solver vector; the audit must still
    see them, or self-weight on the base would look like it vanished.
    """
    resultant = np.zeros(3)

    def add(vec: np.ndarray) -> None:
        nonlocal resultant
        resultant += vec.reshape(2, 6)[:, :3].sum(axis=0)

    if case.self_weight:
        for member_id, _, _ in MEMBERS:
            vec, _weight = self_weight_force(member_id, case)
            add(vec)
    for distributed in case.distributed_loads:
        add(equivalent_nodal_forces_distributed(distributed.member_id, distributed))
    for point in case.point_loads:
        add(equivalent_nodal_forces_point(point.member_id, point))
    for nodal in case.nodal_loads:
        resultant += np.array([nodal.fx, nodal.fy, nodal.fz], dtype=float)
    for thermal in case.temperature_loads:
        for member_id in thermal.member_ids:
            add(thermal_load_vector(member_id, thermal.temperature_change))
    return resultant


def intended_resultant(case: LoadCase) -> np.ndarray:
    """Resultant declared by the load definition, before any solver."""
    resultant = np.zeros(3)
    if case.self_weight:
        axis = {"X": 0, "Y": 1, "Z": 2}[case.self_weight.direction]
        resultant[axis] += structural_self_weight() * case.self_weight.factor
    for distributed in case.distributed_loads:
        resultant += (distributed.magnitude * member_length_m(distributed.member_id)
                      * np.array(DIRECTIONS[distributed.direction], dtype=float))
    for point in case.point_loads:
        resultant += point.magnitude * np.array(DIRECTIONS[point.direction], dtype=float)
    for nodal in case.nodal_loads:
        resultant += np.array([nodal.fx, nodal.fy, nodal.fz], dtype=float)
    return resultant


def load_case_audit(case: LoadCase) -> Dict[str, object]:
    """Requirement 13 summary. Equilibrium error is a force, in kN."""
    applied = applied_resultant(case)
    intended = intended_resultant(case)
    error = float(np.max(np.abs(applied - intended)))
    n_nodes = len({nl.node_id for nl in case.nodal_loads})
    n_members = len({item.member_id for item in
                     list(case.distributed_loads) + list(case.point_loads)})
    per_node = None
    if n_nodes and case.nodal_loads:
        per_node = float(np.linalg.norm(case.nodal_loads[0].vector()[:3]))
    integrated = 0.0
    for distributed in case.distributed_loads:
        integrated += distributed.magnitude * member_length_m(distributed.member_id)
    return {
        "id": case.id,
        "name": case.name,
        "category": case.category,
        "symbol": case.symbol,
        "intended": intended,
        "applied": applied,
        "intended_total": float(np.linalg.norm(intended)),
        "computed_total": float(np.linalg.norm(applied)),
        "equilibrium_error": error,
        "n_nodes": n_nodes,
        "n_members": n_members,
        "per_node": per_node,
        "integrated_distributed": integrated,
        "self_weight": structural_self_weight() if case.self_weight else 0.0,
    }


def format_audit_line(row: Dict[str, object]) -> str:
    extra = ""
    if row["n_nodes"]:
        extra = (f" / Number of loaded nodes: {row['n_nodes']} / "
                 f"Load/node: {row['per_node']:.3f} kN")
    elif row["integrated_distributed"]:
        extra = f" / Integrated member load: {row['integrated_distributed']:.3f} kN"
    elif row["self_weight"]:
        extra = f" / Structural weight: {row['self_weight']:.3f} kN"
    return (f"Load Case {row['id']} / {row['name']} / Total intended load: "
            f"{row['intended_total']:.3f} kN{extra} / Computed total: "
            f"{row['computed_total']:.3f} kN / Equilibrium error: "
            f"{row['equilibrium_error']:.6f} kN")


def thermal_member_report(member_id: str, dT: float = 15.0,
                          reference_temperature: float = 0.0) -> Dict[str, object]:
    """Free expansion, fully restrained force, and the partial case — not guessed."""
    props = member_properties(member_id)
    eps = thermal_strain(props["alpha"], dT)
    length = member_length_m(member_id)
    return {
        "member_id": member_id,
        "reference_temperature": reference_temperature,
        "temperature_change": dT,
        "material": props["material"],
        "alpha": props["alpha"],
        "eps_T": eps,
        "length": length,
        "free_expansion_m": eps * length,
        "axial_rigidity_kN": axial_rigidity(member_id),
        "fully_restrained_force_kN": restrained_thermal_force(member_id, dT),
        "free_force_kN": 0.0,
        "partially_restrained_force": "indeterminate",
    }


def validate_load_cases(model: FrameModel) -> List[str]:
    """Equilibrium/total validation lines for every load case."""
    lines = []
    for case in model.load_cases:
        f, totals = model.load_vector(case)
        total = sum(totals.values())
        lines.append(
            f"Load Case {case.id} ({case.name}, {case.category}) | "
            f"self-weight {totals['self_weight']:.3f} kN | distributed "
            f"{totals['distributed']:.3f} kN | point {totals['point']:.3f} kN | "
            f"nodal {totals['nodal']:.3f} kN | "
            f"thermal restraint {totals.get('thermal', 0.0):.3f} kN | "
            f"computed total {total:.3f} kN"
        )
    return lines


def configured_loads(settings, parameters=None):
    """Compile fresh case objects and execution choices from one project revision."""
    config = validate_load_configuration(settings, NODES, _MEMBER_NODE_MAP)
    bridge_profile = settings["load_profile"] == "bridge"
    cases = (build_rev3_load_cases(**{**settings["load_parameters"], **(parameters or {})})
             if bridge_profile else [])
    for record in config.get("manual_cases", []):
        case = LoadCase(record["id"], record["name"], "Manual",
                        description="User-assigned project loads")
        for load in record["loads"]:
            kind, target = load["kind"], load["target"]
            direction, value = load["direction"], load["value"]
            if kind.startswith("nodal"):
                component = ("f" if kind == "nodal_force" else "m") + direction[0].lower()
                signed = value if direction[1] == "+" else -value
                case.nodal_loads.append(NodalLoad(target, description="Manual assignment",
                                                 **{component: signed}))
            elif kind == "member_point":
                case.point_loads.append(MemberPointLoad(target, load["position"], direction, value))
            else:
                case.distributed_loads.append(MemberDistributedLoad(target, direction, value))
        cases.append(case)
    combinations = all_combinations(cases) if bridge_profile else []
    combinations.extend(LoadCombination(record["id"], record["name"], "User",
                                        {int(k): v for k, v in record["factors"].items()},
                                        "User-defined academic factors")
                        for record in config.get("user_combinations", []))
    selected = config.get("execute_combination_ids")
    selected = set(range(1, 27) if selected is None else selected)
    return cases, combinations, [combo for combo in combinations if combo.id in selected]


def run_rev3_workflow(run_analysis: bool = True, *, load_configuration=None, **kwargs):
    """Requirement 16 workflow, in order.

    Forward the editable load parameters to the case builder.
    """
    # The CSV model supplies geometry, section/material data, and support restraints.
    require_current_database()
    settings = project_settings(DATA_DIR)
    if load_configuration is not None:
        if not isinstance(load_configuration, dict) or set(load_configuration) - set(CONFIG_KEYS):
            raise ValueError("Unknown configuration key in load override")
        settings = {"load_parameters": settings["load_parameters"],
                    "load_profile": settings["load_profile"], **load_configuration}
    bridge_profile = settings["load_profile"] == "bridge"
    if bridge_profile and not DECK_MEMBER_IDS:
        raise DatabaseError("The bridge load workflow requires deck members")
    load_cases, model_combinations, selected = configured_loads(settings, kwargs)
    if not load_cases:
        raise DatabaseError("The model-only project has no applicable bridge load configuration; "
                            "define a manual case before analysis")
    # Bridge diaphragm geometry is specific to the original analytical model.
    diaphragm = default_diaphragm(NODES) if bridge_profile else None
    model = FrameModel(load_cases, diaphragm)
    model.defined_combinations = model_combinations
    model.selected_combination_ids = {combo.id for combo in selected}
    # 7: validate load cases
    validation_lines = validate_load_cases(model)
    results = []
    combos_run = []
    if run_analysis:
        # 9: individual load-case analysis
        for case in model.load_cases:
            results.append(model.solve_case(case))
        # 11/12: factored (LRFD) + ASD combinations
        for combo in selected:
            F, u = model.solve_combination(combo)
            combos_run.append((combo, float(np.abs(F).max()), float(np.abs(u).max())))
    return model, diaphragm, validation_lines, results, combos_run


__all__ = [
    name for name in globals()
    if not name.startswith("_")
    and name not in {
        "csv", "math", "dataclass", "field", "lru_cache", "Path",
        "median", "Dict", "List", "Optional", "Sequence", "Tuple", "np",
    }
]
