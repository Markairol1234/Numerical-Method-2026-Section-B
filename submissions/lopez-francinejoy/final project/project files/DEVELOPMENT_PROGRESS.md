# Development progress

2026-11-30 launcher correction: reproduced `run_app.bat` failure at the PyQt6 `QtWidgets` import with the project-local venv under OneDrive. Reinstalled the pinned PyQt6 packages and confirmed `pip check` is clean, but Windows Application Control continued to block the local Qt DLL. Updated `run_app.bat` to probe `QtWidgets` and fall back to `%LOCALAPPDATA%\Forth_Bridge_Project\.venv` while preserving the project as the source/output directory. Clean temporary extraction imported `QtWidgets` successfully. Full interactive launch remains pending because the GUI requires a native Windows session.

Phase 4 partial checkpoint on phase-4-loads-and-combinations. The complete authorized instructions are saved in documentation/phase_instructions/PHASE_4.md.

Starting commit 1041489a56dc9412379048012d8cd8c43dcca5b2. Verified all-refs recovery bundle C:/Projects/Forth_Bridge_Phase4_Preimplementation.bundle with SHA-256 fdd891cb8ee10415d663f7efbf7a4dea9ca67774f138f450a1abd9af8cecfd24.

Completed/editable: C9 temperature and existing project signature/persistence path, physical application table and CSV export, C1-C9 independent resultant audit and isolated execution of all 30 definitions. Baseline checks passed 176 tests and 548 benchmarks before implementation. Post-change evidence is kept under verification.

Resume by checking Git state and this checkpoint, then implement validated project-scoped manual assignments and user-defined combinations with tests. Complete reporting and renderer checks, Windows interaction, and all outstanding acceptance evidence before labeling a package verified or starting another phase.

Post-change verification passed 179 tests. The Phase 3 comparison matched 2,666,982 components exactly, all 35 default scenarios passed equilibrium, and Windows offscreen Qt smoke passed. Interactive checks remain pending.

Continuation: compiled separate project-local manual cases and custom combinations, added execution selection, connected GUI draft/save and report exports. Integration checks underway.

Continuation verification: full default comparison and 548 benchmark checks passed. Controlled native Windows Matplotlib and OpenGL passed. Regular interactive verification and physical/code sign-off remain separate. Final acceptance evidence and packaging are in progress.

Closeout: 185 automated tests and 548 benchmark response checks passed. The C1-C9 and 30-definition audits and native renderer smoke are recorded. Package the clean final commit and verify its contents and digest. Manual interaction and engineering validation remain separately documented. Phase 5 has not begun.

## Phase 4.5

Starting at 3e1d838be8e79f6f5031add30727937f244b885a on phase-4.5-comprehensive-audit. Phase 4 ZIP integrity and its SHA-256 verified. Preimplementation bundle: C:\Projects\Forth_Bridge_Phase4_5_Preimplementation.bundle (SHA-256 FC74818700D5CF08D7C91DF9C13EADE23F5F671C9B251DF18953D2049EA36486). Reproduced stale case and combination load vectors after an in-place load edit. Next: regression test and cache correction, followed by audit checks.

Phase 4.5: fixed stale solver vectors on in-place edits and reproduced/fixed oversized integer validation escaping as OverflowError. Full regression, GUI and report checks in progress.

Partial checkpoint: 187 tests and 548 benchmarks passed. All 35 default scenarios and 30 definitions passed. Resume with per-module behavioral audit and resource, installation and GUI failure-path checks before final acceptance.

Continuation from ec0c814. Reproduced a result export replacing nodes.csv in a temporary folder. Added protection to all three interactive CSV paths and validation of manual load targets when opening a project. Next: verify deployment, exports, and full regression.

Continuation verified 188 tests, 548 benchmarks, all 35 default scenarios, and all 30 combinations. Three confirmed defects corrected cumulatively. Resume with detailed module review, sustained process/memory profiling, installed launcher paths and manual picking/export walkthrough.

Resumed from a5641f7. Reproduced calculation PDF replacing a disposable nodes.csv. Shared export guard now checks requested and resolved input names and existing file links. Added coverage for PDF and envelope CSV paths. Next: run targeted and full regressions and audit picking behavior.

Verified 190 tests, 548 benchmarks, all 35 default and 30 separate combination checks, and 2,666,982 exact Phase 4 values. Windows launcher, four controlled Qt scale factors, four resource cycles and seven PDF pages were checked. Next open items: per-module behavioral matrix, interrupted/multi-output paths, detached/Qt resource lifecycle and continuous GUI workflow. See verification/PHASE_4_5_CLOSEOUT_MATRIX.md.

Bounded closeout from 0488f96: reproduced same-named load results sharing the GUI member force cache. Corrected selection identity and factor-keyed result recovery. Phase 8 OpenGL picking debt recorded. Disposable Qt replay and final regression underway.

Bounded Windows automated closeout completed. Final evidence includes same-name member-cache regression, dense PDF rerender, protected destination and second-write probes, four Qt dialogs and three detached child probes, and disposable workflow replay. 191 tests and 548 benchmarks passed. Await separate authorization for Phase 5.

## Phase 5
Baseline aab988b02cea67c13bf53a08fb63175d2d93dbb0. Verified all-ref backup C:\Projects\Forth_Bridge_Phase5_Preimplementation.bundle SHA-256 53EC8A16CF3A6A455455A4897E48D84296FF65DA98E2E222CC511054213FF39C. Baseline Phase 4.5 archive digest matched. Station recovery and GUI each implement five force components; local element-end recovery already carries six. Next: additive station torsion and critical extrema APIs.

Phase 5 station recovery now returns supported local torque and optional bending critical stations. GUI uses the shared recovery and displays torsion in selected-member and Model diagrams. Signed station envelopes include torque. Next: member displacement, provenance, richer tables/exports, and independent full-model and GUI verification.

Added an independent cantilever interpolation check and a six-component results station CSV. Phase 4.5 comparison matched 2,666,982 legacy values exactly. Remaining: exact one-sided stations and simultaneous signed states; load-corrected deformation, nodal/reaction envelopes, scenario provenance, UI/report integration and comprehensive verification. Phase 5 remains partial.

Continuation from b31d2cb: exact same-coordinate left/right force states and axial/transverse member-load particular solutions integrated into GUI profile recovery. Legacy station API remains the regression reference. Next: governing states, nodal/reaction envelopes and refreshed verification.

Native Qt verified curved deflection in both renderers and selected scenario CSVs (861 nodal and 43,470 station rows). Added a signed envelope reducer retaining compatible governing states. Resume by integrating that reducer into full-model member, nodal and reaction results, with complete provenance, tables, reports and repeated profiling. See verification/PHASE_5_CONTINUATION_MATRIX.md.

Nodal/support signed envelope API independently tested and exercised on 35 full-model scenarios (861/16 entities). Outstanding: full-member model envelope pass, interactive envelope access/exports, provenance, calculation report integration and broader repeated performance verification.

Bounded continuation: streaming member/deflection envelopes and filtered node/support envelopes now feed a Results dialog and protected CSV. Next: full bridge scope checks and numerical regression.

All-executed full-bridge scope ran with 12,048 member/component pairs and 66,561 total extrema rows. Added selected-member station-wise comparison of common physical samples and calculation PDF summary. Verification is running for the combined workflow.

Bounded results integration verified: 200 tests, 548 benchmarks, 35 default and 30 isolated scenarios, 2,666,982 exact comparisons. Native Qt envelope and C4 PDF passed; pages 7-8 reviewed. Resume with cross-output provenance, per-class independent full-model checks and full end-to-end native regression. Latest matrix: verification/PHASE_5_BOUNDED_CLOSEOUT.md.

Targeted gates: measured pre-change synchronous two-case recovery at 1.736 s with zero Qt timer callbacks. Added isolated recovery snapshot, Qt background job, stale-result acceptance guard, cancellable staged station export and selected CSV provenance. Next: run the native worker probe and independent named scope reduction.

Verified six full-model scopes, staged 769,644-row C4 export, Qt timer delivery during recovery, stale discard and native same-name project replay. Next: broader report provenance and large multi-scenario export lifecycle verification. See verification/PHASE_5_TARGETED_CLOSEOUT.md.

Final targeted runs passed 202 tests, 548 benchmarks, six scope oracle comparisons and exact Phase 4.5 comparison. Native two-scenario station export wrote 792,630 rows in 36.524 s. Cancellation cleaned staging. Remaining: one continuous native file-picker workflow including report provenance verification. Partial archive preserves checkpoint.

