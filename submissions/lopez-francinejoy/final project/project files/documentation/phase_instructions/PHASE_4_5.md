# PHASE 4.5 — COMPREHENSIVE SOFTWARE AUDIT, BUG DETECTION, AND STABILIZATION

## 1. Authorization

Before beginning Phase 5, conduct a comprehensive audit of the entire existing Forth Bridge Structural Software application.

Act as a senior software quality assurance engineer, Python developer, computational numerical analysis reviewer, GUI tester, and academic structural analysis software verification engineer.

Your objective is to identify, reproduce, investigate, correct, and independently verify existing software defects.

Do not assume that the application is free from bugs simply because all existing automated tests pass.

This is an actual implementation and verification task, not merely a code review or recommendation task.

Directly correct confirmed defects in the actual project files.

The application remains an academic structural analysis tool and must not be represented as certified real-world engineering software.

## 2. Development baseline

Repository:

`C:\Projects\Forth_Bridge_Project`

Current branch:

`phase-4-loads-and-combinations`

Expected baseline commit:

`3e1d838`

Resolve and record the complete commit hash.

Create a new development branch:

`phase-4.5-comprehensive-audit`

Use the existing isolated Python environment:

`C:\Projects\Forth_Bridge_Project\.venv\Scripts\python.exe`

Expected baseline:

- 185 passing automated tests.
- Zero test failures, errors, or skips.
- 548 independent benchmark response checks.
- 861 nodes.
- 2,008 members.
- 16 supports.
- 14 section definitions.
- Nine default basic load cases.
- 30 default combination definitions.
- 26 combinations executed by default.
- 35 default analysis scenarios.
- All 30 combinations computationally executable.
- 2,666,982 numerical components previously matched against Phase 3.
- Maximum reported global force residual of 2.5204 × 10⁻⁸ kN.
- Maximum reported origin moment component residual of 1.6270 × 10⁻⁵ kN·m.
- Existing Phase 4 cumulative archive containing 183 files.

Verify the actual baseline before modifying anything.

Do not push, merge, or begin Phase 5.

## 3. Permanent development restrictions

Follow all existing project governance instructions.

Preserve what works.

Fix what is incorrect.

Add only what is necessary to correct confirmed defects.

Do not unnecessarily modify working functions, classes, interfaces, algorithms, or file structures.

Do not perform broad stylistic refactoring.

Do not replace the existing solver or GUI architecture without a demonstrated necessity and separate authorization.

Preserve:

- Original bridge geometry.
- Original connectivity.
- Existing engineering databases.
- Existing support assumptions.
- Existing load assumptions.
- Existing default combination factors.
- Existing project persistence.
- Existing public function interfaces wherever practical.
- Existing dependency pins.
- Existing historical verification records.
- Existing Matplotlib and OpenGL functionality.
- Existing provisional torsional convention.

Do not invent engineering parameters or claim regulatory compliance.

Do not weaken tests to obtain passing results.

Do not suppress exceptions merely to conceal defects.

Do not introduce placeholder implementations or fabricated verification evidence.

Do not implement unrelated future-phase features.

## 4. Governance, recovery, and backup

Read:

