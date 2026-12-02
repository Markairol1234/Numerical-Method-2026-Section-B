# PHASE 12.5 — GROUP 4B.1

## TARGETED FINAL CORRECTIONS, INTEGRATED A1 POSTER ACCESS, NAVIGATION VERIFICATION, AND RELEASE PRESERVATION

---

## SECTION 1 — EXECUTION AUTHORIZATION

Proceed with Phase 12.5 Group 4B.1 as a strictly bounded supplementary corrective checkpoint.

All 19 original development milestones and all 14 Phase 12.5 technical checkpoints have already passed bounded technical acceptance.

Do not restart, reconstruct, redesign, or unnecessarily expand the application.

The purpose of this checkpoint is to:

1. Integrate direct A1 poster access into the application.
2. Investigate and resolve any remaining mouse and touchpad navigation defects.
3. Verify application shutdown and lifecycle behavior.
4. Evaluate and correct remaining interface readability and visual defects.
5. Confirm academic metadata and deliverable consistency.
6. Preserve all previously accepted functionality and numerical results.
7. Produce a verified supplementary release package.

Every authorized correction must be implemented directly in the actual project files. Do not merely provide recommendations, illustrative code, or instructions for future implementation.

---

## SECTION 2 — PROJECT BASELINE

Project directory:

`C:\Projects\Forth_Bridge_Project`

Expected branch:

`phase-12-5-final-enhancement-and-academic-closeout`

Last accepted commit:

`614b3796d10d708a175e0ae8a2a5f7fd0fa6c10b`

Previously accepted verification:

- 274 cumulative regression tests passed.
- Zero failures, errors, or skips.
- 548 independent benchmark checks passed.
- 35 reference equilibrium checks passed.
- 23,305,785 historical exact numerical comparisons.
- 861 reference nodes.
- 2,008 reference members.
- 16 supports.
- 14 sections.
- One material.
- Nine basic load cases.
- 30 defined combinations.
- 26 combinations executed by default.

Previously verified enhanced release:

`C:\Projects\Forth_Bridge_Final_Submission_Enhanced_Verified.zip`

Original verified fallback:

`C:\Projects\Forth_Bridge_Final_Submission_Verified.zip`

These archives are protected baselines. Neither may be overwritten, modified, or deleted.

Verify the actual repository state before implementation. Do not assume that the working tree is clean.

---

## SECTION 3 — STRICT PRESERVATION REQUIREMENTS

Preserve all accepted functionality unless a reproducible defect requires a targeted correction.

Do not unnecessarily modify:

- Structural solver and stiffness formulation.
- Element transformation and assembly.
- Load calculations and combinations.
- Response recovery.
- Member force and displacement calculations.
- Reference model geometry and connectivity.
- Node, member, material, section, and support records.
- Numerical tolerances.
- Analytical assumptions.
- Existing public interfaces.
- Dependency declarations and version pins.
- Accepted calculation reports and numerical CSVs.
- Recovered original A1 posters.
- Previously verified release archives.
- Pre-existing user-generated outputs.
- Unrelated working-tree changes.

Do not perform destructive Git operations.

Do not push, merge, reset, force-checkout, or discard user changes.

Preserve what works. Fix what is incorrect. Add what is missing. Improve what is necessary. Verify everything affected.

---

## SECTION 4 — PRE-IMPLEMENTATION AUDIT

Before modifying files:

1. Inspect Git status, current branch, HEAD, staged changes, and untracked files.
2. Read the relevant project governance files and previous acceptance records.
3. Review the Group 4B corrective register.
4. Review the Group 4B Windows verification log.
5. Inspect the final submission index and human acceptance checklist.
6. Identify the actual application menu, renderer, event handling, and publication implementations.
7. Record protected-file hashes where necessary.
8. Establish a targeted corrective register for this checkpoint.

Relevant records include:

