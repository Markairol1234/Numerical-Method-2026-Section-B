# PHASE 7 — SECTION 27: ELIMINATE DUPLICATED MENU AND RIBBON NAVIGATION

## 27.1. Authorization and current baseline

Continue the existing Phase 7 corrective implementation directly in:

`C:\Projects\Forth_Bridge_Project`

Branch:

`phase-7-interface-and-spreadsheets`

Latest corrective checkpoint:

`821f60df85c3814b82734446e34f86d82eae8785`

This instruction supplements the existing Phase 7 Sections 1–26.

Unlike the 42-section master corrective requirements reference, this supplementary Section 27 is an active implementation instruction for Phase 7.

Do not restart Phase 7, discard completed work, or unnecessarily modify existing working functions.

## 27.2. User-reported interface defect

The user identified that the traditional top menu bar duplicates the same eight categories already displayed in the application's ribbon interface:

- File
- Home
- Modify
- View
- Drawing
- Spreadsheets
- Advanced
- Results

The current application therefore presents two separate navigation rows containing substantially identical categories.

This creates unnecessary visual redundancy, consumes valuable vertical workspace space, and makes the interface less consistent with the supplied MABE structural software reference.

Correct this defect during Phase 7.

Inspect the actual current implementation before making changes.

## 27.3. Required application interface hierarchy

Organize the main application interface using the following hierarchy:

1. Compact application title bar.
2. Compact quick-access toolbar.
3. Single primary ribbon navigation row.
4. Grouped ribbon commands with engineering icons and labels.
5. Existing workspace navigation tabs.
6. Central structural workspace with dockable side panels.
7. Collapsible diagnostics area.
8. Compact status bar.

The single primary ribbon navigation must retain:

**File | Home | Modify | View | Drawing | Spreadsheets | Advanced | Results**

Do not display a second traditional menu row containing these same categories by default.

Follow the previously supplied MABE reference for functional organization and efficient use of workspace, while retaining the Forth Bridge application's original visual identity.

## 27.4. Remove redundant visual navigation, not functionality

Remove or hide the duplicated traditional menu bar by default.

Retain the existing ribbon as the primary command navigation system.

Before removing or hiding the traditional menu bar, audit every existing menu action and verify whether it is accessible through:

- Ribbon commands.
- Ribbon dropdowns.
- Quick-access toolbar.
- Context menus.
- Keyboard shortcuts.
- Accessible overflow menus.
- Appropriate settings or dialogs.

Migrate any menu-exclusive function to its appropriate accessible location.

Do not delete an existing function simply because its original menu presentation is being removed.

Preserve:

- Existing QAction instances.
- Shared command handlers.
- Signal connections.
- Existing callbacks.
- Keyboard shortcuts.
- Enabled and disabled states.
- Checked and unchecked states.
- Existing validation behavior.
- Existing project operations.
- Existing analysis functions.
- Existing model editing functions.
- Existing result inspection functions.
- Existing export and report functions.

Verify that hiding the menu bar does not unintentionally disable its associated keyboard shortcuts.

Ensure shared actions remain properly registered with the main application window or appropriate active widgets.

Do not create duplicate QAction implementations when an existing shared action can be reused.

## 27.5. Preserve the quick-access toolbar

Retain a compact quick-access toolbar for frequently used commands.

Include existing supported functions such as:

- New Project.
- Open Project.
- Save Project.
- Save As.
- Run Analysis.
- Zoom Extents.
- Fullscreen.

Retain other existing verified quick-access commands where appropriate.

Use consistent icon sizes, recognizable engineering icons, accessible names, and descriptive tooltips.

Preserve the existing local SVG assets.

Do not recreate the previously removed oversized REV. 3 application banner or duplicate large Run Analysis and Fullscreen buttons.

The quick-access toolbar must remain compact and must not introduce another full navigation row.

## 27.6. Preserve all eight ribbon categories

Retain the existing ribbon categories and organize their commands into appropriate functional groups.

### File

- New Project.
- Open Project.
- Save.
- Save As.
- Supported import functions.
- Supported export functions.
- Calculation reports.
- Existing project-management functions.

### Home

- Selection.
- Model entities.
- Nodes.
- Members.
- Supports.
- Project information.
- Run Analysis.
- Validation.
- Benchmarks.

### Modify

- Validated editing.
- Duplication.
- Deletion.
- Material assignment.
- Section assignment.
- Supported bulk operations.

### View

- Standard orientations.
- Isometric view.
- Rotate.
- Pan.
- Zoom.
- Zoom Extents.
- Zoom Box.
- Projection.
- Visibility.
- Model View Settings.
- Results View Settings.
- Panels.
- Fullscreen.

