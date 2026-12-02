# PHASE 7 — TARGETED COMPLETION AND MABE-INSPIRED INTERFACE ENHANCEMENTS

## 1. Current accepted development checkpoint

Continue directly from the following local checkpoint:

Repository:
`C:\Projects\Forth_Bridge_Project`

Branch:
`phase-7-interface-and-spreadsheets`

Commit:
`2b4d5a3ec43c807de331d0e42cc52166d70805c9`

Current working tree: clean.

Current verification evidence:

- 213 passing automated tests.
- 23,305,785 exact recovered display-value comparisons against Phase 6.
- All 35 default scenarios compared.
- 160 baseline connection sites mapped.
- Native Windows Qt verification completed for the reported workflows.
- Detached A→B→A project isolation verified.
- 363-file partial archive with 362 verified payload hashes.

Current archive:
`C:\Projects\Forth_Bridge_Phase7_Targeted_Partial.zip`

SHA-256:
`28a7fe323110e98702ea39ab81be05d091e5ff8adade4a69d2447f9102ff1b18`

Phase 7 remains partial. Phase 8 has not started.

Preserve this checkpoint and all existing valid verification evidence.

Do not restart Phase 7.

## 2. Primary objectives

Complete the remaining Phase 7 implementation requirements while incorporating the latest MABE 6.15.0 interface references.

Prioritize:

1. Engineering icon buttons.
2. Professional ribbon command organization.
3. Compact viewport toolbars.
4. Remaining manual-load spreadsheets.
5. Individual command behavior verification.
6. Shortcut and editor-focus verification.
7. Targeted high-DPI usability improvements.
8. Preservation of all existing functions.

Implement everything directly into the actual project files.

Do not unnecessarily rewrite completed features.

## 3. Inspect before implementing

Inspect the current source code and existing Phase 7 implementation.

Identify which requested interface features are already implemented, partially implemented, or missing.

Reuse existing widgets, actions, callbacks, settings, spreadsheets, and selection mechanisms.

Do not create duplicate ribbon systems, Properties panels, Explorer panels, result providers, or model-editing functions.

Only modify existing working components where necessary to complete the requirements.

## 4. Engineering icon system

Implement a consistent engineering-specific icon system using local SVG assets or equivalent scalable vector resources.

Use an existing resource directory or create:

`assets/icons/`

Implement centralized icon loading and reuse.

Provide appropriate icons for:

- New, Open, Save, Save As.
- Run Analysis.
- Node, Member, Support.
- Material and Section.
- Select, Move, Copy, Delete.
- Rotate, Pan, Zoom In, Zoom Out, Zoom Extents, Zoom Box.
- Isometric and standard orientations.
- Grid, Global Axes, Labels.
- Wireframe and Shaded View.
- Visibility and Isolation.
- Nodal Load, Point Load, Distributed Load.
- Gravity, Wind, Seismic, Thermal.
- Load Cases and Combinations.
- Axial Force.
- Shear Force.
- Bending Moment.
- Torsion.
- Deflection.
- Support Reactions.
- Envelopes.
- Assessment.
- Spreadsheet operations.
- Reports and exports.
- Material Take-Off.
- Member Detail Report.

Use engineering symbols where appropriate rather than generic unrelated icons.

Ensure consistent sizing, spacing, high-DPI scaling, tooltips, checked states, disabled states, and offline resource availability.

Use approximately 16–20 px icons for compact toolbars and 24–32 px icons for ribbon commands, subject to actual layout requirements.

Do not use emojis as permanent engineering icons.

Do not introduce unnecessary dependencies or copy proprietary MABE graphical assets.

## 5. Ribbon organization

Retain and improve the existing eight ribbon categories:

- File
- Home
- Modify
- View
- Drawing Tools
- Spreadsheets
- Advanced
- Results

Organize existing commands into visually separated functional groups with engineering icons, concise labels, and group captions.

Follow the general organization demonstrated by MABE 6.15.0.

File:
Project management, import/export, reporting, application settings.

Home:
Selection, model entities, analysis, validation, results access.

Modify:
Geometry editing, property assignment, bulk editing.

View:
Orientation, navigation, visibility, rendering settings, window management.

Drawing Tools:
Node/member creation, grid, working plane, supported constraints.

