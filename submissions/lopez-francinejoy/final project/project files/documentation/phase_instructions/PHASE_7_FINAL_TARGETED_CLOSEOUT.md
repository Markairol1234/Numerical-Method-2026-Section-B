# FORTH BRIDGE STRUCTURAL SOFTWARE
# PHASE 7 — FINAL TARGETED CLOSEOUT AND BOUNDED ACCEPTANCE

## 1. Current baseline and implementation authorization

Continue development directly in the actual repository:

`C:\Projects\Forth_Bridge_Project`

Current branch:

`phase-7-interface-and-spreadsheets`

Latest corrective checkpoint:

`fd0c9d4aa7d29ed4370ba56c89c9171044e78245`

Latest partial archive:

`C:\Projects\Forth_Bridge_Phase7_Section27_Partial.zip`

Archive SHA-256:

`75581007ac1098236f6722f7b9dc0dc1b5b3be9592edf03840acdbfc82fcfd60`

Current verified automated regression baseline:

**220 passing tests.**

Latest archive verification:

- 506 packaged files.
- 505 verified payload hashes.
- ZIP integrity passed.

Phase 7 remains partial.

Phase 8 has not started.

This instruction authorizes the final targeted Phase 7 implementation and verification cycle.

It supersedes outdated baseline information and previously completed corrective requirements.

Inspect the actual repository state, working tree, acceptance record, migration map, screenshot defect register, and existing verification evidence before proceeding.

Do not restart Phase 7.

Do not unnecessarily repeat completed implementation.

Do not initiate another comprehensive interface redesign.

The objective of this cycle is final bounded Phase 7 acceptance, provided all mandatory acceptance requirements pass.

## 2. Confirm instruction receipt and preserve master requirements

Explicitly confirm receipt and preservation of:

- The complete 42-section master corrective requirements document.
- Phase 7 corrective Sections 1–25.
- Supplementary Section 26: Permanent Screenshot Defect Tracking.
- Supplementary Section 27: Eliminate Duplicated Menu and Ribbon Navigation.

The complete 42-section master corrective requirements document must remain a permanent reference, not an immediate implementation instruction.

Preserve it in:

`documentation/phase_instructions/MASTER_CORRECTIVE_REQUIREMENTS.md`

Verify that all 42 numbered sections are present.

Reconcile its requirements with:

- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `RENDERER_REQUIREMENTS.md`
- `DEVELOPMENT_PROGRESS.md`
- `documentation/UI_FUNCTION_MIGRATION_MAP.md`
- `documentation/SCREENSHOT_DEFECT_REGISTER.md`
- `verification/PHASE_7_FINAL_ACCEPTANCE.md`

Distinguish between the Section 27 contained in the 42-section master reference, which concerns internal force diagrams, and the separately authorized Phase 7 supplementary Section 27, which concerns duplicated menu and ribbon navigation.

Do not confuse these two requirements.

Preserve requirements for subsequent phases without prematurely implementing them.

If any required instruction remains unavailable, explicitly identify the missing document or section.

Do not claim that unavailable text has been preserved verbatim.

Do not unnecessarily duplicate existing documentation.

## 3. Preserve all completed Phase 7 corrective work

Preserve the existing implementation and applicable verification evidence for:

### Application interface

- Removal of the oversized REV. 3 banner.
- Removal of redundant large Run Analysis and Fullscreen controls.
- All eight ribbon categories.
- All 49 existing ribbon controls.
- All five existing workspaces.
- All 46 existing SVG assets.
- Shared command actions.
- Existing keyboard shortcuts.
- Quick-access toolbar.
- Ribbon collapse and restoration.
- Commands dropdown.
- Dock visibility controls.
- Reset Workspace Layout.
- Existing application identity.

### Spreadsheet improvements

- Correct structural spreadsheet routing.
- Accessible Nodes spreadsheet.
- Accessible Members spreadsheet.
- Accessible Supports spreadsheet.
- Accessible Materials spreadsheet.
- Accessible Sections spreadsheet.
- Shared structural spreadsheet window.
- Numeric sorting.
- Stable source row identity.
- Full export precision.
- High-DPI-compatible editor window sizing.
- Existing validated editing workflows.
- Existing read-only result spreadsheet protection.

