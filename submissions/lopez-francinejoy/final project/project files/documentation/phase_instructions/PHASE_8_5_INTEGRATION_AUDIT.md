# FORTH BRIDGE STRUCTURAL SOFTWARE
# PHASE 8.5 — TARGETED CROSS-FUNCTIONAL INTEGRATION AUDIT AND STABILIZATION

## 1. Implementation authorization and accepted baseline

Phase 8 has passed bounded software acceptance.

Phase 8.5 is now explicitly authorized.

Continue directly in the actual repository:

`C:\Projects\Forth_Bridge_Project`

Current branch:

`phase-8-opengl-renderer`

Latest accepted checkpoint:

`bfff4b9357095342cc2b561a2a9d56c317133460`

Latest cumulative verified archive:

`C:\Projects\Forth_Bridge_Phase8_Verified.zip`

Archive SHA-256:

`6f3ce81e2fd9acb8cd2d0d90f784ecd34082aaa09e9f48ae499b11c0b37c96cf`

Accepted baseline:

- 228 passing automated tests.
- Zero failures, errors, or skips.
- Complete test execution time of 246.176 seconds.
- 701 packaged files.
- 700 verified payload hashes.
- 46 SVG assets.
- 23,305,785 previously verified exact numerical comparisons across 35 scenarios.
- 861 structural nodes.
- 2,008 structural members.
- 16 supports.
- 14 section definitions.
- Nine original basic load cases.
- Five functional workspaces.
- OpenGL default for Model and Loads on supported interactive systems with fresh preferences.
- Matplotlib retained as an alternative and fallback.
- Explicit Matplotlib preferences preserved.
- Legacy PyVista preferences resolve to Matplotlib.
- Native Windows verification at 100%, 125%, 150%, and 200% measured display scaling.

Previously measured matched C2 wireframe scripted update times:

- OpenGL: 13.87 ms median.
- Matplotlib: 569.41 ms median.
- Zero scene rebuilds during the measured replay.

These are scripted update measurements, not actual display frame rates.

Inspect the actual repository state before proceeding.

Create the local development branch:

`phase-8-5-integration-audit`

Create it from the latest valid accepted Phase 8 implementation.

If a newer authorized checkpoint exists, inspect and preserve it rather than automatically rolling back.

Do not push or merge without explicit authorization.

## 2. Governing project requirements

Read and reconcile the applicable requirements in:

