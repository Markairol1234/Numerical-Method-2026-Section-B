# PHASE 7 — SUPPLEMENTARY SECTION 30
# FINAL RIBBON COMPACTNESS AND WORKSPACE VISUAL SEPARATION

## 30.1. Implementation baseline

Continue directly in:

`C:\Projects\Forth_Bridge_Project`

Branch:

`phase-7-interface-and-spreadsheets`

Latest accepted checkpoint:

`6117ef204ddabc69b8187eb2f6adf142389824c6`

Latest verified archive:

`C:\Projects\Forth_Bridge_Phase7_Section29_Verified.zip`

Current verified baseline:

- 223 passing automated tests.
- Zero failures or skips.
- 586 packaged files.
- 46 SVG assets.
- 585 verified payload hashes.
- 23,305,785 previously verified exact numerical comparisons across 35 scenarios.

Section 29 has passed bounded software acceptance.

Do not restart Phase 7 or Section 29.

This instruction authorizes only the following targeted visual and layout refinements.

## 30.2. Inspect the latest user screenshots

Review the newly attached screenshots:

- `image(20261127-035453).png`
- `image(20261127-035510).png`
- `image(20261127-035643).png`

The user identified the following concerns:

- Insufficient visual separation between ribbon command groups.
- Excessive ribbon height.
- Inconsistent ribbon control sizing and spacing.
- File dropdown clipping or overlapping the Run Analysis button.
- Insufficient outer borders around Properties and Model Explorer.
- Insufficient visual separation between the central workspace and ribbon.

Some screenshots may predate the latest Section 29 checkpoint.

Inspect the current implementation before making changes. Correct only requirements that remain unresolved.

## 30.3. Add clear ribbon group separators

Add consistent vertical separators between distinct functional command groups within each ribbon category.

For example, the Home ribbon contains:

**Analysis | Selection and Model**

The separator must visually distinguish these groups.

Apply this consistently across:

- Home.
- Modify.
- View.
- Drawing.
- Spreadsheets.
- Advanced.
- Results.

Requirements:

- Use subtle but clearly visible vertical lines.
- Use approximately one logical pixel of border thickness.
- Maintain appropriate spacing on both sides of each separator.
- Keep group captions centered beneath their respective controls.
- Align group captions vertically.
- Avoid separators that overlap icons, labels, or buttons.
- Do not introduce separators between every individual button.
- Preserve the actual functional grouping of commands.

Use the existing theme and shared styling mechanisms.

## 30.4. Reduce overall ribbon height

The current ribbon occupies excessive vertical workspace.

Make the ribbon more compact while preserving readability and accessibility.

Preferred starting dimensions at normal display scaling:

- Ribbon navigation tabs: 28–32 logical pixels high.
- Ribbon command buttons: 44–52 logical pixels high.
- Command icons: 18–20 logical pixels.
- Command labels: approximately 9 pt.
- Group captions: approximately 8–9 pt.
- Internal button padding: 4–6 logical pixels.
- Gaps between related buttons: 3–5 logical pixels.
- Gaps between command groups: 8–12 logical pixels.

Treat these dimensions as preferred design targets, not inflexible fixed-size constraints.

Use DPI-aware layouts, font metrics, and size policies.

Remove unnecessary vertical margins, oversized button padding, excessive minimum heights, and unused vertical space.

Measure the actual ribbon height before and after implementation.

The objective is to recover useful central workspace height without making commands difficult to operate.

## 30.5. Standardize ribbon control sizing and spacing

Maintain consistent:

- Button heights.
- Icon dimensions.
- Icon alignment.
- Label alignment.
- Vertical padding.
- Horizontal spacing.
- Group caption positions.
- Border thickness.
- Corner radii.
- Hover and pressed states.
- Disabled states.

Button widths may vary appropriately to accommodate command labels.

Do not force every button to have an identical width if this causes clipping or excessive whitespace.

Ensure that dropdown controls and standard command buttons align appropriately.

Preserve all existing actions, callbacks, tooltips, accessible names, and keyboard shortcuts.

Do not remove Run Analysis, Zoom Extents, Fullscreen, or other existing commands as part of this correction.

## 30.6. Correct File dropdown overlap and alignment

The user reported that the File dropdown clips the upper-left portion of the Run Analysis button.

Inspect whether the latest Section 29 correction fully resolves this issue.

Verify the actual geometry of:

- File dropdown.
- Ribbon navigation row.
- Ribbon command container.
- First command button.
- Associated layout margins and size policies.

Ensure that:

- File occupies only the navigation row.
- File aligns with the adjacent ribbon tabs.
- Its dropdown arrow remains within its own button boundary.
- Its background and border do not extend into the command area.
- The first command button remains fully visible.
- No overlap occurs when changing ribbon categories.
- No overlap occurs during window resizing or DPI changes.

Preserve the approved File dropdown behavior.

Do not restore the old File ribbon command page or duplicated traditional menu bar.

## 30.7. Improve Properties outer border

Add a continuous, clearly defined outer outline around the Properties panel when docked.

The outline should enclose:

- Panel title bar.
- Selected entity heading.
- Copy Detail control.
- Properties content.
- Applicable scrolling area.

Use a subtle neutral border consistent with the existing beige and olive application theme.

Provide appropriate internal padding.

Avoid excessive nested borders or visually heavy outlines.

Preserve all Properties functionality, selection synchronization, and docking behavior.

## 30.8. Improve Model Explorer outer border

Apply the same visual border treatment to Model Explorer.

The outline should enclose:

- Panel title bar.
- Search field.
- Explorer tree.
- Entity counts.
- Applicable scrolling area.

