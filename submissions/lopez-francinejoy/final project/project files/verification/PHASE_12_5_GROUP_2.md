# Phase 12.5 Group 2 verification and handoff

Recorded 2026-11-28 Philippine time. Starting branch phase-12-5-final-enhancement-and-academic-closeout at e60a90ee554b29e94d4dd7f3de39e5c4a6283a10. The accepted [Group 1 record](PHASE_12_5_GROUP_1.md), [capability matrix](PHASE_12_5_ENHANCEMENT_MATRIX.md) and [Group 2 brief](../documentation/phase_instructions/PHASE_12_5_GROUP_2.md) govern this work.

| Checkpoint | Accepted work and verification | Checkpoint commit |
|---|---|---|
| 12.5C | Ctrl+N, Ctrl+O and Ctrl+F use existing guarded actions. Find Entity now reveals and focuses Model Explorer. The existing ID, group, material and section filter gained exact/unique keyboard activation and arrow/Enter navigation for multiple matches. Both search entry points use the existing stable entity path, which updates Properties, Explorer, open spreadsheets where applicable, and the renderer. Ordinary selection preserves the camera. Properties exposes explicit OpenGL camera focus and displays the solver's local unit axes. | 99b18bd, consolidated here |
| 12.5D | Numerical Method Information displays provenance, actual DOFs, sparse matrix snapshots, diagnostics and timings. Explains Euler–Bernoulli frame assembly, sparse SuperLU, restrained and diaphragm-dependent DOFs, equivalent loads, recovery and separate classes of evidence. | d7f885a, consolidated here |
| 12.5E | Independent Benchmarks presents existing fixture schematics, exact comparison outcomes, orthogonal cases and both tolerances. Existing benchmark execution runs in an isolated process. Fresh output enables small-model matrix walkthroughs and export. Historical evidence, a running replay, a finished run and a failure are distinguished. | 92a1b11, consolidated here |
| 12.5F | Analysis Summary presents scoped existing results and signed minima, maxima and absolute governors. Model Diagnostics uses saved-project validation, current solve warnings, actual failure context and joint-residual navigation. Edited and failed states withhold numeric data. | Closeout commit containing this record |

## Command locations and boundaries

Open **Commands → Analysis information** for Numerical Method Information, Independent Benchmarks, Analysis Summary or Model Diagnostics. Right-click the Validation benchmark table to open the same Independent Benchmarks action. In the existing Model Explorer, Ctrl+F opens the filter, Enter activates an exact or unique match, and the tree supports arrow/Enter selection when several records match. A selected member's Properties view shows local x, y and z direction vectors in global X/Y/Z. The Properties context menu retains copy and Member Detail Report and offers explicit OpenGL camera focus for a selected node or member.

Home still fits the model through the existing view command, Escape closes supported dialogs, and Ctrl+S / Ctrl+Shift+S remain the established PNG shortcuts. Project save actions stay accessible through the existing File and Quick Access actions. Ribbon dimensions, dock locations and renderer selection were retained. Cross-renderer isolation, individual benchmark response plots beyond the textual schematics, cross-scenario governor navigation and new drawing / report access paths remain candidates for the appropriate later checkpoints. The response tables and small-model walkthrough already expose verified reactions, displacements and member actions. The new views use the existing calculator and project validators.

## Method and reference model

The reference run contained 861 nodes, 2,008 members, 16 supports, 14 sections, nine basic cases, 30 defined combinations and 26 executed combinations. The solver's equation map gave 5,166 total DOFs, 48 restrained, 5,118 support-unrestrained and 5,118 independent solve DOFs. Dependent diaphragm DOFs were zero for this project.

| Cached stiffness | Shape | Stored entries | Numerically nonzero | Density |
|---|---:|---:|---:|---:|
| Full CSR | 5,166 × 5,166 | 93,318 | 93,318 | 0.3497% |
| Active CSR | 5,118 × 5,118 | 92,606 | 92,606 | 0.3535% |
| Reduced CSR | 5,118 × 5,118 | 92,606 | 92,606 | 0.3535% |

The solution uses a sparse SuperLU factorization of a CSC view of the reduced system. C1 backward error was 8.62935e−18 (dimensionless, limit 1e−10); force residual L2 was 1.88234e−9 kN (advisory 0.000885990 kN) and moment residual L2 was 1.08548e−6 kN·m (advisory 0.625051 kN·m), about model origin. Global residual vectors, separate joint maxima and the governing joint IDs are available. The one-norm scaled stiffness condition is an estimate and can vary across executions. The existing instrumentation measures restraint screening, active assembly, full assembly used by recovery, sparse factorization, scaled conditioning and accumulated equilibrium checks. Separate triangular-solve, member recovery, envelope, visualization and export times are unavailable in that view. See the [method replay](phase12_5/Group2-Method-Windows.txt) for one actual timing breakdown.

