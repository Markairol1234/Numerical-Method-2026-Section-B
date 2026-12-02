# STRUX global interface coverage

2026-12-02 · hmm · baseline 2848c01

## Shared design

Qt now applies the cream, linen and olive stylesheet at application startup. Ordinary text uses Segoe UI 10 pt, engineering table headings use Segoe UI 10 pt semibold, and existing numeric table roles use Consolas 10 pt. Existing tab, panel, table and report navigation remains in place. Scroll areas that need scrollbars use thin, rounded handles. Inspection and model editor tables use the shared surface styles.

Four layouts were corrected and rechecked at 1024 × 768. The manual-load JSON editor wraps its instructions. Independent Benchmarks gives its load-pattern selector a dedicated row. Result Envelopes uses a narrower action grid. Member Detail Report puts scenario and scope controls on their own row and separates the report inclusion checkbox from export actions. Captions were standardized where this pass found inconsistent casing. Solver inputs, unit conversions, resistance methods and file schemas were preserved.

## Inventory and verification

Source review identified 32 custom dialog surfaces and the main window. This count expands the shared inspection shell into Numerical Method, Analysis Summary and Model Diagnostics, and counts the three manual-load sheets separately. Native system picker and message box call sites, embedded widgets, and every command state do not have exhaustive counts.

| Group | Opened in the application startup probe |
| --- | --- |
| Main window | Loads, Validation, Combinations, Results, Model |
| Identity and help | Welcome, About, Controls |
| View controls | Model View Settings, Results View Settings |
| Model and loads | Coordinate Node, Custom Section Designer, Model Editor, Manual Loads and Combinations, Manual Nodal Loads, Member Point Loads, Member Distributed Loads |
| Results and validation | Independent Benchmarks, Numerical Method, Analysis Summary, Model Diagnostics, Academic Steel Assessment, Result Envelopes, Structural Result Spreadsheets |
| Reports, drawings and reference | Calculation Report, Member Detail Report, Material Take-Off, Structural Drawings, Reference Libraries |

29 distinct dialogs and the main window passed Qt offscreen checks at 1440 × 900 and 1024 × 768, at both 100% and 125% scaling. The probe checks dialog visibility and size, main-tab visibility, and table header point size and weight. Its results do not establish that every sub-tab, content state, control or export was exercised. The nested probe also opened the report scenario selector, model record editor, supplied workbook browser, AISC comparison and the load assignment form from each of its three sheets. This totals 31 dialog openings. The three remaining custom dialog paths are the benchmark matrix, applied loads and envelope recovery progress. Native Windows interaction, OS dialogs, and full keyboard and visual clipping review remain open. Existing resistance and bridge unity limitations still apply.

Reproduce with the isolated interpreter and QT_QPA_PLATFORM=offscreen. Run python -B verification/global_ui_probe.py with QT_SCALE_FACTOR=1.0 and 1.25. Pass --capture to update the after image. The capture pair shows the main workspace at 1440 × 900. The baseline was captured from SolverApp directly, while the after image uses the normal startup path and its palette settings.

Focused regression: 12 inspection, reports and reference library tests passed (8.934 s).

The model editor now shares readable labels and active-unit suffixes between its columns and record form. Field keys used by project data and CSV exports remain stable.

## Results and assessment follow-up

Baseline 543bd1d on hmm. The expanded startup probe passed at 100% and 125% Qt scaling. It checked both spreadsheet ribbon pages at 1024 pixels, verified model pop-out and return while Results was selected, and scrolled through a 100-row Maximum Member Forces fixture. The 100% replay also activated the View ribbon button directly. The Member Detail window and Academic Steel Assessment opened within the tested dimensions. Focused command, inspection, report and reference tests passed 22 checks.

The local NSCP 2015 PDF was readable by Qt PDF (1,032 pages). The rendered cover identifies the seventh edition, Volume I, Buildings, Towers, and Other Vertical Structures. The Downloads default resolved to the supplied file. STRUX opens the local copy using the system PDF viewer and offers a file picker when the path is missing. The source PDF was kept outside Git. Method and resistance verification remain separate. This pass did not verify native Windows PDF handoff, hardware OpenGL reparenting, or visual placement on multiple monitors.