### Workspace improvements

- Improved Validation layout.
- Improved Results layout.
- Resizable workspace sections.
- Improved scrolling.
- Structured Properties label/value presentation.
- Explorer horizontal scrolling.
- Model Editor preview coordinate identification.
- Model Editor physical aspect-ratio improvements.

### Previously verified engineering functions

- Manual nodal forces.
- Manual nodal moments.
- Member point loads.
- Member distributed loads.
- Load editing.
- Invalid-operation rollback.
- Project persistence.
- Protected CSV exports.
- Stale-result protection.
- Reanalysis.
- Existing result recovery.
- Existing result envelopes.
- Academic assessment limitations.

Preserve all 220 previously passing automated tests.

Do not remove or weaken existing tests to obtain a passing result.

Do not unnecessarily rewrite working implementations.

## 4. Preserve completed Section 27 navigation correction

The supplementary Section 27 correction has already been implemented in:

`structural_workspace.py`

Do not reimplement it.

The following requirements have already passed the reported automated and controlled Windows Qt checks:

- Duplicated traditional menu hidden by default.
- Single primary ribbon navigation.
- All eight ribbon categories retained.
- All 49 ribbon controls retained.
- All five workspace tabs retained.
- Compact Commands dropdown in Quick Access.
- Existing command access while the ribbon is collapsed.
- Reopen Current Database access.
- Dock visibility toggles.
- Show Ribbon command.
- Reset Workspace Layout.
- Ribbon restoration.
- Gain of 33 logical pixels of central workspace height.
- Controlled Windows verification at 100%, 125%, 150%, and 200% display scaling.
- Viewport Q shortcut verification.
- Text-field handling of Q, W, R, and F11.
- Preservation of analytical files.

Retain the existing screenshot evidence:

`verification/phase7_section27_captures/1-before.png`

`verification/phase7_section27_captures/1-workspace.png`

`verification/phase7_section27_captures/2-workspace.png`

Reuse this evidence unless subsequent changes affect the verified behavior.

Complete only any outstanding command accessibility, behavioral, or editor-focus requirements that overlap with the remaining Phase 7 acceptance gates.

Do not reopen the duplicated navigation correction without evidence of a regression.

## 5. Complete the remaining legacy command behavioral audit

Inspect:

`documentation/UI_FUNCTION_MIGRATION_MAP.md`

`verification/PHASE_7_FINAL_ACCEPTANCE.md`

Identify every remaining legacy command that has not received adequate behavioral verification.

Audit applicable commands originating from:

- Original traditional menus.
- Ribbon controls.
- Quick-access toolbar.
- Commands dropdown.
- Context menus.
- Viewport controls.
- Workspace controls.
- Dialog buttons.
- Keyboard shortcuts.
- Existing settings dialogs.

Verify actual functional outcomes rather than merely confirming that a button exists, emits a signal, or invokes a callback.

For each remaining command, record:

- Original command name.
- Original location.
- Current accessible location.
- Shared action or callback.
- Expected functional outcome.
- Actual observed outcome.
- Verification status.
- Remaining limitations.

Where applicable, verify:

- New Project.
- Open Project.
- Reopen Current Database.
- Save.
- Save As.
- Project metadata.
- Model entity editing.
- Model entity selection.
- Supported drawing functions.
- Existing load parameters.
- Analysis execution.
- Validation.
- Benchmark execution.
- Result inspection.
- Result envelopes.
- Academic assessment.
- CSV exports.
- Calculation report exports.
- Dock controls.
- Workspace layout restoration.
- Ribbon collapse and expansion.
- Fullscreen.
- Existing view controls.

Use disposable projects for operations that modify or delete model data.

Do not overwrite the original reference bridge during verification.

Correct confirmed command defects directly in the actual application files.

Reuse adequate previous verification evidence.

Do not repeat the entire 49-control audit merely to increase the verification count.

Do not claim unsupported functions are operational.

Explicitly distinguish functions assigned to Phase 8 or subsequent phases from unresolved Phase 7 command defects.

## 6. Complete broader editor-focus and keyboard verification

The latest Section 27 checkpoint verified viewport Q and text-field handling of Q, W, R, and F11.

Preserve these corrections.

Complete the remaining editor-focus checks across:

- Numeric input fields.
- Text input fields.
- Search fields.
- Spreadsheet cells.
- Editable dropdowns.
- Noneditable dropdowns.
- Modal dialogs.
- Nonmodal dialogs.
- Model Editor.
- Manual load editors.
- Combination editors.
- Properties editing where supported.
- Settings dialogs.
- Other applicable existing input controls.

Verify appropriate handling of:

- Q for Rotate.
- W for Pan.
- R for Run Analysis.
- E for Expand Viewer where implemented.
- F11 for Fullscreen.
- F1 for supported help or controls.
- Existing project-management shortcuts.
- Copy.
- Paste.
- Select All.
- Tab.
- Shift+Tab.
- Enter.
- Escape.
- Arrow keys.
- Delete.
- Backspace.
- Other existing application shortcuts.

Application-level shortcuts must not incorrectly intercept ordinary text or numerical input.

Verify that entering a value into an active editor does not unexpectedly:

- Rotate the model.
- Pan the model.
- Run analysis.
- Expand the viewer.
- Enter fullscreen.
- Delete an entity.
- Trigger an unrelated application command.
- Close or modify the wrong dialog.

Verify that shortcuts remain available when the appropriate viewport or application context has focus.

Preserve normal keyboard accessibility.

Correct confirmed defects using the smallest appropriate changes.

Add focused regression tests for newly identified shortcut or focus problems.

Do not globally disable working shortcuts merely to resolve an editor-focus conflict.

## 7. Complete outstanding per-category spreadsheet operation verification

Structural spreadsheet routing and record counts have already been verified at four Windows display scaling levels.

Previously verified reference bridge counts are:

- Nodes: 861.
- Members: 2,008.
- Supports: 16.
- Materials: 1.
- Sections: 14.

Previously verified result spreadsheet counts include:

- Nodal result rows: 861.
- Support reaction rows: 16.
- Member end action rows: 4,016.
- Selected member station rows: 22 for the previously tested member and scenario.

Reuse these checks where applicable.

Do not unnecessarily repeat all routing and record-count verification unless subsequent changes affect them.

Complete the outstanding operation-level verification for each applicable spreadsheet category.

### A. Editable structural input spreadsheets

Verify supported operations for:

- Nodes.
- Members.
- Supports.
- Materials.
- Sections.
- Other existing editable structural tables.

Applicable operations include:

- Add.
- Edit.
- Insert where supported.
- Duplicate.
- Delete.
- Delete selected rows where supported.
- Search.
- Filter.
- Numeric sorting.
- Copy.
- Copy with headers where supported.
- Paste.
- Find and replace where supported.
- Export CSV.
- Entity selection.
- Graphical inspection.
- Invalid-operation rollback.
- Save.
- Reopen.

Verify that sorting and filtering preserve stable entity identifiers.

Verify that operations affect the intended source records rather than incorrect visual row positions.

Use disposable projects for modifying operations.

### B. Loading spreadsheets

Verify applicable outstanding operations for:

- Basic load cases.
- Nodal forces.
- Nodal moments.
- Member point loads.
- Member distributed loads.
- Load combinations.
- Combination factors.

Reuse the previous successful manual-load workflow verification where its applicability remains established.

Verify that legitimately empty datasets remain correctly identified as empty.

Do not fabricate load records to populate empty spreadsheets.

### C. Result spreadsheets

Verify applicable operations for:

- Nodal displacements and rotations.
- Support reactions.
- Member end forces.
- Member station results.
- Result envelopes.
- Governing scenario records.
- Academic assessment records.

Verify:

- Correct scenario selection.
- Correct entity selection.
- Correct source dataset.
- Filtering.
- Sorting.
- Copy.
- CSV export.
- Read-only protection.
- Stale-result handling.
- Correct project provenance.
- Correct analysis revision.
- Correct units.
- Preserved numerical precision.

Do not allow result spreadsheets to modify calculated analytical data.

Do not fabricate academic assessment resistance or utilization values.

### D. Spreadsheet verification matrix

Record each spreadsheet category against its applicable supported operations.

Use clear statuses:

- Passed.
- Failed.
- Previously verified and applicable.
- Not applicable.
- Unsupported.
- Deferred to an authorized later phase.
- Awaiting human verification.

