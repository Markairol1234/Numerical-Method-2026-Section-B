# Phase 1 changed files

- bridge_core.py: validate_model, member_properties, element_stiffness_global, build_dof_map documentation, support action recovery, and workflow freshness checks. New database load and individual lookup helpers expose validated data.
- model_database.py: schemas, CSV validation, model snapshot, file fingerprint, and legacy compatibility.
- model_editor.py: node-coordinate write transform, validation fixes, and safe assignment persistence.
- bridge_app.py: database menu and selected-member assignment, project selection, stale checks, renderer property lookups, member and support details, and optional support moment columns.
- bridge_reports.py: member-specific property exports, real support and material data, optional support moment export, and benchmark assignment isolation.
- forth_bridge_calculation_report.py: active database assumptions, assignment counts and section/material/support values.
- model_data/members.csv and supports.csv: populated IDs and six-DOF flags. Added model_data/sections.csv and materials.csv. Preserved nodes.csv and visual_context.csv.
- test_phase_1_database.py: eight focused test cases. Original tests unchanged.
- MASTER_AGENDA.md, TASK_TRACKER.md, VERIFICATION.md, CHANGELOG.md and FORTH_BRIDGE_USER_GUIDE.md: Phase 1 status, use and evidence. Permanent restrictions in AGENTS.md remain in force.
- documentation/MODEL_DATABASE.md and documentation/phase_instructions/PHASE_1.md: schemas and full authorization.
- verification/compare_phase_1.py and all PHASE_1_* verification records: audit, implementation, tests, solver comparison, GUI verification and checksums. Historical records remain intact.