## Ribbon fit and native Results verification

Baseline 632e532 on hmm. All eight command pages share a three-row height and stretch their groups to the available width. On narrow layouts, the entire text of each compact caption remains visible, with full accessible names and tooltips. The eight tab labels use no elision. Applied Loads now wraps its introductory instructions.

- Native Windows Qt startup at 100% and 125% scaling and offscreen probes checked command and tab bounds at widths down to 760 px. At 125%, the native Windows screen constrained the largest requested width to 1154 px.
- The native solved workflow scrolled the full Maximum Member Forces table, selected M1965, checked its Member Detail window and returned the floating model to the workspace. Report envelope recovery completed for the active scenario.
- Applied Loads opened. The portal-lateral Numerical Walkthrough opened after the 548 independent benchmark checks passed. Envelope recovery exercised the modal progress workflow.
- The OpenGL framebuffer was valid before, during and after detach and redock. Windows accepted the NSCP PDF handoff through Qt. The external viewer content and multimonitor placement were outside the visual check.
- Bridge unity ratios still depend on verified resistance inputs and an approved method.

Reproduce with the isolated Python interpreter and OPENBLAS_NUM_THREADS=1. Run python -B verification/global_ui_probe.py --solved with QT_QPA_PLATFORM=windows for the solved checks. Run the same probe with --native-renderer to replay the OpenGL check. Set QT_SCALE_FACTOR=1.25 to repeat the layout scaling check.

The native 100% pass kept full command names at 1440, 1024 and 760 px. Offscreen Qt used compact labels on Spreadsheets at 1024 px and on Spreadsheets, Result Sheets and Results at 760 px. The native 1024 px capture is ribbon_spreadsheets_1024.png.

Regression verification: unittest discover -v ran 297 tests in 280.444 s. 296 passed. The export hard-link test was blocked while creating its temporary fixture (WinError 5), then passed independently with ordinary Windows permissions. pip check found no broken requirements and warned about an invalid ~yqt6-qt6 entry in the existing virtual environment.

## Architectural render and A1 follow-up

The native Windows application opened View > Architectural Render over the Results workspace. The view drew shaded mesh faces and a waterfront background from the active model. Zoom and Pan controls activated, repeated opening reused the existing window, and closing it preserved the active workspace and Model presentation. The frame uses a fixed perspective with inspection pan and zoom. Visual thickness and waterfront details are illustrative.

Both staged A1 outputs were opened and visually reviewed. The one-page PDF measured 841 × 594 mm. The PNG measured 9933 × 7015 pixels at 299.9994 DPI. Generation rechecked the source model, verified plot assets, and replayed the C1 shear evidence. The previous published PDF and PNG are preserved under baseline 7426343 and in the local generation backup.

### Refreshed submission candidate

Built Forth_Bridge_STRUX_Submission_Candidate_f29d2e3.zip from committed revision f29d2e3. SHA-256 FBF32FFC0F86221087FB814B115F68321D1AEA4D17BC2BB0D32742A63E45CD45. Verified 1,166 entries, 1,165 payload hashes, and 133 local links. Launched the extracted source on Windows with the existing isolated Python environment and replayed the architectural button, solved Results, Member Detail, and envelope recovery. All 35 extracted equilibrium checks, 548 independent benchmark checks, and 15 focused regression tests passed. A native pointer-event replay independently confirmed that rectangle zoom changes the framing, drag pan moves it, and Home restores it. Receiving-machine installation and a physical A1 proof remain open.

## Poster redesign and ribbon tiles

Baseline aaa7168 on hmm. Generated both poster formats in staging, checked the one-page PDF at 841 × 594 mm and the PNG at 9933 × 7015 pixels and 299.9994 DPI, and visually reviewed both formats. Previous poster files were backed up before updating the bundled pair. The design highlights the architectural view and a four-metric strip. The engineering inputs and evidence were preserved.

All eight ribbon tabs passed native Windows geometry and icon checks at 760 and 1024 px with 100% and 125% scaling. The tested tiles have an icon above the caption, an accessible name, and a description. The native screenshot is ribbon_icon_tiles_1024.png. The previously built submission ZIP represents the earlier revision.