Do not treat unsupported operations as passed.

Do not introduce unnecessary new spreadsheet functions solely to fill the verification matrix.

The requirement is to preserve and verify all existing supported functionality and resolve confirmed Phase 7 functional defects.

## 8. Reconcile the screenshot defect register

Review:

`documentation/SCREENSHOT_DEFECT_REGISTER.md`

The existing register contains 28 reported screenshot-related issues.

Reconcile these issues against:

- The complete 42-section master corrective requirements.
- Phase 7 Sections 1–25.
- Supplementary Section 26.
- Supplementary Section 27.
- Current actual implementation.
- Existing native Windows screenshots.
- Latest automated regression results.

Ensure each issue has an appropriate status.

Distinguish:

- Corrected and verified.
- Improved but not fully resolved.
- Awaiting human verification.
- Unresolved Phase 7 blocker.
- Deferred to Phase 8.
- Deferred to Phase 8.5.
- Deferred to Phase 9.
- Deferred to Phase 10.
- Deferred to Phases 11 or 12.
- Unsupported or not applicable, with explanation.

Preserve original screenshot symptoms, confirmed causes, required corrections, affected files, verification evidence, and remaining limitations.

Do not mark all screenshot issues closed merely because the register exists.

Specifically reconcile the reported problems involving:

- Duplicate menu and ribbon navigation.
- Inaccessible Members and other spreadsheets.
- Numeric sorting.
- Spreadsheet window sizing.
- Truncated numerical values.
- Validation workspace clipping.
- Results workspace clipping.
- Properties readability.
- Explorer readability.
- Floating dock behavior.
- Model Editor preview proportions.
- Coordinate conventions.
- Crowded preview axis labels.
- Viewport sizing.
- Bridge fitting and clipping.
- Load arrow visibility.
- Overlapping viewport text.
- OpenGL display parity.
- OpenGL interaction.
- OpenGL picking.
- Force diagram readability.
- Settings behavior.
- Member reporting.
- Material take-off.
- Remaining reporting and drawing requirements.

Preserve all renderer-specific requirements for Phase 8.

Do not prematurely close unresolved renderer defects.

## 9. Restrict scope expansion and preserve the remaining development agenda

Do not initiate another comprehensive interface redesign.

Do not unnecessarily alter working functions.

Do not prematurely implement:

### Phase 8

- Full OpenGL renderer parity.
- Advanced shaded rendering.
- OpenGL node and member picking.
- Comprehensive camera behavior changes.
- Renderer-specific load visualization improvements.
- Renderer-specific force diagram improvements.
- OpenGL default renderer migration.
- Matplotlib fallback improvements beyond current Phase 7 needs.

### Phase 8.5

- Broader cross-phase integration audit beyond necessary Phase 7 checks.

### Phase 9

- Comprehensive member detail reports.
- Eight-component member result plots.
- Material take-off.
- Full member report integration.

### Phase 10

- New calculation report architecture.
- Coordinated vector structural drawings.
- Expanded reporting deliverables.

### Phase 11

- A1 presentation poster.
- Complete final user manual.
- Final installation and demonstration documentation.

### Phase 12

- Final submission-wide integration and packaging.

These requirements remain mandatory or applicable according to the existing master agenda and professor's requirements, but must be implemented under their respective authorized phases.

Correct remaining Phase 7 functional blockers and essential usability defects only.

Minor renderer-specific axis-label crowding may be assigned to Phase 8 when it does not prevent Phase 7 functionality.

Document the reason for every deferral.

Do not defer an actual Phase 7 functional defect merely to obtain acceptance.

## 10. Final regression and numerical preservation

Run focused regression tests for newly implemented corrections.

Run the complete automated test suite after the final implementation changes.

The existing baseline is 220 passing tests.

Preserve these tests and add appropriate coverage for newly corrected defects.

Perform targeted native Windows Qt verification for affected workflows.

Reuse existing valid verification evidence where its applicability remains established.

Preserve:

- Original bridge geometry.
- Node and member identifiers.
- Member connectivity.
- Material properties.
- Section properties.
- Support conditions.
- Load definitions.
- Combination factors.
- Structural solver.
- Coordinate transformations.
- Internal force recovery.
- Displacement calculations.
- Result envelopes.
- Benchmark calculations.
- Academic assessment limitations.
- Existing dependency pins.