### Drawing

- Supported drawing tools.
- Node creation.
- Member creation.
- Coordinate entry.
- Grid settings.
- Supported snapping.
- Supported drawing constraints.

### Spreadsheets

- Nodes.
- Members.
- Supports.
- Materials.
- Sections.
- Load cases.
- Manual loads.
- Load combinations.
- Result spreadsheets.
- Other existing supported spreadsheet categories.

### Advanced

- Existing advanced load parameters.
- Wind.
- Seismic.
- Thermal.
- Benchmarks.
- Academic assessment configuration.

### Results

- Result scenarios.
- Displacements.
- Reactions.
- Axial forces.
- Shear forces.
- Bending moments.
- Torsion.
- Result envelopes.
- Member inspection.
- Academic assessment.
- Display settings.
- Result exports.

Do not introduce unsupported engineering modules merely to populate the ribbon.

Preserve the existing implementation of working commands.

## 27.7. Preserve the five workspace tabs

Retain the existing workspace tabs:

- Loads.
- Validation.
- Combinations.
- Results.
- Model.

The ribbon and workspace tabs serve different purposes.

Ribbon tabs organize commands and operations.

Workspace tabs organize the actual application content and engineering workflows.

For example, the Results ribbon contains result-related commands, while the Results workspace displays engineering results.

Do not remove the Results workspace simply because a Results ribbon category also exists.

Preserve all five existing workspaces and their functionality.

## 27.8. Improve ribbon layout and responsiveness

Retain and verify:

- Grouped engineering icons.
- Readable command labels.
- Group captions.
- Group separators.
- Active ribbon-tab highlighting.
- Appropriate hover states.
- Appropriate checked states.
- Appropriate disabled states.
- Dropdown indicators.
- Descriptive tooltips.
- Ribbon collapse and expansion.
- Responsive command overflow.

When the application window becomes smaller, commands must remain accessible through appropriate overflow behavior or scrolling.

Do not permanently hide commands because of limited horizontal space.

Avoid:

- Excessive blank ribbon space.
- Unnecessarily large command buttons.
- Repeated navigation categories.
- Unnecessary duplicate controls.
- Truncated command labels.
- Overlapping icons.
- Inaccessible overflow commands.

Use the existing MABE-inspired organization while retaining the application's original visual identity.

Do not unnecessarily replace the existing 46 SVG assets or working ribbon architecture.

## 27.9. Optional legacy menu compatibility

If necessary for compatibility or accessibility, retain an optional legacy menu visibility setting.

However:

- The duplicated traditional menu must be hidden by default.
- The ribbon must remain the primary command navigation.
- Enabling the legacy menu must be an explicit user preference.
- The optional setting must not interfere with ribbon functionality.
- Existing shortcuts must work regardless of legacy menu visibility.
- The default interface must not display two identical navigation rows.

Do not introduce a complex secondary navigation system when the existing shared actions can support the required behavior.

## 27.10. Maximize usable structural workspace

Use the space recovered from removing the duplicated navigation row to improve:

- Central model viewport height.
- Loads workspace visualization.
- Validation table visibility.
- Results table visibility.
- Member result diagram visibility.
- Spreadsheet workspace area.
- Properties panel readability.
- Model Explorer usability.

Ensure the recovered space is actually allocated to the application content rather than becoming unused padding or blank margins.

Use appropriate Qt layout stretch factors, size policies, margins, and splitter behavior.

Preserve the recently implemented improvements to:

- Spreadsheet window sizing.
- Numeric sorting.
- Stable spreadsheet row identity.
- Validation workspace layout.
- Results workspace layout.
- Structured Properties presentation.
- Explorer horizontal scrolling.
- Model Editor preview proportions.

Do not unnecessarily rewrite the existing application architecture.

## 27.11. Preserve keyboard and editor-focus behavior

Verify that the navigation correction does not interfere with:

- Q for Rotate.
- W for Pan.
- R for Run Analysis.
- E for Expand Viewer, where implemented.
- F11 for Fullscreen.
- Existing project-management shortcuts.
- Existing copy and paste shortcuts.
- Existing spreadsheet editing shortcuts.
- Tab navigation.
- Enter and Escape behavior.

Application-level shortcuts must not improperly intercept normal text or numerical input while an editor has focus.

Verify appropriate behavior when focus is inside:

- Numeric input fields.
- Text input fields.
- Search fields.
- Spreadsheet cells.
- Dropdown controls.
- Modal dialogs.
- Nonmodal dialogs.

