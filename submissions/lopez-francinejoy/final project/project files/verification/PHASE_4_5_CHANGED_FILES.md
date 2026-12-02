# Changed source files

- bridge_core.py. FrameModel._case_load_signature, _load_vectors, load_vector_cached_combo. Previously reused case identity and factor-only keys. Now tracks mutable application values and replaces superseded combination entries. Verified by a targeted mutation and the full numerical regression.
- load_configuration.py and project_workspace.py. finite and validated_load_settings. Oversized integers now follow normal validation instead of raising OverflowError. Verified by targeted scalar and factor checks.
- test_phase4_5_stabilization.py and verification/compare_phase_4_5.py add focused regressions and the Phase 4 comparison entry point. Audit instructions, progress and verification records document the checkpoint.

Continuation: bridge_app.py guards three CSV destinations and reports validation errors. project_workspace.py validates manual target references during open. test_phase4_5_stabilization.py adds the export preservation regression. Three verification scripts check clean extraction and fresh processes, renderer switching, and release CSV values.

Closeout attempt: project_workspace.check_export_destination defines shared project-input protection. bridge_app, bridge_results, bridge_reports, load_audit and forth_bridge_calculation_report use it at existing report/CSV entry points. bridge_reports.project_files and make_zip preserve model_data paths. Two new tests cover PDF/alias protection and nested archive paths. Launcher, picking and resource probes record execution evidence.

Bounded closeout: bridge_app scenario keys and force cache no longer depend on display labels. Calculation-report tables fit text and separate following blocks. Added same-name regression and three disposable verification probes. Phase 8 planning records explicitly track OpenGL picking parity.
