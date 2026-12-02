# Verification

Run from C:\Projects\Forth_Bridge_Project in the existing isolated environment.

```powershell
.\.venv\Scripts\python.exe -B -m pip check
.\.venv\Scripts\python.exe -B -m unittest discover -s . -p "test*.py" -v
.\.venv\Scripts\python.exe -B verification\compare_phase_0_5.py
```

Compare protected and current code with identical inputs and package versions. Check declared case data, full nodal loads, member loads, nodal displacements, member end forces, support reactions and combination factors and responses. Phase 0.5 expects exact equality on this host because the default inputs and solver operations were preserved. Report counts and discrepancies. Treat these checks as software regression evidence for the teaching model.

Keep historical records in verification/. The Phase 0.5 implementation record is PHASE_0_5_WINDOWS_REPORT.md. The closeout records cover the expanded suite, exhaustive numerical comparison, archive and preserved files. Record automated GUI and manual results separately.


Repository integration results are recorded in verification/REPOSITORY_INTEGRATION_REPORT.md.


Phase 1 numerical parity uses `verification/compare_phase_1.py` against Git commit be6ccce. See the PHASE_1_* files for the database audit, test log, GUI evidence and checksums.


Phase 2 runs unittest discovery, solver_benchmarks.py and verification/compare_phase_2.py. The default bridge regression is separate from the isolated comparison in verification/compare_torsion_phase_2.py. The benchmark CSV and validation PDF describe idealized academic test structures. See verification/PHASE_2_IMPLEMENTATION_REPORT.md.


Phase 2.5 default parity runs verification/compare_phase_2_5.py against de9ff148. The current independent benchmark CSV and PDF are separately versioned. See verification/PHASE_2_5_IMPLEMENTATION_REPORT.md. Physical torsional validation and manual GUI verification are distinct from software closeout.


Phase 3 commands are unittest discovery, solver_benchmarks.py, verification/compare_phase_3.py and verification/check_phase_3_gui.py. The comparison includes all prior numerical categories and the C4 station arrays. The Windows probe uses only temporary edited copies and retains manual checks separately.

Phase 4 load and combination audit evidence is in verification/PHASE_4_LOAD_RESULTANTS.csv and verification/PHASE_4_COMBINATION_AUDIT.csv.

Phase 4 continuation evidence includes PHASE_4_CONTINUATION_TEST_RESULTS.txt, PHASE_4_BENCHMARK_RESULTS.csv, PHASE_4_FINAL_ANALYSIS_COMPARISON.txt and native Windows GUI and report smoke records under verification.

Phase 4.5 partial evidence is indexed in verification/PHASE_4_5_IMPLEMENTATION_REPORT.md.

Phase 4.5 continuation evidence is indexed in verification/PHASE_4_5_IMPLEMENTATION_REPORT.md.

Latest Phase 4.5 evidence and outstanding items are indexed in verification/PHASE_4_5_CLOSEOUT_MATRIX.md.

Phase 4.5 bounded Windows automated checks passed. See verification/PHASE_4_5_CLOSEOUT_MATRIX.md for scope. Phase 5 awaits separate authorization.

Phase 5 targeted acceptance evidence and remaining limitations are indexed in verification/PHASE_5_TARGETED_CLOSEOUT.md. Phase 6 is pending separate authorization after acceptance.

Phase 5 native process-isolated handoff passed. The explicit same-process gate remains open. See verification/PHASE_5_NATIVE_ACCEPTANCE.md.

Phase 5 is complete for bounded automated software verification. The final authorization accepts the verified detached-process Open Project lifecycle. Same-process switching is optional. Human GUI and native chooser checks and physical and regulatory validation remain pending. See verification/PHASE_5_FINAL_ACCEPTANCE.md. Phase 6 requires separate authorization.

Phase 6 continuation adds native assessment persistence and provenance evidence.

Phase 6 complete for bounded automated academic software infrastructure verification. Numerical steel resistance and utilization methods remain blocked by unverified engineering references and inputs. Human GUI verification remains pending. Phase 7 requires separate authorization. See verification/PHASE_6_FINAL_ACCEPTANCE.md.

Phase 7 controlled Qt foundation and spreadsheet verification is documented in verification/PHASE_7_IMPLEMENTATION_REPORT.md.

