# PHASE 7 — MABE-INSPIRED PROFESSIONAL INTERFACE, MODELING TOOLS, AND STRUCTURAL SPREADSHEETS

## 1. Implementation authorization

You are authorized to begin Phase 7 of the Forth Bridge Structural Analysis Software development project.

Directly implement all authorized functionality in the actual project files.

Do not merely provide recommendations, interface mockups, sample scripts, or implementation plans.

The objective is to transform the existing application into a professional structural analysis software environment inspired by MABE, with organized commands, functional modeling tools, integrated spreadsheets, accessible results, and improved usability.

The professor's project requirements remain the primary acceptance basis. MABE serves as a reference for interface organization, functionality, and professional workflow.

## 2. Protected development baseline

Repository:
`C:\Projects\Forth_Bridge_Project`

Current baseline branch:
`phase-6-academic-steel-design`

Accepted baseline commit:
`9faa3ff063d2d01d89f59b832cddc80be47e3d8d`

Create the new branch:
`phase-7-interface-and-spreadsheets`

Python interpreter:
`C:\Projects\Forth_Bridge_Project\.venv\Scripts\python.exe`

Protected cumulative archive:
`C:\Projects\Forth_Bridge_Phase6_Verified.zip`

Archive inventory: 315 files.

SHA-256:
`bd3a669dbbfc0e8bbebc49919a7ef21aadd3c1578885ab4fa3e3aea8fa2c85c8`

Preserve the accepted Phase 6 checkpoint and all earlier archives.

Verify the actual repository state before implementation.

Do not push or merge.

## 3. Permanent development instructions

Read and follow the actual contents of:

- AGENTS.md
- MASTER_AGENDA.md
- DEVELOPMENT_PROGRESS.md
- TASK_TRACKER.md
- PROJECT_REQUIREMENTS.md
- RENDERER_REQUIREMENTS.md
- VERIFICATION.md
- CHANGELOG.md
- verification/PHASE_6_FINAL_ACCEPTANCE.md
- Existing interface requirements and MABE reference documentation.
- All relevant earlier phase instructions.

Save this complete Phase 7 instruction in:

`documentation/phase_instructions/PHASE_7.md`

Maintain recoverable implementation checkpoints throughout development.

Update DEVELOPMENT_PROGRESS.md after every significant implementation milestone.

## 4. Strict function preservation policy

Do not unnecessarily change, remove, rename, replace, or refactor any existing working function.

Preserve:

- All 861 original nodes.
- All 2,008 original members.
- All 16 original supports.
- All 14 original sections.
- Existing material assignments.
- Original bridge geometry and connectivity.
- Solver stiffness and numerical formulations.
- Existing load calculations.
- Nine original load cases.
- Thirty original combinations.
- Existing analysis execution behavior.
- Six-component member force recovery.
- Exact point-load discontinuity handling.
- Load-corrected deflection recovery.
- Result envelopes.
- Background calculation and export workers.
- Project persistence and isolation.
- Academic Steel Assessment infrastructure.
- Existing CSV and PDF exports.
- Existing settings and dialogs.
- Existing keyboard shortcuts.
- Matplotlib and OpenGL renderer availability.
- Dependency pins.
- All previously corrected defects.

The interface must be redesigned around the existing verified functionality.

Do not rebuild the structural solver merely to accommodate the new interface.

Do not introduce unnecessary dependencies.

## 5. Mandatory preimplementation interface audit

Inspect the actual application source code and running interface.

Inventory every existing:

- Menu.
- Toolbar.
- Button.
- Dialog.
- Dropdown.
- Checkbox.
- Input field.
- Context menu.
- Keyboard shortcut.
- Modeling command.
- Selection command.
- Display setting.
- Load setting.
- Analysis command.
- Result inspection command.
- Export function.
- Project management function.
- Callback and event handler.

Include hidden or less frequently used functions.

Identify the existing callback, handler, or implementation responsible for each command.

Do not rely exclusively on screenshots or previous summaries.

Create:

`documentation/UI_FUNCTION_MIGRATION_MAP.md`

For every existing function, record:

1. Original function name.
2. Original interface location.
3. Existing implementation file.
4. Existing callback or handler.
5. Original keyboard shortcut.
6. Proposed ribbon location.
7. Proposed workspace location.
8. Implementation status.
9. Verification status.
10. Any necessary behavioral change and its justification.

Complete the initial inventory before relocating commands.

No existing working function may become inaccessible after Phase 7.

## 6. Overall interface architecture

Create a professional PyQt6 desktop application layout inspired by MABE.

The intended organization is:

