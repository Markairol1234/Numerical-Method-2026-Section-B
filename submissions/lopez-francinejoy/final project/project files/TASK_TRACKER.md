# Task tracker

## Phase 0.5 closeout

- [x] Repair editable load controls and the OpenGL viewport incompatibility.
- [x] Keep the original 139 tests and add focused regressions for any uncovered path.
- [x] Record the complete Windows suite result and numerical comparison.
- [x] Build and verify the cumulative ZIP and record its SHA-256.
- [ ] Complete manual GUI verification using RENDERER_REQUIREMENTS.md.
- [ ] Register C:\Projects\Forth_Bridge in Codex. The default OneDrive workspace remains unchanged.

## Phase 1

- [x] Reconstruct and validate supports, sections, materials, and individual member assignments.
- [x] Integrate solver, GUI, renderer metadata, persistence, and reports.
- [x] Pass Windows suite and reproduce the complete default numerical baseline.
- [ ] Complete manual project editing and renderer interaction checks.
- [ ] Obtain separate direction for Phase 2.


- [x] Verify the local Phase 0.5 integration branch in the unified checkout.
- [ ] Verify live GitHub branch tips using an authenticated session.


## Phase 2 partial checkpoint

- [x] Verify formulation, stiffness, transforms, restraints and numerical checks.
- [x] Verify independent benchmarks, bridge regression, controlled GUI and reports.
- [x] Preserve the Phase 2 partial checkpoint for Phase 2.5 closeout.
- [ ] Complete manual GUI verification.


## Phase 2.5 closeout

- [x] Record authorized provisional torsion and centralize effective-property resolution.
- [x] Verify all 167 tests, 548 benchmark checks and full-model numerical parity.
- [x] Verify reports, exports and automated Windows GUI behavior.
- [ ] Complete manual GUI interaction using the renderer and Phase 2.5 checklists.
- [ ] Obtain credible physical torsional properties for any future default change.
- [ ] Obtain separate authorization for Phase 3.


## Phase 3 and deferred load observations

- [x] Implement model table editing, draft validation, recoverable Save/Save As, and isolated project reopening.
- [ ] Manually verify table forms, load restoration, editor selection and both renderer interactions.
- [ ] Phase 4: Audit all C1-C9 inputs, directions, distributions, resultants and moments against the solver.
- [ ] Phase 5: Verify thermal and signed force, reaction and displacement recovery.
- [ ] Phase 7: Improve applied-load inspection, editing and tables.
- [ ] Phase 8: Verify shared renderer load input, legends, scales, arrows, thermal views and isolation.
- [ ] Obtain separate Phase 4 authorization.

Detailed pending checks are in documentation/LOAD_OBSERVATIONS.md. Physical bridge torsion remains provisional.

## Phase 4

Partial checkpoint. See DEVELOPMENT_PROGRESS.md and verification/PHASE_4_IMPLEMENTATION_REPORT.md for completed and pending work.

Phase 4 software implementation and automated verification complete. Manual Windows interaction, instructor review of physical assumptions and regulatory applicability remain open.

Phase 4.5 partial. Two reproduced defects are corrected and regression verified. Full application audit remains open.

Phase 4.5 continuation remains partial. Reserved-path data loss corrected and verified. See the native renderer, deployment and export records.

Phase 4.5 checklist updated in verification/PHASE_4_5_CLOSEOUT_MATRIX.md. Automated closeout remains partial.

Phase 8 must implement OpenGL node and member mouse picking, with logical-to-framebuffer coordinate handling at 100%, 125%, 150% and 200% scaling, selection highlighting, properties/results synchronization and Matplotlib interaction parity. GLBridgeView handles pan, rotation and zoom; the existing mouse-pick callback belongs to the Matplotlib canvas. Phase 4.5 controlled Matplotlib picking passed at all four ratios.

Phase 4.5 bounded Windows automated checks passed. See verification/PHASE_4_5_CLOSEOUT_MATRIX.md for scope. Phase 5 awaits separate authorization.

Phase 5 partial checkpoint. See verification/PHASE_5_IMPLEMENTATION_REPORT.md and DEVELOPMENT_PROGRESS.md.

Phase 5 bounded continuation remains partial. Latest integration evidence and remaining gates are listed in verification/PHASE_5_BOUNDED_CLOSEOUT.md.

