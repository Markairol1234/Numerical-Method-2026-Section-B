# PHASE 10.5 — TARGETED FINAL DRAWING CORRECTION
## Supplementary Sections 39–53
## DWG-005: Representative Member ID Readability

### Section 39 — Authorization and baseline

Phase 10.5 has passed bounded software acceptance.

The user subsequently identified a representative member ID readability defect in the Structural Drawings dialog.

Repository:

`C:\Projects\Forth_Bridge_Project`

Current branch:

`phase-10-5-corrective-and-requirements-audit`

Latest accepted commit:

`9de386ec0a30abeaea80cc2466bc92e6835e53a6`

Latest verified archive:

`C:\Projects\Forth_Bridge_Phase10_5_Verified.zip`

SHA-256:

`fdff3f6dec98d1e350820dca01d54a7c267f39d0584417eb985b277c671a6e8f`

Accepted baseline:

- 252 passing automated tests.
- Zero failures, errors, or skips.
- 23,305,785 preserved numerical comparisons.
- 548 independent benchmark response checks.
- 52-page calculation report.
- Five coordinated vector drawing sheets.
- 839 packaged files.
- 838 verified payload hashes.
- 46 interface SVG icons.

Only approximately 22% of the current five-hour usage allowance remains.

Perform a narrowly scoped correction.

Do not restart Phase 10.5.

Do not begin Phase 11 or Phase 12.

### Section 40 — User-reported defect

Defect ID: DWG-005.

Reference screenshot:

`image(20261127-232235).png`

Observed configuration:

- Structural Drawings dialog.
- S-01 Longitudinal elevation.
- All member groups.
- Representative IDs enabled.
- Selected ID disabled.
- Members, supports, nodes, visual context, dimensions, and axes/grid enabled.

Observed behavior:

Several representative member IDs overlap near the left terminal region. Additional labels overlap near the first main tower. Labels are unevenly distributed across the drawing.

Expected behavior:

Representative IDs should identify a readable, useful selection of actual analytical members without unnecessary overlap or concentration in a small region.

### Section 41 — Root-cause investigation

Inspect the actual representative member selection and label-placement implementation.

Prioritize:

- `structural_drawings.py`
- `drawing_annotations.py`
- `publication_dialogs.py`
- `calculation_package.py`

Inspect other relevant files only when necessary.

Determine whether the defect originates from:

- Selecting the first member of each group regardless of location.
- Selecting adjacent members with nearly identical projected positions.
- Projected overlap of members.
- Duplicate representative labels.
- Missing text collision detection.
- Fixed annotation offsets.
- Incorrect coordinate transformations.
- Preview resizing or DPI behavior.
- Differences between preview and export rendering.

Do not assume a root cause before inspecting the implementation.

### Section 42 — Representative member selection

Improve representative member selection where the existing implementation causes clustering.

Use actual visible analytical members and stable member IDs.

Select a practical, spatially distributed subset appropriate to the current drawing projection and available drawing area.

Where practical, represent visible member groups without concentrating all labels in the same region.

Do not require every group to have a label when available space makes that unreadable.

Do not hardcode specific Forth Bridge member IDs or coordinates into a general-purpose selection algorithm.

Ensure deterministic behavior for the same model, projection, visibility settings, and sheet configuration.

### Section 43 — Collision-aware label placement

Implement focused label-placement improvements using existing drawing infrastructure.

Account for actual text extents and available drawing space.

Avoid overlapping:

- Other member labels.
- Support symbols.
- Grid bubbles.
- Dimension annotations.
- Section markers.
- Drawing boundaries.
- Important drawing notes.

Where necessary, use reasonable annotation offsets or short leader lines.

Maintain an unambiguous association between each label and its actual member.

If a representative label cannot be placed legibly, suppress it rather than creating unreadable overlapping text.

Do not alter analytical geometry to create annotation space.

### Section 44 — Selected member ID priority

Preserve the existing Selected ID functionality.

When a valid selected member is visible in the current drawing, prioritize its label over automatically generated representative labels.

Avoid duplicate labels when the selected member is already part of the representative subset.

Ensure the selected member label corresponds to the actual selected member.

Preserve existing project and revision isolation.

Do not invent labels for unavailable or deleted members.

### Section 45 — Visibility and projection behavior

Verify representative labels respond correctly to:

- Representative IDs enabled or disabled.
- Selected ID enabled or disabled.
- Member visibility.
- Member-group filtering.
- Drawing-sheet selection.
- Project switching.
- Model revision changes.

Do not display representative labels for members excluded from the current visible drawing.

Use actual projected member locations.

