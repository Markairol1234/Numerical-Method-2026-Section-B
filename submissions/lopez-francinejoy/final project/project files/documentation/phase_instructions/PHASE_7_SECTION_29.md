# FORTH BRIDGE STRUCTURAL SOFTWARE
# PHASE 7 — SUPPLEMENTARY SECTION 29
# FINAL INTERFACE CONSOLIDATION, WORKSPACE ALIGNMENT, AND VISUAL CONSISTENCY

## 29.1. Current baseline and implementation authorization

Continue directly in the actual repository:

`C:\Projects\Forth_Bridge_Project`

Current branch:

`phase-7-interface-and-spreadsheets`

Latest accepted Phase 7 checkpoint:

`00216607971c000d41bdeebf6a1c01de7ba6800a`

Latest verified cumulative archive:

`C:\Projects\Forth_Bridge_Phase7_Verified.zip`

Archive SHA-256:

`ead17ec5bac870db50c7ed742c1aa3ff3c00b23b897d894c6c163f4fadad9c7c`

Current baseline:

- 222 passing automated tests.
- Zero failures or skips.
- 531 packaged files.
- 530 verified payload hashes.
- 46 SVG assets.
- 23,305,785 previously verified exact numerical comparisons across 35 scenarios.
- Phase 7 bounded automated software acceptance previously passed.
- Phase 8 has not started.

The user has subsequently performed actual application inspection and identified additional interface defects and design improvements.

This supplementary instruction authorizes targeted implementation of these newly reported requirements before proceeding to Phase 8.

Do not restart Phase 7.

Do not repeat the entire previous Phase 7 acceptance process.

Reopen only the acceptance requirements affected by these corrections.

Implement all authorized changes directly in the actual application files.

## 29.2. Inspect the newly supplied screenshots

Review the user-supplied screenshots:

- `image(20261127-000317).png`
- `image(20261127-000350).png`
- `image(20261127-000402).png`
- `image(20261127-000508).png`
- `image(20261127-000611).png`
- `image(20261127-000709).png`
- `image(20261127-001304).png`
- `image(20261127-001337).png`
- `image(20261127-001355).png`
- `image(20261127-001500).png`

The screenshots and subsequent user observations establish the following requirements:

1. Large project-management buttons duplicate the compact Quick Access icons.
2. Calculation Report occupies unnecessary ribbon space.
3. The File ribbon requires a more compact navigation design.
4. Model Explorer remains missing during the user's actual application launch.
5. Properties extends upward alongside the ribbon.
6. Both side panels should align with the central workspace boundaries.
7. The ribbon should span the full application width.
8. Viewport text changes apparent size or position during model zoom.
9. Load-case titles and descriptions have insufficient vertical spacing.
10. Load-case descriptions and magnitude/direction text should be smaller.
11. Overall application spacing requires greater consistency.

Inspect the actual implementation and reproduce the reported behavior.

Do not assume that previous automated acceptance disproves the user's actual observations.

Distinguish visually confirmed symptoms from confirmed implementation causes.

## 29.3. Remove redundant large project-management buttons

Remove the following oversized controls from the File ribbon command area:

- New Project.
- Open Project.
- Save Project.
- Save As.

These commands already exist in the compact Quick Access toolbar.

The user explicitly wants to eliminate their redundant large visual presentation.

Remove only the redundant presentation controls.

Preserve:

- Existing QAction instances.
- Existing command handlers.
- Existing callbacks.
- Keyboard shortcuts.
- Project creation.
- Project opening.
- Project saving.
- Save As behavior.
- Unsaved-change protection.
- Validation.
- Error handling.
- Existing project dialogs.
- Existing project persistence.
- Existing command availability conditions.

Do not remove or weaken any underlying project-management function.

## 29.4. Relocate Calculation Report to Quick Access

Remove the existing large Calculation Report ribbon button.

Add a compact Calculation Report icon to the Quick Access toolbar.

The icon must:

- Match the existing toolbar icon dimensions.
- Use the existing local SVG visual language.
- Have a recognizable report/document appearance.
- Have an accessible name.
- Have a descriptive tooltip.
- Preserve the existing enabled and disabled behavior.
- Invoke the existing Calculation Report action.

Retain access to Calculation Report through the approved File dropdown.

Do not create a competing report-generation implementation.

Do not modify the existing calculation report architecture, engineering content, or numerical calculations as part of this interface correction.

