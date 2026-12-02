"""Compare Phase 1 default responses with the Phase 0.5 Git checkpoint."""
from collections import Counter
from dataclasses import asdict
from pathlib import Path
import sys
from time import perf_counter
from types import ModuleType
import warnings
from shutil import which
import subprocess
from tempfile import TemporaryDirectory

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
BASE = "be6ccce45ed5da592924d10ad0b66a2d4b0f7066"
GIT = which("git") or Path.home() / (
    "AppData/Local/GitHubDesktop/app-3.6.11/resources/app/git/cmd/git.exe"
)
sys.path.insert(0, str(ROOT))
import bridge_core as current
import bridge_reports as current_reports


def baseline_file(filename):
    return subprocess.check_output([GIT, "show", f"{BASE}:{filename}"], cwd=ROOT)


def archived_module(name, filename, directory):
    module = ModuleType(name)
    module.__file__ = str(directory / filename)
    sys.modules[name] = module
    exec(compile(baseline_file(filename), f"{BASE}/{filename}", "exec"), module.__dict__)
    return module


def main():
    start = perf_counter()
    immutable = ("model_data/nodes.csv", "model_data/visual_context.csv",
                 "requirements.txt", "test_bridge.py", "test_phase_0_5_regressions.py")
    for filename in immutable:
        assert (ROOT / filename).read_bytes().replace(bytes((13, 10)), bytes((10,))) == baseline_file(filename), filename
    with TemporaryDirectory(prefix="forth-phase05-") as folder:
        directory = Path(folder)
        (directory / "model_data").mkdir()
        for filename in ("nodes.csv", "members.csv", "supports.csv", "visual_context.csv"):
            path = directory / "model_data" / filename
            path.write_bytes(baseline_file(f"model_data/{filename}"))
        pre = archived_module("_phase05_core", "bridge_core.py", directory)
        sys.modules["bridge_core"] = pre
        try:
            pre_reports = archived_module("_phase05_reports", "bridge_reports.py", directory)
        finally:
            sys.modules["bridge_core"] = current

    print("Reference commit:", BASE)
    print("Solver inputs loaded separately from their respective databases")
    print("Interpreter:", sys.executable, "NumPy:", np.__version__)
    counts = Counter()
    maxima = Counter()

    def compare(category, before, after, label):
        before = np.asarray(before)
        after = np.asarray(after)
        if not (np.isfinite(before).all() and np.isfinite(after).all()):
            raise AssertionError(f"Non-finite values: {category} / {label}")
        np.testing.assert_array_equal(before, after, err_msg=f"{category} / {label}")
        counts[category] += before.size
        maxima[category] = max(maxima[category], float(np.max(np.abs(before - after))))

    def require_equal(before, after, name):
        if before != after:
            raise AssertionError(f"Metadata difference: {name}")

    for attr in ("NODES", "MEMBERS", "SUPPORTS", "VISUAL_CONTEXT",
                 "MEMBER_GROUPS", "MEMBER_MATERIAL", "MEMBER_SECTION"):
        require_equal(getattr(pre, attr), getattr(current, attr), attr)
    for attr in ("MATERIALS", "SECTIONS"):
        before, after = getattr(pre, attr), getattr(current, attr)
        require_equal(set(before), set(after), f"{attr} identifiers")
        for key, row in before.items():
            require_equal(row, {field: after[key][field] for field in row}, key)
    nodes = sorted(current.NODES)
    supports = sorted(current.SUPPORTS)
    members = [member_id for member_id, _, _ in current.MEMBERS]
    for member in members:
        require_equal(pre.member_properties(member), current.member_properties(member), member)

    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        a, ad, _, ar, ac = pre.run_rev3_workflow(run_analysis=True)
        b, bd, _, br, bc = current.run_rev3_workflow(run_analysis=True)
        require_equal(asdict(ad), asdict(bd), "diaphragm")
        require_equal(a.dof_map, b.dof_map, "DOF mapping")
        print(f"Nodes={len(nodes)} Members={len(members)} Supports={len(supports)}")
        print(f"Basic cases={len(ar)} Default workflow combinations={len(ac)}")
        a_full, b_full = {}, {}

        def responses(prefix, label, u1, u2, r1, r2, f1, f2, loads1, loads2):
            compare(prefix + " node displacements",
                    [pre_reports._node_displacement(a, u1, n) for n in nodes],
                    [current_reports._node_displacement(b, u2, n) for n in nodes], label)
            compare(prefix + " support reactions",
                    [r1[n] for n in supports], [r2[n] for n in supports], label)
            compare(prefix + " member loads",
                    [loads1[m] for m in members], [loads2[m] for m in members], label)
            end1 = pre_reports._member_end_forces(a, u1, f1)
            end2 = current_reports._member_end_forces(b, u2, f2)
            compare(prefix + " member end forces", [end1[m] for m in members],
                    [end2[m] for m in members], label)

        for p, q, r, s in zip(a.load_cases, b.load_cases, ar, br, strict=True):
            before, after = asdict(p), asdict(q)
            if p.id == 9:
                # The old descriptive 11.7 was inconsistent with the actual alpha of 12.
                before.pop("description")
                after.pop("description")
            require_equal(before, after, p.name)
            require_equal(r.totals, s.totals, p.name + " totals")
            factors = {p.id: 1.0}
            active1, full1, _ = a._load_vectors(p)
            active2, full2, _ = b._load_vectors(q)
            a_full[p.id], b_full[p.id] = full1, full2
            compare("Case active loads", active1, active2, p.name)
            compare("Case full nodal loads", full1, full2, p.name)
            compare("Case force residuals", [r.equilibrium_error], [s.equilibrium_error], p.name)
            responses("Case", p.name, r.displacements, s.displacements,
                      r.reactions, s.reactions, factors, factors,
                      pre_reports._member_load_vectors(a, factors),
                      current_reports._member_load_vectors(b, factors))

        for (p, force1, u1), (q, force2, u2) in zip(ac, bc, strict=True):
            require_equal(asdict(p), asdict(q), p.name)
            compare("Workflow combination response maxima", [force1, u1], [force2, u2], p.name)

        defined1 = pre.all_combinations(a.load_cases)
        defined2 = current.all_combinations(b.load_cases)
        for p, q in zip(defined1, defined2, strict=True):
            require_equal(asdict(p), asdict(q), p.name)
        combos1 = [row[0] for row in ac]
        combos2 = [row[0] for row in bc]
        assert len(defined2) == 30 and len(combos2) == 26
        inactive = {item.id for item in defined2} - {item.id for item in combos2}
        assert inactive == {27, 28, 29, 30}
        print("Defined combinations:", len(defined2), "not executed:", sorted(inactive))
        xyz = np.asarray([current.NODES[n] for n in nodes])

        def moment(full, result):
            loads = full.reshape(-1, 6).copy()
            for node, force in result.reactions.items():
                loads[node - 1, :3] += force
            for node, couple in getattr(result, "reaction_moments", {}).items():
                loads[node - 1, 3:] += couple
            return (np.cross(xyz, loads[:, :3]) + loads[:, 3:]).sum(axis=0)

        for r, s in zip(ar, br, strict=True):
            compare("Case origin moment residuals", moment(a_full[r.load_case_id], r),
                    moment(b_full[s.load_case_id], s), r.load_case_name)
        print("Maximum force residual (kN):", max(r.equilibrium_error for r in br))
        print("Maximum origin moment residual component (kN.m):",
              max(np.max(np.abs(moment(b_full[r.load_case_id], r))) for r in br))
        for p, q in zip(combos1, combos2, strict=True):
            require_equal(asdict(p), asdict(q), p.name)
            active1, u1 = a.solve_combination(p)
            active2, u2 = b.solve_combination(q)
            full1 = sum(a_full[i] * factor for i, factor in p.factors.items())
            full2 = sum(b_full[i] * factor for i, factor in q.factors.items())
            compare("Combination active loads", active1, active2, p.name)
            compare("Combination full nodal loads", full1, full2, p.name)
            responses("Combination", p.name, u1, u2,
                      a._compute_reactions(u1, full1), b._compute_reactions(u2, full2),
                      p.factors, q.factors,
                      pre_reports._member_load_vectors(a, p.factors),
                      current_reports._member_load_vectors(b, q.factors))

    print("Tolerance: atol=0, rtol=0. Same inputs, runtime, solver operations and recovery.")
    print("Component counts and maximum absolute differences in native units:")
    for category, count in counts.items():
        print(f"{category}: {count}; max delta {maxima[category]:.16g}")
    print("Total numeric components compared:", counts.total())
    print("Captured warnings:", [(w.category.__name__, str(w.message)) for w in captured])
    print(f"Elapsed seconds: {perf_counter() - start:.3f}")


if __name__ == "__main__":
    main()