- `AGENTS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `PROJECT_REQUIREMENTS.md`
- `RENDERER_REQUIREMENTS.md`
- `DEVELOPMENT_PROGRESS.md`
- `VERIFICATION.md`
- `CHANGELOG.md`
- `documentation/phase_instructions/MASTER_CORRECTIVE_REQUIREMENTS.md`
- `documentation/phase_instructions/PHASE_8_OPENGL_RENDERER.md`
- `documentation/phase_instructions/PHASE_8_SECTIONS_58_67.md`
- `documentation/RENDERER_PARITY_MATRIX.md`
- `documentation/RENDERER_IMPLEMENTATION.md`
- `documentation/UI_FUNCTION_MIGRATION_MAP.md`
- `documentation/SCREENSHOT_DEFECT_REGISTER.md`
- `verification/PHASE_7_FINAL_ACCEPTANCE.md`
- `verification/PHASE_8_FINAL_ACCEPTANCE.md`

Read applicable previous acceptance records from Phases 0–8.

Use existing implementation and verification evidence to avoid repeating completed work.

The actual source code remains the implementation authority.

Do not assume a feature is functional merely because it appears in documentation.

## 3. Primary Phase 8.5 objective

Conduct a targeted cross-functional integration audit of the cumulative structural software.

Verify that previously implemented components operate together correctly through realistic academic software workflows.

Focus on integration boundaries between:

- Structural model database.
- Model editing.
- Structural solver.
- Load cases and combinations.
- Result recovery.
- Result envelopes.
- Academic steel assessment.
- Structural spreadsheets.
- Properties.
- Model Explorer.
- OpenGL.
- Matplotlib.
- Project persistence.
- Application settings.
- Report generation.
- CSV exports.
- Image exports.
- Validation and benchmarks.

Identify confirmed defects, reproduce them, determine their causes, implement the smallest appropriate corrections, and verify the affected functionality.

Do not treat Phase 8.5 as authorization for a new application-wide redesign.

A successful audit may require few or no application source changes if the existing integration is already correct.

Do not invent defects merely to demonstrate development activity.

## 4. Strict preservation requirements

Do not unnecessarily change or alter any existing function unless absolutely necessary.

Preserve all previously accepted:

- Structural model geometry.
- Node and member identifiers.
- Connectivity.
- Materials.
- Section properties.
- Supports.
- Boundary conditions.
- Coordinate conventions.
- Solver formulation.
- Result recovery.
- Load definitions.
- Load combinations.
- Validation benchmarks.
- Result envelopes.
- Academic assessment limitations.
- Project persistence.
- Spreadsheet functionality.
- Selection synchronization.
- Renderer settings.
- OpenGL performance improvements.
- Matplotlib fallback.
- Phase 7 interface improvements.
- Existing report and export functionality.

Preserve the current dependency configuration.

Do not replace working dependencies unnecessarily.

Do not introduce unsupported engineering assumptions.

Do not convert academic software verification into claims of professional structural safety or code compliance.

## 5. Establish a targeted integration verification matrix

Create or update:

`verification/PHASE_8_5_INTEGRATION_MATRIX.md`

For each applicable workflow, record:

- Unique verification identifier.
- Relevant project requirement.
- Existing verification evidence.
- Current implementation status.
- Whether previous evidence remains applicable.
- Required targeted verification.
- Actual result.
- Confirmed defect, if any.
- Root cause.
- Affected source files.
- Correction implemented.
- Regression evidence.
- Remaining limitations.

Use the following status categories:

- Verified.
- Previously verified and still applicable.
- Implemented but not fully verified.
- Failed.
- Corrected and reverified.
- Unsupported with justification.
- Blocked.
- Explicitly deferred.

Prioritize high-impact integration workflows.

Do not repeat every historical verification operation merely to populate the matrix.

## 6. Inspect the cumulative application architecture

Inspect the actual application modules, including where applicable:

- `bridge_app.py`
- `bridge_core.py`
- `bridge_render.py`
- `gl_viewer.py`
- `bridge_results.py`
- `bridge_reports.py`
- `structural_workspace.py`
- `model_editor.py`
- `forth_bridge_calculation_report.py`
- `requirements.txt`

Locate any additional modules introduced during previous phases.

Identify the integration boundaries responsible for:

- Current project identity.
- Model revision.
- Analysis revision.
- Active scenario.
- Current result availability.
- Renderer scene state.
- Selection state.
- Spreadsheet data.
- Report and export provenance.
- Settings persistence.
- Cache invalidation.

Verify that each component obtains information from the correct authoritative state.

Avoid unnecessary architectural restructuring.

## 7. Application startup and environment integration

Verify startup using the actual application entry point:

`C:\Projects\Forth_Bridge_Project\bridge_app.py`

Use the existing working virtual environment.

Verify:

- Normal application startup.
- Reference bridge loading.
- OpenGL context initialization.
- Correct active renderer identification.
- OpenGL default for Model and Loads.
- Explicit Matplotlib preference preservation.
- Safe legacy PyVista preference handling.
- Matplotlib fallback.
- Required model-data discovery.
- Required SVG asset discovery.
- Workspace initialization.
- Existing dock restoration.
- Correct project and scenario information.
- Normal application shutdown.

Reuse previously verified startup evidence where unchanged.

Perform targeted checks for integration changes introduced by Phase 8.

Do not reinstall working dependencies unnecessarily.

Comprehensive clean-environment installation verification remains assigned to Phases 11 and 12.

## 8. End-to-end structural model editing workflow

Use a disposable copy of the reference project or a suitable disposable verification model.

Do not modify the protected reference bridge database.

Exercise representative supported operations involving:

- Nodes.
- Members.
- Supports.
- Materials.
- Section definitions.

Verify applicable:

- Add.
- Edit.
- Duplicate.
- Delete.
- Search.
- Filter.
- Sort.
- Copy.
- Paste.
- Save.
- Reopen.

Prioritize representative cross-functional workflows rather than repeating every previously verified CRUD operation.

Confirm that a valid model edit updates the correct authoritative model state.

Verify that:

- Matplotlib displays the updated model.
- OpenGL displays the updated model.
- Model Explorer reflects the updated entity inventory.
- Properties reflects the updated entity information.
- Structural spreadsheets reflect the updated data.
- Selection references remain valid.
- Existing analysis results become stale where appropriate.
- Renderer caches are invalidated appropriately.

Do not permit graphical geometry to remain outdated after a valid structural edit.

## 9. Invalid model editing and transaction rollback

Verify representative invalid editing operations involving applicable:

- Duplicate identifiers.
- Invalid member connectivity.
- Missing node references.
- Zero-length members.
- Invalid material references.
- Invalid section references.
- Invalid numerical values.
- Unsupported release definitions.
- Invalid support conditions.

Reuse previous validation evidence where applicable.

Focus on whether rejected edits leave the cumulative application state consistent.

Confirm that an invalid edit does not:

- Partially modify the model database.
- Corrupt the active project.
- Create stale graphical objects.
- Leave inconsistent spreadsheet rows.
- Leave incorrect selection references.
- Invalidate valid results unnecessarily.
- Display geometry that was never successfully committed.

Preserve the existing transactional editing and rollback behavior.

## 10. Model revision and analysis invalidation

Verify the integration between structural editing and analysis-result validity.

Distinguish:

- Structural changes that require reanalysis.
- Load changes that require reanalysis.
- Combination changes that require affected result updates.
- Presentation-only changes that do not require reanalysis.
- Metadata-only changes that do not affect analytical results.

Confirm that relevant analytical changes correctly invalidate previous results.

Confirm that display-only changes do not unnecessarily invalidate valid analysis results.

Presentation-only examples include:

- Renderer switching.
- Member color changes.
- Transparency changes.
- Camera movement.
- Grid visibility.
- Axis visibility.
- Label visibility.
- Dock resizing.
- Ribbon changes.

Preserve existing model and analysis revision tracking.

Do not introduce a second conflicting revision system.

## 11. Load editing and scenario integration

Exercise representative supported manual-load workflows.

Include applicable:

- Nodal forces.
- Nodal moments.
- Member point loads.
- Member distributed loads.
- Existing load-case parameters.
- Signed load combination factors.

Verify that load changes propagate correctly to:

- Authoritative load records.
- Load spreadsheets.
- Load inspection.
- Model Explorer.
- Properties.
- Matplotlib visualization.
- OpenGL visualization.
- Active scenario metadata.
- Analysis invalidation.

Verify representative signed load changes and exact member point-load station placement.

Preserve the Phase 8 graphical scaling and selected-record highlighting corrections.

Verify that deleting or editing a selected load does not leave a stale graphical highlight.

Do not change the original nine basic load definitions.

## 12. Original load cases and combination preservation

Preserve the original reference scenarios:

- C1 — Bridge self-weight.
- C2 — Bridge deck dead load.
- C3 — Railway live load.
- C4 — Bridge point load.
- C5 — Longitudinal wind.
- C6 — Transverse wind.
- C7 — Longitudinal seismic.
- C8 — Transverse seismic.
- C9 — Temperature.

Preserve the existing 30 combination definitions and documented execution scopes.

Verify representative integration across:

- Basic cases.
- LRFD combinations.
- ASD combinations.
- Separately executed thermal scenarios.
- User-defined cases and combinations where supported.

Do not change factors, directions, magnitudes, or engineering assumptions to improve graphical presentation.

Preserve the distinction between temperature change, equivalent thermal actions, and external mechanical loads.

Reuse the previously completed exhaustive scenario verification where its evidence remains valid.

## 13. Analysis execution integration

Exercise the existing Run Analysis workflow on a disposable verification project.

Verify:

- Correct current project.
- Correct current model revision.
- Correct load configuration.
- Correct applicable analysis scenarios.
- Existing validation checks.
- Existing analysis status.
- Successful result publication.
- Correct result revision.
- Correct result availability.
- Correct result scenario selection.

Confirm that successful analysis updates all relevant application components.

Verify that the results displayed in the application belong to the current model and current analysis.

Do not implement a new solver.

Do not alter the existing analytical formulation.

Use established academic verification models and existing benchmark infrastructure.

## 14. Failed analysis and stale-result protection

Exercise representative existing failure-handling workflows.

Verify that a failed or rejected analysis does not publish invalid results as current.

Confirm that stale or unavailable results are handled correctly by:

- Results workspace.
- Matplotlib.
- OpenGL.
- Result spreadsheets.
- Reaction visualization.
- Force diagrams.
- Deformation visualization.
- Result envelopes.
- Academic assessment.
- Calculation reports.
- CSV exports.
- Applicable image exports.

Preserve valid historical results where the existing application intentionally retains them.

Clearly distinguish historical results from current results.

Do not silently display an old result set as belonging to an edited model.

## 15. Results and renderer integration

Verify that both renderers consume the same authoritative current result records.

Exercise representative:

- Axial force N.
- Shear force Vy.
- Shear force Vz.
- Torsional moment T.
- Bending moment My.
- Bending moment Mz.
- Support reactions.
- Recovered deformation.

Confirm that graphical values correspond to the actual selected result scenario.

Preserve:

- Local-axis conventions.
- Global-axis conventions.
- Signed values.
- Engineering units.
- Member station positions.
- Point-load discontinuities.
- Governing scenario information.
- Existing graphical scaling conventions.
- Existing sampled-station limitations.

Reuse the previously completed six-component renderer verification where applicable.

Focus on whether model editing, reanalysis, scenario switching, and renderer switching produce the correct current visualization.

## 16. Result envelope integration

Verify representative result-envelope workflows using the existing Phase 5 infrastructure.

Preserve applicable scopes:

- Basic cases.
- LRFD combinations.
- ASD combinations.
- All combinations.
- All executed scenarios.
- Selected scenarios.

Verify that the displayed or exported envelope belongs to the correct current analysis revision.

Confirm preservation of:

- Signed minimum and maximum values.
- Governing scenario.
- Governing member.
- Governing station.
- Applicable force component.
- Engineering units.
- Result provenance.

Do not construct a physically misleading deformed shape by combining incompatible independent envelope extrema.

Do not repeat the complete previously accepted envelope comparison unless relevant analytical code has changed.

Comprehensive member-level envelope reporting remains assigned to Phase 9.

## 17. Academic steel assessment integration

Preserve the existing Phase 6 academic assessment infrastructure.

Verify that applicable assessment records remain associated with:

- Correct member.
- Correct material.
- Correct section.
- Correct scenario.
- Correct analysis revision.
- Correct demand values.
- Correct applicability status.
- Correct missing-information status.

Numerical resistance and utilization must remain unavailable where verified design inputs or instructor-approved references are missing.

Do not fabricate:

- Resistance values.
- Utilization ratios.
- Capacity values.
- Design pass/fail classifications.
- Code compliance.
- Connection adequacy.
- Structural safety conclusions.

Preserve the distinction between analytical demand and verified design resistance.

Do not use unavailable assessment values to generate misleading graphical utilization colors.

Phase 8.5 is not authorization to implement a new structural design code engine.

## 18. Cross-component selection synchronization

Verify representative selection workflows across:

- OpenGL viewport.
- Matplotlib viewport.
- Model Explorer.
- Properties.
- Structural spreadsheets.
- Load spreadsheets.
- Applicable result spreadsheets.

Exercise:

- Node selection.
- Member selection.
- Load-record selection.
- Selection clearing.
- Applicable multi-selection.
- Selection after model edits.
- Selection after entity deletion.
- Selection after sorting.
- Selection after filtering.
- Selection after renderer switching.
- Selection after workspace switching.
- Selection after project switching.

Use stable source identifiers.

Do not allow graphical array indices, sorted row positions, or temporary filtered row positions to replace permanent entity identities.

Preserve Copy Detail functionality.

Verify that deleting a selected entity clears or updates the corresponding selection safely.

## 19. OpenGL and Matplotlib switching integration

Preserve the accepted Phase 8 renderer behavior.

Verify representative switching between:

- OpenGL and Matplotlib.
- Model and Loads.
- Applicable Results visualization.
- Wireframe and shaded modes.
- Orthographic and perspective projection.
- Normal and expanded viewport.

Confirm preservation of applicable:

- Current project.
- Current model geometry.
- Active scenario.
- Current results.
- Selection.
- Visibility settings.
- Member colors.
- Transparency.
- Grid.
- Axes.
- Informational overlays.
- Camera orientation and framing.

Preserve the documented approximate camera transfer between backends.

Do not reopen the entire Phase 8 implementation solely to achieve pixel-identical camera transfer.

Correct only demonstrated functional integration defects.

## 20. Renderer cache invalidation and lifecycle

Verify that the OpenGL performance improvements remain correct when application data changes.

Exercise representative:

- Structural model edits.
- Load edits.
- Scenario changes.
- Result-component changes.
- Analysis reruns.
- Project switching.
- Renderer switching.
- Application shutdown.

Confirm that cached graphical data is reused only while valid.

Verify that obsolete geometry, load glyphs, result diagrams, and selection highlights are removed when their authoritative data changes.

Preserve efficient camera interaction.

Do not rebuild the complete structural scene for ordinary camera movement.

Do not rerun structural analysis for presentation-only changes.

Investigate performance only where a confirmed integration regression exists.

Do not repeat the entire Phase 8 performance study unnecessarily.

## 21. Project save, reopen, and isolation

Exercise representative disposable project workflows involving:

- New Project.
- Open Project.
- Save.
- Save As.
- Reopen Current Database.
- Save, Discard, and Cancel where applicable.

Verify a representative Project A to Project B to Project A sequence.

Project A and Project B must have distinguishable model or metadata characteristics.

Confirm that each project maintains its correct:

- Project identity.
- Model data.
- Materials and sections.
- Load definitions.
- Combination definitions.
- Model revision.
- Analysis revision.
- Scenario state.
- Selection.
- Applicable project preferences.
- Renderer geometry.
- Result provenance.

Do not allow one project's cached data to appear in another project.

Reuse the previously verified A/B/A evidence where applicable.

Perform targeted verification of the cumulative renderer and editor integration.

## 22. Application settings and preference persistence

Verify representative application and project settings behavior.

Include applicable:

- Renderer preference.
- Model View Settings.
- Results View Settings.
- Preview.
- Apply.
- Cancel.
- Set Default.
- Workspace layout.
- Dock visibility.
- Camera preferences.
- Display settings.

Confirm that preview operations do not prematurely persist settings.

Confirm that cancellation restores the previously committed state.

Confirm that application defaults do not overwrite deliberate project-specific or user-specific preferences.

Preserve the OpenGL default for supported Model and Loads workspaces.

Preserve explicit Matplotlib preferences.

Preserve safe Matplotlib fallback.

Do not reset the user's complete application settings as a routine verification method.

Use isolated or cloned settings for controlled tests.

## 23. Existing calculation report integration

Verify the current calculation report functionality.

This is an integration audit, not the comprehensive Phase 10 report redesign.

Exercise representative report generation using a disposable output destination.

Verify that the report uses the correct:

- Current project identity.
- Current model revision.
- Current analysis revision.
- Model metadata.
- Load scenarios.
- Combination definitions.
- Applicable analytical results.
- Units.
- Validation information.
- Academic assessment limitations.
- Existing assumptions and warnings.

Verify existing report behavior when results are stale or unavailable.

Preserve the existing report-generation functions.

Preserve protected-destination checks.

Do not overwrite either protected user-generated PDF.

Do not introduce unrelated report layout improvements during Phase 8.5.

Record any genuine Phase 10 requirements separately.

## 24. CSV and image export integration

Verify representative existing export workflows.

Include applicable:

- Structural model CSV.
- Load CSV.
- Member force CSV.
- Reaction CSV.
- Displacement CSV.
- Result envelope CSV.
- Validation CSV.
- Academic assessment CSV.
- Current viewport PNG.

Confirm that exported data belongs to the correct current project and applicable scenario.

Verify:

- Stable identifiers.
- Correct units.
- Correct numerical values.
- Correct provenance.
- Correct result revision.
- Existing numerical precision.
- Applicable stale-result rejection.
- Existing cancellation behavior.
- Protected-destination handling.

For live OpenGL image export, verify that the image represents the intended current graphical state.

Do not overwrite protected user-generated CSV files.

Use temporary output destinations.

Do not repeat previously accepted exhaustive export verification unless affected by actual source changes.

## 25. Validation and benchmark integration

Preserve the existing independent validation and benchmark infrastructure.

Verify representative access to the existing:

- Cantilever benchmark.
- Simply supported benchmark.
- Portal frame benchmark.
- Applicable structural validation diagnostics.
- Existing equilibrium checks.
- Existing numerical error and tolerance reporting.

Confirm that the Validation workspace continues to function after Phase 8 changes.

Verify that benchmark and validation information is not incorrectly replaced by the current reference bridge results.

Preserve the distinction between:

- Numerical verification.
- Equilibrium checks.
- Model validity.
- Engineering assumptions.
- Professional structural design certification.

Do not change benchmark expected values merely to obtain passing results.

Do not repeat every previously accepted numerical benchmark unnecessarily.

## 26. Preserve Phase 7 interface and interaction behavior

Verify representative integration of the accepted Phase 7 interface.

Preserve:

- File dropdown.
- Compact Quick Access toolbar.
- Calculation Report command.
- Seven regular ribbon categories.
- Ribbon group separators.
- Compact ribbon dimensions.
- Full-width ribbon.
- Properties on the left.
- Model Explorer on the right.
- Matching workspace outlines.
- Five workspace tabs.
- Dock recovery.
- Reset Workspace Layout.
- Existing spreadsheet controls.
- Existing keyboard-focus behavior.
- Fixed screen-space informational overlays.

Verify representative:

- Workspace switching.
- Ribbon collapse and expansion.
- Dock hiding and restoration.
- Expanded viewer.
- Fullscreen.
- Keyboard shortcuts.
- Text-field editing.
- Spreadsheet editing.
- Modal dialog interaction.

Do not reopen Phase 7 for cosmetic redesign.

Correct only demonstrated integration regressions.

## 27. Defect prioritization and correction rules

Classify confirmed defects using appropriate severity.

### Critical

Examples:

- Application crash.
- Project data corruption.
- Incorrect analytical results caused by integration.
- Wrong-project result publication.
- Stale results presented as current.
- Destructive overwrite of protected files.

Correct critical defects before acceptance.

### High priority

Examples:

- Essential workflow failure.
- Incorrect entity selection.
- Incorrect renderer geometry after model editing.
- Incorrect load or result scenario visualization.
- Failed project persistence.
- Broken fallback behavior.
- Essential report or export failure.

Correct high-priority defects before acceptance.

### Medium priority

Examples:

- Recoverable workflow inconsistency.
- Significant usability regression.
- Reproducible but noncritical performance regression.

Correct when necessary for the required academic workflow and deadline.

### Low priority

Examples:

- Minor visual inconsistencies.
- Optional appearance improvements.
- Small renderer-specific presentation differences.

Document and defer when appropriate.

Do not expand Phase 8.5 into unrelated cosmetic development.

For every correction, record the confirmed defect, root cause, affected files, implementation reason, and regression evidence.

## 28. Targeted automated regression testing

Preserve the accepted 228-test baseline.

Add focused regression tests only where new defects or previously unverified integration boundaries justify them.

Potential coverage includes:

- Model edit to renderer update.
- Load edit to graphical update.
- Analysis invalidation.
- Presentation-only changes preserving valid results.
- Failed analysis publication.
- Selection after entity deletion.
- Selection after sorting and filtering.
- Renderer cache invalidation.
- Project isolation.
- Settings transaction rollback.
- Current report provenance.
- Current export provenance.
- Protected-destination handling.

Do not add redundant tests solely to increase the test count.

Do not weaken existing tests.

Run focused tests during implementation.

Run the complete automated test suite after final source changes.

If no application or test changes are necessary, determine whether existing full-suite evidence remains applicable and perform an appropriate final integration regression.

Report:

- Total tests.
- Passed tests.
- Failures.
- Errors.
- Skips.
- Execution duration.
- New regression tests, if any.

## 29. Targeted native Windows verification

Perform controlled native Windows verification using the actual application entry point.

Use the supported existing Windows environment.

Prioritize representative full workflows at the normal operating display scale.

Reuse valid previous 100%, 125%, 150%, and 200% display-scaling evidence where unaffected.

If changes affect high-DPI picking, viewport sizing, renderer coordinates, or interface layout, repeat the relevant checks at all four scaling levels.

Do not repeat the entire Phase 7 or Phase 8 native verification matrix unnecessarily.

Complete representative integrated workflows covering:

1. Application launch.
2. OpenGL default Model workspace.
3. Disposable model editing.
4. Renderer geometry update.
5. Load editing.
6. Correct load visualization.
7. Analysis invalidation.
8. Analysis execution.
9. Current result visualization.
10. Renderer switching.
11. Selection synchronization.
12. Project save and reopen.
13. Project isolation.
14. Existing report generation.
15. Representative CSV export.
16. Current viewport image export.
17. Application shutdown.

Record actual evidence.

Distinguish controlled native verification from human-operated verification.

## 30. Numerical preservation and evidence reuse

The previously accepted analytical evidence includes:

- 23,305,785 exact numerical comparisons.
- 35 scenarios.

Verify whether the relevant:

- Solver files.
- Recovery files.
- Model inputs.
- Load configuration.
- Combination definitions.
- Benchmark implementation.
- Analytical configuration.
- Dependency pins.

Remain unchanged from the accepted baseline.

If unchanged, reuse the existing numerical evidence.

Do not unnecessarily repeat millions of numerical comparisons for integration or presentation-only changes.

If analytical code or inputs must change because of a confirmed defect:

- Document the exact defect.
- Explain why the change is necessary.
- Identify affected calculations.
- Perform appropriate affected numerical regression.
- Preserve independent verification expectations.
- Report the actual numerical consequences.

Do not modify analytical code speculatively.

Do not claim numerical preservation without checking the relevant source and input differences.

## 31. Evidence and screenshot requirements

Preserve all previous valid verification evidence.

Store new representative integration captures in:

`verification/phase8_5_integration_captures/`

Capture only useful evidence demonstrating applicable:

- Model editing and updated renderer geometry.
- Load editing and updated load glyphs.
- Current result visualization after analysis.
- Stale-result rejection.
- Selection synchronization.
- Project save and reopen.
- Correct project isolation.
- Representative report or export workflow.
- OpenGL and Matplotlib switching.

Avoid excessive screenshot duplication.

Inspect actual generated captures.

Do not claim visual acceptance solely because screenshot files exist.

Record the relevant workflow, project, scenario, renderer, and display scaling.

## 32. Protect existing user-generated files

Preserve:

- The modified user-generated calculation PDF.
- The distinct protected backup calculation PDF.
- All three user-generated CSV files.
- Existing trial logs.
- All earlier verified archives.
- The Phase 8 partial archive.
- The Phase 8 verified archive.

Record or verify existing hashes as appropriate.

Do not:

- Overwrite protected files.
- Delete protected files.
- Revert protected files.
- Stage protected user-generated outputs.
- Include protected user-generated outputs in the distribution archive.
- Perform destructive Git reset or cleanup.
- Restore an older archive over the active repository.

Use disposable projects and temporary output destinations for verification.

## 33. Human-operated verification checklist

Maintain a concise human-operated checklist for the user's actual application environment.

Include:

- Launching the application through the normal launcher.
- Confirming OpenGL is active.
- Rotating, panning, and zooming the bridge.
- Selecting nodes and members.
- Switching between Model and Loads.
- Switching load cases.
- Inspecting result diagrams.
- Switching to Matplotlib.
- Switching back to OpenGL.
- Checking the saved workspace layout.
- Generating a temporary report or image export.

Do not claim that the user's personal launcher, graphics configuration, monitor setup, or physical mouse interaction has been verified unless the user actually performs the checks.

Human-operated review may remain separately pending after bounded software acceptance.

Do not use that distinction to conceal a known functional defect.

## 34. Phase 9 readiness assessment

After completing the integration audit, assess whether the existing application is ready for Phase 9.

Inspect the existing interfaces and authoritative data required for:

- Member identity.
- Member connectivity.
- Member length.
- Member local axes.
- Material assignments.
- Section assignments.
- Member station results.
- Six internal force components.
- Recovered member displacement.
- Governing scenarios.
- Result envelopes.
- Academic assessment applicability.
- Material takeoff inputs.
- Existing report and export infrastructure.

Record any actual integration blocker that would prevent Phase 9 implementation.

Do not implement the comprehensive Phase 9 Member Detail Report or Material Take-Off workspace yet.

Do not prematurely create new analytical methods or report features.

The readiness assessment should identify reusable existing infrastructure, not duplicate the next phase's implementation.

## 35. Maintain recoverable progress

The Codex session may be interrupted by usage limits.

Maintain recoverable progress throughout Phase 8.5.

Use coherent checkpoints:

### Phase 8.5A — Baseline and targeted audit

- Repository inspection.
- Evidence applicability assessment.
- Integration verification matrix.
- Identification of priority workflows.

### Phase 8.5B — Integrated workflow verification

- Model editing.
- Load editing.
- Analysis.
- Results.
- Selection.
- Renderer integration.
- Project persistence.

### Phase 8.5C — Confirmed defect corrections

- Reproduction.
- Root-cause identification.
- Minimal source corrections.
- Focused regression tests.

### Phase 8.5D — Final acceptance

- Final regression.
- Native verification.
- Numerical preservation.
- Documentation.
- Phase 9 readiness.
- Cumulative packaging.

At meaningful checkpoints, record:

- Last completed task.
- Actual files changed.
- Tests completed.
- Evidence generated.
- Remaining requirements.
- Known blockers.
- Next specific action.
- Latest local Git checkpoint.

Create appropriate local commits at coherent implementation boundaries.

If interrupted, resume from the actual repository state.

Do not restart completed work.

## 36. Update project documentation

Save the complete authorized Phase 8.5 instruction in:

`documentation/phase_instructions/PHASE_8_5_INTEGRATION_AUDIT.md`

Create or update:

- `verification/PHASE_8_5_INTEGRATION_MATRIX.md`
- `verification/PHASE_8_5_FINAL_ACCEPTANCE.md`
- `verification/PHASE_8_5_TESTS.txt`
- `verification/PHASE_8_5_NATIVE.txt`
- `documentation/SCREENSHOT_DEFECT_REGISTER.md`
- `documentation/RENDERER_PARITY_MATRIX.md`, if affected.
- `DEVELOPMENT_PROGRESS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `VERIFICATION.md`
- `CHANGELOG.md`