Retain the earlier applicable numerical evidence, including the 23,305,785 exact recovered-value comparisons across 35 scenarios.

Do not repeat all expensive numerical comparisons solely because of interface-only changes.

Establish whether the solver, recovery code, model inputs, load calculations, and dependencies remain unchanged.

If analytical components change, perform the necessary affected numerical verification.

Verify that interface operations, spreadsheet sorting, entity selection, and display preferences do not modify analytical results.

Do not weaken tolerances, remove tests, or alter analytical data to obtain passing verification.

Preserve the existing academic limitations.

Do not claim verified real-world structural safety, numerical steel resistance, or regulatory compliance without the required supporting evidence.

## 11. Protect existing user-generated files

The working tree contains four pre-existing user-generated changes:

- One modified calculation PDF.
- Three untracked CSV files.

These files are not part of the authorized Phase 7 implementation changes.

Preserve them.

Retain their existing backup:

`C:\Projects\Forth_Bridge_Phase7_Preserved_User_Outputs.zip`

Verify their byte-for-byte correspondence with the backup.

Do not:

- Overwrite them.
- Delete them.
- Revert them.
- Modify them.
- Stage them.
- Include them in the implementation commit.
- Include them in the distribution archive without authorization.

Use disposable projects and temporary output locations for verification.

Preserve existing Git history and verified checkpoints.

Do not perform destructive Git operations.

Do not push or merge without explicit authorization.

## 12. Final bounded Phase 7 acceptance criteria

Phase 7 may receive bounded automated acceptance when all applicable mandatory conditions below pass:

1. Complete master requirements are preserved and appropriately mapped.
2. Supplementary Section 27 remains correctly implemented.
3. All eight ribbon categories remain available.
4. All five existing workspaces remain available.
5. No existing functional legacy command has been lost.
6. Remaining legacy command behavior is adequately verified.
7. Broader editor-focus and shortcut checks pass.
8. Applicable per-category spreadsheet operations pass.
9. Spreadsheet routing and data integrity remain correct.
10. Stable source entity identities are preserved.
11. Numeric sorting remains correct.
12. Existing manual-load workflows remain functional.
13. Project save and reopen remain functional.
14. Result spreadsheets remain protected against editing.
15. Stale-result protection remains functional.
16. Previously completed interface corrections remain intact.
17. Essential Phase 7 usability requirements pass.
18. Screenshot defects are reconciled and appropriately assigned.
19. Complete automated regression testing passes.
20. Targeted native Windows GUI verification passes.
21. Applicable numerical evidence remains valid.
22. No known critical or high-priority Phase 7 functional blocker remains unresolved.
23. Existing user-generated files remain protected.
24. Documentation and implementation files are synchronized.
25. The cumulative package contains all intended verified changes.

Distinguish bounded automated acceptance from human-operated verification.

Do not claim that controlled native Windows Qt testing constitutes actual human-operated testing.

Retain a clear human GUI verification checklist.

Do not keep Phase 7 open solely because requirements explicitly assigned to Phase 8 or subsequent phases remain pending.

If a mandatory Phase 7 acceptance requirement fails, identify:

- Exact affected function.
- Confirmed cause.
- Actual observed failure.
- Severity.
- Remaining corrective action.
- Affected files.
- Required verification.

Correct confirmed defects directly where reasonably possible before finalizing this cycle.

Do not falsely declare acceptance.

## 13. Final documentation, local commit, and cumulative package

Update the existing project records:

