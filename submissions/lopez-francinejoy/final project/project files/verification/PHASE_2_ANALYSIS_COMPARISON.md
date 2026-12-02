# Phase 2 default numerical comparison

Run `.\.venv\Scripts\python.exe -B verification\compare_phase_2.py`. It reads the Phase 1 source and model from Git and instantiates that reference with separate temporary input files. All six model tables and original tests are checked against the commit. Both runs use identical engineering properties and computational runtime.

All 2,229,238 default values matched exactly. No unexplained or tolerance-dependent default differences were detected. Defect corrections affect previously defective paths and diagnostic outputs. The experimental torsion differences are reported separately.

```text
Reference commit: f39eebf8a825ad5042e50ea31445591cae577832
Solver inputs loaded separately from their respective databases
Interpreter: C:\Projects\Forth_Bridge_Project\.venv\Scripts\python.exe NumPy: 2.5.5
_phase1_core: setup 0.203s; cases 2.484s; combinations 0.056s; wall 2.743s; CPU 2.422s
bridge_core: setup 0.137s; cases 1.810s; combinations 0.182s; wall 2.129s; CPU 1.938s
Current validated CSV load: 0.018s
Current measured stages: {'restraint_check_s': 0.009551800030749291, 'active_assembly_s': 0.6020281999954022, 'factorization_s': 0.08854269998846576, 'conditioning_s': 0.03235990001121536, 'full_assembly_s': 0.2258348999894224, 'equilibrium_s': 0.14699320023646578}
active sparse storage: shape=(5118, 5118), nonzeros=92606, bytes=1131748
full sparse storage: shape=(5166, 5166), nonzeros=93318, bytes=1140484
reduced sparse storage: shape=(5118, 5118), nonzeros=92606, bytes=1131748
Scaled condition estimate: 345136.3449785478
Diagnostics warnings: []
Equilibrium statuses: {'pass': 35}
Nodes=861 Members=2008 Supports=16
Basic cases=9 Default workflow combinations=26
Defined combinations: 30 not executed: [27, 28, 29, 30]
Maximum force residual (kN): 2.5203917175531387e-08
Maximum origin moment residual component (kN.m): 1.6269739717245102e-05
Tolerance: atol=0, rtol=0. Same inputs, runtime, solver operations and recovery.
Component counts and maximum absolute differences in native units:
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
Total numeric components compared: 2229238
Captured warnings: []
Elapsed seconds: 42.044
```

See PHASE_2_EQUILIBRIUM_RESULTS.csv for every individual diagnostic.
