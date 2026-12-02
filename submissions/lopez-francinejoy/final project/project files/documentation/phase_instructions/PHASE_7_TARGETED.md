# PHASE 7 — TARGETED FUNCTIONAL COMPLETION AND ACCEPTANCE

## 1. Resume from the latest checkpoint

Continue actual Phase 7 implementation.

Repository:
`C:\Projects\Forth_Bridge_Project`

Branch:
`phase-7-interface-and-spreadsheets`

Latest clean checkpoint:
`6a128c5bb5e4eb533bae47da8fcb9eb376af10ce`

Python interpreter:
`C:\Projects\Forth_Bridge_Project\.venv\Scripts\python.exe`

Latest cumulative archive:
`C:\Projects\Forth_Bridge_Phase7_Continuation_Partial.zip`

Archive inventory: 345 files.

Verified payload hashes: 344.

SHA-256:
`59cf3a0c881d9b6dab067f74542d8b96721c0353d2f9df751129641eebd6eb57`

Preserve this checkpoint and all previous archives.

The submission deadline remains before December 3, 2026.

Do not restart Phase 7.

## 2. Review the actual development state

Read:

- AGENTS.md
- MASTER_AGENDA.md
- TASK_TRACKER.md
- DEVELOPMENT_PROGRESS.md
- PROJECT_REQUIREMENTS.md
- RENDERER_REQUIREMENTS.md
- VERIFICATION.md
- CHANGELOG.md
- documentation/phase_instructions/PHASE_7.md
- documentation/UI_FUNCTION_MIGRATION_MAP.md
- verification/PHASE_7_CONTINUATION_REPORT.md

Inspect the current implementations in:

- bridge_app.py
- structural_workspace.py
- project_editor_dialog.py

Inspect other relevant files as necessary.

The original Phase 7 master instructions remain authoritative.

This prompt prioritizes remaining requirements without reducing the approved scope.

## 3. Preserve completed functionality

Do not unnecessarily reimplement:

- Eight ribbon categories.
- Existing menu categories.
- Seven Quick Access commands.
- Five original workspaces.
- Searchable Model Explorer.
- Dockable Properties panel.
- Five structural input spreadsheets.
- Stable spreadsheet identities.
- Validated clipboard operations.
- Paste rollback.
- Selected-row replacement.
- Explorer-to-editor navigation.
- Window geometry persistence.
- Dock persistence.
- Ribbon persistence.
- Workspace persistence.
- Workspace reset.
- Native Quick Access analysis.
- Verified analytical and nonanalytical invalidation behavior.

Preserve all 209 existing valid automated tests.

Preserve the structural solver, model geometry, engineering properties, original loads and combinations, numerical results, dependency pins, and previous phase functionality.

Only modify completed functionality when necessary to correct a confirmed defect or integrate an unfinished requirement.

## 4. Complete dedicated result spreadsheets

Implement functional read-only structural result spreadsheets for:

### Nodal displacements

Display actual available:

- Node ID.
- Scenario identity.
- Global displacement components.
- Global rotation components.
- Applicable units.
- Analysis revision.

### Support reactions

Preserve and integrate existing reaction tables.

Include actual available force and moment components with correct units and scenario provenance.

### Member end forces

Display:

- Member ID.
- End identity.
- Scenario identity.
- Axial force N.
- Shear Vy.
- Shear Vz.
- Torsion T.
- Bending moment My.
- Bending moment Mz.
- Units and sign conventions.

### Member station results

Display:

- Member ID.
- Scenario identity.
- Station location.
- Station side where applicable.
- Six compatible signed force components.
- Available displacement information.
- Analysis revision.

Use the existing verified result recovery implementation.

Do not independently reconstruct or approximate structural results in the interface.

Provide member and scenario filtering.

Use pagination, lazy loading, efficient Qt models, or existing background infrastructure for large datasets.

Do not synchronously construct hundreds of thousands of heavyweight table widgets.

### Envelopes and academic assessment

Integrate existing functional envelope and academic assessment tables into the spreadsheet command structure.

Reuse existing verified implementations instead of duplicating them.

Ensure all result spreadsheets reject stale or unavailable results appropriately.

Do not allow editing of computed analytical values.

## 5. Complete spreadsheet command coverage

Review all original Phase 7 spreadsheet requirements.

Ensure functional access to:

- Nodes.
- Members.
- Supports.
- Materials.
- Sections.
- Load cases.
- Manual nodal loads.
- Member point loads.
- Member distributed loads.
- Load combinations.
- Member assessment metadata.
- Nodal displacements.
- Support reactions.
- Member end forces.
- Member station forces.
- Result envelopes.
- Academic assessment records.

Existing functional tables and dialogs may satisfy requirements where they provide equivalent capabilities and are accessible through the spreadsheet command structure.

Do not create unnecessary duplicate datasets.

Complete applicable search, sorting, filtering, copying, clipboard paste, insertion, deletion, bulk editing, find and replace, and export operations.

Preserve validated transactions and stable record identities.

Document operations that are intentionally unavailable for read-only result tables.

## 6. Complete live selection synchronization

Implement a shared selection mechanism using stable entity identities.

Synchronize applicable selection among:

- Model Explorer.
- Properties panel.
- Node spreadsheet.
- Member spreadsheet.
- Matplotlib viewport.
- Existing selected-member dropdown.
- Applicable result tables.

Verify actual selection behavior in both directions.

Selecting a member in the spreadsheet must update the selected member in the viewport and Properties panel.

Selecting a member in the Matplotlib viewport must update the corresponding spreadsheet and explorer selection.

Selecting a node must update applicable node information.

Selecting a result row must identify its associated structural entity where appropriate.

Preserve selection across sorting, filtering, and workspace changes when the entity remains valid.

Clear invalid selection after deletion or project switching.

Prevent recursive signal loops.

Do not force expensive full-model redraws for every selection event.

Preserve existing renderer interfaces.

OpenGL mouse-picking implementation remains part of Phase 8. Document this limitation without treating it as a Phase 7 failure.

## 7. Complete coordinate-based drawing and snapping

The current Drawing commands already open validated node, member, and support editors.

Preserve those working commands.

Complete functional:

- Grid origin configuration.
- Grid spacing configuration.
- Drawing plane selection.
- Coordinate snapping.
- Axis constraints.
- Plane constraints.
- Validated node creation.
- Validated member creation.
- Support assignment.
- Coordinate editing.
- Connectivity editing.

Snapping must affect actual coordinate entry or supported drawing operations.

For example, coordinate snapping should use the configured grid origin and spacing rather than merely displaying a grid.

Validate finite coordinates, positive grid spacing, valid identifiers, connectivity, and referenced properties.

Provide clear preview or confirmation of applicable coordinate changes.

Cancellation must not modify the model.

Implement direct Matplotlib viewport creation where it can be supported reliably through existing interaction mechanisms.

Where viewport-based creation requires the upcoming renderer architecture, retain the functional coordinate-based alternative authorized by the original Phase 7 instructions.

Record the precise deferred renderer integration.

Do not create nonfunctional drawing controls.

Do not change the original bridge model.

Use disposable academic test models.

## 8. Complete the command-by-command migration audit

Continue the existing inventory of 160 connection sites.

Do not restart the inventory.

Review each existing command against the actual implemented interface.

Record:

- Original location.
- Original handler.
- Current location.
- Current handler.
- Applicable shortcut.
- Functional verification evidence.
- Remaining limitations.

Group equivalent access routes when they share the same verified QAction or underlying handler.

Verify shared dispatch and action availability without unnecessarily repeating expensive operations through every duplicate button.

Nevertheless, confirm that each advertised access route invokes the correct action.

Audit menus, ribbon controls, Quick Access commands, workspace controls, context menus, dialogs, settings, analysis commands, selection commands, and exports.

A signal connection alone is not sufficient evidence of correct behavior.

Resolve confirmed missing, inaccessible, or incorrectly connected commands.

Complete:

`documentation/UI_FUNCTION_MIGRATION_MAP.md`

No existing working function may silently disappear.

## 9. Complete diagnostics and status integration

Review actual application state and existing diagnostic information.

Complete applicable display of:

- Active project.
- Active workspace.
- Model counts.
- Units.
- Selected entity.
- Current scenario.
- Renderer.
- Analysis status.
- Stale-result status.
- Validation warnings.
- Background operations.
- Assessment limitations.

Ensure status updates after analysis, editing, selection, project switching, and export operations.

Clearly distinguish current, stale, failed, unavailable, and running analysis states.

Do not invent numerical diagnostics or engineering conclusions.