Both focused offscreen ribbon regressions passed after adding compact View captions.

## Calculation publication branding

Reviewed a 27-page calculation report on Windows, including its cover, tables, response diagrams, material take-off, and drawing appendix. Rendered the full document to a contact sheet and checked the final logo cover at 1000 px. The English publication probe verified report text, drawing units, companion CSV conversions, and unchanged SI inputs. All seven focused report and integration tests passed. The probe can retain a sample by setting STRUX_REPORT_PREVIEW to a fresh PDF path. Existing generated reports were preserved.

## White drawing plate and fixed ribbon correction

The fresh 27-page Windows PDF retained its branded cover and original structural plate layout. The probe tested white plate and Kombu Green cover pixels, searchable drawing dimensions, English units, and companion CSV values. Visually inspected the rendered S-01 elevation plate. The reproduced sample is STRUX_Publication_White_Plates.pdf in the local .test-tmp folder.

All eight ribbon pages fit down to 760 logical pixels at Windows scaling of 100% and 125%. Each command tile was 100 × 64 logical pixels with an icon and a label, and longer captions used up to two lines. The captured layout is ribbon_uniform_tiles_1024.png. Six focused offscreen ribbon and report regression tests passed.

## Draft frame drawing verification

The native Windows Drawing command inserted a line in the editor draft, reused node 1 at (0, -9.5, 50), applied the selected section and selected the resulting member. The draft was discarded. Focused automated verification ran 14 tests and passed. A separate replay selected a second material, created a rectangle, line and triangle using English units, checked SI coordinates and shared joints, rejected a duplicate connection without adding vertices, and reopened the saved STRUX project with the assignments intact. These tools create frame perimeters in the project draft. Canvas-based drawing and surface elements are outside this implementation.

## Academic Steel Assessment citation verification

Confirmed that the PDF lookup and assessment metadata were independent and the table previously used a constant status. The default display now names NSCP 2015, seventh edition, Volume I, and ASEP, with Academic reference only in the detail card and applicability table. Candidate citations are incomplete or pending bridge review. The native Windows dialog showed all eight applicability rows and handed the expected local PDF path to the OS-opening call in a mocked route check. Five assessment tests passed, including distinct member citations and the absence of calculated resistance and utilization. The FHWA standards notice and historical steel-girder example loaded on the official site and remain general guidance. Project metadata and model inputs were not edited.

## Viewport drafting and compact dialogs

The native Windows pointer probe dragged between existing joints using Matplotlib and OpenGL, accepted the material and section dialog, checked the new draft incidences, and verified Esc returned to Model Editor. Matplotlib added M2009 between N1 and N8. OpenGL added M2010 between N1 and N4. Both remained in a disposable unsaved draft. Direct drawing snaps to existing joints. Coordinate entry remains available to introduce new vertices.

At 125% Windows scaling, Academic Steel Assessment and Structural Drawings fit at 760 × 540. The probe scrolled the assessment table until the entire last row was visible and checked that the drawing export buttons stayed inside the window. Visual evidence is in assessment_layout_760.png and drawing_layout_760.png. The underlying white plates and vector export implementation were preserved. Eleven focused regressions passed.

## Interactive architectural render and appearance

On native Windows, the appearance and render probe activated Dark Mode, verified the palette and recolored icon, read the saved setting through a fresh QSettings instance, and switched back to Light Mode. Pointer replay changed the real elevation and azimuth, changed limits with scroll and middle-drag, and restored the initial camera. Reviewed captures architecture_orbit_3d.png and strux_dark_mode.png. Eleven focused offscreen command and ribbon-layout tests passed. Static poster rendering retains its fixed perspective and the engineering canvas has its own visual preferences.

## Member Detail and draft history

Native Windows checks at 125% scaling opened regular and solved Member Detail at 760 × 540, scrolled the bottom section fully into the viewport, and checked all visible footer actions stayed inside the window. The M1425 capture is member_detail_layout_760.png. The solved replay also passed 548 independent benchmarks. Six focused regressions passed, including undo and redo of a two-table frame insertion, restoring the clean state, and discarding redo after a new edit. Undo and redo belong to the open Model Editor draft, retain up to 30 edits, and reset after save or project switch.

