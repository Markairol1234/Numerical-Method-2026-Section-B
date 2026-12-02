"""Regenerate Phase 4 load and combination audit CSVs."""
import csv
import math
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import bridge_core as core
from load_audit import write_resultants


def main():
    out = ROOT / "verification"
    model, *_ = core.run_rev3_workflow(False)
    write_resultants(out / "PHASE_4_LOAD_RESULTANTS.csv", model)
    cases = {case.id: case.name for case in model.load_cases}
    combos = core.all_combinations(model.load_cases)
    assert len({combo.id for combo in combos}) == len(combos)
    default_ids = {combo.id for combo in
                   core.nscp_lrfd_combinations(model.load_cases) +
                   core.nscp_asd_combinations(model.load_cases)}
    rows = []
    signatures = {}
    for combo in combos:
        assert combo.factors and combo.factors.keys() <= cases.keys()
        assert all(math.isfinite(factor) for factor in combo.factors.values())
        signature = tuple(sorted(combo.factors.items()))
        duplicate_of = signatures.setdefault(signature, combo.id)
        force, displacement = model.solve_combination(combo)
        equilibrium = model.combination_equilibrium[combo.id]
        assert equilibrium.status == "pass", (combo.id, equilibrium.status)
        rows.append({
            "id": combo.id, "name": combo.name, "method": combo.design_method,
            "cases_and_signed_factors": " | ".join(
                f"C{case_id} {cases[case_id]}: {factor:+g}"
                for case_id, factor in combo.factors.items()
            ),
            "source_as_recorded": combo.source,
            "reference_status": "Provisional academic factors; code applicability unverified",
            "default_execution": combo.id in default_ids,
            "default_exclusion_reason": "" if combo.id in default_ids else
            "Thermal variants are separate academic combinations",
            "isolated_audit_executed": True,
            "duplicate_factor_vector_of": "" if duplicate_of == combo.id else duplicate_of,
            "force_residual_kN": equilibrium.force_norm,
            "moment_residual_kNm": equilibrium.moment_norm,
            "equilibrium": equilibrium.status,
            "max_abs_active_load": float(np.max(np.abs(force))),
            "max_abs_active_displacement": float(np.max(np.abs(displacement))),
        })
    with (out / "PHASE_4_COMBINATION_AUDIT.csv").open(
        "w", encoding="utf-8", newline=""
    ) as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
