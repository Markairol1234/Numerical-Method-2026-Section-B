# STRUX Stage 2 acceptance record

2026-12-01. This record maps the master prompt's 53 sections to current
evidence. A verified feature can still have an open requirement in the same
section. The [integrated handoff](STRUX_INTEGRATED_HANDOFF.md) records
the Stage 3 checks and outstanding acceptance items.

The later [continuation requirements](STRUX_CONTINUATION_REQUIREMENTS.md)
track Results, Explorer, Properties and the new master requirements.

| Sections | Status | Evidence and remaining work |
| --- | --- | --- |
| 1–4, workspace and design system | Partially verified | The shared ribbon, multi-panel workspace, fixed inspector, responsive controls, and STRUX theme are implemented. Native checks passed for all seven ribbon pages at 760 logical pixels at four display scales, and at 1,024 and 1,280 logical pixels at 150%. The full surface-by-surface audit remains open. |
| 5–9, Material Take-Off | Verified for the implemented workflow | Project totals, filtered comparisons, reconciliation, full-scope exports, group filters, sorting, pagination and column controls were checked. The C1 comparison reports an unspecified acceptance tolerance because no approved project criterion was supplied. |
| 10–12, similar reports and formatting | Partially verified | Member reports, steel assessment, analysis summary, diagnostics and method panels were reorganized. Comprehensive label and layout coverage remains open. |
| 13–20, AISC catalog | Implemented and verified within scope | The workbook is bundled offline. All 2,299 entries have previews, active-unit properties, search, family filtering, favorites and comparison. Recently viewed, 100-row pagination and adjustable visibility passed native checks. The Project Sections tab browses project, AISC and custom sources with assignment counts, shared units and an editor link. |
| 21–23, assignments and custom sections | Partially verified | Eligible presets and prompted assignments use the validated editor. The designer calculates ten standard and angle profiles plus built-up assemblies made from non-overlapping rectangles. It accepts verified properties for general, equivalent and other built-up sections. Redesign preserves untouched SI data and requires new torsion input for changed noncircular geometry. Unsupported component shapes remain property-only. |
| 24–26, section rendering and quantities | Verified for supported profiles | Both renderers draw supported sections along solver axes, including custom single angles, back-to-back angles and built-up rectangles. A detached assignment passed reopen, volume and weight checks. Sections with insufficient or mismatched data render schematically. Broader renderer performance acceptance is open. |
| 27–30, bridge architecture | Implemented with documented approximations | Both renderers share illustrative steel thickness and stone-tone visual context. The standalone high-resolution perspective render uses the existing project geometry with directional lighting, water, sky and an illustrative distant shoreline. Surveyed physical sections, shoreline and construction details are unavailable. |
| 31–39, poster | Verified | The bundled PDF and 300 DPI PNG use the supplied composition. The generator checks reference inputs and retained source evidence. Windows Qt rendered the PDF and both outputs were inspected. |
| 40–43, engineering verification | Verified for the reference model | Fresh replay passed 9 basic cases, 26 combinations, 35 force/moment equilibrium checks and 548 independent benchmarks. Six normalized CSV input hashes match the poster evidence. The academic model retains its existing provisional assumptions. |
| 44–45, overall QA | Partially verified | The authorized cumulative rerun passed all 293 tests and exited cleanly. Later targeted checks covered the scenario width fix and built-up rectangle workflow. The full manual interface sweep remains open. |
| 46–48, continuity | Recorded | Incremental work, assumptions, tests and remaining work are tracked in DEVELOPMENT_PROGRESS.md, CHANGELOG.md and the detailed verification records. |
| 49, application | Verification package | Refreshed partial ZIP includes the catalog changes and reference deliverables. All 1,136 payload hashes and 131 local links verified. |
| 50, reference project | Delivered | Detached STRUX project, calculation report, supporting load CSVs and vector drawings are in documentation/strux-stage2. |
| 51, visual deliverables | Delivered with documented limits | Standalone visuals cover model presentations, rendered schematic sections, plan and elevation, C1 force and deformation, take-off, benchmark results, the catalog, and custom and built-up designers. A baseline before/after set was not recreated for all interfaces. |
| 52, final A1 files | Delivered | Bundled PDF, PNG and reproducible generator are verified. The old pair is preserved. |
| 53, implementation report | In progress | This is the current acceptance record. Delivery entries remain open where the evidence above is partial. |

