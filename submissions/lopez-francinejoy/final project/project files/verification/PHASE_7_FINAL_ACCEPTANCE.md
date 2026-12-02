# Phase 7 targeted acceptance

**Status** — Partial. The spreadsheet, selection, coordinate creation, compact workspace and project replay checks below extend the earlier checkpoint. Behavioral migration is the next required closeout gate.

Starting checkpoint `6a128c5bb5e4eb533bae47da8fcb9eb376af10ce`, branch `phase-7-interface-and-spreadsheets`, Python 3.14.7 in the existing virtual environment. Protected continuation ZIP SHA-256 `59cf3a0c881d9b6dab067f74542d8b96721c0353d2f9df751129641eebd6eb57` matched before work.

| Acceptance area | Status and evidence |
| --- | --- |
| Menu, ribbon, Quick Access, original workspaces | Preserved. Native probe inspects QAction identity across all eight ribbon categories and cycles the original five workspaces. Seven Quick Access actions and persistent workspace layout remain covered. |
| Result spreadsheets | Four new read-only, typed Qt model-view tables. Nodal translations and rotations, global support reactions and moments, signed local element end actions, and selected-member internal station result slices use executed scenario IDs and existing recovery functions. Station data includes both sides where available and global translations, translation magnitude and sampled chord-relative deflection. Numeric sorting, filtering by ID, row copy and protected CSV export are available. CSV rows carry model and analysis fingerprints, scenario type/ID/name, load factors, execution state and validity. The read-only tables provide no insert, paste or delete. |
| Input tables and command coverage | Stable node, member, support, material and section drafts retain model validation, copy/paste, selected-row replacement, insertion and deletion. Visible draft rows can be exported as protected CSV. Existing load, combination, envelope and academic assessment routes remain accessible. Manual assignments still use the validated JSON dialog. Dedicated editable assignment tables by load type, broader bulk operations, and parity of copy/export operations across those workflows remain open. |
| Selection, explorer and properties | Native real Matplotlib hit-test and spreadsheet row click passed in both directions for a member. Explorer and Properties update by stable ID. Node and support rows use node identity. The selected-member dropdown and result rows share the same identity route. Select updates the Matplotlib highlight artist without rebuilding structural geometry. A draft from another project cannot publish selection to the active project. OpenGL picking is reserved for Phase 8. |
| Coordinate modeling | Drawing → Create Node by Coordinates accepts grid origin, three positive spacings, plane and optional compatible axis, with live preview and confirmation to the draft. Locked coordinates use the origin. Existing editor operations cover node coordinates, member endpoints and validated structural references, and support restraints. No viewport placement is introduced. Rendering-aware construction-plane picking remains separate. |
| Command migration | All 160 baseline sites reconciled to current source locations in the existing migration map. Targeted native routes and preserved legacy tests supply behavior evidence. Per-command exercise of remaining legacy routes, context and shortcuts is open. |
| Status and diagnostics | Permanent status shows project, tab, selection and analysis state, with counts, units, scenario and renderer in the tooltip. Running and failed states are explicit. Existing validation and solver status messages are preserved. Cross-dialog presentation of background progress and assessment limits remains in the existing dialogs and still needs a full workflow review. |
| Project persistence and isolation | Controlled native detached A→B→A used the redesigned Open Project action with overlapping IDs. Three independent 861-row nodal exports retained project and revision identity. A replay matched byte-for-byte, B differed, and original input fingerprints matched. Native chooser results were supplied by the probe. |
| Compact workspace | Small logical screens use compact dock widths, adaptive Model axis labeling, and collapsed ribbon and header defaults on short displays. The View menu restores both. The top menu and Quick Access remain accessible. Model commands overflow horizontally. |
| Numerical preservation | Fresh Phase 6 comparison checked all 35 default scenarios against the accepted display recovery method with exact equality across 23,305,785 recovered values. Filtered recovery matched three independently selected members per scenario. Solver, model inputs, result algorithms in bridge_results.py and dependency pins match Phase 6. Earlier 548 benchmark checks, 30 separate combinations, 2,666,982 legacy comparisons and 216,864 governing comparisons remain retained evidence. |
| Engineering and human verification | Human-operated GUI testing and physical or regulatory validation are pending. Phase 6 academic utilization and resistance remain unavailable pending verified engineering inputs. Phase 8 renderer work has separate scope. |