Phase 5 targeted acceptance evidence and remaining limitations are indexed in verification/PHASE_5_TARGETED_CLOSEOUT.md. Phase 6 is pending separate authorization after acceptance.

Phase 5 native process-isolated handoff passed. The explicit same-process gate remains open. See verification/PHASE_5_NATIVE_ACCEPTANCE.md.

Phase 5 is complete for bounded automated software verification. The final authorization accepts the verified detached-process Open Project lifecycle. Same-process switching is optional. Human GUI and native chooser checks and physical and regulatory validation remain pending. See verification/PHASE_5_FINAL_ACCEPTANCE.md. Phase 6 requires separate authorization.

Phase 6 partial. See verification/PHASE_6_IMPLEMENTATION_REPORT.md for implemented and pending work.

Phase 6 continuation remains partial. See verification/PHASE_6_CONTINUATION_CLOSEOUT.md.

Phase 6 complete for bounded automated academic software infrastructure verification. Numerical steel resistance and utilization methods remain blocked by unverified engineering references and inputs. Human GUI verification remains pending. Phase 7 requires separate authorization. See verification/PHASE_6_FINAL_ACCEPTANCE.md.

Phase 7 interface and spreadsheet foundation is partial. See verification/PHASE_7_IMPLEMENTATION_REPORT.md.

Phase 7 continuation is partial. Seven Quick Access commands, workspace layout persistence and reset, spreadsheet clipboard fixes, and Windows Qt checks at four scale factors are recorded in verification/PHASE_7_CONTINUATION_REPORT.md. The report tracks the remaining migration, drawing, spreadsheet, selection, and native workflow requirements.

Phase 7 targeted checkpoint remains partial. Dedicated computed results, coordinate draft creation, live selection and compact workspace were added. See verification/PHASE_7_FINAL_ACCEPTANCE.md for scoped verification and the remaining legacy behavioral audit and spreadsheet operations.

Phase 7 remaining gates include the legacy behavioral audit, shortcut contexts beyond the exercised focus paths, and unsupported view controls.

Phase 7 bounded consolidation removes the duplicate banner, shares Run Analysis and Fullscreen actions, and verifies native manual-load save/reopen/reanalysis. See verification/PHASE_7_FINAL_ACCEPTANCE.md for the remaining legacy behavioral and focus verification gates.

Phase 7 corrective checkpoint verifies structural sheet routing and typed numeric sorting and adds resizable Validation and Results. Remaining per-command and spreadsheet-operation checks are tracked in verification/PHASE_7_FINAL_ACCEPTANCE.md.

Maintain documentation/SCREENSHOT_DEFECT_REGISTER.md across phases. Requirements in the existing phase instructions retain their assignments. The 42-section reference and Section 27 are preserved in phase_instructions. Phase 8 and later require separate authorization.

## Master corrective reference crosswalk

The [complete reference](documentation/phase_instructions/MASTER_CORRECTIVE_REQUIREMENTS.md) is preserved verbatim. Comparison checkpoint is `821f60df85c3814b82734446e34f86d82eae8785`. Existing evidence is cited for its recorded scope. This review did not rerun the application.