## Fresh reference solve

Ran `bridge_core.run_rev3_workflow()`, `member_reporting.quantity_rows()`
and `solver_benchmarks.run_benchmarks()` using the isolated Python runtime
with one OpenBLAS and OMP thread. The largest force residual was
2.6160805771233966e-08 kN and the largest moment residual was
1.7577909841484395e-05 kN·m. The C1 take-off reconciled to
427546.6197201484 kN. C1 N143 global UY was -0.32545305634168037 m and
N860 FY was 44927.99839879717 kN, matching the accepted poster evidence.

Generated the new reference deliverables through the native SolverApp and
existing project, calculation report and drawing exporters. Reopened
the detached `.strx` and verified its stored equilibrium status, 2,008
members and 144 visual-only segments. The report covers all executed
scenarios, including representative result diagrams. Historical project
files and publications were preserved.

Windows Qt reopened the 59-page calculation report and five-page drawing
set and rendered their first pages. The five screenshot PNGs decoded.
Native catalog replay verified global pagination, selection across unit
changes, column visibility, search reset and recent viewing.
`python -B -m unittest test_reference_library test_phase_9_reports -q`
passed all 10 tests after the catalog changes.

The isolated export-protection test passed with authorized Win32 hardlink
access. The earlier cumulative run's test result is retained as recorded.

The partial Stage 2 package is
`.test-tmp/strux-stage2-submission-ecpl_j15/STRUX_Stage2_partial.zip`.
SHA-256 `2afb158d7f15a5bf0b4a0ccdaa9cfbe0b239b025f0f18760dde5d6470726afc9`.
The first extraction used a path too long for the Windows host. A second
extraction at a shorter workspace path verified all 1,136 payload hashes and
131 local links. This acceptance record includes results observed after
the archive was assembled.

### Custom and project section batch

Native Qt verified Project Sections counts, Metric/English
synchronization and entry into the Sections editor. Independently
compared equal-angle principal inertias using an outer square minus
its inner void. Verified a double-angle's area and two separate
outlines, Imperial property-only input conversion, unchanged draft
member assignment, and an exact SI reopen. A geometry change clears
the prior noncircular J. No reference project sections were reassigned.
`python -B -m unittest test_custom_section_designer test_reference_library
test_phase_3_editor test_phase_9_reports test_phase_8_renderer -q`
passed all 28 tests.

### Display and visual delivery batch

Native Windows Qt checked all seven ribbon pages at 760 logical pixels
and both section browser pages at 900 logical pixels, at measured DPRs
1.0, 1.25, 1.5 and 2.0. At each scale, the double-angle designer displayed
a valid preview. A separate native check confirmed that the Model
scenario control gives the selected name enough room on a wide window
and exposes the full name through its tooltip.

The standalone visual set in `documentation/strux-stage2` includes
rendered-model and benchmark captures, annotated plan and elevation SVGs,
C1 deformation and reactions, and C1 M1 force and displacement diagrams.
The bridge extrusion remains schematic where its physical dimensions
are unverified. The standalone force diagram title was spaced away
from the axes after visual inspection.

Added `verification/build_strux_stage2_snapshot.py` to build and verify
this working-tree snapshot separately from the historical release builder.

The full authorized Windows regression command with offscreen Qt and one
OpenBLAS/OMP thread passed all 293 tests in 288.816 s and exited 0.
The Model scenario width fix passed a native text-area check and the
10-test workspace and custom-section suite. The later built-up rectangle
workflow passed four custom-section regressions and a native preview
check. The numerical test uses independent subtraction of the voids
from a solid box. Overlap is rejected, and verified J is still provided
by the user. The existing reference bridge remains unchanged.

From the refreshed extraction, native Python startup passed at DPR 1.5.
The focused smoke command ran 14 tests, with 12 passing and two skipped
because the clean runtime did not yet include optional OpenGL packages.
A native solved-window sweep exercised all tabs in Numerical Method,
Analysis Summary, Model Diagnostics, steel assessment and Structural
Drawings.

