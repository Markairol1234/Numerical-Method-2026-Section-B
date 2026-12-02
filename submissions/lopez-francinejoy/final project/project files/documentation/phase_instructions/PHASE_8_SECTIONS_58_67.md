# FORTH BRIDGE STRUCTURAL SOFTWARE
# PHASE 8 — TARGETED FINAL CLOSEOUT
# SUPPLEMENTARY SECTIONS 58–67

## Section 58 — Implementation baseline and load scaling consistency

Continue directly in the existing repository:

`C:\Projects\Forth_Bridge_Project`

Current branch:

`phase-8-opengl-renderer`

Latest partial checkpoint:

`e325be898c7083fdc1d3f7e39e22d2af4b19fde2`

Previous accepted Phase 7 checkpoint:

`81c64b29d32cd74f9c5f1051d5e0c8a617944f9e`

Current partial archive:

`C:\Projects\Forth_Bridge_Phase8_Partial.zip`

SHA-256:

`3dbe66f0e0277486451fd74955c62704f8309917bc087ac069aa810360a5c8`

Current verified baseline:

- 227 passing automated tests.
- Zero failures, errors, or skips.
- 668 packaged files.
- 667 verified payload hashes.
- 46 SVG assets.
- 23,305,785 previously verified exact numerical comparisons across 35 scenarios.
- Intel UHD Graphics OpenGL 4.6 context successfully initialized.
- Node and member picking verified at DPR 1.0, 1.25, 1.5, and 2.0.
- All nine original basic load cases exercised.
- Representative manual loads and combination visualization exercised.
- All six internal force diagrams exercised.
- Stale-result rejection verified.
- Matplotlib fallback verified.
- Detached A/B/A project switching verified.

Inspect the actual repository state before making changes.

Read the complete original 57-section Phase 8 instruction, renderer parity matrix, acceptance record, screenshot defect register, and applicable project governance records.

Do not restart Phase 8.

Do not repeat completed implementation unnecessarily.

These supplementary Sections 58–67 authorize completion of the remaining Phase 8 requirements.

### 58.1. Preserve existing renderer functionality

Preserve the already implemented:

- OpenGL wireframe rendering.
- Steel-tone shaded members.
- Section-based colors.
- Member transparency.
- Node markers.
- Support symbols.
- Grid and global axes.
- Load glyphs.
- Six internal force diagrams.
- Reaction components.
- Recovered deformation.
- High-DPI picking.
- Renderer selection.
- Matplotlib fallback.
- PyVista preference migration.
- Existing Phase 7 interface corrections.

Preserve the documented schematic nature of shaded section geometry where fabrication dimensions are unavailable.

Do not invent section dimensions.

### 58.2. Resolve load scaling inconsistency

Complete the remaining load scaling parity between:

- Matplotlib Model.
- Matplotlib Loads.
- OpenGL Model.
- OpenGL Loads.

Inspect the actual graphical load generation and scaling implementation.

Identify whether inconsistent scaling originates from:

- Separate normalization methods.
- Different reference magnitudes.
- Different model dimensions.
- Different graphical scale factors.
- Different viewport calculations.
- Different scenario filtering.
- Different glyph-generation paths.
- Inconsistent settings propagation.

Use a consistent renderer-independent graphical scaling convention wherever appropriate.

Equivalent load records, scenario settings, and graphical scale preferences should produce equivalent graphical meaning across both renderers and workspaces.

Exact pixel-identical appearance is not required when camera projection or renderer implementation differs.

### 58.3. Verify applicable load categories

Verify graphical scaling and placement for:

- C1 — Bridge self-weight.
- C2 — Bridge deck dead load.
- C3 — Railway live load.
- C4 — Bridge point load.
- C5 — Longitudinal wind.
- C6 — Transverse wind.
- C7 — Longitudinal seismic.
- C8 — Transverse seismic.
- C9 — Temperature.
- Manual nodal forces.
- Manual nodal moments.
- Member point loads.
- Member distributed loads.
- Representative signed combinations.

