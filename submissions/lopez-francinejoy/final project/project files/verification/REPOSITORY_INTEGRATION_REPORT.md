# Phase 0.5 repository integration verification

25 November 2026 · Windows · Local integration only

## Repositories and backups

- Original Git checkout: C:\Users\lowelle\OneDrive\文档\GitHub\Forth_Bridge_Project.
- Stabilized source: C:\Projects\Forth_Bridge.
- Unified checkout: C:\Projects\Forth_Bridge_Project.
- Base: 6101ddb13764d55e10ed2e06a3103331408af88c on gumawa-ako-bago-eto-yon.
- Integration branch: phase-0.5-integration.
- Backups: C:\Projects\Forth_Bridge_Project_integration_backup. The verified bundle covers all 13 refs. The verified ZIP includes the 154 original file paths and bytes, including .git configuration, objects, index and reflogs. The independent local checkout retained those original refs and metadata before branching. Git fsck passed. Both original project directories and protected ZIPs were retained.
- GitHub origin remains https://github.com/francinejoy-lopez/Forth_Bridge_Project.git. The locally recorded development tip matches the base. The noninteractive remote probe exited 128 because GitHub credentials were unavailable. A live tip comparison and fetch are pending. No fetch, pull, push, merge or pull request was performed.

```text
cf8e7cd0da9ebdde3b3780cabde97a5ac7c566111d3e12414f9852e2c6ef1a84  all-refs.bundle
ba3ec015129fb701a483e8cd45fda86759045e820ab19e17fa31104f44690acf  repository-snapshot.zip
783d6505325ad37ee14a034fca31f43812336be54b411773b70df5d545591097  refs.txt
```

## Integrated changes

The repository versions of bridge_core.py and bridge_app.py first matched the protected Phase 0 ZIP byte-for-byte. Their integrated versions match the stabilized Phase 0.5 ZIP byte-for-byte. The solver patch restores all six existing load controls and default values. The renderer patch handles tuple and QRect viewports. The original test suite, requirements and .gitattributes remain unchanged. Repository-only guides, compatibility files, standalone renderer, analysis outputs and plots were preserved. The user guide received a narrow Loads-tab edit. The 22 tracked bytecode files were removed from the index and retained on disk. The approved ignore rules prevent restaging them and exclude the isolated environment and temporary files.

## Verification

Test discovery used unittest with pattern test*.py and confirmed 139 originals plus two regressions. The numerical probe adapted compare_phase_0_5.py in memory to compare the stabilized ZIP source with the integrated source against the same working CSVs and runtime. It checked resolved member properties, node coordinates, connectivity, restraints, input load definitions, all 30 combination definitions and full responses for the 26 combinations actually executed by the default workflow. The four thermal combinations remained outside this workflow. Moments were evaluated about the model origin from equivalent nodal couples and position cross force. Neither run exported or regenerated files.

The GUI probe used temporary Qt settings. It checked startup, both tabs, QtAgg drawing, OpenGL framebuffer content, projection formats, switching, resize, all six edited values through the analysis action, and clean close. Manual interaction remains pending. See RENDERER_REQUIREMENTS.md for the checklist. Codex Desktop, VS Code, the Codex extension and GitHub Desktop registration are part of the workspace handoff.

