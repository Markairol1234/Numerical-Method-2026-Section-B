# Phase 8 acceptance record

**Bounded automated software acceptance passed.** Full discovery passed 228 tests in 246.176 seconds with zero failures, errors or skips. See Sections 58–67 below for the final closeout.

## Earlier partial checkpoint

**Prior status: partial.** Phase 8 started from 81c64b29d32cd74f9c5f1051d5e0c8a617944f9e. Audit and implementation checkpoints are 1b77dde and e6aec03. Matplotlib remains the default. OpenGL is selectable in Model View Settings and used in both workspaces. See [parity matrix](../documentation/RENDERER_PARITY_MATRIX.md) and [implementation](../documentation/RENDERER_IMPLEMENTATION.md).

## Controlled Windows evidence

Intel UHD Graphics reported OpenGL 4.6.0 build 32.0.101.6733. Qt scale factors 0.8, 1, 1.2 and 1.6 on the native 125% desktop produced measured device-pixel ratios 1.0, 1.25, 1.5 and 2.0. Each scale exercised 16 deterministic clicks over different node and member positions, viewport widths and projections. Full-bridge picks also exercised the existing Properties and selection route. Native checks included middle-button pan, directional rotation, resize and settings camera retention, Fit, Zoom Box, fullscreen, and fixed load annotations. The 200% probe initially assumed Loads started unexpanded. The rerun accounts for its compact startup state and passes.

Controlled replay exercised all nine original load cases, a representative combination, a disposable manual nodal force and couple and member point and distributed loads. The established annotated PNG export produced a decodable PNG in a temporary directory. The manual fixture was removed before solving the original 9 basic cases and 26 combinations. All six recovered component overlays displayed 40,580 diagram segments per component. Recovered deformation, reaction filters, preview/cancel, stale rejection and fallback passed. The original support model has free rotations. Nonzero support-moment paint verification still requires an appropriate disposable fixture.

The detached A/B/A replay opened three native application processes with independent renderer instances, project identities and initial selections. The two A exports matched, B was distinct, and the original inputs matched. The fallback replay injects a failure notification after successful native rendering. The unit suite also exercises a constructor failure and migration of an obsolete PyVista preference.

At DPR 1.25, three bounded Matplotlib canvas draws measured 45.05 / 81.88 / 94.58 ms (minimum / median / maximum). Three shaded OpenGL framebuffer grabs measured 5.04 / 5.30 / 5.80 ms. These operations differ. Six full diagram scene updates including existing scene construction measured 491.33 / 538.10 / 677.49 ms. UI analysis and initial result refresh took 3.866 s. Continuous interaction, resource usage and long-session behavior still need separate measurements.

Evidence: [native DPI replay](PHASE_8_NATIVE.txt), [200% rerun](PHASE_8_NATIVE_200.txt), [full result replay](PHASE_8_RESULTS_NATIVE.txt), [project isolation](PHASE_8_PROJECT_NATIVE.txt), [shaded model](phase8_renderer_captures/1-Shaded.png), [thermal Loads](phase8_renderer_captures/1-Load-9.png), [torsion](phase8_renderer_captures/1-Diagram-Torsion-Local-X.png), [deformation](phase8_renderer_captures/1-Deformed.png) and [200% member selection](phase8_renderer_captures/1.6-Selected-str.png).

## Preservation and remaining gates

The solver, recovery, report sources, model CSVs, load and combination definitions, benchmark implementation and dependency pins match the Phase 7 checkpoint. The 23,305,785 exact comparisons across 35 scenarios remain applicable. The Phase 7 interface tests were preserved. Both distinct PDFs and the three protected CSVs were excluded from packaging. The original user output files and earlier recovery archives were preserved.

| Gate | Status |
| --- | --- |
| Context, structural rendering and native picking | Controlled Windows verified at the four measured device-pixel ratios. |
| Exact section shapes, release and rigid offset symbols | Fabrication dimensions and applicable release/offset data are absent in the reference database. Shading is schematic, with no fabricated properties. |
| Applied-load display parity | Loads uses common glyph calculations and has native evidence. Model still uses the separate applied-load adapter. Complete selected-record highlighting and shared scaling/legend behavior in both workspaces. |
| Reaction, result and navigation parity | Six diagrams, recovered deflection and reaction filtering passed scoped checks. Remaining nonzero support moment fixture, overview parity, camera transfer between backends and complete categorical legend or option parity remain open. |
| Performance and visual coverage | Bounded timing and representative screenshots collected. Continuous navigation and resource measurements, selected-member isolation and broader visual review remain open. |
| Default renderer and final archive | OpenGL default activation requires completed parity and acceptance. Archive is labeled partial. |
| Human-operated checks | Pending on the user's display and graphics setup. |
| Phase 8.5 readiness | Pending Phase 8 closeout and separate authorization. |

Next action: unify the Model applied-load glyph path with the shared Loads representation and verify signed scale, category color, and selected-record behavior through native controls. Finish the remaining reaction and overview checks before changing the default.

Final automated discovery passed all 227 tests in 137.910 seconds with zero failures, errors or skips. The package manifest is PHASE_8_PARTIAL_CHECKSUMS.txt. The ZIP checksum is recorded beside the archive.

## Sections 58–67 closeout and interruption recovery