## Implementation notes

The corrected station mapping uses the existing recovery field names. Native verification initially found the mapping error. The regression now requires the complete expected station count before comparing values. End-force rows use the same local signs and units as the existing end-action CSV. The screen capture shows the distinction between local station forces and global translations. Full end-action recovery is on demand for a selected scenario when the current view cache is absent, and it retains only one alternate scenario's end actions per open spreadsheet. Station recovery is limited to the selected member when no cached full profile is available.

Implementation files are `bridge_app.py`, `structural_workspace.py`, `project_editor_dialog.py`, `result_spreadsheet.py` and `coordinate_drawing.py`. The focused automated regressions are in `test_phase_7_targeted.py`. Native, project and numerical replay scripts are in `verification/phase7_targeted_native.py`, `verification/phase7_project_probe.py` and `verification/phase7_recovery_probe.py`.

## Remaining verification

Complete legacy command-by-command behavioral coverage, including native shortcuts while editors have focus, application settings variants, confirmation and cancellation paths, all export modes and background-worker interactions in the redesigned workspace. Run a human GUI review at standard and high scaling and close spreadsheet-operation gaps called out above. Keep provisional academic results separate from physical and regulatory validation.

## Windows Qt and visual review

The native probe used real Qt widgets and Matplotlib canvas hit coordinates. New Project opened a disposable draft. Save As wrote and validated a separate copy and requested Open through its normal callback. Actual detached Open was verified separately in the three-process replay. The controlled settings route exercised Preview, Cancel, Apply and Set as Default with temporary preferences and unchanged analytical provenance. Original analysis CSV and four companion exports, PNG, all four new result CSVs, and the calculation PDF were exercised under temporary destinations.

Visual review covered the 100% and 200% workspace screenshots and the station spreadsheet. At 200% the bridge fits without collapsing either dock, with a measured Model viewport of 414 × 146 logical pixels on this short display. Some projected axis labels remain close, the Explorer may elide longer labels and the Model toolbar scrolls. Full names and commands can be reached through tooltips, scrollbar and menus. Preferences can restore the ribbon and project header.

## Final executed checks

- Python 3.14.7: `python -B -m unittest discover -v` passed 213 tests in 106.563 seconds. It includes all 209 checkpoint tests and four new focused regressions. See `PHASE_7_TARGETED_FULL_TESTS.txt`.
- Native Qt settings, isolated draft and selected-result exports: `PHASE_7_TARGETED_NATIVE.txt`. Standard and compact screenshots: `PHASE_7_TARGETED_CAPTURE_100.png`, `PHASE_7_TARGETED_CAPTURE_200.png` and `PHASE_7_TARGETED_CAPTURE_sheet.png`.
- Detached A/B/A probes: `PHASE_7_TARGETED_PROJECTS.txt` for the new Workspace Open dispatch and nodal exports, and `PHASE_7_TARGETED_LEGACY.txt` for academic assessment edit, protected CSV, envelope worker and both calculation report variants on three disposable app processes.
- Exact display recovery audit: `PHASE_7_TARGETED_RECOVERY.txt`.
- Protected Phase 6 comparison covered `bridge_core.py`, `bridge_results.py`, `solver_benchmarks.py`, `model_data`, `requirements.txt` and `original_exports` with no diff. Starting archive hash rechecked.
- The continuation ZIP is `C:\Projects\Forth_Bridge_Phase7_Targeted_Partial.zip`. The cumulative payload manifest is `PHASE_7_TARGETED_CHECKSUMS.txt` and the archive digest is recorded in its neighboring `.sha256` file.

## Bounded acceptance from 54d96ed

**Partial.** The outstanding legacy behavioral audit and shortcut matrix still prevent final acceptance.