Spreadsheets:
Model data, loading data, results, spreadsheet operations.

Advanced:
Existing load parameters, material and section libraries, benchmarks, diagnostics, academic assessment.

Results:
Scenario selection, force diagrams, displacements, reactions, envelopes, assessment, reporting.

Retain all five existing workspaces.

Do not add unsupported commands simply to reproduce the appearance of MABE.

Use shared QAction objects or equivalent existing mechanisms so menus, ribbon buttons, keyboard shortcuts, and viewport controls invoke the same underlying operations.

## 6. Quick-access and viewport toolbars

Inspect and improve the existing toolbar implementation.

Provide compact quick-access controls for commonly used project, analysis, navigation, and export operations.

Provide a vertical viewport toolbar with engineering icons for supported selection, navigation, visibility, isolation, grid, axes, labels, and display operations.

Provide a compact viewport header containing:

- Standard orientation controls.
- Isometric view.
- Projection selection.
- Loading or result type.
- Basic load case selector.
- Load combination selector.
- Envelope scope selector where supported.
- Node, label, and support visibility controls.

Provide a compact results toolbar below the viewport with:

- Undeformed Model.
- Deformed Shape.
- Reactions.
- Axial.
- Shear.
- Moment.
- Torsion.
- Assessment.
- Contour where supported.

Use component dropdowns for shear, moment, and reaction quantities.

Reuse existing result providers and display settings.

Do not introduce conflicting renderer-specific state.

Defer unsupported OpenGL-dependent behavior to Phase 8.

## 7. Properties and Explorer refinement

Preserve the existing implemented Properties and Explorer functionality.

Use the MABE-inspired arrangement:

- Properties panel on the left.
- Main visualization workspace in the center.
- Model and Results Explorer on the right.
- Diagnostics and status at the bottom.

Where necessary, refine the default docking arrangement, panel sizing, group headings, and navigation.

Preserve docking, resizing, visibility, layout restoration, and selection synchronization.

Ensure selecting an Explorer category opens the correct existing workspace or spreadsheet.

Display actual project and selected-entity information.

For multiple selections, display the selection count and shared or mixed properties where supported.

Do not rebuild these panels if the existing implementation already satisfies the requirements.

## 8. Complete dedicated manual-load spreadsheets

Complete the remaining dedicated editing tables for:

- Manual nodal forces and moments.
- Member point loads.
- Member distributed loads.

Provide appropriate access to supported thermal load information and parameters.

Reuse the existing validated manual-load editing infrastructure.

Include applicable operations:

- Add.
- Edit.
- Delete.
- Copy.
- Paste.
- Sort.
- Filter.
- Search.
- CSV export.

Preserve entity identifiers, load-case associations, directions, signed magnitudes, units, and member station locations.

Validate all edits before committing changes.

Reject invalid or incomplete bulk transactions without partially modifying the project.

Mark analytical results stale when analytical loading inputs change.

Do not alter the existing nine default load formulations or combination definitions.

## 9. Complete command migration verification

Use the existing mapping of 160 baseline connection sites.

Update:

`documentation/UI_FUNCTION_MIGRATION_MAP.md`

Record the icon resource and new access location for applicable commands.

Complete the outstanding behavioral verification.

Confirm that existing commands remain accessible and invoke their intended operations.

Where commands share an identical QAction or verified handler, use appropriately grouped verification evidence rather than repeating identical expensive workflows unnecessarily.

Perform actual behavioral tests for commands with distinct functionality, especially editing, analysis, persistence, settings, exports, selection, and stale-result protection.

Do not treat source mapping alone as proof of functional behavior.

## 10. Shortcut and editor-focus verification

Preserve all existing supported shortcuts, including:

- Q — Rotate.
- W — Pan.
- R — Run Analysis.
- F11 — Fullscreen.

Verify that application shortcuts do not interfere with text entry, numeric editors, spreadsheet cells, search fields, or active dialogs.

Verify synchronization between menu commands, ribbon buttons, viewport controls, and settings.

Confirm correct enabled, disabled, and checked states.

## 11. Targeted high-DPI improvements

Address the reported remaining issues:

- Closely spaced axis labels.
- Horizontal scrolling in the Model toolbar.
- Potential ribbon crowding at narrow window widths.

