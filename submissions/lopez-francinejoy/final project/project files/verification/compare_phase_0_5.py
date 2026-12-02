"""Compare default Phase 0 responses with the current source on the same inputs."""
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
import sys
from time import perf_counter
from types import ModuleType
import warnings
from zipfile import ZipFile

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
BACKUP = ROOT.parent / "Forth_Bridge_Phase0_Baseline_protected.zip"
sys.path.insert(0, str(ROOT))
import bridge_core as current
import bridge_reports as current_reports


def archived_module(name, filename, archive):
    module = ModuleType(name)
    module.__file__ = str(ROOT / filename)
    sys.modules[name] = module
    exec(compile(archive.read(filename), f"{BACKUP.name}/{filename}", "exec"),
         module.__dict__)
    return module


def main():
    start = perf_counter()
    with ZipFile(BACKUP) as archive:
        for name in archive.namelist():
            if name in {"bridge_app.py", "bridge_core.py", "CHANGELOG.md"}:
                continue
            if archive.read(name) != (ROOT / name).read_bytes():
                raise AssertionError(f"Unexpected original-file change: {name}")
        pre = archived_module("_phase0_core", "bridge_core.py", archive)
        sys.modules["bridge_core"] = pre
        try:
            pre_reports = archived_module("_phase0_reports", "bridge_reports.py", archive)
        finally:
            sys.modules["bridge_core"] = current

    print("Protected baseline SHA-256:", sha256(BACKUP.read_bytes()).hexdigest())
    print("Input provenance: verified byte-identical CSVs used by both source versions")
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

    for attr in ("NODES", "MEMBERS", "SUPPORTS", "MATERIALS", "SECTIONS",
                 "MEMBER_GROUPS", "MEMBER_MATERIAL", "MEMBER_SECTION"):
        require_equal(getattr(pre, attr), getattr(current, attr), attr)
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
            require_equal(asdict(p), asdict(q), p.name)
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

        combos1 = pre.all_combinations(a.load_cases)
        combos2 = current.all_combinations(b.load_cases)
        print("Combinations compared including separate thermal combinations:", len(combos1))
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