- Application title bar.
- Main menu bar.
- Quick Access Toolbar.
- Categorized ribbon toolbar.
- Dockable Model Explorer on the left.
- Central structural model and analysis workspaces.
- Dockable Properties panel on the right.
- Spreadsheet workspace.
- Diagnostics and analysis information panel.
- Persistent status bar.

Use native Qt widgets and existing infrastructure wherever practical.

Use consistent spacing, typography, icons, alignment, colors, and control sizing.

Avoid excessive blank space, unnecessarily large buttons, crowded controls, and clipped text.

Use a professional neutral engineering-software appearance.

A restrained light theme with blue-gray accents is the proposed default.

Preserve configurable model viewport colors independently of the application theme.

Do not directly copy proprietary MABE artwork, branding, or icons.

## 7. Main menu bar

Implement an organized application menu bar.

Provide appropriate access to:

- File.
- Edit.
- View.
- Model.
- Loads.
- Analysis.
- Results.
- Tools.
- Help.

The menu bar and ribbon must share the same underlying actions where appropriate.

Avoid duplicate implementations of the same command.

The menu bar must remain useful when the ribbon is collapsed.

All commands must have accurate enabled, disabled, and checked states.

## 8. Quick Access Toolbar

Implement a compact Quick Access Toolbar for frequently used commands.

Include:

- New Project.
- Open Project.
- Save Project.
- Save As.
- Run Analysis.
- Zoom Extents.
- Fullscreen.

Include Undo and Redo only if a reliable transaction-based implementation exists or is completed within the authorized scope.

Do not create nonfunctional Undo or Redo buttons.

Use recognizable icons and descriptive tooltips.

Display existing keyboard shortcuts in tooltips where applicable.

## 9. MABE-inspired ribbon toolbar

Implement the following eight ribbon categories:

1. File.
2. Home.
3. Modify.
4. View.
5. Drawing.
6. Spreadsheets.
7. Advanced.
8. Results.

Each category must contain logically grouped commands.

Use compact icons, readable labels, group headings, dropdown menus, and split buttons where appropriate.

Support ribbon collapsing and expanding.

Ensure commands remain accessible at smaller window sizes through wrapping, scrolling, or overflow menus.

Ribbon controls must invoke actual application functions.

Do not implement decorative buttons that perform no operation.

## 10. File ribbon

Provide functional access to:

### Project management

- New Project.
- Open Project.
- Save.
- Save As.
- Existing project management functions.
- Exit.

### Import and export

- Existing supported model-data import functions.
- Model data export.
- Results CSV export.
- Member station CSV export.
- Envelope CSV export.
- Academic assessment CSV export.
- Calculation report export.
- Existing image and model-view export functions.

Preserve protected-destination safeguards.

Do not introduce unsupported import formats.

### Project information

Provide access to project identity, model information, applicable units, and existing project metadata.

Preserve the existing detached-process Open Project workflow.

Do not require single-process project switching.

## 11. Home ribbon

Organize frequently used structural modeling and analysis commands.

### Selection

- Select nodes.
- Select members.
- Select supports where supported.
- Clear selection.
- Select all applicable entities.
- Quick Find.

### Model data

- Nodes.
- Members.
- Supports.
- Materials.
- Sections.

### Analysis

- Run Analysis.
- Analysis status.
- Validation.
- Model diagnostics.
- Benchmark access.

### Results access

- Member forces.
- Support reactions.
- Deflections.
- Envelopes.
- Academic Steel Assessment.

Use existing implementations wherever possible.

## 12. Modify ribbon

Provide functional access to supported model editing operations.

Include:

- Edit selected node.
- Edit selected member.
- Edit support restraints.
- Assign material.
- Assign section.
- Edit member-specific metadata.
- Move nodes using validated coordinate changes.
- Copy supported model records.
- Delete selected records with confirmation.
- Supported bulk assignments.
- Find and replace applicable values.

All modifications must use existing model validation and persistence mechanisms.

Prevent invalid connectivity, duplicate identifiers, zero-length members, missing assignments, and deletion of referenced records.

Do not silently alter dependent geometry or assignments.

Clearly distinguish copying spreadsheet records from duplicating structural geometry.

Implement geometry duplication only where connectivity and identifiers can be handled reliably.

## 13. View ribbon

Preserve and organize all existing navigation and display functions.

Include:

### Navigation

- Rotate [Q].
- Pan [W].
- Zoom In.
- Zoom Out.
- Zoom Extents.
- Zoom Box.
- Reset View.
- Overview.

### Orientation

- Isometric.
- Front.
- Back.
- Left.
- Right.
- Top.
- Bottom.

Use the established coordinate convention:

- Global X: longitudinal.
- Global Y: vertical.
- Global Z: transverse.

### Display