Current partial snapshot: `.test-tmp/STRUX_Stage2_current_partial.zip`.
SHA-256 `0e357405f1e902649277351a01fbf0437bbf67cfeca65daa9b27b9796e23f3f6`.
Its 1,147 payload hashes and 131 local links verified after extraction.
Installed PyOpenGL 3.1.10 and pyqtgraph 0.13.7 from cached wheels in the
disposable clean runtime. `pip check` passed. Reran the extracted smoke
suite with all 14 tests passing and no skips. Native Windows verified
valid OpenGL contexts in Loads and Model, English unit switching with
OpenGL active, and switching back to Matplotlib. Core project inputs,
historical exports and the installed development environment were preserved.

### Custom section extrusion

Single angles and built-up rectangles now use centroidal outlines aligned
to the designer's principal axes. Back-to-back angles use centroidal
symmetry axes. Geometric properties are checked against the saved draft
before rendering. A polygon-integral regression independently verified
area, centroid, both bending inertias and zero mixed moment in the chosen
axes. Native Windows rendered three temporary custom assignments in both
Matplotlib and OpenGL. No analytical inputs or reference assignments changed.
The original bridge profiles and AISC angles without matching validated
assembly or orientation data still use schematic meshes.

The Model view reports how many members use dimensional profiles and how
many use schematic meshes when both are present. The native OpenGL
check verified these counts and one geometry build shared by both
renderers per draw. The custom-section, reference-library and renderer
suite passed 15 tests before this final status-line change.

The renderer checkpoint ZIP, `.test-tmp/STRUX_Stage2_renderer_partial.zip`,
verified all 1,147 payload hashes and 131 local links. Its SHA-256 is
`19849ea40b072a7ee30f3239d8ed3f4d8441407b8eddc750d8a6876b976dca47`.
A disk-space failure on the first attempt was cleared by removing the
failed archive and two disposable extraction trees. Prior verified ZIPs
and project deliverables were retained.

### Architectural rendering batch

Added a reproducible 3,600 × 2,000 PNG perspective render in
`documentation/strux-stage2/Forth Bridge Architectural Render.png`.
Run `python -B documentation/strux-stage2/render_architecture.py NEW_OUTPUT.png`
from the reference checkout to regenerate it. The render uses the actual
model incidence, deck framing and the twelve existing context plinths.
The exhibition image adds directional lighting, red steel, stone tones,
sky, water and distant shoreline. Steel thickness, environment, and
construction details are illustrative and visual-only. The supplied
photograph informed the viewpoint and palette.

Architectural Rendered mode now uses a common visual radius rule in
OpenGL and Matplotlib. The caption calls out illustrative thickness.
Structural and Loads radii retain their existing behavior. No analytical
coordinates, properties, loads, or prior poster files were changed.

Visually inspected the final image at preview scale and verified the
full PNG dimensions. Native Windows checked matching visual radii on
2,008 members in both backends, 72 plinth faces, and the context toggle.
All six analytical/context CSV hashes matched before and after the probe.
The command `python -B -m unittest test_phase_8_renderer
test_phase_7_workspace.Phase7WorkspaceTests.test_model_presentations_preserve_camera_and_selection
test_custom_section_designer -q` passed all 11 tests.
The renderer checkpoint ZIP predates this architectural batch.

### Compact workspace interface batch

The long benchmark descriptions reproduced the reported truncation in
the validation view. Validation tables now wrap cell text, size their
rows to fit, and expose the benchmark name in its tooltip. The data
and pass/fail criteria were preserved. Native Windows Qt at DPR 1.5
verified these five checks:

1. At 760 logical pixels, each benchmark row height accommodated its
   complete wrapped label.
2. The current solved Results view displayed reactions with English
   headers after switching units.
3. The Model toolbar exposed the full current scenario in its tooltip
   at 1,280 logical pixels.
4. Model Explorer and Properties remained visible and docked on the right.
5. Model View Settings and Results View Settings opened and closed.

`python -B -m unittest test_phase_12_5_inspection test_phase_12_5_summary
test_phase4_load_audit
test_phase_7_workspace.Phase7WorkspaceTests.test_compact_ribbon_keeps_file_clear_and_groups_aligned -q`
passed all eight tests.

### Editor and result workflow batch

Native Windows Qt verified five more Stage 2 workflows:

1. Opened a disposable STRUX project in the Project Editor and filtered
   to the intended node in English mode.