Preserve actual load locations, directions, magnitudes, and scenario identity.

Negative values must reverse the applicable graphical direction.

Preserve the distinction between temperature changes, equivalent thermal actions, and external mechanical loads.

Do not modify the underlying load calculations.

Do not introduce a competing analytical load-generation implementation.

---

## Section 59 — Load legends and selected-record highlighting

### 59.1. Shared legend behavior

Complete consistent load legends across Model and Loads in both renderers.

Legends must reflect the actual displayed:

- Active scenario.
- Load category.
- Load direction.
- Load color.
- Applicable magnitude.
- Engineering units.
- Graphical scaling convention.
- Thermal-action distinction.
- Applicable graphical sampling or thinning.

The legend must not describe a load that is not part of the active displayed scenario.

Ensure that switching cases or combinations updates the legend correctly.

Preserve existing fixed screen-space informational overlays.

Do not allow legends to scale with structural geometry during zoom, pan, or rotation.

### 59.2. Selected-load highlighting

Complete selected-record highlighting across both renderers and workspaces.

Where supported by the existing application, selecting a load record through:

- Load inspection.
- Load spreadsheets.
- Model Explorer.
- Applicable graphical selection.
- Existing load detail controls.

Must identify and highlight the corresponding graphical load.

Use stable source-record identifiers.

Do not use temporary graphical array positions as permanent load identities.

Verify:

- Correct load record selected.
- Correct associated node or member.
- Correct load station.
- Correct scenario.
- Correct graphical highlight.
- Selection clearing.
- Selection updates.
- Scenario switching.
- Renderer switching.
- Workspace switching.

Where a selected load is not part of the active scenario, show an appropriate status or clear the incompatible selection.

Do not display a misleading highlight on an unrelated load.

### 59.3. Preserve load inspection

Preserve existing:

- Copy Detail.
- Load inspection.
- Load spreadsheet navigation.
- Actual load magnitudes.
- Signed factors.
- Source-record provenance.
- Existing selection synchronization.

Do not introduce unintended model edits through graphical load selection.

---

## Section 60 — Native verification of nonzero support moments

The previous Phase 8 verification exercised reaction visualization, but native verification of nonzero support moments remains open.

### 60.1. Establish a disposable verification fixture

Use an existing suitable benchmark or a disposable verification model with independently established nonzero support moments.

Do not modify the reference Forth Bridge model to manufacture nonzero reactions.

Use the existing verified solver and reaction-recovery implementation.

Ensure that the verification fixture has meaningful expected reaction values and documented units and sign conventions.

### 60.2. Verify reaction components

Verify the applicable six global reaction components:

- Fx.
- Fy.
- Fz.
- Mx.
- My.
- Mz.

Exercise nonzero moment visualization in each applicable direction using suitable verification fixtures.

Confirm:

- Correct support location.
- Correct component.
- Correct sign.
- Correct direction.
- Correct magnitude label.
- Correct engineering units.
- Correct graphical scale.
- Correct component visibility.
- Correct legend.
- Correct scenario identity.

Compare the displayed values against authoritative computed reaction records.

Do not treat the existence of a moment symbol as proof that the correct numerical component is being displayed.

### 60.3. Reaction settings and stale protection

Verify that Results View Settings can independently control applicable reaction components.

Verify that zero-valued components do not produce misleading nonzero glyphs.

Verify that stale or unavailable results do not produce current-looking reaction diagrams.

Preserve the existing reaction calculations and global coordinate convention.

---

## Section 61 — Overview, navigation, and viewport functionality

Complete the remaining overview and navigation parity requirements identified in the renderer parity matrix.

### 61.1. Overview functionality

Inspect the actual existing overview implementation and associated controls.

Ensure that the applicable overview functionality works when OpenGL is active.

Preserve the existing intended purpose of the overview rather than introducing an unrelated navigation feature.

Verify applicable:

- Overview visibility.
- Current model representation.
- Orientation synchronization.
- Camera synchronization.
- Navigation updates.
- Workspace switching.
- Renderer switching.
- Project switching.
- Viewport resizing.

If the existing overview is interactive, verify its actual interaction behavior.

Do not mark overview parity complete merely because the control opens.

### 61.2. Navigation parity

Complete any remaining behavioral verification for:

- Rotate mode.
- Pan mode.
- Middle-mouse pan.
- Mouse-wheel zoom.
- Zoom Extents.
- Applicable Zoom Box.
- Standard views.
- Orthographic projection.
- Perspective projection.
- Reset Camera.
- Expanded viewer.
- Fullscreen.

Verify that OpenGL and Matplotlib provide consistent user-facing navigation directions and reasonable sensitivity.

Do not unnecessarily change navigation behavior that already passed verification.

### 61.3. Grid and projected-axis readability

Reconcile the previously deferred projected-axis crowding and tick-label overlap.

Verify readable:

- Global X, Y, and Z labels.
- Grid lines.
- Coordinate reference information.
- Axis direction indicators.
- Applicable tick labels.

Use responsive label density and appropriate screen-space sizing.

Do not remove all coordinate information merely to eliminate overlap.

Preserve the established global coordinate convention:

- X — Longitudinal.
- Y — Vertical.
- Z — Transverse.

### 61.4. Preserve accepted interface layout

Preserve all accepted Phase 7 interface corrections, including:

- Compact ribbon.
- File dropdown.
- Quick Access controls.
- Ribbon group separators.
- Properties on the left.
- Model Explorer on the right.
- Panel outlines.
- Full-width workspace divider.
- Five workspace tabs.
- Dock recovery.
- Fixed informational overlays.

Do not reopen Phase 7 for another interface redesign.

---

## Section 62 — Camera transfer and preservation

Complete the remaining camera transfer and preservation requirements.

### 62.1. Inspect camera state representation

Inspect how both renderers represent:

- Camera orientation.
- Viewing target.
- Pan position.
- Zoom level.
- Camera distance.
- Projection mode.
- Viewport dimensions.
- Applicable clipping planes.

Use a consistent transferable camera representation where practical.

Avoid maintaining conflicting camera state that causes unexpected resets.

### 62.2. Renderer switching

Verify camera transfer during:

- Matplotlib to OpenGL.
- OpenGL to Matplotlib.
- Repeated renderer switching.
- Switching with orthographic projection.
- Switching with perspective projection.
- Switching after manual pan.
- Switching after manual rotation.
- Switching after manual zoom.

Preserve the same approximate viewing orientation, target, framing, and projection.

Exact pixel-identical rendering is not required.

Document any unavoidable differences in camera mathematics.

### 62.3. Workspace switching

Verify applicable camera behavior when switching between:

- Model.
- Loads.
- Results.
- Expanded viewer.
- Fullscreen.

Preserve separate workspace camera states where required by the existing application design.

Do not overwrite a valid workspace-specific camera preference unnecessarily.

### 62.4. Camera preservation during updates

Verify that camera state remains stable during:

- Load-case switching.
- Combination switching.
- Result-component switching.
- Member color changes.
- Transparency changes.
- Grid and axis changes.
- Selection changes.
- Settings preview.
- Settings cancellation.
- Settings application.
- Window resizing.
- Dock resizing.
- Ribbon collapse and expansion.
- Routine scene redraw.

A deliberate Zoom Extents or Reset Camera command may change the camera appropriately.

Routine scene updates must not cause unexpected camera resets.

### 62.5. Project changes

Preserve the previously verified A/B/A project isolation.

Ensure that camera transfer does not introduce stale geometry, stale selection, or incorrect scenario information.

---

## Section 63 — Sustained rendering performance and caching

The previous Phase 8 report recorded:

- Median shaded framebuffer capture: 5.30 ms.
- Median full force-diagram scene update: 538.10 ms.
- Measurement at DPR 1.25.
- Intel UHD Graphics OpenGL 4.6 context.