## Visible drafting controls and Member Detail sections

Native Windows checks at 125% scaling found Draw Line on Model and Insert Shape in both Model and Drawing. The shape chooser routed Triangle to its draft editor. The Model button performed a real pointer drag in Matplotlib and OpenGL, then accepted a draft member and returned to Model Editor. Plain and solved Member Detail fit at 760 × 540. Overview and Properties were examined separately, and Response and numerical tables were available for solved members. The replay reached the bottom of each long section and passed 548 benchmark checks. Ten focused tests passed. Drawing and member captures are drawing_commands_visible.png and member_detail_tabs_760.png.

### Refreshed drafting and Member Detail candidate

Built Forth_Bridge_STRUX_Submission_Candidate_97373bc.zip from revision 97373bc. SHA-256 C6D90344A96C2AA8D038BCFE094D0A5BBDDACBC8A9C11D634F0EA799A7CA0791. Verified 1,178 entries, 1,177 payload hashes, and 133 local links. The extracted Windows application passed the Model button drag replay with both renderers. A separate native check opened the actual Rectangle material and section form from the visible Insert Shape button.

## Architectural framing, appearance and ribbon cleanup

The native Windows probe activated the visible Light / Dark menu, verified persisted theme selections, and confirmed a single quick-access Save Project action and four sheets under Results > Result Tables. The architectural probe dragged from outside the old square axes, checked that the entire model fit after orbit and at four additional angles, verified wheel zoom and pan, and reset the camera. The fit uses the full render canvas. Manual zoom and pan can still frame a detail. The revised previews are architecture_fitted_controls.png and strux_dark_mode_neutral.png.

The seven-tab ribbon remained within bounds at 760, 1024 and 1440 logical pixels in Windows. The native dialog replay passed, and eleven focused offscreen command and layout tests passed. The earlier submission ZIP represents its earlier revision.

## Windows regression audit · 2026-12-02

At 125% Windows scaling, the current ribbon fit all seven tabs at actual widths of 760, 1024 and 1154 logical pixels. The 1440-pixel request was constrained by the screen. The audit exercised 32 dialogs, model drafting with Matplotlib and OpenGL, the architectural camera and saved theme, and English report, drawing and CSV outputs. The English output probe compared stored SI inputs before and after export.

The workspace regression still expected the redundant Save As top-bar button. It now checks the File menu. The Result Tables replay found that the visible tool did not expose its own menu. The tool now uses the four-entry Qt menu directly, sharing those entries with Commands. The native framebuffer probe allows time for Windows to expose the reparented viewport and checks three consecutive pop-out and redock cycles.

Open acceptance items include receiving-machine setup, live demonstration and physical A1 proof, and bridge unity assessments pending an approved resistance basis and verified properties and connections. The optional screenshot and Teams reference review was removed from active scope at the user's request. The original reference inventory remains available as a historical record.

The solved Windows replay (`verification/global_ui_probe.py --solved --native-renderer`) opened each spreadsheet from the ribbon, passed 548 independent benchmark checks, recovered the report envelopes, and completed all three OpenGL pop-out cycles. An earlier immediate framebuffer assertion failed once. Later Windows replays completed with the framebuffer available.

The first `python -B -m unittest discover -q` run completed 299 tests with one outdated toolbar expectation and one Windows temporary-hard-link permission error. With the expectation corrected and normal Windows file permissions, the full rerun passed all 299 tests in 286.361 seconds. The final ribbon implementation then passed all eight focused workspace tests.

The extracted `verification/phase12_edit_probe.py` passed the save, reopen and reanalysis workflow in separate Windows processes. A disposable deck dead load changed to 6 kN/m, results became stale before reanalysis, and the reopened copy reproduced C2 global FY of −53,406 kN in the analysis and companion CSV. The regenerated report carried the current analysis revision. The bundled reference inputs matched their original revision.

## Blank project drafting · 2026-12-02

At 125% Windows scaling, the native replay opened New Project, verified empty node and member tables, dragged a line on the XY grid, confirmed a material and section in the drawing dialog, switched to 3D, and saved and reopened a STRUX project. The focused desktop and offscreen regression also covered an XZ rectangle, prevention of duplicate edges, English-unit coordinates, and Undo and Redo. The reference bridge geometry and analysis data were preserved.