| Area | Final evidence |
| --- | --- |
| Interface | Removed the duplicate REV. 3 banner and duplicate large Run Analysis and Fullscreen buttons. The window title, Explorer and bottom status retain project identity, counts and analytical state. The shared R and F11 QActions now also drive menu, ribbon and Quick Access commands. Fixed the temperature suffix to °C. |
| Ribbons and viewport | Kept the eight categories, 46 SVG assets, 49 shared ribbon routes and existing five workspaces. Added label padding. Both docks and the bridge remained visible at 200% after selecting Zoom Extents. Some axis labels remain close and longer commands use overflow. |
| Manual load persistence | Native disposable-project replay added nodal force, nodal moment, point and distributed loads through their forms, edited a magnitude, rejected invalid pasted input, enforced protected CSV output, tested staleness, saved, reopened in another process, deleted loads and reanalyzed. Verified sign directions, identifiers, units and station fraction. The direct workflow matched displacement and reaction arrays exactly, and the recovered member station values matched the direct result vector for all six components. |
| Scenario and selection | Fixed Qt combo restoration to use stable scenario identity and list order. Native replay verified manual case 100 in nodal, reaction and member station results, node N1 Properties, and active inventory and analysis status. Earlier settings and member picking evidence remains applicable. |
| Shortcut focus | Controlled runs check viewport Q and the text search Q/W/R/F11 behavior. Manual replay checks the same keys in modal search. Broader coordinate, cell/editor variants and all legacy key contexts remain to be demonstrated. |
| Migration | Reconciled the changed routes in the 160-site migration map. Grouped Qt tests cover action identity for 49 controls. The audit remains partial for distinct legacy functions without recorded behavioral evidence, including some export and dialog variants. |
| Numerical preservation | No diff against Phase 6 in bridge_core.py, bridge_results.py, model_data, requirements.txt and solver_benchmarks.py. Retained 23,305,785 exact recovered values over 35 scenarios, 548 independent benchmark checks, 35 default equilibrium scenarios, 30 separate combinations, 2,666,982 exact legacy comparisons and 216,864 exact envelope comparisons. Manual-load replay is the new numerical evidence. |

The standard, compact and result captures are under `verification/phase7_bounded_captures`. Controlled Windows Qt work is separate from human GUI review. Phase 8 requires separate authorization and retains renderer-specific work. Academic resistance and utilization remain unavailable.

The pre-existing modified calculation PDF and three untracked generated CSVs were backed up byte-for-byte outside the repository in `C:\Projects\Forth_Bridge_Phase7_Preserved_User_Outputs.zip`. Backup SHA-256 `3cbdb60691464b4b97403a845ab83e4110205095fd1e910077e68fcc0256bd9d`. The four files were preserved in the working tree and excluded from the implementation commit and package. The package also omits the tracked baseline copy of the generated PDF. Original historical records remain in prior commits and archives.

Final discovery passed **218 tests** in 100.043 seconds, including one additional shared-action and numeric focus regression. Native results are in PHASE_7_BOUNDED_LOAD_REPLAY.txt and PHASE_7_BOUNDED_QT_*.txt. The partial package uses PHASE_7_BOUNDED_CHECKSUMS.txt for payload verification.

## Corrective checkpoint from d323dd9

**Partial.** The native baseline Members button opened the correct 2,008-row table at standard scale. The inability to open it under every configuration was not reproduced. The structural editor minimum width was 1,080 logical pixels before correction, exceeding the tested 200% display. The wide ribbon also needed horizontal scrolling. The editor now groups secondary operations into menus, sizes to its screen after launch, foregrounds existing windows and reuses one nonmodal editor for all five named structural sheets. Numeric fields previously sorted as strings. Typed sort roles now preserve the original CSV values and source identities.

Native checks at 100%, 125%, 150% and 200% verified Members (2,008), Nodes (861), Supports (16), Materials (1) and Sections (14), with matching headers. Nodes and Members sorted numerically. The standard-scale run opened the four read-only Results sheets with 861 nodal rows, 16 reactions, 4,016 end actions and 22 station rows for the selected member and scenario. It exercised Loads and Combinations navigation, Validation filter, sort, Copy and benchmark rerun, and Explorer reset. Prior records supply native manual-load persistence and envelope/assessment evidence. Full per-category editing/filter/export and legacy modal and key-context coverage remain open.