These measurements describe different operations.

They do not independently establish sustained frame rate or prove that OpenGL is faster than Matplotlib.

### 63.1. Establish comparable performance measurements

Use the reference model containing:

- 861 nodes.
- 2,008 members.
- 16 supports.
- 14 section definitions.

Compare representative Matplotlib and OpenGL operations using comparable:

- Model data.
- Display modes.
- Visible elements.
- Viewport dimensions.
- Display scaling.
- Scenario selection.
- Camera orientation.
- Graphical settings.

Record the actual measurement method and hardware environment.

### 63.2. Measure sustained interaction

Measure representative sustained:

- Rotation.
- Pan.
- Zoom.
- Wireframe navigation.
- Shaded-model navigation.
- Navigation with load overlays.
- Navigation with force-diagram overlays.

Use a reproducible interaction sequence.

Record appropriate metrics such as:

- Median frame or update time.
- 95th-percentile frame or update time.
- Observable interaction stalls.
- Applicable sustained frame rate.
- Scene reconstruction count.
- Relevant CPU and GPU timing distinctions.

Do not report framebuffer capture time as sustained interactive FPS.

Do not fabricate performance measurements.

### 63.3. Measure scenario and settings updates

Measure representative:

- Load-case switching.
- Combination switching.
- Force-diagram component switching.
- Reaction visibility changes.
- Deformation visibility changes.
- Member color changes.
- Selection changes.
- Renderer switching.

Investigate the reported 538.10 ms full diagram scene update.

Identify whether the delay is caused by:

- Numerical data retrieval.
- Repeated result processing.
- Diagram geometry construction.
- Excessive graphical object creation.
- Buffer uploads.
- Unnecessary structural geometry reconstruction.
- Label generation.
- Rendering synchronization.
- Other confirmed bottlenecks.

### 63.4. Correct confirmed performance defects

Optimize only demonstrated bottlenecks.

Where appropriate:

- Reuse unchanged structural geometry.
- Reuse existing vertex buffers.
- Cache scenario-specific graphical data.
- Batch graphical primitives.
- Separate camera updates from scene reconstruction.
- Update only affected graphical objects.
- Reuse existing force-diagram data.
- Invalidate caches only when relevant inputs change.

Do not rebuild the entire structural scene during every camera movement.

Do not rerun structural analysis merely to update the camera or display settings.

Preserve correct cache invalidation during:

- Model editing.
- Project switching.
- Analysis reruns.
- Scenario changes.
- Display settings changes.
- Stale-result transitions.

### 63.5. Performance acceptance

The objective is demonstrably smoother and more responsive practical interaction.

Do not impose arbitrary FPS targets without considering hardware limitations.

Do not sacrifice numerical accuracy, entity identity, load positions, force-diagram discontinuities, or graphical correctness for performance.

Distinguish:

- Normal one-time scene construction.
- Scenario-specific updates.
- Sustained camera interaction.
- Actual rendering bottlenecks.

Report before-and-after measurements for any performance corrections.

---

## Section 64 — Complete remaining renderer parity and settings verification

Read and reconcile:

`documentation/RENDERER_PARITY_MATRIX.md`

`documentation/RENDERER_IMPLEMENTATION.md`

`RENDERER_REQUIREMENTS.md`

`verification/PHASE_8_FINAL_ACCEPTANCE.md`

The original 57-section Phase 8 instruction remains governing.

### 64.1. Reconcile all parity requirements

Classify each applicable requirement as:

- Implemented and verified.
- Implemented but not fully verified.
- Partially implemented.
- Unsupported with documented justification.
- Blocked.
- Deferred to a later authorized phase.

Use actual source code and existing verification evidence.

Do not mark a requirement complete merely because a control or method exists.

Do not silently remove previously required functionality from the parity matrix.

### 64.2. Model View Settings

Complete remaining verification for applicable:

