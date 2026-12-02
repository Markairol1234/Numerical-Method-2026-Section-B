# FORTH BRIDGE STRUCTURAL SOFTWARE
# PHASE 9 — FINAL TARGETED DEFECT CORRECTION
## Supplementary Sections 101–112
## Report Scrolling, Displacement Envelope Availability and PDF Presentation

## Section 101 — Authorization and accepted baseline

The revised Phase 9 closeout has passed reported bounded software acceptance.

Subsequent human-operated review identified two remaining Member Detail Report issues.

This instruction authorizes only the targeted investigation, implementation, correction, verification, and cumulative packaging necessary to address those issues.

Do not restart Phase 9.

Do not begin Phase 10.

Repository:

`C:\Projects\Forth_Bridge_Project`

Existing branch:

`phase-9-member-detail-and-material-takeoff`

Latest accepted closeout commit:

`9bc269338f80f57cbe2687e4bace5220086f8d1c`

Latest accepted archive:

`C:\Projects\Forth_Bridge_Phase9_Closeout_Verified.zip`

SHA-256:

`6138e6b4d55cb7872f634711bdf4be842f9b57fa4f7a1ed9b52b2a196c4e6fe8`

Accepted baseline:

- 238 passing automated tests.
- Zero failures, errors, or skips.
- 302.248-second full regression duration.
- 23,305,785 exact numerical comparisons across 35 scenarios.
- Three previously accepted independent benchmarks.
- 767 packaged files.
- 766 verified payload hashes.
- 46 interface SVG icons.
- Controlled Windows verification at 100%, 125%, 150%, and 200%.
- All 13 previously supplied comparison screenshots reviewed.
- Existing double-click interaction accepted.
- Existing integrated Report Overview accepted.
- Existing Material Take-Off preserved.
- Existing protected user files and archives preserved.

Inspect the actual repository state before implementation.

Preserve any valid work completed after the accepted checkpoint.

## Section 102 — Governing requirements and defect evidence

Read the applicable project governance files and:

- `documentation/phase_instructions/PHASE_9_MEMBER_DETAIL_AND_MATERIAL_TAKEOFF.md`
- `documentation/MEMBER_DETAIL_REPORT.md`
- `verification/PHASE_9_FINAL_ACCEPTANCE.md`
- `verification/PHASE_9_TARGETED_CLOSEOUT.md`
- `verification/PHASE_9_CLOSEOUT_TESTS.txt`
- `verification/PHASE_9_CLOSEOUT_NATIVE.txt`

The original Phase 9 Sections 1–71 and revised closeout Sections 72–100 remain governing.

The user has supplied two additional screenshots and corresponding observations.

Defect A:

The Member Detail Report for member M1658, with the Bridge Self-Weight scenario selected, stops scrolling through the Report Overview when the mouse cursor reaches the Result Diagrams section.

Mouse-wheel scrolling and touchpad scrolling are affected.

Manually dragging the vertical scrollbar continues to work.

Defect B:

The exported Member Detail Report PDF for member M1, using the Basic cases envelope scope, displays:

- Dy (mm): Local translation envelope unavailable.
- Dz (mm): Local translation envelope unavailable.

The two unavailable diagrams occupy substantial blank page space while the supported force-envelope diagrams remain visible.

Inspect the actual screenshots and exported PDF if available.

If unavailable, use the explicit observations above.

Do not claim to have inspected unavailable files.

Distinguish confirmed defects from unsupported functionality and presentation limitations.

## Section 103 — Diagnose the report scrolling defect

Reproduce the reported scrolling problem through the actual application entry point.

Open the Member Detail Report using the existing viewport double-click interaction.

Use the integrated Report Overview.

Test scrolling when the pointer is over:

- Report header.
- Geometry and property sections.
- Local-axis schematic.
- Result diagram canvas.
- Individual diagram axes.
- Plot margins.
- Extrema summary.
- Applied-load information.
- End-action information.
- Academic assessment.
- Expanded assessment details.
- Other scrollable child widgets.

Inspect the existing Qt event handling.

Investigate whether the issue originates from:

- Embedded Matplotlib canvas wheel-event handling.
- Nested scroll areas.
- Child-widget event acceptance.
- Event filters.
- Focus policies.
- Scrollbar policies.
- Mouse-wheel propagation.
- Touchpad pixel-delta handling.