Preserve all existing verified editor-focus corrections.

## 27.12. Native Windows acceptance verification

Verify the updated interface at representative window sizes and Windows display scaling levels:

- 100%.
- 125%.
- 150%.
- 200%.

Confirm that:

1. Only one primary row of the eight ribbon categories is visible by default.
2. The traditional duplicated menu bar is no longer displayed by default.
3. All existing ribbon categories remain available.
4. All five existing workspaces remain available.
5. Every previously accessible functional command remains accessible.
6. No menu-exclusive command has been lost.
7. Existing shared QAction behavior remains correct.
8. Existing keyboard shortcuts remain functional.
9. Editor-focus behavior remains correct.
10. Ribbon collapse and expansion work.
11. Ribbon overflow commands remain accessible.
12. Quick-access commands remain functional.
13. Properties and Model Explorer remain dockable.
14. The central workspace gains usable vertical space.
15. Spreadsheet accessibility remains correct.
16. Validation and Results layout improvements remain intact.
17. The application launches and closes normally.
18. No structural model data or numerical results are modified by the interface correction.

Capture and visually inspect actual application screenshots.

Use existing before-correction screenshots where available and capture representative after-correction screenshots.

Do not use schematic mockups as implementation evidence.

Distinguish controlled native Windows GUI verification from human-operated verification.

## 27.13. Regression and numerical preservation

Preserve all 219 previously passing automated tests.

Add focused regression tests covering:

- Default traditional menu visibility.
- Single primary ribbon navigation.
- Command accessibility.
- Menu-exclusive command migration.
- Shared QAction behavior.
- Shortcut preservation.
- Editor-focus behavior.
- Ribbon collapse and overflow.
- Workspace layout preservation.

Run the applicable automated test suite.

Do not unnecessarily repeat expensive numerical verification when the analytical implementation remains unchanged.

Preserve:

- Original structural model geometry.
- Node and member connectivity.
- Materials and sections.
- Support conditions.
- Structural solver.
- Load calculations.
- Combination factors.
- Internal force recovery.
- Displacement calculations.
- Result envelopes.
- Academic assessment limitations.
- Existing dependency pins.

This is an interface correction, not an authorization to modify structural calculations.

## 27.14. Documentation requirements

Update the existing:

- `documentation/UI_FUNCTION_MIGRATION_MAP.md`
- `documentation/SCREENSHOT_DEFECT_REGISTER.md`
- `verification/PHASE_7_FINAL_ACCEPTANCE.md`
- `DEVELOPMENT_PROGRESS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `VERIFICATION.md`
- `CHANGELOG.md`

Record:

- Confirmed cause of duplicated navigation.
- Actual interface changes.
- Affected source files.
- Migrated menu-exclusive commands.
- Preserved functions and shortcuts.
- Before-and-after workspace dimensions where practical.
- Automated regression results.
- Native Windows GUI verification results.
- Actual screenshot paths.
- Remaining limitations.

Do not create unnecessary duplicate documentation.

## 27.15. User-file and repository protection

Preserve the existing branch and verified checkpoints.

Preserve the pre-existing modified calculation PDF and three untracked CSV files.

Do not overwrite, delete, revert, or stage these user-generated files.

Retain their existing backup.

Include only intended implementation and verification changes in subsequent commits and packages.

Do not push or merge without explicit authorization.

## 27.16. Required completion evidence

Report:

1. Whether the duplicated traditional menu has been removed or hidden by default.
2. Whether all eight ribbon categories remain available.
3. Whether all five workspace tabs remain available.
4. Which menu-exclusive commands required migration.
5. Whether existing shortcuts remain functional.
6. Whether editor-focus behavior remains correct.
7. Whether the workspace gained usable vertical space.
8. Actual changed source files.
9. Automated regression results.
10. Native Windows high-DPI verification results.
11. Before-and-after screenshot paths.
12. Remaining limitations or unresolved defects.

Do not mark this requirement complete merely because the traditional menu is no longer visible.

Functional preservation and verification are mandatory.

## Final supplementary instruction

Integrate this Section 27 into the existing Phase 7 corrective implementation.

Implement the correction directly in the actual application files.

Do not restart Sections 1–26.

Do not create a competing implementation or duplicate existing functions.

Do not unnecessarily repeat previously completed verification.

Include all verified changes in the next cumulative Phase 7 package.

Do not start Phase 8 without further authorization.

Maintain the December 2, 2026, Philippine time delivery target.

Preserve what works. Fix what is incorrect. Add what is missing. Improve what is necessary. Verify everything affected.