- `AGENTS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `VERIFICATION.md`
- `DEVELOPMENT_PROGRESS.md`
- `PROJECT_REQUIREMENTS.md`
- `RENDERER_REQUIREMENTS.md`
- `CHANGELOG.md`
- All applicable previous phase instructions.
- Phase 4 implementation and verification reports.
- Existing project documentation.
- Existing user and installation guides.

Save this instruction as:

`documentation/phase_instructions/PHASE_4_5.md`

Create a protected preimplementation backup outside the repository.

Verify its integrity and record its checksum.

Preserve all earlier backups and archives.

Maintain `DEVELOPMENT_PROGRESS.md` after every significant audit and implementation milestone.

Record confirmed defects, completed corrections, modified files, executed tests, pending work, and the exact next step.

Maintain recoverable local checkpoints.

If interrupted, resume from the actual working tree and saved progress record.

## 5. Establish the audit inventory

Inspect the complete repository.

Identify all:

- Python source files.
- Application entry points.
- Solver modules.
- Model database modules.
- Load generators.
- Results recovery modules.
- GUI classes.
- Renderer implementations.
- Reporting modules.
- Export functions.
- Configuration files.
- Project persistence modules.
- Test modules.
- Installation scripts.
- Required assets.
- Historical and compatibility modules.

Determine which files are actively used, optional, historical, or obsolete.

Do not delete files merely because they appear unused.

Record the actual application architecture and important dependencies between modules.

Create a comprehensive audit checklist covering every existing supported application feature.

## 6. Static source code audit

Inspect all active Python source files.

Use available static analysis tools where appropriate.

Do not add unnecessary permanent runtime dependencies.

Check for:

- Syntax errors.
- Import errors.
- Undefined variables.
- Incorrect function arguments.
- Incorrect return values.
- Invalid attribute references.
- Uninitialized variables.
- Incorrect conditional logic.
- Unreachable code.
- Accidental variable shadowing.
- Mutable default arguments.
- Unsafe shared state.
- Incorrect indexing.
- Off-by-one errors.
- Inconsistent array dimensions.
- Incorrect data types.
- Invalid dictionary access.
- Division by zero.
- Nonfinite numeric values.
- Improper exception handling.
- Silently swallowed exceptions.
- Resource leaks.
- Incorrect file paths.
- Hardcoded project paths.
- Circular imports.
- Compatibility problems.
- Incorrect assumptions about active project identity.

Distinguish actual defects from harmless coding-style differences.

Do not automatically modify every linter warning.

## 7. Solver correctness audit

Review the existing supported 3D frame solver.

Investigate:

- Degree-of-freedom indexing.
- Local stiffness matrices.
- Coordinate transformations.
- Global stiffness assembly.
- Boundary conditions.
- Support restraints.
- Load-vector assembly.
- Numerical conditioning.
- Singular systems.
- Mechanisms and instability.
- Displacement recovery.
- Rotation recovery.
- Reaction recovery.
- Member end-force recovery.
- Existing member station-force recovery.
- Global force equilibrium.
- Global moment equilibrium.
- Joint equilibrium.
- Signed load superposition.
- Thermal response.
- Torsional response.
- Solver cache dependencies.
- Failed-analysis handling.

Preserve the previously verified solver formulations unless a confirmed computational defect is demonstrated.

Preserve the provisional torsional convention:

`J_effective = Iy + Iz`

Do not change physical assumptions without separate authorization.

Run the existing independent benchmark suite.

Investigate any unexpected discrepancy.

Add targeted independent tests for newly discovered computational defects.

Do not use equilibrium alone as proof of numerical correctness.

## 8. Model database and validation audit

Investigate the active model databases and validation mechanisms.

Check:

- Unique node identifiers.
- Unique member identifiers.
- Valid connectivity.
- Duplicate records.
- Coincident nodes.
- Disconnected nodes.
- Zero-length members.
- Invalid section references.
- Invalid material references.
- Invalid support references.
- Invalid engineering properties.
- Nonfinite coordinates.
- Invalid support restraint values.
- Coordinate transformations.
- Coordinate round trips.
- Individual member assignments.
- Bulk assignments.
- Referenced-record deletion protection.
- Invalid project configurations.
- Legacy project compatibility.

Use temporary model copies for destructive tests.

Do not modify the original bridge geometry or engineering databases.

Verify that invalid models produce understandable diagnostics rather than uncontrolled crashes.

## 9. Model editor and project management audit

Exercise the existing model editor.

Test:

- Node creation, editing, and deletion.
- Member creation, editing, and deletion.
- Support creation, editing, and deletion.
- Section creation, editing, and deletion.
- Material creation, editing, and deletion.
- Individual assignments.
- Bulk assignments.
- Search and filtering.
- Selection previews.
- Referenced-record deletion protection.

Exercise:

- New.
- Open.
- Save.
- Save As.
- Save/Discard/Cancel.
- Unsaved-change protection.
- Recoverable save failures.
- Invalid project opening.
- Missing project files.
- Read-only project locations.
- Project paths containing spaces and Unicode characters.
- Repeated project switching.
- Reopening the original bridge.
- Reopening edited projects.

Verify that failed operations preserve the previously valid project and its data.

Verify that a new unrelated project does not automatically receive Forth Bridge-specific loading.

Verify that analytical edits invalidate stale results.

Verify that purely visual changes do not unnecessarily invalidate analytical results.

## 10. Load-generation audit

Review all nine existing basic load cases:

- C1 Self-weight.
- C2 Deck dead.
- C3 Railway live.
- C4 Point.
- C5 Wind X.
- C6 Wind Z.
- C7 Seismic X.
- C8 Seismic Z.
- C9 Temperature.

Verify the computational implementation against the documented academic assumptions.

Check:

- Input parameter forwarding.
- Units.
- Directions.
- Application locations.
- Individual member properties.
- Loaded member selection.
- Load distribution.
- Equivalent element loads.
- Equivalent nodal loads.
- Resultant forces.
- Resultant moments.
- Zero-load behavior.
- Invalid input handling.
- Parameter persistence.
- Repeated generation.
- Duplicate loading.
- Cache invalidation.

Preserve the Phase 4 C1–C9 conclusions unless new evidence demonstrates a defect.

Do not reinterpret provisional wind, seismic, railway, or thermal assumptions as verified real-world loading.

Do not arbitrarily redistribute loads to improve visualization.

## 11. Manual load assignment audit

Exercise the existing Phase 4 manual load capabilities:

- Nodal forces.
- Nodal moments.
- Member point loads.
- Uniformly distributed member loads.

Test:

- Creation.
- Editing.
- Deletion.
- Case assignment.
- Valid and invalid targets.
- Positive and negative magnitudes.
- Zero magnitudes.
- Valid and invalid application positions.
- Point loads at supported boundary positions.
- Duplicate assignment handling.
- Project persistence.
- Save As isolation.
- Referenced-node and member deletion.
- Analysis invalidation.
- Correct equivalent-load generation.
- Correct displayed load positions.
- Correct reported load magnitudes.

Verify that duplicate validation does not incorrectly reject distinct legitimate loads.

Verify that deleting a referenced node or member cannot silently leave invalid manual load records.

Verify that manually assigned loads remain distinct from generated bridge loads.

## 12. Load combination audit

Inspect all 30 default combination definitions and the existing custom combination functionality.

Test:

- Combination creation.
- Factor editing.
- Signed factors.
- Zero factors.
- Invalid factors.
- Invalid case references.
- Duplicate identifiers.
- Combination deletion.
- Execution selection.
- Empty execution selection.
- Project persistence.
- Save As isolation.
- Cache invalidation.
- Combination result identity.
- Stale-result handling.
- Repeated execution.

Verify the default execution of 26 combinations.

Separately verify the four thermal combinations without changing the default execution scope.

Verify that negative combination factors correctly reverse the supported load visualization.

Verify that exact member point-load positions are preserved in the combination viewer.

Do not change provisional NSCP-style factors without separate authorization.

## 13. Existing results-system audit

Audit the currently implemented result functionality.

Check:

- Nodal translations.
- Nodal rotations.
- Member end forces.
- Existing station forces.
- Support reactions.
- Existing torsional results.
- Existing deflection displays.
- Existing force diagrams.
- Existing envelope functions, where present.
- Result table values.
- Case and combination selection.
- Units.
- Sign conventions.
- Result identification.
- Stale-result handling.

Verify that displayed and exported values correspond to the active analysis.

Investigate any discrepancy between solver results, GUI tables, diagrams, and reports.

Correct confirmed defects in existing functionality.

Do not implement the full Phase 5 results expansion during this audit.

Record missing future Phase 5 capabilities separately from existing software defects.

## 14. Comprehensive GUI functionality audit

Launch the actual Windows application.

Inventory every existing:

- Tab.
- Menu.
- Toolbar.
- Button.
- Dialog.
- Checkbox.
- Dropdown.
- Input field.
- Slider.
- Table.
- Context menu.
- Keyboard shortcut.
- Settings control.

Exercise all accessible supported functionality.

Check for:

- Nonfunctional controls.
- Incorrect signal connections.
- Incorrect callback arguments.
- Duplicate signal connections.
- Unexpected dialogs.
- Application freezing.
- Invalid control states.
- Incorrect enable/disable behavior.
- Incorrect reset behavior.
- Incorrect default values.
- Inconsistent selections.
- Stale displayed information.
- Unhandled exceptions.
- Unexpected application termination.
- Layout clipping.
- Unreadable labels.
- Incorrect dialog behavior.

Use automated Qt testing where practical.

Do not redesign the entire interface.

The MABE-inspired interface improvements remain assigned to Phase 7.

Identify any GUI behavior that cannot be reliably verified through automated testing.

## 15. Matplotlib renderer audit

Investigate the existing Matplotlib renderer.

Test existing supported:

- Model display.
- Load display.
- Node display.
- Member display.
- Support symbols.
- Assigned colors.
- Visibility controls.
- Grid and axes.
- Zoom.
- Pan.
- Rotation.
- Node selection.
- Member selection.
- View settings.
- Existing result overlays.
- Existing deformed shapes.
- Renderer switching.
- Window resizing.
- Project switching.

Check whether the renderer uses the active analytical model.

Investigate stale geometry, stale selections, incorrect load directions, and incorrect application positions.

Correct confirmed defects in existing supported functionality.

## 16. OpenGL renderer audit

Investigate the existing OpenGL renderer.

Test:

- Context initialization.
- Framebuffer validity.
- Model rendering.
- Load rendering.
- Camera behavior.
- Existing navigation controls.
- Existing selection controls.
- Window resizing.
- Renderer switching.
- Repeated redraw.
- Project switching.
- Application shutdown.
- Resource cleanup.
- Existing high-DPI picking behavior.

Compare the analytical data supplied to Matplotlib and OpenGL.

Verify that both renderers receive consistent model and load information.

Investigate:

- Rendering crashes.
- Blank viewports.
- Incorrect projection.
- Selection offsets.
- Invalid camera states.
- Stale geometry.
- Incorrect arrow positions.
- Incorrect load directions.
- Resource leaks.

Where possible, test display scaling at 100%, 125%, 150%, and 200%.

Clearly distinguish simulated high-DPI tests from actual operating-system display tests.

Correct confirmed stability and correctness defects using minimal changes.

Do not prematurely implement the complete Phase 8 renderer redesign.

Preserve all mandatory Phase 8 requirements.

## 17. Report and export audit

Exercise every existing supported report and export function.

Verify:

- Calculation PDF generation.
- Existing CSV exports.
- Applied-load exports.
- Combination exports.
- Existing member result exports.
- Existing reaction exports.
- Existing displacement exports.
- Existing section and material exports.
- Active-project identity.
- Current analysis identity.
- Correct units.
- Correct signs.
- Correct identifiers.
- Complete records.
- Correct case and combination references.
- Stale-result protection.
- File overwrite behavior.
- Invalid destination handling.
- Unicode paths.
- Missing output directories.

Inspect generated PDFs for:

- Missing content.
- Overlapping text.
- Clipped tables.
- Incorrect page breaks.
- Unreadable figures.
- Incorrect reported values.
- Missing units.
- Incorrect model identity.
- Missing assumption disclosures.

Verify important reported numerical values against the actual active analysis.

Preserve independent benchmark fixtures.

Correct existing reporting defects without prematurely performing the complete Phase 10 report redesign.

## 18. Cache and state-management audit

Investigate all caches and persistent application state.

Include:

- Model data.
- Geometry.
- Section properties.
- Material properties.
- Element stiffness.
- Global stiffness.
- Generated loads.
- Manual loads.
- Load combinations.
- Analysis results.
- Member station results.
- Renderer geometry.
- Selected nodes and members.
- Report data.
- Export data.

Test project switching using an A → B → A sequence.

Use projects with identical identifiers but different properties, loads, or restraints.

Compare switched-project results against fresh-process results.

Verify that changing relevant inputs invalidates the appropriate cached data.

Verify that failed analysis cannot leave previous results incorrectly marked current.

Verify that renderer switching does not alter analytical results.

## 19. Performance and resource audit

Measure actual performance using the existing full bridge model.

Record:

- Application startup time.
- Model loading time.
- Load-generation time.
- Solver execution time.
- Combination execution time.
- Result recovery time.
- Renderer initialization time.
- Report generation time.
- Memory usage where measurable.

Perform bounded repeated-operation tests, including:

- Repeated analysis.
- Repeated project switching.
- Repeated renderer switching.
- Repeated load-case switching.
- Repeated combination switching.
- Repeated report generation.
- Repeated opening and closing of dialogs.

Investigate:

- Progressive memory growth.
- Unreleased resources.
- Orphaned solver processes.
- Excessive recalculation.
- Unnecessary cache invalidation.
- GUI responsiveness.
- Unbounded loops.
- Excessive file creation.
- Abnormal shutdown behavior.

Do not introduce speculative optimizations.

Correct performance problems only when supported by measurements or reproducible evidence.

## 20. Installation and compatibility audit

Verify the existing application environment.

Preserve the existing dependency pins, particularly PyQt6 6.10.2.

Check:

- Python compatibility.
- NumPy compatibility.
- SciPy compatibility.
- Matplotlib compatibility.
- PyQt6 compatibility.
- OpenGL compatibility.
- Optional renderer dependency handling.
- Existing launch scripts.
- Required model files.
- Required application assets.
- Relative file paths.
- Working-directory independence where supported.
- Missing dependency diagnostics.

Test startup from a clean temporary extraction of the cumulative archive where practical.

Do not modify the original environment unnecessarily.

Do not install unapproved system-wide software.

## 21. Edge-case and failure-recovery testing

Create controlled temporary academic test projects.

Test applicable cases involving:

- Empty models.
- Incomplete models.
- Single-member models.
- Invalid connectivity.
- Unsupported restraints.
- Mechanisms.
- Singular stiffness matrices.
- Invalid material properties.
- Invalid section properties.
- Missing files.
- Malformed CSV data.
- Nonfinite inputs.
- Zero loads.
- Negative load factors.
- Invalid point-load positions.
- Deleted load references.
- Failed saves.
- Failed exports.
- Failed analyses.
- Repeated project switching.
- Interrupted or unsuccessful supported operations.

The application must either handle supported cases correctly or reject unsupported cases with clear diagnostics.

Do not treat every rejected invalid input as a software defect.

Do not intentionally corrupt the original bridge project.

## 22. Bug register

Create:

`verification/PHASE_4_5_BUG_REGISTER.csv`

For every confirmed or suspected defect, record:

- Unique bug identifier.
- Component.
- Description.
- Severity.
- Reproduction steps.
- Expected behavior.
- Actual behavior.
- Supporting evidence.
- Root cause.
- Affected files.
- Affected functions.
- Proposed correction.
- Implementation status.
- Regression test.
- Verification result.
- Remaining limitations.

Use severity classifications:

- Critical.
- High.
- Medium.
- Low.

Use status classifications:

- Suspected.
- Reproduced.
- Confirmed.
- Corrected.
- Regression verified.
- Not reproducible.
- False positive.
- Deferred with justification.
- Blocked.

Do not classify suspected problems as confirmed defects without evidence.

## 23. Defect correction protocol

For every confirmed defect:

1. Reproduce the defect.
2. Establish the expected behavior.
3. Identify the root cause.
4. Determine the affected components.
5. Preserve a recoverable checkpoint.
6. Create a targeted regression test where practical.
7. Apply the smallest appropriate correction.
8. Run the targeted test.
9. Run affected integration tests.
10. Run the applicable regression suite.
11. Document the correction and its impact.
12. Update the bug register.

Do not perform unnecessary architectural changes.

Do not change engineering assumptions merely to eliminate a discrepancy.

If a defect requires a substantive physical modeling decision, document the evidence and request separate authorization.

Continue unaffected audit tasks.

## 24. Automated test coverage audit

Inspect all 185 existing automated tests.

Determine which functions and behaviors are currently covered.

Identify important untested paths.

Use available coverage tools where practical without adding unnecessary permanent dependencies.

Prioritize missing tests involving:

- Numerical correctness.
- Data integrity.
- Project persistence.
- Load generation.
- Combination management.
- Cache invalidation.
- Stale-result protection.
- Failure recovery.
- Renderer stability.
- Report correctness.

Do not pursue an arbitrary coverage percentage by adding meaningless tests.

Do not weaken or remove valid existing tests.

Add meaningful independent regression tests for confirmed defects and important previously untested behavior.

## 25. End-to-end application verification

Perform a complete academic application workflow.

Using temporary project copies:

1. Launch the application.
2. Open the original bridge.
3. Inspect the model.
4. Switch between existing renderers.
5. Inspect model properties.
6. Edit a supported model property.
7. Edit a load parameter.
8. Add a supported manual load.
9. Create a custom combination.
10. Select combinations for execution.
11. Run analysis.
12. Inspect available results.
13. Verify that the results correspond to the edited project.
14. Export supported CSV files.
15. Generate the calculation PDF.
16. Save the edited project.
17. Close and reopen the edited project.
18. Rerun analysis.
19. Compare against an independent fresh-process run.
20. Reopen the original bridge.
21. Verify the original baseline remains unchanged.
22. Close the application cleanly.

Record actual evidence.

Distinguish automated interaction from human-operated GUI verification.

## 26. Full numerical regression

After correcting confirmed defects, rerun:

- All 185 existing valid automated tests.
- All newly added tests.
- All 548 existing independent benchmark response checks.
- All 35 default bridge analysis scenarios.
- The separate audit of all 30 combination definitions.

Reproduce the previous 2,666,982-component numerical comparison scope where applicable.

Compare:

- Geometry.
- Connectivity.
- Engineering properties.
- Load vectors.
- Combination factors.
- Displacements.
- Rotations.
- Member end forces.
- Existing station forces.
- Support reactions.
- Global force equilibrium.
- Global moment equilibrium.
- Joint equilibrium.
- Solver diagnostics.

Require exact agreement for unchanged deterministic functionality where practical.

Do not preserve a confirmed incorrect result solely to obtain exact regression agreement.

For every justified numerical change, document:

- Previous result.
- Confirmed defect.
- Independent reference.
- Corrected result.
- Absolute difference.
- Relative difference where meaningful.
- Affected cases and combinations.
- Engineering interpretation.
- Verification evidence.

Investigate every unexplained regression.

## 27. Manual GUI verification checklist

Create a practical human-operated verification checklist.

Include:

- Application startup.
- Every existing application tab.
- Model editing.
- Project persistence.
- Load editing.
- Combination editing.
- Analysis execution.
- Result inspection.
- Matplotlib interaction.
- OpenGL interaction.
- Node and member selection.
- Pan, rotate, and zoom.
- Renderer switching.
- Window resizing.
- Dialog behavior.
- Report generation.
- Export functionality.
- Clean shutdown.

Clearly identify which checks were:

- Automatically verified.
- Manually verified by an actual human.
- Not yet verified.
- Blocked by environment limitations.

Do not claim that automated Qt testing establishes complete human usability verification.

## 28. Separate existing defects from future requirements

Do not classify every missing future feature as a current bug.

Preserve the scope of:

- Phase 5: Complete results recovery and envelopes.
- Phase 6: Steel design checks and utilization ratios.
- Phase 7: MABE-inspired interface and spreadsheets.
- Phase 8: Complete OpenGL renderer parity and graphical improvements.
- Phase 9: Member detail reports and material take-off.
- Phase 10: Complete calculation report and coordinated vector drawings.
- Phase 11: A1 poster and documentation.
- Phase 12: Final integration and packaging.

Record future requirements in the master agenda.

Correct current functionality that is demonstrably defective.

Do not prematurely implement entire later phases.

## 29. Required audit documentation

Create:

- `verification/PHASE_4_5_AUDIT_INVENTORY.md`
- `verification/PHASE_4_5_STATIC_ANALYSIS_REPORT.md`
- `verification/PHASE_4_5_BUG_REGISTER.csv`
- `verification/PHASE_4_5_SOLVER_AUDIT.md`
- `verification/PHASE_4_5_GUI_AUDIT.md`
- `verification/PHASE_4_5_RENDERER_AUDIT.md`
- `verification/PHASE_4_5_REPORT_EXPORT_AUDIT.md`
- `verification/PHASE_4_5_PERFORMANCE_REPORT.md`
- `verification/PHASE_4_5_TEST_COVERAGE_REPORT.md`
- `verification/PHASE_4_5_TEST_RESULTS.txt`
- `verification/PHASE_4_5_ANALYSIS_COMPARISON.md`
- `verification/PHASE_4_5_END_TO_END_VERIFICATION.md`
- `verification/PHASE_4_5_MANUAL_GUI_CHECKLIST.md`
- `verification/PHASE_4_5_CHANGED_FILES.md`
- `verification/PHASE_4_5_IMPLEMENTATION_REPORT.md`
- `verification/PHASE_4_5_CHECKSUMS.txt`

Equivalent consolidated files are acceptable if all required evidence remains clearly identifiable.

Update all applicable governance documents.

Record every changed file and function, the reason for modification, previous behavior, corrected behavior, and verification evidence.

## 30. Acceptance criteria

Phase 4.5 may be accepted for automated software verification only when:

- All active source modules have been audited.
- All existing supported application features have been inventoried.
- Important existing functionality has been exercised.
- Confirmed defects have been documented.
- All known critical software defects have been resolved.
- All known high-severity software defects have been resolved or explicitly blocked with justification.
- Corrected defects have appropriate regression evidence.
- All 185 existing valid tests pass.
- All new regression tests pass.
- All 548 existing independent benchmark checks pass.
- All 35 default analysis scenarios satisfy applicable equilibrium criteria.
- All 30 default combination definitions remain computationally executable.
- No unexplained numerical regression remains.
- Project persistence and isolation remain functional.
- Existing renderers remain functional.
- Existing report and export functionality remains operational.
- Original bridge data remains protected.
- No unauthorized engineering assumptions have been changed.
- Remaining manual verification and physical validation limitations are disclosed.
- All audit and recovery documentation is complete.

Do not claim that the software is guaranteed to contain no bugs.

Report the actual scope and limitations of the audit.

If critical or high-severity blockers remain, do not declare unconditional acceptance.

## 31. Local commit and cumulative archive

Inspect the complete Git diff.

Verify that all modifications are necessary and related to confirmed defects or authorized verification work.

Verify that no unnecessary dependencies, virtual environments, caches, credentials, or temporary projects are tracked.

Create an appropriate local commit, preferably:

`Complete comprehensive software audit and stabilize verified functionality`

Create:

`C:\Projects\Forth_Bridge_Phase4_5_Verified.zip`

Verify archive integrity and record its SHA-256 checksum.

Preserve all previous backups.

If the audit remains materially incomplete, create an accurately labeled partial checkpoint and archive instead.

Do not push or merge.

## 32. Required final audit report

Provide a comprehensive final report containing:

- Phase 4.5 completion status.
- Repository path.
- Active branch.
- Starting baseline commit.
- Final local commit.
- Working tree status.
- Number of source files audited.
- Number of application features audited.
- Static analysis findings.
- Number of suspected defects.
- Number of confirmed defects.
- Number of critical defects.
- Number of high-severity defects.
- Number of medium-severity defects.
- Number of low-severity defects.
- Number of corrected defects.
- Number of regression-verified corrections.
- Number of unresolved defects.
- Detailed defect descriptions.
- Root causes.
- Files and functions modified.
- Previous and corrected behavior.
- Existing tests preserved.
- New tests added.
- Complete automated test results.
- Independent benchmark results.
- Full bridge numerical comparison.
- Global and joint equilibrium results.
- GUI verification results.
- Matplotlib verification results.
- OpenGL verification results.
- Project persistence verification.
- Load and combination verification.
- Report and export verification.
- Performance findings.
- End-to-end verification results.
- Remaining manual GUI verification.
- Remaining engineering validation limitations.
- Deferred future-phase requirements.
- Protected backup location.
- Cumulative archive location.
- Archive checksum.
- Whether Phase 5 is ready for separate authorization.

Provide actual evidence and file paths.

Do not invent defects, test results, or completion statistics.

If no defects are found in a component, report the tests performed and the limits of that conclusion.

## 33. Execution instruction

Proceed with the comprehensive audit now.

Inspect the actual code and application.

Reproduce suspected problems before modifying functions.

Directly implement necessary corrections in the project files.

Test and verify every affected component.

Maintain recoverable progress throughout the audit.

Do not stop after providing recommendations.

Do not unnecessarily alter working functionality.

Do not begin Phase 5.

END OF PHASE 4.5 INSTRUCTIONS.