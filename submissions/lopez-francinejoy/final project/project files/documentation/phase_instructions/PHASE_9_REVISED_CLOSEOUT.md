# FORTH BRIDGE STRUCTURAL SOFTWARE
# PHASE 9 — REVISED TARGETED CLOSEOUT
## Member Detail Report Interaction, Professional Presentation and Phase 10 Readiness
## Supplementary Sections 72–100

## Section 72 — Authorization and accepted baseline

Phase 9 has passed reported bounded software acceptance.

This instruction authorizes a targeted Phase 9 closeout incorporating the user's original viewport double-click requirement and newly supplied comparative screenshots of MABE 6.15.0 and the current Forth Bridge Member Detail Report.

This revised instruction supersedes the previous supplementary Sections 72–84 closeout instruction.

Do not restart Phase 9.

Do not begin Phase 10.

Repository:

`C:\Projects\Forth_Bridge_Project`

Current branch:

`phase-9-member-detail-and-material-takeoff`

Accepted Phase 9 commit:

`369bde2378263f8234693a0c3630019fb7bd5b16`

Accepted cumulative archive:

`C:\Projects\Forth_Bridge_Phase9_Verified.zip`

SHA-256:

`f7557291bfebb36552ea91846707bec50e2d22c138ced6abe59793cb534e3b83`

Accepted baseline:

- 235 passing automated tests.
- Zero failures, errors, or skips.
- 178.271-second full regression duration.
- 23,305,785 exact numerical comparisons across 35 scenarios.
- Three accepted independent benchmarks.
- 745 packaged files.
- 744 verified payload hashes.
- 46 interface SVG icons.
- One existing SVG drawing.
- Four-scale controlled Windows verification.
- Six inspected member PDF pages.
- Two inspected Material Take-Off PDF pages.
- Five verified CSV export types.
- Successful stale-result protection.
- Successful project A/B/A isolation.
- Protected user outputs and previous archives preserved.

Inspect the actual current repository state.

Preserve any valid implementation completed after this checkpoint.

Do not roll back valid work.

## Section 73 — Governing instructions and screenshot references

Read the applicable:

- `AGENTS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `PROJECT_REQUIREMENTS.md`
- `RENDERER_REQUIREMENTS.md`
- `DEVELOPMENT_PROGRESS.md`
- `VERIFICATION.md`
- `CHANGELOG.md`
- `documentation/phase_instructions/PHASE_9_MEMBER_DETAIL_AND_MATERIAL_TAKEOFF.md`
- `documentation/MEMBER_DETAIL_REPORT.md`
- `documentation/MATERIAL_TAKEOFF.md`
- `verification/PHASE_9_FINAL_ACCEPTANCE.md`

The original 71-section Phase 9 instruction remains governing.

The user supplied seven MABE reference screenshots:

- Screenshot 2026-11-25 175705(2).png
- Screenshot 2026-11-25 175715(2).png
- Screenshot 2026-11-25 175719(2).png
- Screenshot 2026-11-25 175742(2).png
- Screenshot 2026-11-25 175755(2).png
- Screenshot 2026-11-25 175802(2).png
- Screenshot 2026-11-25 175813(2).png

The user supplied six current Forth Bridge application screenshots:

- Screenshot 2026-11-27 182356.png
- Screenshot 2026-11-27 182406.png
- Screenshot 2026-11-27 182414.png
- Screenshot 2026-11-27 182421.png
- Screenshot 2026-11-27 182429.png
- Screenshot 2026-11-27 182435.png

Inspect the actual screenshots if attached or locally available.

If the screenshots are unavailable, use the detailed screenshot-derived requirements in this instruction.

Do not claim to have visually inspected unavailable screenshots.

MABE is a functional and presentation reference.

Do not copy its branding, proprietary implementation, structural model, member identifiers, material assignments, numerical results, or design-check conclusions.

## Section 74 — Screenshot-derived defect and improvement register

The current screenshots demonstrate that the Phase 9 Member Detail Report exists and provides substantial functionality.

However, the presentation remains spreadsheet-oriented and exposes raw internal data.

The following observations require targeted improvement:

1. Geometry and properties are displayed as unformatted raw text.
2. Local axes are displayed as long numerical arrays.
3. Material and section properties use internal database field names.
4. Missing properties are displayed as raw None values.
5. Numerical precision is excessive for ordinary report reading.
6. Scenario stations contain truncated numerical cells.
7. Station headers use programming-oriented field names.
8. Scenario extrema repeat minimum, maximum, and absolute records in separate rows.
9. Extrema method descriptions are truncated.
10. Loads and end actions are displayed as raw text and numerical arrays.
11. Project paths and full revision hashes dominate the load presentation.
12. Academic assessment columns extend beyond the visible window.
13. Missing assessment requirements are truncated.
14. The report lacks the integrated document-style presentation demonstrated by MABE.
15. The current diagram arrangement requires considerable vertical space.
16. Extrema markers lack sufficiently visible numerical annotations.
17. Governing scenario labels are not demonstrated in the supplied current scenario screenshots.
18. The existing member navigation dropdown has limited visible width.
19. The report inclusion control exists visually, but persistence and integration require confirmation.
20. Direct viewport double-click behavior remains unconfirmed.

Distinguish actual screenshot-observed presentation issues from functionality that has merely not been demonstrated.

Inspect before changing.

Do not unnecessarily reimplement existing functionality.

## Section 75 — Mandatory viewport double-click interaction

When the user double-clicks any valid structural member directly in the Model viewport, open the comprehensive Member Detail Report for that exact member.

This must work in:

- OpenGL Model viewport.
- Matplotlib Model viewport.
- Applicable Results viewports with existing member picking.

Use the existing verified picking infrastructure and stable member identifiers.

Do not introduce a competing picking system.

Do not require the user to navigate through the ribbon, Model Explorer, Properties panel, or spreadsheets first.

The report must open directly from the double-click interaction.

## Section 76 — Mouse and camera interaction preservation

Preserve:

- Single-click member selection.
- Member highlighting.
- Camera rotation.
- Camera panning.
- Mouse-wheel zoom.
- Existing node and support interaction.
- Existing empty-viewport double-click behavior.

If empty-viewport double-click currently performs Fit All, retain that behavior.

A successful member double-click must not also execute Fit All.

Do not trigger reports during camera dragging or rotation.

Do not introduce unnecessary delays to single-click selection.

Handle ambiguous or unsuccessful picking safely.

Do not open an unrelated or default member report when picking fails.

## Section 77 — Member identity and selection synchronization

Synchronize the exact same stable member identifier across:

- Viewport picking.
- Selected member.
- Highlighted member.
- Properties panel.
- Model Explorer.
- Applicable spreadsheet selection.
- Member Detail Report.

Reuse existing selection synchronization infrastructure.

Prevent recursive events and unnecessary scene rebuilds.

When a different member is double-clicked, the report must update to that exact member.

Preserve verified high-DPI picking.

## Section 78 — Professional integrated Report Overview

Introduce or improve a professional integrated Report Overview within the existing Member Detail Report window.

This overview must become the default presentation when the report is opened.

Use a continuous vertically scrollable document-style layout inspired by the MABE reference screenshots.

The overview should include, in logical order:

1. Report title and member identification.
2. Project and scenario summary.
3. Member geometry and connectivity.
4. Material and section properties.
5. Local-axis schematic.
6. Result diagrams.
7. Signed extrema summary.
8. Applied loads and local end actions.
9. Academic assessment.
10. Displacement interpretation and limitations.
11. Report inclusion and export controls.

The user must be able to inspect the principal report information without repeatedly switching between six separate tabs.

Preserve existing detailed numerical inspection functionality.

The existing tabs may remain as secondary detailed views if this minimizes implementation risk.

Do not delete useful station tables or detailed extrema records.

Reuse the existing authoritative data interfaces.

Do not introduce a competing report calculation engine.

## Section 79 — Report window architecture and responsiveness

The report must open as a dedicated, professional, resizable window.

Provide:

- A sensible initial size relative to the available screen.
- Responsive content.
- Vertical scrolling.
- Readable typography.
- Consistent margins.
- Compact navigation controls.
- Accessible footer actions.
- Appropriate minimum dimensions.
- Safe resizing and maximization.

Avoid requiring full-screen presentation merely to read the report.

Avoid unnecessary horizontal scrolling in the primary overview.

Detailed numerical tables may use horizontal scrolling when genuinely necessary.

Use existing Qt components and application styling infrastructure.

Do not add a new GUI framework or unnecessary dependency.

Where practical, reuse the existing report window when another member is selected.

If a modal implementation prevents required interaction, inspect the minimum safe change necessary.

## Section 80 — Professional header and member navigation

Improve the report header to display:

- Member Detail Report title.
- Current member identifier.
- Member type or group where available.
- Current project name.
- Current scenario or envelope scope.
- Current result availability.
- Member position within the defined navigation scope.

Provide compact previous and next controls.

Provide direct member ID search or selection.

Ensure the member selector is wide enough to display the selected identifier.

Do not assume contiguous member IDs.

Verify first-member and last-member navigation boundaries.

Preserve the actual navigation scope.

Include a Select Member in Model action if not already available.

Keep essential navigation controls accessible while scrolling.

## Section 81 — Structured geometry and property presentation

Replace raw text as the primary geometry presentation with organized property tables or labeled property sections.

Display applicable:

- Member ID.
- I node.
- J node.
- Member length.
- Member type.
- Member group.
- I-node coordinates.
- J-node coordinates.
- Material designation.
- Section designation.
- Assigned releases.
- Assigned offsets.
- Local-axis information.

Use human-readable labels.

Display units explicitly.

Format values using appropriate engineering precision.

Preserve full numerical precision in the underlying data and exports.

Do not expose internal field names as the primary report labels.

Translate raw None values into accurate availability descriptions.

Distinguish:

- Not assigned.
- Not available.
- Not applicable.
- Assumed.
- Provisional.
- Verified where supported.

Do not describe missing properties as zero.

## Section 82 — Local-axis and member schematic

Provide a compact member schematic showing:

- I node.
- J node.
- Member direction.
- Local x-axis.
- Applicable local y-axis.
- Applicable local z-axis.
- Station origin.
- Station direction.

Use the actual member geometry and existing local-axis transformation.

Do not fabricate a physical cross-section or connection detail.

Present numerical local-axis direction components in a labeled table where useful.

Do not display a long unlabeled nested array as the primary local-axis presentation.

Preserve the actual global convention:

- Global X: longitudinal.
- Global Y: vertical.
- Global Z: transverse.

Preserve the actual local-axis conventions used by the solver.

## Section 83 — Material and section property organization

Provide separate readable material and section property sections.

Display available material properties with:

- Property name.
- Symbol where appropriate.
- Value.
- Unit.
- Source or verification status where applicable.

Display available section properties with the same structure.

Preserve the distinction between:

- Effective analytical torsion constant.
- Catalog torsion constant.
- Legacy analytical torsion basis.

Do not combine or silently substitute these values.

Do not change the underlying material or section properties.

Do not invent section dimensions, section classifications, physical connection details, or resistance properties.

Use concise engineering labels instead of raw database keys.

Retain advanced raw information in an optional technical details section if useful.

## Section 84 — Loading and envelope controls

Provide clearly labeled loading and envelope controls near the report header.

Preserve supported selection of:

- Basic load cases.
- Executed LRFD combinations.
- Executed ASD combinations.
- Executed thermal scenarios.
- Applicable user-defined scenarios.
- Existing supported envelope scopes.

Use the existing scenario type and stable scenario identifier.

Avoid ambiguous selection based solely on display names.

Clearly distinguish selected scenario from envelope mode.

Do not introduce unsupported dynamic or moving-load analysis.

Preserve the previously corrected initial scenario selection.

Preserve the previously corrected separation between self-weight factors and combination factors.

Do not automatically rerun structural analysis when switching report presentation modes.

## Section 85 — Responsive eight-diagram arrangement

Preserve all eight existing member result diagrams:

1. Dy — Local Y displacement.
2. Dz — Local Z displacement.
3. N — Axial force.
4. Vy — Local Y shear.
5. Vz — Local Z shear.
6. T — Torsional moment.
7. My — Local Y bending moment.
8. Mz — Local Z bending moment.

Improve their presentation using a responsive diagram grid.

Preferred arrangement at sufficient width:

- Row 1: Dy, Dz, N.
- Row 2: Vy, Vz, T.
- Row 3: My, Mz.

At narrower widths, use two columns or one column as necessary.

Do not force three columns if plot labels become unreadable.

Reduce unnecessary blank space.

Preserve adequate plot dimensions, readable axis labels, and station coordinates.

Retain existing correct numerical plotting and recovery functions.

Do not recreate the underlying result calculations.

## Section 86 — Diagram styling and extrema annotations

Preserve the existing signed diagram convention:

- Red shading for positive scenario values.
- Blue shading for negative scenario values.
- Visible zero reference line.
- Actual station coordinates.
- Correct units.
- Actual member orientation.

Improve the diagrams by adding readable annotations for applicable extrema:

- Signed value.
- Station location.
- Governing scenario in envelope mode.
- Appropriate discontinuity side where applicable.

Use concise annotations.

Prevent overlapping labels and clipping.

Where labels cannot fit, provide readable callouts, legends, or interactive inspection.

Do not annotate every station unnecessarily.

Preserve actual point-load discontinuities.

Do not smooth discontinuities into continuous curves.

Do not alter the numerical result to improve visual appearance.

## Section 87 — Envelope diagram presentation

Inspect the existing Phase 9 envelope implementation.

Preserve and improve supported envelope plots using:

- Signed minimum boundary.
- Signed maximum boundary.
- Translucent envelope band.
- Zero reference line.
- Actual station positions.
- Governing scenario identification.
- Applicable discontinuity sides.

Use an explicit envelope legend.

Clearly distinguish an envelope band from an individual scenario diagram.

Do not describe an envelope as a simultaneous physical response.

The MABE screenshots demonstrate displacement envelope presentation, but the current Phase 9 report confirms governing force envelopes.

Verify the actual supported displacement-envelope functionality.

If displacement envelopes are not supported by the existing authoritative data, clearly identify them as unavailable.

Do not fabricate displacement envelopes.

Do not introduce a new analytical recovery engine merely to imitate the reference screenshots.

## Section 88 — Professional extrema summary

Add a consolidated extrema summary within the Report Overview.

Prefer one summary row per result quantity.

Include applicable:

- Quantity.
- Signed maximum.
- Maximum station.
- Maximum governing scenario.
- Signed minimum.
- Minimum station.
- Minimum governing scenario.
- Unit.

Preserve absolute governing extrema in the detailed view or an appropriate summary column.

Clearly identify sampled displacement extrema.

Clearly identify force extrema derived from critical stations and applicable one-sided values.

Do not truncate important method descriptions.

Use tooltips, wrapping, expandable details, or secondary information where necessary.

Preserve the existing detailed extrema records and CSV exports.

Do not modify full-precision values merely to produce shorter display text.

## Section 89 — Detailed scenario station tables

Preserve the existing scenario station functionality.

Improve its readability.

Replace programming-oriented visible headers with engineering-oriented labels, such as:

- Station (m).
- Station fraction.
- Side.
- Dy (mm).
- Dz (mm).
- N (kN).
- Vy (kN).
- Vz (kN).
- T (kN·m).
- My (kN·m).
- Mz (kN·m).

Maintain the existing machine-readable CSV schema unless an explicitly justified compatibility change is required.

Provide suitable default column widths.

Use right-aligned numerical values.

Use consistent display precision.

Allow users to inspect or copy full-precision values.

Preserve both sides of point-load discontinuities.

Avoid silent truncation of important numerical values.

Provide resizing, scrolling, and copying through existing spreadsheet infrastructure where applicable.

## Section 90 — Structured loads and local end actions

Replace the primary raw-text loads and end-actions presentation with structured report sections.

Provide a scenario summary containing:

- Scenario name.
- Scenario type.
- Applicable scenario identifier.
- Combination factors.
- Execution status.
- Result validity.
- Envelope scope where applicable.

Provide an applied-load table containing available:

- Load type.
- Source load case.
- Direction.
- Coordinate system.
- Magnitude.
- Position or distribution.
- Units.
- Applicable combination factor.

Preserve the distinction between load direction factors and combination factors.

Present local I/J end actions in a structured engineering table.

Provide clearly labeled force and moment components.

Display I-end and J-end values separately.

Distinguish local end actions from internal section-force diagrams.

Do not display an unlabeled 12-value array as the primary end-action presentation.

Preserve all existing authoritative calculations and signs.

## Section 91 — Technical provenance presentation

Preserve complete project and analysis provenance.

Move lengthy technical identifiers into a concise technical details section where appropriate.

Include:

- Project identity.
- Model revision.
- Analysis revision.
- Scenario identifier.
- Scenario type.
- Result validity.
- Applicable generation information.

Full revision hashes must remain inspectable and copyable.

Do not allow long hashes and absolute project paths to dominate the primary report.

Preserve complete provenance in applicable PDF and CSV exports.

Do not conceal stale or invalid result status.

## Section 92 — Expandable academic assessment

Replace or supplement the wide raw academic assessment spreadsheet with an expandable report-oriented presentation inspired by the MABE reference.

Preserve all eight existing assessment categories:

- Axial tension.
- Axial compression.
- Major-axis flexure.
- Minor-axis flexure.
- Local Y shear.
- Local Z shear.
- Torsion.
- Combined axial and bending.

Each category should display applicable:

- Assessment category.
- Actual analytical demand.
- Governing scenario.
- Applicable station.
- Assessment availability.
- Verification status.

Expandable details should expose:

- Available input properties.
- Missing input properties.
- Applicable method information.
- Reference status.
- Assumptions.
- Applicability.
- Reasons numerical resistance or utilization is unavailable.

Provide an Expand All or equivalent control if practical.

Use wrapped text so missing requirements remain readable.

Do not require excessive horizontal scrolling merely to read the missing requirements.

Preserve the accepted Phase 6 academic assessment infrastructure.

Do not implement unsupported numerical resistance or utilization.

Do not fabricate PASS or FAIL classifications.

Do not copy numerical capacities, code clauses, unity checks, or design conclusions from the MABE screenshots.

Use the MABE screenshots as presentation references only.

## Section 93 — Displacement interpretation and limitations

Clearly identify the existing Dy and Dz results as sampled total local translations where applicable.

Distinguish these from:

- Chord-relative deflection.
- Nodal displacement.
- Visual deformation scaling.
- Serviceability assessment.

The MABE reference includes maximum deflection ratios.

Do not calculate or display an L/deflection ratio using an incompatible displacement definition.

If an appropriate verified chord-relative deflection method is not available, explicitly identify the ratio as unavailable.

Do not fabricate serviceability compliance.

Do not expand this closeout into new structural design or resistance calculations.

## Section 94 — Add to Full Report and export controls

The current screenshots already demonstrate an Include in future full report checkbox.

Inspect its actual implementation.

Preserve or improve it as an accessible Add to Full Report control.

Confirm:

- Stable member identification.
- Project-specific inclusion records.
- Save and reopen persistence where required.
- Correct member deletion handling.
- No cross-project leakage.
- Reusable Phase 10 inclusion interface.

Provide accessible report export actions.

Preserve all existing supported:

- Individual PDF export.
- Station CSV export.
- Extrema CSV export.
- Envelope CSV export.

Provide Print and Save HTML if they can be implemented safely through existing report infrastructure without unnecessary dependencies or disproportionate effort.

Any new HTML export must be self-contained where practical and use the same authoritative report data.

Do not create nonfunctional placeholder buttons.

If Print or HTML remains unsupported, document that limitation explicitly.

Keep Close and essential export controls accessible while scrolling.

## Section 95 — Styling and readability requirements

Use professional report-specific styling consistent with the existing application.

Preferred presentation:

- Neutral report background.
- Clear report heading.
- Structured white or theme-appropriate content sections.
- Subtle borders.
- Consistent section spacing.
- Compact navigation controls.
- Readable table headings.
- Consistent numerical alignment.
- Restrained accent colors.
- Appropriate report typography.

Avoid the current raw database-inspector appearance.

Do not unnecessarily redesign the main application.

Do not copy MABE branding or proprietary assets.

Do not globally modify application styles merely to improve this report.

Scope changes to the Member Detail Report and directly affected components.

Preserve existing application theme compatibility.

## Section 96 — Result availability, responsiveness and project safety

Preserve existing stale-result and project-isolation protection.

Before analysis:

- Display available member geometry and properties.
- Clearly identify unavailable numerical results.

After a model edit or failed analysis:

- Do not display stale numerical values as current.
- Prevent invalid numerical exports.
- Preserve valid geometry information.

On project switching:

- Do not retain results from the previous project.
- Do not retain invalid member inclusion records.
- Do not leave an active report connected to an inactive project.

Avoid unnecessary full-model recomputation.

Reuse existing result caches.

Generate only the selected member's report information where possible.

Avoid long GUI-thread blocking.

If expensive work is unavoidable, use existing safe background-task infrastructure and revision checks.

Do not introduce a blank, unresponsive report window as the normal loading experience.

## Section 97 — Preserve Material Take-Off and Phase 10 interfaces

Preserve the accepted Material Take-Off implementation.

Reported reference-model quantities:

- Members: 2,008.
- Materials represented: one.
- Material-section groups: 14.
- Analytical length: 40,008.750911 m.
- Analytical volume: 5,552.553503 m³.
- Derived mass: 43,597,621.993 kg.
- Analytical weight: 427,546.619720 kN.
- Absolute C1 self-weight difference: approximately 2.10 × 10⁻⁹ kN.

These are preservation references, not values to hardcode.

Do not alter quantity calculations to reproduce rounded values.

Preserve all existing Material Take-Off filtering, grouping, selection, exports, diagnostics, and reconciliation.

Confirm the reusable Phase 10 interfaces for:

- Member report data.
- Member report inclusion.
- Member result diagrams.
- Extrema and governing envelopes.
- Academic assessment.
- Material Take-Off records.
- Material subtotals.
- Grand totals.
- Self-weight reconciliation.
- Academic limitations.

Document actual reusable modules, classes, and functions.

Do not implement Phase 10 itself.

## Section 98 — Focused regression and screenshot-based acceptance

Preserve the existing 235 passing automated tests.

Add focused regression coverage for newly implemented or corrected functionality.

Verify:

1. OpenGL member double-click.
2. Matplotlib member double-click.
3. Applicable Results viewport double-click.
4. Correct member identity.
5. Single-click selection preservation.
6. Camera interaction preservation.
7. Empty-viewport double-click behavior.
8. Member navigation.
9. Report window reuse or safe window management.
10. Default integrated Report Overview.
11. Structured geometry and properties.
12. Local-axis schematic.
13. Eight diagram availability.
14. Responsive diagram arrangement.
15. Signed extrema annotations.
16. Existing envelope provenance.
17. Detailed station table preservation.
18. Structured local end actions.
19. Expandable academic assessment.
20. Full-report inclusion persistence.
21. Existing PDF and CSV exports.
22. New Print or HTML functionality if implemented.
23. Stale-result protection.
24. Project isolation.
25. Deleted-member handling.

Perform focused controlled Windows verification at applicable:

- 100% scaling.
- 125% scaling.
- 150% scaling.
- 200% scaling.

Inspect actual report presentation at normal and constrained window sizes.

Capture representative actual screenshots showing:

- Member report opened by viewport double-click.
- Professional report header.
- Structured geometry and properties.
- Eight-diagram overview.
- Selected-scenario diagrams.
- Supported envelope diagrams.
- Consolidated extrema summary.
- Structured loads and end actions.
- Expanded academic assessment.
- Detailed station inspection.
- Footer and export controls.

Use representative captures rather than redundant screenshots at every possible combination.

Save evidence under:

`verification/phase9_closeout_captures/`

Compare the new report presentation against the supplied screenshot-derived requirements.

Do not claim exact MABE parity.

Do not claim human-operated verification based solely on automated native replay.

Run the complete automated test suite after final source changes.

Reuse existing valid numerical verification if the solver, recovery code, reference inputs, loads, combinations, benchmarks, configuration, and dependency pins remain unchanged.

Do not repeat the 23,305,785 numerical comparisons unnecessarily.

If relevant PDF or CSV export code changes, inspect and verify the affected outputs.

Do not regenerate unaffected Material Take-Off evidence unnecessarily.

## Section 99 — Recovery checkpoints, documentation and cumulative packaging

Maintain recoverable progress throughout the closeout.

Use coherent checkpoints:

### Checkpoint 9F-A

- Existing implementation inspection.
- Double-click interaction.
- Selection synchronization.
- Navigation and window management.

### Checkpoint 9F-B

- Integrated Report Overview.
- Structured properties.
- Local-axis schematic.
- Responsive diagrams.
- Extrema summary.

### Checkpoint 9F-C

- Loads and end actions.
- Expandable academic assessment.
- Technical provenance.
- Full-report inclusion.
- Export controls.

### Checkpoint 9F-D

- Focused regression.
- Native verification.
- Final acceptance.
- Cumulative packaging.

At each meaningful checkpoint, record:

- Completed requirements.
- Actual source files changed.
- Tests completed.
- Evidence generated.
- Remaining requirements.
- Known blockers.
- Exact next implementation action.
- Latest Git checkpoint.

Update applicable:

- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `DEVELOPMENT_PROGRESS.md`
- `VERIFICATION.md`
- `CHANGELOG.md`
- `documentation/MEMBER_DETAIL_REPORT.md`
- `documentation/phase_instructions/PHASE_9_MEMBER_DETAIL_AND_MATERIAL_TAKEOFF.md`
- `verification/PHASE_9_FINAL_ACCEPTANCE.md`

Create concise targeted closeout logs:

- `verification/PHASE_9_CLOSEOUT_TESTS.txt`
- `verification/PHASE_9_CLOSEOUT_NATIVE.txt`

Preserve:

- Both protected PDF versions.
- All three protected CSV files.
- Existing trial logs.
- All earlier verified and partial archives.
- Existing valid implementation and verification evidence.

Do not perform destructive Git reset or clean operations.

Do not stage protected user-generated outputs.

After successful closeout, create the final local commit on the existing Phase 9 branch.

Produce:

`C:\Projects\Forth_Bridge_Phase9_Closeout_Verified.zip`

Preserve the original Phase 9 archive.

Verify:

- ZIP integrity.
- Complete inventory.
- Required application source files.
- Nested model-data directories.
- Required SVG assets.
- Dependencies.
- Launch scripts.
- Automated tests.
- Documentation.
- Applicable verification evidence.
- Payload hashes.
- Archive SHA-256.

If acceptance remains incomplete, create an appropriately labeled partial recovery checkpoint or archive.

Do not label incomplete work as verified.

## Section 100 — Final report, credit efficiency and implementation instruction

Return a concise but complete report containing:

1. Starting repository state.
2. Starting Git checkpoint.
3. Actual screenshot availability.
4. Confirmed existing functionality.
5. Confirmed missing or defective functionality.
6. Actual source files changed.
7. Double-click implementation status.
8. OpenGL verification.
9. Matplotlib verification.
10. Results viewport verification.
11. Selection and camera preservation.
12. Report window management.
13. Member navigation.
14. Integrated Report Overview.
15. Geometry and property formatting.
16. Local-axis schematic.
17. Responsive diagram arrangement.
18. Extrema annotations.
19. Envelope presentation.
20. Consolidated extrema summary.
21. Detailed station inspection.
22. Structured loads and end actions.
23. Expandable academic assessment.
24. Technical provenance.
25. Full-report inclusion persistence.
26. Existing export preservation.
27. Print and HTML availability.
28. Stale-result protection.
29. Project isolation.
30. Material Take-Off preservation.
31. Reusable Phase 10 interfaces.
32. New regression tests.
33. Complete automated test results.
34. Controlled native Windows verification.
35. High-DPI verification.
36. Actual screenshot evidence.
37. Numerical preservation.
38. Protected-file preservation.
39. Remaining limitations.
40. Human-operated verification status.
41. Final bounded acceptance status.
42. Phase 10 readiness.
43. Final local branch and commit.
44. Cumulative archive path.
45. ZIP inventory and payload hash verification.
46. Archive SHA-256.

The final delivery target remains December 2, 2026, Philippine time.

Conserve usage credits.

Use existing verified functionality.

Do not unnecessarily repeat completed implementation.

Do not perform unrelated interface redesign.

Do not introduce a new analytical engine.

Do not introduce unsupported numerical resistance, utilization, or structural safety conclusions.

Do not unnecessarily alter existing working functions.

Prioritize:

1. Direct viewport double-click.
2. Professional integrated Report Overview.
3. Readable structured engineering information.
4. Existing diagram and numerical functionality preservation.
5. Expandable academic assessment.
6. Full-report inclusion and Phase 10 readiness.
7. Focused verification.
8. Cumulative packaging.

Optional cosmetic refinements and unsupported export formats must not indefinitely delay bounded acceptance.

Implement the authorized improvements directly in the actual application files.

Do not provide only recommendations, mockups, pseudocode, or implementation plans.

Preserve what works.

Fix what is incorrect.

Add what is missing.

Improve what is necessary.

Verify everything affected.

Do not push or merge.

Do not begin Phase 10.

Proceed with the revised targeted Phase 9 closeout immediately.