## 10. Resolve the remaining high-DPI layout issue

The previous checkpoint verified 100%, 125%, 150%, and 200% scaling.

At 200%, the viewport and axes remain crowded when both docks are open.

Inspect the actual layout and screenshots.

Apply a targeted correction using appropriate dock sizing, minimum sizes, collapsible panels, responsive layout behavior, or compact command presentation.

Preserve the user's ability to resize and restore panels.

Do not hide essential commands permanently.

Do not unnecessarily redesign the entire interface.

Verify representative standard and high-DPI configurations after correction.

Capture actual screenshots.

Distinguish acceptable viewport reduction on small displays from genuinely inaccessible controls or clipped information.

## 11. Complete project isolation verification

Use disposable projects A and B with overlapping entity IDs.

Exercise the actual redesigned interface for:

- New Project.
- Open Project.
- Save.
- Save As.
- Model editing.
- Analysis.
- Spreadsheet inspection.
- Selection.
- Result inspection.
- Assessment metadata.
- CSV export.
- PDF report export.
- Reopen.

Preserve the established detached-process Open Project workflow.

Verify A to B to A switching.

Ensure project identity, selection, metadata, analytical inputs, result revisions, and exports remain isolated.

Verify that application layout preferences remain separate from structural project data.

Ensure tracked application processes terminate cleanly.

## 12. Verify existing settings and export workflows

Exercise the actual redesigned interface for:

### Model View Settings

- General.
- Members.
- Loads.
- Preview.
- Apply.
- Cancel.
- Set as Default.
- Existing renderer selection.
- Existing projection and visibility controls.

### Results View Settings

- Force diagram selection.
- Critical magnitudes.
- Decimal precision.
- Diagram size.
- Transparency.
- Preview.
- Apply.
- Cancel.
- Set as Default.

### Existing exports

- Model data.
- Structural results.
- Member station results.
- Envelopes.
- Academic assessment.
- Both calculation PDF variants.
- Existing model-view exports.

Preserve protected-destination safeguards.

Verify correct project identity, scenario identity, revision, and result provenance.

Display-only settings must preserve current structural results.

Analytical changes must mark affected results stale.

Preserve Q, W, R, F11, and all other existing valid shortcuts.

Verify that shortcuts do not interfere with text or spreadsheet editing.

## 13. Focused automated verification

Preserve the existing 209 valid automated tests.

Add meaningful regression tests for newly completed functionality.

Prioritize:

- Result spreadsheet values and provenance.
- Read-only result protection.
- Stale-result rejection.
- Stable selection identity.
- Bidirectional selection synchronization.
- Recursive signal prevention.
- Coordinate snapping.
- Drawing constraints.
- Invalid drawing input rejection.
- Project isolation.
- Shared command dispatch.
- Settings preservation.

Do not add superficial tests merely to increase the test count.

Execute the complete applicable suite after integration.

Correct confirmed defects.

Report the newly added tests and total passing tests separately.

## 14. Numerical evidence preservation

The previous checkpoint already executed a native full-bridge analysis covering nine basic cases and 26 combinations.

Nodal displacements, support reactions, and combination maxima matched the direct workflow exactly.

Retain this evidence when relevant code and inputs remain unchanged.

Preserve earlier evidence for:

- 548 independent benchmark checks.
- 35 default equilibrium scenarios.
- 30 separately evaluated combinations.
- 2,666,982 exact numerical comparisons.
- 216,864 exact envelope governing comparisons.

Verify relevant source and input differences against the accepted Phase 6 baseline.

Rerun affected numerical verification only if relevant numerical code, dependencies, or analytical inputs change.

For new result spreadsheets, compare displayed or exported values against the actual verified result objects.

Do not repeat expensive full computational verification solely for cosmetic or documentation changes.

Distinguish newly executed verification from retained evidence.

## 15. Complete native Windows Qt verification

Use the actual Windows virtual environment.

Complete remaining native command verification.

Exercise:

- All eight ribbon categories.
- All five original workspaces.
- New result spreadsheets.
- Selection synchronization.
- Drawing and snapping.
- Diagnostics.
- Settings.
- Project switching.
- Existing exports.
- Layout persistence.
- Clean shutdown.

Capture representative actual screenshots.

Visually inspect relevant layouts for clipping, overlap, readability, inaccessible controls, and incorrect state information.