Validation and Results now have vertical splitters with scrolling. Result end and reaction columns are individually resizable. Read-only Properties use label/value fields and add length and available scenario; Copy Detail remains available. Explorer text can scroll horizontally. Preview uses the unchanged CSV order and a geometry-based aspect with explicit axis caption. Remaining axis clearance and renderer parity stay with Phase 8. Human-operated verification is pending.

Verification uses the existing Phase 6 numerical evidence. No numerical model, recovery, load, or dependency file changed. The four unrelated output files are excluded from the corrective checkpoint and package and rechecked against their earlier backup.

The permanent screenshot defect register is documentation/SCREENSHOT_DEFECT_REGISTER.md. Original user screenshot paths and the verbatim separate 42-section prompt were unavailable. The available prompt, established records and later-phase requirements remain intact.

Final suite passed 219 tests in 204.950 seconds. One new regression covers the five structural routes, numerical sorting and copied stable identity. The final native Results replay additionally selected M1 and checked the end-force table and Copy Detail. The 42-section reference message ended before its body and Section 27 text was not visible. Their verbatim preservation remains pending receipt.

Reference follow-up: all 42 master sections are now preserved in documentation/phase_instructions/MASTER_CORRECTIVE_REQUIREMENTS.md. The separate Phase 7 Section 27 instruction referenced by §4 was not supplied in that master attachment. Phase 7 acceptance status is unchanged.

## Section 27 navigation correction

The separate Section 27 attachment was received and preserved verbatim. The duplicated row came from rendering both the legacy QMenuBar and the eight-tab ribbon. The menu bar is hidden on startup. One compact Commands dropdown shares the existing submenu actions and exposes Show Ribbon and Reset Workspace Layout even when collapsed. Reopen Current Database and dock/layout actions remain accessible. All eight ribbon categories, 49 ribbon controls, five workspaces and seven original Quick Access shortcuts remain available.

Controlled native Windows Qt measured the central widget height with the legacy row shown and hidden at the same window size. The test measures the actual layout; captures are in phase7_section27_captures.

| Scale | Before | After | Gain |
| --- | ---: | ---: | ---: |
| 100% | 703 | 736 | 33 |
| 125% | 544 | 577 | 33 |
| 150% | 439 | 472 | 33 |
| 200% | 306 | 339 | 33 |

Measurements are logical pixels. Native evidence covers Q on the viewport, Q/W/R/F11 focused on text, ribbon collapse, all 49 command identities and the existing manual-load routes in the standard-scale run. Automated tests cover the shared R/F11 actions, numeric focus, reopening dispatch, Members, and ribbon layout restoration. Broader legacy editor-focus and command workflows in the Phase 7 corrective record remain open. Human GUI verification is pending. No analytical files changed and no expensive numerical regression was repeated.

Section 27 final suite passed 220 tests in 105.560 seconds. Phase 7 remains partial.

## Targeted closeout from fd0c9d4

Phase 7 remains partial. The 42-section master reference is present, and its §27 on diagrams differs from the saved supplementary Section 27 on navigation. Corrective Sections 1–25 and supplied Section 26 are retained in the conversation and reflected in the defect register. A separate verbatim local copy of Sections 1–26 has not been verified.

| Categories | New outcome | Coverage retained or outstanding |
| --- | --- | --- |
| Nodes, Members, Supports, Materials, Sections (each) | Filtered copy and CSV preserve source records; Inspect, invalid paste rollback, Duplicate modal, valid Paste, Delete and project save/reload verified on a disposable project | Earlier native routing, DPI and numeric ordering retained. Add/Edit forms and selected-row replacement have earlier or shared-path evidence; exhaustive category-specific combinations remain open. |
| Basic cases, combinations and factors | Validation CSV has nine data records; table shows 30 combinations and signed factor text | Calculations unchanged. Earlier manual load/reanalysis evidence retained. |
| Nodal forces and moments, point and distributed loads | Empty reference project confirmed | Earlier native create/edit/save/reopen/delete/reanalyze and protected export evidence remains applicable. |
| Nodal displacements and rotations, support reactions, end actions, stations (each) | Filter, sort, selection, copy payload generation, full-precision CSV, project and revision metadata, read-only flags verified | Replay uses a clipboard test double for payload transfer. Earlier Windows clipboard and stale/result evidence retained. |
| Envelopes, governing records, academic assessment | Previously verified through bounded native workflows | Untested variants remain open. Resistance and utilization remain unavailable. |

