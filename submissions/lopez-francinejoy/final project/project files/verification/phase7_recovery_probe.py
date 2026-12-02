"""Compare changed display-recovery entry point with the accepted Phase 6 method."""
import ast
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bridge_app as gui
import bridge_core as core

git = Path(os.environ["LOCALAPPDATA"]) / "GitHubDesktop/app-3.6.11/resources/app/git/cmd/git.exe"
baseline = subprocess.check_output([str(git), "show", "9faa3ff:bridge_app.py"], cwd=ROOT).decode("utf-8")
definition = next(item for klass in ast.parse(baseline).body
                  if isinstance(klass, ast.ClassDef) and klass.name == "SolverApp"
                  for item in klass.body if isinstance(item, ast.FunctionDef)
                  and item.name == "_member_force_results")
space = vars(gui).copy()
exec(compile(ast.Module(body=[definition], type_ignores=[]), "Phase 6 display recovery", "exec"), space)
reference = space[definition.name]
model, _, _, results, combinations = core.run_rev3_workflow()
window = SimpleNamespace(model=model)
values = [(f"case:{result.load_case_id}", result.displacements, {result.load_case_id: 1.0})
          for result in results]
values.extend((f"combination:{combo.id}", model.solve_combination(combo)[1], combo.factors)
              for combo, *_ in combinations)
members = {core.MEMBERS[0][0], core.MEMBERS[len(core.MEMBERS)//2][0], core.MEMBERS[-1][0]}
fields = ("stations", "station_side", "axial", "shear_y", "shear_z", "moment_y", "moment_z", "torsion",
          "global_translation_m", "translation_magnitude_m", "local_chord_relative_m", "local_y", "local_z")
matches = 0
for identity, vector, factors in values:
    old_max, old = reference(window, vector, factors)
    new_max, new = gui.SolverApp._member_force_results(window, vector, factors)
    _, filtered = gui.SolverApp._member_force_results(window, vector, factors, members=members)
    assert len(old) == len(new) == 2008 and new_max == old_max
    assert filtered.keys() == members
    for key, profile in new.items():
        for field in fields:
            np.testing.assert_array_equal(profile[field], old[key][field])
            matches += np.size(profile[field])
            if key in filtered:
                np.testing.assert_array_equal(filtered[key][field], old[key][field])
    print(f"{identity} passed", flush=True)
print(f"{len(values)} scenarios: exact equality across {matches:,} recovered display values; three filtered members matched each scenario.")
