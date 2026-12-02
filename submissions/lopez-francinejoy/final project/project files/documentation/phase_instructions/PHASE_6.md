# PHASE 6 — ACADEMIC STEEL DESIGN CHECKS AND UTILIZATION ASSESSMENT

## 1. Implementation authorization

Begin Phase 6 of the Forth Bridge Structural Analysis Software development project.

Directly implement authorized functionality in the actual project files.

Do not merely provide recommendations, pseudocode, proposed functions, or implementation plans.

The software is an academic structural analysis and design-assessment application. It is not certified engineering software and must not be represented as suitable for real-world structural approval, construction, or safety certification.

Prioritize transparent, independently verifiable educational calculations.

## 2. Verified Phase 5 baseline

Repository:

`C:\Projects\Forth_Bridge_Project`

Current branch:

`phase-5-results-and-envelopes`

Accepted Phase 5 commit:

`d4974aeb68f398663933adad37c36735d3c4e93a`

Create a new local branch:

`phase-6-academic-steel-design`

Python interpreter:

`C:\Projects\Forth_Bridge_Project\.venv\Scripts\python.exe`

Protected cumulative archive:

`C:\Projects\Forth_Bridge_Phase5_Verified.zip`

Archive contents: 286 files.

SHA-256:

`4d48ea700188f6de8c7c416972094467022a92db967a14720a8919423159dc0c`

Existing verification evidence:

- 202 passing automated tests.
- 548 passing independent benchmark checks.
- 35 default scenarios passing equilibrium.
- 30 separately evaluated combinations passing equilibrium.
- 2,666,982 exact Phase 4.5 numerical comparisons.
- 216,864 exact governing-record comparisons across six envelope scopes.
- 33 verified Phase 5 audit checksums.
- Native Windows Qt project-switching verification.
- Background envelope calculation and station export verification.

Verify the actual repository, branch, commit, working tree, and protected baseline before making changes.

Do not push or merge.

## 3. Development governance

Read all applicable project governance and verification records, including:

- `AGENTS.md`
- `PROJECT_REQUIREMENTS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `VERIFICATION.md`
- `DEVELOPMENT_PROGRESS.md`
- `CHANGELOG.md`
- `RENDERER_REQUIREMENTS.md`
- `documentation/RESULT_ENVELOPES.md`
- `verification/PHASE_5_FINAL_ACCEPTANCE.md`

Save these Phase 6 instructions in:

`documentation/phase_instructions/PHASE_6.md`

Create a recoverable preimplementation backup.

Maintain `DEVELOPMENT_PROGRESS.md` after every significant implementation milestone.

If interrupted, leave a clean, recoverable checkpoint containing actual implemented changes, verification evidence, and precise remaining tasks.

Do not restart completed work during subsequent continuations.

## 4. Preservation requirements

Preserve all verified Phase 0 through Phase 5 functionality.

Do not unnecessarily change:

- Solver stiffness formulation.
- Element transformation matrices.
- Original bridge geometry.
- Node coordinates.
- Member connectivity.
- Support conditions.
- Material assignments.
- Section assignments.
- Load definitions.
- Combination factors.
- Scenario execution selection.
- Force recovery.
- Displacement recovery.
- Envelope calculations.
- Compatible force-state retrieval.
- Project persistence.
- Existing renderer functionality.
- Existing report functionality.
- Dependency pins.
- Existing project-switching architecture.

Preserve all seven Phase 4.5 defect corrections.

Preserve the existing provisional torsional convention:

`J_effective = Iy + Iz`

Preserve catalog J separately and the existing meaning of `J_m4`.

Do not reinterpret the provisional torsional stiffness convention as verified physical torsional resistance.

Modify existing functions only when necessary for authorized integration or confirmed defect correction.

## 5. Inspect the existing design-related architecture

Inspect the actual source files and determine whether any existing design-related functionality is already present.

Review applicable:

- Material database.
- Section database.
- Member property definitions.
- Member assignment mechanisms.
- Analysis results API.
- Compatible force-state API.
- Envelope API.
- GUI results architecture.
- Report generators.
- Export infrastructure.
- Project persistence.
- Background worker infrastructure.

Identify existing functions that can be reused.

Identify missing data and unsupported calculations.

Document the initial findings before implementation.

Do not create duplicate systems when existing verified functionality can be extended safely.

## 6. Engineering reference and applicability gate

Before implementing any resistance equation or demand-to-capacity calculation, establish its reference basis.

Identify:

- Instructor-approved design standard, if available.
- Exact standard edition.
- Applicable structural material.
- Applicable section family.
- Required input properties.
- Required boundary and restraint information.
- Applicable resistance or safety factors.
- Relevant limitations.
- Whether the reference applies to the academic bridge model.

The existing NSCP 2015 references and load combination classifications remain provisional unless verified against an instructor-approved source.

Do not invent standard provisions, clause numbers, equations, resistance factors, or allowable stresses.

Do not assume that a building-oriented steel design provision automatically applies to the historical Forth Bridge.

If an approved reference or necessary input is unavailable:

- Implement the applicable data model and validation infrastructure.
- Identify the missing information.
- Mark the affected calculation as unsupported or not calculated.
- Permit separately identified educational benchmark examples where the reference and assumptions are established.
- Do not publish an unsupported bridge capacity or utilization ratio.

Do not treat software verification as regulatory or physical validation.

Request approval before introducing major engineering assumptions.

## 7. Separate analysis and design-assessment architecture

Implement the academic design-assessment system as a separate logical module from the verified structural analysis solver.

Reuse Phase 5 results through documented interfaces.

The design-assessment module must consume current analysis results without unnecessarily modifying them.

Establish a clear separation between:

- Structural analysis demand.
- Material and section properties.
- Design-assessment inputs.
- Reference and applicability validation.
- Supported educational resistance calculations.
- Result classification.
- Governing-result selection.
- GUI presentation.
- CSV and PDF reporting.

Do not modify analysis forces or displacements to produce more favorable assessment results.

A design-assessment calculation must never silently alter the analytical model.

## 8. Design input data model

Create or extend a structured design-input system.

Support storage and validation of applicable:

- Member ID.
- Material ID.
- Section ID.
- Section family.
- Assessment method.
- Reference edition.
- Member length.
- Relevant restraint information.
- Effective-length information.
- Unbraced-length information.
- Section classification information.
- Connection-related information.
- Material strength information.
- Section resistance properties.
- Applicable design factors.
- Source and verification status of each required input.

Do not automatically infer unsupported restraint or connection conditions from geometry alone.

Do not silently assign effective-length factors or unbraced lengths.

Distinguish verified inputs, user-supplied assumptions, provisional inputs, and unavailable inputs.

Validate all numerical fields for appropriate units, finite values, and applicable ranges.

## 9. Material property integration

Reuse the verified material database.

Review the existing BridgeSteel material definition and its nominal properties.

Distinguish:

- Elastic properties used by structural analysis.
- Nominal material strength.
- Verified material strength.
- Provisional historical material assumptions.
- Design-specific material properties.

Do not represent nominal modern steel properties as verified properties of the original historical bridge.

Do not alter existing material assignments.

Identify missing material properties required by individual assessment methods.

Unsupported material-dependent checks must remain not calculated.

## 10. Section property integration

Reuse the verified section database and member assignments.

Review available:

- Cross-sectional area.
- Principal second moments of area.
- Section orientation.
- Relevant section moduli.
- Radius-of-gyration information.
- Section dimensions.
- Catalog torsional properties.
- Effective analysis torsional properties.
- Section family and geometry.

Distinguish actual geometric properties from simplified or provisional analytical properties.

Do not derive unsupported section dimensions or resistance properties from incomplete data.

Do not assume that all bridge members are standard rolled steel sections.

Identify section families for which an approved educational assessment method is available.

Unsupported built-up, tubular, or historical section configurations must be clearly identified.

## 11. Supported academic assessment categories

Establish an extensible assessment framework for applicable:

- Axial tension.
- Axial compression.
- Major-axis flexure.
- Minor-axis flexure.
- Shear in both local directions.
- Torsional effects.
- Combined axial and flexural effects.
- Other relevant interaction effects.

For each category, explicitly identify:

- Reference basis.
- Applicability conditions.
- Required inputs.
- Supported section families.
- Implemented educational calculation scope.
- Unsupported limit states.
- Verification evidence.
- Remaining engineering limitations.

Implement numerical educational calculations only when the reference and required inputs are established.

Do not present an incomplete limit-state assessment as a comprehensive member design check.

## 12. Unsupported and incomplete assessment handling

Implement explicit result states, including:

- Not evaluated.
- Not applicable.
- Insufficient information.
- Unsupported section.
- Unsupported limit state.
- Unverified reference.
- Provisional input.
- Educational calculation available.
- Stale result.
- Calculation error.

For educational examples with fully established inputs and references, distinguish whether the calculated criterion is satisfied or exceeded.

Do not use an overall structural PASS or SAFE designation for the bridge.

Do not substitute zero for an unavailable resistance or utilization result.

Do not allow unsupported checks to appear successful.

Display a clear explanation of why each unavailable result was not calculated.

## 13. Compatible structural demand integration

Use the verified Phase 5 compatible force-state API.

For any supported combined-force educational calculation, retrieve the actual simultaneous components:

`N, Vy, Vz, T, My, Mz`

The force state must retain the same:

- Project identity.
- Model revision.
- Analysis revision.
- Member identity.
- Scenario type.
- Scenario ID.
- Physical station.
- Discontinuity side.
- Local-axis convention.

Never combine unrelated maximum force components from different scenarios or locations into a fictitious simultaneous force state.

Preserve signed force conventions.

Use actual executed scenarios only.

Do not silently evaluate unexecuted combinations.

## 14. Governing assessment records

Establish a governing-result data structure that retains applicable:

- Member identity.
- Assessment category.
- Limit state.
- Scenario identity.
- Physical station.
- Normalized station.
- Discontinuity side.
- Compatible structural demand.
- Reference basis.
- Input verification status.
- Educational calculation result.
- Governing criterion.
- Result validity.
- Calculation limitations.

Where numerical assessment is supported, distinguish an individual calculated criterion from an overall member assessment.

Do not assume that the governing axial force, bending moment, or shear force automatically governs a combined assessment.

Do not describe sampled governing locations as exact.

Record the evaluated scenario and station scope.

## 15. Academic utilization and demand-to-capacity presentation

Create a result structure capable of presenting supported educational demand-to-capacity or utilization calculations.

A numerical utilization value may be displayed only when the corresponding educational resistance calculation, reference, inputs, and applicability conditions are established.

For unsupported bridge members or limit states, display an unavailable result with the specific reason.

Do not:

- Fabricate resistance values.
- Generate placeholder utilization ratios.
- Use arbitrary factors to make results appear acceptable.
- Treat missing calculations as zero utilization.
- Assign an overall bridge safety rating.
- Claim code compliance.

Keep educational benchmark results clearly separated from assessments of the original bridge model.

## 16. Scenario scope selection

Reuse the verified Phase 5 scenario and envelope classification mechanisms.

Support applicable selection of:

- Individual executed scenarios.
- Basic cases.
- Executed strength-classified combinations.
- Executed service-classified combinations.
- All executed combinations.
- User-selected executed scenarios.

Retain the provisional classification of the existing LRFD and ASD combinations.

Do not introduce new load factors or alter existing combinations without separate authorization and verified references.

Clearly display the selected assessment scope.

## 17. Design-assessment settings interface

Integrate an academic design-assessment settings interface into the existing PyQt6 application.

Preserve the current GUI organization where practical.

Provide applicable controls for:

- Assessment method.
- Reference identification.
- Scenario scope.
- Selected member or member group.
- Required design-input information.
- Input verification status.
- Supported assessment categories.
- Calculation availability.
- Assessment execution.
- Result clearing or invalidation.

Every visible control must have actual functionality.

Do not introduce decorative buttons or unsupported settings that imply functionality exists.

Do not perform the complete Phase 7 interface redesign.

## 18. Design-assessment results table

Provide an accessible results table containing applicable:

- Member ID.
- Material.
- Section.
- Assessment category.
- Governing scenario.
- Governing station.
- Input completeness.
- Reference verification status.
- Calculation availability.
- Supported educational utilization value.
- Result classification.
- Limitation or unavailable-result reason.

Provide sorting, filtering, and selected-member inspection where practical.

Use an efficient model-backed or bounded table implementation.

Avoid unnecessarily constructing thousands of individual GUI widgets.

Verify that changing filters does not alter the underlying numerical results.

## 19. Member design-assessment inspection

Integrate an inspection view for a selected member.

Display applicable:

- Member identity.
- Material and section properties.
- Analysis length.
- Local-axis orientation.
- Selected scenario.
- Compatible structural demands.
- Relevant design inputs.
- Input sources.
- Reference information.
- Supported assessment method.
- Calculation trace.
- Result status.
- Governing location.
- Unsupported limit states.
- Remaining limitations.

Where a numerical educational calculation is available, make its calculation basis transparent.

Do not display unsupported engineering conclusions.

Ensure the displayed member identity and analysis revision match the active project.

## 20. Utilization visualization

Integrate visualization support for valid educational assessment results without performing the complete Phase 8 renderer redesign.

Reuse existing shared rendering mechanisms where practical.

Distinguish visually between:

- Calculated educational results.
- Uncalculated members.
- Unsupported members.
- Members with insufficient information.
- Stale assessment results.

Provide an understandable legend.

Do not color uncalculated members as though they satisfy an engineering criterion.

Do not display a fabricated utilization contour across the original bridge.

Preserve existing Matplotlib and OpenGL functionality.

Do not change the default renderer during Phase 6.

## 21. Background execution and responsiveness

Reuse the verified Phase 5 background worker architecture where practical.

For computationally expensive assessment operations, provide:

- Responsive GUI.
- Calculation status.
- Progress feedback.
- Safe cancellation where applicable.
- Clear failure handling.
- Prevention of duplicate concurrent operations.
- Correct resource cleanup.

Do not manipulate Qt widgets directly from worker threads.

Do not publish assessment results after their analytical or design inputs become obsolete.

Do not introduce a new worker framework without demonstrated necessity.

## 22. Assessment caching and invalidation

Ensure assessment results depend on all relevant:

- Project identity.
- Model revision.
- Analysis revision.
- Scenario scope.
- Material properties.
- Section properties.
- Member-specific assessment inputs.
- Reference configuration.
- Assessment method.

Invalidate affected assessment results when relevant inputs change.

Preserve valid structural analysis results when only independent assessment settings change.

Do not invalidate analytical results unnecessarily because of visual settings.

Verify same-named scenario isolation.

Verify project switching using the existing detached-process architecture.

## 23. Project persistence

Integrate applicable assessment settings and member-specific inputs into the existing project persistence system.

Preserve compatibility with existing Phase 5 projects.

Older projects without assessment information must open successfully.

Missing assessment inputs must remain explicitly unavailable rather than being silently fabricated.

Verify:

- Save.
- Save As.
- Open Project.
- Reopen.
- Project switching.
- Input validation.
- Existing protected data.
- Stale assessment handling.

Do not redesign project lifecycle management.

## 24. CSV export integration

Provide traceable academic assessment exports.

Include applicable:

- Project identity.
- Model revision.
- Analysis revision.
- Member identity.
- Material and section identity.
- Scenario identity.
- Assessment category.
- Governing station.
- Compatible structural demand.
- Reference basis.
- Required inputs.
- Input verification status.
- Educational calculation result.
- Unsupported-result reason.
- Units.
- Result validity.

Preserve adequate numerical precision.

Document the export schema.

Preserve Phase 4.5 destination protection.

Do not allow exports to overwrite protected project inputs.

Verify exported values against the active assessment records.

## 25. Calculation report integration

Extend the existing calculation report with an academic design-assessment section.

Include applicable:

- Assessment scope.
- Reference basis.
- Material and section assumptions.
- Input completeness.
- Supported educational calculations.
- Unsupported calculations.
- Governing records where supported.
- Independent verification evidence.
- Engineering limitations.
- Explicit distinction between analysis results and design assessment.

If the original bridge lacks sufficient verified design information, report that limitation directly.

Do not manufacture bridge capacities or overall pass/fail conclusions.

Preserve the existing report layout corrections.

Visually inspect affected PDF pages.

Do not perform the complete Phase 10 report redesign.

## 26. Independent educational verification

Develop independent reference examples for every implemented numerical assessment method.

Use instructor-approved or otherwise established educational reference cases with documented assumptions.

Verify applicable:

- Correct input handling.
- Units.
- Sign conventions.
- Reference applicability.
- Calculation trace.
- Numerical results.
- Boundary conditions.
- Unsupported inputs.
- Missing inputs.
- Invalid inputs.
- Result classification.

Expected numerical results must be established independently of the production function being tested.

Do not generate expected results by calling the same calculation function twice.

Do not claim verification of an assessment method that has not been independently checked.

## 27. Combined-force and provenance verification

Add meaningful tests demonstrating that assessment records use compatible Phase 5 force states.

Include cases where:

- Different force components govern under different scenarios.
- Different force components govern at different stations.
- Point-load discontinuity sides differ.
- Scenario names are identical but IDs and factors differ.
- Analytical inputs change after assessment.
- Assessment inputs change without changing analytical results.
- A different project contains overlapping member IDs.

Verify that unsupported or obsolete results cannot be presented as current calculated results.

## 28. Full-bridge applicability audit

Evaluate the complete original Forth Bridge model for assessment-data completeness and supported educational calculation applicability.

Preserve:

- 861 nodes.
- 2,008 members.
- 16 supports.
- 14 section definitions.
- Nine default basic load cases.
- 30 default combination definitions.
- 26 default executed combinations.
- 35 default analysis scenarios.

Produce a transparent inventory identifying:

- Members with available assessment inputs.
- Members with missing inputs.
- Members with unsupported section families.
- Members requiring additional reference information.
- Supported educational calculation categories.
- Unsupported limit states.

Do not require every bridge member to produce a numerical utilization value.

Do not invent missing data to increase the number of calculated members.

The applicability audit is not a structural safety assessment.

## 29. Full numerical regression

Preserve and rerun the applicable Phase 5 verification suite.

Include:

- All 202 existing valid automated tests.
- All newly added meaningful tests.
- All 548 existing independent benchmark checks.
- All 35 default equilibrium scenarios.
- All 30 separately evaluated combinations.
- The existing 2,666,982-component numerical comparison scope.
- The existing six-scope envelope comparison evidence.

Rerun the full governing-record comparison if relevant result-recovery or envelope functionality changes.

Otherwise preserve the existing evidence and explicitly document why it remains applicable.

Verify original model input fingerprints.

Verify solver stiffness preservation.

Verify dependency pins.

Investigate every unexplained numerical difference.

Do not weaken existing tests.

## 30. Native Windows GUI verification

Exercise the actual supported application workflow:

Open bridge → Analyze → Inspect structural results → Open academic assessment settings → Review input completeness → Select assessment scope → Execute supported assessment → Inspect results → Inspect selected member → Display supported visualization → Export CSV → Generate calculation report → Edit assessment inputs → Verify invalidation → Edit analytical inputs → Verify stale-result rejection → Reanalyze → Reopen project → Shut down.

Use controlled Windows Qt verification where available.

Verify actual numerical and provenance consistency at representative steps.

Distinguish automated interaction from human-operated verification.

Preserve existing renderer functionality.

Do not claim that human-operated verification occurred when it did not.

## 31. Performance verification

Measure applicable:

- Assessment input validation.
- Full-model applicability audit.
- Supported educational assessment execution.
- Results table loading.
- Member inspection.
- CSV export.
- Report generation.
- Background worker responsiveness.
- Memory behavior.

Use bounded repeated measurements.

Document actual observations.

Investigate demonstrated performance problems.

Do not undertake speculative optimization or broad architectural refactoring.

## 32. Required documentation

Create or update applicable documentation covering:

- Academic assessment architecture.
- Reference and applicability requirements.
- Supported educational assessment methods.
- Design-input schema.
- Material and section limitations.
- Compatible force-state integration.
- Assessment result classifications.
- Export schema.
- User interface usage.
- Independent verification.
- Full-bridge applicability audit.
- Remaining engineering limitations.

Maintain verification records under `verification/`.

Include:

- `PHASE_6_BASELINE_AUDIT.md`
- `PHASE_6_REFERENCE_REGISTER.md`
- `PHASE_6_APPLICABILITY_AUDIT.md`
- `PHASE_6_BENCHMARK_REPORT.md`
- `PHASE_6_GUI_VERIFICATION.md`
- `PHASE_6_REGRESSION_REPORT.md`
- `PHASE_6_CHANGED_FILES.md`
- `PHASE_6_IMPLEMENTATION_REPORT.md`
- `PHASE_6_ACCEPTANCE_MATRIX.md`
- `PHASE_6_CHECKSUMS.txt`

Consolidate records where appropriate.

Do not create redundant documentation solely to increase the file count.

## 33. Scope boundaries

Do not prematurely implement:

- Complete Phase 7 interface redesign.
- Complete spreadsheet system redesign.
- Complete Phase 8 OpenGL renderer parity.
- PyVista settings removal.
- OpenGL default renderer changes.
- Advanced commercial design optimization.
- Automatic section redesign.
- Nonlinear buckling analysis.
- Advanced connection design.
- Fatigue assessment.
- Complete bridge design certification.
- Complete Phase 10 drawing and report redesign.
- A1 poster generation.

Preserve these later-phase requirements in the master agenda.

Do not introduce unsupported functionality merely to resemble commercial structural software.

## 34. Acceptance requirements

Phase 6 may receive bounded academic software acceptance when:

- The authorized assessment architecture is implemented.
- Required input and reference validation is functional.
- Supported educational calculations are independently verified.
- Unsupported calculations are explicitly identified.
- Compatible structural demand retrieval is verified.
- Assessment provenance is consistent.
- GUI integration is functional.
- Persistence is verified.
- CSV and report integration are verified.
- The full-bridge applicability audit is complete.
- All applicable regression tests pass.
- No known unresolved critical or high-severity software defect prevents acceptance.
- Remaining engineering limitations are documented.

Do not require unsupported engineering calculations to be fabricated in order to close the phase.

If instructor-approved references or essential engineering inputs are unavailable, distinguish the completed software infrastructure from the blocked numerical assessment methods.

Do not claim that incomplete engineering assessment functionality is fully implemented.

Maintain separate statuses for software implementation, numerical verification, human verification, physical validation, and regulatory validation.

## 35. Final local commit and cumulative archive

Inspect the complete Git diff.

Verify that every modification is necessary and authorized.

Verify original bridge data integrity.

Update all applicable governance records.

If acceptance requirements are satisfied, create a final local commit with the message:

`Implement verified academic steel assessment framework`

Verify the working tree is clean.

Create:

`C:\Projects\Forth_Bridge_Phase6_Verified.zip`

Include all cumulative source files, model data, tests, launch scripts, dependencies, documentation, governance records, and verification evidence.

Verify:

- ZIP integrity.
- Nested paths.
- Required file completeness.
- Manifest completeness.
- Audit checksums.
- SHA-256 checksum.

Preserve all earlier archives and protected backups.

If substantive software requirements remain incomplete, create a clearly labeled partial checkpoint instead.

## 36. Required final report

Provide actual evidence for:

- Phase 6 acceptance status.
- Starting and final commit hashes.
- Implemented assessment architecture.
- Supported educational calculations.
- Reference verification status.
- Unsupported calculations.
- Missing engineering inputs.
- Full-bridge applicability inventory.
- Compatible force-state verification.
- GUI functionality.
- Project persistence.
- CSV export.
- Calculation report integration.
- Independent benchmark results.
- Automated test results.
- Full-model numerical regression.
- Performance measurements.
- Confirmed defects and corrections.
- Changed files and functions.
- Remaining manual verification.
- Remaining engineering limitations.
- Final archive location and checksum.
- Phase 7 readiness.

Do not invent implementation statistics or verification evidence.

## 37. Final execution instruction

Begin Phase 6 now.

Directly implement the authorized functionality in the actual project files.

Preserve the verified Phase 5 baseline.

Prioritize a functional, transparent, and independently verified academic assessment system.

Do not unnecessarily modify working functions.

Do not fabricate engineering inputs or results.

Do not expand the phase into commercial-grade structural design certification.

Do not push, merge, or begin Phase 7.

Proceed.