Record:

- Existing evidence reused.
- Actual integration workflows exercised.
- Confirmed defects.
- Corrections implemented.
- Actual source files changed.
- New regression tests.
- Native verification.
- Numerical preservation.
- Remaining limitations.
- Human-operated verification requirements.
- Phase 9 readiness.

Do not create excessive duplicate documentation.

## 37. Phase 8.5 acceptance requirements

Phase 8.5 may receive bounded software acceptance when:

- The cumulative application launches correctly.
- OpenGL default behavior remains functional.
- Matplotlib fallback remains functional.
- Model edits propagate to applicable application components.
- Invalid edits preserve transactional integrity.
- Load edits propagate correctly.
- Analysis invalidation functions correctly.
- Successful analysis publishes current results.
- Failed analysis does not publish invalid results.
- Both renderers consume authoritative current data.
- Selection remains synchronized.
- Renderer caches invalidate appropriately.
- Project persistence functions correctly.
- Project isolation remains intact.
- Settings transactions remain functional.
- Existing report generation remains functional.
- Representative exports remain functional.
- Protected destinations remain protected.
- Existing validation infrastructure remains functional.
- Academic assessment limitations remain preserved.
- Accepted Phase 7 interface functionality remains intact.
- Automated regression requirements pass.
- Applicable native Windows verification passes.
- Numerical evidence remains valid or is appropriately reverified.
- Protected user-generated files remain intact.
- No unresolved critical or high-priority integration defect remains.
- Phase 9 implementation readiness is established.