Comprehensive calculation report improvements remain assigned to Phase 10.

## 29.5. Convert File into a compact dropdown menu

The user has explicitly approved replacing the existing File ribbon tab behavior with a compact File dropdown.

The approved primary navigation is:

**File ▾ | Home | Modify | View | Drawing | Spreadsheets | Advanced | Results**

File must function as a dropdown menu rather than a regular ribbon tab containing large command buttons.

The remaining seven categories must retain their existing ribbon behavior.

The File dropdown must provide access to:

- New Project.
- Open Project.
- Save Project.
- Save As.
- Reopen Current Database.
- Calculation Report.
- Exit.

Preserve any other existing File-specific functions identified during the actual source audit.

Organize the menu into logical groups with appropriate separators.

Reuse existing actions and callbacks.

The Exit command must follow the existing safe application shutdown and unsaved-change protection behavior.

When File is clicked:

- Open the compact dropdown.
- Do not display an empty ribbon command page.
- Do not replace the active regular ribbon tab with a blank area.
- Preserve the currently active regular ribbon category.
- Close the dropdown appropriately when an action is selected, Escape is pressed, or focus moves outside the menu.

Verify mouse and keyboard accessibility.

Retain the existing Commands dropdown.

Do not restore the duplicated traditional menu bar.

Intentional access to project commands through both Quick Access and the File dropdown is approved.

The user wants to remove redundant oversized visual controls, not eliminate conventional alternative command access.

## 29.6. Preserve the compact Quick Access toolbar

The approved Quick Access toolbar should retain compact access to:

1. New Project.
2. Open Project.
3. Save Project.
4. Save As.
5. Run Analysis.
6. Zoom Extents.
7. Fullscreen.
8. Calculation Report.
9. Commands dropdown.

Preserve any additional existing verified Quick Access functions where appropriate.

Use consistent:

- Icon dimensions.
- Button dimensions.
- Horizontal spacing.
- Vertical alignment.
- Hover states.
- Pressed states.
- Disabled states.
- Checked states.
- Tooltips.
- Accessible names.

Where practical, make Save Project and Save As visually distinguishable while retaining the existing icon design language.

Do not introduce large text labels that unnecessarily increase toolbar height.

Do not remove existing SVG assets merely because their original presentation controls have been relocated.

## 29.7. Restore reliable Model Explorer visibility during actual application launch

The user reports that Model Explorer remains missing when personally launching the application.

This issue persists despite the previously reported controlled native Windows verification.

Investigate the actual launch environment and application initialization.

Inspect:

- The actual application entry point.
- Existing Windows launch scripts.
- The project directory being launched.
- The source modules actually imported.
- Application and organization identifiers used for QSettings.
- Existing saved workspace settings.
- Dock object names.
- Dock registration.
- Dock visibility restoration.
- Floating dock geometry.
- Dock initialization order.
- Workspace restoration order.
- Default visibility behavior.
- Existing Section 28 recovery implementation.

Verify that the user-facing launcher executes the latest application implementation rather than an older copy or alternate project directory.

Determine whether the reported issue is caused by:

- A valid saved hidden preference.
- Invalid saved workspace state.
- Off-screen floating geometry.
- Incorrect initialization order.
- Incompatible saved dock layout.
- Incorrect application launch target.
- A collapsed or zero-width dock.
- Another confirmed cause.

Do not assume that the issue has already been resolved because a clean-settings test passed.

Do not unnecessarily delete all application preferences.

Back up existing relevant settings before performing any migration or correction.

The required default behavior is:

- Properties visible on the left.
- Model Explorer visible on the right.
- Both panels accessible immediately after a fresh default launch.
- No permanently inaccessible floating or collapsed panel.

Because the user has explicitly reported an unwanted missing Explorer, provide a reliable recovery or migration for the affected existing workspace configuration.

Preserve intentional user-defined layouts after the correction.

Do not forcibly reopen intentionally hidden panels on every future application launch.

If the exact user-specific cause cannot be reproduced, clearly identify what remains unknown and provide an explicit recovery procedure.

Do not falsely claim that the user's personal launch problem has been verified as resolved.

## 29.8. Align Properties and Model Explorer with the central workspace

Implement the approved overall application layout:

- Full-width application title bar.
- Full-width compact Quick Access toolbar.
- Full-width primary navigation and ribbon command area.
- Workspace area below the ribbon.
- Properties panel on the left.
- Central workspace in the middle.
- Model Explorer panel on the right.
- Full-width application status bar at the bottom.

