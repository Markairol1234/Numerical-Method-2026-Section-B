# Phase 1 analysis comparison

Command: `.\.venv\Scripts\python.exe -B verification\compare_phase_1.py`.

The harness reads baseline code and CSVs directly from Git commit be6ccce, with current data loaded separately. It compares resolved engineering properties, geometry, restraint flags, member incidences, load-case and combination definitions, and full output components. Numerical comparisons use zero absolute and relative tolerance since the engineering data and floating-point operation order are preserved on the same runtime. The old temperature description was excluded from the metadata check because it did not describe the numerical property actually used. The four thermal combinations were not solved in this verification.

```text
Reference commit: be6ccce45ed5da592924d10ad0b66a2d4b0f7066
Solver inputs loaded separately from their respective databases
Interpreter: C:\Projects\Forth_Bridge_Project\.venv\Scripts\python.exe NumPy: 2.5.5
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
Elapsed seconds: 37.371
```