Maintain consistent border thickness, corner treatment, padding, and alignment with Properties.

Preserve the wider default Explorer width established in Section 29.

Do not reintroduce truncated entity names or inaccessible panels.

Preserve floating, docking, resizing, hiding, restoration, and workspace persistence.

## 30.9. Define the central workspace outer boundary

Add a clear outer boundary enclosing the complete central workspace, including:

- Loads.
- Validation.
- Combinations.
- Results.
- Model.
- Associated workspace content.
- Applicable viewport controls.
- Structural visualization area.

The workspace tabs should visually belong to the central workspace container.

The viewport may retain a subtle internal outline to distinguish it from adjacent parameter controls and tables.

Do not introduce unnecessary double or triple borders.

Ensure that the central workspace, Properties, and Model Explorer form three visually distinct and consistently aligned functional areas.

## 30.10. Separate the ribbon from the workspace

Add a continuous horizontal dividing line between the full-width ribbon command area and the workspace area below it.

The divider must span the applicable application width.

Maintain consistent spacing above and below the divider.

The approved hierarchy remains:

1. Application title bar.
2. Compact Quick Access toolbar.
3. File dropdown and seven regular ribbon tabs.
4. Compact ribbon command groups.
5. Horizontal workspace divider.
6. Properties, central workspace, and Model Explorer.
7. Full-width status bar.

Neither Properties nor Model Explorer should extend upward into the ribbon area.

Preserve the full-width ribbon established in Section 29.

## 30.11. Maintain consistent visual styling

Use a shared styling approach for the affected components.

Preferred baseline:

- Outer borders: approximately one logical pixel.
- Border color: neutral, slightly darker than the existing panel background.
- Related control gaps: 4–8 logical pixels.
- Panel padding: approximately 6–8 logical pixels.
- Workspace separation: compact and consistent.

Avoid:

- Heavy black outlines.
- Excessive decorative borders.
- Large empty margins.
- Unnecessary shadows.
- Excessive rounded corners.
- Unrelated color-theme changes.
- Duplicated stylesheet definitions.
- Unnecessary architectural changes.

The intended appearance is compact, organized, professional engineering software.

## 30.12. Preserve previously accepted functionality

Preserve all Section 29 corrections, including:

- File dropdown.
- Quick Access Calculation Report.
- Full-width ribbon.
- Default Properties and Model Explorer arrangement.
- Dock recovery and layout migration.
- Centered viewport titles.
- Fixed screen-space informational overlays.
- Compact viewport typography.
- Existing spreadsheet functionality.
- Keyboard-focus corrections.
- Existing project operations.
- Report generation.
- All five workspaces.

Do not modify analytical files, structural model data, load calculations, solver behavior, recovery calculations, or dependency pins for these visual corrections.

Do not begin Phase 8 renderer development.

## 30.13. Targeted verification

Perform focused regression checks and controlled native Windows verification at:

- 100%.
- 125%.
- 150%.
- 200%.

Verify:

1. File dropdown does not overlap the Run Analysis button.
2. All seven regular ribbon categories remain accessible.
3. Ribbon groups have clear visual separators.
4. Ribbon height is reduced where practical.
5. Command buttons remain readable and consistently aligned.
6. Group captions remain visible.
7. Properties has a defined outer border.
8. Model Explorer has a matching outer border.
9. Central workspace has a defined outer boundary.
10. The ribbon and workspace have clear horizontal separation.
11. All five workspaces remain functional.
12. Dock resizing, floating, hiding, and restoration remain functional.
13. Ribbon collapse and expansion remain functional.
14. No new clipping or inaccessible controls are introduced.
15. Existing viewport informational overlays remain fixed.

Capture representative actual application screenshots before and after the corrections.

Store them in:

`verification/phase7_section30_captures/`

Include a close-up of the Home ribbon and a full application screenshot.

Run the complete automated test suite after final source changes.

Preserve the 223-test baseline and add focused regression coverage where appropriate.

Reuse previously valid numerical verification if analytical files, inputs, and dependencies remain unchanged.

## 30.14. Documentation and cumulative packaging

Save this instruction in:

`documentation/phase_instructions/PHASE_7_SECTION_30.md`

Update the existing screenshot defect register, acceptance record, development progress, task tracker, and changelog.

Do not duplicate existing documentation unnecessarily.

Protect both distinct user-generated PDF versions and the three CSV files.

Preserve all earlier verified recovery archives.

After successful targeted acceptance, create a local commit and cumulative archive:

`C:\Projects\Forth_Bridge_Phase7_Section30_Verified.zip`

Verify the ZIP integrity, complete inventory, required model data, source files, SVG assets, payload hashes, and archive SHA-256.

If acceptance is incomplete, label the archive partial.

## 30.15. Final completion report

Report:

- Which latest user observations were reproduced.
- Which requirements were already satisfied.
- Remaining visual corrections implemented.
- Ribbon height before and after.
- Final control dimensions and spacing.
- Ribbon group separator implementation.
- File overlap verification.
- Panel and workspace border implementation.
- Actual source files changed.
- Automated test results.
- Native Windows verification results.
- Screenshot evidence paths.
- Numerical preservation.
- User-generated file preservation.
- Remaining limitations.
- Final acceptance status.
- Local commit.
- Cumulative archive path and SHA-256.
- Phase 8 readiness.

Maintain the December 2, 2026 delivery target.

This is a narrowly scoped final visual refinement, not another comprehensive Phase 7 redesign.

Implement all authorized corrections directly in the actual application files.

Do not unnecessarily change existing working functions.

Do not repeat previously completed acceptance requirements.

Do not push, merge, or start Phase 8 without explicit authorization.

Proceed with Supplementary Section 30 now.