- Model View Settings.
- Show or hide grid.
- Show or hide global axes.
- Show or hide nodes.
- Show or hide members.
- Show or hide supports.
- Existing member display modes.
- Existing visibility and isolation commands.
- Existing visual-context controls.
- Existing model labels.
- Existing projection controls.

### Workspace management

- Show or hide Model Explorer.
- Show or hide Properties.
- Show or hide spreadsheets.
- Show or hide diagnostics.
- Reset workspace layout.
- Fullscreen [F11].

Preserve renderer-specific limitations honestly.

Phase 8 will complete OpenGL parity.

## 14. Drawing ribbon

Implement practical structural modeling commands using existing validated model-editing infrastructure.

Include:

- Create node.
- Create member between valid nodes.
- Assign supports.
- Edit node coordinates.
- Edit member connectivity.
- Drawing grid configuration.
- Grid origin.
- Grid spacing.
- Drawing plane selection.
- Coordinate snapping.
- Axis or plane constraints.

Where interactive drawing is supported, show a clear preview before committing changes.

Allow cancellation without modifying the model.

Validate all new geometry before committing it.

Drawing grids and snapping must affect actual coordinate entry or supported interactive modeling operations.

Do not present decorative grid settings as functional snapping.

If viewport-based drawing requires renderer functionality scheduled for Phase 8, provide a functional coordinate-based alternative and document the remaining integration requirement.

Do not modify the original bridge geometry during implementation.

Use disposable test projects.

## 15. Spreadsheets ribbon

Provide direct access to integrated structural data spreadsheets.

Include:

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

Distinguish editable input tables from read-only result tables.

Use shared model data rather than disconnected duplicate datasets.

## 16. Advanced ribbon

Organize existing advanced loading and verification functionality.

Include:

- Editable Load Parameters.
- Self-weight settings.
- Superimposed dead loads.
- Railway live loads.
- Point-load settings.
- Wind parameters.
- Seismic parameters.
- Thermal parameters.
- Manual loads.
- Load combinations.
- Analysis validation.
- Independent benchmarks.
- Academic assessment configuration.
- Candidate engineering reference metadata.

Preserve existing provisional engineering assumptions and warnings.

Do not introduce unsupported moving-load, response-spectrum, modal, automatic steel design, or other advanced numerical modules merely to imitate MABE.

Unsupported features must not appear as functioning commands.

## 17. Results ribbon

Organize all existing structural analysis outputs.

Include:

### Structural forces

- Axial force N.
- Shear Vy.
- Shear Vz.
- Bending moment My.
- Bending moment Mz.
- Torsion T.

### Displacements

- Nodal translations.
- Nodal rotations.
- Member deflection.
- Deformed shape.
- Existing displacement display controls.

### Reactions

- Support forces.
- Support moments.
- Reaction tables.

### Envelopes

- Member force envelopes.
- Displacement envelopes.
- Reaction envelopes.
- Scenario scope selection.
- Governing scenario inspection.
- Compatible force-state inspection.

### Assessment

- Academic Steel Assessment.
- Assessment availability.
- Missing-input inspection.
- Candidate reference information.

### Inspection and export

- Find Critical.
- Member inspection.
- Results View Settings.
- CSV exports.
- Calculation reports.

Preserve existing background workers and stale-result safeguards.

Do not create fictitious deformed shapes from independently governing envelope components.

Do not display unsupported numerical utilization contours.

## 18. Preserve all five existing workspaces

Retain the following existing workspace tabs:

1. Loads.
2. Validation.
3. Combinations.
4. Results.
5. Model.

Do not replace them entirely with ribbon categories.

The ribbon provides commands.

The workspaces provide the main working environment.

Users must still be able to access the existing workflows without searching through unrelated ribbon categories.

Add a spreadsheet workspace or docked spreadsheet area where appropriate.

Preserve all current working content during migration.

## 19. Loads workspace preservation and improvement

Retain the existing Editable Load Parameters panel.

Preserve:

- Deck dead load.
- Railway live load.
- Point total.
- CF_WIND.
- Cs.
- Self-weight factor.
- Temperature change.
- Reset to defaults.
- Stale-result warning.
- Edit manual loads and combinations.
- Cases filter.
- LRFD filter.
- ASD filter.
- Temperature filter.
- User combinations filter.
- Search by name.
- C1 through C9 selection.
- Load View settings.
- Existing load visualization.

Make the parameter panel collapsible and resizable.

Keep editable parameters accessible without excessive scrolling.

Preserve units, numerical precision, validation, and original default values.

Correct confirmed display-only formatting defects, such as incorrectly rendered degree symbols, without altering underlying values.

Changing an analytical load parameter must continue to mark affected results stale.

## 20. Validation workspace preservation and improvement

Retain:

- Load-case validation table.
- Category filtering.
- Sorting.
- Load totals.
- Equilibrium residuals.
- Analysis status.
- Export CSV.
- Copy.
- Independent benchmark table.
- Reference values.
- Computed values.
- Absolute errors.
- Relative errors.
- Benchmark status.
- Re-run benchmarks.
- Diaphragm information.
- Stability and conditioning information.

Improve table readability and column resizing.

Provide complete text through appropriate wrapping, tooltips, or expandable inspection.

Do not truncate essential engineering information.

Do not present an equilibrium pass as proof of complete physical structural accuracy.

## 21. Combinations workspace preservation and improvement

Retain all existing combination management functions.

Provide:

- Combination ID.
- Combination name.
- Classification.
- Constituent load cases.
- Signed factors.
- Execution status.
- Scenario selection.
- Existing editing functions.
- User-defined combinations.
- Existing export functionality.

Clearly distinguish original combinations from user-defined combinations.

Preserve same-named scenarios through unique identities.

Do not alter original factors or execution selections during interface migration.

Keep provisional classification warnings visible.

## 22. Results workspace preservation and improvement

Preserve:

- Support reaction tables.
- Maximum member force tables.
- Selected member dropdown.
- Member end-force tables.
- Axial diagrams.
- Both shear components.
- Both bending components.
- Torsion diagrams.
- Member deflection information.
- Result Envelopes.
- Export Results CSV.
- Export Calculation Report.
- Academic Steel Assessment.

Improve layout through resizable panels and splitters.

Allow individual diagrams to be inspected at a larger readable size.

Retain signed values, units, scenario identity, station positions, and discontinuity sides.

Do not change the underlying numerical results for cosmetic purposes.

## 23. Model workspace preservation and improvement

Preserve the existing structural viewport.

Retain access to:

- View dropdown.
- Rotate.
- Pan.
- Zoom In.
- Zoom Out.
- Zoom Extents.
- Zoom Box.
- Model View Settings.
- Results View Settings.
- Overview.
- Display dropdown.
- Export dropdown.
- Find Critical.
- Quick Find.
- Copy Detail.
- Existing navigation instructions.
- Existing selection functions.

Integrate these commands into the new ribbon and appropriate contextual controls.

Frequently used viewport commands should remain readily accessible without switching away from the Model workspace.

Do not remove existing functions simply because equivalent ribbon commands are introduced.

## 24. Dockable Model Explorer

Replace or extend the existing text-only Model Explorer with a functional hierarchical structural data explorer.

Use a dockable, resizable, collapsible Qt panel.

Provide a hierarchy containing:

- Active project.
- Geometry.
  - Nodes.
  - Members.
  - Supports.
- Properties.
  - Materials.
  - Sections.
  - Existing member groups.
- Loading.
  - Basic load cases.
  - Manual loads.
  - Load combinations.
- Analysis.
  - Analysis status.
  - Validation.
  - Diagnostics.
- Results.
  - Member forces.
  - Displacements.
  - Reactions.
  - Envelopes.
- Academic Steel Assessment.

Display actual active-project counts.

Support expansion, collapse, search, selection, and appropriate context menus.

Selecting an entity must update the corresponding Properties panel and supported viewport selection.

Use lazy population or efficient model-view structures for large collections.

Avoid creating unnecessary widgets for thousands of records.

## 25. Dockable Properties panel

Implement a contextual Properties panel.

For a selected node, display applicable information:

- Node ID.
- Global coordinates.
- Support restraints.
- Connected members.
- Assigned loads.
- Current displacements.
- Current reactions.

For a selected member, display applicable information:

- Member ID.
- Member group.
- Start node.
- End node.
- Length.
- Assigned material.
- Assigned section.
- Local axes.
- Existing section properties.
- Applied loads.
- Selected analysis scenario.
- Member force information.
- Deflection information.
- Assessment availability.

For materials and sections, display actual stored properties.

Clearly distinguish editable properties from read-only computed values.

Route edits through existing validation mechanisms.

Retain the existing Copy Detail functionality.

Do not invent missing engineering properties.

Detailed standalone member reports remain part of Phase 9.

## 26. Spreadsheet architecture

Use efficient Qt model-view components, preferably QTableView and appropriate table models or proxies where practical.

Reuse existing table implementations when they already satisfy requirements.

Do not rewrite every existing table unnecessarily.

Support large structural datasets without creating an individual heavyweight widget for every cell.

Provide:

- Row selection.
- Cell selection.
- Column headers.
- Column resizing.
- Sorting.
- Filtering.
- Search.
- Copy selected cells.
- Copy selected rows.
- Copy with headers.
- Supported clipboard paste.
- Insert and add records.
- Delete selected records.
- Bulk editing.
- Find and replace.
- Export where applicable.

