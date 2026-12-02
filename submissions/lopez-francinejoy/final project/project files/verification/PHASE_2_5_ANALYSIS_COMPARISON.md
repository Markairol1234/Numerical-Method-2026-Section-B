# Phase 2.5 default comparison

Reference de9ff148d4a23d4faf9e994e9b4e0338388a8f10. The harness loads the reference core and reports from Git with an independent temporary database. All six data tables and previous tests are checked against the baseline. Both models retain the legacy default.

The first condition-estimate check differed by about 0.43% even though the configuration was unchanged. SciPy onenormest samples randomized sign vectors. The harness gives each run the same seed and restores the caller RNG state. The production estimator is unchanged. With fixed sampling, all 2,410,434 values matched exactly, including all joint components, forces, moments, scales, maxima, residuals and the condition estimate. Both runs warned on zero scenarios. No physical numerical changes were found.

```text
Reference commit: de9ff148d4a23d4faf9e994e9b4e0338388a8f10
Solver inputs loaded separately from their respective databases
Interpreter: C:\Projects\Forth_Bridge_Project\.venv\Scripts\python.exe NumPy: 2.5.5
_phase2_core: setup 0.206s; cases 2.791s; combinations 0.242s; wall 3.238s; CPU 2.734s
bridge_core: setup 0.183s; cases 1.661s; combinations 0.165s; wall 2.009s; CPU 1.969s
Condition comparison seed: 250 for each model
Current validated CSV load: 0.022s
Current measured stages: {'restraint_check_s': 0.010233199980575591, 'active_assembly_s': 0.581463199981954, 'factorization_s': 0.08205299999099225, 'conditioning_s': 0.04163940000580624, 'full_assembly_s': 0.16465019999304786, 'equilibrium_s': 0.12648490018909797}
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
Workflow combination response maxima: 52; max delta 0
Case origin moment residuals: 27; max delta 0
Combination active loads: 133068; max delta 0
Combination full nodal loads: 134316; max delta 0
Combination node displacements: 134316; max delta 0
Combination support reactions: 1248; max delta 0
Combination member loads: 626496; max delta 0
Combination member end forces: 626496; max delta 0
Total numeric components compared: 2410434
Captured warnings: []
Elapsed seconds: 46.223
```

All 35 scenarios passed. Maximum global residual norms were 2.616080577e-8 kN and 1.757790984e-5 kN.m, equal to Phase 2. The earlier complete per-scenario equilibrium record remains valid.