The intended hierarchy is:

```text
+----------------------------------------------------------+
|                    APPLICATION TITLE                     |
+----------------------------------------------------------+
| New Open Save SaveAs Run Extents Fullscreen Report Cmds   |
+----------------------------------------------------------+
| File v Home Modify View Drawing Sheets Advanced Results  |
+----------------------------------------------------------+
|              FULL-WIDTH RIBBON COMMAND AREA              |
+------------+--------------------------------+------------+
| Properties | Loads Validation Combinations  |   Model    |
|            | Results Model                  |  Explorer  |
|            +--------------------------------+            |
|            |                                |            |
|            |       CENTRAL WORKSPACE        |            |
|            |                                |            |
|            |                                |            |
+------------+--------------------------------+------------+
|                    FULL-WIDTH STATUS BAR                 |
+----------------------------------------------------------+
```

Properties and Model Explorer must begin at the same vertical level as the workspace tabs.

Their upper boundaries must align with the top of the central workspace.

Their lower boundaries must align with the bottom of the central workspace above the status bar.

Neither panel should extend upward alongside the ribbon.

Neither panel should consume horizontal space intended for the ribbon.

The ribbon must remain full-width regardless of whether either side panel is visible.

Preserve the existing application visual identity.

Use an appropriate Qt layout or docking architecture that achieves these boundaries without breaking existing dock behavior.

Inspect the current architecture before selecting the smallest appropriate implementation change.

Do not perform an unnecessary application-wide architectural rewrite.

## 29.9. Preserve dock functionality and workspace behavior

Both Properties and Model Explorer must remain:

- Dockable.
- Movable.
- Resizable.
- Floatable.
- Hideable.
- Restorable.

Preserve:

- Existing dock visibility actions.
- View → Panels.
- Quick Access → Commands.
- Reset Workspace Layout.
- Saved workspace preferences.
- Selection synchronization.
- Properties Copy Detail.
- Explorer search.
- Tree expansion and collapse.
- Horizontal and vertical scrolling.
- Existing context commands.
- Existing entity counts.
- Existing data models.

Reset Workspace Layout must restore:

- Properties on the left.
- Model Explorer on the right.
- Both panels visible.
- Appropriate default widths.
- Correct alignment below the ribbon.
- Usable central workspace dimensions.

Verify that workspace switching does not unintentionally hide, destroy, or reposition the side panels.

Preserve all five existing workspace tabs:

- Loads.
- Validation.
- Combinations.
- Results.
- Model.

Verify that ribbon collapse and expansion correctly adjust the available workspace height while preserving side-panel alignment.

## 29.10. Make viewport text independent of model zoom

The user reports that viewport text becomes enlarged or otherwise affected when zooming the structural model.

Correct this behavior in the existing applicable Matplotlib viewports.

Viewport informational text must be rendered in fixed screen space rather than model/world space.

The following elements must remain independent of model zoom, pan, and rotation:

- Main viewport title.
- Load-case title.
- Load-case description.
- Load magnitude and direction summary.
- Load legends.
- Result legends.
- Color-scale labels.
- Diaphragm information.
- Scenario information.
- Viewport control instructions.
- Other applicable informational overlays.

Use appropriate Qt widgets, fixed canvas coordinates, screen-space overlays, or equivalent renderer-supported techniques.

Select the approach that integrates cleanly with the existing application.

Do not allow camera transformations to change the font size or screen-relative placement of these informational elements.

Model zoom, rotation, and pan must continue to affect the appropriate structural graphical elements, including:

- Structural geometry.
- Members.
- Nodes.
- Support locations.
- Model-space load arrows.
- Model-space force diagrams.
- Model-space deformation geometry.
- Other geometry-dependent graphical elements.

Entity-attached labels may follow their associated geometry where appropriate, but their text should remain readable and should not grow uncontrollably with model zoom.

Do not confuse screen-space informational overlays with model-space engineering visualization.

Preserve the actual load and result values displayed.

## 29.11. Correct viewport title and description typography

The supplied screenshots show insufficient separation between the load-case title and its description.

Implement a clear and compact typography hierarchy.

The approved starting typography is:

