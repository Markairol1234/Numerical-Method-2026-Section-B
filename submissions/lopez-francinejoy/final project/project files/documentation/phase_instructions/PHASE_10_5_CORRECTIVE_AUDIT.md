# FORTH BRIDGE STRUCTURAL SOFTWARE
# PHASE 10.5 — TARGETED CORRECTIVE AND REQUIREMENTS COMPLIANCE AUDIT

## Section 1 — Authorization

Phase 10 has passed reported bounded software acceptance.

Before beginning Phase 11, perform a targeted application audit against the actual professor-issued project requirements, identify remaining defects and requirement gaps, and directly correct confirmed software defects within the authorized scope.

The user should not be required to manually identify every remaining application defect.

Independently inspect the actual application, source files, generated reports, drawings, and relevant verification evidence.

Do not begin Phase 11 or Phase 12.

## Section 2 — Accepted baseline

Repository:

`C:\Projects\Forth_Bridge_Project`

Starting branch:

`phase-10-calculation-reports-and-vector-drawings`

Latest accepted commit:

`9a1d4968f23d8f2f6227f51b7088d88fc99fe170`

Latest accepted archive:

`C:\Projects\Forth_Bridge_Phase10_Verified.zip`

SHA-256:

`a6cf0e124289e7a843ffd0c6a293240f5135087a88558a72df2e0ee6086d3c45`

Accepted baseline:

- 246 automated tests.
- Zero failures, errors, or skips.
- 225.182 seconds full regression duration.
- 23,305,785 prior exact numerical comparisons across 35 scenarios.
- Three independent benchmarks.
- Nine basic cases passing equilibrium.
- 861 analytical nodes.
- 2,008 analytical members.
- 16 supports.
- 14 section definitions.
- 51-page reference calculation report.
- Four coordinated vector drawing views.
- 811 packaged files.
- 810 verified payload hashes.
- 46 interface SVG icons.

Inspect the actual repository state before making changes.

Preserve all valid committed and uncommitted work.

Create a local branch named:

`phase-10-5-corrective-and-requirements-audit`

Do not push or merge.

## Section 3 — Actual professor-issued requirements

The user has supplied:

`Structural_Software_Final_Project_Template_Photos(3).pdf`

This is the 24-page professor-issued Structural Software Final Project requirements document.

Read the actual PDF, including its illustrative diagrams, requirements, rubric, and submission instructions.

Locate the attached file or its user-provided local copy.

Do not rely solely on earlier summaries when the original document is available.

If unavailable, report the limitation and request the actual file.

Distinguish:

- Explicit professor requirements.
- Requirements applicable to the selected bridge model.
- Illustrative teaching examples.
- Optional software improvements.
- Unsupported engineering procedures.
- Requirements requiring instructor clarification.
- Deliverables intentionally scheduled for Phase 11 or Phase 12.

Do not treat illustrative graphics as validated engineering results.

## Section 4 — Existing project governance

Read applicable:

- `AGENTS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `PROJECT_REQUIREMENTS.md`
- `DEVELOPMENT_PROGRESS.md`
- `RENDERER_REQUIREMENTS.md`
- `VERIFICATION.md`
- `CHANGELOG.md`
- `verification/PHASE_10_FINAL_ACCEPTANCE.md`
- `verification/PHASE_9_GEO001_GEOMETRY_AUDIT.md`
- `documentation/CALCULATION_REPORT.md`
- `documentation/VECTOR_DRAWINGS.md`

Preserve the previously accepted requirements and implementation boundaries.

## Section 5 — Credit and deadline constraints

Approximately 50% of the current five-hour usage allowance remains at authorization.

The delivery target is December 2, 2026, Philippine time.

Prioritize confirmed defects and explicit academic requirements.

Avoid exhaustive repetition of previous audits.

Reuse existing valid evidence.

Do not unnecessarily refactor, redesign, or replace working functionality.

Maintain recoverable checkpoints throughout the audit.

Do not spend the entire remaining allowance on optional cosmetic improvements.

## Section 6 — User-reported defect VIS-001

The user supplied:

`Screenshot 2026-11-28 064659.png`

The screenshot shows page 48 of the calculation report, drawing S-01, Longitudinal Elevation.

Support markers appear as downward-pointing triangles.

Investigate whether the drawing uses generic inverted markers or incorrectly oriented structural support symbols.

Inspect the actual drawing-generation implementation and support metadata.

Determine whether the concern affects:

- Standalone SVG drawings.
- Standalone vector PDFs.
- Embedded calculation-report drawings.
- Drawing previews.
- OpenGL viewport.
- Matplotlib viewport.
- Other exported model illustrations.

Do not assume every output shares the same defect.

## Section 7 — Support symbol correction

Correct confirmed graphical support-symbol defects using the actual existing support restraint records.

Ensure the symbol orientation is appropriate for the drawing projection.

Where supported, distinguish pinned, fixed, roller, and other restraint configurations.

If a six-degree-of-freedom restraint configuration does not map unambiguously to a conventional symbol, use an explicitly identified generic support symbol with accurate restraint information.

Do not misrepresent a generic support node as a particular support type.

Ensure symbols remain readable at the selected sheet size and viewport zoom.

Preserve node anchoring and stable support identification.

Do not modify analytical support restraints.

Do not modify support stiffness or connectivity.

Verify the correction in every affected output path.

## Section 8 — Shared graphical representation consistency

Inspect existing support rendering helpers and drawing functions.

Reuse shared symbol definitions where practical.

Avoid creating competing graphical implementations unnecessarily.

Verify that support markers, legends, tooltips, property records, and exported drawings describe the same underlying support information.

Do not change existing viewport controls or interaction behavior without a confirmed reason.

## Section 9 — VIS-002: Drawing readability

Review all four existing structural drawing views.

Inspect:

- Drawing viewport placement.
- Line weights.
- Sheet margins.
- Font sizes.
- Legend readability.
- Member-group colors.
- Support symbol readability.
- Label overlap.
- Excessive unused space.
- Drawing scale.
- Clipping.
- Actual printed-page readability.

The Forth Bridge academic model has a long longitudinal aspect ratio.

Do not vertically exaggerate the geometry merely to fill the page.

Preserve accurate proportions.

Where useful, provide model-derived enlarged detail views or coordinated supplemental sheets without introducing fabricated geometry.

Do not undertake a complete cosmetic redesign.

## Section 10 — DWG-001: Engineering drawing annotations

Audit drawing outputs against page 18 of the professor's requirements.

Verify actual availability and readability of:

- Structural plan.
- Principal elevation.
- Representative section.
- Grid bubbles.
- Grid or station references.
- Levels.
- Dimensions.
- Dimension lines and extension lines.
- Member IDs.
- Section-size references.
- Legends.
- Title blocks.
- Sheet numbering.
- Stated drawing scales.
- Model and analysis revision identification.

Distinguish actual engineering drawing annotations from ordinary plot-axis ticks.

Do not claim that embedded SVG member IDs alone satisfy the requirement for readable member identification.

Where a required presentation feature is missing, implement a focused model-derived drawing improvement if it does not require new structural assumptions.

## Section 11 — DWG-002: Project identification

Investigate why the current report and drawing title displays `model_data`.

Determine whether the application already supports project metadata and display names.

Where available, use the existing project title independently of the storage directory name.

Use a sensible fallback when project metadata is absent.

Do not hardcode Forth Bridge as the name of every project.

Do not invent author names, team names, institutional details, signatures, or approval records.

Preserve project isolation.

## Section 12 — DWG-003: Drawing scale

Verify that each drawing communicates its actual scale basis.

For fit-to-sheet output without a controlled physical drawing scale, provide an appropriate not-to-scale designation and model-derived dimensions.

Only claim a numerical drawing scale when the physical sheet dimensions and model-to-paper transformation establish that scale.

Do not use arbitrary scale labels.

Verify consistency between preview, SVG, PDF, and embedded report sheets.

## Section 13 — DWG-004: Representative section

Phase 10 delivered a full-model transverse projection.

Page 18 of the professor's requirements identifies a representative section.

Determine whether the existing transverse output satisfies that requirement.

Do not relabel a full-model projection as a true section cut.

If the existing model contains sufficient information to generate a representative analytical section view, implement the necessary visualization using existing geometry and properties.

Clearly distinguish:

- Full-model transverse projection.
- Station-based analytical view.
- Representative analytical section.
- Physical section geometry that is not available.
- Fabrication or connection detailing that has not been designed.

Do not invent section shapes, connection details, member sizes, or physical geometry.

If required information is unavailable, document the exact missing input and request instructor clarification.

## Section 14 — Coordinated drawing-set PDF

Page 23 requires a vector drawing-set PDF.

Verify whether the existing implementation produces a coordinated multi-sheet vector PDF in addition to individual drawing exports.

If missing, implement a drawing-set export using existing vector drawing functionality.

Include the applicable coordinated sheets with consistent numbering, project identity, revisions, units, legends, and notes.

Preserve existing standalone SVG and PDF exports.

Verify that the drawing-set PDF contains genuine vector linework.

Do not substitute raster screenshots for analytical drawings.

## Section 15 — Requirements traceability matrix

Create a concise requirements traceability matrix using the actual professor-issued document.

For each requirement, record:

- Requirement ID.
- Professor document page.
- Requirement description.
- Applicability to the academic bridge model.
- Existing implementation location.
- Verification evidence.
- Current status.
- Remaining action.
- Whether instructor clarification is required.

Use statuses:

- Implemented and verified.
- Implemented with limitations.
- Partially implemented.
- Missing.
- Not applicable, with justification.
- Requires instructor clarification.
- Scheduled for Phase 11.
- Scheduled for Phase 12.

Do not assign an unsupported numerical grade.

Do not mark requirements as satisfied solely because a similarly named function exists.

## Section 16 — Numerical correctness and validation audit

Professor rubric category: 30%.

Review the existing independent benchmark evidence, numerical comparison records, solver formulation, equilibrium verification, invalid-model checks, and relevant limitations.

Verify that the accepted evidence remains applicable to the current analytical snapshot.

Check that the three independent benchmark results can be located and reproduced using existing functionality.

Do not unnecessarily repeat 23,305,785 numerical comparisons.

Do not modify accepted solver algorithms or benchmark expectations without a confirmed software defect.

If an analytical correctness issue is discovered, record the evidence, impact, and required review before making changes outside the authorized scope.

## Section 17 — Loads and code implementation audit

Professor rubric category: 20%.

Review requirements on pages 10–12.

Inspect existing load definitions, units, directions, case identity, load-transfer documentation, combination factors, and governing-result provenance.

Verify that assumptions and unverified references are clearly disclosed.

The professor requires an instructor-approved NSCP 2015 reference and identification of unverified code items.

Do not fabricate code clauses, coefficients, load factors, site parameters, or code compliance.

Do not independently revise structural loading assumptions or introduce unapproved engineering procedures.

Record missing approved inputs as clarification items.

Correct confirmed software presentation, data-handling, or export inconsistencies within scope.

## Section 18 — Modeling and usability audit

Professor rubric category: 15%.

Review pages 8, 9, and 19.

Inspect existing:

- Project creation and opening.
- Save and Save As.
- Model editor.
- Node and member spreadsheets.
- Material and section records.
- Support records.
- Model validation.
- Stale-result protection.
- Selection and picking.
- Camera navigation.
- Visibility controls.
- Architectural and structural representations.
- Decorative versus analytical geometry distinction.

Verify that existing architectural and structural representations use consistent project geometry.

Determine whether actual section-shape visualization is supported or whether the application currently presents analytical centerlines only.

Do not invent missing physical section dimensions.

Correct confirmed software usability defects without replacing the existing interface architecture.

## Section 19 — Results and engineering interpretation audit

Professor rubric category: 15%.

Review pages 13–15.

Inspect existing result presentation for:

- Axial force.
- Shear components.
- Bending moment components.
- Torsion.
- Joint translations.
- Joint rotations.
- Member translations and deflected shape.
- Support reactions.
- Global equilibrium.
- Signed envelopes.
- Governing cases.
- Result locations.
- Units.
- Local and global axes.
- Sign conventions.

Verify that sampled local translations are not mislabeled as chord-relative deflection or verified serviceability ratios.

Identify applicable and non-applicable displacement or drift requirements.

Do not fabricate engineering interpretations or structural safety conclusions.

Record unsupported serviceability or code-based checks explicitly.

## Section 20 — Reports and drawings audit

Professor rubric category: 10%.

Review pages 17–18.

Inspect the actual 51-page calculation report and four drawing views.

Prioritize sections affected by current findings.

Check:

- Project identification.
- Model and analysis revisions.
- Units.
- Assumptions.
- Material and section properties.
- Load calculations and reference status.
- Cases and combinations.
- Solution methodology.
- Results.
- Governing cases.
- Benchmark summaries.
- Warnings.
- Limitations.
- Material Take-Off.
- Selected member appendices.
- Drawing coordination.
- Export consistency.

Do not introduce numerical resistance or utilization values without a verified design module and approved inputs.

Inspect report layout for clipping, unreadable text, overlapping tables, missing labels, incorrect page references, and inconsistent drawing symbols.

## Section 21 — Poster, documentation, and defense audit

Professor rubric category: 10%.

Review pages 20 and 23.

Identify required Phase 11 deliverables:

- A1 landscape PDF.
- High-resolution PNG.
- Architectural and structural renders.
- Annotated plan and elevation.
- Numerical method and workflow.
- Load and result illustrations.
- Benchmark evidence.
- Findings and limitations.
- User manual.
- Installation guide.
- Contribution statement.
- Demonstration workflow.

Record these requirements for Phase 11.

Do not implement Phase 11 during this audit.

Do not classify intentionally deferred Phase 11 deliverables as unexpected software regressions.

## Section 22 — Final submission requirements

Review page 23.

Verify the existing or planned availability of:

- Runnable application.
- Source code.
- Dependencies.
- Saved demonstration model.
- Calculation PDF.
- Vector drawing-set PDF.
- CSV exports.
- Validation report.
- A1 poster PDF and PNG.
- Manual and installation guide.
- Contribution statement.
- Live model-edit and rerun workflow.
- Regenerated exports.
- Reproducible benchmark.

Identify missing submission artifacts.

Separate current software corrections from planned Phase 11 and Phase 12 work.

## Section 23 — Independent software defect discovery

Do not limit the audit to user-reported issues.

Use targeted native application testing and source inspection to identify additional reproducible software defects.

Prioritize recently implemented and integrated functionality:

- Calculation report configuration.
- Scenario selection.
- Member appendix selection.
- Report generation.
- Drawing previews.
- Vector exports.
- Material Take-Off integration.
- Model revision tracking.
- Project switching.
- Stale-result handling.
- OpenGL and Matplotlib consistency.
- Export cancellation and destination protection.

For every discovered issue, record:

- Defect ID.
- Reproduction steps.
- Expected behavior.
- Actual behavior.
- Affected files.
- Severity.
- Root cause.
- Proposed or implemented correction.
- Verification evidence.

Do not fabricate defects merely to populate an audit report.

## Section 24 — Defect prioritization

Classify findings:

P0: Crashes, data corruption, or confirmed incorrect software results.

P1: Broken mandatory functionality, misleading outputs, or major integration defects.

P2: Significant usability, drawing readability, or export presentation defects.

P3: Minor cosmetic issues.

P4: Optional enhancements.

Correct confirmed P0 and P1 software defects within the authorized scope.

Correct practical P2 defects when necessary for academic requirements or usability.

Address P3 only where inexpensive and directly related to affected functionality.

Defer P4.

Do not independently change structural design assumptions to resolve an audit finding.

## Section 25 — GEO-001 preservation

GEO-001 remains an open academic geometry clarification item.

The original model has absent direct member records between N426–N511 and N644–N729 at global X = 0 m.

The opposite terminal contains corresponding existing connections.

Both renderers previously accounted for all 2,008 analytical members.

Preserve the existing analytical model.

Do not add or mirror members.

Do not alter node coordinates, connectivity, support restraints, material properties, or section assignments.

Preserve the existing report and drawing disclosure.

Do not claim GEO-001 is resolved without appropriate instructor clarification.

## Section 26 — Implementation boundaries

All authorized corrections must be directly implemented in the actual application source files.

Do not provide only recommendations when a confirmed software defect can be corrected within scope.

Preserve existing working functionality.

Use the smallest necessary correction.

Do not replace the solver, renderer architecture, report system, or project persistence system.

Do not change dependency pins without a demonstrated compatibility requirement.

If a finding requires substantial analytical changes, new engineering assumptions, or structural redesign, document it and request approval before proceeding.

## Section 27 — Focused regression coverage

Add regression tests for each corrected software defect where practical.

Include applicable tests for:

- Support symbol classification.
- Support symbol orientation.
- Projection consistency.
- Preview and export consistency.
- Drawing-set generation.
- Model-derived annotations.
- Project display-name isolation.
- Drawing scale declarations.
- Representative section identification.
- Stale-result handling.
- Protected output preservation.

Preserve all existing 246 accepted tests.

Do not weaken existing assertions to obtain passing results.

## Section 28 — Native Windows verification

Use the actual application entry point.

Verify affected functionality on the reference project and a suitable disposable test project.

Use focused display-scale coverage based on the actual changes.

Reuse valid earlier DPI evidence for unaffected functionality.

Capture before-and-after screenshots for confirmed visual corrections.

Inspect generated report pages and drawings rather than relying solely on file existence.

Distinguish controlled native replay from human-operated testing.

## Section 29 — Numerical evidence preservation

Verify whether the analytical solver, recovery implementation, reference model inputs, load definitions, combinations, configuration, and dependencies remain unchanged.

If unchanged, preserve the applicability of the previous 23,305,785 numerical comparisons.

Do not repeat expensive numerical verification solely because drawing presentation changed.

If a correction invalidates previous numerical evidence, report the affected evidence and required verification.

Do not claim numerical correctness beyond the available evidence.

## Section 30 — Full regression suite

After completing authorized application source corrections, run the complete existing automated test suite, including newly added tests.

Report:

- Total tests.
- Passing tests.
- Failures.
- Errors.
- Skips.
- Actual runtime.

Investigate and correct introduced regressions.

Do not mark the phase accepted while known critical or high-priority software defects within scope remain unresolved.

Clearly disclose instructor-dependent requirements and other genuine blockers.

## Section 31 — Verification evidence

Save applicable evidence under:

`verification/phase10_5_captures/`

`verification/phase10_5_report_samples/`

`verification/phase10_5_vector_drawings/`

Create:

`verification/PHASE_10_5_REQUIREMENTS_TRACEABILITY.md`

`verification/PHASE_10_5_DEFECT_REGISTER.md`

`verification/PHASE_10_5_TESTS.txt`

`verification/PHASE_10_5_NATIVE.txt`

`verification/PHASE_10_5_FINAL_ACCEPTANCE.md`

Keep documentation concise and evidence-based.

## Section 32 — Recoverable implementation checkpoints

Use the following checkpoints:

10.5A — Professor requirements and defect inventory.

10.5B — Support symbols and drawing corrections.

10.5C — Additional confirmed software defects.

10.5D — Focused and full regression verification.

10.5E — Acceptance, documentation, and packaging.

After each meaningful checkpoint, record:

- Actual branch and commit.
- Completed tasks.
- Files changed.
- Verification completed.
- Remaining tasks.
- Blockers.
- Exact next action.

If the usage limit interrupts implementation, the next session must be able to recover from the actual repository state.

Do not depend exclusively on conversational memory.

## Section 33 — Protected files

Preserve:

- Existing protected PDFs.
- Protected CSVs.
- User-generated outputs.
- Trial logs.
- Previous verified archives.
- Existing verification evidence.
- Valid uncommitted work.

Do not use destructive Git reset or clean operations.

Do not overwrite existing user files without the established protection and confirmation workflow.

Do not stage unrelated pre-existing modifications.

## Section 34 — Documentation updates

Update applicable:

- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `DEVELOPMENT_PROGRESS.md`
- `PROJECT_REQUIREMENTS.md`
- `VERIFICATION.md`
- `CHANGELOG.md`
- `documentation/CALCULATION_REPORT.md`
- `documentation/VECTOR_DRAWINGS.md`

Save the Phase 10.5 instructions under the existing phase-instructions directory.

Record the actual professor-issued document as the requirements basis.

Preserve unresolved engineering clarification items.

Do not claim full professor approval.

## Section 35 — Bounded acceptance criteria

Phase 10.5 may pass bounded software acceptance when:

- The user-reported support symbol issue has been investigated and corrected where confirmed.
- Drawing outputs accurately represent the existing model.
- Applicable drawing requirement gaps have been addressed within scope.
- The actual professor requirements have been mapped to implementation evidence.
- Confirmed critical and high-priority software defects within scope are corrected.
- Existing accepted functionality remains intact.
- Required regression testing passes.
- Affected reports and drawings receive visual review.
- Protected files remain unchanged.
- Instructor-dependent limitations remain explicitly disclosed.
- Phase 11 requirements are clearly established.

Do not equate bounded software acceptance with structural certification or a guaranteed academic grade.

## Section 36 — Final cumulative package

After successful verification, create an appropriate local commit.

Generate:

`C:\Projects\Forth_Bridge_Phase10_5_Verified.zip`

Include the complete cumulative application, model data, dependencies, launch files, tests, documentation, required report and drawing samples, and verification evidence.

Exclude virtual environments, caches, temporary files, disposable test projects, protected user outputs, and previous archives.

Verify archive integrity, inventory, payload hashes, and SHA-256.

If implementation remains incomplete, produce a clearly labeled partial recovery checkpoint instead.

Do not push or merge.

## Section 37 — Final report

Return a concise final report containing:

1. Starting branch and commit.
2. Professor PDF availability and actual pages reviewed.
3. Requirements traceability summary.
4. VIS-001 root cause and correction.
5. Support symbol verification.
6. Drawing readability findings.
7. Drawing annotation findings.
8. Project title findings.
9. Drawing scale findings.
10. Representative section findings.
11. Coordinated drawing-set PDF status.
12. Additional independently discovered defects.
13. Severity and status of each defect.
14. Actual source files changed.
15. Existing functionality preserved.
16. Analytical model preservation.
17. Numerical evidence applicability.
18. Focused test results.
19. Full regression results.
20. Native verification results.
21. Report and drawing visual inspection.
22. Protected-file preservation.
23. Remaining professor requirement gaps.
24. Instructor clarification items.
25. GEO-001 status.
26. Human-operated review requirements.
27. Phase 11 deliverable requirements.
28. Final local commit.
29. Archive path and SHA-256.
30. Whether Phase 10.5 passed bounded software acceptance.
31. Whether Phase 11 is ready for separate authorization.

## Section 38 — Final execution instruction

Investigate independently.

Use the actual professor-issued requirements.

Correct confirmed software defects directly in the source files.

Preserve what works.

Fix what is incorrect.

Add what is missing within the authorized scope.

Improve only what is necessary.

Verify everything affected.

Conserve remaining usage credits.

Do not independently alter structural geometry, engineering assumptions, or analytical support restraints.

Do not begin Phase 11 or Phase 12.

Proceed with Phase 10.5.