Use consistent units and precision.

Ensure sorting and filtering do not change the underlying structural identity of records.

Map proxy-model rows to actual record identities before editing or selection.

Read-only result tables must not allow analytical values to be edited.

## 27. Spreadsheet editing safety

All spreadsheet modifications must be validated before being committed.

Support rectangular clipboard paste for applicable editable tables.

Validate:

- Column count.
- Data type.
- Numerical finiteness.
- Unique identifiers.
- Referenced nodes.
- Referenced materials.
- Referenced sections.
- Support restraints.
- Load targets.
- Combination factors.
- Required fields.

Reject invalid bulk operations without leaving partially corrupted model data.

Provide clear validation messages identifying affected rows and columns.

Use atomic or recoverable transactions for multi-record modifications where practical.

Confirm destructive operations.

Preserve existing Save, Save As, and project persistence behavior.

Do not bypass model validation through spreadsheet editing.

## 28. Synchronized selection

Implement consistent selection synchronization among:

- Model Explorer.
- Structural viewport.
- Properties panel.
- Structural spreadsheets.
- Existing selected-member controls.
- Applicable result tables.

Use stable entity IDs rather than visible row indices.

Selecting a member in a spreadsheet must identify the same member in the Properties panel and supported viewport.

Selecting a member in the viewport must identify the corresponding spreadsheet record.

Support appropriate selection clearing.

Prevent recursive selection signals and event loops.

Preserve selection during sorting and filtering when the selected entity still exists.

Clear invalid selection after deletion or project switching.

Implement synchronization with the currently supported renderer capabilities.

OpenGL mouse-picking parity remains a Phase 8 requirement.

Do not falsely report unsupported OpenGL picking as completed.

## 29. Model View Settings preservation

Preserve the existing Model View Settings dialog and its functionality.

Retain the existing categories:

- General.
- Members.
- Loads.

Preserve all existing settings, including:

- Renderer selection.
- Show Grid.
- Show Nodes.
- Show Global Axes.
- Projection.
- Fit view when geometry changes.
- Background color.
- Existing member display controls.
- Existing load display controls.
- Preview.
- Apply.
- Cancel.
- Set as Default.

Ensure relocated settings continue to invoke their actual handlers.

Do not change renderer defaults prematurely.

The full renderer settings parity, PyVista removal, and OpenGL default transition remain scheduled for Phase 8.

## 30. Results View Settings preservation

Preserve the existing Results View Settings dialog.

Retain:

- Force Diagram selection.
- Show critical member magnitudes.
- Decimal Places.
- Diagram Size.
- Diagram Transparency.
- Existing sign and local-axis explanations.
- Preview.
- Apply.
- Cancel.
- Set as Default.

Ensure settings affect actual supported result displays.

Preview must not permanently commit settings unless explicitly applied.

Cancel must preserve or restore the prior committed state.

Display-only changes must not invalidate structural analysis results.

## 31. Diagnostics and analysis information

Implement an accessible diagnostics panel or equivalent docked workspace.

Provide actual available information about:

- Model validation.
- Analysis execution.
- Analysis warnings.
- Invalid geometry.
- Invalid assignments.
- Disconnected entities.
- Instability.
- Singular systems.
- Poor conditioning.
- Equilibrium.
- Stale results.
- Background calculations.
- Export progress.
- Assessment limitations.

Do not invent diagnostic information.

Where possible, selecting an entity-specific diagnostic should identify the affected entity.

Keep warnings readable and distinguish informational messages from errors.

## 32. Persistent status bar

Implement a professional persistent status bar displaying applicable information:

- Active project.
- Current workspace.
- Active units.
- Node count.
- Member count.
- Support count.
- Selected entity or selection count.
- Analysis status.
- Active scenario.
- Current renderer.
- Background operation status.

Use actual current application state.

Clearly distinguish:

- Not analyzed.
- Analyzing.
- Results current.
- Results stale.
- Analysis failed.

Do not show a successful analysis status when current results are unavailable.

## 33. Command architecture and shortcuts

Use shared QAction objects or an equivalent centralized command registry where practical.

Menu, ribbon, toolbar, and contextual controls invoking the same operation should share the same implementation.

Preserve existing shortcuts, including:

- Q for Rotate.
- W for Pan.
- R for Run Analysis.
- F11 for Fullscreen.
- F1 for existing control help, where supported.

Audit all other existing shortcuts.

Prevent conflicting shortcuts.

Do not allow modeling shortcuts to interfere with typing into text fields or spreadsheets.

Use context-appropriate action availability.

## 34. Workspace layout and persistence

Support:

- Resizable dock panels.
- Collapsible panels.
- Show and hide controls.
- Docking and undocking where appropriate.
- Persistent panel sizes.
- Persistent window geometry.
- Persistent ribbon state.
- Reset workspace layout.

Use existing settings infrastructure or appropriate Qt settings mechanisms.

Keep application layout preferences separate from structural project data.

Opening another project must not accidentally import unrelated project-specific analytical state.

Verify behavior after closing and reopening the application.

## 35. Visual design and usability

Use a consistent professional engineering interface.

Improve:

- Button alignment.
- Table headers.
- Row spacing.
- Panel headings.
- Icon consistency.
- Font readability.
- Input field sizing.
- Dropdown sizing.
- Dialog spacing.
- Scrollbar behavior.
- Tooltips.
- Empty-state explanations.
- Progress indicators.
- Error messages.

Test typical Windows display configurations.

Ensure controls remain accessible at 100%, 125%, 150%, and 200% scaling where practical.

Test representative smaller and larger window sizes.

Avoid fixed dimensions that cause clipping or inaccessible commands.

Preserve viewport usability when panels are opened or closed.

Do not confuse interface styling with the Phase 8 renderer improvements.

## 36. Responsiveness and background operations

Preserve existing background envelope calculation and station export infrastructure.

Verify that ribbon and workspace integration does not cause:

- Duplicate worker execution.
- Duplicate analysis requests.
- Obsolete result publication.
- Frozen controls.
- Cross-project result contamination.
- Invalid progress reporting.
- Unsafe worker termination.

Use progress indicators for existing lengthy operations.

Disable conflicting commands when required.

Maintain cancellation behavior where already supported.

Avoid moving numerical computation onto the GUI thread.

## 37. Project persistence and isolation

Verify all new interface commands against the existing project management architecture.

Use disposable projects A and B.

Exercise:

- New.
- Open.
- Edit.
- Save.
- Save As.
- Analyze.
- Inspect results.
- Export.
- Reopen.
- Switch projects.

Verify that overlapping node and member IDs do not cause cross-project contamination.

Preserve existing detached-process project switching.

Ensure original bridge inputs remain unchanged.

Distinguish project data from user interface preferences.

## 38. Analysis invalidation rules

Preserve the existing distinction between analytical and nonanalytical changes.

Analytical changes include applicable changes to:

- Geometry.
- Connectivity.
- Materials.
- Sections.
- Supports.
- Loads.
- Combination factors.

These must invalidate affected analysis results.

Nonanalytical changes include applicable changes to:

- Panel arrangement.
- Window size.
- Ribbon selection.
- Camera orientation.
- Display colors.
- Visibility.
- Table sorting.
- Table filtering.
- Display precision.
- Assessment metadata where it does not affect structural analysis.

These must not unnecessarily invalidate current structural results.

Verify both categories through regression tests.

## 39. Preserve academic engineering limitations

Phase 6 completed academic assessment software infrastructure.

It did not establish verified numerical steel resistance or utilization methods.

Preserve the 16,064 applicability records and all relevant limitations.

Do not introduce:

- Fabricated steel capacity values.
- Fabricated utilization ratios.
- Unsupported design-code compliance.
- Unverified resistance factors.
- False pass or fail classifications.
- Structural safety certification.

Keep unsupported numerical assessment fields unavailable.

The interface must communicate these limitations clearly.

## 40. Phase 8 boundaries

Do not begin the complete Phase 8 renderer implementation.

Preserve all previously authorized Phase 8 requirements, including:

- OpenGL and Matplotlib functional parity.
- OpenGL as the intended default for Model and Loads after verification.
- Matplotlib retained as an alternative and fallback.
- PyVista removal from Model View Settings.
- Functional grids and global axes.
- Readable axis labels.
- Shaded member rendering.
- Steel-tone material appearance.
- Assigned colors and transparency.
- Node markers.
- Support symbols.
- Actual section geometry where supported.
- Orthographic and perspective projection.
- Consistent rotation, panning, and zooming.
- Accurate member and node picking.
- High-DPI selection verification.
- Camera preservation.
- Load visualization.
- Force-diagram overlays.
- Deformed-shape visualization.

Design the Phase 7 interface so Phase 8 can integrate these features without another major interface rewrite.

## 41. Implementation checkpoint sequence

Complete Phase 7 through recoverable checkpoints.

### Checkpoint 7A — Interface inventory and foundation

- Complete the initial migration map.
- Establish shared command architecture.
- Implement menu bar.
- Implement Quick Access Toolbar.
- Implement eight ribbon categories.
- Preserve existing workspace access.

### Checkpoint 7B — Workspace and panel integration

