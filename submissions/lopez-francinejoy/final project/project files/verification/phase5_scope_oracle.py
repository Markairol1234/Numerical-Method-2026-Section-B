"""Independent full-model scope oracle using NumPy record selection."""
from pathlib import Path
from sys import path
from time import perf_counter
from types import SimpleNamespace

import numpy as np

path.insert(0, str(Path(__file__).resolve().parents[1]))
import bridge_core as core
from bridge_app import SolverApp
from bridge_results import MEMBER_FORCE_COMPONENTS as COMPONENTS, member_result_samples
from bridge_results import signed_state_envelopes
from result_envelope_dialog import SCOPES

model, _, _, results, combos = core.run_rev3_workflow()
by_case = {result.load_case_id: result for result in results}
scenarios = {("case", case.id): (case.name, "Basic", {case.id: 1.0})
             for case in model.load_cases}
scenarios.update({("combination", combo.id): (combo.name, combo.design_method, combo.factors)
                  for combo, *_ in combos})
scopes = {name: {key for key, (_, method, _) in scenarios.items()
                 if kinds is None or method in kinds} for name, kinds in SCOPES.items()}
assert {name: len(keys) for name, keys in scopes.items()} == {
    "Basic cases": 9, "Strength (LRFD)": 12, "Service (ASD)": 14,
    "All combinations": 26, "All executed scenarios": 35,
}
scopes["Selected case 4 and combination 2"] = {("case", 4), ("combination", 2)}
assert not ({("combination", key) for key in range(27, 31)} & scenarios.keys())
start = perf_counter()
raw = {}
for identity, (_, _, factors) in sorted(scenarios.items()):
    u = sum(factor * by_case[key].displacements for key, factor in factors.items())
    _, profiles = SolverApp._member_force_results(SimpleNamespace(model=model), u, factors)
    raw[identity] = {key: member_result_samples(profile) for key, profile in profiles.items()}
print(f"Recovered {len(raw)} scenarios once in {perf_counter()-start:.3f} s", flush=True)
for scope, identities in scopes.items():
    selected = {key: raw[key] for key in sorted(identities)}
    actual = signed_state_envelopes(selected, COMPONENTS)
    count = 0
    for member, records in actual.items():
        regions = [values[member] for values in selected.values()]
        block = np.concatenate([np.column_stack([s[c] for c in COMPONENTS]) for s in regions])
        station = np.concatenate([s["stations_m"] for s in regions])
        sides = np.concatenate([s["station_side"] for s in regions])
        scenario_index = np.repeat(np.arange(len(regions)), [len(s["stations_m"]) for s in regions])
        for col, component in enumerate(COMPONENTS):
            values = block[:, col]
            for key, row in (("min", values.argmin()), ("max", values.argmax()),
                             ("absolute", np.abs(values).argmax())):
                observed = records[component][key]
                expected = (values[row], tuple(selected)[scenario_index[row]], station[row],
                            sides[row], dict(zip(COMPONENTS, block[row].tolist())))
                got = (observed["value"], observed["scenario"], observed["station_m"],
                       observed["side"], observed["state"])
                assert got == expected, (scope,member,component,key,got,expected)
                assert observed["station_fraction"] == station[row] / regions[0]["length"]
                count += 1
    assert count == 36144
    print(f"{scope}: {len(selected)} scenarios, {count} exact governing records", flush=True)