The summary opens without assembly, solve, recovery or full envelope generation. It reads basic-case nodal translations and rotations and combines saved support actions using existing scenario factors. Cached station profiles supply the six signed member-force governors, including I-end station and one-sided discontinuity markers, and sampled local total translations for a selected member. For an unrecovered scenario, the view explains how to open Results. Nodal combination extrema remain available through the existing Results workflow. The summary identifies the current analytical run and selected executed scope separately from the active workspace selection.

## Independent benchmark results

The actual replay passed 216/216 cantilever, 120/120 simply supported beam and 68/68 portal checks. The optional walkthrough reuses the exact two-element Y tip-force cantilever, two-element Y midspan simple beam, and three-element lateral portal. It captures node and DOF numbering, restraints, actual F, representative local K, cached full and reduced stiffness, computed u, reactions and member ends from the production solve. It refuses complete matrix capture above 24 DOFs or with dependent diaphragm DOFs. The current fixtures have full systems of 18, 18 and 24 DOFs. The independent comparison remains the existing textbook or energy-integration calculation.

| Fixture and representative response | Expected (m) | Computed (m) | Absolute error (m) | Relative error |
|---|---:|---:|---:|---:|
| Cantilever Y tip translation | 0.008888888888888889 | 0.008888888888888889 | 0 | 0 |
| Simply supported Y midspan translation | −0.0005555555555555556 | −0.0005555555555555557 | 1.0842021724855044e−19 | 1.951563910473908e−16 |
| Portal lateral, N3 DX | 0.0015415771816442232 | 0.0015415771816442345 | 1.1275702593849246e−17 | 7.314393809217356e−15 |

Each representative comparison uses 1e−11 m absolute tolerance plus 1e−9 × the absolute expected value. The table and CSV retain the actual row units, tolerances and near-zero rule. A separate replay of all 548 response checks passed with a byte-identical CSV against Phase 12 (SHA-256 e34359e6f131f80e9b1b6bfb4727914f98c71b0509dcf07ed0d1d64984ccd8c8). The capture hook only observes the existing recovered response and cached matrices. Export creates a new CSV and refuses existing files and protected project filenames. The active reference project fingerprint and current analysis revision were preserved by the isolated run.

## Evidence and preservation

- 38 focused tests passed in 64.498 s, including seven new Group 2 tests. The seven new tests also passed in 5.148 s after the selected-member axes change. Group 1's 31 focused checks are a historical run count. [Focused suite](phase12_5/Group2-Focused-Tests.txt) · [New tests](phase12_5/Group2-New-Tests.txt)
- Controlled Windows Qt at 125% verified search, selection preservation across OpenGL and Matplotlib, unsolved and current information, executed case/combination selection, stale and failed-state suppression, saved edits on a disposable project, alternate project reopening and reanalysis, the independent benchmark run, walkthrough and protected export. The validation dialog navigator selected the actual C1 worst joint-force residual at N26. The analysis summary reused C1 forces and N860 FY of about +44,928 kN. [Final native replay](phase12_5/Group2-Final-Windows.txt) · [Disposable project and diagnostics replay](phase12_5/Group2-Summary-Windows.txt) · [Benchmark CSV](phase12_5/Group2-Benchmark-Export.csv)
- Actual captures: [Explorer](phase12_5/Group2-Search.png), [member axes](phase12_5/Group2-Member-Axes.png), [numerical method](phase12_5/Group2-Numerical-Method.png), [independent benchmarks](phase12_5/Group2-Independent-Benchmarks.png), [small-fixture matrices](phase12_5/Group2-Benchmark-Walkthrough.png), [analysis summary](phase12_5/Group2-Analysis-Summary.png), [diagnostics](phase12_5/Group2-Model-Diagnostics.png).
- Application additions: analysis_inspection.py, analysis_summary.py, benchmark_inspection.py and benchmark_walkthrough.py. Application integration: bridge_app.py, structural_workspace.py and an opt-in capture in solver_benchmarks.py. Solver core, response recovery, model databases, structural drawings, calculation publication, Group 1 academic files and dependency pins match Group 1. The earlier 23,305,785 exact response comparisons remain applicable as historical evidence. They were not rerun in Group 2.
- Protected Phase 12 archive SHA-256 remains 70043e7e89abd876f9f597aa378987fb4d45c19b373948f1bbc4e3fb89861079. User report, three CSVs and unrelated files remain outside the commit. No Group 2 release package is required.

## Remaining scope

GEO-001 terminal intent, instructor-dependent NSCP applicability, site and wind/seismic inputs, section geometry, torsion, connection and restraint idealizations, serviceability criteria and resistance / utilization criteria remain open. Controlled native verification does not replace human rehearsal or physical print review. The current credit balance was unavailable in this work session.

Pause at the end of Group 2. The next unfinished checkpoint is **12.5G**, when authorized. Check user-guided navigation from a known governor to its existing member/station view and establish whether a renderer-parity visibility or deformation feature has a bounded benefit. Publication discoverability and measured performance are subsequent conditional work. Group 4 should add current Help paths, representative method/benchmark views and rehearsal steps to the editable manual and defense guide, refresh validation and submission evidence, run final regression and package the verified enhanced submission.
