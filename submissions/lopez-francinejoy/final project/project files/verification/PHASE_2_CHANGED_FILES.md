# Phase 2 change inventory

| File and functions | Defect, change and evidence |
|---|---|
| bridge_core.py local_axes, FrameModel._validate_references | Reject nonfinite orientation and impossible duplicate diaphragm slave definitions. Transformation and release tests. |
| bridge_core.py FrameModel._constraint_matrix, _constraint_actions, _compute_reactions | Order constraint rows by active equation; recover diaphragm actions separately from physical support actions. Unsorted slave regression and joint equilibrium tests. |
| bridge_core.py FrameModel._reduced_system_cached, _instability_node_ids, _full_system, equilibrium, solve_case, solve_combination | Structural and numerical diagnostics, factor reuse, full equilibrium and timing. Maps SuperLU column permutation back to candidate nodes. Clears failed smoke factorization from cache. Old reaction/displacement interfaces retained. |
| bridge_core.py load_vector_cached_combo | Key by ID and factors; protect cached loads from caller mutation. Signed mixed-load regression. |
| solver_diagnostics.py | Component/restraint-rank checks, sparse scaled condition estimate, backward error, global and joint residual data. Stability, equilibrium and full-model checks. |
| bridge_results.py station_forces_for_member | Include point loads and lever arms on each cut. Reproduced shear jump and zero end moment. |
| model_database.py load_database | Reject explicitly unsupported member releases. Validation test uses a temporary project. |
| bridge_app.py SolverApp.run_analysis | Surface solver summaries and warnings. Clear model results after failure. Controlled GUI test includes invalid model flow. |
| bridge_reports.py generate | Publish diagnostic summaries and retain all factors while solving the standard 26 combinations. Temporary output smoke check. |
| forth_bridge_calculation_report.py _build_document | Add global moment and joint equilibrium checks and provisional torsion statement. Temporary PDF test. |
| solver_benchmarks.py, test_phase_2_solver.py | Synthetic analytical/numerical reference suite and targeted verification tests. Original tests preserved. |
| verification/compare_phase_2.py, compare_torsion_phase_2.py, render_phase_2_benchmarks.py and PHASE_2_* | Reproducible comparisons, logs, benchmark CSV and rendered PDF. |
| documentation/phase_instructions/PHASE_2.md and governance/guide files | Exact authorization, implementation status, reproduction commands and academic scope. |

No engineering database, historical exports, previous tests, requirements, or renderer implementation was changed.

The new validation PDF is explicitly marked binary in .gitattributes to preserve its bytes on Windows.