The Qt event filter now reserves matching application shortcut keys at ShortcutOverride when an editor, dropdown or item view owns focus. It no longer temporarily disables actions. Explicit action activation remains possible from shared menus and toolbar controls. The focused regression verifies Q/W/R/F11 with dropdown focus, dropdown arrow navigation, R in a table and exactly one explicit Run Analysis invocation. Native modal edit forms also exercised Q/W/R/E/F11. Full legacy command verification is still open for settings and export variants and named command paths without observed outcomes. Further native focus evidence is needed for broader dialog/navigation, F1, Tab/Shift+Tab and editing keystroke combinations.

Final discovery passed 221 tests in 163.985 seconds, with no failures or skips. The controlled Windows spreadsheet audit is PHASE_7_CLOSEOUT_NATIVE.txt. No new layout captures were needed for the keyboard-only application change. Existing Section 27 captures and four-scale evidence apply. Analytical paths and Section 27 source match the checkpoint. The four user outputs match the protected archive byte-for-byte. Earlier 23,305,785 comparisons over 35 scenarios remain applicable.

Human GUI checklist: confirm clipboard interaction, dropdown/focus and tab order, legacy shortcuts, and envelope and assessment variants in the normal Windows session. Phase 8 renderer parity and Phase 8.5 integration remain separate. The next cumulative package is labeled partial until the remaining mandatory audit is complete.

## Section 28 and remaining gates

Phase 7 passes bounded automated software acceptance. Controlled Windows Qt reproduced saved-hidden and off-screen floating Explorer states independently. The reported screenshot was named in the brief but was unavailable for direct inspection. Its exact saved state is unknown. Fresh settings display Properties left and Model Explorer right. Intentional hidden state persists. View → Panels and Quick Access → Commands use the existing dock actions. An off-screen floating title is moved into view on restore. Reset restores visibility, documented sides and usable widths.

The Windows probe checked fresh docks, all five workspaces, counts (861 nodes, 2,008 members, 16 supports, one material, 14 sections, nine basic cases), node selection and Properties, recovery with the ribbon collapsed, floating persistence and reset at 100%, 125%, 150% and 200%. Existing detached project switching evidence remains applicable. Validation benchmarks require scrolling in the constrained view. All nine cases and three benchmarks remain available through the existing splitter and scrolling, with no change to validation calculations.

The remaining native replay verified Model and Results settings current values, preview, cancel, apply and defaults. It produced two actual PNGs through both branches of the batch command, then verified stale-input rejection. Validation export cancellation and protected-name rejection passed. Prior evidence covers project/scenario/revision CSV, PDF, envelopes and assessment. Batch replay used one basic case and one combination as a bounded fixture.

F1, Escape, coordinate Enter, Tab and Shift+Tab, arrows, Delete, Backspace and Ctrl+A/V were exercised across representative contexts. The main-window Escape binding had intercepted the Controls dialog. The event filter now reserves Escape for the active dialog. A native system clipboard round-trip copied M1 row text and pasted it into search. Earlier Q/W/R/E/F11 checks remain applicable. Full discovery passed 222 tests in 123.779 seconds. No solver, recovery, model, load or dependency file changed. Retained 23,305,785 exact comparisons across 35 scenarios.

The user PDF hash differs from the preserved backup. Working-tree PDF SHA-256: fb1689071df22c56dd945fc4f485616592b45dd658bab6782b9f56c58cac057f. Backup PDF SHA-256: ecb225b263bd5604cd90b98d22fc7dd13d17956f7e22f6bde6519a9e12227295. All three CSVs match their backup. Both versions of the PDF were left in place. The four outputs are excluded from the commit and package.