Native verification from 6f942a5 completed through actual Open Project action and real detached Qt launch. Both report variants, member data, CSV provenance, progress, cache and stale reanalysis passed in A -> B -> A. Three distinct app PIDs confirm the same-process gate cannot be demonstrated with the current process-isolated architecture. Preserve this checkpoint unless the acceptance criterion changes or same-process lifecycle work is authorized.

Phase 5 is complete for bounded automated software verification. The final authorization accepts the verified detached-process Open Project lifecycle. Same-process switching is optional. Human GUI and native chooser checks and physical and regulatory validation remain pending. See verification/PHASE_5_FINAL_ACCEPTANCE.md. Phase 6 requires separate authorization.

Phase 6 started from d4974aeb68f398663933adad37c36735d3c4e93a. Phase 5 ZIP checksum matched. Verified all-ref backup C:\Projects\Forth_Bridge_Phase6_Preimplementation.bundle SHA-256 388CC27A36B467C1CD849F74B3E2DB5AE4B9EB5A6CB5DF5F714021903EDDF010. No instructor-approved resistance reference found in project records.

Phase 6 partial: implemented gated applicability records, compatible demand retrieval, Results dialog, protected CSV and PDF applicability note. Next: project input persistence, assessment scope and full integration verification.

Candidate reference metadata persistence and validation passed. Full-bridge applicability audit returned 16,064 unverified-reference records across 2,008 members and 14 sections. Offscreen Qt and calculation PDF smoke passed. Resume with member-specific settings, category statuses, assessment scopes and comprehensive export/report integration.

Continuation verified member-specific metadata validation and metadata-only persistence, current revision, native CSV and both PDF outputs. Remaining: status/material/section filtering, complete detached assessment switching and final report visual inspection.

206 tests passed. Native LRFD/basic scope and provisional status filters passed. Remaining gates: detached GUI switching, complete assessment status verification and rendered PDF inspection. See PHASE_6_CONTINUATION_CLOSEOUT.md.

Phase 6 final verification started at 5c3dc967. Matched protected continuation ZIP digest. Native detached A/B/A and both report variants are under verification. Phase 7 migration and Phase 8 renderer requirements retained in governance.

Phase 6 complete for bounded automated academic software infrastructure verification. Numerical steel resistance and utilization methods remain blocked by unverified engineering references and inputs. Human GUI verification remains pending. Phase 7 requires separate authorization. See verification/PHASE_6_FINAL_ACCEPTANCE.md.

Phase 7 baseline 9faa3ff063d2d01d89f59b832cddc80be47e3d8d. Phase 6 archive hash matched. Verified all-ref bundle C:\Projects\Forth_Bridge_Phase7_Preimplementation.bundle SHA-256 BBE41C89AF32AFC8D2738814AE73952FD1BB4767CAE37036130B95E74CB4CCF0. Begin command audit and layout foundation.

Phase 7 foundation now routes shared actions through menu, ribbon and Quick Access, preserves five workspaces, and adds dock navigation and proxy-backed model editing. Native probe passed targeted routing and row validation. Remaining commands and extended modeling workflows are tracked in the migration map.

Phase 7 foundation partially verified. Next: complete dynamic project explorer and modeling routes, layout persistence and full spreadsheet coverage; then finish command-by-command and DPI checks. See verification/PHASE_7_IMPLEMENTATION_REPORT.md.

Latest checkpoint: 207 tests passed. Standard native Qt and controlled 150% scaling probes passed behavior checks. Visual review found truncated legacy toolbar labels at 150%; layout usability remains open. Captures are PHASE_7_MODEL_FINAL.png and PHASE_7_MODEL_SCALED.png.

Continuation from 76e02fb: added the remaining Quick Access commands, scrollable Model toolbar, layout persistence/reset, spreadsheet links to existing analysis workspaces, and visible-order clipboard mapping. Next: automated and native integration checks.

Phase 7 continuation is partial. Seven Quick Access commands, workspace layout persistence and reset, spreadsheet clipboard fixes, and Windows Qt checks at four scale factors are recorded in verification/PHASE_7_CONTINUATION_REPORT.md. The report tracks the remaining migration, drawing, spreadsheet, selection, and native workflow requirements.

Targeted Phase 7 work resumed from 6a128c5. Added modeled result sheets with executed scenario identity, live project selection, coordinate-grid node creation, and compact dock sizing. Focused verification and command review are in progress.

Phase 7 targeted checkpoint remains partial. Dedicated computed results, coordinate draft creation, live selection and compact workspace were added. See verification/PHASE_7_FINAL_ACCEPTANCE.md for scoped verification and the remaining legacy behavioral audit and spreadsheet operations.

Final targeted check passed 213 tests and the 35-scenario display recovery comparison. The remaining legacy audit and spreadsheet gaps are recorded in verification/PHASE_7_FINAL_ACCEPTANCE.md. Preserve this partial checkpoint and resume with per-command behavioral checks and dedicated manual load tables.

Phase 7 workspace enhancement resumed from 2b4d5a3. Added original vector icons, grouped shared toolbar actions, existing result settings and scenario controls in the viewport, and three validated manual assignment spreadsheets. Verification is underway. The existing generated PDF and three CSVs were present at the start and are excluded from the checkpoint.

Phase 7 bounded consolidation removes the duplicate banner, shares Run Analysis and Fullscreen actions, and verifies native manual-load save/reopen/reanalysis. See verification/PHASE_7_FINAL_ACCEPTANCE.md for the remaining legacy behavioral and focus verification gates.

Phase 7 corrective checkpoint verifies structural sheet routing and typed numeric sorting and adds resizable Validation and Results. Remaining per-command and spreadsheet-operation checks are tracked in verification/PHASE_7_FINAL_ACCEPTANCE.md.

Received and preserved the full 42-section master corrective reference after checkpoint 821f60d. The task crosswalk and screenshot register retain the current Phase 7 boundaries and assignments through Phase 12. The separate Phase 7 Section 27 instruction remains pending receipt.

Phase 7 Section 27 is preserved in documentation/phase_instructions/PHASE_7_SECTION_27.md. The ribbon is the primary navigation, with shared commands available from Quick Access when collapsed. See verification/PHASE_7_FINAL_ACCEPTANCE.md for evidence and remaining Phase 7 gates.

Phase 7 targeted closeout verified spreadsheet operations and corrected editor shortcut interception. All 221 tests passed. Remaining legacy command variants and broader focus evidence are tracked in verification/PHASE_7_FINAL_ACCEPTANCE.md. Phase 7 remains partial.

Phase 7 passed bounded automated software acceptance after the Section 28 dock and keyboard fixes. All 222 tests passed. See verification/PHASE_7_FINAL_ACCEPTANCE.md for native results, user-output hash discrepancy and human verification checklist. Phase 8 requires separate authorization.

Section 29 resumed at 0021660 with uncommitted File, dock and viewport presentation changes. Four Windows scale probes had passed. Full regression exposed a force-diagram helper dependency on the main window label state. Moved the scenario note into the owning Model draw routine and restarted final tests.

Section 29 resumed from 0021660. File dropdown, compact report action, full-width ribbon, dock migration and fixed viewport text passed targeted checks. All 223 tests passed. Supplementary acceptance remains partial pending constrained viewport usability and broader visual checks. See verification/PHASE_7_FINAL_ACCEPTANCE.md.

Section 29 targeted closeout passed bounded software acceptance after File alignment, dock spacing and compact viewport verification. All 223 tests passed. See verification/PHASE_7_FINAL_ACCEPTANCE.md. Phase 8 requires separate authorization.

Section 30 implemented compact measured ribbon geometry, File corner clearance and matching workspace outlines from 6117ef2. Controlled Windows Qt passed at four requested scales. Review verification/PHASE_7_FINAL_ACCEPTANCE.md for the regression and release evidence. Phase 8 requires separate authorization.

Phase 8 started on phase-8-opengl-renderer from 81c64b2. The complete authorization and baseline parity matrix were committed at 1b77dde. The next checkpoint implements the shared OpenGL Model and Loads slots, compatible renderer settings and fallback, structural shaded/wireframe data, camera controls, logical-pixel picking, and shared Loads glyphs and force/deformation visuals. The native scale-1 replay and two focused automated tests passed. A native replay exposed pyqtgraph's cross-context shader cache failure. Qt share groups now keep the shader IDs valid. The default remains Matplotlib pending the outstanding gates. Next run all four native scales, result and lifecycle checks, and final discovery before release classification.