Preserve existing support symbols, dimensions, grid bubbles, section references, legends, and title blocks.

### Section 46 — All five drawing sheets

Investigate the same representative-label behavior across:

- Longitudinal elevation.
- Structural plan.
- Full-model transverse projection.
- Isometric drawing.
- Representative analytical section.

Apply the correction consistently wherever the defect exists.

Do not redesign unaffected drawing functionality.

Preserve the distinction between transverse projection and representative analytical section.

### Section 47 — Preview and export consistency

Ensure the corrected representative-label behavior is consistent in:

- Structural Drawings preview.
- Individual SVG exports.
- Individual vector PDF exports.
- Coordinated five-sheet vector PDF.
- Embedded calculation-report drawing sheets.

Preserve genuine vector output.

Do not replace vector annotations with raster screenshots.

Maintain the existing stale-preview export protection and failure-safe publication behavior.

### Section 48 — Preservation boundaries

Do not modify:

- Analytical geometry.
- Member connectivity.
- Support restraints.
- Material properties.
- Section properties.
- Structural solver.
- Result recovery.
- Load cases and combinations.
- Force or translation envelopes.
- Material Take-Off.
- Existing dependency pins.

Preserve GEO-001 as an open instructor clarification item.

Do not reopen unrelated Phase 10.5 findings.

Do not introduce additional optional features.

### Section 49 — Focused regression tests

Add focused regression coverage for the confirmed defect.

Verify applicable:

- Deterministic representative member selection.
- Spatial distribution.
- Label collision handling.
- Duplicate suppression.
- Selected ID priority.
- Visibility filtering.
- Valid member identity.
- Preview and export consistency.
- Edited-project behavior.

Use suitable small fixtures and the existing reference model.

Preserve all 252 accepted automated tests.

Do not weaken existing assertions.

### Section 50 — Native and visual verification

Use the actual Windows application entry point.

Reproduce the user-reported configuration.

Capture comparable before-and-after views.

Inspect all five drawing sheets with Representative IDs enabled.

Verify representative labels with Selected ID enabled and disabled.

Verify representative labels after changing member-group filters.

Inspect the affected SVG, PDF, and embedded report drawing outputs.

Use focused DPI coverage based on the actual defect.

Do not unnecessarily repeat unrelated four-scale verification.

Save evidence under:

`verification/phase10_5_label_correction/`

### Section 51 — Regression and numerical evidence

After the correction, run the full automated regression suite once, including newly added tests.

Report actual passing tests, failures, errors, skips, and runtime.

Verify preservation of analytical source files, reference model inputs, and dependency pins.

If unchanged, preserve the applicability of the previous 23,305,785 numerical comparisons.

Do not repeat expensive analytical verification for a drawing-label correction.

If unexpected analytical changes are discovered, stop and investigate before acceptance.

### Section 52 — Checkpoint and packaging

Update:

- `DEVELOPMENT_PROGRESS.md`
- `TASK_TRACKER.md`
- `VERIFICATION.md`
- `CHANGELOG.md`
- `verification/PHASE_10_5_DEFECT_REGISTER.md`

Create:

`verification/PHASE_10_5_LABEL_CORRECTION.md`

Record actual implementation changes, test results, visual evidence, and remaining limitations.

Preserve all protected PDFs, CSVs, user outputs, and previous archives.

Create a recoverable local commit.

If verification passes and sufficient usage allowance remains, generate:

`C:\Projects\Forth_Bridge_Phase10_5_Final_Verified.zip`

Verify integrity, inventory, payload hashes, and SHA-256.

If usage allowance becomes insufficient, prioritize preserving the verified implementation and checkpoint over duplicate packaging work.

Do not claim an incomplete archive is verified.

Do not push or merge.

### Section 53 — Final report and execution

Return:

1. Starting commit.
2. Confirmed root cause.
3. Actual files changed.
4. Representative member selection improvements.
5. Collision-handling behavior.
6. Selected ID behavior.
7. All five drawing-sheet findings.
8. Preview and export consistency.
9. Before-and-after evidence.
10. New regression tests.
11. Full regression results.
12. Analytical source and model preservation.
13. Prior numerical evidence applicability.
14. Protected-file preservation.
15. Final local commit.
16. Archive path and SHA-256, if generated.
17. Remaining limitations.
18. Whether DWG-005 is resolved.
19. Whether Phase 11 is ready for separate authorization.

Conserve usage credits.

Implement the correction directly in the actual source files.

Preserve what works.

Fix only the confirmed defect and directly affected functionality.

Verify everything affected.

Do not restart previous phases.

Do not begin Phase 11.

Proceed with the targeted DWG-005 correction.