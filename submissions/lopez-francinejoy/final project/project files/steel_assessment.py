"""Academic assessment applicability, kept separate from the analysis model."""
import csv
from dataclasses import asdict, dataclass
import json
from math import isfinite

from bridge_results import force_state_at
from engineering_units import METRIC, display_header, display_value
from project_workspace import check_export_destination


REQUIRED = {
    "Axial tension": ("verified yield and ultimate strength", "net and effective areas", "connections"),
    "Axial compression": ("section classification", "effective lengths and restraints", "buckling properties"),
    "Flexure about local z-axis": ("section classification", "section modulus", "unbraced length and restraints"),
    "Flexure about local y-axis": ("section classification", "section modulus", "unbraced length and restraints"),
    "Local Y shear": ("effective shear area", "web dimensions and slenderness"),
    "Local Z shear": ("effective shear area", "web dimensions and slenderness"),
    "Torsion": ("verified torsion and warping properties", "torsional restraints"),
    "Combined axial and flexure": ("verified axial and flexural resistance bases", "interaction method"),
}
ACADEMIC_REFERENCE = {
    "reference": "National Structural Code of the Philippines (NSCP 2015)",
    "edition": "7th Edition, Volume I",
    "source": "Association of Structural Engineers of the Philippines (ASEP)",
}
REFERENCE_FIELDS = tuple(ACADEMIC_REFERENCE)
AISC_TENSION_REFERENCE = (
    "https://www.aisc.org/globalassets/aisc/publications/standards/"
    "a360-16-spec-and-commentary_march-2021.pdf#page=86"
)


def academic_tension_unity(demand_kN, fy_MPa, fu_MPa, gross_mm2, effective_mm2):
    """AISC 360-16 D2 LRFD member tension example in explicit metric units."""
    values = (demand_kN, fy_MPa, fu_MPa, gross_mm2, effective_mm2)
    if not all(isfinite(value) for value in values):
        raise ValueError("Enter finite values for all inputs.")
    if demand_kN < 0 or min(fy_MPa, fu_MPa, gross_mm2, effective_mm2) <= 0:
        raise ValueError("Enter a nonnegative tension demand and positive strengths and areas.")
    if fy_MPa > fu_MPa or effective_mm2 > gross_mm2:
        raise ValueError("Yield strength cannot exceed ultimate strength. Effective area cannot exceed gross area.")
    yielding = 0.90 * (fy_MPa / 1000) * gross_mm2
    rupture = 0.75 * (fu_MPa / 1000) * effective_mm2
    resistance = min(yielding, rupture)
    if resistance <= 0 or not all(isfinite(value) for value in (yielding, rupture)):
        raise ValueError("Inputs are outside the usable calculation range.")
    ratio = demand_kN / resistance
    if not isfinite(ratio):
        raise ValueError("Inputs are outside the usable calculation range.")
    return yielding, rupture, ratio


def assessment_reference(settings, member):
    """Resolve the displayed citation and its bridge-assessment review state."""
    settings = settings or {}
    candidate = settings.get("members", {}).get(member, {})
    project_title = settings.get("reference")
    separate_citation = candidate.get("reference") and candidate["reference"] != project_title
    selected = {field: candidate.get(field) or (None if separate_citation else settings.get(field))
                for field in REFERENCE_FIELDS}
    if not any(selected.values()):
        return ACADEMIC_REFERENCE.copy(), "Academic reference only"
    if not all(selected.values()):
        return selected, "Candidate citation incomplete"
    return selected, "Candidate pending bridge review"


@dataclass(frozen=True)
class Applicability:
    member: str
    material: str
    section: str
    category: str
    status: str
    missing: str
    resistance: float | None = None
    utilization: float | None = None
    input_status: str = "Insufficient information"
    method_status: str = "Unsupported limit state"


def audit_members(assignments, settings=None):
    """Produce applicability records without interpreting nominal inputs as resistance."""
    settings = settings or {}
    candidate_members = settings.get("members", {})
    for member, material, section in assignments:
        status = "Provisional input" if candidate_members.get(member) else "Insufficient information"
        _, reference_status = assessment_reference(settings, member)
        for category, inputs in REQUIRED.items():
            yield Applicability(member, material, section, category, reference_status,
                                "Applicable bridge assessment provisions and resistance factors; "
                                + "; ".join(inputs), input_status=status)


def compatible_demand(profile, member, station_m, side, provenance):
    """Return one compatible local state from a current executed scenario."""
    required = {"project", "model_revision", "analysis_revision", "scenario_type",
                "scenario_id", "scenario_name", "factors", "executed", "validity"}
    if (not required <= provenance.keys() or provenance["validity"] != "current"
            or provenance["executed"] is not True):
        raise ValueError("Select a current executed analysis result.")
    length = float(profile["length"])
    station = float(station_m)
    if not isfinite(length) or length <= 0 or not isfinite(station) or not 0 <= station <= length:
        raise ValueError("Select a finite station within a member of positive length.")
    forces = force_state_at(profile, station, side)
    if not all(isfinite(value) for value in forces.values()):
        raise ValueError("The selected station contains a nonfinite member action.")
    return {**provenance, "member": member, "station_m": station,
            "station_fraction": station / length, "side": side,
            "axes": "local x from i to j",
            "forces": forces}


def display_demand(demand, system):
    if system == METRIC or not demand:
        return demand
    from detail_exports import COMPONENT_UNITS, LABELS

    forces = {display_header(LABELS[key], system): display_value(value, COMPONENT_UNITS[key], system)
              for key, value in demand["forces"].items()}
    return {**{key: value for key, value in demand.items() if key not in ("station_m", "forces")},
            "station_ft": display_value(demand["station_m"], "m", system), "forces": forces}


def write_applicability_csv(path, records, provenance, demand=None, *, system=METRIC):
    check_export_destination(path)
    fields = tuple(Applicability.__dataclass_fields__)
    demand = display_demand(demand, system)
    with open(path, "w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow((*fields, *provenance, "compatible_demand"))
        for record in records:
            payload = demand if demand and record.member == demand["member"] else None
            writer.writerow((*asdict(record).values(), *provenance.values(),
                             json.dumps(payload, ensure_ascii=False) if payload else ""))