Reuse valid earlier screenshot evidence for unchanged interface areas.

Distinguish controlled native Qt testing from human-operated testing.

Do not claim human-operated verification unless it was actually performed.

## 16. Preserve engineering limitations

Phase 6 remains accepted only for bounded academic assessment infrastructure.

Preserve the unavailable numerical steel resistance and utilization fields.

Do not introduce fabricated capacity calculations, design-code compliance, or structural safety certification.

Preserve all original engineering assumptions and limitations.

## 17. Preserve Phase 8 boundaries

Do not begin the full OpenGL implementation.

Preserve all previously authorized renderer requirements.

Phase 8 will address:

- Matplotlib and OpenGL parity.
- Shaded geometry.
- Grids and global axes.
- Member colors and transparency.
- Node and support symbols.
- Projection.
- Navigation consistency.
- High-DPI node and member picking.
- Camera preservation.
- Load and result overlays.
- PyVista option removal.
- OpenGL default for Model and Loads after verification.
- Matplotlib fallback.

Ensure Phase 7 selection and command architecture can support these requirements.

Do not unnecessarily modify the renderer during Phase 7.

## 18. Complete bounded Phase 7 acceptance

Review the original Phase 7 acceptance matrix.

Complete all remaining applicable software requirements.

Do not introduce new unrelated acceptance gates.

A functional coordinate-based modeling alternative may satisfy the applicable drawing requirement where direct viewport creation is legitimately dependent on Phase 8.

Document that distinction.

Do not require Phase 8 OpenGL picking parity for Phase 7 acceptance.

Human-operated testing and physical engineering validation remain separately classified.

Resolve confirmed critical and high-severity defects affecting Phase 7.

Do not classify substantive incomplete functionality as verified.

## 19. Update permanent development records

Update:

- MASTER_AGENDA.md
- TASK_TRACKER.md
- DEVELOPMENT_PROGRESS.md
- VERIFICATION.md
- CHANGELOG.md
- documentation/UI_FUNCTION_MIGRATION_MAP.md
- Applicable interface and spreadsheet documentation.
- Applicable Phase 7 verification documents.

Create:

`verification/PHASE_7_FINAL_ACCEPTANCE.md`

If acceptance remains incomplete, clearly identify the exact remaining requirements instead.

Avoid unnecessary duplication of documentation.

Record all actual changed files, implementation decisions, test results, and limitations.

## 20. Final checkpoint and archive

Save all implementation changes directly in the project files.

Create a clean local Git checkpoint.

If Phase 7 acceptance criteria are satisfied, create:

`C:\Projects\Forth_Bridge_Phase7_Verified.zip`

Include the complete cumulative project, source code, nested model data, dependencies, launchers, interface resources, tests, documentation, screenshots, and verification evidence.

Exclude unnecessary caches, temporary files, and virtual environment contents.

Verify ZIP integrity, complete inventory, nested paths, payload hashes, audit checksums, and SHA-256.

Preserve all earlier archives.

If substantive work remains incomplete, create a distinctly named continuation partial archive.

## 21. Final implementation report

Report:

1. Phase 7 acceptance status.
2. Completed result spreadsheets.
3. Spreadsheet command and operation coverage.
4. Selection synchronization verification.
5. Drawing and snapping functionality.
6. Completed function migration audit.
7. Diagnostics and status integration.
8. High-DPI layout correction.
9. Project isolation verification.
10. Settings and export verification.
11. Native Windows Qt verification.
12. Actual screenshot paths.
13. Newly added automated tests.
14. Total passing automated tests.
15. Newly executed numerical checks.
16. Retained numerical evidence.
17. Confirmed defects and corrections.
18. Remaining limitations.
19. Changed files.
20. Final branch and commit hash.
21. Working tree status.
22. Archive path and inventory.
23. Payload and audit checksum results.
24. SHA-256.
25. Phase 8 readiness.

## 22. Execution instruction

Complete the remaining authorized Phase 7 implementation efficiently.

Do not spend another development cycle rebuilding completed functionality.

Prioritize actual functional completion and targeted verification.

Maintain the normal Master Agenda, Task Tracker, Development Progress, and cumulative archive system.

Preserve what works.

Fix what is incorrect.

Add what is missing.

Improve what is necessary.

Verify everything affected.

Do not push.

Do not merge.

Do not begin Phase 8 without separate authorization.

Proceed.