- Renderer selection.
- Grid visibility.
- Global axes.
- Projection.
- Background.
- Wireframe and shaded modes.
- Member visibility.
- Member colors.
- Transparency.
- Node markers.
- Node labels.
- Member labels.
- Support symbols.
- Applicable release symbols.
- Applicable rigid offsets.
- End pullback.
- Load visibility.
- Load scale.
- Load category colors.
- Active scenario following.

Verify that supported settings affect the actual active renderer.

Do not leave enabled controls that have no functional effect.

### 64.3. Results View Settings

Complete remaining verification for applicable:

- Scenario selection.
- Axial force N.
- Shear Vy.
- Shear Vz.
- Torsion T.
- Bending My.
- Bending Mz.
- Positive and negative diagram colors.
- Diagram scale.
- Diagram transparency.
- Critical-value labels.
- Numerical precision.
- Reaction components.
- Deformation scale.
- Result legends.

Use authoritative current result records.

Preserve signed values, actual stations, units, local axes, governing scenario information, and point-load discontinuities.

Do not fabricate result data.

### 64.4. Settings transactions

Verify remaining applicable behavior for:

- Preview.
- Apply.
- Cancel.
- Set Default.

Verify both renderers.

Verify renderer switching within applicable settings workflows.

Ensure that Cancel restores the committed settings and does not leave unintended preview changes.

### 64.5. Preserve previously verified selection behavior

Preserve the existing high-DPI node and member picking corrections.

Verify affected selection behavior after the final renderer changes.

Preserve synchronization with:

- Model Explorer.
- Properties.
- Applicable spreadsheets.
- Result inspection.

Do not unnecessarily rewrite the already verified picking implementation.

### 64.6. Image export

Reconcile remaining applicable viewport export requirements.

Verify that OpenGL image export captures the intended current graphical state, scenario, orientation, and display settings.

Preserve protected-destination and stale-result checks.

Use temporary output destinations.

Comprehensive engineering vector drawings remain assigned to Phase 10.

---

## Section 65 — OpenGL default renderer activation

The user explicitly requires OpenGL to become the default renderer for:

- Model workspace.
- Loads workspace.

Matplotlib must remain available.

### 65.1. Conditional activation

Do not activate OpenGL as the default until the required functional parity and stability gates have passed.

Complete the outstanding load scaling, legend, selected-record, reaction moment, overview, camera transfer, and sustained performance requirements first.

Do not declare Phase 8 complete while the approved default-renderer requirement remains unresolved.

### 65.2. Default settings

After successful verification, configure OpenGL as the application default for Model and Loads.

Preserve:

- Explicit user-selected Matplotlib preferences.
- Existing applicable project preferences.
- Valid saved display settings.
- Workspace camera preferences.

Distinguish application defaults from explicit user preferences.

Do not unnecessarily overwrite a deliberate user choice.

### 65.3. Legacy preference migration

Verify that previously saved PyVista preferences resolve safely to a supported renderer.

The user-facing renderer selector must contain only:

- OpenGL.
- Matplotlib.

Preserve the previously implemented safe migration behavior.

Do not reintroduce PyVista as an available renderer option.

### 65.4. Fallback behavior

Preserve automatic Matplotlib fallback when OpenGL cannot initialize or operate reliably.

Verify applicable:

- Missing optional rendering dependencies.
- Unsupported OpenGL context.
- Initialization failure.
- Graphics driver limitations.
- Rendering-surface creation failure.
- Applicable runtime renderer failure.

Fallback must preserve:

- Current project.
- Structural model.
- Current scenario.
- Valid analysis results.
- Applicable display settings.
- Selection where practical.
- Camera state where practical.

Provide a clear renderer status message.

Avoid repeated initialization loops.

Do not silently claim OpenGL is active when Matplotlib is actually rendering.

### 65.5. Actual application launch verification

Use the actual application entry point:

`C:\Projects\Forth_Bridge_Project\bridge_app.py`

Verify:

1. Fresh application preferences select OpenGL for Model.
2. Fresh application preferences select OpenGL for Loads.
3. Actual OpenGL context initialization succeeds.
4. The active renderer is correctly identified.
5. Switching to Matplotlib works.
6. Switching back to OpenGL works.
7. Explicit saved Matplotlib preferences remain respected.
8. Legacy PyVista preferences resolve safely.
9. OpenGL initialization failure activates Matplotlib fallback.
10. Application shutdown releases renderer resources appropriately.

Do not claim that the user's personal launcher and graphics configuration have been verified without sufficient evidence.

---

## Section 66 — Final regression and native Windows verification

### 66.1. Automated regression tests

Preserve the existing 227-test baseline.

Add focused regression tests for the remaining corrected functionality.

Include applicable coverage for:

- Shared graphical load scaling.
- Legend consistency.
- Selected-load highlighting.
- Nonzero support moments.
- Overview behavior.
- Camera transfer.
- Camera preservation.
- Scene caching.
- Cache invalidation.
- Renderer default activation.
- Explicit preference preservation.
- Fallback behavior.

Do not weaken existing tests to obtain passing results.

Run focused tests during implementation.

Run the complete automated test suite after final source changes.

Report:

- Total tests.
- Passed tests.
- Failures.
- Errors.
- Skips.
- Execution duration.
- Newly added tests.

### 66.2. Native Windows verification

Complete the remaining controlled native Windows verification at:

- 100% display scaling.
- 125% display scaling.
- 150% display scaling.
- 200% display scaling.

Record actual measured device-pixel ratios.

Use the actual OpenGL context and rendering surface.

Reuse valid previous native verification where the relevant implementation remains unchanged.

Do not repeat every expensive operation at every scale unnecessarily.

Verify affected high-DPI behavior at all four scaling levels.

Complete representative native checks for:

- Model and Loads scaling consistency.
- Load legends.
- Selected-record highlighting.
- Nonzero support moments.
- Overview functionality.
- Camera transfer.
- Camera preservation.
- Sustained interaction.
- Settings behavior.
- Default renderer selection.
- Matplotlib fallback.
- Application shutdown.

### 66.3. Screenshot evidence

Preserve existing valid evidence in:

`verification/phase8_renderer_captures/`

Store new closeout evidence in:

`verification/phase8_closeout_captures/`

Capture representative evidence showing:

- OpenGL default Model workspace.
- OpenGL default Loads workspace.
- Equivalent Model and Loads load visualization.
- Selected-load highlighting.
- Nonzero support moment visualization.
- Overview functionality.
- Camera state before and after renderer switching.
- Readable global axes.
- Representative shaded steel appearance.
- Representative force-diagram overlay.
- Matplotlib fallback.
- Representative 200% display layout.

Visually inspect the actual captures.

Do not claim visual acceptance merely because screenshots were generated.

### 66.4. Numerical preservation

The previously accepted analytical evidence includes:

- 23,305,785 exact numerical comparisons.
- 35 scenarios.

Verify whether the following remain unchanged:

- Structural solver.
- Result recovery.
- Model data.
- Load configuration.
- Combination definitions.
- Benchmark implementation.
- Analytical configuration.
- Dependency pins.

If these remain unchanged, reuse the previously valid numerical evidence.

Do not repeat millions of numerical comparisons unnecessarily for renderer-only changes.

Perform targeted checks confirming that graphical data corresponds to authoritative numerical records.

If analytical changes are unavoidable because of a confirmed defect, document the reason and perform the necessary affected numerical regression.

Do not alter engineering calculations for visual convenience.

### 66.5. Human-operated verification

Distinguish:

- Automated verification.
- Controlled native Windows verification.
- Human-operated verification.

Maintain a concise human verification checklist for the user's actual launcher, monitor configuration, mouse interaction, graphics hardware, and saved preferences.

Do not fabricate human-operated verification.

Human verification may remain separately pending if all applicable bounded software acceptance gates have passed.