| Reference sections | Assignment | Verified scope and outstanding work |
| --- | --- | --- |
| 1–3 | All authorized phases | Current branch and checkpoint confirmed. Original model and numerical preservation are evidenced by the Phase 7 acceptance record. Reported symptoms remain in the defect register. |
| 4–6 | Phase 7 interface, Phase 8 renderer command detail | Banner removed and shared actions, eight ribbon tabs, 46 local SVGs, five workspaces and compact layout have existing evidence. Individual legacy behavior, menu consolidation verified under Section 27, diagnostics layout and broader icon/overflow readability remain open. |
| 7–10 | Phase 7 spreadsheets, Phase 9 take-off | Five structural sheets at four DPI settings and four read-only result sheets at standard scale are verified. Manual-load save/reopen and reanalysis are verified. Numeric sorting and copy identity are covered. The complete operation matrix, metadata and combination-factor routes, empty-state clarity and remaining category-specific usability are open. Shared structural editor is implemented; full embedding is optional where regression risk is material. |
| 11–13 | Phase 7 supported selection and inspectors, Phase 8 renderer picking | Explorer search/counts, reset, member selection, structured read-only Properties and Copy Detail have scoped evidence. Synchronized selection across all applicable views, multi-selection, expanded property groups and complete dock/focus checks remain open. |
| 14–17 | Phase 7 layout and editor preview, Phase 8 camera and viewport graphics | Compact four-scale layout and CSV preview caption/aspect are evidenced. Verify remaining scale-dependent clipping, proportional fit, camera preservation and collision-free axes, titles, labels and legends in both viewers. |
| 18–24 | Phase 8 | Both renderer paths exist. Full parity, style and visibility, camera/navigation, high-DPI picking, OpenGL-default policy, fallback and all C1–C9/custom load overlays still require the Phase 8 matrix. |
| 25–28 | Phase 8 display and parity, Phase 9 detailed inspection as applicable | Preserve existing settings Preview/Apply/Cancel/default behavior, signed six-component recovery and available deformation/reactions. Broader controls, annotation modes, density and cross-renderer behavior remain to verify. |
| 29–30 | Phase 7 workspaces, Phase 9 expanded member report | Vertical scrolling/splitters and selected-member end forces verified. Validation filter/sort/copy/rerun observed. Confirm remaining export and readability contexts, full plot visibility and expanded inspection at their assigned phases. |
| 31–32 | Phase 9 implementation, Phase 10 report integration | Existing member station/recovery tools provide inputs. Detailed member report and take-off with inventory/self-weight reconciliation remain future deliverables. |
| 33 | Phase 6 limitation across all phases | Resistance and utilization remain unavailable pending verified references and member, material, section and connection inputs. Preserve the verified appraisal workflow and its disclosures. |
| 34–37 | Each affected phase | Keep current caches, stale guards and applicable regression evidence. Benchmark actual responsiveness and complete outstanding per-phase native and visual checks. Phase 7 remains partial; human GUI and engineering validation are separate. |
| 38–42 | All authorized phases; final delivery in Phases 11–12 | Preserve the development records and the December 2 Manila target. Use phase-local checkpoints and cumulative verification. Phase 10 owns coordinated reports and drawings; Phase 11 owns presentation and supporting documentation; Phase 12 owns final integration, installation verification and cumulative packaging. Continue only under separate authorization. |

Phase 7 Section 27 is preserved in documentation/phase_instructions/PHASE_7_SECTION_27.md. The ribbon is the primary navigation, with shared commands available from Quick Access when collapsed. See verification/PHASE_7_FINAL_ACCEPTANCE.md for evidence and remaining Phase 7 gates.

Phase 7 targeted closeout verified spreadsheet operations and corrected editor shortcut interception. All 221 tests passed. Remaining legacy command variants and broader focus evidence are tracked in verification/PHASE_7_FINAL_ACCEPTANCE.md. Phase 7 remains partial.

Phase 7 passed bounded automated software acceptance after the Section 28 dock and keyboard fixes. All 222 tests passed. See verification/PHASE_7_FINAL_ACCEPTANCE.md for native results, user-output hash discrepancy and human verification checklist. Phase 8 requires separate authorization.

Section 29 resumed from 0021660. File dropdown, compact report action, full-width ribbon, dock migration and fixed viewport text passed targeted checks. All 223 tests passed. Supplementary acceptance remains partial pending constrained viewport usability and broader visual checks. See verification/PHASE_7_FINAL_ACCEPTANCE.md.

Section 29 targeted closeout passed bounded software acceptance after File alignment, dock spacing and compact viewport verification. All 223 tests passed. See verification/PHASE_7_FINAL_ACCEPTANCE.md. Phase 8 requires separate authorization.

Phase 7 Section 30 ribbon compactness and workspace separation passed the four-scale native Qt replay. Remaining human display review and Phase 8 axis and renderer work are tracked separately. See verification/PHASE_7_FINAL_ACCEPTANCE.md.

Phase 8 partial checkpoint: the shared native renderer, picking, basic and manual load graphics, six diagram components, reaction filters and deformation have controlled evidence. The parity matrix and Phase 8 acceptance record track the remaining renderer controls and verification gates.

Phase 8 Sections 58–67 targeted software checks cover shared load scaling, selected applied records, six fixed-support reaction components, overview, camera transfer, sustained interaction and conditional renderer defaults. See verification/PHASE_8_FINAL_ACCEPTANCE.md for exact evidence and limitations.

Phase 8.5 exercised model edit through detached reopen and signed combination results, corrected stale overlays and Properties after failure, and protected report outputs. See verification/PHASE_8_5_INTEGRATION_MATRIX.md and the final acceptance record.

