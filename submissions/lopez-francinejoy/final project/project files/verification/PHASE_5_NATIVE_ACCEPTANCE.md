# Phase 5 native acceptance gate

Resumed at 6f942a586c9b472a2b9b45b15c7d292c4fc89432. Starting partial archive SHA-256 f066e8c19f2f84bfca2a97cea331de279c987d4fdafe42e97e8450ad341c3bde matched. No application or solver functions were changed.

| Gate | Classification | Evidence |
| --- | --- | --- |
| Supported Windows project-open workflow | Controlled native Qt verified | An instrumented runner used the real Open Database Folder QAction, real candidate preflight and real detached Qt launch. The chooser supplied a controlled path and the verification runner substituted its own child entry point with the same target. A, B and restored A had PIDs 53780, 49364 and 48692. |
| Same-process project switch | Unresolved by design | SolverApp._start_database starts a detached application and closes the old window. bridge_core initializes module-level model state from FORTH_BRIDGE_MODEL_DATA. A same-process A/B/A session requires a project lifecycle redesign outside this bounded verification. |
| Member and scenario inspection | Controlled native Qt verified | Selected C4 and same-named combinations 101 and 102, inspected M1 section and material, six-component tables and stations, orthogonal transverse axes, four diagram panels, and recovered chord-relative endpoint compatibility. The differently factored combinations had distinct displayed metadata and signed displacement responses. |
| Exports and reports | Controlled native Qt verified | Actual results export button wrote the station, nodal/support and member-end companions. Envelope CSV carried the same analysis hash. Selected calculation PDF and envelope PDF were 7 and 8 pages respectively per project, and their text contained current project, model and analysis revision, units and scenario ID or scope. The +3 executed factor was independently found in both PDF variants for A and B. B report pages 7 and 8 were rendered at 1.3x and visually inspected. |
| Worker lifecycle | Controlled native Qt verified within the process-isolated workflow | Each window emitted progress, rejected duplicate start, completed a selected scope, reused cache and closed. The B window rejected stale CSV, then reanalysis changed revision. Prior obsolete completion and cancellation evidence is preserved. After the run none of the recorded process IDs remained. |
| Regression | Preserved and regression-verified | Reviewed checkpoint evidence: 202 tests, 548 benchmarks, 35 default and 30 isolated equilibria, 2,666,982 exact values and all seven prior fixes. No computational change triggered a repeat. Git comparison against Phase 4.5 confirms model data, requirements and solver unchanged. |
| Native chooser, human and engineering checks | Manual verification required | Dialog path selection was injected. Human interaction, physical validation and regulatory validation remain open. |
| Acceptance | Partial | Supported process handoff is verified. The explicit no-restart acceptance gate remains unmet. No new computational defect was confirmed. Phase 6 is pending. |

## Superseding acceptance

The historical same-process finding above remains accurate. The final authorization accepts the verified detached handoff. See PHASE_5_FINAL_ACCEPTANCE.md for the current classification.