Phase 8 renderer checkpoint e6aec03 was extended with legible schematic shaded meshes and projected labels, manual-load couple markers, independent reaction component filters, current-scenario refresh and native replay. Controlled replay ran against actual Qt OpenGL at device-pixel ratios 1, 1.25, 1.5 and 2. The default is gated by the remaining parity items in verification/PHASE_8_FINAL_ACCEPTANCE.md. Next concrete work is to share the Model applied-load overlay payload with Loads and complete C1–C9 and manual record isolation and scale/legend parity. Use the final partial package for recovery.

Phase 8 recovery from e325be8. The worktree held new shared graphical load scaling and legends, applied-load inspection highlights, an OpenGL overview and camera-transfer code in bridge_app.py, plus closeout probes and captures. Reused the prior 227-test baseline and native renderer evidence. The closeout replay verified C1–C9 arrow parity and the disposable fixed-support fixture verified six nonzero reactions and stale clearing. Camera transfer preserved angles and zoom but failed pan preservation because the target scroll position was displaced during canvas resize. Resume that native replay, then complete sustained measurements, settings/fallback checks and packaging. No new phase started.

Closeout Sections 58–63 now have native evidence. Model and Loads produced identical arrow payloads for all nine basic cases. Native selection and live PNG export passed. The fixed-support fixture solved the independent six-component reaction reference. Camera transfer now restores scroll after painting and retains the inactive workspace camera, including at DPR 2.0. At DPR 1.25 the three 36-step OpenGL navigation sequences produced zero scene reconstruction. Continue with comparable Matplotlib timing, conditional default activation, final suite and package.

Phase 8 closeout resumed from recovered uncommitted work over e325be8. Checkpoint d14e36b preserves the corrected load, reaction, overview and camera paths. Native fresh-default and explicit-preference launch checks subsequently passed. The acceptance record holds final verification and archive evidence. Phase 8.5 requires separate authorization.

Phase 8.5 started from bfff4b9 on phase-8-5-integration-audit. Phase 8 verified archive hash matched. Existing user outputs and untracked trial logs remain in place. The integration matrix identifies reused and targeted evidence. First check is failure and stale display behavior with a previously solved Model viewport and protected report output paths.

Phase 8.5 corrected two high-priority integration defects. Failed or stale analysis now refreshes result overlays and selected Properties together. Calculation Report protects existing PDF and companion CSV destinations. Native DPR 1.25 verification passed on a disposable edited project, including reopen, signed loads, six diagrams, exports and stale clearing. See verification/PHASE_8_5_FINAL_ACCEPTANCE.md for the full evidence. Phase 9 requires separate authorization.

Phase 9A began from 5ff4715. member_reporting.py reads the active validated model, selected-member recovery, executed scenarios and Phase 5 envelopes. Quantity rows retain unavailable values. Next milestone integrates the interfaces and verifies the exports.

Recovery at be3dca0: no staged changes. Recovered untracked detail_exports.py (CSV and PDF writers, plot builder). Member geometry and reference quantity smoke checks completed; no Phase 9 GUI, tests, native evidence or package existed. Next connect existing report adapters and writers to both dialogs.

Phase 9B–D: member and material dialogs now use the recovered adapters and CSV/PDF writers from Results. Native GUI, regression, output inspection and release verification pending.

Phase 9E: the native replay corrected initial scenario selection and separated C1 generator and combination factors. Verified member navigation, selected-case and envelope CSVs, both renderer group highlights, stale rejection and quantity updates. A/B/A native application reopen restored original revision, total length and displacement. Final discovery and package inspection in progress.

Phase 9 passed bounded software acceptance. Member detail and material take-off share authoritative data with their exports. All 235 tests passed; see verification/PHASE_9_FINAL_ACCEPTANCE.md for native, numerical and packaging evidence. Phase 10 awaits separate authorization.

Phase 9F interaction checkpoint from 369bde2. Both Model renderers now route member double-click through existing picking and reuse a modeless report. Overview and focused verification are next.

Phase 9F-B/C. The report now opens to a scrollable overview with structured geometry, axes, engineering properties, responsive plots, signed extrema, loads, end actions and expandable academic evidence. Detailed station and envelope tabs retain raw numerical precision. The new baseline exposes a project-scoped report inclusion reader. Focused offscreen Matplotlib and preference tests passed. Native and full discovery verification are in progress.

Phase 9F-D. The 125% controlled replay verified direct picking in both renderers, reuse, camera gestures, stale clearing and all four member exports. Visual inspection identified a small axis schematic, now enlarged and labeled with a fixed engineering projection. Final four-scale visual evidence and full discovery are running. Next confirm test counts and seal the cumulative closeout ZIP.

The Windows replay completed at measured DPR 1, 1.25, 1.5 and 2. The final layout correction reserves additional space for bottom-row extrema callouts, with a new canvas-bounds regression. Final native 200 percent recapture and full suite are running. The next action is to publish the verified package after those gates pass.

Revised Phase 9 passed bounded acceptance. The picked-ID and navigation-index correction was verified at all four Windows scales. Final discovery passed 238 tests in 302.248 seconds. The closeout release has its own checksum manifest and package. Phase 10 awaits separate authorization.

Checkpoints 9G-A and 9G-B. Reproduced M1658 C1 wheel freeze in the production entry point at DPR 1.25. Matplotlib report canvases intercepted both types of wheel input. Scoped routing and sampled shared-station Dy/Dz reduction are implemented, with unchanged force CSV and a separate translation CSV. Three focused tests passed. Final Windows replay, PDF margin inspection and full discovery remain before packaging.

Checkpoint 9G-C passed. Final discovery ran 241 tests in 304.113 seconds. Controlled Windows replay at DPR 1.25 and 2 verified scrolling and exports. PDF pages 4–6 passed visual inspection, and pages 1–3 matched the prior renders. Saved the final correction evidence and prepared the cumulative archive. Phase 10 awaits separate authorization.

GEO-001 is open for instructor clarification. Both renderers reproduce the original terminal connectivity asymmetry on the accepted model. See verification/PHASE_9_GEO001_GEOMETRY_AUDIT.md for the evidence and downstream scope.

Phase 10 started at 3f81791 with the GEO-001 audit. The active-project report and vector drawing workflow are implemented. A controlled reference run produced the nine-case report and four SVG sheets. A valid edited single-group fixture exposed an empty Matplotlib collection at startup. The application now skips empty render groups and the edited current/stale reports passed. Final test discovery and 150 percent replay are running. Next verify the final proof pages and package the committed release.

## Phase 10 report and drawing closeout

Final replay generated the 51-page reference report and all four drawing types at 150 percent scaling. Pages 1–47 matched the inspected release renders pixel for pixel, and pages 48–51 passed direct visual inspection after the title and plot spacing adjustment. The edited-project current and stale checks passed. The final acceptance record tracks the regression and distribution evidence.

## Phase 10.5 checkpoint A

Branch phase-10-5-corrective-and-requirements-audit starts at 9a1d4968f23d8f2f6227f51b7088d88fc99fe170. Reviewed 24 pages of the local professor handout, including the illustrative drawings, rubric and submission list. The original screenshot and source confirm the report sheet uses a generic inverted triangle. The publication model lacks a section-plane view and standalone multi-sheet export. Prior outputs and untracked work are preserved. Next implement restraint-aware drawing symbols, precise section intersections, sheet annotations and drawing-set publication.

## Phase 10.5 checkpoints B and C

Added upright pinned and fixed symbols, roller cases with unambiguous restraint axes, and neutral marks with DOF labels for other views or flags. Added station and overall span annotations, a section derived from exact member centerline intersections, a drawing-set PDF, and explicit project/run identity. Corrected stale preview publishing and incomplete single-sheet files after a rendering failure. The five prior publication checks and six new targeted checks passed. The benchmark CLI reproduced 548 comparisons with zero failures. Next complete the controlled entry-point replay, visual review and full suite, then package the cumulative checkpoint.

## Phase 10.5 checkpoint D

The first full suite passed all 252 tests. Native high-DPI visual review exposed a preview-only page aspect failure that did not affect exports. Replaced the stretched preview with a fitted SVG using the same sheet figure, recorded a before capture and reran focused tests. The final full regression and repeated Windows evidence capture are running. The implementation checkpoint is c186b5e with the preview correction staged separately. Next inspect the new native capture and finalize the package from accepted committed files.

## Phase 10.5 checkpoint E

Final source at a7b0843 passed 252 tests in 286.875 seconds. The final native replay and visually inspected vector set passed, including a 52-page report, five sheets, stale preview rejection and rendering at device pixel ratio 1.875. The edited detached project, standalone vector PDF and preserved-output checks passed. The traceability matrix and defect register carry remaining instructor items. The release commit and manifest retain verification samples. Phase 11 awaits separate authorization.

## Phase 10.5 DWG-005 checkpoint