| Element | Preferred font size | Weight |
|---|---|---|
| Main viewport title | 14 pt | Bold |
| Load-case description | 9 pt | Regular |
| Magnitude and direction summary | 8 pt | Regular |
| Vertical separation | Approximately 4 logical pixels | Not applicable |

The user explicitly requested that the description and magnitude/direction text be smaller.

Use these sizes as the preferred baseline at normal display scaling.

Make appropriate DPI-aware adjustments where required for readability.

Do not unnecessarily enlarge the description to the same visual prominence as the main title.

Example:

**CASE 2 — BRIDGE DECK DEAD LOAD**

Uniformly distributed dead load on bridge deck members

5 kN/m · Global −Y

The main title should remain the dominant element.

The description should be compact and visually secondary.

The magnitude and direction summary should be smaller and tertiary.

Preserve:

- Correct case identifiers.
- Correct case names.
- Correct load categories.
- Correct descriptions.
- Correct load magnitudes.
- Correct units.
- Correct directions.
- Existing engineering assumptions and limitations.

Use actual current scenario data rather than hardcoded example values.

Do not alter load calculations or analytical inputs to achieve the desired presentation.

## 29.12. Prevent overlapping, clipping, and excessive viewport text

Ensure appropriate separation between:

- Viewport toolbar.
- Main title.
- Description.
- Magnitude and direction summary.
- Legend.
- Structural model.
- Viewport control instructions.

Implement responsive behavior for long case names, descriptions, and combination names.

Where appropriate, use:

- Automatic text wrapping.
- Responsive text containers.
- Appropriate margins.
- Compact multiline descriptions.
- Tooltips or expandable detail for secondary information.

Do not silently discard important engineering information.

Do not allow long titles to overlap their descriptions.

Do not allow informational overlays to obscure essential controls or consume an excessive portion of the model viewport.

Preserve a useful structural visualization area.

Verify behavior when:

- Switching load cases.
- Switching load combinations.
- Switching result scenarios.
- Resizing the window.
- Resizing side panels.
- Collapsing the ribbon.
- Expanding the viewer.
- Entering fullscreen.
- Zooming in and out.
- Panning.
- Rotating.
- Restoring standard views.

## 29.13. Improve spacing throughout the entire application

The user requests consistent, professional spacing across the entire interface.

Inspect the existing Qt stylesheets, layouts, margins, size policies, splitter dimensions, and control sizes.

Use a consistent logical-pixel spacing system.

Preferred starting spacing:

- 4 px for small icon and label gaps.
- 8 px between related controls.
- 12 px for panel and container padding.
- 16 px between separate functional groups.
- 24 px for major section separation only where appropriate.

These values are a design baseline, not a requirement to introduce unnecessary whitespace.

Prioritize compact engineering software presentation.

Apply appropriate spacing improvements to:

### Quick Access toolbar

- Consistent icon alignment.
- Consistent button gaps.
- Compact toolbar height.

### Ribbon

- Consistent tab heights.
- Consistent padding.
- Balanced command group spacing.
- Readable group captions.
- Appropriate separators.
- Removal of unnecessary blank areas.

### Workspace tabs

- Consistent height.
- Balanced horizontal padding.
- Clear active states.
- Alignment with side-panel boundaries.

### Properties

- Organized label/value spacing.
- Appropriate internal margins.
- Readable section headings.
- Reduced unnecessary empty space.

### Model Explorer

- Consistent tree indentation.
- Readable row heights.
- Appropriate search-field spacing.
- Accessible record counts.
- Usable scrollbars.

### Loads workspace

- Consistent label and numerical input alignment.
- Compact load parameter rows.
- Appropriate group margins.
- Consistent scenario button spacing.
- Readable load descriptions.
- Reduced unnecessary vertical space.

### Viewport

- Compact control toolbar.
- Consistent button gaps.
- Proper title and description spacing.
- Fixed informational overlays.
- Appropriate legend padding.
- Readable axis labels.

### Validation workspace

- Efficient table row heights.
- Appropriate cell padding.
- Balanced space allocation between load-case validation and benchmarks.
- Accessible scrolling.
- Reduced unnecessary fixed-height constraints.

### Results workspace

- Balanced table and diagram spacing.
- Readable column headings.
- Appropriate numerical cell padding.
- Consistent section margins.
- Accessible scrolling.

### Spreadsheets

- Consistent row heights.
- Appropriate header padding.
- Compact operation controls.
- Readable values.
- Preserved full numerical precision.
- No unnecessary oversized rows.

