# Bounded behavioral review

| Module | Behavior and evidence | Findings and limits |
| --- | --- | --- |
| bridge_core and solver_diagnostics | Case and combination assembly, sparse solve, residual scales and restraints. Exact Phase 4 comparison and independently solved benchmarks. | Stable baseline and previously fixed mutable inputs. Physical properties remain provisional. |
| model_database and model_editor | Input fingerprints, numeric parsing, assignment staging and replacement. Existing invalid schema, backwards compatibility and reference tests. | No behavioral discrepancy in those paths. |
| project_workspace and project_editor_dialog | Draft validation, Save As, rollback, manual dialog and saved analysis configuration. Existing rollback test plus bounded replay and dialog check. | Direct editor backend used to change the temporary section. Human form and warning-prompt walkthrough remains. |
| load_configuration and load_audit | Numeric limits, references, execution flags, resultants and companions. Existing validator tests and isolated 30-scenario audit. Alias and second-destination failures exercised. | Guarded input intact. Report CSV set is published sequentially. |
| bridge_results | Point station forces, envelope extrema, signed CSV verification, destination write failures. | Previously verified station/force parity. Sampled stations are not an analytic continuous envelope. |
| bridge_app | Scenario selection, recovery caches, saved dirty state, export and Qt window lifecycle. Same-name regression and process-isolated replay. | P45-006 fixed. Automated workflow uses direct calls for picker and configuration fields. |
| bridge_render and gl_viewer | Glyph geometry tests, projection and viewport event handling, native renderer swaps and controlled Matplotlib picking. | OpenGL compatibility export routes to GLBridgeView. Mouse picking is future Phase 8 scope. |
| bridge_reports and forth_bridge_calculation_report | Report identity, member force extraction, protected CSV output, checked PDF reports, relative archive packaging. | P45-007 fixed and checked on default dense pages. A failed sequential export may leave earlier valid files. |
| render_bridge and legacy entry points | Static render and compatibility boundary review. cube_solver_rev3 and gl_viewer re-export current implementation. | Standalone and legacy utilities receive only their focused existing checks. |
| Launchers | Windows batch under disposable preprovisioned venv and clean Unicode archive extraction. | Download provisioning was not attempted and POSIX remains unverified on Windows. |

This is a bounded software audit of the listed behaviors rather than branch coverage of every function.
