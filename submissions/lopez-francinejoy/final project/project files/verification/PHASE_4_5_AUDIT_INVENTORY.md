# Audit inventory

Python syntax inventory. A passing parse alone does not establish that a module received a full behavioral audit.

- Check_PyVista_Scene.py (7 top-level functions or classes)
- bridge_app.py (41 top-level functions or classes)
- bridge_core.py (71 top-level functions or classes)
- bridge_render.py (9 top-level functions or classes)
- bridge_reports.py (18 top-level functions or classes)
- bridge_results.py (3 top-level functions or classes)
- cube_solver_rev3.py (0 top-level functions or classes)
- cube_structure_rev4.py (0 top-level functions or classes)
- forth_bridge_calculation_report.py (13 top-level functions or classes)
- gl_viewer.py (0 top-level functions or classes)
- load_audit.py (4 top-level functions or classes)
- load_configuration.py (4 top-level functions or classes)
- model_database.py (12 top-level functions or classes)
- model_editor.py (7 top-level functions or classes)
- project_editor_dialog.py (3 top-level functions or classes)
- project_workspace.py (6 top-level functions or classes)
- render_bridge.py (1 top-level functions or classes)
- solver_benchmarks.py (8 top-level functions or classes)
- solver_diagnostics.py (6 top-level functions or classes)
- test_bridge.py (13 top-level functions or classes)
- test_phase4_5_stabilization.py (2 top-level functions or classes)
- test_phase4_configuration.py (2 top-level functions or classes)
- test_phase4_load_audit.py (1 top-level functions or classes)
- test_phase_0_5_regressions.py (1 top-level functions or classes)
- test_phase_1_database.py (2 top-level functions or classes)
- test_phase_2_5_torsion.py (1 top-level functions or classes)
- test_phase_2_solver.py (1 top-level functions or classes)
- test_phase_3_editor.py (1 top-level functions or classes)
- verification/audit_phase_4.py (1 top-level functions or classes)
- verification/check_phase_3_gui.py (2 top-level functions or classes)
- verification/compare_phase_0_5.py (2 top-level functions or classes)
- verification/compare_phase_1.py (3 top-level functions or classes)
- verification/compare_phase_2.py (3 top-level functions or classes)
- verification/compare_phase_2_5.py (3 top-level functions or classes)
- verification/compare_phase_3.py (3 top-level functions or classes)
- verification/compare_phase_4.py (3 top-level functions or classes)
- verification/compare_phase_4_5.py (3 top-level functions or classes)
- verification/compare_torsion_phase_2.py (2 top-level functions or classes)
- verification/phase4_gui_smoke.py (1 top-level functions or classes)
- verification/phase4_report_smoke.py (0 top-level functions or classes)
- verification/render_phase_2_benchmarks.py (1 top-level functions or classes)

## Workflows exercised

1. Default bridge solve and equilibrium.
2. All declared combination definitions.
3. Applied load generation and resultant export.
4. Manual case and signed custom combination.
5. Load editing and stale-result handling.
6. Project save, reopen, isolation and rollback through the existing suite.
7. Qt application construction and Matplotlib Model canvas.
8. OpenGL context, framebuffer and load geometry.
9. Calculation PDF with application, resultant and combination companions.
10. Extreme scalar and factor validation.