These are investigation candidates, not established causes.

Identify the actual cause before changing the implementation.

Do not replace the existing report window or plotting architecture unnecessarily.

## Section 104 — Correct continuous mouse-wheel and touchpad scrolling

Implement the smallest reliable correction that allows continuous vertical scrolling throughout the Report Overview.

Normal scrolling must continue when the pointer is over the result diagrams.

Preserve applicable:

- Mouse-wheel angle-delta scrolling.
- High-resolution touchpad pixel-delta scrolling.
- Small incremental scroll events.
- Rapid scrolling.
- Scroll direction.
- Native scroll behavior.
- Manual scrollbar dragging.
- Keyboard navigation.

Use the existing parent report scroll area where appropriate.

Prevent duplicate event processing and recursive event forwarding.

Do not cause the report to scroll twice for one wheel event.

Do not introduce global wheel-event interception.

Scope the correction to the affected report components.

Preserve normal interaction with:

- Member selector.
- Scenario selector.
- Envelope selector.
- Detailed station tables.
- Detailed extrema tables.
- Expandable academic assessment.
- Export controls.
- Main application viewports.

Do not interfere with OpenGL or Matplotlib viewport zoom.

If the report plots already provide supported interactive controls, preserve those controls through an explicit interaction mechanism where necessary.

Normal unmodified wheel or touchpad scrolling over the report diagrams must scroll the report.

Do not require the user to move the cursor outside the diagrams merely to continue scrolling.

## Section 105 — Investigate Dy and Dz envelope availability

Inspect the actual authoritative displacement recovery and member report data interfaces.

Determine why the Basic cases envelope PDF reports:

Local translation envelope unavailable.

Inspect:

- Existing selected-scenario Dy and Dz recovery.
- Existing executed-scenario result storage.
- Existing station evaluation methods.
- Existing member displacement sampling.
- Existing force-envelope infrastructure.
- Existing envelope scope selection.
- Existing member report plotting.
- Existing PDF report generation.
- Existing result revision checks.
- Existing scenario identity and provenance.

Determine whether the issue is:

1. An existing supported feature omitted from PDF export.
2. An existing data interface not connected to envelope plotting.
3. A genuinely unsupported displacement-envelope operation.
4. A result availability or revision issue.
5. Another confirmed cause.

Do not assume that the presence of individual scenario displacement plots automatically establishes valid displacement envelopes.

Document the actual finding.

## Section 106 — Conditional sampled displacement-envelope support

If valid Dy and Dz station results are already available from the existing authoritative recovery infrastructure, and a bounded implementation can reuse them without changing the structural solver or introducing an independent analytical engine, implement the missing sampled local-translation envelope presentation.

For supported envelope scopes, use consistent member station locations and the actual executed scenarios belonging to the selected scope.

Preserve:

- Stable member identity.
- Local-axis convention.
- Station origin and direction.
- Existing displacement definition.
- Signed minimum and maximum.
- Governing scenario identity.
- Applicable station coordinates.
- Model revision.
- Analysis revision.
- Scope completeness.
- Units.

Distinguish sampled displacement extrema from analytically determined force extrema.

Do not describe sampled extrema as exact continuous extrema.

Do not derive a displacement envelope solely from member-end displacements if the existing result definition requires recovered intermediate values.

Do not combine incompatible displacement definitions.

Do not substitute total local translation for chord-relative deflection.

Do not describe an envelope as a simultaneous physical deflected shape.

Do not calculate unsupported serviceability ratios.

Do not fabricate displacement results.

Any new sampled displacement-envelope feature must be checked against independent aggregation of existing executed-scenario displacement records.

If valid support requires significant solver changes, unverified analytical assumptions, substantial new recovery infrastructure, or disproportionate effort, retain the explicit unavailable status.

Document the limitation and proceed with the report-presentation correction.

Do not indefinitely delay Phase 10 for optional analytical expansion.

## Section 107 — Consistent on-screen and exported report presentation

Ensure that the Report Overview and exported Member Detail Report PDF communicate consistent result availability.

For each supported result quantity, display applicable:

- Quantity name.
- Unit.
- Scenario or envelope scope.
- Signed diagram.
- Minimum and maximum.
- Station locations.
- Governing scenarios.
- Sampling or recovery method.

If Dy and Dz envelopes are supported after the investigation, display the actual verified sampled envelope bands in both the on-screen report and PDF.

If unavailable, use a concise and clearly labeled availability notice.

Avoid allocating two unnecessarily large blank plot panels to unavailable results.

Where appropriate, arrange the six supported force-envelope diagrams compactly and place the unavailable displacement information in a separate concise report section.

Preserve all eight diagrams for supported individual scenarios.

Do not silently remove unavailable quantities from the report.

Do not substitute zero-valued plots for unavailable results.

Preserve existing force-envelope signs, values, governing scenarios, and discontinuities.

## Section 108 — Targeted PDF layout improvement

Inspect the current exported member report PDF.

Improve only the affected presentation where necessary.

Ensure:

- Readable report headings.
- Clear member identity.
- Clear scenario or envelope scope.
- Consistent margins.
- Readable diagram labels.
- Explicit units.
- Appropriate plot dimensions.
- Clear signed extrema.
- Governing scenario identification.
- Appropriate page breaks.
- No clipped diagrams.
- No overlapping annotations.
- No unnecessarily large blank unavailable-result panels.
- Clear academic limitations.

Preserve the existing report generation infrastructure.

Do not replace the PDF generation system.

Do not redesign unaffected calculation reports.

Do not modify the accepted Material Take-Off PDF unnecessarily.

Preserve complete numerical precision in existing CSV exports.

If sampled displacement-envelope CSV support is added, preserve the existing force-envelope CSV schema or provide a clearly documented compatible extension.

Preserve destination preflight checks and protected-file safeguards.

## Section 109 — Focused regression and native verification

Preserve all 238 existing passing automated tests.

Add focused regression tests for the actual defects and newly implemented behavior.

At minimum, verify:

1. Wheel scrolling over the diagram canvas changes the parent report scrollbar position.
2. Upward and downward scrolling both work.
3. High-resolution pixel-delta scrolling is handled correctly.
4. Scrolling does not stop at diagram boundaries.
5. Manual scrollbar dragging remains functional.
6. Scrolling is not duplicated.
7. Main viewport zoom and camera interaction remain unchanged.
8. Detailed station and extrema tables remain usable.
9. Member navigation and report reuse remain correct.
10. Stale-result protection remains correct.
11. PDF and CSV export remain functional.
12. Unsupported displacement envelopes remain explicitly identified, or newly supported envelopes match independently aggregated existing results.
13. Existing force-envelope values remain unchanged.
14. Affected PDF pages are readable and correctly paginated.

Perform a controlled Windows replay through the actual application entry point.

Use the user's reported member M1658 and Bridge Self-Weight scenario for the scrolling reproduction where available.

Use member M1 and the Basic cases envelope scope for the PDF reproduction where available.

Test representative normal and constrained report window sizes.

Perform focused DPI verification appropriate to the affected changes.

Reuse the existing four-scale picking and interface evidence where still applicable.

Distinguish synthesized touchpad-style pixel-delta testing from physical touchpad testing.

Do not claim physical touchpad verification unless it was actually performed.

Inspect the affected exported PDF pages visually.

Verify representative exported numerical values against authoritative records.

Run the complete automated test suite after final source changes.

Do not repeat the 23,305,785 numerical comparisons if the relevant solver, recovery, reference inputs, load definitions, combinations, benchmarks, configuration, and dependencies remain unchanged.

If new displacement-envelope aggregation is implemented, independently verify that new aggregation without unnecessarily repeating unaffected solver verification.

## Section 110 — Preserve accepted functionality and Phase 10 readiness

Do not unnecessarily modify:

- Structural solver.
- Existing result recovery.
- Reference model geometry.
- Connectivity.
- Material properties.
- Section properties.
- Load cases.
- Load combinations.
- Existing force-envelope calculations.
- Existing academic assessment methods.
- OpenGL rendering.
- Matplotlib viewport rendering.
- Existing viewport picking.
- Member double-click interaction.
- Main application interface.
- Material Take-Off.
- Existing project persistence.
- Existing full-report inclusion records.
- Dependency pins.

Preserve the accepted reference Material Take-Off quantities and C1 reconciliation.