- Integrate existing five workspaces.
- Implement dockable Model Explorer.
- Implement contextual Properties panel.
- Implement diagnostics and status bar.
- Preserve existing settings and dialogs.

### Checkpoint 7C — Structural spreadsheets and modeling

- Integrate structural input and result spreadsheets.
- Implement validated editing.
- Implement supported clipboard operations.
- Implement sorting and filtering.
- Implement supported drawing and modification tools.
- Implement synchronized selection.

### Checkpoint 7D — Usability and integration

- Improve visual consistency.
- Verify resizing and DPI behavior.
- Verify project persistence.
- Verify background operations.
- Verify stale-result behavior.
- Verify all relocated commands.

### Checkpoint 7E — Final acceptance

- Complete migration map.
- Execute regression tests.
- Complete native Windows Qt verification.
- Document limitations.
- Package cumulative verified archive.

Do not restart completed checkpoints after interruption.

Save actual changes and update permanent development records at every significant checkpoint.

## 42. Automated regression requirements

Preserve all 207 existing valid automated tests.

Add focused regression tests for new functionality.

Cover:

- Shared action dispatch.
- Menu and ribbon command availability.
- Existing command preservation.
- Workspace switching.
- Dock visibility.
- Layout persistence.
- Explorer population.
- Property inspection.
- Spreadsheet sorting.
- Spreadsheet filtering.
- Clipboard operations.
- Bulk validation.
- Invalid input rejection.
- Stable entity identities.
- Selection synchronization.
- Selection clearing.
- Project switching.
- Analytical invalidation.
- Nonanalytical settings preservation.
- Background worker integration.
- Existing export functions.
- Existing settings dialogs.
- Assessment limitations.

Do not count decorative widget creation as functional verification.

## 43. Numerical regression preservation

Preserve the accepted numerical evidence:

- 548 independent benchmark checks.
- 35 default equilibrium scenarios.
- 30 separately evaluated combinations.
- 2,666,982 exact Phase 4.5 numerical comparisons.
- 216,864 exact Phase 5 governing-record comparisons.

If numerical algorithms, model inputs, or dependencies change, rerun affected computational verification.

If they remain unchanged, retain existing expensive computational evidence with documented justification.

Perform an appropriate full-bridge analysis through the redesigned interface.

Verify that the redesigned GUI presents the same current structural results for the same model and scenario.

Distinguish newly executed tests from retained evidence.

## 44. Native Windows Qt verification

Launch the actual application using the established Windows virtual environment.

Exercise the redesigned interface through controlled native Qt workflows.

Verify:

- Application startup.
- All eight ribbon categories.
- Main menu commands.
- Quick Access Toolbar.
- All five existing workspaces.
- Dockable panels.
- Model Explorer.
- Properties panel.
- Structural spreadsheets.
- Editing and validation.
- Existing load parameters.
- Analysis execution.
- Member inspection.
- Result diagrams.
- Envelopes.
- Academic assessment.
- Existing CSV exports.
- Both calculation PDF variants.
- Existing renderer switching.
- Existing Model View Settings.
- Existing Results View Settings.
- Fullscreen.
- Workspace reset.
- Project save and reopen.
- Clean application shutdown.

Use disposable project data for editing tests.

Distinguish controlled Qt interaction from human-operated GUI verification.

## 45. Visual interface verification

Capture actual screenshots of the implemented application.

Include:

- File ribbon.
- Home ribbon.
- Modify ribbon.
- View ribbon.
- Drawing ribbon.
- Spreadsheets ribbon.
- Advanced ribbon.
- Results ribbon.
- Model workspace.
- Loads workspace.
- Validation workspace.
- Combinations workspace.
- Results workspace.
- Model Explorer.
- Properties panel.
- Representative editable spreadsheet.
- Representative result spreadsheet.
- Model View Settings.
- Results View Settings.
- Academic Steel Assessment.

Visually inspect the screenshots at readable resolution.

Check for:

- Clipped controls.
- Overlapping widgets.
- Unreadable text.
- Excessive blank space.
- Inaccessible commands.
- Incorrect layout.
- Broken icons.
- Misaligned tables.
- Incorrect status information.

Correct confirmed presentation defects through targeted changes.

Do not use conceptual mockups as implementation evidence.

## 46. Final function migration audit

Complete:

`documentation/UI_FUNCTION_MIGRATION_MAP.md`

Every previously working function must have:

- A verified current access location.
- An identified implementation or handler.
- A recorded shortcut where applicable.
- A verification result.

Identify any intentionally relocated, consolidated, or replaced controls.

Explain why the change was necessary.

Verify that the underlying functionality remains accessible.

If an original function cannot be preserved, report the exact blocker and seek authorization before permanently removing it.

Do not silently omit legacy functions.

