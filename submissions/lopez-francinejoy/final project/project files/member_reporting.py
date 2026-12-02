"""Read-only academic member and material reports for the active project."""
from collections import defaultdict
from dataclasses import asdict
from math import dist, fsum, isfinite

import numpy as np

import bridge_core as core
from bridge_results import (
    MEMBER_FORCE_COMPONENTS, member_result_samples, signed_state_envelopes,
    stationwise_force_envelope,
)
from steel_assessment import audit_members
from project_workspace import project_settings


EXCLUSIONS = ("Analytical structural members only. Excludes visual context, supports, connections, "
              "coatings, fabrication allowances, waste and foundations.")
QUANTITIES = ("length_m", "volume_m3", "mass_kg", "weight_kN")
TRANSLATION_COMPONENTS = ("Dy_mm", "Dz_mm")
COMPONENTS = (*TRANSLATION_COMPONENTS, *MEMBER_FORCE_COMPONENTS)


def quantity_rows(database):
    rows = []
    for member, i, j in database.members:
        sid = database.section_ids.get(member)
        mid = database.material_ids.get(member)
        section = database.sections.get(sid, {})
        material = database.materials.get(mid, {})
        length = dist(database.nodes[i], database.nodes[j]) if i in database.nodes and j in database.nodes else None
        inputs = [length, section.get("A"), material.get("density_kNm3")]
        length, area, gamma = [x if x is not None and isfinite(x) and x > 0 else None for x in inputs]
        volume = length * area if length and area else None
        weight = volume * gamma if volume and gamma else None
        missing = [label for label, val in zip(("length/connectivity", "section area", "material unit weight"),
                                               (length, area, gamma)) if val is None]
        rows.append(dict(member=member, node_i=i, node_j=j, material_id=mid, section_id=sid,
                         material=material.get("type"), section=section.get("label_metric"),
                         group=database.groups.get(member), length_m=length, area_m2=area,
                         unit_weight_kN_m3=gamma, volume_m3=volume, weight_kN=weight,
                         mass_kg=weight * 1000 / 9.80665 if weight else None,
                         status="Unavailable: " + ", ".join(missing) if missing else "Available"))
    return rows


def totals(rows):
    result = {"pieces": len(rows), "unavailable_rows": sum(r["status"] != "Available" for r in rows)}
    for key in QUANTITIES:
        available = [row[key] for row in rows if row[key] is not None]
        result[key] = fsum(available) if available or not rows else None
    result["status"] = "Partial" if result["unavailable_rows"] else "Complete"
    return result


def grouped(rows, keys=("material_id", "section_id")):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[k] for k in keys)].append(row)
    result = []
    for group, items in groups.items():
        attributes = {k:items[0].get(k) for k in ("material", "unit_weight_kN_m3")}
        if "section_id" in keys:
            attributes.update({k:items[0].get(k) for k in ("section","area_m2")})
        result.append({**dict(zip(keys, group)), **attributes, **totals(items)})
    return result


def takeoff(window):
    db = core.load_model_database(core.DATA_DIR, allow_incomplete=True)
    rows = quantity_rows(db)
    meta = window._result_provenance()
    summary = totals(rows)
    c1 = None
    factor = None
    try:
        core.require_current_database()
        c1case = next((c for c in window.model.load_cases if c.id == 1 and c.self_weight), None)
        if c1case:
            factor = c1case.self_weight.factor
            c1 = abs(factor) * core.structural_self_weight()
    except core.DatabaseError:
        pass
    expected = summary["weight_kN"]
    difference = abs(c1 - expected) if c1 is not None and expected is not None and not summary["unavailable_rows"] else None
    return dict(project=meta["project"], model_revision=meta["model_revision"], rows=rows,
                groups=grouped(rows), materials=grouped(rows, ("material_id",)), total=summary,
                scope=EXCLUSIONS, c1_mag_kN=c1, self_weight_factor=factor,
                difference_kN=difference, relative_difference=difference / expected if difference is not None and expected else None)


def member_geometry(member):
    core.require_current_database()
    i, j = next((i, j) for key, i, j in core.MEMBERS if key == member)
    kind = core.member_type(member, i, j)
    length, *axes = core.local_axes(i, j, 90 if kind == "Column" else 0)
    sid, mid = core.member_section_id(member), core.member_material_id(member)
    return dict(member=member, node_i=i, node_j=j, global_i_m=core.NODES[i], global_j_m=core.NODES[j],
                length_m=length, type=kind, group=core.MEMBER_GROUPS[member],
                local_axes_xyz=[a.tolist() for a in axes], material_id=mid, material=core.MATERIALS[mid],
                releases=core.RELEASES.get(member, "No assigned end releases"), offsets="No offset record",
                section_id=sid, section=core.SECTIONS[sid], J_effective_m4=core.resolve_torsion(sid).effective_m4)