The two latest briefs are stored under phase_instructions. Separate verbatim files for all corrective Sections 1–26 remain unverified. Human-operated checks remain pending for the user's monitor setup, native choosers, and normal keyboard and clipboard use. Phase 8 may proceed only with separate authorization. Renderer parity, projected axis clearance and subsequent deliverables remain assigned to their later phases. Academic resistance/utilization and physical or regulatory sign-off remain outside this acceptance.

## Section 29 resumed verification

Section 29 remains partial. The earlier accepted baseline and archive remain intact.

| Requirement | Status and evidence |
| --- | --- |
| File and Quick Access | Verified in controlled Windows Qt at four scales. File is a separate dropdown, keeps the active ribbon page and shares existing actions. Five large File buttons were removed. A Quick Access click generated a seven-page PDF in a temporary directory. |
| Full-width ribbon, dock layout and reset | Verified at 100%, 125%, 150% and 200%. The custom top widget places the ribbon above both docks and spans the window. Reset restores Explorer on the right and Properties on the left. |
| Explorer launch and preferences | Verified with fresh, simulated hidden legacy and cloned local saved settings. The launch script selects the interpreter and bridge_app.py from its own directory. A controlled replay ran that entry point with cloned settings and found Explorer visible. Migration backs up the old layout and restores hidden Explorer once. The user's exact prior launch configuration is unknown. Under Commands, Reset Workspace Layout restores both docks. |
| Fixed informational text | Verified C2 title, description and legend state and positions across 1.5× zoom at four scales. Moved interactive title, description and legend from resized Matplotlib figure to Qt. Normal typography is 14/9/8 pt with a 4 px gap. Compact mode uses a shorter 11 pt heading and a Case details dialog. Model force summaries also moved out of its canvas. |
| Compact workspace | Partial. At 200% with expanded ribbon and both docks open, the title and details button are readable but the usable plot is small and axis labels still crowd. Constrained window, pan/rotate, long-case text and full cross-workspace visual review remain open. OpenGL parity and axis clearance remain assigned to Phase 8. |
| Regression | 223 tests passed in 108.867 seconds. Fixed a force-diagram regression by keeping the scenario label in the owning Model view instead of the geometry helper. Preserved analytical sources and data, so prior 23,305,785 comparisons across 35 scenarios remain applicable. |
| User outputs | Three CSVs match their backup. Both PDF versions match their previously recorded distinct hashes. All four working outputs were excluded from commit and package. |

Windows captures are under verification/phase7_section29_captures. The listed original screenshots were unavailable as local attachments. The personal Windows launcher and monitor configuration still need human verification. Phase 8 has not started.

## Section 29 targeted final closeout

Section 29 passes bounded software acceptance. The File button matches the adjacent tabs within two logical pixels in native probes, remains a separate popup, and does not switch ribbon pages. Ribbon groups use tighter spacing, the Explorer defaults are wider, and centered Qt informational text retains the 14/9/8 pt hierarchy and 4 px spacing. Compact mode retains the 11 pt heading and Case details access. Existing saved arrangements remain applicable. Run Analysis, Zoom Extents and Fullscreen remain in their present surfaces. Home provides discoverability for analysis and View groups fit/fullscreen with viewport operations. Their Quick Access actions serve frequent use.

The full regression suite passed 223 tests in 105.613 seconds with zero failures or skips. Controlled Qt verification passed at 100%, 125%, 150% and 200%. The closeout probe checked File and dock alignment, all workspace routes, centered C2 overlay stability through pan/rotate/zoom, constrained real canvas sizing, complete projected node bounds after fit, C3 scenario switching, dock resizing, viewer expansion and fullscreen fit. The probe captured Members and Model Settings at standard and high DPI. The 200% constrained fit capture shows the bridge with both docks visible and the ribbon collapsed; some projected tick labels still crowd. Axis rendering and renderer parity remain Phase 8 scope. The supplied screenshot filenames are recorded in the brief, but the image files were absent from the attachment. Human check on the user's actual monitor setup remains pending.