Phase 7 continuation is partial. Seven Quick Access commands, workspace layout persistence and reset, spreadsheet clipboard fixes, and Windows Qt checks at four scale factors are recorded in verification/PHASE_7_CONTINUATION_REPORT.md. The report tracks the remaining migration, drawing, spreadsheet, selection, and native workflow requirements.

Phase 7 targeted checkpoint remains partial. Dedicated computed results, coordinate draft creation, live selection and compact workspace were added. See verification/PHASE_7_FINAL_ACCEPTANCE.md for scoped verification and the remaining legacy behavioral audit and spreadsheet operations.

Phase 7 enhancement uses native Qt captures at four scales, shared action identity checks and atomic load transaction regression tests.

Phase 7 bounded consolidation removes the duplicate banner, shares Run Analysis and Fullscreen actions, and verifies native manual-load save/reopen/reanalysis. See verification/PHASE_7_FINAL_ACCEPTANCE.md for the remaining legacy behavioral and focus verification gates.

Phase 7 corrective checkpoint verifies structural sheet routing and typed numeric sorting and adds resizable Validation and Results. Remaining per-command and spreadsheet-operation checks are tracked in verification/PHASE_7_FINAL_ACCEPTANCE.md.

Phase 7 Section 27 is preserved in documentation/phase_instructions/PHASE_7_SECTION_27.md. The ribbon is the primary navigation, with shared commands available from Quick Access when collapsed. See verification/PHASE_7_FINAL_ACCEPTANCE.md for evidence and remaining Phase 7 gates.

Phase 7 targeted closeout verified spreadsheet operations and corrected editor shortcut interception. All 221 tests passed. Remaining legacy command variants and broader focus evidence are tracked in verification/PHASE_7_FINAL_ACCEPTANCE.md. Phase 7 remains partial.

Phase 7 passed bounded automated software acceptance after the Section 28 dock and keyboard fixes. All 222 tests passed. See verification/PHASE_7_FINAL_ACCEPTANCE.md for native results, user-output hash discrepancy and human verification checklist. Phase 8 requires separate authorization.

Section 29 resumed from 0021660. File dropdown, compact report action, full-width ribbon, dock migration and fixed viewport text passed targeted checks. All 223 tests passed. Supplementary acceptance remains partial pending constrained viewport usability and broader visual checks. See verification/PHASE_7_FINAL_ACCEPTANCE.md.

Section 29 targeted closeout passed bounded software acceptance after File alignment, dock spacing and compact viewport verification. All 223 tests passed. See verification/PHASE_7_FINAL_ACCEPTANCE.md. Phase 8 requires separate authorization.

Section 30 evidence includes before/after Home and full-window screenshots, constrained and spreadsheet captures, four-scale Windows Qt replay and full unit-test discovery. See verification/PHASE_7_FINAL_ACCEPTANCE.md for the evidence and applicability of retained numerical comparisons.

Phase 8 evidence is recorded in verification/PHASE_8_FINAL_ACCEPTANCE.md, with full discovery, controlled native DPI replay, results checks, detached project isolation and archive verification kept separately.

Phase 8 Sections 58–67 closeout includes controlled Windows DPR 1.0, 1.25, 1.5 and 2.0 replays, independent fixed-DOF support reactions, matched native renderer timing, real entry-point default and fallback checks, and complete test discovery. The accepted numerical comparisons carry forward because the analytical implementation and inputs match the baseline.

Phase 8.5 integration evidence covers a disposable model edit through analysis and export, report output protection and failed-result clearing. Phase 8 display-scale evidence carries forward because picking, projection and viewport layout were unchanged.

Phase 9 passed bounded software acceptance. Member detail and material take-off share authoritative data with their exports. All 235 tests passed; see verification/PHASE_9_FINAL_ACCEPTANCE.md for native, numerical and packaging evidence. Phase 10 awaits separate authorization.

The revised Phase 9 closeout adds direct member activation in both Model renderers and a scrollable Member Detail Report with structured engineering fields, signed result callouts and expandable assessment. See verification/PHASE_9_TARGETED_CLOSEOUT.md for evidence and the Phase 10 interfaces.

The Phase 9 final correction restores continuous wheel scrolling in the member overview and presents sampled Dy/Dz envelopes over shared recovery stations. Force records and Material Take-Off retain their previous calculations. See verification/PHASE_9_FINAL_CORRECTION.md for controlled evidence and limitations.

