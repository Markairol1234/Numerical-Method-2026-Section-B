"""Compare physical load resultants with complete equivalent nodal vectors."""
import csv
from pathlib import Path

import numpy as np

import bridge_core as core
from project_workspace import check_export_destination


def case_resultants(model, case, origin=(0, 0, 0)):
    """Global kN and kN.m about origin, before diaphragm condensation."""
    origin = np.asarray(origin, dtype=float)
    physical = np.zeros(6)
    loaded_members = set()
    member_nodes = {member: (i, j) for member, i, j in core.MEMBERS}
    record_count = 0
    loaded_length = 0.0

    def add(force, position, moment=0):
        physical[:3] += force
        physical[3:] += np.cross(position - origin, force) + moment

    def apply_member(member, fraction, direction, intensity, line_load):
        nonlocal record_count, loaded_length
        i, j = member_nodes[member]
        start, end = np.array(core.NODES[i]), np.array(core.NODES[j])
        length = np.linalg.norm(end - start)
        magnitude = intensity * length if line_load else intensity
        add(magnitude * direction, start + fraction * (end - start))
        loaded_members.add(member)
        record_count += 1
        if line_load:
            loaded_length += length

    if case.self_weight:
        gravity = np.zeros(3)
        gravity["XYZ".index(case.self_weight.direction)] = case.self_weight.factor
        for member in member_nodes:
            properties = core.member_properties(member)
            apply_member(member, 0.5, gravity, properties["density"] * properties["A"], True)
    for load in case.distributed_loads:
        apply_member(load.member_id, 0.5, np.array(core.DIRECTIONS[load.direction]),
                     load.magnitude, True)
    for load in case.point_loads:
        apply_member(load.member_id, load.location, np.array(core.DIRECTIONS[load.direction]),
                     load.magnitude, False)
    for load in case.nodal_loads:
        vector = np.array(load.vector())
        add(vector[:3], np.array(core.NODES[load.node_id]), vector[3:])
        record_count += 1
    for load in case.temperature_loads:
        loaded_members.update(load.member_ids)
        record_count += len(load.member_ids)

    _, full, _ = model._load_vectors(case)
    equivalent = np.zeros(6)
    for node, position in core.NODES.items():
        vector = full.reshape(-1, 6)[model._node_index[node]]
        equivalent[:3] += vector[:3]
        equivalent[3:] += vector[3:] + np.cross(np.array(position) - origin, vector[:3])

    wind_area = (sum(length * height for _, length, height, _ in core.deck_station_tributaries())
                 if case.category == "Wind" else "")
    row = {
        "case_id": case.id, "name": case.name, "origin_m": tuple(origin.tolist()),
        "directly_loaded_nodes": len({load.node_id for load in case.nodal_loads}),
        "loaded_or_thermal_members": len(loaded_members),
        "application_records": record_count, "summed_line_load_length_m": loaded_length,
        "reference_wind_projected_area_m2": wind_area,
        "description": case.description,
    }
    for prefix, vector in (("physical", physical), ("equivalent", equivalent),
                           ("difference", equivalent - physical)):
        for component, value in zip(("Fx_kN", "Fy_kN", "Fz_kN",
                                     "Mx_kNm", "My_kNm", "Mz_kNm"), vector):
            row[f"{prefix}_{component}"] = value
    return row


def write_resultants(path, model, *, system=None):
    from engineering_units import write_quantities

    rows = [case_resultants(model, case) for case in model.load_cases]
    check_export_destination(path)
    with Path(path).open("w", newline="", encoding="utf-8") as stream:
        headers = list(rows[0])
        write_row = write_quantities(csv.writer(stream), headers, system)
        for row in rows:
            write_row(tuple(row[key] for key in headers))


def applied_records(case, factor=1.0):
    """Yield physical application records with a signed scenario multiplier."""
    for load in case.nodal_loads:
        for axis, component in zip(("FX", "FY", "FZ", "MX", "MY", "MZ"), load.vector()):
            if component:
                unit = "kN" if axis.startswith("F") else "kN.m"
                yield case.id, "Nodal", load.node_id, axis, component * factor, unit, ""
    for load in case.distributed_loads:
        yield (case.id, "Uniform member", load.member_id, load.direction,
               load.magnitude * factor, "kN/m", "Entire span")
    for load in case.point_loads:
        yield (case.id, "Point on member", load.member_id, load.direction,
               load.magnitude * factor, "kN", f"{load.location:g} span from i")
    if case.self_weight:
        for member, _, _ in core.MEMBERS:
            props = core.member_properties(member)
            intensity = props["A"] * props["density"] * case.self_weight.factor
            yield (case.id, "Self-weight", member, case.self_weight.direction,
                   intensity * factor, "kN/m", "Entire span")
    for load in case.temperature_loads:
        for member in load.member_ids:
            yield (case.id, "Thermal strain input", member, "",
                   load.temperature_change * factor, "degC", "Entire member")


def write_project_load_exports(directory, model, executed, *, system=None):
    """Export application rows, resultants and signed combination definitions."""
    from engineering_units import ENGLISH, display_unit, display_value

    directory = Path(directory)
    for name in ("load_resultants.csv", "applied_loads.csv", "combination_execution.csv"):
        check_export_destination(directory / name)
    write_resultants(directory / "load_resultants.csv", model, system=system)
    with (directory / "applied_loads.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("case_id", "type", "target", "axis", "signed_value", "unit",
                         "position", "origin"))
        for case in model.load_cases:
            origin = "Manual" if case.category == "Manual" else "Generated"
            for case_id, kind, target, axis, value, unit, position in applied_records(case):
                if system == ENGLISH:
                    unit = "Δ°C" if unit == "degC" else unit
                    value = display_value(value, unit, system)
                    unit = display_unit(unit, system)
                writer.writerow((case_id, kind, target, axis, value, unit, position, origin))
    with (directory / "combination_execution.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("id", "name", "method", "case_id", "factor", "selected",
                         "executed", "source", "reference_status"))
        for combo in model.defined_combinations:
            for case_id, factor in combo.factors.items():
                writer.writerow((combo.id, combo.name, combo.design_method, case_id, factor,
                                 combo.id in model.selected_combination_ids,
                                 combo.id in executed, combo.source,
                                 "Academic factors; engineering applicability unverified"))
