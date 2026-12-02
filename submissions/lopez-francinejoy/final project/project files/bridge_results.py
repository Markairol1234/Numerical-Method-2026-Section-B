"""Reusable station-force recovery and force envelopes.

Extracted from the GUI station logic so reports and exports can use the same
numerical behavior, including local axial torque.
All values are conceptual / provisional.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple
import numpy as np

from project_workspace import check_export_destination

from bridge_core import (
    MEMBERS, NODES, element_stiffness_global, thermal_load_vector,
)


def station_forces_for_member(
    member_id: str,
    end_forces_local: np.ndarray,
    length: float,
    uniform_loads_local: np.ndarray,
    point_loads: List[Tuple[float, np.ndarray]],
    n_stations: int = 21,
    *, critical: bool = False, exact_sides: bool = False, extra_stations=(), side_stations=(),
) -> Dict[str, np.ndarray]:
    """Return station results for one member.

    Stations are in metres along the member (0 = start node).
    Point-load locations are included.
    Torque is constant for the supported loads (no distributed or interior couples).
    """
    stations = set(np.linspace(0.0, length, n_stations))
    for loc, _ in point_loads:
        if not exact_sides:
            stations.add(max(0.0, loc - length * 1e-8))
        stations.add(loc)
    if critical:
        boundaries = sorted({0.0, length, *(position for position, _ in point_loads)})
        accumulated = np.asarray(end_forces_local[1:3], dtype=float).copy()
        for left, right in zip(boundaries, boundaries[1:]):
            for position, force in point_loads:
                if position == left:
                    accumulated += force[1:3]
            for intercept, slope in zip(accumulated, uniform_loads_local[1:3]):
                if slope:
                    root = -intercept / slope
                    if left < root < right:
                        stations.add(root)
    stations.update(extra_stations)
    jumps = {loc for loc, _ in point_loads} | set(side_stations)
    samples = [(x, side) for x in sorted(stations)
               for side in (("left", "right") if exact_sides and x in jumps else ("",))]
    station_values = np.asarray([x for x, _ in samples], dtype=float)

    axial, shear_y, shear_z, moment_y, moment_z = [], [], [], [], []
    for x, side in samples:
        applied = [(loc, p) for loc, p in point_loads if loc < x or (loc == x and side != 'left')]
        axial.append(-float(end_forces_local[0]) - uniform_loads_local[0] * x
                     - sum(p[0] for _, p in applied))
        shear_y.append(-float(end_forces_local[1]) - uniform_loads_local[1] * x
                       - sum(p[1] for _, p in applied))
        shear_z.append(-float(end_forces_local[2]) - uniform_loads_local[2] * x
                       - sum(p[2] for _, p in applied))
        moment_y.append(
            -float(end_forces_local[4])
            - x * float(end_forces_local[2])
            - uniform_loads_local[2] * x**2 / 2
            - sum((x - loc) * p[2] for loc, p in applied)
        )
        moment_z.append(
            -float(end_forces_local[5])
            + x * float(end_forces_local[1])
            + uniform_loads_local[1] * x**2 / 2
            + sum((x - loc) * p[1] for loc, p in applied)
        )
    return {
        "stations_m": station_values,
        "station_side": np.asarray([side for _, side in samples]),
        "axial_kN": np.asarray(axial),
        "shear_y_kN": np.asarray(shear_y),
        "shear_z_kN": np.asarray(shear_z),
        "moment_y_kNm": np.asarray(moment_y),
        "moment_z_kNm": np.asarray(moment_z),
        "torsion_kNm": np.full_like(station_values, -float(end_forces_local[3])),
    }


def write_envelope_csv(path, envelopes: Dict[str, dict]) -> None:
    """Write member force envelopes to CSV.
    Columns include governing combination and station.
    """
    import csv
    check_export_destination(path)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "member_id", "component", "max_value", "max_combo_id", "max_station_m",
            "min_value", "min_combo_id", "min_station_m", "units", "notes",
        ])
        for mid, comps in envelopes.items():
            for comp, data in comps.items():
                max_v, max_c, max_s = data["max"]
                min_v, min_c, min_s = data["min"]
                units = "kN" if "kN" in comp and "m" not in comp else "kN·m"
                writer.writerow([
                    mid, comp, f"{max_v:.6f}", max_c, f"{max_s:.6f}",
                    f"{min_v:.6f}", min_c, f"{min_s:.6f}", units,
                    "Envelope over provided stations; provisional",
                ])


def compute_station_envelopes(
    station_results_by_combo: Dict[int, Dict[str, Dict[str, np.ndarray]]],
) -> Dict[str, dict]:
    """Max/min envelopes across combinations for each member and component.

    Station-grid method: the envelope is the maximum/minimum value found
    among all sampled stations of all combinations. Different station grids
    are NOT interpolated. The governing combination ID and the station
    coordinate at which the extreme occurs are retained.
    If two combinations sample different locations, the extreme is still
    the true max/min among the points that were evaluated.
    """
    envelopes: Dict[str, dict] = {}
    components = ("axial_kN", "shear_y_kN", "shear_z_kN", "moment_y_kNm", "moment_z_kNm", "torsion_kNm")
    all_members = set()
    for results in station_results_by_combo.values():
        all_members.update(results)
    for mid in sorted(all_members):
        envelopes[mid] = {}
        for comp in components:
            extremes = []
            for cid, results in sorted(station_results_by_combo.items()):
                if mid not in results or comp not in results[mid]:
                    continue
                values = results[mid][comp]
                stations = results[mid]["stations_m"]
                if len(values) == 0:
                    continue
                i_max = int(np.argmax(values))
                i_min = int(np.argmin(values))
                extremes.append((float(values[i_max]), cid, float(stations[i_max]),
                                 float(values[i_min]), cid, float(stations[i_min])))
            if not extremes:
                continue
            max_entry = max(extremes, key=lambda e: e[0])
            min_entry = min(extremes, key=lambda e: e[3])
            envelopes[mid][comp] = {
                "max": (max_entry[0], max_entry[1], max_entry[2]),
                "min": (min_entry[3], min_entry[4], min_entry[5]),
            }
    return envelopes


def interpolate_member_translation(local_end_dofs, length, stations, local_from_global,
                                   *, rigidities=None, uniform=None, points=()):
    """Interpolate end DOFs with optional Euler-Bernoulli member-load correction."""
    u = np.asarray(local_end_dofs, dtype=float)
    x = np.asarray(stations, dtype=float)
    rotation = np.asarray(local_from_global, dtype=float)
    if (u.shape != (12,) or rotation.shape != (3, 3) or x.ndim != 1
            or not np.isfinite(length) or length <= 0
            or not all(np.isfinite(values).all() for values in (u, x, rotation))
            or np.any((x < 0) | (x > length))):
        raise ValueError("Expected finite end DOFs, a positive length and in-span stations")
    t = x / length
    chord = (1-t[:, None]) * u[:3] + t[:, None] * u[6:9]
    left = 1 - 3*t**2 + 2*t**3
    right = 3*t**2 - 2*t**3
    left_slope = length * t * (1-t)**2
    right_slope = length * t**2 * (t-1)
    local = chord.copy()
    local[:, 1] = left*u[1] + right*u[7] + left_slope*u[5] + right_slope*u[11]
    local[:, 2] = left*u[2] + right*u[8] - left_slope*u[4] - right_slope*u[10]
    if rigidities is not None:
        stiffness = np.asarray(rigidities, dtype=float)
        q = np.zeros(3) if uniform is None else np.asarray(uniform, dtype=float)
        points = [(a, np.asarray(force, dtype=float)) for a, force in points]
        if (stiffness.shape != (3,) or np.any(stiffness <= 0)
                or not np.isfinite(stiffness).all() or q.shape != (3,)
                or not np.isfinite(q).all()
                or any(not 0 <= a <= length or f.shape != (3,)
                       or not np.isfinite(f).all() for a, f in points)):
            raise ValueError("Invalid member loads or rigidities")
        axial = -q[0] * x**2 / 2
        axial_end = -q[0] * length**2 / 2
        bending = x[:, None]**4 * q[1:] / 24
        bend_end = length**4 * q[1:] / 24
        slope_end = length**3 * q[1:] / 6
        for a, force in points:
            ramp = np.maximum(x - a, 0)
            remaining = length - a
            axial -= ramp * force[0]
            axial_end -= remaining * force[0]
            bending += ramp[:, None]**3 * force[1:] / 6
            bend_end += remaining**3 * force[1:] / 6
            slope_end += remaining**2 * force[1:] / 2
        local[:, 0] += (axial - t * axial_end) / stiffness[0]
        local[:, 1:] += (bending - right[:, None] * bend_end
                          - right_slope[:, None] * slope_end) / stiffness[1:]
    elif uniform is not None or points:
        raise ValueError("Member-load correction requires EA, EIz and EIy")
    global_translation = local @ rotation
    return {
        "local_translation_m": local,
        "global_translation_m": global_translation,
        "local_chord_relative_m": local - chord,
        "translation_magnitude_m": np.linalg.norm(global_translation, axis=1),
    }


MEMBER_FORCE_COMPONENTS = (
    "axial_kN", "shear_y_kN", "shear_z_kN", "torsion_kNm", "moment_y_kNm", "moment_z_kNm",
)


def signed_state_envelopes(scenarios, components, *, into=None):
    """Reduce ordered scenario samples while retaining compatible row provenance.

    Each scenario key is (type, ID). Values map entity IDs to sample mappings;
    components and optional stations_m/station_side are aligned arrays.
    """
    envelopes = {} if into is None else into
    for scenario, entities in sorted(scenarios.items()):
        for entity, samples in entities.items():
            records = envelopes.setdefault(entity, {})
            state = np.column_stack([samples[name] for name in components])
            if not np.isfinite(state).all():
                raise ValueError(f"Nonfinite results for {scenario}, {entity}")
            for index, component in enumerate(components):
                column = state[:, index]
                if not len(column):
                    continue
                result = records.setdefault(component, {})
                for name, row in (("min", np.argmin(column)), ("max", np.argmax(column)),
                                  ("absolute", np.argmax(np.abs(column)))):
                    value = float(column[row])
                    previous = result.get(name)
                    if previous is not None:
                        old = previous["value"]
                        better = value < old if name == "min" else (
                            value > old if name == "max" else abs(value) > abs(old))
                        if not better:
                            continue
                    governing = {"value": value, "scenario": scenario,
                                 "state": dict(zip(components, state[row].tolist()))}
                    if "stations_m" in samples:
                        governing["station_m"] = float(samples["stations_m"][row])
                        governing["side"] = str(samples["station_side"][row])
                        if "length" in samples:
                            governing["station_fraction"] = governing["station_m"] / samples["length"]
                    result[name] = governing
    return envelopes


def nodal_and_support_envelopes(model, results_by_case, executed_combinations, nodes, *, scope=None):
    """Signed envelopes over solved case states and selected linear combinations."""
    dofs = ("DX", "DY", "DZ", "RX", "RY", "RZ")
    displacement_components = ("UX_m", "UY_m", "UZ_m", "RX_rad", "RY_rad", "RZ_rad",
                               "translation_m")
    action_components = ("FX_kN", "FY_kN", "FZ_kN", "MX_kNm", "MY_kNm", "MZ_kNm")
    cases = {("case", identifier): {identifier: 1.0} for identifier in results_by_case}
    cases.update({("combination", combo.id): combo.factors for combo in executed_combinations})
    tags = sorted(nodes)
    equations = np.asarray([[model.dof_map[node, dof] for dof in dofs] for node in tags])
    support_ids = sorted({node for result in results_by_case.values() for node in result.reactions})
    displacement_scenarios = {}
    reaction_scenarios = {}
    for identity, factors in cases.items():
        if scope is not None and identity not in scope:
            continue
        vector = sum(factor * results_by_case[key].displacements for key, factor in factors.items())
        displacement = np.append(vector, 0.0)[equations]
        magnitudes = np.linalg.norm(displacement[:, :3], axis=1)
        displacement_scenarios[identity] = {
            node: {name: [value] for name, value in zip(displacement_components,
                                                       (*row, magnitude))}
            for node, row, magnitude in zip(tags, displacement, magnitudes)
        }
        reactions = {}
        for node in support_ids:
            total = np.zeros(6)
            for key, factor in factors.items():
                result = results_by_case[key]
                total += factor * np.r_[result.reactions.get(node, np.zeros(3)),
                                        result.reaction_moments.get(node, np.zeros(3))]
            reactions[node] = {name: [value] for name, value in zip(action_components, total)}
        reaction_scenarios[identity] = reactions
    return (signed_state_envelopes(displacement_scenarios, displacement_components),
            signed_state_envelopes(reaction_scenarios, action_components))


def member_result_samples(profile):
    """Adapt a recovered GUI profile to component and deflection envelope samples."""
    return {
        **dict(zip(MEMBER_FORCE_COMPONENTS,
                   (profile[key] for key in ("axial", "shear_y", "shear_z", "torsion",
                                             "moment_y", "moment_z")))),
        "stations_m": profile["stations"], "station_side": profile["station_side"],
        "length": profile["length"],
        "translation_m": profile["translation_magnitude_m"],
        "chord_deflection_m": np.linalg.norm(profile["local_chord_relative_m"][:, 1:], axis=1),
    }


def force_state_at(profile, station_m, side=""):
    """Return a compatible state at an existing physical sample, with exact side matching."""
    samples = member_result_samples(profile)
    indices = np.flatnonzero((samples["stations_m"] == station_m)
                             & (samples["station_side"] == side))
    if len(indices) != 1:
        raise ValueError("Select a sampled station and its discontinuity side")
    return {component: float(samples[component][indices[0]])
            for component in MEMBER_FORCE_COMPONENTS}


def stationwise_force_envelope(inputs_by_scenario):
    """Evaluate all scenarios on the same physical stations and discontinuity sides."""
    from collections import defaultdict

    stations, jumps = set(), set()
    for scenario, inputs in inputs_by_scenario.items():
        profile = station_forces_for_member(*inputs, critical=True, exact_sides=True)
        stations.update(profile["stations_m"])
        jumps.update(x for x, side in zip(profile["stations_m"], profile["station_side"]) if side)
    samples = defaultdict(dict)
    for scenario, inputs in inputs_by_scenario.items():
        profile = station_forces_for_member(*inputs, critical=True, exact_sides=True,
                                            extra_stations=stations, side_stations=jumps)
        for index, key in enumerate(zip(profile["stations_m"], profile["station_side"])):
            station, side = key
            samples[scenario][key] = {
                **{component: [profile[component][index]] for component in MEMBER_FORCE_COMPONENTS},
                "stations_m": [station], "station_side": [side], "length": inputs[2],
            }
    return signed_state_envelopes(samples, MEMBER_FORCE_COMPONENTS)