GEO-001 is open for instructor clarification. Both renderers reproduce the original terminal connectivity asymmetry on the accepted model. See verification/PHASE_9_GEO001_GEOMETRY_AUDIT.md for the evidence and downstream scope.

## Phase 10 report and drawing closeout

See verification/PHASE_10_FINAL_ACCEPTANCE.md for the controlled Windows publication replay, sampled translation and force checks, vector inventory, revision and output protection, visual checks, and full test result. The original solver, result recovery, model data, and dependency pins retain the previous 23,305,785 comparisons across 35 scenarios.

## Phase 10.5 corrective audit

Phase 10.5 replays publication through the Windows entry point and checks actual project and analysis provenance, SVG groups, vector PDF sheets, and stale or cancelled exports. The unchanged analytical snapshot retains earlier exact comparisons. See verification/PHASE_10_5_FINAL_ACCEPTANCE.md for links to current results.

## DWG-005 representative member labels

DWG-005 adds a four-test regression set, a Windows preview and export replay, and visually inspected before/after and PDF proofs. The previous numerical evidence still applies to the unchanged analytical inputs and code.

## Phase 11 academic deliverables

Phase 11 verified academic output dimensions, PDF rendering and readability, model and numerical references, link integrity and existing-environment startup and GUI benchmark summaries. The 256 accepted application tests remain historical evidence. The full suite was not repeated for the documentation-only phase.

## Phase 12 final submission

Phase 12 reran the test suite, the three GUI benchmark summaries, the 548 expanded benchmark checks and equilibrium in the clean extracted Windows candidate. Phase 7 exact-value comparisons remain historical evidence for the unchanged numerical implementation.

## Phase 12.5 Group 1

Thirty-one focused tests and a controlled native Windows Qt replay verified academic identity, Help routing and reference calculation report publication. The recovered analysis revision stayed current. The refreshed companion CSVs matched the accepted samples byte-for-byte. See [Group 1 verification](verification/PHASE_12_5_GROUP_1.md) for PDF evidence and retained numerical verification.

## Phase 12.5 Group 2

The [Group 2 evidence](verification/PHASE_12_5_GROUP_2.md) records focused UI and publication regressions, the read-only solver inspection and matrix checks, 548 byte-matched independent benchmark comparisons, and controlled Windows stale-state and disposable project replay. Full release regression remains assigned to the final verification group.

## Phase 12.5 Group 3 closeout

Group 3 acceptance includes focused regressions, actual Windows numerical inspection and governor selection, changed destination-protection replay, benchmark checksum comparison, four Qt scaling levels for the benchmark table and a measured refresh comparison. [Verification](verification/PHASE_12_5_GROUP_3.md)

## Phase 12.5 Group 4A

Group 4A passed 272 cumulative tests, 548 independent checks and all 35 default reference scenarios. Read current and historical evidence separately. The spread of Qt scaling, native checks and print-review responsibility is recorded. [Verification record](verification/PHASE_12_5_GROUP_4A.md)

## Phase 12.5 Group 4B

Current evidence covers the application close path, supported tables, 35 reference equilibrium results and 548 expanded independent checks. The final release receipt covers the shipped bytes and extracted run.

[Final acceptance](./verification/PHASE_12_5_FINAL_ACCEPTANCE.md)

## Phase 12.5 Group 4B.1

The supplementary record distinguishes controlled Windows Qt events, external document handoff, prior numerical coverage and remaining physical-device checks. [Supplementary record](verification/PHASE_12_5_GROUP_4B_1.md)

## Reference-library integration

The 2026-11-30 reference-library check records source archive/workbook hashes,
the read-only scope, 12 focused and database tests, unchanged model CSVs, and
the unresolved offscreen paint warnings. See
`verification/REFERENCE_LIBRARY_INTEGRATION.md`.

## STRUX rebrand

The completion record covers identity, native Qt captures, project-file
persistence, independent benchmarks, reference equivalence, and remaining
platform checks. [STRUX rebrand completion](verification/STRUX_REBRAND_COMPLETION.md)

The workspace and A1 update records native layout, synchronized camera
and selection, contrast checks, model provenance and poster dimensions.
[STRUX workspace and A1 verification](verification/STRUX_WORKSPACE_AND_A1_COMPLETION.md)

The subsequent audit covers rendering settings, project save handling
and Qt cleanup. [STRUX bug audit](verification/STRUX_BUG_AUDIT_COMPLETION.md)