The corrective branch starts this supplement at 9de386ec0a30abeaea80cc2466bc92e6835e53a6. Reproduced the S-01 terminal overlap with all visibility flags and Representative IDs enabled at effective DPR 1.5625. Replaced first-per-group selection and fixed label offsets with spatial selection, measured occupancy, short leaders and selected-member priority. The previous 11 publication tests and four new drawing annotation tests passed. The final one-pass full suite and controlled Windows export replay are running. Next inspect all five captures and export proofs before committing acceptance and packaging.

DWG-005 verification passed on implementation commit 7f3b021. Final discovery passed 256 tests in 252.532 seconds. All five sheet previews and vector exports were checked. The edited-project replay passed and the reference analytical inputs and protected outputs matched their baselines. The final local release contains the label evidence, complete payload manifest and archive. Phase 11 awaits separate authorization.

## Phase 11A — A1 poster

Started phase-11-academic-deliverables-and-documentation from d35f914. Reviewed the handout submission, report, validation, drawing and poster pages. Generated the A1 landscape PDF and 9,933 × 7,015 PNG at 300 dpi. Inspected the complete page and enlarged response detail. The team, institution, course and instructor fields are editable placeholders. Physical print review is pending. Next complete the illustrated manual (11B).

Phase 11B completed. The nine-page illustrated manual and editable JSON rebuild through the existing Matplotlib runtime. All pages were rendered and inspected in a contact sheet using accepted application screenshots. Next 11C installation verification.

Phase 11C completed. Verified both launcher scripts, the six installed package versions, pip check, and reference startup with the existing Windows environment. The reference loaded 861 nodes, 2,008 members, 16 supports and 14 sections. The three GUI benchmark summaries passed during startup. Clean installation remains for Phase 12. Next 11D.

Phase 11D completed. Consolidated validation PDF renders in six pages. Beam and portal fixture values were checked against source and the accepted CSV. Reviewed all six pages. Next 11E.

Phase 11E completed. Saved short, extended and fallback demonstration guidance and technical defense references. Live human rehearsal remains pending. Next 11F.

Phase 11F completed with an editable contribution statement. Actual names and assignments await member confirmation. Next 11G cross-document checks and packaging.

Phase 11G completed the documentation index, traceability, cross-document checks and digital visual review. The output log records the verified artifacts and the 45 relative links checked. Active application, model and dependency paths match d35f914. Retained the 256-test evidence and checked three benchmark summaries at startup. Team confirmation and human/print review remain pending. Phase 12 awaits separate authorization.

12A reviewed the 24-page handout and reconciled its rubric and deliverables in the existing matrix. Phase 12 starts at f0c881f and its archive checksum matches. Next 12B poster proof.

12B revised the Phase 11 poster header, hero, graphics, workflow and actual screenshot. Preserved accepted numerical content and placeholders. Next 12C separate extraction and fresh dependencies.

12C verified the Phase 11 archive and all 881 extracted payload hashes under a path with spaces, then installed the declared packages and optional OpenGL packages into a fresh environment. Native and disposable-project replay running. The one-pass full suite is also running on the byte-identical application.

12D–12J completed on the f0c881f application snapshot. Fresh Windows replay and 256 tests passed, along with three GUI benchmarks, 548 independent responses and 35 equilibrium scenarios. Updated validation and final submission records. Next 12K archive, integrity checks and final extraction smoke.

## Phase 12.5 Group 1 checkpoint

12.5A and 12.5B complete on phase-12-5-final-enhancement-and-academic-closeout, based on 26673c0. Preserved the handout traceability and accepted ZIP, added confirmed academic credits and offline Help/About, and published a credited report beside the accepted historical output. Thirty-one focused tests passed. Windows Qt at 125% and PDF review are recorded in [Group 1 verification](verification/PHASE_12_5_GROUP_1.md). Pause for allowance assessment. Resume at 12.5C when directed.

## Phase 12.5 Group 2 checkpoint

12.5C–F implemented and verified on phase-12-5-final-enhancement-and-academic-closeout. Starting commit e60a90e; staged checkpoints 99b18bd, d7f885a and 92a1b11. Corrected search camera behavior, exposed local axes, added read-only Numerical Method Information, independent benchmark replay with small-fixture walkthroughs, Analysis Summary and Model Diagnostics. The [Group 2 verification record](verification/PHASE_12_5_GROUP_2.md) records tests, native Windows checks, archive preservation and remaining scope. Pause for user review. The next unfinished checkpoint is 12.5G.

## Phase 12.5 Group 3 corrective checkpoint

Group 3 started from abbf02f. Audited the Group 2 dialogs and the handout, replaced raw numerical arrays with labeled views, organized method/summary/diagnostics, and integrated exact report station navigation. Current tests and native evidence are under verification/phase12_5. Next: finish publication workflow, responsive-layout replay and integrated acceptance.

## Phase 12.5 Group 3 closeout

12.5F.1, F.2, G, H, I and I.1 complete. The current report records exact station navigation, historical and live benchmark walkthroughs, protected results publication, focused Windows regression evidence and measured table switching. Next 12.5J after separate authorization. [Verification](verification/PHASE_12_5_GROUP_3.md)

## Phase 12.5 Group 4A corrective checkpoint

Started at 06de810 on the accepted Phase 12.5 branch. J.0–J.8 software and
report corrections have a focused Windows replay, benchmark parity and
publication rollback evidence. This checkpoint retains the verified solver
and reference database. Continue with J poster/manual/validation proof,
the complete K regression log and visual acceptance. Group 4B remains
outside this authorization.

## Phase 12.5 Group 4A

12.5J and K passed bounded Group 4A acceptance. Current A1, calculation, manual, validation and evidence are indexed. 272 cumulative tests and 548 independent checks passed. Preserve the new artifacts and pause before 12.5L. [Verification record](verification/PHASE_12_5_GROUP_4A.md)

## Group 4B closeout

L and M correct native shutdown, spreadsheet contrast and coordinate labels, assessment wording, and academic attribution. The final release receipt records the exact packaged source revision and clean-extraction gates.

[Final acceptance](./verification/PHASE_12_5_FINAL_ACCEPTANCE.md)

## Phase 12.5 Group 4B.1

Started at 614b379. Added reference-poster access and addressed confirmed renderer input handling defects. The entry links the checked source and release evidence. [Supplementary record](verification/PHASE_12_5_GROUP_4B_1.md)

On 2026-11-30, branch `hmm` at `c6316c135b0b68be23a898608856a072c34b81bd` passed partial archive integrity, extracted reference replay and independent benchmark comparison with the existing project environment. The fresh launcher was blocked at Qt import by Windows Application Control. Next, locate the previously verified ZIP and receipt, complete a clean launch on an approved environment, and finish user acceptance before submission. [Acceptance follow-up](verification/2026-11-30_GROUP_4B_1_USER_ACCEPTANCE.md)

The receiving-machine checks confirmed the accepted branch diverges from GitHub `main`. The disposable-project save, reopen, rerun and changed-load report passed. A fresh report and five-sheet vector drawing set were generated, reopened and checked against the current analysis identity. The full regression rerun reported 278 passed, followed by a Windows access violation on process exit. The native application replay exited normally. A checksum-verified copy of the partial ZIP is in the project folder. [Receiving-machine evidence](verification/2026-11-30_GROUP_4B_1_USER_ACCEPTANCE.md)

On local checkpoint `7332701`, two `run_app.bat` retries from the earlier fresh extraction opened the reference and exited normally. The first retry passed all three GUI benchmarks on rerun, and the second passed all three at startup. The extracted benchmark runner passed 548 checks. Windows identified the Qt module in the earlier launch block. The full offscreen test process still reproduced its exit fault after all 278 tests passed. Continue with the remaining human acceptance checks before approving a final package. [Launcher and shutdown evidence](verification/2026-11-30_GROUP_4B_1_USER_ACCEPTANCE.md)

