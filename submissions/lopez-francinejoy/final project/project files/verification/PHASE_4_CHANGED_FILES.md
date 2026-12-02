# Changed source files

| File | Main changes | Impact and verification |
| --- | --- | --- |
| bridge_core.py | C9 input, configured_loads, run_rev3_workflow | Compiles fresh manual cases and selected scenarios. Default inputs and response unchanged. Compared all default cases and combinations and tested isolated cantilever. |
| load_configuration.py | Validation and duplicate JSON field detection | Rejects invalid references, overlap of ID ranges, duplicate assignments and invalid factors before analysis or save. |
| project_workspace.py | JSON read, setter and draft validation | Saves and isolates user cases, factors and selection using the existing recoverable save workflow. Save As, reopen, edit and delete tested. |
| bridge_app.py | Load editing, entries, rendering, inspection, stale state and export | Positive/negative factored directions and unrounded point position preserved across viewers. Native Qt and OpenGL smoke plus signed view regression. |
| project_editor_dialog.py | Shared manual configuration editor | Allows analysis configuration of model-only drafts. Its validation is the same as the analysis window. |
| load_audit.py | Application records, resultant checks and companion CSVs | Compares directly calculated external resultants with the complete assembled nodal equivalent vectors. |
| bridge_reports.py | Uses configured workflow and exports actual execution | Removes the assumption that combination 2 always runs. Preserves historical outputs by testing in a temporary directory. |
| forth_bridge_calculation_report.py | Active-draft report and resultants/combination appendix | Fresh solve and companion outputs verified with a signed user combination. |
| test_phase4_load_audit.py and test_phase4_configuration.py | Phase 4 regressions | Default resultants, temperature, independent wind/seismic shares, cantilever, signed application, selection, cache, validation and persistence. |

Risk areas are invalid configuration, project drift, inferred stale state, and wrong signed graphic direction. The full-bridge comparison detects generator or solver regressions in the academic default.