### Settings and editing dialogs

- Consistent field alignment.
- Appropriate label spacing.
- Balanced group margins.
- Consistent action-button spacing.
- Responsive dialog dimensions.

### Status bar

- Compact height.
- Consistent text spacing.
- Readable status information.

Do not impose identical dimensions on controls that serve different purposes.

Do not reduce spacing to the point that text becomes difficult to read or controls become difficult to operate.

Do not unnecessarily change the existing color theme or application identity.

## 29.14. Preserve engineering information and existing functionality

These corrections concern interface presentation, layout, navigation, and viewport informational text.

Preserve the existing:

- Structural model database.
- Node and member identifiers.
- Member connectivity.
- Materials.
- Sections.
- Supports.
- Structural solver.
- Load definitions.
- Load combinations.
- Coordinate transformations.
- Internal force recovery.
- Displacement calculations.
- Result envelopes.
- Validation calculations.
- Benchmark calculations.
- Academic assessment limitations.
- Project persistence.
- CSV exports.
- Existing calculation report generation.
- Spreadsheet operations.
- Stable source row identities.
- Numeric sorting.
- Invalid-operation rollback.
- Stale-result protection.
- Keyboard shortcuts.
- Editor-focus corrections.
- Dependency pins.

Retain all existing working functions.

The previous 49-control ribbon baseline may change because the approved redundant controls are being removed or relocated.

Do not treat a reduced number of redundant visual buttons as a loss of functionality.

Update the command migration map to demonstrate that every previously supported command remains accessible.

Retain the existing 46 SVG assets and add or adapt a local report icon only if necessary.

## 29.15. Preserve Phase 8 renderer requirements

The fixed informational overlay behavior, typography hierarchy, and spacing requirements must also apply to OpenGL.

However, this instruction does not authorize the comprehensive Phase 8 renderer implementation.

Complete the current interface corrections in the existing applicable viewports.

Where shared viewport presentation components already exist, preserve or improve their reuse so that both renderers can follow the same presentation requirements.

Record the corresponding OpenGL requirements in:

`RENDERER_REQUIREMENTS.md`

The subsequent Phase 8 implementation must preserve:

- Fixed screen-space titles.
- Fixed screen-space descriptions.
- Fixed screen-space legends.
- Compact secondary typography.
- Responsive text layout.
- Full-width ribbon.
- Correct workspace alignment.
- Existing dock behavior.
- Consistent interface spacing.

Do not begin full OpenGL renderer parity, shaded geometry improvements, renderer migration, or comprehensive OpenGL picking during this supplementary Phase 7 correction.

Do not remove Matplotlib.

Do not change the default renderer during this correction.

## 29.16. Native Windows GUI verification

Perform controlled native Windows verification at:

- 100% display scaling.
- 125% display scaling.
- 150% display scaling.
- 200% display scaling.

Verify representative application window sizes, including maximized and constrained windows.

Confirm:

1. Redundant large project-management buttons are removed.
2. Calculation Report appears in Quick Access.
3. Calculation Report invokes its existing function.
4. File opens the approved compact dropdown.
5. File does not activate an empty ribbon page.
6. All seven regular ribbon tabs remain functional.
7. Existing project commands remain accessible.
8. Existing Commands dropdown remains functional.
9. Model Explorer is visible under default settings.
10. Properties appears on the left.
11. Model Explorer appears on the right.
12. Both side panels begin below the ribbon.
13. Both side panels align with the workspace boundaries.
14. The ribbon spans the full application width.
15. Both panels remain movable and resizable.
16. Both panels can be hidden and restored.
17. Reset Workspace Layout restores the approved arrangement.
18. Existing saved workspace preferences are handled appropriately.
19. All five workspace tabs remain functional.
20. Viewport titles remain fixed during zoom.
21. Viewport descriptions remain fixed during zoom.
22. Viewport legends remain fixed during zoom.
23. Pan and rotation do not incorrectly transform informational overlays.
24. Main titles and descriptions do not overlap.
25. Secondary descriptions use the approved smaller typography.
26. Long descriptions remain accessible.
27. Overall spacing is consistent and readable.
28. The application remains usable at high DPI.
29. Existing keyboard-focus behavior remains correct.
30. Existing project operations and report commands remain functional.

Specifically verify the actual application entry point used by the user.

Test both fresh default settings and representative existing saved workspace settings.