Do not use that distinction to conceal an unresolved functional software defect.

---

## Section 67 — Final acceptance, documentation, and cumulative packaging

### 67.1. Bounded Phase 8 acceptance

Phase 8 may receive bounded software acceptance only when:

- OpenGL initializes reliably in the supported environment.
- Matplotlib remains functional.
- PyVista is removed from the renderer selector.
- Applicable renderer settings have functional parity.
- Wireframe and shaded rendering remain functional.
- Steel-tone appearance remains functional.
- Colors and transparency remain functional.
- Nodes, supports, grid, and axes remain functional.
- Navigation and projection remain functional.
- High-DPI node and member picking remains functional.
- Selection synchronization remains functional.
- Load scaling is consistent across Model and Loads.
- Load legends are correct.
- Selected-load highlighting is correct.
- Nonzero support moments are verified.
- Six internal force diagrams remain functional.
- Reactions and deformation remain functional.
- Overview functionality is verified.
- Camera transfer and preservation are verified.
- Sustained rendering performance is measured.
- Confirmed significant performance defects are addressed.
- OpenGL becomes the default for Model and Loads.
- Matplotlib fallback remains functional.
- Existing Phase 7 interface improvements remain intact.
- Automated regression tests pass.
- Applicable native Windows checks pass.
- Analytical evidence remains preserved or appropriately reverified.
- Protected user-generated files remain intact.
- No unresolved critical or high-priority functional renderer defect remains.

Do not indefinitely delay acceptance for minor cosmetic limitations or unsupported optional features outside the authorized scope.

Do not declare full parity when required functionality remains incomplete.

If a required acceptance gate cannot pass, identify the exact blocker and retain an appropriate partial acceptance status.

### 67.2. Preserve protected user-generated files

Preserve:

- The modified user calculation PDF.
- The distinct protected backup calculation PDF.
- All three user-generated CSV files.
- Existing trial logs.
- All previous verified recovery archives.

Verify their preservation using existing hashes or appropriate updated records.

Do not overwrite, delete, revert, stage, or include protected user-generated outputs in the distribution archive.

Do not perform destructive Git cleanup.

Use disposable verification projects and temporary output destinations.

### 67.3. Update existing project records

Save these supplementary instructions in:

`documentation/phase_instructions/PHASE_8_SECTIONS_58_67.md`

Update:

- `documentation/RENDERER_PARITY_MATRIX.md`
- `documentation/RENDERER_IMPLEMENTATION.md`
- `RENDERER_REQUIREMENTS.md`
- `documentation/SCREENSHOT_DEFECT_REGISTER.md`
- `documentation/UI_FUNCTION_MIGRATION_MAP.md`
- `verification/PHASE_8_FINAL_ACCEPTANCE.md`
- `DEVELOPMENT_PROGRESS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `VERIFICATION.md`
- `CHANGELOG.md`

Record actual implementation status, verification evidence, performance measurements, remaining limitations, and human verification requirements.

Do not create unnecessary duplicate documentation.

### 67.4. Maintain recoverable progress

The Codex session may be interrupted by usage limits.

At meaningful implementation checkpoints, record:

- Last completed requirement.
- Actual files changed.
- Tests completed.
- Current verification evidence.
- Remaining requirements.
- Known errors or blockers.
- Next specific implementation action.
- Latest local checkpoint.

Create appropriate local commits at coherent verified implementation boundaries.

Do not wait until the entire closeout is complete before recording recoverable progress.

If interrupted, resume from the actual repository state.

Do not restart Phase 8 or discard valid unfinished work.

### 67.5. Final local checkpoint

After successful Phase 8 acceptance, create the final local commit on:

`phase-8-opengl-renderer`

Preserve the previous Phase 7 and Phase 8 partial checkpoints.

Do not push or merge without explicit authorization.

### 67.6. Cumulative verified archive

After successful acceptance, create:

`C:\Projects\Forth_Bridge_Phase8_Verified.zip`

Include all cumulative accepted implementation files from Phase 0 through Phase 8.

Include:

- Application source files.
- Renderer source files.
- Structural solver.
- Required model data.
- Nested model-data directories.
- Required SVG assets.
- Dependency specifications.
- Launch scripts.
- Automated tests.
- Project documentation.
- Renderer parity matrix.
- Performance evidence.
- Phase 8 acceptance record.
- Native Windows verification evidence.
- Applicable screenshots.
- Existing report and export functionality.

Exclude:

- Virtual environments.
- Temporary files.
- Caches.
- Disposable verification projects.
- Protected user-generated outputs.
- Unnecessary trial logs.
- Previous ZIP archives.

Verify:

- ZIP integrity.
- Complete file inventory.
- Required application source files.
- Required model-data directories.
- Required SVG assets.
- Payload hashes.
- Archive SHA-256.

Preserve all earlier verified archives.

If acceptance remains incomplete, produce a clearly labeled partial archive instead.

Do not label incomplete functionality as verified.

### 67.7. Required completion report

Report:

1. Final Phase 8 acceptance status.
2. Starting and final Git checkpoints.
3. Remaining defects reproduced.
4. Load scaling corrections.
5. Load legend verification.
6. Selected-record highlighting verification.
7. Nonzero support moment verification.
8. Overview functionality.
9. Camera transfer behavior.
10. Camera preservation behavior.
11. Projected-axis readability.
12. Remaining renderer parity results.
13. Settings verification.
14. Sustained rendering performance measurements.
15. Confirmed performance bottlenecks.
16. Performance corrections implemented.
17. Before-and-after performance comparison.
18. OpenGL default behavior for Model.
19. OpenGL default behavior for Loads.
20. Matplotlib preference preservation.
21. Matplotlib fallback verification.
22. Actual source files changed.
23. New regression tests.
24. Complete automated test results.
25. Native Windows verification results.
26. Screenshot evidence paths.
27. Numerical preservation status.
28. Protected user-generated file preservation.
29. Remaining limitations.
30. Remaining human-operated verification requirements.
31. Final local branch and commit.
32. Final cumulative archive path.
33. ZIP inventory and payload hash verification.
34. Archive SHA-256.
35. Phase 8.5 readiness.

Clearly distinguish implemented functionality from verified functionality.

### 67.8. Scope boundaries and deadline

Maintain the December 2, 2026, Philippine time delivery target.

Prioritize the remaining functional acceptance gates.

Avoid:

- Restarting Phase 8.
- Reimplementing completed renderer functionality.
- Unnecessary architectural changes.
- Repeating accepted Phase 7 corrections.
- Unrelated cosmetic redesign.
- Speculative performance optimization.
- Unnecessary dependency changes.
- Repeated expensive numerical verification of unchanged analytical code.
- Excessive documentation duplication.
- Premature implementation of later-phase deliverables.

Phase 8.5, Phase 9, Phase 10, Phase 11, and Phase 12 remain separately authorized tasks.

Do not start Phase 8.5 or subsequent phases without explicit authorization.

### 67.9. Final implementation instruction

Implement all remaining authorized Phase 8 corrections directly in the actual application files.

Do not provide only recommendations, pseudocode, example implementations, or a development plan.

Do not stop after identifying remaining requirements.

Do not unnecessarily change or alter any existing function unless absolutely necessary.

Preserve every previously verified working function.

Complete the remaining renderer parity requirements.

Correct confirmed functional defects.

Verify actual graphical behavior.

Measure sustained performance.

Make OpenGL the default renderer for Model and Loads after successful verification.

Retain Matplotlib as a fully functional alternative and fallback.

Complete the applicable automated tests, native Windows verification, documentation, local checkpoint, and cumulative packaging.

Maintain recoverable progress throughout the implementation.

Preserve what works.

Fix what is incorrect.

Add what is missing.

Improve what is necessary.

Verify everything affected.

Proceed with the targeted Phase 8 final closeout now.