- `AGENTS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `DEVELOPMENT_PROGRESS.md`
- `VERIFICATION.md`
- `CHANGELOG.md`
- `PROJECT_REQUIREMENTS.md`
- `RENDERER_REQUIREMENTS.md`
- `FINAL_SUBMISSION_INDEX.md`
- `FINAL_USER_ACCEPTANCE_CHECKLIST.md`
- `verification/PHASE_12_5_FINAL_ACCEPTANCE.md`
- `verification/PHASE_12_5_GROUP_4B_CORRECTIVE_REGISTER.md`
- `verification/phase12_5/Group4B-Windows.txt`

Use the actual repository files as the authoritative implementation evidence.

Do not repeat previously completed investigations without a specific reason.

---

# CHECKPOINT 4B.1-A — INTEGRATED A1 POSTER ACCESS

## SECTION 5 — CURRENT PROBLEM

The A1 academic poster exists in the final submission package, but direct access through the application has not been confirmed.

The user should not need to manually navigate through Windows File Explorer during a live academic demonstration.

Implement a reliable, discoverable application command for accessing the accepted poster.

---

## SECTION 6 — EXPORT MENU INTEGRATION

Add an appropriately positioned command to the existing Export menu or equivalent publication interface.

Recommended menu organization:

- Calculation Report
- Structural Drawings
- Member Detail Report
- Material Take-Off
- Results CSV
- Existing image export commands
- A1 Academic Poster
  - Open A1 Poster (PDF)
  - Open A1 Poster (PNG)
  - Save Poster As...
- Existing benchmark commands

Preserve the existing menu organization wherever possible.

Use the existing QAction architecture, icon conventions, menu styling, and command routing.

Do not create duplicate or conflicting actions.

If the application has multiple entry points for publication commands, reuse the same actions rather than implementing independent handlers.

---

## SECTION 7 — POSTER SOURCE FILES

Use the actual accepted academic poster files:

`documentation/poster/Forth_Bridge_A1_Poster.pdf`

`documentation/poster/Forth_Bridge_A1_Poster.png`

The accepted poster specifications are:

- A1 landscape.
- 841 × 594 mm.
- One-page PDF.
- PNG approximately 300 DPI.
- PNG dimensions of 9,933 × 7,015 pixels.

Do not recreate the poster merely to implement application access.

Do not substitute an earlier poster revision.

Verify that the selected poster corresponds to the current accepted academic release.

---

## SECTION 8 — OPEN PDF AND PNG

Implement the following behavior:

### Open A1 Poster (PDF)

Open the accepted PDF using the operating system's registered PDF application.

### Open A1 Poster (PNG)

Open the accepted PNG using the operating system's registered image application.

Prefer the existing local-document routing implementation if suitable.

Requirements:

- Resolve paths relative to the installed application or project distribution.
- Do not hardcode the developer's absolute Windows directory.
- Support extracted folders containing spaces and Unicode characters.
- Support offline operation.
- Do not require an active analysis.
- Do not require an internet connection.
- Do not modify the current project.
- Do not change the selected scenario.
- Do not alter the camera or renderer state.
- Do not mark the project dirty.

If the file is missing, inaccessible, or cannot be opened, provide a clear and actionable error message.

Distinguish successful path resolution from actual operating-system file opening.

Do not claim that an external viewer opened successfully unless the available verification supports that claim.

---

## SECTION 9 — SAVE POSTER AS

Implement a functional Save Poster As command.

Allow the user to select either:

- PDF.
- PNG.

Use the application's existing file-dialog and publication conventions.

The operation must copy the accepted source artifact without unnecessarily regenerating, recompressing, rasterizing, or modifying it.

Requirements:

1. Preserve the original file bytes.
2. Use the correct filename extension.
3. Handle cancellation without side effects.
4. Prevent accidental overwrite of protected project files.
5. Respect existing destination protection policies.
6. Require appropriate confirmation before replacing an ordinary existing destination.
7. Reject invalid destinations.
8. Handle permission and file-access errors.
9. Preserve existing files if copying fails.
10. Verify the copied artifact against the source.

Do not implement a second independent poster-generation pipeline.

---

## SECTION 10 — POSTER PROVENANCE

The A1 poster is a prepared academic deliverable for the reference Forth Bridge model.

It is not automatically a live report of an arbitrary edited project.

Ensure that the interface does not misleadingly imply that the poster reflects unsaved edits, a different model, or newly executed scenarios.

Use a concise tooltip, description, or appropriate existing information mechanism to identify it as the prepared reference-project academic poster.

Opening or copying the poster must not require reanalysis.

---

## SECTION 11 — POSTER ACCESS VERIFICATION

Verify:

- PDF command resolves the correct file.
- PNG command resolves the correct file.
- Save As produces byte-identical copies.
- Missing-file handling.
- Invalid destination handling.
- Existing destination protection.
- Cancelled file dialogs.
- Relative path resolution.
- Paths containing spaces.
- Unicode paths where supported.
- Operation before and after analysis.
- Operation while an edited project is open.
- No changes to project revisions or analytical results.
- No unexpected application freeze.

Capture actual Windows evidence showing the new menu and successful document routing.

Do not fabricate screenshots.

---

# CHECKPOINT 4B.1-B — MOUSE, TOUCHPAD, AND CAMERA NAVIGATION

## SECTION 12 — UNRESOLVED USER-REPORTED CONCERNS

The user previously reported that the following interactions were not working correctly:

- Mouse dragging.
- Touchpad dragging.
- Model rotation.
- Panning.
- General viewport navigation.

The final Group 4B report did not explicitly establish whether these concerns were reproduced, corrected, and verified.

Treat them as unresolved until supported by specific evidence.

Do not assume they are fixed merely because the cumulative regression suite passed.

---

## SECTION 13 — ROOT-CAUSE INVESTIGATION

Inspect the actual event-handling implementations for both OpenGL and Matplotlib.

Investigate, where applicable:

- Mouse press, move, and release events.
- Button and modifier states.
- Drag thresholds.
- Mouse tracking.
- Event filters.
- Event propagation.
- Widget focus.
- Mouse capture and release.
- Coordinate conversion.
- Device-pixel-ratio handling.
- Renderer-specific camera controls.
- Overlay widgets.
- Selection and picking interactions.
- Toolbar navigation modes.
- Touchpad-generated mouse events.
- Wheel angle and pixel deltas.
- High-resolution scrolling.
- Renderer switching.
- Analysis-related interaction locks.
- Stale navigation state.
- Modeless dialog focus interactions.

Identify actual causes from the code and reproducible behavior.

Do not make speculative changes across multiple renderer implementations without evidence.

---

## SECTION 14 — NAVIGATION TEST MATRIX

Evaluate navigation separately for:

### Renderers

- OpenGL.
- Matplotlib fallback.

### Workspaces

- Model.
- Loads.
- Results.
- Any other existing workspace that contains an interactive model viewport.

### Input methods

- Physical mouse behavior where user testing is available.
- Programmatically generated mouse events.
- Touchpad-equivalent event sequences where supported.
- Wheel and high-resolution scroll events.
- Existing keyboard-modified navigation.

### Application states

- Fresh startup.
- Reference model loaded.
- Before analysis.
- After successful analysis.
- After scenario switching.
- After renderer switching.
- After opening and closing Model Editor.
- After opening and closing Member Detail Report.
- After closing other modeless dialogs.
- After resizing or maximizing the application.

Do not represent simulated touchpad events as actual physical touchpad verification.

---

## SECTION 15 — ROTATION

Verify the application's intended rotation gesture and document it accurately.

Rotation must:

- Respond consistently to the supported drag gesture.
- Update the camera smoothly.
- Preserve the current model.
- Preserve analytical results.
- Preserve selected entities unless existing behavior intentionally changes selection.
- Avoid unintended picking.
- Avoid camera jumps.
- Avoid invalid camera states.
- Stop correctly when the drag ends.
- Remain functional after repeated interactions.

Preserve existing working navigation bindings.

Do not arbitrarily replace established controls with new gestures.

---

## SECTION 16 — PANNING

Verify the application's intended pan gesture.

Panning must:

- Translate the view appropriately.
- Preserve orientation.
- Preserve the current zoom or camera distance where applicable.
- Avoid unintended rotation.
- Avoid unintended entity selection.
- Remain responsive during continuous dragging.
- Recover correctly after button release or focus loss.

Check modifier-based and button-based panning where already supported.

---

## SECTION 17 — ZOOMING

Verify existing zoom functionality through supported input methods.

Check:

- Mouse wheel.
- Touchpad scrolling.
- High-resolution pixel-delta events.
- Existing zoom toolbar commands.
- Fit All or Zoom Extents.
- Existing zoom-to-selection commands.

Avoid excessive sensitivity, unexpected direction reversal, and abrupt jumps.

Do not introduce unsupported gesture claims.

If native pinch gestures are not implemented, distinguish that limitation from ordinary touchpad scrolling.

---

## SECTION 18 — SELECTION AND DRAG SEPARATION

Preserve the distinction between:

- Single-click selection.
- Double-click member inspection.
- Camera dragging.
- Empty-space interaction.
- Existing Fit All behavior.
- Context-menu actions.

Dragging must not accidentally open Member Detail Report.

A completed camera gesture must not leave the renderer in a stuck selection or navigation state.

Verify that existing member picking remains accurate.

---

## SECTION 19 — RENDERER SWITCHING

Investigate whether navigation state becomes invalid after switching between OpenGL and Matplotlib.

Preserve the accepted camera-transfer behavior.

Verify that:

- Both renderers remain independently navigable.
- Selection remains consistent where already supported.
- Switching renderers does not leave stale mouse state.
- Switching renderers does not require application restart.
- Renderer failure and fallback do not disable navigation.
- Camera changes do not modify analytical data.

Do not introduce a major renderer abstraction or architectural rewrite.

---

## SECTION 20 — TOUCHPAD LIMITATIONS AND HUMAN VERIFICATION

Implement corrections for reproducible touchpad-equivalent event-handling defects.

If physical hardware interaction cannot be performed by the agent, explicitly state:

- Which event sequences were simulated.
- Which application states were tested.
- Which behaviors passed.
- Which physical gestures remain unverified.
- Exact steps for the user to verify them.

Provide a concise navigation reference listing the actual supported gestures for each renderer.

Do not claim physical mouse or touchpad verification based solely on automated Qt events.

---

## SECTION 21 — NAVIGATION PERFORMANCE

Measure performance only where a confirmed navigation issue requires it.

Avoid unnecessary scene reconstruction during camera-only changes.

Inspect for:

- Repeated geometry rebuilding.
- Unnecessary analytical recomputation.
- Excessive redraw requests.
- Repeated expensive selection operations.
- Accumulating event connections.
- Blocking operations on the GUI thread.

Use the existing renderer architecture and caching mechanisms.

Do not introduce new dependencies or speculative performance optimizations.

If a measurable improvement is claimed, provide comparable before-and-after measurements and the actual measurement method.

---

# CHECKPOINT 4B.1-C — TARGETED INTERFACE AND LIFECYCLE ACCEPTANCE

## SECTION 22 — APPLICATION SHUTDOWN

The previous checkpoint corrected a modeless editor lifecycle issue and verified successful application exit after analysis.

Preserve that correction.

Perform focused verification of:

- Closing before analysis.
- Closing after analysis.
- Closing with Model Editor open.
- Closing with Member Detail Report open.
- Closing with other modeless dialogs open.
- Closing with unsaved project changes.
- Closing while a supported background operation is active.
- Cancelling an exit request.
- Completing a deferred exit request.

Do not terminate an active computation unsafely.

Respect existing cancellation and unsaved-change policies.

Do not use forced process termination as the normal shutdown solution.

If a failure is reproduced, investigate its actual lifecycle cause and implement the smallest reliable correction.

---

## SECTION 23 — TABLE AND FONT READABILITY

The previous user screenshots showed dark purple alternating table rows with dark text, making values difficult to read.

Group 4B reportedly corrected these issues.

Verify that the correction remains effective in relevant interfaces, including:

- Nodes.
- Members.
- Supports.
- Materials.
- Sections.
- Load cases and combinations.
- Results spreadsheets.
- Member station tables.
- Governing response tables.
- Independent benchmark tables.
- Numerical matrix tables.
- Material Take-Off.
- Model Diagnostics.

Inspect normal, alternating, selected, hovered, focused, disabled, and inactive-selection states.

Ensure readable foreground/background contrast.

Avoid dark text on dark backgrounds and light text on light backgrounds.

Do not replace the entire accepted application theme.

Correct only confirmed styling defects and inconsistent palette usage.

---

## SECTION 24 — TABLE LAYOUT AND RESPONSIVENESS

Inspect representative tables for:

- Clipped headers.
- Truncated essential identifiers.
- Overlapping text.
- Inaccessible columns.
- Incorrect horizontal scrolling.
- Incorrect vertical scrolling.
- Excessively wide columns.
- Inconsistent numeric alignment.
- Unreadable selection highlights.
- Unnecessary unused space.

Preserve full-precision underlying values.

Do not modify numerical data merely to improve display formatting.

Use existing resizing, scrolling, tooltip, and precision controls where suitable.

Check representative layouts at effective Qt scaling of 100%, 125%, 150%, and 200%.

Distinguish effective Qt scaling tests from physical monitor testing.

---

## SECTION 25 — VIEWPORT AND MODEL EDITOR VISUALS

Verify that the Model Editor preview remains readable and correctly represents the loaded model.

Inspect:

- Model fit.
- Axis labels.
- Coordinate-system descriptions.
- Preview sizing.
- Overlapping tick labels.
- Selection visibility.
- Support visibility.
- Geometry visibility.
- Behavior during window resizing.

Preserve the distinction between CSV coordinates and application display coordinates.

Do not change model geometry, analytical coordinates, connectivity, or support assignments to improve visual appearance.

Any visualization-only transformation must remain separate from analytical data.

---

## SECTION 26 — ACADEMIC ASSESSMENT PRESENTATION

Verify the Member Detail Report assessment presentation introduced in Group 4B.

Ensure that unsupported or unverified resistance calculations are clearly identified as Not evaluated.

Distinguish:

- Analytical demand.
- Assigned properties.
- Missing required inputs.
- Unverified assessment references.
- Unsupported calculation methods.
- Numerical resistance.
- Utilization or demand-capacity ratio.

Do not display a numerical resistance or utilization ratio unless the necessary verified inputs and applicable assessment method are established.

Do not replace missing references with invented references.

Do not convert Not evaluated into Pass or Fail.

Preserve the actual local-axis definitions and signed analytical demands.

Use clear, concise explanations rather than unnecessary repeated warnings.

---

## SECTION 27 — INTERFACE CONSISTENCY

Perform a bounded visual inspection of the application areas affected by this checkpoint.

Correct confirmed defects involving:

- Unreadable text.
- Inconsistent foreground and background colors.
- Clipped essential controls.
- Overlapping labels.
- Incorrectly enabled or disabled actions.
- Broken command routing.
- Unclear status messages.
- Inconsistent selection behavior.

Do not undertake a full application redesign.

Do not add unrelated features.

If an interface issue is purely subjective and does not affect readability, functionality, or academic presentation, record it as optional and leave it unchanged.

---

# CHECKPOINT 4B.1-D — ACADEMIC METADATA AND DOCUMENTATION

## SECTION 28 — CONFIRMED ACADEMIC INFORMATION

Use the following confirmed information consistently:

Team members:

- Roallos, Gene Lowelle
- Lopez, Francine Joy

Institution:

Technological University of the Philippines – Manila

Degree program:

Bachelor of Science in Civil Engineering

Course and section:

BSCE - 3D

Subject:

Numerical Method Solutions

Professor:

Mark Airol B. Escranda

Do not identify Professor Mark Airol B. Escranda merely as the handout presenter.

Remove redundant parenthetical abbreviations:

- (TUP-M)
- (BSCE)

Retain BSCE - 3D because it identifies the course and section.

Do not invent individual contributions, student numbers, signatures, or instructor approval.

---

## SECTION 29 — POSTER METADATA VERIFICATION

Inspect the actual final poster PDF and PNG.

Confirm that:

- Both team members are correctly named.
- The institution is correctly identified.
- The degree program is correctly identified.
- BSCE - 3D is retained.
- Numerical Method Solutions is retained.
- Professor Mark Airol B. Escranda is correctly attributed.
- Redundant parenthetical abbreviations are absent.
- The academic limitations remain visible.
- No numerical or engineering claims were unintentionally changed.

If all requirements are already satisfied, do not regenerate the poster.

If a correction is necessary, modify the reproducible source and regenerate the affected poster artifacts.

Preserve previous accepted poster versions.

---

## SECTION 30 — DOCUMENTATION UPDATE

Update only the documentation affected by this checkpoint.

Include:

- How to access the A1 poster from the application.
- How to save a copy of the poster.
- Actual supported mouse and touchpad navigation controls.
- Any renderer-specific differences.
- Any unresolved physical hardware verification.
- Relevant corrected interface behavior.
- Final release identification.

Update the submission index and user acceptance checklist where necessary.

Do not unnecessarily regenerate the complete academic documentation package.

Do not modify accepted numerical report content solely because a menu command was added.

---

## SECTION 31 — ENGINEERING LIMITATIONS

Preserve all previously documented engineering limitations, including:

- GEO-001 terminal connectivity intent.
- Instructor-approved regulatory applicability.
- Wind and seismic input assumptions.
- Physical section dimensions.
- Torsional property assumptions.
- Connection and restraint idealization.
- Serviceability criteria.
- Resistance and utilization criteria.

These are engineering clarification items, not automatically software defects.

Do not modify the reference model or invent engineering information to eliminate these limitations.

The application remains an academic structural analysis and numerical-method demonstration tool.

Do not claim professional engineering certification, verified bridge safety, or regulatory compliance.

---

# CHECKPOINT 4B.1-E — VERIFICATION AND REGRESSION

## SECTION 32 — CORRECTIVE REGISTER

Create a concise corrective register containing:

- Finding identifier.
- User-reported or independently discovered issue.
- Reproduction procedure.
- Actual observed behavior.
- Expected behavior.
- Root cause.
- Severity.
- Affected files.
- Implemented correction.
- Verification evidence.
- Remaining limitations.
- Final disposition.

Use severity classifications appropriate to the project.

Prioritize functional defects over cosmetic preferences.

Do not mark a finding corrected without evidence.

---

## SECTION 33 — FOCUSED TESTING

Add focused regression coverage for confirmed defects and new poster commands.

Where appropriate, cover:

- Relative poster path resolution.
- PDF and PNG command routing.
- Byte-identical Save As.
- Missing-file handling.
- Protected destination handling.
- Cancellation.
- Renderer navigation event handling.
- Drag-state reset.
- Renderer switching.
- Selection preservation.
- Dialog lifecycle.
- Table palette readability.

Use the existing test framework.

Do not add redundant tests that merely duplicate previously accepted coverage.

Do not weaken existing assertions or tolerances.

---

## SECTION 34 — CONTROLLED WINDOWS VERIFICATION

Perform an integrated Windows replay using the existing supported environment.

Preserve the accepted Python and dependency versions.

Verify:

1. Application startup.
2. Reference project loading.
3. A1 poster menu access.
4. Poster PDF and PNG routing.
5. Poster Save As.
6. OpenGL navigation.
7. Matplotlib navigation.
8. Selection and member inspection.
9. Representative Model Editor tables.
10. Reference analysis.
11. Post-analysis navigation.
12. Normal application shutdown.

Use disposable project copies for any operation that modifies data or settings.

Do not contaminate the reference model directory with probe-generated settings, trial outputs, or temporary files.

Record actual results.

---

## SECTION 35 — CUMULATIVE REGRESSION POLICY

Use focused tests during implementation.

After all substantive corrections are complete, run one final cumulative regression suite if production application code has changed.

The previously accepted baseline is 274 passing tests.

The final suite must have:

- Zero unexpected failures.
- Zero errors.
- Zero unexplained skips.

If the suite fails:

1. Investigate the actual failure.
2. Correct confirmed regressions.
3. Rerun affected tests.
4. Complete an appropriate final regression verification.

Do not report a failed or contaminated test run as successful.

Do not repeatedly execute expensive full suites without justification.

---

## SECTION 36 — NUMERICAL EVIDENCE PRESERVATION

The intended changes concern publication access, navigation, interface readability, and application lifecycle.

The analytical solver, recovery code, model inputs, and dependency pins should remain unchanged.

Verify their preservation using appropriate Git comparisons and file hashes.

If analytical implementation and inputs remain unchanged:

- Retain the accepted 548 independent benchmark checks.
- Retain the accepted 35 reference equilibrium checks.
- Retain the historical 23,305,785 exact numerical comparisons.
- Clearly distinguish historical evidence from newly executed checks.

Do not rerun millions of numerical comparisons merely to reproduce an unchanged result.

If an unexpected analytical change is necessary, stop and explain why before expanding the scope.

---

## SECTION 37 — VISUAL EVIDENCE

Capture representative actual application screenshots demonstrating:

- Integrated A1 poster menu.
- Corrected navigation behavior where screenshots can establish it.
- Readable Model Editor tables.
- Relevant corrected interface areas.
- Correct academic poster attribution if changed.

Use before-and-after captures only for actual corrected visual defects.

Do not create artificial or misleading screenshots.

A static screenshot alone is insufficient evidence of successful dragging, rotation, or panning. Supplement it with event logs, camera-state comparisons, or appropriate controlled replay evidence.

---

# CHECKPOINT 4B.1-F — FINAL RELEASE AND CLOSEOUT

## SECTION 38 — RELEASE PRESERVATION

Preserve both previously accepted archives:

`C:\Projects\Forth_Bridge_Final_Submission_Verified.zip`

`C:\Projects\Forth_Bridge_Final_Submission_Enhanced_Verified.zip`

Verify that their recorded hashes remain unchanged.

Do not overwrite either archive.

If substantive corrections or the authorized poster integration are completed and verified, create a new supplementary release:

`C:\Projects\Forth_Bridge_Final_Submission_Enhanced_Final_Verified.zip`

If that filename already exists, use a distinct revision-specific filename rather than overwriting an existing release.

---

## SECTION 39 — PACKAGE CONTENTS

Ensure that the new archive contains the complete runnable project and all required academic deliverables.

Include:

- Updated application source.
- Required model data.
- Dependency declarations.
- Launch scripts.
- Accepted academic poster PDF and PNG.
- Reproducible poster source.
- Calculation report.
- Coordinated drawing set.
- Required CSV results.
- User manual.
- Installation guide.
- Validation report.
- Demonstration guide.
- Technical defense guide.
- Contribution statement.
- Final submission index.
- Human acceptance checklist.
- Relevant verification records.

Exclude unnecessary temporary files, caches, virtual environments, and unrelated trial artifacts.

Do not delete those files from the user's working directory merely to exclude them from packaging.

---

## SECTION 40 — ARCHIVE VERIFICATION

Verify:

- ZIP integrity.
- Payload manifest completeness.
- Payload hashes.
- Required relative documentation references.
- Required poster assets.
- Launcher availability.
- Correct extraction behavior.
- Absence of unsafe archive paths.
- Absence of unintended protected-file modifications.

Create a SHA-256 record and verification receipt.

Extract the actual final archive into a separate writable Windows folder containing spaces.

Launch the extracted application.

Verify the integrated poster commands from that extracted release.

Run a representative reference analysis and confirm normal application shutdown.

Reuse the accepted clean-install evidence if dependency declarations remain unchanged.

Do not unnecessarily download and reinstall the complete environment unless required to verify a specific packaging defect.

---

## SECTION 41 — HUMAN ACCEPTANCE

Prepare a concise checklist covering:

- Physical mouse dragging.
- Physical touchpad dragging.
- Rotation.
- Panning.
- Zooming.
- OpenGL navigation.
- Matplotlib navigation.
- Poster access.
- Poster Save As.
- Table readability.
- Normal application shutdown.
- Academic attribution.
- Physical A1 print proof.
- Team contribution confirmation.
- Live demonstration rehearsal.

Mark physical interactions as pending unless genuinely performed and confirmed.

Do not sign or complete human acceptance on the user's behalf.

---

## SECTION 42 — GOVERNANCE AND LOCAL CHECKPOINTS

Update relevant governance files without duplicating extensive documentation.

Record:

- Completed corrective work.
- New poster access functionality.
- Verified navigation behavior.
- Unresolved physical verification.
- Regression results.
- Protected-file verification.
- Final archive identification.
- Remaining academic and engineering limitations.

Create recoverable local Git checkpoints after coherent groups of corrections.

Keep unrelated user changes outside the commits.

Do not push or merge.

---

## SECTION 43 — REQUIRED FINAL REPORT

Return a structured final report containing:

### A. Completion status

Report each supplementary checkpoint individually:

- 4B.1-A — Poster access.
- 4B.1-B — Navigation.
- 4B.1-C — Interface and lifecycle.
- 4B.1-D — Academic metadata and documentation.
- 4B.1-E — Verification.
- 4B.1-F — Release packaging.

### B. Corrective findings

List actual defects, root causes, corrections, and evidence.

### C. Poster integration

Report exact menu location, commands, source files, and Save As verification.

### D. Navigation results

Provide separate results for OpenGL and Matplotlib.

Explicitly distinguish automated mouse-event verification, simulated touchpad-equivalent events, and actual physical hardware verification.

### E. Numerical preservation

Report whether solver, recovery, model inputs, dependencies, and accepted numerical evidence remain unchanged.

### F. Regression results

Report actual test counts, duration, failures, errors, and skips.

### G. Release information

Report:

- Starting commit.
- Final commit.
- Branch.
- Final ZIP path.
- Archive size.
- Archive entry count.
- Verified payload count.
- SHA-256 checksum.
- Verification receipt path.
- Fresh extraction verification.
- Protected baseline verification.

### H. Remaining limitations

List unresolved issues, human acceptance requirements, and engineering clarification items.

Do not conceal failures or limitations.

---

## SECTION 44 — ALLOWANCE CONSERVATION

The user currently reports:

- 48% remaining five-hour allowance.
- 19% remaining weekly allowance.
- Zero additional purchased credits.

The academic submission deadline is December 2, 2026.

Treat the remaining weekly allowance as limited.

Prioritize:

1. Reproducible functional defects.
2. Navigation reliability.
3. Direct poster access.
4. Confirmed interface readability defects.
5. Verification and final packaging.

Avoid:

- Unnecessary architectural changes.
- Repeated full-repository inspections.
- Repeated expensive numerical verification.
- Excessive documentation generation.
- Unrelated feature development.
- New dependencies.
- Repeated full regression runs without justification.
- Regenerating unchanged academic deliverables.
- Speculative optimization.

The planning target is approximately 5–9 weekly allowance percentage points for this supplementary checkpoint. This is not a measured or guaranteed consumption limit.

Do not claim access to live allowance information unless it is actually available.

If a major unexpected defect threatens the remaining budget, preserve completed work, document the blocker, and pause before expanding scope.

---

## SECTION 45 — INTERRUPTION AND EMERGENCY RECOVERY

If execution is interrupted by the five-hour limit, weekly limit, environment failure, or session termination:

- Preserve all valid completed changes.
- Maintain recoverable local checkpoints.
- Record the exact completed and incomplete sections.
- Record tests already executed.
- Record any failing tests.
- Identify the next required action.
- Preserve both protected baseline archives.
- Do not leave a partially verified archive labeled as the final accepted release.

On resumption, inspect the actual repository state and continue from the first unfinished requirement.

Do not restart completed work.

---

## SECTION 46 — FINAL ACCEPTANCE CONDITIONS

This supplementary checkpoint is technically complete only when:

1. A1 poster access is integrated and verified.
2. Poster copying preserves accepted artifact bytes.
3. Navigation defects are investigated and reproducible software defects are corrected.
4. Remaining physical hardware verification is explicitly disclosed.
5. Confirmed interface defects are corrected.
6. Application shutdown remains reliable.
7. Academic metadata is consistent.
8. Accepted analytical functionality remains preserved.
9. Appropriate regression verification passes.
10. The supplementary release is packaged and verified.
11. Both previous release archives remain protected.
12. All remaining limitations are accurately documented.

Do not declare unrestricted acceptance if a critical software defect remains unresolved.

---

## SECTION 47 — FINAL STOP CONDITION

After completing this supplementary checkpoint, stop.

Do not initiate Phase 13.

Do not initiate another general enhancement phase.

Do not add unrelated features.

Do not unnecessarily modify accepted functions.

The objective is a stable, readable, accessible, reproducible, and academically defensible final software submission.

Implement actual corrections, verify them accurately, preserve the accepted work, and provide the final handoff report.