Do not rely exclusively on clean-settings test environments.

## 29.17. Screenshot evidence and visual comparison

Capture actual native Windows screenshots showing:

- Approved Quick Access toolbar.
- Open File dropdown.
- Full-width ribbon.
- Properties on the left.
- Model Explorer on the right.
- Correct side-panel alignment.
- Loads workspace.
- Model workspace.
- Validation workspace.
- Results workspace.
- Representative spreadsheet window.
- Representative settings dialog.
- Load-case title and description spacing.
- Long scenario descriptions.
- Representative normal and high-DPI layouts.

Capture before-and-after zoom screenshots of the same load case.

Demonstrate that:

- Structural geometry changes apparent size.
- Informational title remains fixed.
- Description remains fixed.
- Legend remains fixed.
- Font sizes remain consistent.
- Informational elements do not overlap.

Use actual application screenshots rather than conceptual illustrations.

Visually inspect the captures.

Do not claim a screenshot passed visual inspection merely because it was successfully generated.

Store the evidence in an appropriate directory, such as:

`verification/phase7_section29_captures/`

## 29.18. Regression testing and numerical preservation

Preserve the existing 222-test regression baseline.

Where tests assert outdated visual requirements, such as the existence of eight regular ribbon pages or redundant large buttons, update only those presentation-specific expectations to reflect the explicitly approved design.

Do not weaken functional assertions or remove meaningful coverage.

Add focused regression tests covering:

- File dropdown behavior.
- Existing action reuse.
- Calculation Report relocation.
- Removal of redundant large controls.
- Preservation of project command accessibility.
- Default Model Explorer visibility.
- Existing workspace settings recovery.
- Correct dock alignment.
- Reset Workspace Layout.
- Full-width ribbon behavior.
- Fixed viewport informational overlays.
- Applicable responsive typography behavior.

Run focused regression tests during implementation.

Run the complete automated test suite after the final source changes.

Retain the previously established 23,305,785 exact numerical comparisons across 35 scenarios where the analytical files and inputs remain unchanged.

Verify that the solver, recovery, load, benchmark, model, and dependency files remain unchanged.

Do not unnecessarily repeat expensive numerical verification for interface-only corrections.

If any analytical component must change, explicitly justify the change and perform the necessary affected numerical verification.

## 29.19. Protect user-generated files and repository state

Preserve the existing Phase 7 verified checkpoint and archive.

The working tree contains four pre-existing user-generated outputs:

- One modified calculation PDF.
- Three untracked CSV files.

The latest report established that:

- The three CSV files match their protected backup.
- The working calculation PDF differs from its backup.
- Both PDF versions were preserved.

Do not assume that the current working PDF matches the original backup.

Record the current hashes of both PDF versions before beginning implementation.

Preserve both versions without overwriting either.

Preserve the three CSV files.

Do not modify, delete, revert, stage, or include these user-generated outputs in the distribution archive.

Use temporary output destinations and disposable projects during verification.

Do not perform destructive Git operations.

Do not push or merge without explicit authorization.

## 29.20. Update existing project records

Preserve this supplementary instruction in:

`documentation/phase_instructions/PHASE_7_SECTION_29.md`

Update the existing:

- `documentation/UI_FUNCTION_MIGRATION_MAP.md`
- `documentation/SCREENSHOT_DEFECT_REGISTER.md`
- `verification/PHASE_7_FINAL_ACCEPTANCE.md`
- `RENDERER_REQUIREMENTS.md`
- `DEVELOPMENT_PROGRESS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `VERIFICATION.md`
- `CHANGELOG.md`

Record:

- Newly reported user observations.
- Confirmed implementation causes.
- Approved File dropdown design.
- Relocated commands.
- Removed redundant visual controls.
- Actual Model Explorer recovery behavior.
- Approved workspace arrangement.
- Actual layout changes.
- Fixed viewport text behavior.
- Approved typography hierarchy.
- Application spacing changes.
- Affected source files.
- New regression tests.
- Native Windows verification.
- Actual screenshot paths.
- Remaining limitations.
- Phase 8 carry-forward requirements.

Do not create unnecessary duplicate documentation.

Preserve the complete 42-section master reference and all applicable previously recorded supplementary requirements.

## 29.21. Supplementary acceptance criteria

This correction may receive bounded automated software acceptance when:

- All approved interface changes are implemented directly in the actual application files.
- File functions as the approved compact dropdown.
- Redundant large project buttons are removed.
- Calculation Report is accessible through Quick Access.
- All existing supported commands remain accessible.
- Model Explorer is reliably accessible and restorable.
- Default workspace layout follows the approved arrangement.
- Side panels align below the ribbon.
- The ribbon spans the full application width.
- Viewport informational text remains independent of camera transformations.
- Main titles and secondary text have appropriate spacing.
- Smaller description typography is implemented.
- Overall interface spacing is improved.
- Existing functional behavior remains intact.
- Applicable automated tests pass.
- Targeted native Windows GUI checks pass.
- Analytical files and numerical evidence remain preserved.
- No new critical or high-priority functional regression remains unresolved.
- User-generated files remain protected.

Distinguish controlled native Windows verification from actual human-operated verification.

The user's previously reported missing Model Explorer must not be dismissed merely because automated checks pass.

Clearly identify any remaining user-environment verification required.

Do not falsely claim that the user's personal launch environment has been verified.

## 29.22. Final local commit and cumulative package

Commit the verified supplementary corrections locally on the existing branch.

Preserve the original accepted Phase 7 archive as a recovery checkpoint.

If supplementary acceptance passes, produce a separately versioned cumulative archive:

`C:\Projects\Forth_Bridge_Phase7_Section29_Verified.zip`

The archive must contain all cumulative verified Phase 7 implementation files, including Section 29 corrections.

Include:

- Required application source files.
- Required model data.
- Nested model-data directories.
- Existing SVG assets.
- Any newly required local SVG assets.
- Dependency specifications.
- Launch scripts.
- Automated tests.
- Existing documentation.
- Updated acceptance records.
- Updated migration map.
- Updated screenshot defect register.
- Applicable native Windows screenshots.
- Existing report and export functionality.

Exclude protected user-generated outputs, virtual environments, temporary files, caches, and disposable verification projects.

Verify:

- ZIP integrity.
- Complete file inventory.
- Required source files.
- Required model-data directories.
- Required SVG assets.
- Payload hashes.
- Archive SHA-256.

If supplementary acceptance remains incomplete, label the new archive as partial.

Do not overwrite the previously accepted Phase 7 archive.

Do not push or merge.

## 29.23. Required completion report

Return a concise but complete report containing:

1. Final supplementary acceptance status.
2. Confirmed cause or remaining uncertainty regarding the missing Model Explorer.
3. Actual application entry point verified.
4. File dropdown implementation outcome.
5. Removed redundant controls.
6. Calculation Report relocation outcome.
7. Existing command accessibility verification.
8. Default Properties and Model Explorer arrangement.
9. Workspace boundary alignment.
10. Full-width ribbon verification.
11. Dock restoration and saved preference behavior.
12. Fixed viewport text behavior.
13. Before-and-after zoom verification.
14. Final typography sizes.
15. Application-wide spacing improvements.
16. Actual source files changed.
17. Reasons for material source-code changes.
18. New regression tests.
19. Complete automated test results.
20. Native Windows verification at all four display scaling levels.
21. Actual screenshot paths.
22. Numerical evidence applicability.
23. Analytical file preservation.
24. User-generated file preservation.
25. Remaining human-operated verification requirements.
26. Remaining defects or limitations.
27. Phase 8 carry-forward requirements.
28. Final branch and commit.
29. Final cumulative archive path.
30. Archive inventory and payload hash verification.
31. Archive SHA-256.
32. Phase 8 readiness.

Clearly distinguish implemented, automatically verified, controlled native Windows verified, human-operated verified, deferred, unsupported, and blocked requirements.

## 29.24. Final implementation instruction

Maintain the December 2, 2026, Philippine time delivery target.

This is a targeted supplementary correction before Phase 8.

Do not initiate another broad Phase 7 redesign.

Do not unnecessarily repeat previously completed acceptance requirements.

Do not unnecessarily change or alter any existing function unless absolutely necessary.

Implement the approved interface changes directly in the actual application files.

Preserve all existing working engineering and application functionality.

Correct confirmed defects discovered during implementation.

Use the smallest appropriate changes.

Complete focused verification and cumulative packaging.

Do not start Phase 8 without explicit authorization.

Preserve what works.

Fix what is incorrect.

Add what is missing.

Improve what is necessary.

Verify everything affected.

Proceed with the actual supplementary Section 29 implementation now.