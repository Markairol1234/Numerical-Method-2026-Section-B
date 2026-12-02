# Phase 3 original bridge regression

Reference commit 7dac5aecf70be39a3894297c0f4eb90acd783464. Run verification/compare_phase_3.py in the isolated interpreter. The harness reads the prior source and CSVs directly from Git. It validates all six current CSV files and the original test files against the baseline. Both condition estimates use the same comparison-only RNG seed.

Exactly 2,666,982 components matched. This comprises all prior 2,410,434 components plus 256,548 C4 station coordinates and supported force/moment results across all original members. Station torsion remains unavailable in both runs. All 35 standard scenarios passed equilibrium, with no solver warnings. The original suite, defaults, physical inputs, and 30/26 combination definition/execution remain unchanged.

```text
Reference commit: 7dac5aecf70be39a3894297c0f4eb90acd783464
Solver inputs loaded separately from their respective databases
Interpreter: C:\Projects\Forth_Bridge_Project\.venv\Scripts\python.exe NumPy: 2.5.5
_phase2_core: setup 0.169s; cases 2.623s; combinations 0.404s; wall 3.196s; CPU 2.578s
bridge_core: setup 0.465s; cases 4.459s; combinations 0.446s; wall 5.370s; CPU 4.891s
Condition comparison seed: 250 for each model
Current validated CSV load: 0.067s
Current measured stages: {'restraint_check_s': 0.028112300031352788, 'active_assembly_s': 1.5368706000153907, 'factorization_s': 0.16042740002740175, 'conditioning_s': 0.11301760002970695, 'full_assembly_s': 0.4515741000068374, 'equilibrium_s': 0.3744446000782773}
active sparse storage: shape=(5118, 5118), nonzeros=92606, bytes=1131748
full sparse storage: shape=(5166, 5166), nonzeros=93318, bytes=1140484
reduced sparse storage: shape=(5118, 5118), nonzeros=92606, bytes=1131748
Scaled condition estimate: 346610.7966378135
Diagnostics warnings: []
Equilibrium statuses: {'pass': 35}
Nodes=861 Members=2008 Supports=16
Basic cases=9 Default workflow combinations=26
Defined combinations: 30 not executed: [27, 28, 29, 30]
Maximum force residual (kN): 2.5203917175531387e-08
Maximum origin moment residual component (kN.m): 1.6269739717245102e-05
Tolerance: atol=0, rtol=0. Same inputs, runtime, solver operations and recovery.
Component counts and maximum absolute differences in native units:
Scaled stiffness condition: 1; max delta 0
Diagnostics force_residual: 105; max delta 0
Diagnostics moment_residual: 105; max delta 0
Diagnostics force_scale: 35; max delta 0
Diagnostics moment_scale: 35; max delta 0
Diagnostics joint_force_max: 35; max delta 0
Diagnostics joint_moment_max: 35; max delta 0
Diagnostics joint_residuals: 180810; max delta 0
Diagnostics backward_error: 35; max delta 0
Case active loads: 46062; max delta 0
Case full nodal loads: 46494; max delta 0
Case force residuals: 9; max delta 0
Case node displacements: 46494; max delta 0
Case support reactions: 432; max delta 0
Case member loads: 216864; max delta 0
Case member end forces: 216864; max delta 0
Case 4 stations moment_y_kNm: 42758; max delta 0
Case 4 stations shear_z_kN: 42758; max delta 0
Case 4 stations moment_z_kNm: 42758; max delta 0
Case 4 stations shear_y_kN: 42758; max delta 0
Case 4 stations axial_kN: 42758; max delta 0
Case 4 stations stations_m: 42758; max delta 0
Workflow combination response maxima: 52; max delta 0
Case origin moment residuals: 27; max delta 0
Combination active loads: 133068; max delta 0
Combination full nodal loads: 134316; max delta 0
Combination node displacements: 134316; max delta 0
Combination support reactions: 1248; max delta 0
Combination member loads: 626496; max delta 0
Combination member end forces: 626496; max delta 0
Total numeric components compared: 2666982
Captured warnings: []
Elapsed seconds: 54.074
```