The quick-access toolbar in this workspace contains one Save Project button. File contains Save As. The separate C:/Projects checkout still lists both actions in quick access and was left outside this change.

A separate analytical check created a 4 m cantilever from a blank draft using the 3D coordinate entry, assigned a fixed support and a 3 kN downward tip load, saved and reopened the STRUX file, and solved in a separate process. The tip displacement of −0.00266666666667 m matched the closed-form result and force and moment equilibrium passed.

The updated source candidate is `Forth_Bridge_STRUX_Submission_Candidate_1cba7d4.zip`, SHA-256 `030DBFDCCA11AB721055E38FDAAC455E896C861E97A4C6AC93E61DD1F32D3F7B`. The release check verified 1,180 archive entries, 1,179 payload hashes and 133 local links. The drafting regression passed again in a fresh extraction on Windows using the existing isolated environment.

The extracted solved Windows replay opened 32 dialogs and all four Result Tables sheets, passed 548 benchmark checks, recovered report envelopes, and completed three OpenGL pop-out and redock cycles.

The final `python -B -m unittest discover -q` run passed all 300 tests in 295.184 seconds, with Windows temporary-file permissions enabled for the export hard-link test.

## Drafting material choices · 2026-12-02

The workbook read from Material.zip matched the bundled file byte for byte (SHA-256 `3dfbb3b6c602ab067ac4fa0abfa5db3e224a1b31ef01e7a80d040a0ff508797a`). The drawing dialog offers five hot-rolled steel, two cold-formed steel and six aluminum presets already supported by the frame material validator. All thirteen parsed successfully through the project validator. Other workbook categories remain available as reference data.

Six focused tests passed in native Windows and offscreen Qt. The drafting regression selected A992 in a project with no materials, reused the record for a new frame, rejected a duplicate rectangle without importing its aluminum selection, rolled back material and geometry together with Undo, and reopened the saved project. The draft retained the workbook source and provisional status.

The source candidate `Forth_Bridge_STRUX_Submission_Candidate_342e4d3.zip` verified 1,180 entries, 1,179 payload hashes and 133 local links. SHA-256 `12BCA22453053B7CD7F4C3B5951F7EB428BA8454E6F7213305E6D7871F80E754`. The drafting regression passed from its fresh Windows extraction. The digital A1 proof opened correctly, with one 841 × 594 mm PDF page and a 9,933 × 7,015 pixel PNG at 299.9994 DPI. Physical print, a separate receiving PC, human rehearsal and instructor confirmation remain open.

The extracted `verification/phase12_release_probe.py` passed the local software acceptance replay. It verified 35 reference equilibrium scenarios, the 55-page calculation PDF, five SVG sheets, a five-page vector drawing set, the M1 report and CSV files, and the 2,008-member material take-off export. The extracted `verification/phase12_edit_probe.py` saved a disposable 6 kN/m deck dead-load edit, reopened and solved it in a second process, and verified C2 global FY of −53,406 kN in the analysis and exported CSV. All three extracted workflows exited normally and the bundled model revision matched its original value.

The full `python -B -m unittest discover -q` run passed all 300 tests in 274.565 seconds.

The refreshed source submission candidate is `Forth_Bridge_STRUX_Submission_Candidate_9006332.zip`. SHA-256 `1194AFBDC481AD9CDD26685B9B5937F36B3322C7ABA11052C91FB9EFEC7AE70D`. The build verified 1,180 entries, 1,179 payload hashes and 133 local links. The extracted Windows replay (`verification/phase12_5_group4b1_native.py`) passed 35 reference equilibrium checks, Model and Loads navigation with both renderers, member picking, five editor databases, and normal application shutdown. It exercised the A1 PDF and PNG command targets and verified byte-identical saved copies in the initial, solved and edited states. A second native replay with `FORTH_4B1_OPEN_VIEWERS=1` and `FORTH_4B1_TABLES=1` verified Windows accepted both viewer requests and checked the shared table palette across the Results, Member Detail, Material Take-Off, Diagnostics and benchmark views. The launch result verifies the Windows handoff. Physical print and a separate receiving machine remain open.
