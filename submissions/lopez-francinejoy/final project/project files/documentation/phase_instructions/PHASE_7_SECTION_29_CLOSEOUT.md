# PHASE 7 — SECTION 29 TARGETED FINAL CLOSEOUT

Continue from the current implementation in:

`C:\Projects\Forth_Bridge_Project`

Branch:

`phase-7-interface-and-spreadsheets`

Latest partial checkpoint:

`ef0225b4ec3890b7c984f8df4ba788ec38e20d9b`

Current baseline:

- 223 passing automated tests.
- Zero failures or skips.
- 555 packaged files.
- 46 SVG assets.
- 554 verified payload hashes.
- Previously verified 23,305,785 exact numerical comparisons remain applicable.

Do not restart Section 29. Complete only the remaining implementation and verification requirements.

## 1. Review the latest user screenshots

Inspect the supplied screenshots:

- `image(20261127-033504).png`
- `image(20261127-033600).png`

The screenshots show that Model Explorer is now visible, Properties is on the left, and the ribbon spans the full application width.

Preserve these improvements.

## 2. Complete minor interface alignment and spacing corrections

Inspect and correct the following:

- Align the File dropdown vertically with the seven regular ribbon tabs.
- Make its height, padding, and visual alignment consistent with adjacent tabs.
- Preserve its dropdown behavior.
- Improve the default Model Explorer width so common entity names and counts remain readable.
- Apply consistent outer margins and internal padding to Properties, Model Explorer, and the central workspace.
- Maintain aligned workspace boundaries.
- Improve ribbon command-group compactness without introducing inaccessible controls.
- Review remaining duplicate large controls, particularly Run Analysis, Zoom Extents, and Fullscreen. Document whether their ribbon presentation serves a useful purpose. Do not remove them without preserving command access and obtaining approval for additional navigation changes.

Do not perform another comprehensive interface redesign.

## 3. Complete viewport presentation corrections

Restore the previously approved centered informational typography where applicable.

Preserve:

- 14 pt bold main title.
- 9 pt regular description.
- 8 pt magnitude and direction summary.
- Approximately 4 logical pixels of vertical separation.

Retain responsive compact typography where necessary.

Verify that titles, descriptions, legends, and informational summaries remain fixed in screen space during:

- Zoom.
- Pan.
- Rotation.
- Window resizing.
- Dock resizing.
- Workspace switching.
- Scenario switching.
- Ribbon collapse and expansion.
- Expanded viewer.
- Fullscreen.

Verify that Zoom Extents correctly fits the complete structural model within the available viewport when both side panels are visible.

Do not confuse intentional clipping during manual zoom with incorrect fit-to-extents behavior.

Preserve all actual engineering values and scenario information.

## 4. Complete the remaining visual verification

Complete the previously reported open verification requirements:

- Constrained-window behavior.
- Pan and rotation overlay behavior.
- Broader application spacing checks.
- High-DPI layout usability.
- Representative spreadsheet and settings dialog layouts.
- All five workspace layouts.

At 200% scaling, ensure essential controls remain accessible through responsive layouts, scrolling, ribbon collapse, or viewer expansion.

Do not require the entire application to fit simultaneously into an impractically small viewport.

Use actual native Windows screenshots as evidence.

Reuse valid existing Section 29 verification evidence.

## 5. Preserve all previously completed functionality

Preserve the approved File dropdown, Quick Access toolbar, dock migration, Model Explorer recovery, workspace alignment, spreadsheet operations, keyboard behavior, report generation, and existing application functions.

Preserve the force-diagram regression correction.

Do not modify the structural solver, analytical model, load calculations, recovery calculations, or dependency pins unless a confirmed defect requires it.

Reuse previous numerical verification where the relevant files remain unchanged.

Protect the three user-generated CSVs and both distinct PDF versions.

## 6. Complete bounded supplementary acceptance

Run focused regression tests for the affected functionality.

Run the complete automated test suite after the final source changes.

Update the existing acceptance record, screenshot defect register, command migration map, development progress, and task tracker.

Distinguish automated verification, controlled native Windows verification, and human-operated verification.

Do not claim that the user's personal monitor configuration has been fully verified without supporting evidence.

Do not indefinitely delay bounded software acceptance for optional cosmetic improvements or renderer-specific requirements already assigned to Phase 8.

If all applicable functional acceptance gates pass, close Section 29 and create:

`C:\Projects\Forth_Bridge_Phase7_Section29_Verified.zip`

Preserve all earlier verified recovery archives.

Verify the final ZIP inventory, required files, SVG assets, payload hashes, and archive SHA-256.

Create the final local checkpoint.

## 7. Completion report

Report:

- Remaining corrections implemented.
- Source files changed.
- Final automated test results.
- Native Windows verification results.
- Screenshot evidence.
- Remaining limitations.
- Numerical preservation.
- User-generated file preservation.
- Final Section 29 acceptance status.
- Local commit.
- Verified archive path and SHA-256.
- Phase 8 readiness.

Maintain the December 2 delivery target.

Do not repeat completed work unnecessarily.

Implement all remaining authorized changes directly in the actual application files.

Do not push, merge, or start Phase 8 without explicit authorization.

Proceed with the targeted Section 29 final closeout now.