At local checkpoint `02a5e79`, added and verified the drawing export Open after saving checkbox in the workspace and working extraction. Next, reopen the extracted app and use the checkbox during physical acceptance. [Drawing verification](verification/2026-11-30_GROUP_4B_1_USER_ACCEPTANCE.md#drawing-export-auto-open)

Corrected and visually verified the S-01 framing SVG label layout. The corrected copy sits beside the original and retains all plotted member segments and IDs.
Verified the cleaned-up S-01 whole-sheet layout and checked the 16 grid label anchors and 6,024 member segments against the generated SVG.
Rendered and inspected the revised S-01 sheet with consistent headers and end-section clearance. All labels and 6,024 plotted member segments are present.
Native verification from the VS Code source folder passed and exited normally. The five drawing plates, supplemental SVG and A1 poster files passed digital checks. Physical device and print checks remain open.
User confirmed physical navigation acceptance. Next physical deliverable check is the A1 print proof.
Applied STRUX name and icon with the original app palette and verified native startup and poster routing in the VS Code source workspace. Reviewed the branded A1 digital proof. Next check the new poster on paper.
Verified the STRUX header assets align beside the quick-access toolbar and confirmed Windows reports the STRUX taskbar identity.
Verified the STRUX-only window title, transparent header images, and the Windows window icon after the display refinement.

## Reference-library integration · 2026-11-30

- Working branch: `hmm`; the local branch ref points to `a4ee55cffbfb444877b0d7bfb9fb2fbd971033a3`. Git CLI was unavailable, so a full status check could not be run. Existing STRUX edits were preserved.
- Added the three supplied workbooks as read-only, searchable app references with Imperial/Metric views and unit conversion. The active project model and solver remain unchanged.
- The reference-library and Phase 1 database suites passed (12 tests); all six model CSV hashes and the three source ZIP hashes were preserved.
- Unresolved: native visual review; offscreen main-window paint/shutdown `MemoryError` traces were observed during the menu replay.
- Next action: inspect all three tabs in a native on-screen session; do not use catalog entries as model inputs without a separately verified scope.

## STRUX rebrand · 2026-11-30

Working branch `hmm` at local base
`a4ee55cffbfb444877b0d7bfb9fb2fbd971033a3`. Added the STRUX theme and lockups,
version 1 portable projects, and Recent Files. Native Qt startup and shutdown
passed for the bundled reference and a reopened STRUX project. The reference
solver comparison matched across nine cases and 26 combinations, and the 548
independent checks passed. All 284 cumulative tests reported passing before
the offscreen Windows teardown fault. Optional Windows Explorer registration and
macOS/browser icon activation remain unverified. The next concrete platform
check is verifying the Explorer icon and double-click on a machine where
per-user registration is enabled.
[Completion record](verification/STRUX_REBRAND_COMPLETION.md)

### Windows icon follow-up

Built and checked the embedded STRUX icon group in `STRUX.exe`, created
the desktop shortcut and per-user file type, and confirmed native small and
large window icons. The targeted regression passed 11 tests.
[Verification](verification/STRUX_REBRAND_COMPLETION.md#windows-icon-follow-up)

### STRUX workspace and A1 poster

On branch `hmm` at base `a4ee55cffbfb444877b0d7bfb9fb2fbd971033a3`,
added synchronized presentations, a fixed sidebar, a scrollbar-free
ribbon, and the lighter palette. Produced and digitally checked both
final A1 formats. Native Matplotlib and OpenGL presentation switching
and the compact ribbon passed. The cumulative run reported 285 passing
tests. Verified section dimensions are still required for physical
profiles.
[Verification](verification/STRUX_WORKSPACE_AND_A1_COMPLETION.md)

### STRUX bug audit

Audited branch `hmm` at `806e9ad4a2f10573433fe5d54ac60f19cb3cf7cd`.
Corrected confirmed workspace, save, and teardown defects. The six
reference model CSVs and previous publication artifacts matched prior
checksums. The aggregate offscreen process still faulted after all 288
tests passed. Native and focused shutdown replays exited normally.
The next shutdown check is isolating the failing test group in a fresh
process with native stack capture. [Bug audit record](verification/STRUX_BUG_AUDIT_COMPLETION.md)

The A1 poster permission follow-up restored access to the bundled PDF
and PNG and corrected future exports. Both Open paths reached the viewer
handoff under the interactive Windows account and ten focused tests passed.
[Verification](verification/STRUX_BUG_AUDIT_COMPLETION.md#a1-poster-permission-follow-up)

## Master continuation checkpoint

**Stage 1** is the earlier archive and units assignment. On branch `hmm`
at `806e9ad4a2f10573433fe5d54ac60f19cb3cf7cd`, audited and linked the nine
archive files and added a verified Metric/English workspace selector for
the mapped editor, display, and CSV paths. The remaining fixed-SI
publication and diagnostic paths, catalog assignment evidence, and next
action are listed in the [Stage 1 checkpoint](verification/STRUX_STAGE1_ARCHIVES_AND_UNITS.md).

**Stage 2** is in progress. The user's continuation instruction was treated
as acceptance of the Stage 1 reference-only treatment for records lacking
verified solver inputs. Started Sections 5–9 with the Material Take-Off
dashboard, project-to-filter comparison, C1 reconciliation and group filter.
Fifteen focused tests passed. Native Qt verified the dashboard at 760 pixels
in both unit systems without horizontal scrolling. The reconciliation panel
reports comparison availability because the project supplies no acceptance
tolerance. Material Take-Off now paginates sorted rows, offers column
visibility and labels headers with readable names and active units. Filtering,
totals and export scope use the complete filtered data. A native 250-row replay
verified ordering, original row mapping, navigation and retained column
visibility. For Section 10, Steel Assessment now groups its filters and
organizes assignment, reference and demand into labeled panels. A native
reference-project opening check and 15 focused tests passed. Analysis Summary,
Diagnostics and Numerical Method now share structured report panels while
preserving the current text and navigation. Started Sections 16–19 by adding
a selected-section properties pane to the AISC catalog, with both designations,
dimensions, bending and torsion properties, and unavailable fields explicitly
labeled. Changing units retains the selected catalog record. Fourteen focused
tests and native report and catalog checks passed. Section 17 now has
workbook-driven previews for all 2,299 catalog entries in both systems.
The catalog also supports saved favorites, focused filtering, property copy,
and a two-section comparison with paired previews. Geometry checks covered
all records in both units, including hollow centers, and native Qt checks
passed for preview rendering, favorites, copy, and comparison. Profiles are
schematics. Double angles display one component because their assembled
arrangement is outside this preview. Section 22 now includes a custom-section
draft workflow for eight idealized families. It calculates centroidal area
and bending inertias and calculates torsional J for circular sections.
Noncircular sections require a verified J in the project section form.
Native English dialog, geometry and detached-draft checks passed, and
16 editor and catalog tests passed. Angles, double angles and arbitrary
built-up geometry are still open. Next continue the assignment workflow
and structural renderer integration. Under Sections 24–25, Structural Rendered
mode now sweeps supported AISC and custom profiles along the existing solver
axes in Matplotlib and OpenGL. Assignment provenance and section properties
must agree with the original geometry. Historical bridge sections still use
the schematic mesh because they have no verified physical dimensions. Catalog
angles and double angles retain the schematic display until their orientation
or assembly basis can be represented. Native Windows rendered an in-memory
W44X408 assignment in both backends. Numerical checks confirmed section
dimensions, hollow custom outlines, member-end pullback and fallback for
edited properties. Twenty-one renderer, reference library and project editor
tests passed. A detached project retained its W44X408 assignment on reopening,
and take-off matched length × area and volume × unit weight. Architectural
presentation now uses a reference-inspired red steel finish and solid
stone-tone surfaces derived from the existing twelve visual-only plinths.
Both native renderers passed, the layer toggle removed the surfaces, and all
six reference CSV hashes were unchanged. The A1 poster now follows the source
composition with a full-width banner, two upper model panels and three lower
evidence panels. The new bundled PDF and PNG passed dimensional and visual
checks, and the prior versions were preserved. The next Stage 2 work is the
application-wide interface and workflow audit. Stage 3 has not started.

Stage 1 archive integration now includes a validated Project Editor preset
command. All 13 material and 1,660 AISC section presets validated in a
detached draft. Native English form replay retained the exact SI values
and existing member assignments. Classified all 3,515 inventory entries.
The broad single-thread run reported 290 passing tests and exited with
code 1 during shutdown. Reference-only rows remain documented with the
analytical input that prevents offering them as solver-ready presets.

Member detail tables, PDFs and CSVs, calculation package and companion CSVs,
vector drawings, benchmark walkthroughs and compatible assessment demands now
follow the selector. Native reference-model publication and the 38-test
focused regression run passed. The benchmark matrix conversion was checked
numerically. Follow up with broad regression evidence and remaining unit
surface checks. The source poster is a preserved fixed publication.

The Member Report Overview now follows the unit selector for engineering
properties, load text, diagrams, response extrema and assessment demands.
Fourteen focused tests and a numerical plot replay passed. Continue with the
member detail data tables and report exports, then replay both unit modes in
the native Windows UI.

The next Stage 1 checkpoint converts equilibrium diagnostics and governing
result summaries at the display boundary. Nine focused tests passed. Continue
with detailed report and plot annotation coverage, then native GUI and export
verification before advancing to Stage 2.
All six images have been supplied. The Desktop AISC workbook matches the
bundled AISC v16.0 workbook exactly. Stage 1 now also converts applied-load
display and CSV output and the take-off PDF.
## OpenGL corrective checkpoint

Fixed the Loads redraw unit variable that caused accidental Matplotlib
fallback. Native Windows verified both OpenGL views, both unit systems and
controlled fallback. Existing renderer controls and the analytical project
were retained. Stage 2 resumes at custom section assignment and renderer
integration after this correction.


## Stage 2 Windows delivery audit

Rechecked seven embedded launcher icon resources, the current desktop
shortcut and `.strx` registry registration, and the native Python entry
point at DPR 1.5. Twenty-eight focused tests passed. The executable
window probe was inconclusive in the current tool host. Release packaging
and clean extraction remain open. The existing builder uses Git HEAD and
would omit current poster changes from the working tree.

Built a separate Stage 2 verification ZIP from the Git-tracked working
files, including the revised poster, without changing the historical
release builder. A clean extraction under a path with spaces verified
all 1,124 payload hashes and 131 internal references. Native startup
from extracted sources passed at 150% scaling and the independent
benchmarks passed all 548 checks. This is a partial verification archive
using the existing isolated Python runtime. Clean dependency installation
and executable launch from the extracted package remain open.

The three-step follow-up verified a fresh offline install at a shorter
Windows path, the extracted launcher window and clean shutdown, and the
extracted `.strx` save/reopen and stale-equilibrium regression. Deep
in-tree environment installation hit a Qt DLL path-length error. Keep
clean installation, launcher and project checks grouped in one batch.

Next delivery batch completed. The Windows setup script now enters its
machine-local fallback when project-local environment creation fails.
A cmd replay with a simulated bootstrap failure verified install and
launch argument forwarding. The extracted executable opened a verified
loaded `.strx` fixture whose path contains spaces. All 24 focused tests
passed. Next include the setup fix in a refreshed verification archive,
replay setup from that archive, and run integrated discovery.

Five-step delivery batch. Refreshed the verification ZIP from current
tracked workspace files, verified 1,124 payload hashes and 131 internal
links, reproduced the deep-path setup failure and observed successful
native fallback from the extracted batch file, and verified the registered
`.strx` Open verb against an exact detached project. Full regression
discovery ran 291 tests. Of these, 290 passed. Windows denied hardlink
creation in one test before its alias checks, including on a targeted
retry using a workspace temporary directory. The verification archive
remains partial pending this check and broader Stage 2 acceptance.

## Stage 2 acceptance and reference submission

Mapped the full master prompt in `verification/STRUX_STAGE2_COMPLETION.md`.
Replayed the reference model, reconciled C1 take-off, and passed all 35
equilibrium checks and all 548 benchmark checks. Saved a detached STRUX
project, calculation report, load CSVs and drawing set under
`documentation/strux-stage2`. AISC now offers pagination, column
visibility and a Recently viewed filter. Ten focused tests passed.
Stage 2 remains open for the partial requirements in the acceptance record.

The native 150% replay checked all seven ribbon tabs at three practical
widths. The previously blocked export-protection test passed on its
authorized isolated rerun. The refreshed partial package includes the
new project and visual deliverables and passed all 1,136 extraction hashes.

The next five-step batch added Project Sections browsing, single-angle
and back-to-back double-angle calculations, property-only general and
built-up sections, redesign of saved sections, and regression evidence.
The prior partial ZIP predates these changes. Arbitrary built-up geometry
and angle extrusion require richer orientation and assembly data.

The next delivery batch passed the native ribbon, catalog and designer
checks at DPR 1.0, 1.25, 1.5 and 2.0. Added standalone C1 and drawing
visuals. Fixed a clipped selected scenario name in the wide Model
toolbar and verified its tooltip. A fresh full regression is tracked
separately. The authorized full run passed all 293 tests with a clean
exit. The subsequent built-up rectangle workflow passed four focused
tests, with a native capture and the verified-J requirement retained.

The refreshed partial snapshot passed its 1,147 extraction hashes and
native startup. Five solved-model dialogs were exercised in Windows Qt.
The extracted core smoke tests passed with two optional OpenGL cases
skipped before the optional-runtime follow-up. Installed optional runtime
packages from cached wheels in the disposable environment, then passed all
14 extracted smoke tests and the native OpenGL/Matplotlib switch check.
The next open work is the remaining interface-specific QA and architectural
fidelity and section-orientation limitations recorded in the acceptance table.

Custom angle, back-to-back angle and built-up rectangle extrusion now uses
the recorded geometry and section axes. Numerical and native renderer
checks passed. Historical or incomplete catalog profiles retain the
schematic meshes. Next continue architectural and interface acceptance.
The shared geometry payload and visible member counts passed native
OpenGL verification. Refreshed the partial archive and verified 1,147
payload hashes plus 131 links.

Architectural batch added a model-derived, high-resolution perspective
render with illuminated steel and plinths above an illustrative water
environment. Live Architectural Rendered mode now uses the same visual
steel thickness in both backends. The reference model and poster are
unchanged. Scope limits and the reproduction command are recorded in
the Stage 2 acceptance record.

Five native workspace checks passed for Validation, Results, the Model
toolbar, the fixed sidebar, and view settings. Fixed clipped benchmark
names with wrap and height sizing. Eight focused tests passed. This
checkpoint does not replace the full interface acceptance sweep.

Verified five more native workflows: detached project editing, manual
load unit display, solved reaction sheets, member detail and asynchronous
envelope recovery. Envelope status messages now wrap and can be copied.
Drained deferred Qt window deletion in the Phase 7 regression fixture.
The combined 16-test rerun exited cleanly.

The publication audit passed drawing preview, vector export, poster
menu routing, byte-identical poster copies and current-result gating in
report setup. The drawing controls fit at 760 logical pixels after
wrapping to two rows. Sixteen focused publication tests passed.

Stage 2 workspace navigation was checked on branch `hmm`, base
`6417bae`, with local changes. File, Recent Files, Commands, Loads,
combination selection and shortcut coverage are recorded in the Stage 2
acceptance record. Fixed stale scenario status when the Loads filter
changes the active entry. Next, finish the report label and compact
layout checks for steel assessment, analysis summary and diagnostics.


Stage 2 compact report QA passed for five windows on branch `hmm`, base
`6417bae`, with local changes. Fixed row clipping in Steel Assessment and
horizontal overflow in Model Diagnostics. Eleven focused tests passed.
Next check solved report content, including governing responses and
residual navigation at compact widths.

Completed five solved report checks with the reference model. Model
Diagnostics now activates the correct case or combination when locating
a residual joint. The working branch is `hmm` at base `46696ab` with
local changes. Eleven focused tests passed there. Continue Stage 2 with
the solved member-station report path and remaining interface QA.

The published `main` startup recovery is `9f6e9b5`, verified against
GitHub and by imports from the separate main checkout. The working
branch remains `hmm` at `46696ab` with local changes. Five native
member-station checks and nine focused tests passed. Continue with
the remaining Stage 2 interface acceptance checks.

On `hmm` at `46696ab` with local edits, five additional checks verified
member exports and SI value preservation. Corrected the local
translation descriptions and passed the five report tests. The next
interface batch should cover compact solved Member Detail controls and
envelope scope selection.

Material Take-Off was updated on `hmm` at `46696ab` with local edits.
The scrollbar-free layout, column and row navigation, and summary
pages passed native Metric and English checks. Twelve focused tests
passed. Compact Member Detail and envelope scope remain open.

Shared report pagination passed native checks in Member Detail,
including a populated Envelope Governors tab. Standardized tab
capitalization across the related dialogs. Sixteen focused tests passed
on `hmm` at `46696ab` with local edits. The wider workspace and library
grid scrollbar audit remains open.

Four Reference Library grids now page to fit without scrollbars.
A fifth check verified AISC Shapes paging and unit switching.
Ten focused tests passed on `hmm` at `46696ab` with local edits.
Continue Stage 2 with AISC Shapes layout and the workspace grids.

AISC Shapes now uses scrollbar-free catalog and property navigation.
Five native checks and 15 focused tests passed. The next Stage 2 batch
is the workspace grid audit on `hmm`.

On 2026-12-02, separated Validation and Benchmarks and verified the
compact layout with solved English-unit results. Stage 3 integrated
verification now has a [handoff record](verification/STRUX_INTEGRATED_HANDOFF.md).
The pre-layout baseline passed 297 tests and the post-layout focused
run passed 32 tests. The extracted archive passed the reference
solve, both presentations, detached-frame exports and poster checks.
The archive is partial. Continue with the remaining workspace grids
and receiving-machine and physical acceptance checks.

The new master requirements are tracked in
[STRUX_CONTINUATION_REQUIREMENTS.md](verification/STRUX_CONTINUATION_REQUIREMENTS.md).
On `hmm` at base `b0a9d32`, reorganized Results, updated the shared
sidebar and verified current and unsolved states in Windows. Continue
with the long Member Detail Overview and the remaining reference audit.

The Member Detail Overview now pages without visible scrollbars and
shows local axes in an explicit global-component matrix. Native checks,
11 report and workspace tests, and 26 material and assessment tests
passed. Five Hot Rolled presets were verified as existing. Remaining
reference comparison depends on access to the other images and recording.

The shared Properties inspector now organizes existing data by context.
Five native checks passed for a node, member, material, section and load
case. The next open requirements are the remaining popup inventory,
unavailable reference comparison and the final presentation handoff.

The Result Spreadsheet grids now reuse the library pager. Four
spreadsheet layouts and one sorted selection and full export check
passed. Continue with the Result Envelopes preview and other wide
dialogs listed in the continuation record.

The Result Envelopes preview now uses compact actions and row and
column navigation. All 14 columns and the M1 governor route passed in
Windows at 760 × 620. The initial full run found a stale assertion for
the Properties labels. The assertion was updated and the complete
suite was restarted.

The partial continuation package at `0b86b14` passed extraction,
35 equilibrium checks and 548 independent benchmarks. Audited all
50 ribbon command icons and recorded the missing reference assets.
The current branch includes an icon refinement after the package.
Restored compatibility with the plain-text Properties caller and
verified the focused torsion closeout test. The full rerun is in progress.

The newer partial archive at `2937481` passed extraction and a fresh
35-scenario solve. Explicit Phase 7 test window cleanup resolved an
isolated Windows shutdown issue. The isolated command and workspace
suites now return clean exit codes.

The integrated application checkpoint passed all 297 tests and exited
cleanly. The refined Properties, Results Spreadsheets, Envelope Preview,
Member Detail and ribbon controls have native verification. Keep
the reference-dependent comparison and final presentation flagged
pending, along with instructor approval for numerical resistance checks.

Audited five compact editing and settings windows on `hmm`. Manual-load
sheets now reuse scrollbar-free paging. Coordinate and custom section
labels were updated without changing draft or calculation behavior.

Checked the next five compact project and publication surfaces at
760 × 650. The Calculation Report drawing options now use two rows.
The unsolved report and 22 focused editor and publication tests passed.

Completed five publication and Help workflows, including solved
report options and both poster formats. Thirteen focused tests passed.
The [prompt checklist](verification/STRUX_CONTINUATION_REQUIREMENTS.md#prompt-checklist)
tracks verified areas and remaining acceptance requirements.

Governing Responses and Benchmark Verification Checks now page wide
tables. Benchmark Model and Loads uses page controls without visible
scrollbars. Native compact checks and focused suites passed. Continue
the checklist with long technical text and the remaining dialog audit.

Shared navigation now pages technical text, benchmark fixture content
and About without visible scrollbars. Five native checks and 14 focused
tests passed. Broader screen-size coverage and reference-dependent
acceptance remain open.

The December 2 submission candidate was built from `d6f8d27` with
the timed presentation and final poster links. The extracted app,
reference model, 35 equilibrium checks, 548 independent benchmarks,
poster, report and vector drawings passed the recorded checks.
The complete Windows regression passed 297 tests with a clean exit.
Receiving-machine and human academic acceptance remain open.

The separate extraction passed all five disposable-project handoff
checks. The edit saved at 6 kN/m, reran after reopen and produced a
current PDF and C2 CSV. The bundled model revision was unchanged.
Fixed a Windows console encoding error in the verification probe.

Recovered the 4:10 reference recording from Downloads and compared
42 timestamped visual samples. The Hot Rolled tab was identified as a
steel code-check results tab in the reference example. Verified a
compatible C1 M1 demand and documented missing resistance inputs for
all eight categories. Five assessment tests passed.

Reviewed 11 numbered November 25 MABE screenshots, including the
extra reaction settings screenshot found in Downloads. Verified
existing Results View Settings behavior and identified the difference
between the reference unity contours and the accepted STRUX model.
Six focused tests passed. Nineteen numbered screenshots remain open.

Compared the Copilot turnover and repeated master prompt against the
existing completion records from clean checkpoint `81cdbf4`. Continued
with the REF-04 reaction visibility gap. Results View Settings now
supports custom reaction combinations, with existing settings retained.

Restrained fixture verification closed the nonzero custom moment
check. Grouped reaction labels per support after reproducing overlap.
Both renderers passed the mixed Fy and Mz replay and stale clearing.

Applied the tested Academic Steel Assessment layout on `hmm`, linked
official bridge assessment guidance, and restored unsolved applicability
export. Signed demand validation rejects invalid stations and actions.
The approved resistance method remains outstanding.

Verified five additional solved assessment interactions. Category
changes retain the selected station side, and a cache miss recovers
only the selected member. Ten focused tests passed.

Refreshed the submission candidate from `2929d66` to include the
assessment reference, export and station fixes. Verified 1,159 payload
hashes and 133 local links. The extracted app passed 35 equilibrium
checks, 548 independent benchmark checks, and 10 focused assessment
and report tests. The academic scope still requires verified resistance
inputs and an approved method before reporting bridge unity.

Cross-checked the supplied PowerPoint slides 7–23 against current STRUX
and updated the academic traceability table. Applied shared spreadsheet
typography and verified 17 table views and headers, plus 21 focused tests.

## 2026-12-02 · Global STRUX interface pass

Branch hmm, baseline 2848c01. Shared startup style, spreadsheet header typography, caption cleanup and four narrow-window fixes are implemented. The main workspace and 24 dialogs passed offscreen probes at 100% and 125% scale. See verification/STRUX_GLOBAL_UI_COVERAGE.md for evidence and unverified paths. Next action is to exercise the remaining nested dialogs and native Windows interaction before claiming complete coverage.

Follow-up coverage on hmm reached 29 distinct dialogs and the main window at both scale factors. Three custom dialog paths and native Windows interaction remain open.

## 2026-12-02 · Results workspace and reference follow-up

On hmm, implemented the live model pop-out, scrollbar-based results, full spreadsheet ribbon captions, Member Detail control grouping, and local NSCP PDF reference. See verification/STRUX_GLOBAL_UI_COVERAGE.md for observed checks and remaining coverage.

## 2026-12-02 · Ribbon fit and native Results verification

Branch hmm, baseline 632e532. Implemented a shared-width ribbon layout for all eight tabs. All three previously open dialog paths were exercised in the native Windows probe. The solved Results and OpenGL pop-out checks passed, and Windows accepted the local NSCP PDF handoff. See verification/STRUX_GLOBAL_UI_COVERAGE.md for exact evidence.

Regression complete. 296 tests passed in the main run and the remaining hard-link test passed on its independent Windows replay. The next release action is to rebuild and verify the submission package from the clean verified revision.

## 2026-12-02 · Architectural render and A1 poster

Branch hmm, baseline 7426343. Added and checked the standalone Architectural Render command while retaining the existing Model presentation. Regenerated and visually reviewed the A1 PDF and 300 DPI PNG. The next verification is an extracted submission package replay.

Built and verified Forth_Bridge_STRUX_Submission_Candidate_f29d2e3.zip from f29d2e3. The extracted application, 35 equilibrium checks, 548 benchmarks and 15 focused tests passed. The release digest and remaining physical checks are in the global coverage record.

## 2026-12-02 · Poster layout and ribbon icon tiles

On hmm, redesigned the bundled A1 poster and converted all eight ribbon tabs to icon-above-caption tiles. Both formats were visually reviewed and checked for A1 media size or 300 DPI. Native Windows checks covered 760 px and 1024 px at 100% and 125% scaling. Existing exports and the earlier submission package were preserved.

2026-12-02 · On hmm, updated the calculation publication theme. A fresh 27-page Windows export passed PDF and English unit checks. Seven focused report and integration regressions passed.

2026-12-02 · Restored white drawing plates and fixed the ribbon tiles to uniform width and height on hmm. Native Windows layout and report checks plus six focused tests passed.

2026-12-02 · Implemented coordinate-based line and frame shapes on hmm. Verified native Drawing ribbon insertion and model editor selection. Fourteen focused regressions and the separate two-material replay passed.

2026-12-02 · Corrected the Academic Steel Assessment reference labels on hmm. Five assessment tests and a native Windows citation and PDF route check passed.

2026-12-02 · Verified direct model drawing on hmm with Matplotlib and OpenGL. Verified both dialog layouts at 760 × 540 and 125% Windows scaling. The drafts were discarded and no bundled model data was saved.

2026-12-02 · Verified 3D architectural orbit, pan, wheel zoom, and Home in native Windows. Light/Dark switching, glyph updates, and saved preference passed. Eleven focused command and layout tests passed.

2026-12-02 · On hmm, compacted Member Detail and verified its lowest section and export footer at 760 × 540 with 125% Windows scaling. Added draft undo and redo. Six focused tests and the solved Windows walkthrough passed.

2026-12-02 · On hmm, made drafting commands visible directly in Model and grouped them in Drawing. Reorganized Member Detail into dedicated tabs. Native Windows gesture and compact layout checks passed, along with ten focused tests.

Verified refreshed submission candidate 97373bc by hashing and extracting it and replaying model drafting in both Windows renderers. The archive and digest are listed in the global coverage record.

2026-12-02 · Verified architectural camera framing, the visible theme switch, and the consolidated Results and Save controls on hmm. Native UI checks and eleven focused regressions passed.

2026-12-02 · Audited the STRUX workspace on hmm from revision 13412d3. Corrected the Result Tables binding and the workspace regression for Save As. See the Windows regression audit in verification/STRUX_GLOBAL_UI_COVERAGE.md for tested workflows and pending acceptance.

2026-12-02 · Packaged and verified source revision 9006332 on hmm. All 299 tests passed on the Windows rerun, and all eight focused workspace tests passed with the final ribbon implementation. Fresh extraction passed application startup, equilibrium, renderer navigation, poster copy and shutdown checks. Remaining acceptance includes receiving-machine setup, physical A1 proof and the instructor-approved bridge resistance basis.

2026-12-02 · Added 2D and 3D drafting for blank projects on hmm. Verified the New Project route, native pointer drawing, property assignment, and STRUX save and reopen. Removed the optional external-reference review from the active checklist. The separate C:/Projects checkout still contains its older quick-access Save As action.

2026-12-02 · Verified source candidate 1cba7d4 by extracting it and running the blank-project drafting regression and solved Windows replay. A newly drawn cantilever matched the independently computed tip displacement. The archive digest and observed results are in the global UI coverage record.

2026-12-02 · Connected the Material.zip frame-compatible presets to the drawing dialog. Verified that the archive workbook and bundled workbook are identical, and that assignment, rejection, undo, redo and STRUX save/reopen preserve the intended material records.

2026-12-02 · Verified source candidate 342e4d3 from a fresh Windows extraction, including the drafting regression, release publication replay, disposable project edit and digital A1 proof. The local evidence and remaining external acceptance are in the global UI coverage record.

2026-12-02 · Clarified the Academic Steel Assessment message after the user confirmed their instructor supplied the archives and references. Five assessment tests passed.

2026-12-02 · Added an official DPWH project reference for DGCS 2015 Volume 5 to Academic Steel Assessment. The linked document illustrates Philippine road bridge practice. It does not establish resistance for the Forth Bridge railway model. The five assessment tests passed.

2026-12-02 · Rehearsed candidate 4232c47 from a fresh extraction on the available Windows machine. The native run passed 35 equilibrium checks, both renderers, result tables, both A1 viewer handoffs and normal shutdown. The extracted A1 PDF and 300 DPI PNG passed the digital size check. The presentation PC and physical print proof remain pending.

2026-12-02 · Added an editable academic LRFD tension unity example on hmm, using the official AISC 360-16 D2 provisions for yielding and rupture. Six assessment tests and the offscreen example screen passed. Default values reproduced 225 kN yielding, 210 kN rupture, and 0.714286 unity. The bridge model remains unassessed for resistance.

2026-12-02 · Integrated hmm into main with both histories and main startup recovery retained. Resolved the changelog conflict. Native Windows found an oversized assessment dialog, so the unity example now scrolls within its tab when space is limited. The corrected Windows replay passed at 760 × 540, including 32 dialogs, 548 benchmark checks, results spreadsheet routing, and three OpenGL pop-out cycles. The initial full run discovered 432 tests and flagged two inherited viewport fixtures. Both corrected fixtures passed their focused replay. The bundled model data match hmm.
The corrected main code and test fixtures passed all 432 tests in 349.947 seconds. The merge was pushed normally and the remote main revision was confirmed.
2026-12-02 · Corrected the final A1 poster class section to BSCE - 3H on hmm. PDF text comparison found only the section correction, and the PNG pixel comparison found only the final glyph changed. Verified A1 PDF dimensions and 300 DPI PNG. Preserved the previous exports locally before regeneration.

2026-12-02 · Rechecked the BSCE 3H A1 poster against the presentation brief. The rendered sheet contains title and team credits, both model views, annotated elevation and plan, supported workflows, numerical method and loads, C1 deformation and M1 force diagrams, benchmark evidence, findings and limits. The generator validates archived model and figure hashes and independently replays C1 shear. Workflows are presented as text. Physical print proof remains pending.

2026-12-02 · Compared the supplied AISC workbook with the bundled database and verified identical SHA-256. Added an explicit AISC gross-area picker to the academic unity example. The picker clears the effective net area for the selected member. The bridge uses 14 provisional built-up section groups and has no verified catalog assignments. Eleven focused tests and the W14x90 area-import and recalculation replay passed.

2026-12-02 · Located historical Forth Bridge net-area and built-up section evidence and the Network Rail assessment reference. Added links in Academic Steel Assessment. The published 142 in² central girder bottom-member net area remains historical evidence pending connection and station mapping to STRUX. No bridge resistance or model assignment was derived. Six assessment tests passed.

2026-12-02 · Cross-checked the supplied Photo_Refined_12_Iconic_Structural_Models.zip (SHA-256 52C1C95FADBAFFCDBB8275452595298F099797198C1B31CCE990426D478D3003). All 861 coordinates, 2,008 member IDs and incidences, 16 support locations and 144 visual context lines match the bundled Forth Bridge when numeric values are compared. Archive sections and materials are unassigned, restraints are TBD and as-built connections are unavailable. Recorded as conceptual geometry provenance. No model input or resistance changed.

2026-12-02 · Added the verified Photo Refined archive geometry comparison and the historical 142 in² (91,612.72 mm²) net-area evidence to the STRUX assessment panel. Six assessment tests passed. The archive records support locations independently of restraints, and the historical area is not applied as effective area or capacity.

2026-12-02 · Checked the archive generator for the 106.7 m suspended spans and matched their modeled longitudinal intervals X = 414.6–521.3 m and 935.9–1,042.6 m to the bundled lower-chord table. Each interval contains 12 conceptual members, all using provisional LOWER_CHORD. The match locates the historical member family but supplies no per-station plate or rivet geometry, steel verification, or applicable resistance factors. No historical net area was applied as an effective area. Rebuilt the source candidate da34619 and verified 1,180 entries and 1,179 payload hashes. SHA-256 34e522cc4d5444abb86a22ad316d328ef775a772ec167ea25f0d8d4fdaa1819c.

2026-12-02 · Added the cited historical stress-to-ceiling calculation for the Forth Bridge central-girder bottom member. The primary historical stress table gives 6.2 tons/in² and the original minimum specified tensile strength is 30 tons/in². The reported Board of Trade ceiling is one quarter of ultimate strength, giving 6.2/7.5 = 0.827. Independently checked 878/142 rounds to 6.2. This comparison uses historical data and leaves contemporary railway capacity and STRUX member unity unassessed. Six assessment tests passed.

## STRUX targeted corrective audit

The corrective branch starts from Francine's verified 1f8410b checkout. Layout, node visibility, editor preview, and academic status changes are recorded with the native and numerical evidence. Remaining human and workflow checks are identified in the corrective record. [Evidence](verification/STRUX_TARGETED_CORRECTIVE_AUDIT.md)

## STRUX interface refinement

Continued from 0f6982c. The structured loading editor, marker sizing and
colors, unit relocation and compact command widths are implemented in the
Francine checkout. Native and regression evidence is linked from the
[refinement record](verification/STRUX_INTERFACE_REFINEMENT.md).
2026-12-03 · Verified course fork main 454ebfb on Windows using its individual source files and the submitted STRUX model. Nine cases plus 26 combinations passed equilibrium, the bundled and submitted BSCE 3H poster matched byte-for-byte, and the saved model was preserved. Separately added an AISC section option to blank-project drafting on hmm. Native preview and draft undo/redo and save/reopen passed. Six focused tests passed.