def recover(window, member, identity):
    if window._analysis_state() != "current":
        raise ValueError("Run analysis for the current inputs.")
    name, method, factors = window._result_scenarios()[identity]
    vector = sum(factor * window.results_by_case[key].displacements for key, factor in factors.items())
    _, profiles = window._member_force_results(vector, factors, members={member})
    meta = dict(window._result_provenance(), member=member, scenario_type=identity[0],
                scenario_id=identity[1], scenario_name=name, factors=factors, method=method, executed=True)
    return meta, profiles[member]


def member_detail(window, member, identity):
    geometry = member_geometry(member)
    meta, profile = recover(window, member, identity)
    samples = member_result_samples(profile)
    curves = dict(Dx_mm=1000 * profile["local_translation_m"][:, 0],
                  Dy_mm=1000 * profile["local_translation_m"][:, 1],
                  Dz_mm=1000 * profile["local_translation_m"][:, 2],
                  **{k: samples[k] for k in MEMBER_FORCE_COMPONENTS})
    stations = [dict(station_m=float(x), fraction=float(x / profile["length"]), side=str(side),
                     **{k: float(v[n]) for k, v in curves.items()})
                for n, (x, side) in enumerate(zip(profile["stations"], profile["station_side"]))]
    extrema = []
    for component, arr in curves.items():
        for which, n in (("min", np.argmin(arr)), ("max", np.argmax(arr)), ("absolute", np.argmax(abs(arr)))):
            row = stations[n]
            extrema.append(dict(component=component, extremum=which, signed_value=row[component],
                                station_m=row["station_m"], side=row["side"],
                                method="sampled" if component.endswith("_mm") else "critical stations and one-sided limits"))
    loads = []
    for case in window.model.load_cases:
        if case.id not in meta["factors"]:
            continue
        for kind in ("self_weight", "distributed_loads", "point_loads", "temperature_loads", "nodal_loads"):
            entries = getattr(case, kind)
            for load in ([entries] if kind == "self_weight" and entries else entries or []):
                if (kind == "self_weight" or getattr(load, "member_id", None) == member
                    or member in getattr(load, "member_ids", ())
                    or getattr(load, "node_id", None) in (geometry["node_i"], geometry["node_j"])):
                    fields = asdict(load)
                    fields.pop("member_ids", None)
                    if kind == "temperature_loads":
                        fields["equivalent_global_end_actions_kN_kNm"] = core.thermal_load_vector(member, load.temperature_change).tolist()
                    loads.append(dict(kind=kind, case=case.id, combination_factor=meta["factors"][case.id], **fields))
    settings = project_settings(core.DATA_DIR).get("steel_assessment", {})
    assessment = list(audit_members([(member, geometry["material_id"], geometry["section_id"])], settings))
    return dict(metadata=meta, geometry=geometry, stations=stations, extrema=extrema, loads=loads,
                end_actions=profile["force_inputs"][1].tolist(), assessment=[asdict(r) for r in assessment])


def sampled_translation_envelope(profiles):
    """Reduce recovery samples present at the same physical station in every scenario.

    Recovery supplies the regular in-span grid (including both ends) and may
    add case-specific points. The intersection needs no interpolation or
    extrapolation. Translation is continuous at force jumps.
    """
    if not profiles:
        return {}
    station_indices = {
        identity: {float(x): i for i, x in enumerate(profile["stations"])}
        for identity, profile in profiles.items()
    }
    shared = sorted(set.intersection(*(set(indices) for indices in station_indices.values())))
    samples = {}
    for identity, profile in profiles.items():
        translations = profile["local_translation_m"][:, 1:3] * 1000
        samples[identity] = {
            (x, ""): {
                **{name: [translations[station_indices[identity][x], column]]
                   for column, name in enumerate(TRANSLATION_COMPONENTS)},
                "stations_m": [x], "station_side": [""], "length": profile["length"],
            }
            for x in shared
        }
    return signed_state_envelopes(samples, TRANSLATION_COMPONENTS)


def member_envelope(window, member, identities, *, include_translations=False):
    if not identities:
        raise ValueError("This scope contains no executed scenarios.")
    profiles = {key: recover(window, member, key)[1] for key in identities}
    result = stationwise_force_envelope({key: profile["force_inputs"] for key, profile in profiles.items()})
    if include_translations:
        for station, components in sampled_translation_envelope(profiles).items():
            result.setdefault(station, {}).update(components)
    return result


