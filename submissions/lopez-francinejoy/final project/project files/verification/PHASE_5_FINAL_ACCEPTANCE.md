# Phase 5 final acceptance

**COMPLETE ? BOUNDED AUTOMATED SOFTWARE VERIFICATION**

The final authorization accepts the existing detached-process Open Project workflow. Its acceptance criteria are correct switching, isolation, result provenance, reanalysis and clean shutdown. The previous single-process gate is superseded because the controlled Windows Qt A to B to A workflow demonstrated those behaviors. In-process switching is an optional architectural enhancement. The earlier partial records are retained as historical evidence.

| Area | Final classification | Evidence |
| --- | --- | --- |
| Solver and model | Preserved and regression-verified | Phase 4.5 solver, model inputs and dependency pins unchanged. All 2,666,982 legacy values matched. Effective and catalog torsion values remain distinct. |
| Force and displacement recovery | Implemented and verified | Six local components and exact point-load sides, load-corrected member deflection, six nodal DOFs, support actions, and sampled deflection extrema. |
| Envelopes and exports | Implemented and verified | 216,864 exact governing comparisons across six scopes. Full-model station exports contained 769,644 and 792,630 rows. Compatible simultaneous states and project revisions were retained. |
| Worker and UI lifecycle | Controlled native Qt verified | Progress, duplicate prevention, cache reuse, cancellation, obsolete result discard and stale-export rejection. |
| Project handoff and reports | Controlled native Qt verified | Open Project action switched A to B to A through detached processes. A reproduced exactly, B remained distinct, both PDF variants and CSVs matched project provenance and all three processes exited. The chooser path was supplied by the harness. |
| Automated suite | Preserved evidence | 202 tests and 548 benchmarks passed. All 35 default scenarios and all 30 separate combinations passed equilibrium. Existing numerical and GUI runs were reviewed rather than repeated for the documentation-only release. |
| Human GUI and native chooser | Manual verification pending | Use PHASE_5_TARGETED_MANUAL.md. |
| Physical engineering and regulatory validation | Pending | Provisional torsion and academic combination classifications retained. Sampled deflection extrema have finite station resolution. No structural adequacy determination. |
| Phase 6 | Ready for separate authorization | Phase 6 has not begun. |