## 47. Required documentation

Create or update:

- documentation/UI_FUNCTION_MIGRATION_MAP.md
- documentation/UI_ARCHITECTURE.md
- documentation/RIBBON_COMMAND_REFERENCE.md
- documentation/SPREADSHEET_OPERATIONS.md
- documentation/SELECTION_SYNCHRONIZATION.md
- documentation/WORKSPACE_LAYOUT.md
- documentation/phase_instructions/PHASE_7.md
- verification/PHASE_7_BASELINE_AUDIT.md
- verification/PHASE_7_ACCEPTANCE_MATRIX.md
- verification/PHASE_7_GUI_VERIFICATION.md
- verification/PHASE_7_SPREADSHEET_VERIFICATION.md
- verification/PHASE_7_FUNCTION_PRESERVATION.md
- verification/PHASE_7_CHANGED_FILES.md
- verification/PHASE_7_IMPLEMENTATION_REPORT.md
- verification/PHASE_7_TEST_RESULTS.txt
- verification/PHASE_7_CHECKSUMS.txt

Store actual interface verification screenshots in an organized verification directory.

Consolidate overlapping documentation where practical.

Update all permanent project development records.

## 48. Phase 7 acceptance criteria

Phase 7 may be accepted only when:

- The professional menu and ribbon interface is implemented.
- All eight ribbon categories are functional.
- All five original workspaces remain accessible.
- Existing working commands remain accessible.
- Model Explorer and Properties panels are functional.
- Structural spreadsheets support the authorized operations.
- Model editing remains validated.
- Supported selection synchronization works.
- Existing dialogs and settings remain functional.
- Existing analysis and results workflows remain functional.
- Project persistence and isolation are preserved.
- Background workers remain functional.
- The original bridge model remains unchanged.
- Existing numerical behavior remains preserved.
- Applicable automated tests pass.
- Controlled native Windows Qt verification passes.
- Actual interface screenshots are visually inspected.
- The migration map is complete.
- No confirmed unresolved critical or high-severity software defect prevents acceptance.

Do not require Phase 8 renderer improvements for Phase 7 acceptance.

Document renderer-specific limitations separately.

Human-operated verification must remain separately classified where not performed.

## 49. Final checkpoint and cumulative archive

Save all implementation changes in the actual project files.

Create a clean local Git checkpoint.

Suggested final commit message:

`Implement and verify MABE-inspired structural interface and spreadsheets`

If Phase 7 acceptance criteria are satisfied, create:

`C:\Projects\Forth_Bridge_Phase7_Verified.zip`

Include the complete cumulative project:

- Source code.
- Model data.
- Interface resources.
- Dependencies.
- Launchers.
- Tests.
- Documentation.
- Verification records.
- Migration map.
- Actual interface screenshots.

Exclude unnecessary caches, temporary files, and virtual environment contents.

Verify ZIP integrity, nested paths, full inventory, audit checksums, and SHA-256.

Preserve all earlier verified archives.

If implementation remains incomplete, create a clearly labeled cumulative partial archive and clean recoverable checkpoint.

Do not classify partial implementation as complete.

## 50. Final implementation report

Provide a comprehensive implementation report containing:

1. Phase 7 completion status.
2. Completed interface architecture.
3. Implemented menu categories.
4. Implemented ribbon categories.
5. Preserved workspace functions.
6. Model Explorer functionality.
7. Properties panel functionality.
8. Spreadsheet functionality.
9. Modeling and drawing functionality.
10. Selection synchronization results.
11. Existing function migration coverage.
12. Existing dialog preservation.
13. Keyboard shortcut preservation.
14. Confirmed defects and corrections.
15. Native Windows Qt verification.
16. Visual interface verification.
17. Automated test results.
18. Newly executed numerical verification.
19. Retained numerical evidence.
20. Remaining software limitations.
21. Human-operated verification limitations.
22. Phase 8 integration requirements.
23. Changed files.
24. Final branch and commit hash.
25. Working tree status.
26. Archive path.
27. Archive inventory.
28. Audit checksum results.
29. SHA-256 checksum.
30. Phase 8 readiness.

Include actual screenshot paths so the user can inspect the implemented interface.

## 51. Final execution instruction

Proceed with actual Phase 7 implementation.

Prioritize functionality, usability, preservation, and verification.

Do not merely make the application look like professional structural software.

Make its supported commands, modeling operations, spreadsheets, settings, analysis workflows, and result inspection function as an integrated professional application.

Preserve what works.

Fix what is incorrect.

Add what is missing.

Improve what is necessary.

Verify everything affected.

Do not unnecessarily modify the structural solver.

Do not push.

Do not merge.

Do not begin Phase 8 without separate authorization.

Proceed.