2. Displayed a detached manual load of 4.4482216152605 kN as 1 kip.
3. Solved the reference project and opened its support reaction sheet.
   All 16 supports were present and the force headings used English units.
4. Recovered M1 in Member Detail with the Scenario Stations tab available.
5. Computed the C1/M1 result envelope asynchronously at 760 logical
   pixels and confirmed current results, populated rows and a wrapping
   status label.

Envelope status text now wraps and is selectable. This keeps messages
readable at compact widths. Model and result calculations were preserved.

The first combined 16-test run reported OK, then exited with Windows
access violation `-1073741819`. Isolated commands reproduced it in the
Phase 7 GUI suite. The fixture now drains pending Qt deferred window
deletions after each test. All 16 assertions passed again and the combined
process exited cleanly with code 0. Application shutdown code was unchanged.

### Publication workflow batch

At 150% Windows scaling, the Drawing Dialog initially enforced a
790-logical-pixel minimum because the flags occupied one row. Arranged
them on two rows so the full control set fits at 760 logical pixels.
Native Qt verified all five fitted previews, a vector plan export with
English units, poster-menu routing to the readable PDF and PNG, exact
SHA-256 matches for both Save Poster As copies, and the calculation
report's unsolved/current results gate. The menu verification captured
desktop launch requests while opening the files directly with Qt and
Pillow for validation. The default external viewers were not invoked.

`python -B -m unittest test_phase_10_publication test_phase_10_5_publication
test_phase_12_5_group4b1 -q` passed all 16 tests and exited cleanly.

### Workspace navigation batch

1. File exposed New, Open, Save and Save As. Recent Files kept an existing
   temporary .strx entry, skipped a missing file and routed the selected path
   to the project loader. The loader call was intercepted for this check.
2. Commands stayed available with the ribbon hidden. Analysis information
   and Publication were accessible, and the ribbon could be restored.
3. Filtering Loads to BRIDGE WIND Z exposed its full name. Clicking it
   enabled arrows. An unmatched search cleared the load details and arrows.
   The filter initially left the workspace tooltip on the previous case.
   The fix refreshes the status and Model scenario selector when filtering
   changes the active case or combination.
4. Selecting an LRFD combination from Model cleared the Loads filter and
   selected the same combination in Loads.
5. Keyboard tests exercised shared Run Analysis and Fullscreen actions and
   checked shortcut suppression in text and numeric fields.

After the fix, `python -B -m unittest test_phase_7_commands
test_phase_7_workspace test_phase_7_targeted -q` passed all 22 tests and
exited with code 0. The engineering inputs were preserved.

### Compact report windows

Native Windows Qt opened Steel Assessment, Analysis Summary, Model
Diagnostics, Numerical Method Information and Independent Benchmarks at
760 × 510 logical pixels and visited all report tabs. Steel Assessment
now wraps its limitation and applicability rows. The longest data row
expanded past two lines. Model Diagnostics now sizes the Finding column
to the available width and wraps rows. The findings table fit during a
760 → 680 → 760 resize. The governing response and benchmark verification
tables still scroll horizontally to expose their wider column sets.
This smoke check used the unsolved project and retained benchmark data.

`python -B -m unittest test_phase_6_assessment test_phase_12_5_summary
test_phase_12_5_inspection test_phase_12_5_benchmarks -q` passed 11 tests.

### Solved technical reports

Windows Qt at 760 × 510 logical pixels passed five checks after a fresh
9-case and 26-combination solve. Basic case 2 and combination 1 showed
the expected signed governing Y displacement in English units and
opened the corresponding Model scenario and node. Numerical Method
Information showed residuals and recorded timings. Model Diagnostics
now opens the report scenario along with the target node. Verified the
force-residual joint for case 3 and the moment-residual joint for
combination 1. The force check previously left Model on case 2.

`main` at `7aed717` could not import STRUX because the merge removed
`bridge_core.py`. The native audit used the restored `hmm` copies of
the missing STRUX modules. The edit then moved to `hmm` at
`46696ab`, where the four focused suites above passed all 11 tests.

### Member-station navigation

On `hmm` at base `46696ab`, a fresh Windows Qt solve verified five
Member Detail targets in English units on M1 for case 4. Axial force,
bending moment and sampled local X translation opened the expected
station and component cell. The shear jumps opened the left and right
cells independently at 8.565 m from end I. Each selected row's
underlying value matched the governor. Local X translation was added
to the station table and its unit-aware export mapping so the existing
summary governor can select its exact component.

