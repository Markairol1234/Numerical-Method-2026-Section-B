# Phase 1 implementation report

25 November 2026 · Windows · C:/Projects/Forth_Bridge_Project

Baseline be6ccce45ed5da592924d10ad0b66a2d4b0f7066 remained on phase-0.5-integration. Phase 1 was implemented on phase-1-database. Both previous ZIP digests and the pre-implementation bundle digest are recorded in PHASE_1_CHECKSUMS.txt.

## Implementation

- model_database loads and validates the six CSVs before exposing a project snapshot. Diagnostics identify invalid records and unsupported arrangements, while known legacy fallback is reported separately.
- bridge_core uses validated individual member catalogs for stiffness, weight, thermal loading, and downstream force recovery. Its legacy group maps remain available for compatibility. The six support flags control the boundary conditions. Rotational reactions are available separately from the existing three-component force API.
- model_editor validates candidate assignments before atomically replacing the member table. Coordinate writing reverses the existing solver-axis transform. GUI project open and reopen isolate solver caches in separate processes. Edited data invalidates the running analysis.
- bridge_app reads active catalog IDs for colors, labels, utilization and detail values. It shows exact support flags and adds moment columns only when rotational restraints exist. QtAgg remains the default and OpenGL remains available.
- bridge_reports and forth_bridge_calculation_report use active properties and assignment counts. The text and PDF report content use the analytical support descriptions. Historical files were left untouched.
- The documented legacy torsion basis preserves the baseline polar-sum stiffness. Catalog J remains separate. Physical plate dimensions are unavailable. The thermal description was corrected to refer to the assigned material; the numerical alpha was preserved.

## Verification and limitations

Windows unittest discovery passed 149 tests. The 141 existing tests were preserved. Eight new database tests cover rejection cases, legacy loading, exact input migration, save/reopen, isolation, and analytical checks. The two-segment cantilever independently verifies EA, EI and GJ displacement/rotation, root forces and moments, its weight and equivalent thermal end loads. Its expected root force is (-10, -5, 0) kN and root moment is (-3, 0, -20) kN·m. Analytical comparisons use tight relative tolerances up to 1e-11 for the beam solution and 1e-9 absolute for reaction roundoff.

The full-model check compared both commits using separate input snapshots. All 2,229,238 evaluated numeric components were exactly equal, including force and moment residuals. The four thermal combinations were compared as definitions only. A controlled GUI probe covered both renderers, property details, results, edited loads, assignment persistence and stale data, and generated a calculation PDF in a temporary directory. Manual drive-through and live GitHub verification remain pending. Phase 2 remains unstarted.

See ../documentation/MODEL_DATABASE.md, PHASE_1_DATABASE_AUDIT.md, PHASE_1_TEST_RESULTS.txt, PHASE_1_ANALYSIS_COMPARISON.md and PHASE_1_GUI_VERIFICATION.md for details.