Do not hardcode reference totals.

Preserve the reusable member report, plotting, inclusion, and Material Take-Off interfaces intended for Phase 10.

Do not introduce unsupported numerical resistance, utilization, or structural safety conclusions.

The absence of HTML export is already documented.

Do not implement HTML export as part of this correction.

Do not expand the task into unrelated improvements.

## Section 111 — Recovery checkpoints and cumulative package

Maintain concise recoverable checkpoints:

### Checkpoint 9G-A

- Defect reproduction.
- Confirmed scrolling root cause.
- Scrolling correction.
- Focused event-handling tests.

### Checkpoint 9G-B

- Displacement-envelope availability investigation.
- Bounded implementation if supported.
- PDF presentation correction.
- Numerical and export verification.

### Checkpoint 9G-C

- Final regression.
- Controlled native verification.
- Acceptance documentation.
- Cumulative package.

At each checkpoint, record:

- Actual files changed.
- Completed work.
- Tests completed.
- Remaining work.
- Known blockers.
- Exact next action.
- Latest local Git checkpoint.

Update applicable project governance records and:

- `documentation/MEMBER_DETAIL_REPORT.md`
- `documentation/phase_instructions/PHASE_9_MEMBER_DETAIL_AND_MATERIAL_TAKEOFF.md`
- `verification/PHASE_9_FINAL_ACCEPTANCE.md`
- `verification/PHASE_9_TARGETED_CLOSEOUT.md`

Create concise correction evidence:

- `verification/PHASE_9_FINAL_CORRECTION_TESTS.txt`
- `verification/PHASE_9_FINAL_CORRECTION_NATIVE.txt`
- `verification/phase9_final_correction_captures/`

Preserve both protected PDF versions, all three protected CSVs, existing trial logs, and every previous verified or partial archive.

Do not use destructive Git reset or clean operations.

Do not stage protected user outputs.

Create a final local commit on the existing Phase 9 branch after successful acceptance.

Produce:

`C:\Projects\Forth_Bridge_Phase9_Final_Verified.zip`

Verify archive integrity, complete inventory, required nested model data, source files, dependencies, launch scripts, tests, documentation, SVG assets, verification evidence, payload hashes, and archive SHA-256.

Preserve all earlier archives.

If acceptance remains incomplete, create an accurately labeled partial recovery checkpoint.

Do not label incomplete work as verified.

## Section 112 — Final acceptance report and implementation priority

Return a concise completion report containing:

1. Starting repository state and commit.
2. Actual defect reproduction results.
3. Confirmed scrolling root cause.
4. Actual source files changed.
5. Mouse-wheel correction status.
6. Touchpad-style pixel-delta verification.
7. Physical touchpad verification status.
8. Scrollbar and keyboard preservation.
9. Main viewport interaction preservation.
10. Dy and Dz envelope investigation findings.
11. Actual displacement-envelope support status.
12. Numerical verification of any new aggregation.
13. Remaining analytical limitations.
14. PDF presentation correction.
15. Affected PDF pages inspected.
16. Existing CSV compatibility.
17. Existing force-envelope preservation.
18. Material Take-Off preservation.
19. Stale-result and project-isolation verification.
20. New regression tests.
21. Complete automated test results.
22. Native Windows verification.
23. Protected-file preservation.
24. Remaining defects or limitations.
25. Human-operated verification status.
26. Final bounded acceptance status.
27. Phase 10 readiness.
28. Final branch and local commit.
29. Cumulative archive path.
30. Archive inventory and SHA-256.

The final project delivery target remains December 2, 2026, Philippine time.

Conserve usage credits.

Prioritize the confirmed scrolling defect.

Investigate displacement-envelope availability before implementing additional analytical functionality.

Correct the PDF presentation regardless of whether displacement envelopes can be supported within the existing verified analytical framework.

Do not unnecessarily repeat previous verification.

Do not introduce unrelated improvements.

Implement the authorized corrections directly in the actual application files.

Do not return only recommendations, pseudocode, or implementation plans.

Preserve what works.

Fix what is incorrect.

Add what is missing.

Improve what is necessary.

Verify everything affected.

Do not push or merge.

Do not begin Phase 10.

Proceed with the targeted final Phase 9 correction immediately.