Do not indefinitely delay acceptance for minor cosmetic issues.

Do not claim that every possible application state has been exhaustively verified.

If a required acceptance gate remains blocked, retain an appropriate partial acceptance status.

## 38. Scope boundaries and deadline

The final project delivery target remains December 2, 2026, Philippine time.

Phase 8.5 must remain a focused integration audit.

Prioritize:

1. Data integrity.
2. Correct project and result provenance.
3. Stale-result protection.
4. Functional integration.
5. Renderer stability.
6. Essential workflow reliability.
7. Phase 9 readiness.
8. Cumulative packaging.

Avoid:

- Repeating the entire Phase 4.5 numerical audit.
- Repeating the entire Phase 7 interface audit.
- Repeating the entire Phase 8 renderer audit.
- Unnecessary application-wide refactoring.
- Unrelated interface redesign.
- Speculative performance optimization.
- Unnecessary dependency changes.
- Reimplementing working functionality.
- Excessive documentation.
- Unrelated advanced engineering features.

The following remain assigned to later phases:

- Phase 9: Comprehensive Member Detail Report and Material Take-Off.
- Phase 10: Comprehensive calculation reports and vector engineering drawings.
- Phase 11: A1 presentation poster, user manual, and installation documentation.
- Phase 12: Final integration, delivery verification, and submission packaging.