Use compact grouping, appropriate overflow controls, scalable icons, and readable labels.

Do not reduce the usable structural viewport unnecessarily.

Retain the ability to show both docks and the bridge at 200% scaling.

Inspect representative layouts at 100%, 125%, 150%, and 200% where the environment permits.

Avoid unnecessary application-wide styling rewrites.

## 12. Preserve numerical verification

The existing 23,305,785 exact recovered display-value comparisons are valuable verification evidence.

Retain this evidence if the relevant numerical providers, solver, model inputs, dependencies, and recovery paths remain unchanged.

Do not repeat the entire comparison solely because icon resources, layout, or other presentation-only components changed.

Perform targeted numerical regression checks for any affected data paths.

Repeat broader numerical verification only when justified by actual changes to numerical behavior or inputs.

Preserve all 213 existing passing tests and add focused regressions for newly implemented functionality.

## 13. Preserve future phase requirements

Record the latest MABE reference requirements in the appropriate existing phase instructions.

Phase 8:

- Complete OpenGL and Matplotlib functional parity.
- Improve shading, colors, grids, axes, labels, loads, force diagrams, reactions, deflection, navigation, and selection.
- Verify high-DPI picking and camera preservation.
- Remove PyVista from the renderer selection.
- Make OpenGL the default for Loads and Model after verification.
- Retain Matplotlib as an alternative and fallback.

Phase 9:

- Dedicated Member Detail Report.
- Previous/next member navigation and scenario selection.
- Eight diagrams: local Y and Z deflection, N, Vy, Vz, T, My, Mz.
- Signed extrema and governing scenario/station information.
- Expandable academic assessment details.
- Material Take-Off grouped by material, section, and category.
- Quantity, length, volume, nominal weight, and self-weight reconciliation.

Phase 10:

- Selected-member report inclusion.
- Material Take-Off report integration.
- Calculation PDF and coordinated vector drawings.
- Print and HTML export where practical.

Do not prematurely implement unsupported numerical methods or begin unauthorized later phases.

Do not copy MABE model properties, numerical results, code-check values, or engineering assumptions into our project.

Preserve Phase 6 assessment limitations. Unverified resistance and utilization must remain unavailable.

## 14. Targeted verification and screenshots

Verify all new or modified functionality.

Capture actual application screenshots showing:

- Eight ribbon categories with implemented icons.
- Main workspace arrangement.
- Properties and Explorer panels.
- Vertical viewport toolbar.
- Compact results toolbar.
- Scenario selectors.
- Dedicated manual-load spreadsheets.
- Representative high-DPI layouts.

Verify icon assets are included in the project resources and future archives.

Exercise representative native Windows workflows.

Clearly distinguish automated native Qt verification from human-operated GUI verification.

Do not substitute mockups for actual application screenshots.

## 15. Development constraints

Preserve all working functionality.

Do not unnecessarily alter:

- Bridge geometry.
- Connectivity.
- Material and section assignments.
- Solver architecture.
- Load formulations.
- Combination factors.
- Force and displacement recovery.
- Envelope calculations.
- Assessment logic.
- Project persistence.
- Export protections.
- Dependency pins.

Maintain recoverable local checkpoints.

Update the existing development records and migration audit without creating unnecessary duplicate documentation.

The submission target remains December 2, 2026, Philippine time.

Prioritize essential implementation and verification over optional cosmetic refinements.

## 16. Completion report

After completing this targeted continuation, report:

- Starting and ending commits.
- Files created and modified.
- Icon resources implemented.
- Ribbon and toolbar improvements.
- Manual-load spreadsheet completion.
- Command migration verification status.
- Shortcut and editor-focus results.
- High-DPI improvements.
- Automated and native Windows verification results.
- Actual screenshot paths.
- Numerical evidence retained or newly executed.
- Remaining defects, limitations, and acceptance gates.
- Working tree status.
- Whether Phase 7 is ready for bounded final closeout.

Save all completed changes into the actual cumulative project files and create a recoverable local commit.

Preserve existing archives.

Do not claim final Phase 7 acceptance prematurely.

Do not push, merge, or begin Phase 8.

Proceed directly from the current checkpoint.
