# Phase 3 change inventory

| File | Changes and verification |
|---|---|
| project_workspace.py | Adds model draft, metadata/settings, record validation, dependencies, assignments, optimistic revision checks, recoverable Save and exclusive Save As. Tested with temporary projects and injected save failure. |
| project_editor_dialog.py | Adds Model Data table/filter/selection controls, preview, edit and bulk confirmations, validation and unsaved handling. Controlled Qt runner exercises all five table types and draft lifecycle. |
| model_database.py | Loads incomplete drafts without losing original structural validation; includes metadata in input fingerprint and rejects unsupported roll, preserving release rejection. Dedicated tests and default comparison. |
| bridge_core.py | Adds profile/persisted load selection, journal freshness guard, optional coordinate lookup for local axes, and separate sorted full-vector node indexing. Independent asymmetric and analytical tests. |
| solver_diagnostics.py | Uses actual node IDs for full-array equilibrium and reported governing nodes. Sparse-ID cantilever and full bridge parity. |
| bridge_app.py | Adds editor and project lifecycle actions, isolated preflight/reopen, saves and restores load controls, confirms unsaved changes, clears stale results and protects export. Both renderers reused unchanged. Controlled Windows runner. |
| bridge_reports.py and forth_bridge_calculation_report.py | Use active project and load settings, and isolate analytical beam fixtures from edited project properties; preserve solver assumptions and torsion disclosure. Temporary edited-project export compared against fresh solver output. |
| test_phase_3_editor.py and verification helpers | Coordinates, CRUD, invalid input, journal recovery, persistence, analytic small model, process isolation and controlled PyQt checks. |
| Governance and documentation | Saves Phase 3 authorization, the editor/format guide, C1-C9 later-phase observations and verification evidence. |

Engineering input CSVs, historical exports, dependency pins, original tests and renderer source were preserved.
