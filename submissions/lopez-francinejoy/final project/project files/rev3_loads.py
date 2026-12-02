"""Rev. 3 — Load-case data model, diaphragm constraints, and NSCP load combinations.

Phase 2 / Phase 4 / Phase 6 of the Rev. 3 upgrade.

Separation of concerns (kept strictly):
  * THIS module      -> load-case DEFINITION + load COMBINATION definition only.
  * rev3_analysis.py -> load APPLICATION (equivalent nodal loads) + structural ANALYSIS.
  * rev3_viewer.py   -> load VISUALIZATION / verification.

No analysis math lives here. No loads are hard-coded into the solver: the model
is built from the dataclasses below and handed to the analysis module.

Unit discipline (requirement 11):
  Force        kN
  Line load    kN/m
  Moment       kN.m
  Density      kN/m^3
A load's `unit` attribute is validated against its type; incompatible units
raise UnitValidationError before anything reaches the solver.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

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
    are NOT constrained. This is enforced in rev3_analysis.py by master-slave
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
    # against the loads actually generated — see rev3_analysis.load_case_audit.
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
from cube_structure_rev4 import DECK_MEMBER_IDS, DECK_NODE_IDS, NODES, ROOF_ELEVATION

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


def wind_z_total_kN() -> float:
   """Transverse wind resultant using assumed CF_WIND over exposed deck area."""
   return WIND_BASIC_PRESSURE_KPA * CF_WIND * sum(
       length * exposed_height
       for _x, length, exposed_height, _nodes in deck_station_tributaries()
   )


def wind_x_total_kN() -> float:
   """Longitudinal wind resultant: assumed quarter of transverse wind."""
   return WIND_X_REDUCTION_FACTOR * wind_z_total_kN()


def seismic_weight_kN(
   deck_member_ids: Sequence[str] = DECK_MEMBER_IDS,
   deck_dead_load_kN_per_m: float = 5.0,
) -> float:
   """Return structural self-weight plus deck dead-load resultant in kN."""
   from rev3_analysis import member_length_m, member_properties
   from cube_structure_rev4 import MEMBERS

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
) -> float:
   """Illustrative seismic base shear; CS_ILLUSTRATIVE is not NSCP-derived."""
   return CS_ILLUSTRATIVE * seismic_weight_kN(
       deck_member_ids, deck_dead_load_kN_per_m
   )


def build_rev3_load_cases(roof_beam_members: Optional[Sequence[str]] = None,
                          center_load_members: Optional[Sequence[str]] = None,
                          ) -> List[LoadCase]:
    """Define the Rev. 3 teaching load cases for the active model geometry."""
    if roof_beam_members is None:
        roof_beam_members = DECK_MEMBER_IDS
    if center_load_members is None:
        center_load_members = DECK_MEMBER_IDS
    from cube_structure_rev4 import MEMBERS, NODES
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
        description="Gravity self-weight of all members, global Y, factor -1 "
                    "(W = gamma x A x L; gamma is the library WEIGHT density, g already included)",
        self_weight=SelfWeight(direction="Y", factor=-1.0),
        symbol="D",
    ))

    # 2 — BRIDGE DECK DEAD LOAD (5 kN/m downward on deck members)
    cases.append(LoadCase(
        id=2, name="BRIDGE DECK DEAD LOAD", category="Dead Load",
        description="5 kN/m uniformly distributed dead load on bridge deck members, global Y-",
        distributed_loads=[MemberDistributedLoad(mid, "Y-", 5.0) for mid in roof_beam_members],
        symbol="D",
    ))

    # 3 — RAILWAY LIVE LOAD (simplified as a deck-member UDL)
    cases.append(LoadCase(
        id=3, name="RAILWAY LIVE LOAD", category="Live Load",
        description="3 kN/m uniformly distributed railway live load on bridge deck members, global Y-",
        distributed_loads=[MemberDistributedLoad(mid, "Y-", 3.0) for mid in roof_beam_members],
        symbol="L",
    ))

    # 4 — 20 kN of point load distributed by deck-member tributary length.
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
    point_load_total_kN = 20.0
    cases.append(LoadCase(
        id=4, name="BRIDGE DECK POINT LOAD", category="Member Point Load",
        description="20 kN point load distributed across the bridge deck by member "
                    "tributary length, global Y-",
        point_loads=[
            MemberPointLoad(
                member_id, 0.5, "Y-",
                point_load_total_kN * length / total_point_length,
            )
            for member_id, length in member_lengths.items()
        ],
        symbol="D", intended_total_kN=point_load_total_kN,
    ))

    tributaries = deck_station_tributaries()
    node_weights = tributary_node_weights()
    total_weight = sum(node_weights.values())
    target_nodes = sorted(node_weights)
    total_wind_z = wind_z_total_kN()
    total_wind_x = WIND_X_REDUCTION_FACTOR * total_wind_z

    # 5/6 — simplified wind actions from station-specific tributary exposed area.
    cases.append(LoadCase(
        id=5, name="BRIDGE WIND X", category="Wind",
        description=f"Longitudinal +X wind distributed over all {len(target_nodes)} "
                    f"deck nodes by tributary length; total = {WIND_X_REDUCTION_FACTOR:g} "
                    f"of transverse wind, CF_WIND={CF_WIND:g} assumed. "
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
                    f"deck nodes by station tributary area; CF_WIND={CF_WIND:g} "
                    f"assumed. Site reference: v_b≈{WIND_BASIC_VELOCITY_MPS:.1f} m/s, "
                    f"q_b≈{WIND_BASIC_PRESSURE_KPA:.3f} kN/m² at {BRIDGE_SITE}. "
                    "(sign convention: +Z = positive global Z)",
        target_nodes=target_nodes,
        symbol="W", variant="Z", intended_total_kN=total_wind_z,
    ))
    cases[-1].nodal_loads = [
        NodalLoad(
            node_id,
            fz=WIND_BASIC_PRESSURE_KPA * CF_WIND
               * length * height / len(station_nodes),
            description="Bridge wind Z station tributary share",
        )
        for _x, length, height, station_nodes in tributaries
        for node_id in station_nodes
    ]

    # 7/8 — illustrative seismic base shear distributed by deck tributary length.
    base_shear = seismic_base_shear_kN(roof_beam_members)
    cases.append(LoadCase(
        id=7, name="BRIDGE SEISMIC X", category="Seismic",
        description=f"Illustrative base shear distributed over all {len(target_nodes)} "
                    f"deck nodes by tributary length; Cs={CS_ILLUSTRATIVE:g} assumed, "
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
                    f"deck nodes by tributary length; Cs={CS_ILLUSTRATIVE:g} assumed, "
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
    cases.append(LoadCase(
        id=9, name="BRIDGE TEMPERATURE +15", category="Temperature",
        description="Uniform +15 degC temperature rise on all members; thermal strain "
                    "eps_T = alpha x dT (alpha from material library, 11.7e-6 /degC)",
        temperature_loads=[TemperatureLoad(all_members, 15.0, load_case_id=9)],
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