Phase 9 passed bounded software acceptance. Member detail and material take-off share authoritative data with their exports. All 235 tests passed; see verification/PHASE_9_FINAL_ACCEPTANCE.md for native, numerical and packaging evidence. Phase 10 awaits separate authorization.

The revised Phase 9 closeout adds direct member activation in both Model renderers and a scrollable Member Detail Report with structured engineering fields, signed result callouts and expandable assessment. See verification/PHASE_9_TARGETED_CLOSEOUT.md for evidence and the Phase 10 interfaces.

The Phase 9 final correction restores continuous wheel scrolling in the member overview and presents sampled Dy/Dz envelopes over shared recovery stations. Force records and Material Take-Off retain their previous calculations. See verification/PHASE_9_FINAL_CORRECTION.md for controlled evidence and limitations.

GEO-001 is open for instructor clarification. Both renderers reproduce the original terminal connectivity asymmetry on the accepted model. See verification/PHASE_9_GEO001_GEOMETRY_AUDIT.md for the evidence and downstream scope.

## Phase 10 report and drawing closeout

Phase 10 publication checks cover the nine-case reference report, selected member appendices, Material Take-Off, all four vector sheets, and an edited detached project. See verification/PHASE_10_FINAL_ACCEPTANCE.md. Open items are human review, the unavailable instructor template, and GEO-001 clarification.

## Phase 10.5 corrective audit

Phase 10.5 corrected publication support symbols, added drawing annotations and a coordinated vector PDF, and implemented the representative analytical section. Follow verification/PHASE_10_5_REQUIREMENTS_TRACEABILITY.md for unresolved NSCP, physical profiles, engineering and instructor-dependent items. GEO-001 remains open.

## DWG-005 representative member labels

DWG-005 targeted verification covers all five sheets, selected-ID priority, group filtering and vector publication. See verification/PHASE_10_5_LABEL_CORRECTION.md. GEO-001 remains open.

Phase 11A poster delivered and digitally checked. Team details and physical print review are pending. Next 11B.
Phase 11B illustrated user manual delivered and visually checked. Next 11C.
Phase 11C installation guide delivered. Existing Windows environment passed dependency and startup checks. Next 11D.
Phase 11D consolidated validation report delivered and visually checked. Next 11E.
Phase 11E demonstration and defense guides delivered. Next 11F.
Phase 11F contribution template delivered. Team confirmation remains pending. Next 11G.
Phase 11G academic deliverables integrated and verified. Team confirmation and human/physical review remain open. Phase 12 awaits authorization.

12A requirements reconciled. Team confirmation and instructor-dependent review remain open.

12B poster revisions and visual proofs recorded. Physical review and credit confirmation remain open.

12C extracted 882 files and installed fresh Windows dependencies. 12D and 12E controlled replays and tests running.

## Phase 12 final submission

12D–12I clean native replay, edit/reopen, numerical verification, final document review, engineering limitations, submission index and user checklist are recorded in the final acceptance record.

12J acceptance and reproducible evidence complete. 12K package and smoke are the final technical gate. Team confirmation and user/instructor reviews remain pending.

## Phase 12.5

- [x] 12.5A capability and requirements reconciliation.
- [x] 12.5B confirmed academic credits, offline Help and About, and scoped publication verification.
- [x] 12.5C–F interface, numerical transparency, benchmark presentation and diagnostics. See the [Group 2 evidence](verification/PHASE_12_5_GROUP_2.md).
- [x] 12.5F.1/F.2 and 12.5G–I.1 corrective evaluation, numerical presentation, navigation, protected publication and measured refresh improvement.
- [x] 12.5J/K Group 4A corrections, updated academic deliverables and cumulative acceptance.
- [x] 12.5L/M Group 4B corrective implementation, technical verification, and defense materials.
- 12.5N final archive verification is recorded in the external release receipt. Human review remains pending.

See [Group 1 verification](verification/PHASE_12_5_GROUP_1.md) and the [requirements matrix](verification/PHASE_12_5_ENHANCEMENT_MATRIX.md). Team contribution sign-off, human rehearsal, print review and engineering clarifications remain open.

## Phase 12.5 Group 4B.1

Track the supplementary acceptance and physical mouse, touchpad and A1 proof separately. [Supplementary record](verification/PHASE_12_5_GROUP_4B_1.md)
