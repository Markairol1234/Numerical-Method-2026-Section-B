# PHASE 7 — SUPPLEMENTARY SECTION 28
# MODEL EXPLORER VISIBILITY AND WORKSPACE RESTORATION

## 28.1. Newly reported interface defect

The user has supplied an actual application screenshot:

`image(20261126-234707).png`

The screenshot shows that the Model Explorer is no longer visible in the main application workspace.

The Properties panel remains visible on the right side.

The single ribbon navigation and all five workspace tabs remain visible.

Investigate and resolve this issue before final Phase 7 bounded acceptance.

Continue from the latest checkpoint:

`50c5590d1b06034ea0f3e9ad439ce849f145a3b7`

Branch:

`phase-7-interface-and-spreadsheets`

Current automated regression baseline: 221 passing tests.

## 28.2. Investigate the actual root cause

Inspect the current implementation of the Model Explorer and its dock widget.

Determine whether the missing Model Explorer is caused by:

- Incorrect default dock visibility.
- Previously saved workspace preferences.
- Incorrect QSettings restoration.
- Incorrect dock registration.
- Incorrect dock object name.
- Incorrect workspace initialization.
- Incorrect dock visibility action state.
- A floating dock positioned outside the visible screen.
- A collapsed or zero-width dock.
- Workspace switching behavior.
- Ribbon or traditional menu migration.
- Reset Workspace Layout behavior.
- Another confirmed implementation defect.

Do not assume that the Model Explorer has been deleted merely because it is not visible.

Inspect the actual source and reproduce the reported condition.

## 28.3. Restore the required default workspace layout

Ensure that a fresh application launch with default workspace preferences displays:

- Properties panel on the left.
- Central application workspace.
- Model Explorer on the right.

Retain the existing MABE-inspired organization.

Both side panels must remain:

- Dockable.
- Movable.
- Resizable.
- Floatable.
- Hideable.
- Restorable.

Preserve intentional user-defined workspace arrangements.

Do not force the default arrangement on every launch when a valid saved user preference exists.

## 28.4. Preserve all Model Explorer functionality

Restore or preserve the existing Model Explorer implementation, including its supported:

- Project information.
- Node records.
- Member records.
- Support records.
- Material records.
- Section records.
- Load cases.
- Load combinations.
- Result navigation.
- Search.
- Filtering.
- Tree expansion and collapse.
- Entity selection.
- Graphical selection synchronization.
- Properties synchronization.
- Context commands.
- Horizontal scrolling.
- Record counts.

Verify the applicable reference model counts:

- 861 nodes.
- 2,008 members.
- 16 supports.
- 1 material.
- 14 sections.
- 9 basic load cases.

Do not create a competing Model Explorer implementation.

Reuse the existing widget, data models, actions, callbacks, and selection synchronization.

## 28.5. Correct dock visibility and restoration commands

Ensure that the Model Explorer can be restored through the existing:

- View ribbon.
- Commands dropdown.
- Dock visibility controls.
- Reset Workspace Layout command.

The Model Explorer visibility action must accurately reflect its actual visibility state.

Verify that closing the dock does not permanently remove access to it.

Verify that the dock can be restored when the ribbon is collapsed.

Reset Workspace Layout must restore both Properties and Model Explorer to their documented default positions and usable dimensions.

Do not restore the duplicated traditional menu as a workaround.

## 28.6. Verify workspace switching and persistence

Verify Model Explorer behavior across:

- Loads.
- Validation.
- Combinations.
- Results.
- Model.

Ensure that switching workspaces does not unintentionally hide or destroy the Model Explorer.

Preserve intentional visibility preferences.

Verify:

- Fresh default launch.
- Launch with existing saved preferences.
- Hide and restore.
- Dock and undock.
- Move between dock areas.
- Resize.
- Reset Workspace Layout.
- Close and reopen the application.
- Open another project and return to the reference project.
- Ribbon collapse and expansion.

Ensure that saved floating dock geometry cannot make the Model Explorer permanently inaccessible when screen dimensions or display scaling change.

## 28.7. Responsive layout and native Windows verification

Verify the Model Explorer at Windows display scaling levels:

- 100%.
- 125%.
- 150%.
- 200%.

Ensure that:

- Both side panels can remain visible.
- The central workspace remains usable.
- Dock widths are reasonable.
- Tree labels and record counts remain accessible.
- Horizontal and vertical scrolling remain functional.
- Dock controls remain accessible.
- The Model Explorer can be restored from an invalid or off-screen floating position.

Capture actual native Windows screenshots showing the corrected workspace.

Include representative Model and Validation workspace screenshots with both side panels visible.

Do not substitute schematic illustrations for implementation evidence.

## 28.8. Additional Validation layout observation

The supplied screenshot also shows nested scrolling within the Validation workspace and partially visible benchmark rows.

Inspect whether this is caused by unnecessary table row height, fixed minimum heights, or inefficient layout allocation.

Where a confirmed Phase 7 usability defect exists, apply the smallest appropriate correction.

Preserve access to all nine load-case validation rows and all three benchmark records.

Do not require every record to be simultaneously visible at every display scale.

Do not unnecessarily redesign the Validation workspace.

## 28.9. Regression and preservation

Add focused regression coverage for the confirmed Model Explorer defect.

Verify default visibility, dock restoration, visibility action synchronization, and workspace layout reset.

Preserve:

- All 221 previously passing automated tests.
- All eight ribbon categories.
- All 49 ribbon controls.
- All five workspaces.
- All 46 SVG assets.
- Section 27 navigation correction.
- Commands dropdown.
- Existing spreadsheet corrections.
- Existing keyboard-focus corrections.
- Existing analytical implementation.
- Existing model data.
- Existing numerical verification evidence.
- Existing dependency pins.
- Protected user-generated PDF and CSV files.

Do not unnecessarily alter any working function.

## 28.10. Acceptance and documentation

Add this newly reported issue to:

`documentation/SCREENSHOT_DEFECT_REGISTER.md`

Update:

- `documentation/UI_FUNCTION_MIGRATION_MAP.md`
- `verification/PHASE_7_FINAL_ACCEPTANCE.md`
- `DEVELOPMENT_PROGRESS.md`
- `TASK_TRACKER.md`
- Other applicable existing development records.

Report:

1. Confirmed cause of the missing Model Explorer.
2. Actual source files changed.
3. Default dock arrangement.
4. Model Explorer visibility and restoration behavior.
5. Reset Workspace Layout outcome.
6. Selection synchronization outcome.
7. Workspace switching outcome.
8. Saved preference behavior.
9. Native Windows high-DPI verification.
10. Actual screenshot paths.
11. Automated regression results.
12. Remaining limitations.

Do not mark this issue resolved solely because the Model Explorer appears once.

Verify reliable visibility, accessibility, restoration, and functional preservation.

Integrate this supplementary Section 28 into the accompanying Remaining Verification Gates Only instruction.

Complete both within the same targeted Phase 7 closeout cycle.

Do not restart Phase 7.

Do not begin Phase 8.

Do not push or merge.

Maintain the December 2, 2026 delivery target.

Implement all necessary corrections directly in the actual application files.