- `DEVELOPMENT_PROGRESS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `VERIFICATION.md`
- `CHANGELOG.md`
- `RENDERER_REQUIREMENTS.md`
- `documentation/UI_FUNCTION_MIGRATION_MAP.md`
- `documentation/SCREENSHOT_DEFECT_REGISTER.md`
- `verification/PHASE_7_FINAL_ACCEPTANCE.md`

Update other existing applicable records where necessary.

Avoid unnecessary duplicate documentation.

Record the final Phase 7 status accurately.

Commit the verified corrective changes locally on the existing branch.

Do not unnecessarily create another competing branch.

If bounded Phase 7 acceptance passes, produce:

`C:\Projects\Forth_Bridge_Phase7_Verified.zip`

The package must contain the cumulative implementation, including:

- All required application source files.
- All existing working functions.
- All verified Phase 7 corrections.
- Required model data.
- Nested model-data directories.
- All required SVG assets.
- Dependency specifications.
- Windows launch scripts.
- Other existing supported launch scripts.
- Automated tests.
- Project documentation.
- Master requirements.
- Screenshot defect register.
- UI function migration map.
- Applicable verification records.
- Actual native Windows verification screenshots.
- Existing applicable report and export functions.

Exclude:

- Virtual environments.
- Temporary files.
- Unnecessary caches.
- Disposable verification projects.
- Unrelated generated outputs.
- Protected pre-existing user files.

Verify:

- ZIP integrity.
- Complete file inventory.
- Required source files.
- Required nested data directories.
- Required SVG assets.
- Payload hashes.
- Archive SHA-256 checksum.

If bounded acceptance remains incomplete, label the archive as partial.

Do not label an incomplete package as verified.

Do not push or merge.

## 14. Required final Phase 7 completion report

Return a concise but complete implementation and verification report containing:

1. Confirmation of receipt of all 42 master reference sections.
2. Confirmation of master reference preservation.
3. Confirmation of supplementary Sections 26 and 27 preservation.
4. Starting branch and commit.
5. Final branch and commit.
6. Final Phase 7 acceptance status.
7. Remaining legacy command audit outcomes.
8. Editor-focus and shortcut verification outcomes.
9. Per-category spreadsheet operation verification matrix.
10. Confirmed defects discovered and corrected.
11. Actual source files changed.
12. Reasons for each material source-code change.
13. Confirmation that Section 27 remains functional.
14. Screenshot defect register reconciliation.
15. Previously completed verification evidence reused.
16. New automated regression results.
17. Complete automated test suite results.
18. Tests failed, skipped, or not executed.
19. Targeted native Windows Qt verification results.
20. Actual screenshot paths.
21. Numerical evidence applicability.
22. Confirmation of analytical file preservation.
23. Existing user-generated file preservation status.
24. Remaining human-operated GUI verification requirements.
25. Remaining defects and limitations.
26. Requirements deferred to Phase 8 or later.
27. Final working-tree status.
28. Final cumulative archive path.
29. Archive file inventory.
30. Payload hash verification results.
31. Archive SHA-256 checksum.
32. Phase 8 readiness.

Clearly distinguish:

- Implemented.
- Automatically verified.
- Controlled native Windows verified.
- Human-operated verified.
- Previously verified and still applicable.
- Partially implemented.
- Deferred.
- Unsupported.
- Blocked.

Do not claim implementation or verification that has not actually occurred.

## 15. Deadline, implementation discipline, and final instruction

Maintain the final delivery target:

**December 2, 2026, Philippine time, before December 3.**

Complete this targeted Phase 7 closeout efficiently.

The previous checkpoints have already established substantial interface, spreadsheet, and numerical verification evidence.

Do not consume unnecessary time by:

- Restarting completed phases.
- Reimplementing working functions.
- Repeating expensive unrelated numerical verification.
- Reopening verified interface requirements without evidence of regression.
- Performing another comprehensive cosmetic redesign.
- Creating duplicate documentation.
- Expanding the current implementation into later phases.
- Producing unnecessary intermediate partial checkpoints when the remaining blockers can be resolved within the current implementation cycle.

Prioritize actual functional completeness and verification.

Every authorized correction must be implemented directly in the actual application files.

Do not stop after presenting recommendations, audits, or proposed solutions.

Do not unnecessarily change or alter any existing function unless absolutely necessary.

Where a change is required:

- Identify the confirmed defect or missing requirement.
- Preserve existing working behavior.
- Apply the smallest appropriate correction.
- Verify the affected functionality.
- Document the actual outcome.

The intended result is a complete bounded Phase 7 acceptance and a cumulative verified Phase 7 package, provided all mandatory acceptance requirements pass.

Do not falsely declare acceptance to meet the deadline.

Do not begin Phase 8 without explicit authorization.

Preserve what works.

Fix what is incorrect.

Add what is missing.

Improve what is necessary.

Verify everything affected.

Proceed with the actual final targeted Phase 7 implementation and verification now.