```text
=== ENVIRONMENT ===
Python 3.14.7
No broken requirements found.
numpy 2.5.5
scipy 1.18.1
matplotlib 3.11.2
PyQt6 6.10.2
PyOpenGL 3.1.10
pyqtgraph 0.14.0
Interpreter: C:\Projects\Forth_Bridge_Project\.venv\Scripts\python.exe
=== TESTS ===
.............................................................................................................................................
----------------------------------------------------------------------
Ran 141 tests in 45.326s

OK
Actual counts: 141 run, 141 passed, 0 failures, 0 errors, 0 skipped
=== NUMERICAL COMPARISON ===
Stabilized reference SHA-256: 7404c5b3c347ae2cd28c652acb14a2f3419b11e53b35bb9fca55d5339226eac1
Input provenance: verified byte-identical CSVs used by both source versions
Interpreter: C:\Projects\Forth_Bridge_Project\.venv\Scripts\python.exe NumPy: 2.5.5
Nodes=861 Members=2008 Supports=16
Basic cases=9 Default workflow combinations=26
Defined combinations: 30 unexecuted by this check: [27, 28, 29, 30]
Maximum force residual (kN): 2.5203917175531387e-08
Maximum moment residual component (kN*m): 1.6269739717245102e-05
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
Case origin moment residual: 27; max delta 0
Combination active loads: 133068; max delta 0
Combination full nodal loads: 134316; max delta 0
Combination node displacements: 134316; max delta 0
Combination support reactions: 1248; max delta 0
Combination member loads: 626496; max delta 0
Combination member end forces: 626496; max delta 0
Total numeric components compared: 2229238
Captured warnings: []
Elapsed seconds: 33.768
=== GUI ===
Platform, Qt, visible: windows 6.10.2 True
Tabs: ['Loads', 'Validation', 'Combinations', 'Results', 'Model']
Default renderer: Matplotlib
Renderer options: ['Matplotlib', 'OpenGL']
Loads QtAgg axes: 1
Model Matplotlib axes: 2
Tuple and QRect projection matrices match
OpenGL paint: 1466x754 framebuffer, 34 sampled colors, 1 bridge render items
GL version, GPU, error: b'4.6.0 - Build 32.0.101.6733' b'Intel(R) UHD Graphics' 0
Six GUI inputs analyzed: {'deck_dead_kNm': 8.0, 'railway_live_kNm': 4.5, 'point_total_kN': 30.0, 'cf_wind': 1.5, 'cs': 0.2, 'self_weight_factor': -0.5}
GUI edited analysis: Results for: BRIDGE SELF-WEIGHT deck dead kN/m: 8.0
OpenGL framebuffer after resize: 921 663
Renderer switched back to Matplotlib; redraw passed
Clean shutdown: window closed
Python warnings: []
Qt messages: []
Dialogs: []
Unhandled callbacks: []
Elapsed seconds: 11.307
```

## Changed-file inventory

```text
A	.gitignore
A	AGENTS.md
A	CHANGELOG.md
M	FORTH_BRIDGE_USER_GUIDE.md
A	MASTER_AGENDA.md
A	PROJECT_REQUIREMENTS.md
A	RENDERER_REQUIREMENTS.md
A	TASK_TRACKER.md
A	VERIFICATION.md
D	__pycache__/_api_check.cpython-314.pyc
D	__pycache__/bridge_app.cpython-314.pyc
D	__pycache__/bridge_core.cpython-314.pyc
D	__pycache__/bridge_render.cpython-314.pyc
D	__pycache__/bridge_reports.cpython-314.pyc
D	__pycache__/cube_solver_rev3-2.cpython-314.pyc
D	__pycache__/cube_solver_rev3.cpython-314.pyc
D	__pycache__/cube_structure_legacy.cpython-314.pyc
D	__pycache__/cube_structure_rev4.cpython-314.pyc
D	__pycache__/forth_bridge_calculation_report.cpython-314.pyc
D	__pycache__/forth_bridge_model.cpython-314.pyc
D	__pycache__/forth_bridge_parametric.cpython-314.pyc
D	__pycache__/generate_forth_bridge_deliverables.cpython-314.pyc
D	__pycache__/gl_viewer.cpython-314.pyc
D	__pycache__/make_zip.cpython-314.pyc
D	__pycache__/render_bridge.cpython-314.pyc
D	__pycache__/rev3_analysis.cpython-314.pyc
D	__pycache__/rev3_benchmarks.cpython-314.pyc
D	__pycache__/rev3_loads.cpython-314.pyc
D	__pycache__/rev3_viewer.cpython-314.pyc
D	__pycache__/test_bridge.cpython-314.pyc
D	__pycache__/test_cube_solver_rev3.cpython-314.pyc
M	bridge_app.py
M	bridge_core.py
A	original_exports/combination_factors.csv
A	original_exports/load_cases.csv
A	original_exports/member_end_forces.csv
A	original_exports/nodal_displacements.csv
A	original_exports/section_properties.csv
A	original_exports/support_reactions.csv
A	test_phase_0_5_regressions.py
A	verification/ENVIRONMENT_REPORT.md
A	verification/GUI_BASELINE_REPORT.md
A	verification/LOCAL_SETUP_REPORT.md
A	verification/PHASE_0_5_CLOSEOUT.md
A	verification/PHASE_0_5_CLOSEOUT_NUMERICS.txt
A	verification/PHASE_0_5_CLOSEOUT_TESTS.txt
A	verification/PHASE_0_5_WINDOWS_REPORT.md
A	verification/REPOSITORY_INTEGRATION_REPORT.md
A	verification/WINDOWS_BASELINE_ANALYSIS_RESULTS.txt
A	verification/WINDOWS_BASELINE_TEST_RESULTS.txt
A	verification/baseline_tests.log
A	verification/compare_phase_0_5.py
A	verification/full_model.log
A	verification/original_sha256.txt
```