Recovery started on phase-8-opengl-renderer at e325be898c7083fdc1d3f7e39e22d2af4b19fde2. Valid uncommitted shared load glyphs, selected-record handling, overview and camera transfer were retained. The prior 227-test run and native evidence remained applicable to unchanged renderer behavior. The recovered run had passed C1–C9 arrow parity and the fixed-support fixture, then failed at the camera pan handoff. The continuation fixed scroll restoration after paint and kept existing inactive workspace camera state. Checkpoint d14e36b records the recovered feature work.

| Requirement | Classification and evidence |
| --- | --- |
| 58 · Shared load scaling | Verified native equality of the Model and Loads arrow geometry for all nine original cases. The signed point-load regression independently checks its exact original station, factor reversal and scale. Prior manual and representative combination evidence remains applicable. |
| 59 · Legends and selected load | Verified fixed shared normalization legend and selected contribution via the existing applied-load table, with scope change clearing. Combination highlights show one source contribution. The aggregate legend still uses its own palette. Editing sheets retain their existing data workflows. |
| 60 · Nonzero support actions | Verified six fixed-DOF reactions at N638 in a disposable copy. Independent expected actions are -13, +17, -19 kN and +23, -29, +31 kN.m. The recovered values matched within 1e-9. Verified component selection, position, sign, unit labels and stale clearing. The original reference geometry and restraints were unchanged. |
| 61 · Overview, navigation and axes | Verified the visible OpenGL overview and orientation-aware camera bounds, fit, zoom and retained Phase 7 layout. Overview is a read-only locator. The inspected default screenshots show separated X, Y and Z labels. A projected label can leave the viewport at high zoom. |
| 62 · Camera transfer and preservation | Verified backend round trip and inactive Loads state at four DPRs. Orientation and fit-relative zoom transfer to the active workspace. Pan is approximate across projections, and Matplotlib scroll and zoom limits apply. Prior detached project isolation evidence remains applicable. |
| 63 · Performance | Verified bounded interaction at matched DPR, viewport, scenario and settings. No scene rebuilds during any timed interaction. Force-diagram scene construction remains a separate cost from camera navigation. The probes measure draw/event processing, with no GPU kernel instrumentation. |
| 64 · Settings, parity and export | Verified existing settings workflows and native context with scoped samples. New live PNG export captured the active OpenGL Loads viewport to a temporary file and decoded successfully. Annotated batch export still uses Matplotlib. Schematic members retain the dimensional limitation. |
| 65 · OpenGL default | Verified actual entry-point launch with fresh, explicit Matplotlib and legacy PyVista preferences. Both fresh OpenGL canvases created valid contexts. In the native replay a controlled runtime fault switched to Matplotlib with a status message. Existing optional dependency and initialization paths continue to use the fallback. |
| 66 · Regression and native checks | See final full suite and the four measured DPRs in the logs below. Solver, result recovery, reporting, benchmarks, model inputs, configurations and pins match the accepted Phase 7 checkpoint. Prior 23,305,785 exact numerical comparisons across 35 scenarios carry forward. |
| 67 · Preservation and packaging | Verified prior partial archive and both separately preserved PDF versions and three CSV hashes. Working outputs and historical untracked trial logs remain outside the archive. The release inventory and payload hashes are in PHASE_8_VERIFIED_CHECKSUMS.txt. |

### Performance and visual evidence

Matched C2 viewport timing used 24 rotate, pan and zoom steps at DPR 1.25 on Intel UHD Graphics with a 969×334 logical viewport. Median / p95 input-to-event-drain times were 13.87 / 25.59 ms for OpenGL wireframe, 13.92 / 16.84 ms for OpenGL shading, 569.41 / 795.28 ms for Matplotlib wireframe and 469.13 / 726.80 ms for Matplotlib shading. This was a bounded scripted comparison with explicit per-step paints. It does not establish display FPS. The separate 36-step OpenGL wireframe, shaded, and force-diagram replays also recorded no scene rebuilds.

Evidence: [matched timing](PHASE_8_CLOSEOUT_PERFORMANCE.txt), [fixed support fixture](PHASE_8_CLOSEOUT_SUPPORT.txt), [default launch](PHASE_8_CLOSEOUT_DEFAULT.txt), [final native replay](PHASE_8_CLOSEOUT_FINAL_NATIVE.txt), [tests](PHASE_8_CLOSEOUT_TESTS.txt), [default Model](phase8_closeout_captures/125-Default-Model.png), [default Loads](phase8_closeout_captures/125-Default-Loads.png), [selected contribution](phase8_closeout_captures/125-Loads-Selected.png), [200% overview and camera](phase8_closeout_captures/200-Camera-OpenGL.png), [Mz reaction](phase8_closeout_captures/125-Support-Mz.png), and [fallback](phase8_closeout_captures/125-Fallback.png).

### Human verification

Open the application from the usual launcher. Confirm OpenGL on an installation with fresh preferences and confirm any saved Matplotlib choice survives restart. With the actual monitors and graphics driver, try Model and Loads, selecting a member and applied load, dragging the pan control, zooming, switching renderers, and exporting one live Loads image. At a compact scale check Overview, reaction labels, tooltips and fixed load legends. These are human-operated checks and remain pending. Phase 8.5 requires separate authorization.