The solver, model, load, benchmark, recovery and requirements paths match the accepted baseline. The prior 23,305,785 exact comparisons across 35 scenarios remain applicable. Both recorded distinct PDF hashes and all three backed-up CSVs match the expected bytes. The four user outputs and prior trial logs are excluded. Existing recovery archives retain their checksums. Phase 8 is ready for separate authorization.

## Section 30 targeted acceptance

Section 30 resumed from 6117ef204ddabc69b8187eb2f6adf142389824c6 on phase-7-interface-and-spreadsheets. The [complete request](../documentation/phase_instructions/PHASE_7_SECTION_30.md) and screenshot references are preserved. The controlled Windows baseline reproduced the File corner background extending into the Home command area, weak group separation, tall ribbon and incomplete panel boundaries. Separate File navigation, the shared Quick Access report action, all five workspaces, full-width ribbon and recoverable docks were already present.

| Measurement in logical pixels | Section 29 | Section 30 |
| --- | ---: | ---: |
| Ribbon, excluding Quick Access | 137 | 117 |
| Quick Access | 34 | 34 |
| Ribbon tabs | 38 | 30 |
| Home command buttons | 55 | 46 |
| File button | 36 | 27 |
| Central workspace height at scale 1.0 | 595 | 614 |
| Central workspace height at scale 1.25 | 436 | 455 |
| Central workspace height at scale 1.5 | 331 | 350 |
| Central workspace height at scale 2.0 | 198 | 217 |

The existing actions, shortcuts and group membership are retained. Command icons are 19 px with 9 pt labels and 8 pt centered captions. Buttons have 4 px vertical and 6 px horizontal padding and 4 px gaps. Each group boundary has a one-pixel line with 4 px on each side. Drawing and Advanced each have a single group. The File indicator sits inside its button. At all four scales, File ended at logical y=65 and the first Home command began at y=69. The central workspace uses 6 px padding and matching one-pixel borders frame each dock and the complete central area. The divider spans the entire window width. Properties and Model Explorer retain their saved names, states and default widths.

The [controlled Windows Qt replay](phase7_section30_probe.py) passed with QT_SCALE_FACTOR 1, 1.25, 1.5 and 2. Native clicks exercised File and all seven ribbon tabs. The replay verified aligned captions, button heights and separator geometry, visible first and last commands at the horizontal scroll limits, all workspace routes, dock resizing/floating/hiding/restoration, ribbon collapse/expansion and fixed Loads overlay text through zoom/pan/rotate. The [native log](PHASE_7_SECTION_30_NATIVE.txt) records geometry. See [Home before](phase7_section30_captures/1-Before-Home.png), [Home after](phase7_section30_captures/1-After-Home.png), [full workspace after](phase7_section30_captures/1-After-Window.png), and the [200% workspace](phase7_section30_captures/2-After-Window.png). These are controlled Qt captures. Human review with the user's saved layout and Windows display settings remains pending. Existing projected axis crowding and renderer parity remain Phase 8 work. Narrow windows can still require horizontal scrolling in the ribbon and dock contents.

The [complete test log](PHASE_7_SECTION_30_TESTS.txt) covers the 223 prior tests and the focused geometry regression. The solver, recovery, model data, load configuration, benchmarks and dependency pins match the accepted baseline. The retained 23,305,785 exact comparisons over 35 scenarios remain applicable. The working PDF and backup PDF still match their separate Section 28 recorded SHA-256 values. All three working CSVs match their backed-up bytes. These outputs and earlier untracked trial logs are excluded from the release package. Section 29 archive SHA-256 still matches the accepted checksum. Phase 8 requires separate authorization.

Final discovery passed 224 tests in 119.335 seconds with zero failures, errors or skips. Section 30 passes bounded software acceptance. The cumulative release manifest is PHASE_7_SECTION_30_VERIFIED_CHECKSUMS.txt. The ZIP checksum is recorded beside the archive.
