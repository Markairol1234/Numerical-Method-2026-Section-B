# Phase 9 bounded software acceptance

## Recovery and implementation

Original accepted commit 5ff47152ecd57527093edd394b1f80e4aa285303. Recovery found branch phase-9-member-detail-and-material-takeoff at be3dca0, with member_reporting.py and the complete Phase 9 instruction committed. The recovered untracked detail_exports.py contained plot and export writers. The interruption occurred before GUI integration. No earlier Phase 9 test run, native replay or release archive was found. The modified historical PDF, three CSVs and pre-existing trial logs were outside the change set.

Checkpoint 28f913b connected both reports. Checkpoint f44a8c6 includes the final application changes. Production changes are confined to member_reporting.py, detail_dialogs.py, detail_exports.py, structural_workspace.py and the targeted selection integration in bridge_app.py. Initial native testing found a Qt tuple lookup that left the selected scenario empty and a C1 record that supplied a duplicate factor field. Identity lookup now compares stored scenario keys. The generator factor and combination factor have distinct fields. PDF inspection led to balancing long narratives across pages.

| Requirements | Delivered and checked |
|---|---|
| 1–5, 48, 53–54 | Active model and exercised application entry point, baseline preservation and recovery. The adapters call existing solver, recovery, validation and assessment APIs. |
| 6–12, 27 | Results commands, linked selection, Properties, Explorer and spreadsheet context routes. Whole-list previous/next navigation uses explicit IDs. Material, section, length and local axes come from the active model. Orientation is expressed by three numerical direction vectors. Shared selection in both renderers was exercised. Individual context-menu paths were inspected in source. |
| 13–20, 24 | Executed scenarios, connected nodal loads distinguished from direct loads, equivalent thermal end actions, total local Dy/Dz and six signed force plots. Signed extrema, station side and local end actions have separate records. Exact limits and sampled displacements retain their Phase 5 conventions. |
| 21–23 | The member-only envelope uses Phase 5 common physical stations, both sides of jumps, actual scenario identities and compatible six-component states. Native basic-case replay produced 150 station/component records for M1. Independent fixture confirmed that a same-numbered basic case and combination govern different torque extrema. Scope applies to executed records. |
| 25–31 | Existing academic applicability and missing inputs displayed. Native A/B/A process replay and stale-export rejection. Fresh individual vector PDF, station, extrema and envelope CSVs. Full-report member selection persists per project path in local application settings. |
| 32–47 | Current structural members, native grouped and detailed views, material subtotals, visible and complete totals, sorting, filter, copies, group/member selection, grouped and detailed CSVs, quantity PDF. C1 reconciliation and invalidated solver comparison on saved edit. Five focused automated tests cover quantity inputs, revisions via assignments, unavailable fields, protected destinations, force signs and compatible governors. |
| 49–52, 58–60, 62 | Existing database export checks plus exclusive file creation. Fresh disposable output paths. Four measured native scale factors. Rendered and visually inspected six member PDF pages, two quantity pages and both dialogs at the four scales. At high DPI use vertical plot scrolling and horizontal table scrolling. |
| 55–57, 61, 63–66 | Full test discovery, selected-row CSV round-trip checks, reference quantity and independent fixture checks, baseline source comparisons, protected-file hashes, staged implementation checkpoints. |
| 67–71 | Phase 10 has reusable data, vector plot and PDF interfaces. Full-report inclusion and vector engineering drawings remain separately authorized future work. Package checks recorded alongside release archive. |

## Quantities and numerical evidence

The reference report includes 2,008 distinct members, one material and 14 populated material-section groups, with zero unavailable records. Length is 40,008.750911132374 m. Volume is 5,552.553502859069 m³. Mass derived from nominal unit weight is 43,597,621.993254416 kg. Analytical weight is 427,546.6197201484 kN. Default C1 magnitude is 427,546.6197201505 kN. Absolute difference is 2.09548e-9 kN (4.90e-15 relative). These are analytical centerline quantities.

Controlled Windows replay verified navigation, basic/strength/service/thermal scenario changes, six force and two total local translation plots, academic assessment status, compatible station envelopes, group selection in both backends and disposable saved edits. Final 125% export checks read back 21 station rows, 24 signed extrema rows, 150 envelope rows, one filtered material-section group and 43 contributing member rows. A/B/A application launches with overlapping IDs returned total length 40008.750911132374, 40008.850010691254 and 40008.750911132374 m; M1 end Dy was −15.722869354282007, −15.710886903080995 and −15.722869354282007 mm. The original project revision was restored.

Across the four-scale replay, member dialog opening including native paint took 0.96–1.30 s, two navigation steps 0.77–0.86 s and take-off opening 1.59–2.16 s. Basic-case envelope selection took 0.222 s at 125%. Concurrent machine load varied. These are bounded observations. See PHASE_9_NATIVE_RELEASE.txt for the scale replay, PHASE_9_NATIVE.txt for final export and selection checks and PHASE_9_PROJECT_REPLAY.txt for isolation.

No changes to bridge_core.py, bridge_results.py, model_data, solver_benchmarks.py, requirements.txt or load-generation modules relative to Phase 8.5. The retained 23,305,785 exact comparisons across 35 scenarios apply to the unchanged analytical path. The protected live PDF and archived counterpart retained their distinct hashes and all three protected CSV files matched their backup. The Phase 8.5 archive retained its accepted SHA-256.

## Limits and human review

Force envelopes do not supply station-wise local translation envelopes. Individual scenario displacements and sampled extrema are available. Numerical resistance/utilization and fabrication quantities remain unavailable. HTML and native direct printing are optional; the PDF can be printed using a PDF viewer. The quantity PDF contains grouped summaries; member-by-member quantities are available in CSV. Full-report member preferences are local to the workstation and project path. Changes outside the application still require a valid saved model and application reopen for a current solve.

Human-operated review remains pending. On your usual launcher and display, pick a member, open the report, switch scenarios, inspect a jump and both station sides, then export to a fresh folder. Filter a quantity group, highlight it in each renderer, and print a sample PDF if desired.


**Bounded software acceptance passed.** Final discovery on the release source ran 235 tests in 178.271 s, with zero failures, errors or skips. The 230 preceding tests and five Phase 9 tests passed. Phase 10 is ready for separate authorization.

The supplementary Sections 72–100 verification is recorded in [Phase 9 targeted closeout](PHASE_9_TARGETED_CLOSEOUT.md). The original Phase 9 archive remains the accepted baseline.

[Phase 9 final targeted correction](PHASE_9_FINAL_CORRECTION.md) records Sections 101–112 and supersedes the former translation-envelope availability statement.