`python -B -m unittest test_phase_12_5_group4b
test_phase_12_5_group4b1 test_phase_12_5_summary -q` passed 9 tests.
Separately, GitHub `main` was verified at startup repair `9f6e9b5`.

### Member report export cross-check

On `hmm` at base `46696ab`, reviewed the recent report changes.
Git history does not attribute the individual edits to Copilot.
Corrected the report overview and PDF descriptions to include local X
translation. A fresh reference solve verified the following on M1,
case 4: Metric station CSV, English station CSV, English extrema CSV,
English member PDF reopened in Qt with the Dx label, and no mutation
of recovered SI station or extrema values. CSV values matched the
source or its unit conversion at stored precision. All five
`python -B -m unittest test_phase_9_reports -q` tests passed, including
the added regression assertions for local X and its English export.

The broader Windows run executed 297 tests. It reported three errors:
Windows denied hard-link creation and the native clipboard returned
incomplete payloads in two table tests while the GUI probe was also
active. All three passed on a separate rerun with offscreen Qt,
one OpenBLAS/OMP thread, and Windows hard-link access.

### Material Take-Off layout

On `hmm` at base `46696ab`, Material Take-Off uses capitalized labels,
viewport-sized row pages and column groups with the first identifier
retained across column pages. The totals and C1 reconciliation have
separate summary pages. Native Windows Qt verified at 650 × 650 and
760 × 650 logical pixels that rows and columns fit without visible
scrollbars in Metric and English. At 650 × 650 it also verified sorted
row identity, hidden-column preferences after filtering, empty and
cleared searches, and a detailed CSV containing the filtered member.

`python -B -m unittest test_phase_9_reports test_phase_12_5_group4b
test_phase_12_5_group4b1 -q` passed all 12 tests.

### Function tab typography and Member Detail pagination

On `hmm` at `46696ab`, standardized visible tab titles in Member Detail,
Analysis Summary, Model Diagnostics, Numerical Method Information,
Independent Benchmarks and the Reference Library. Reused Material
Take-Off pagination for Scenario Stations, Scenario Extrema and Envelope
Governors. Native Qt at 760 × 650 logical pixels fit every column across
pages in those three tables with no visible scrollbars. Selecting a
governor after sorting opened the correct row page and visible result
cell for both an endpoint and a right-side point-load station. Material
Take-Off row paging still worked at 650 logical pixels. Long overview
content and independent application grids retain their own scrolling.

`python -B -m unittest test_phase_9_reports test_phase_12_5_group3
test_phase_12_5_summary test_phase_12_5_inspection test_phase_12_5_benchmarks -q`
passed all 16 tests.

### Compact Reference Library grids

On `hmm` at base `46696ab`, native Windows Qt checked five Reference
Library surfaces at 900 × 695 logical pixels. Conversion Factors, Unit
Systems, Materials and Project Sections fit all visible rows and columns
without scrollbars. Every column was reachable by paging. Search empty
and reset states passed in all four grids. Units and Materials notes
wrap at the compact width. AISC Shapes retained its existing paging
and inspector. Its next-page selection and unit switch passed, and
its scrollbar redesign remains open.

`python -B -m unittest test_reference_library test_custom_section_designer -q`
passed all 10 tests.

### AISC Shapes Layout

Windows Qt at 900 × 695 logical pixels verified five catalog workflows:
all columns fit across pages, the selected shape survived a unit switch
on a later row page, column choices persisted during column paging,
Favorites and Recently Viewed returned the expected shape, and the
property inspector's page controls reached additional rows. Both the
catalog table and property inspector had no visible scrollbars.

`python -B -m unittest test_reference_library test_custom_section_designer
test_phase_9_reports -q` passed 15 tests. The workspace grids remain open.

### Validation Workspace Layout

Load-Case Validation and Benchmarks now have separate workspace pages.
At 760 × 650 logical pixels, native Windows Qt verified hidden
scrollbars, all nine basic cases in the table, solved English-unit
residuals, the wind filter, navigation to the selected load case, and
the benchmark table with English reference units. Row controls reach
additional records without changing the underlying table or export scope.