Do not start Phase 9 without explicit authorization.

## 39. Final local checkpoint and cumulative package

After successful Phase 8.5 acceptance, create the final local commit on:

`phase-8-5-integration-audit`

Produce the cumulative verified archive:

`C:\Projects\Forth_Bridge_Phase8_5_Verified.zip`

The archive must include all cumulative accepted implementation files from Phase 0 through Phase 8.5.

Include:

- Required application source files.
- Structural solver.
- Renderer implementation.
- Required model data.
- Nested model-data directories.
- Required SVG assets.
- Dependency specifications.
- Launch scripts.
- Automated tests.
- Existing report and export functionality.
- Project documentation.
- Existing acceptance records.
- Phase 8.5 integration matrix.
- Phase 8.5 acceptance record.
- Applicable verification logs.
- Applicable screenshot evidence.

Exclude:

- Virtual environments.
- Temporary files.
- Caches.
- Disposable verification projects.
- Protected user-generated outputs.
- Unnecessary trial logs.
- Previous ZIP archives.

Preserve the Phase 8 verified archive and all earlier recovery archives.

Verify:

- ZIP integrity.
- Complete file inventory.
- Required application source files.
- Required model-data directories.
- Required SVG assets.
- Payload hashes.
- Archive SHA-256.

If acceptance remains incomplete, produce an appropriately labeled partial archive.

