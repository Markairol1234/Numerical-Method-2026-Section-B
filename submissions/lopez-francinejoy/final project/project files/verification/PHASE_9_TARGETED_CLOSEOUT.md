# Phase 9 targeted closeout

The closeout began on phase-9-member-detail-and-material-takeoff at 369bde2378263f8234693a0c3630019fb7bd5b16. The previous archive matched its accepted SHA-256. The working tree included the protected calculation PDF, three protected CSVs, and earlier untracked trials. The evidence set contains only the targeted closeout outputs.

## Sections 72–97

All six supplied Forth Bridge and seven MABE reference timestamps were found in the local screenshots folder. The MABE copies used the same timestamps without the listed duplicate suffix. The comparative review confirmed raw database labels, excessive visible precision, long revision records, a wide academic table and multiple tabs for the main narrative. Existing member identification, recovery, selection and exports provided the implementation base. Both model-view double-click handlers previously requested Fit All.

- **72–77 · Interaction.** bridge_app.py routes double-click activation through each renderer's existing picking path. The exact member ID is shared with selection and Properties. OpenGL and Matplotlib retain normal clicks and camera input. An empty-space double-click still fits the model. Results overlays in the Model viewport use the same interaction. The separate Results tab's plots have no structural picker.
- **78–83 · Report layout.** detail_dialogs.py opens one reusable modeless window per application project. The title, project, member position, result status and controls stay above a continuous overview. The overview labels engineering properties and retains sources, provisional status, separate catalog and effective J, and the solver's local-axis components. The schematic shows I/J, station direction and a fixed projection of the solver basis.
- **84–91 · Results presentation.** The overview has a responsive one-to-three-column plot grid. Signed min and max callouts show station, jump side where applicable and envelope scenario identity. Full precision and one-sided station rows remain available in secondary tables and CSVs. The overview consolidates extrema by component, and shows applied records and I/J actions separately from section forces. Full revision identifiers remain copyable in Technical details and exportable.
- **92–94 · Assessment and reuse.** All eight academic sections expand individually or together. The report shows available signed analytical demand and its governing station and scenario, plus applicability, missing inputs and reference status. Combined demand directs readers to compatible response records. Sampled total local translations remain distinct from chord-relative deflection. Station-wise Dy/Dz envelopes, serviceability ratios and numerical resistance or utilization are unavailable in this report. Individual PDF and three CSV types remain available. Print through a PDF viewer. HTML and a dedicated Print command are unavailable.
- **95–97 · Project safety.** The overview uses Qt and the existing application theme. The open report rebuilds after analysis changes and protects exports against stale results. Before analysis it shows valid geometry without numerical results. The inclusion helper reads stable member IDs from project-path preferences and prunes absent IDs. Phase 10 can use included_report_members, member_detail, member_envelope, plot_results and takeoff. The quantity implementation, solver, recovery, input data and dependency files match the accepted Phase 9 baseline.

## Sections 98–100

The controlled probe uses real Qt mouse events and isolated settings. Evidence is under phase9_closeout_captures. OpenGL single-click, direct activation, two exact member IDs, modeless window reuse, Fit All on empty space and drag were checked. The Matplotlib replay opened the exact member with an active Results overlay and checked the eight-axis report and clearing after a temperature edit. Focused automated regressions cover Matplotlib activation and fallback, stable IDs, modeless reuse, pre-analysis geometry and unavailable exports, and per-project inclusion and deleted-ID pruning. Existing Phase 9 A/B/A, renderer and Material Take-Off evidence remains applicable.

The member sample PDF has six pages and was checked for scenario, plot, extrema, envelope and limitations content. The regenerated station, extrema and envelope CSVs were compared with the active authoritative records at full precision. The previous take-off export evidence remains applicable.

The live calculation PDF and the distinct backup PDF match their established SHA-256 values. The three live CSVs match their backup entries. Original Phase 9 and Phase 8.5 ZIPs match their published hashes. Solver, results recovery, model data, benchmarks, load configuration and dependency pins have no closeout changes, so the existing 23,305,785 exact comparisons across 35 scenarios remain applicable.

Human-operated review remains pending on the user's normal launcher and display. Phase 10 can consume the prepared interfaces after separate authorization.

Native replay passed at DPR 1, 1.25, 1.5 and 2. The wide report used three columns. The constrained 200 percent report used two. The final high-DPI capture shows all eight plots with bottom-row callouts visible. A focused canvas test covers one, two and three columns.

Final navigation verification found that setting an editable Qt combo's text could leave its selected index on the previous member. Both report construction and reuse now select the stable member's item index. The native replay and regression assert identity and index. Separate boundary checks verified M1 and M2008.

**Bounded software acceptance passed.** Complete offscreen discovery on the final source ran 238 tests in 302.248 seconds with zero failures, errors or skips. The final native replay passed at all four measured scales and verified the picked member's selected item index.

[Phase 9 final targeted correction](PHASE_9_FINAL_CORRECTION.md) records Sections 101–112 and supersedes the former translation-envelope availability statement.
