"""Isolated legacy-vs-catalog torsion experiment. The shipped CSVs are never edited."""
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bridge_core as core
from bridge_reports import _member_end_forces


def analyze(catalog):
    for func in (core.element_stiffness_global, core._element_stiffness_readonly):
        func.cache_clear()
    try:
        with patch.object(core, "SECTIONS", catalog):
            model, _, _, results, combos = core.run_rev3_workflow()
            values = {}
            for result in results:
                factors = {result.load_case_id: 1.0}
                values[f"case {result.load_case_id}"] = (result.displacements, factors,
                    result.equilibrium)
            for combo, _, _ in combos:
                _, u = model.solve_combination(combo)
                values[f"combination {combo.id}"] = (u, combo.factors,
                    model.combination_equilibrium[combo.id])
            keys=list(values)
            u = np.stack([model._full_system(values[key][0])[1].reshape(-1,6) for key in keys])
            f = np.stack([list(_member_end_forces(model,*values[key][:2]).values()) for key in keys])
            r = []
            for key in keys:
                displacement, factors, _ = values[key]
                full = sum(factor * model._load_vectors(model.load_cases[case_id-1])[1]
                           for case_id, factor in factors.items())
                r.append(list(model._compute_reactions(displacement,full).values()))
            print(f"Condition estimate={model.scaled_condition:.9g}; "
                  f"force residual={max(e.force_norm for _,_,e in values.values()):.9g} kN; "
                  f"moment residual={max(e.moment_norm for _,_,e in values.values()):.9g} kN.m")
            return keys,u,f,np.asarray(r)
    finally:
        for func in (core.element_stiffness_global, core._element_stiffness_readonly):
            func.cache_clear()


def main():
    print("Experimental comparison only; standard 9 cases + 26 combinations.")
    print("Section | shape | Iy | Iz | Iy+Iz | catalog J | J/legacy | percent | source | status")
    for name,s in core.SECTIONS.items():
        legacy=s["Iy"]+s["Iz"]
        ratio=s["J"]/legacy
        print(f"{name} | {s['type']} | {s['Iy']:g} | {s['Iz']:g} | "
              f"{legacy:g} | {s['J']:g} | {ratio:.6g} | {(ratio-1)*100:+.4g}% | "
              f"{s['source']} | {s['verification_status']}")
    print("Legacy:")
    keys,u,f,r=analyze(core.SECTIONS)
    print("Catalog J (experimental):")
    catalog_keys,cu,cf,cr=analyze({
        key: dict(section,torsion_basis="catalog_J") for key,section in core.SECTIONS.items()
    })
    assert keys==catalog_keys and all(s["torsion_basis"]=="legacy_polar" for s in core.SECTIONS.values())

    def summary(label,before,after,ids):
        index=np.unravel_index(np.argmax(np.abs(after-before)),before.shape)
        def peak(arr):
            ix=np.unravel_index(np.argmax(np.abs(arr)),arr.shape)
            return f"{abs(arr[ix]):.9g} at {keys[ix[0]]}, {ids[ix[1]]}, component {ix[2]+1}"
        print(f"{label} | max change {abs((after-before)[index]):.9g} at "
              f"{keys[index[0]]}, {ids[index[1]]}, component {index[2]+1} | "
              f"legacy peak {peak(before)} | catalog peak {peak(after)}")

    nodes=list(range(1,len(core.NODES)+1))
    members=[m for m,_,_ in core.MEMBERS]
    supports=list(core.SUPPORTS)
    for name, i in (("translations m",slice(0,3)),("rotations rad",slice(3,6))):
        summary(name,u[:,:,i],cu[:,:,i],nodes)
    for name,indices in (("axial kN",[0,6]),("shear kN",[1,2,7,8]),
                         ("bending kN.m",[4,5,10,11]),("torsion kN.m",[3,9])):
        summary(name,f[:,:,indices],cf[:,:,indices],members)
    summary("support reactions kN",r,cr,supports)


if __name__=="__main__":
    main()