Do not label incomplete implementation as verified.

Do not push or merge.

## 40. Required completion report

Return a concise but complete report containing:

1. Final Phase 8.5 acceptance status.
2. Starting and final Git checkpoints.
3. Actual repository state.
4. Integration workflows exercised.
5. Previously verified evidence reused.
6. Confirmed defects reproduced.
7. Defect severity classifications.
8. Root causes.
9. Corrections implemented.
10. Actual application source files changed.
11. Reasons for each material source change.
12. Model editing integration results.
13. Load editing integration results.
14. Analysis and stale-result protection results.
15. Renderer integration results.
16. Selection synchronization results.
17. Project persistence and isolation results.
18. Settings integration results.
19. Existing report verification.
20. Existing export verification.
21. Validation and benchmark integration.
22. Academic assessment preservation.
23. New regression tests, if any.
24. Complete automated test results.
25. Native Windows verification results.
26. Numerical preservation status.
27. Protected-file preservation.
28. Remaining limitations.
29. Remaining human-operated verification requirements.
30. Phase 9 readiness.
31. Final local branch and commit.
32. Final cumulative archive path.
33. ZIP inventory and payload hash verification.
34. Archive SHA-256.

Clearly distinguish:

- Implemented.
- Automatically verified.
- Controlled native Windows verified.
- Previously verified and still applicable.
- Human-operated verified.
- Deferred.
- Unsupported.
- Blocked.

Do not fabricate defects, implementation changes, or verification results.

## 41. Final implementation instruction

Proceed with the authorized Phase 8.5 targeted integration audit.

Inspect the actual cumulative implementation.

Reuse valid existing verification evidence.

Exercise the remaining high-priority integration workflows.

Correct confirmed defects directly in the actual application files.

Do not provide only recommendations, pseudocode, or an audit plan.

Do not unnecessarily change or alter any existing function unless absolutely necessary.

If no source correction is required for a workflow, preserve the existing implementation.

Complete applicable regression testing, native verification, documentation, local checkpoints, and cumulative packaging.

Maintain recoverable progress.

Maintain the December 2 delivery target.

Do not push, merge, or begin Phase 9 without explicit authorization.

Preserve what works.

Fix what is incorrect.

Add what is missing.

Improve what is necessary.

Verify everything affected.

Proceed with Phase 8.5 now.