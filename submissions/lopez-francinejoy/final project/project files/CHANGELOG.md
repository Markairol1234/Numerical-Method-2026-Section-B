# Phase 0 — baseline checkpoint

No application functions or engineering inputs changed. Original upload names preserved in separate backup; working copy renames bridge_app(1).py to bridge_app.py and places four geometry CSVs in model_data/ as required by core. Existing result CSVs stored in original_exports/ as historical, not regenerated.

## Verification
- Python 3.13.5 Linux; NumPy, SciPy, Matplotlib available; PyQt6, OpenGL, pyqtgraph and PyVista unavailable.
- Python compileall completed.
- Existing suite: 139 tests, 28 errors, zero assertion failures; see baseline_tests.log for exact causes.
- Full solver workflow completed: 861 nodes, 2008 members, 16 supports, 9 cases, 26 combinations. Maximum reported case force equilibrium residual 2.4207110982388258e-08 kN.

## Findings / pending
- Supports CSV contains TBD, core uses pinned restraints. Member CSV assignments UNASSIGNED; core uses group properties. Sections/materials databases missing.
- run_rev3_workflow ignores supplied load parameters; investigate GUI integration.
- bridge_results station recovery adds point-load locations but omits their force contributions; torsion unavailable.
- Node writer coordinate order needs round-trip verification.
- OpenGL parity, PyVista removal and defaults pending.
- Four temperature combinations not run by workflow.
- Missing specialized tests and README_SETUP.md.
- Windows GUI and GPU tests pending; engineering assumptions and code factors unverified.
- Professor recording pending; defer unconfirmed advanced features.

Academic teaching model only. No certification for actual bridge design or safety.



## 2026-11-25 — Windows local baseline verification

- Created an isolated Python 3.14.7 environment with the existing PyQt6 6.10.2 pin. QtAgg drawing and OpenGL 4.6 context creation succeeded.
- Windows suite recorded 139 tests, 135 passes, four errors, zero assertion failures and zero skips. All four errors were load-parameter API signature mismatches.
- The full model solved 9 basic cases and 26 combinations in 6.124 s. Maximum solver-reported basic-case force residual was 2.520391717553139e-08 kN. Historical exports were unchanged.
- Loads and Model tabs drew with Matplotlib. OpenGL widget initialization succeeded and painting failed in the viewport projection callback. Verification details are in `verification/`.


## 2026-11-25 — Phase 0.5 baseline stabilization

- Connected existing editable load inputs to case definitions and analysis, retaining baseline defaults.
- Fixed the OpenGL paint callback for tuple viewports while retaining Qt rectangle handling and Matplotlib rendering.
- Verified 139 tests passed. The default full model solved 9 cases and 26 combinations with the Phase 0 force and moment residuals. The controlled GUI probe painted with OpenGL and confirmed edited load analysis.
- Recorded the Windows verification in `verification/PHASE_0_5_WINDOWS_REPORT.md` and permanent development rules in `AGENTS.md`. Manual interactive verification is pending.

## 2026-11-25 - Phase 0.5 final closeout

- Completed project instructions, documentation, and the manual GUI checklist.
- Added workflow and OpenGL projection regressions. All 141 Windows tests passed.
- Compared 2,483,971 numeric components for default loads and responses across 9 cases and 30 combinations. All matched the protected Phase 0 source exactly.
- Built the cumulative stabilized ZIP and SHA-256 sidecar. Manual GUI interaction and Codex workspace registration remain pending.


## 2026-11-25 - Phase 0.5 repository integration

Integrated the verified stabilization and development records on the local phase-0.5-integration branch. All 141 tests passed, default numerical responses matched exactly, and the automated renderer and edited-load checks passed. Live remote verification and manual GUI interaction remain pending.


## 2026-11-25 - Phase 1 databases

Migrated the academic baseline to validated six-DOF support, per-member assignment, section and material CSVs. Integrated the solver, GUI and report property lookups and added validated member editing with project reopen. Windows verification passed 149 tests and matched all 2,229,238 baseline numeric comparisons exactly. Manual GUI interaction remains pending.


## 2026-11-25 - Phase 2 partial solver verification

Added stability, conditioning and global/joint equilibrium checks. Corrected standalone point-load station recovery, combination caching, diaphragm equation ordering and stale results after failed analysis. The Windows suite passed 161 tests, independent benchmarks passed 548 response checks, and 2,229,238 default responses matched Phase 1 exactly. The bridge's unverified default torsion basis remains unchanged and requires an engineering decision.


## 2026-11-25 - Phase 2.5 software verification

Authorized and documented the existing provisional legacy_polar assumption. Added a traceable effective-J resolver, per-convention stiffness cache, distinct GUI/report labels and companion metadata exports. All 167 tests and 548 benchmark checks passed. All 2,410,434 bridge values matched the Phase 2 checkpoint exactly. Physical torsional validation and manual GUI interaction remain outstanding.


## 2026-11-26 - Phase 3 model editor and persistence

Added project table editing, recoverable saves, persistent load settings, stale result guards and isolated reopening. Corrected report beam fixtures to avoid using edited bridge members as analytical benchmarks. All 176 tests and 548 benchmark checks passed, with 2,666,982 exact default comparisons. Manual GUI verification and C1-C9 later-phase investigations remain open.

## Phase 4 partial checkpoint

Added editable persisted C9 temperature input, applied-load inspection and CSV export, and auditable physical versus equivalent load resultants. Default loads and combinations are preserved.

## Phase 4 continuation

Added validated and persistent manual case and user combination editing, signed execution selection, load/resultant CSV exports, and calculation report integration. Corrected signed point and line glyph direction and preserved exact point coordinates. Default numerical results match Phase 3.

## Phase 4.5 partial checkpoint

Corrected stale solver load caches after in-place edits and normal validation for oversized integers. Default numerical comparison remains exact.

### Phase 4.5 continuation

Prevented CSV exports over project database filenames and validated manual load references during project open.

Phase 4.5 partial closeout adds shared PDF/CSV project input protection and restores nested model data to the distributable ZIP utility.

Phase 4.5 bounded closeout: separated same-named scenario results, fixed dense PDF table layout, and recorded automated Windows acceptance and Phase 8 picking requirements.

## Phase 5 partial checkpoint

Shared six-component member station recovery and torque plots, signed torque station envelopes, optional bending critical stations, station export and member displacement interpolation API.

Phase 5 continuation adds exact discontinuity sides, load-corrected deflected shapes, nodal and support result CSV fields, and compatible signed envelope recovery APIs.

Phase 5 partial continuation adds a scoped result envelope dialog, protected compatible-state CSV, selected-member station-wise envelopes, and calculation PDF summary.

Phase 5 targeted checkpoint moves envelope recovery off the Qt event loop, adds scoped staged full-model station CSV output, and extends selected-scenario export provenance.

## Phase 5 final acceptance

Accepted the verified results and envelopes implementation under the revised process-isolated project switching criterion. No application or model changes were made for final packaging.

## Phase 6 partial checkpoint

Added an academic applicability view with compatible force-state provenance, protected CSV export and a reference gate disclosure in the calculation report.

Phase 6 continuation adds optional member and reference metadata, scoped executed-scenario inspection and full-bridge PDF applicability counts.

## Phase 6 bounded software acceptance

Verified detached project assessment isolation and both calculation variants. The PDF summary now identifies the eight assessment categories and explicitly discloses unsupported numerical methods. No numerical resistance or utilization method was added.

## Phase 7 partial checkpoint

Added shared ribbon/menu actions, Quick Access, a dockable explorer and original detail panel, and a proxy-backed structural editor with validated clipboard rows.

Phase 7 continuation is partial. Seven Quick Access commands, workspace layout persistence and reset, spreadsheet clipboard fixes, and Windows Qt checks at four scale factors are recorded in verification/PHASE_7_CONTINUATION_REPORT.md. The report tracks the remaining migration, drawing, spreadsheet, selection, and native workflow requirements.

Phase 7 targeted checkpoint remains partial. Dedicated computed results, coordinate draft creation, live selection and compact workspace were added. See verification/PHASE_7_FINAL_ACCEPTANCE.md for scoped verification and the remaining legacy behavioral audit and spreadsheet operations.

Phase 7 enhancement adds original SVG command icons, grouped ribbon controls, compact viewport controls and validated manual-load sheets.

Phase 7 bounded consolidation removes the duplicate banner, shares Run Analysis and Fullscreen actions, and verifies native manual-load save/reopen/reanalysis. See verification/PHASE_7_FINAL_ACCEPTANCE.md for the remaining legacy behavioral and focus verification gates.

Phase 7 corrective checkpoint verifies structural sheet routing and typed numeric sorting and adds resizable Validation and Results. Remaining per-command and spreadsheet-operation checks are tracked in verification/PHASE_7_FINAL_ACCEPTANCE.md.

Recorded the master corrective reference verbatim and reconciled its requirements and screenshot observations with the phase tracker. This documentation update has no application changes.

Phase 7 Section 27 is preserved in documentation/phase_instructions/PHASE_7_SECTION_27.md. The ribbon is the primary navigation, with shared commands available from Quick Access when collapsed. See verification/PHASE_7_FINAL_ACCEPTANCE.md for evidence and remaining Phase 7 gates.

Phase 7 targeted closeout verified spreadsheet operations and corrected editor shortcut interception. All 221 tests passed. Remaining legacy command variants and broader focus evidence are tracked in verification/PHASE_7_FINAL_ACCEPTANCE.md. Phase 7 remains partial.

Phase 7 passed bounded automated software acceptance after the Section 28 dock and keyboard fixes. All 222 tests passed. See verification/PHASE_7_FINAL_ACCEPTANCE.md for native results, user-output hash discrepancy and human verification checklist. Phase 8 requires separate authorization.

Section 29 resumed from 0021660. File dropdown, compact report action, full-width ribbon, dock migration and fixed viewport text passed targeted checks. All 223 tests passed. Supplementary acceptance remains partial pending constrained viewport usability and broader visual checks. See verification/PHASE_7_FINAL_ACCEPTANCE.md.

Section 29 targeted closeout passed bounded software acceptance after File alignment, dock spacing and compact viewport verification. All 223 tests passed. See verification/PHASE_7_FINAL_ACCEPTANCE.md. Phase 8 requires separate authorization.

Section 30 compacts ribbon tabs and commands, adds group separators, clears the File corner artifact and outlines the three workspace areas. Native Qt verification at four scales measured a 20 logical pixel ribbon reduction. See verification/PHASE_7_FINAL_ACCEPTANCE.md.

Phase 8 adds OpenGL Model and Loads rendering, removes PyVista from the selector, preserves renderer fallback, adds model shading and selectable section colors, implements logical-pixel picking, and shares visualization of Loads glyphs with the Matplotlib path. Six result diagrams, support reaction component selection and recovered deformation are available in OpenGL. Matplotlib remains the default at this partial checkpoint.

Phase 8 closeout shares applied-load glyph geometry between Model and Loads, highlights source records, restores camera pan after backend changes, and adds an OpenGL overview and live PNG capture. A disposable fixed-support fixture confirms six signed reaction components. OpenGL is the fresh preference on supported interactive platforms, with Matplotlib retained as an explicit preference and automatic fallback.

Phase 8.5 clears stale force diagrams, deformation and selected Properties after failed analysis or unsuccessful reopening of a saved model edit. Calculation Report redirects existing PDF and companion output conflicts to a new destination without modifying the existing writer.

Phase 9 passed bounded software acceptance. Member detail and material take-off share authoritative data with their exports. All 235 tests passed; see verification/PHASE_9_FINAL_ACCEPTANCE.md for native, numerical and packaging evidence. Phase 10 awaits separate authorization.

The revised Phase 9 closeout adds direct member activation in both Model renderers and a scrollable Member Detail Report with structured engineering fields, signed result callouts and expandable assessment. See verification/PHASE_9_TARGETED_CLOSEOUT.md for evidence and the Phase 10 interfaces.

The Phase 9 final correction restores continuous wheel scrolling in the member overview and presents sampled Dy/Dz envelopes over shared recovery stations. Force records and Material Take-Off retain their previous calculations. See verification/PHASE_9_FINAL_CORRECTION.md for controlled evidence and limitations.

GEO-001 is open for instructor clarification. Both renderers reproduce the original terminal connectivity asymmetry on the accepted model. See verification/PHASE_9_GEO001_GEOMETRY_AUDIT.md for the evidence and downstream scope.

## Phase 10 report and drawing closeout

Added configurable academic calculation report publication and revision-bound vector drawings. Integrated the existing selected-member detail, sampled local translations, material quantities, and benchmark summaries. Fixed Matplotlib startup for valid projects with an empty wireframe group. The reference report and drawings disclose GEO-001.

## Phase 10.5 corrective audit

Corrected upside-down publication support markers and clarified viewport marker semantics. Added model/run identity, explicit scale wording, dimension and grid references, station section A–A and a multipage vector PDF. Hardened stale drawing publication and single-sheet export failure handling.

## DWG-005 representative member labels

Distributed representative IDs using measured collision clearance, preserved selected-member priority, and applied the same vector labels to the preview, drawing set and report sheets.

## Phase 11 academic deliverables

Published the A1 academic poster and editable source, illustrated manual, installation guide, consolidated validation report, defense and demonstration guides and team contribution form. Preserved the verified Phase 10.5 application.

## Phase 12 final submission

Refined the final A1 poster, verified Windows installation and integrated the academic release. Added the final submission index and user acceptance checklist. Application, load definitions, solver, model data and dependency declarations retain the accepted Phase 11 snapshot.

## Phase 12.5 Group 1 — 2026-11-28

- Reconciled the Phase 12.5 brief against the professor handout and existing implementation.
- Applied confirmed academic credits to the A1 poster, manual, validation report, reference calculation report and presentation guides.
- Added offline documentation and About under Commands → Help while retaining the existing shortcut action.
- Verified 31 focused tests, Windows Qt at 125%, four PDF covers and report companion CSV parity. The accepted Phase 12 release is preserved.

## Phase 12.5 Group 2 — 2026-11-28

- Added keyboard search via Model Explorer, separated OpenGL camera focus from selection and exposed member local axis vectors.
- Added Numerical Method Information, Independent Benchmarks with live small-model walkthroughs, Analysis Summary and Model Diagnostics.
- Verified normalized algebraic and physical residuals against the current reference analysis, real failed-run handling in a disposable project and retained analytical evidence.

## Phase 12.5 Group 3 closeout

Phase 12.5 Group 3 added graphical benchmark fixtures and exact matrix tables, organized numerical inspection and diagnostics, integrated governing station selection, and corrected unsafe or stale results CSV publication. [Verification](verification/PHASE_12_5_GROUP_3.md)

## Phase 12.5 Group 4A

Updated live numerical views, exact governing-component navigation and shortcut assignments. Verified protected publication. Regenerated the academic calculation report, validation, manual and A1 poster using current evidence. [Verification record](verification/PHASE_12_5_GROUP_4A.md)

## Phase 12.5 Group 4B

Corrected modeless editor and in-progress analysis shutdown, table contrast and editor preview legibility. Clarified academic assessment status and local flexure axes. Corrected professor attribution and regenerated academic publications.

[Final acceptance](./verification/PHASE_12_5_FINAL_ACCEPTANCE.md)

## Phase 12.5 Group 4B.1

Added in-app PDF/PNG poster access and protected Save As. Corrected OpenGL pixel-only scrolling and release-only gesture classification. Cleared interrupted viewport gestures on focus loss or renderer hiding. [Supplementary record](verification/PHASE_12_5_GROUP_4B_1.md)

## 2026-11-30 · Group 4B.1 acceptance follow-up

Verified a partial archive and ran the extracted reference with the existing project environment. Windows Application Control blocked the fresh Qt installation during launcher startup. The independent benchmark reproduced all 548 recorded rows. [Verification record](verification/2026-11-30_GROUP_4B_1_USER_ACCEPTANCE.md)

Confirmed the GitHub branch relationship, verified a disposable changed-load project through save and reopen, and produced a fresh calculation report and five-sheet vector drawing set. [Receiving-machine evidence](verification/2026-11-30_GROUP_4B_1_USER_ACCEPTANCE.md)

Retried the extracted Windows launcher twice and verified normal exit both times, including after analysis. Recorded the earlier Windows Code Integrity block and the independent test-process shutdown fault. [Launcher and shutdown evidence](verification/2026-11-30_GROUP_4B_1_USER_ACCEPTANCE.md)

Added an Open after saving option for individual structural drawings and the complete PDF drawing set. [Verification](verification/2026-11-30_GROUP_4B_1_USER_ACCEPTANCE.md#drawing-export-auto-open)
2026-11-30: Corrected the Windows launcher fallback for projects stored under OneDrive. `run_app.bat` now probes the local PyQt6 QtWidgets import and uses a machine-local isolated venv when Windows Application Control blocks Qt DLLs in the project-local venv; source files and generated outputs remain in the project directory.

Separated overlapping member and support labels on the S-01 framing SVG and saved a corrected copy beside the original.
Aligned G1–G8 to their elevation and deck-plan gridlines and moved framing notes clear of the Deck Plan title.
Polished the S-01 sheet with aligned panel headers, a dedicated notes band, and clear framing margins.

Added the supplied STRUX name and icon and applied the light brand palette to the A1 poster. The poster menu opens or copies the branded A1 assets.
Added the STRUX icon and pictured wordmark to the main header and registered a separate Windows taskbar identity.
Refined STRUX branding with transparent header art, a STRUX-only title, and a multi-size Windows icon.

### 2026-11-30 — Reference libraries

Added an optional read-only Reference Libraries window for the supplied unit
conversion workbook, RISA material library, and AISC Shapes Database v16.0.
The existing project database, solver inputs, assignments, and defaults were
left unchanged. See `verification/REFERENCE_LIBRARY_INTEGRATION.md`.

## 2026-11-30 — STRUX identity and portable projects

Applied the STRUX lockups, icon family, and five-color theme. Added version 1
JSON `.strx` files, a Recent Files menu, and a Windows file-association script.
Kept the legacy database workflow available and verified identical reference
solver results after a STRUX round trip.
[Completion record](verification/STRUX_REBRAND_COMPLETION.md)

### 2026-11-30 — Windows STRUX icons

Built the branded Windows launcher, applied the badge to native Qt window
icons, and added a desktop shortcut with the STRUX AppUserModelID. Updated
the Windows project icon registration and Explorer refresh.
[Verification](verification/STRUX_REBRAND_COMPLETION.md#windows-icon-follow-up)

### 2026-11-30 — STRUX workspace and A1 poster

Added synchronized Architectural and Structural presentations, grouped
ribbon pages without scrollbars, and a fixed right sidebar. Applied the
lighter STRUX palette and numeric typography. Published a separately
versioned A1 landscape PDF and 300 DPI PNG using the checked reference
data. [Verification](verification/STRUX_WORKSPACE_AND_A1_COMPLETION.md)

### 2026-11-30 — STRUX bug audit

Fixed member selection visibility, Architectural display settings,
preview rollback, Save As error handling, and two Qt/Matplotlib lifetime
issues. [Bug audit record](verification/STRUX_BUG_AUDIT_COMPLETION.md)

Restored inherited Windows permissions on both final A1 poster files.
Poster exports now inherit destination permissions. The Open action
reports read-access and viewer-launch errors separately.
[Verification](verification/STRUX_BUG_AUDIT_COMPLETION.md#a1-poster-permission-follow-up)

Added offline links and worksheet browsing for all three reference
archives. Added Metric/English presentation and input conversion to the
mapped workspace and CSV paths. [Stage 1 verification](verification/STRUX_STAGE1_ARCHIVES_AND_UNITS.md)
# Stage 1 units checkpoint

- Applied the selected display units to equilibrium diagnostics and governing
  analysis summary values and stations. Kept canonical values for result
  navigation. Nine focused tests passed.

# Member Report Overview units

- Applied the selected display units to member geometry, material and section
  properties, diagrams, applied loads, end actions, extrema and assessment
  demands. Fourteen focused tests and a numerical plot replay passed.

# STRUX report and drawing units

- Applied the selected units to member detail tables and publications,
  calculation package results and companion load CSVs, structural drawing
  dimensions, benchmark walkthroughs, and compatible assessment demands.
  Verified native calculation publication and preserved canonical model and
  analysis inputs.

# STRUX reference presets

- Added a Project Editor command for 13 schema-compatible material presets
  and 1,660 AISC section presets. Draft records retain catalog provenance
  and the existing member assignments. Classified all 3,515 audited
  archive items by integration status.

# Material Take-Off layout

- Replaced the totals text block with project metric cards, a filtered-scope
  comparison, and a C1 reconciliation panel. Added member-group filtering.
  Fifteen focused tests and a native two-unit dashboard check passed.

# Material Take-Off tables and assessment panels

- Added pagination, column visibility and unit-aware headers to Material
  Take-Off. Sorting and exports use the full filtered scope. Reorganized
  steel assessment assignment, reference and demand into labeled panels.

# Inspection panels and AISC properties

- Grouped analysis summary, numerical method and diagnostic content in
  shared report panels. Added a selected-property pane to the AISC catalog
  and kept the selection across unit changes. Fourteen focused tests passed.

# AISC cross-section preview and comparison

- Added workbook-driven section diagrams, persisted favorites, property
  copy and paired comparison in the AISC browser. Checked all 2,299 records
  in both systems and exercised the controls in native Qt.

# Custom section designer

- Added dimension entry, live preview and property calculation for eight
  section families. Drafts flow through the existing project validation.
  Noncircular sections require a verified torsion constant.

# OpenGL Loads redraw fix

- Fixed an undefined unit-system variable on the OpenGL Loads redraw.
  Native Qt verified Loads, Model, unit switching and controlled fallback.

# Structural rendered sections

- Render supported AISC and custom sections from their dimensional outlines
  in Matplotlib and OpenGL. Retain the existing schematic display for
  sections without a matching dimensional record.

# Architectural presentation

- Added a red steel finish and stone-tone surfaces for the existing
  visual-only plinths in Architectural view. Verified both renderers,
  context visibility and unchanged reference model CSVs.

# A1 poster reference layout

- Rebuilt the bundled poster with matched upper architecture and structural
  panels and the three lower evidence panels. Preserved both prior poster
  files and verified the A1 PDF and 300 DPI PNG.

# Windows setup fallback

- Use the existing machine-local runtime when in-project environment
  creation fails, including at deep Windows extraction paths.

# Stage 2 reference deliverables and catalog history

- Added AISC paging, column controls and the Recently viewed filter.
- Replayed the reference analysis and published a detached STRUX project,
  calculation report, companion load CSVs and vector drawings.

# Project and custom section workflow

- Added a project section browser with source and assignment counts.
- Added angle and back-to-back double-angle calculations, property-only
  sections, and reopening custom sections for redesign.

# Section workflow and native display verification

- Added standalone Stage 2 visual outputs and reproducible snapshot
  verification. Adjusted the Model scenario display to fit the selected
  label when space is available.

# Built-up section rectangles

- Added built-up rectangle input, overlap validation, principal bending
  properties and a preview. Existing torsion verification still applies.

# Custom angle and built-up extrusion

- Added centroidal rendering for matching custom angles, back-to-back
  angles and built-up rectangles in both backends.

# Architectural perspective rendering

- Added a reproducible reference-model perspective render and matched
  illustrative steel thickness across both Architectural backends.

# Validation table labels

- Wrapped long validation and benchmark labels and resized rows to fit.
  Verified the compact view and four adjacent workflows in Windows Qt.

# Envelope status readability

- Wrapped status messages in the result envelope window and enabled
  selection for copying. Native solved workflow checks passed.
- Drained deferred window cleanup in the Phase 7 GUI test fixture.

# Compact drawing preview controls

- Arranged drawing visibility controls on two rows so the complete set
  fits the compact Windows preview. Verified five publication workflows.

# Loads scenario synchronization

- Refresh the workspace status and Model scenario selector when filtering
  Loads changes the active case or combination. Added regression coverage.


# Compact technical reports

- Wrapped long Steel Assessment applicability text and Model Diagnostics
  findings. Sized the Findings column to the dialog viewport.

# STRUX startup recovery on main

- Restored the solver, report module, OpenGL compatibility module and baseline tests from 46696ab after the merge removed their STRUX paths.
# Solved diagnostic navigation

- Activate the report's case or combination when locating force and
  moment residual joints from Model Diagnostics.

# Member station translation

- Include sampled local X translation in Member Detail station data and
  unit-aware exports so summary navigation selects the correct cell.
- Document sampled local X translation in the overview and PDF, and
  verify that English CSV export converts the recovered value.

# Material Take-Off layout

- Page rows and columns to fit the three tables without scrollbars.
- Separate the project totals and C1 reconciliation and standardize
  capitalization across table labels, filters and actions.

# Report Tab Layout

- Reused scrollbar-free table pages in Member Detail and preserved
  navigation to the governing result after sorting.
- Standardized report and reference tab capitalization.

# Reference Library Layout

- Fit the conversion, unit system, material and project section tables
  with row and column pages. Wrap reference notes at compact widths.
- Page the AISC catalog and property inspector without visible scrollbars.
  Retain the selected shape across display unit changes.

# Validation Workspace Layout

- Give Load-Case Validation and Benchmarks separate pages with row
  navigation and no visible table scrollbars.

# Results Workspace and Sidebar

- Use full-width result pages, concise empty states and row navigation.
  Keep member end forces and diagrams on separate pages with one
  synchronized member selector.
- Add Model Explorer icons, clearer labels and page controls for the
  shared sidebar. Preserve entity IDs and the existing selection and
  export workflows.
- Keep compact ribbon captions when shared actions change state.

# Member Detail Overview

- Arrange geometry and the axis sketch together, tabulate the local
  basis, and use page controls for long overview content.
- Identify the unsolved scenario state and keep an accessible full label
  for the selected executed scenario.

# Contextual Properties

- Group node and member properties and use the same read-only rows
  for existing material, section, group and scenario records.

# Result Spreadsheet Layout

- Share row and column paging with the Reference Library. Preserve
  sorted entity selection and exports covering all filtered rows.

# Result Envelope Preview

- Group actions and page the preview rows and columns at compact widths.
- Keep preview row identity for the governing response action.

# Ribbon Icon Audit

- Use dedicated engineering glyphs for model presentation, load and
  results commands. Record the rendered assets for 50 ribbon controls.
- Preserve the plain-text Properties caller and keep ribbon captions
  on the button's native action-change path.

# Compact Editing Dialogs

- Page manual-load sheets while preserving edit, copy and export row
  identity. Wrap coordinate guidance and standardize designer labels.

# Compact Calculation Report Options

- Arrange drawing choices in two rows and standardize visible labels
  while retaining report options and analysis gating.

# Technical Table Navigation

- Page governing responses and benchmark checks. Use page buttons
  for benchmark fixture content with the native scrollbar hidden.

# Long Technical Content

- Share page navigation across technical text, benchmark fixtures and
  About. Add keyboard access to the beginning and end of each document.

# Custom Reaction Visibility

- Select any combination of force and moment components in Results View
  Settings while retaining existing All and single-component preferences.
- Group custom reaction labels at each support to avoid hiding a
  selected moment label behind a force label.

# Academic Steel Assessment

- Use shared 10 pt typography for spreadsheet views and headers, with
  a matching monospace size for numeric result fields.

- Link official reference guidance and fit the assessment dialog at
  compact widths. Export applicability before a solve and validate
  compatible demand inputs before reporting.
- Recover only the selected member when no shared scenario profile
  exists. Preserve the selected station and discontinuity side when
  filtering applicability categories.

## 2026-12-02 · STRUX shared interface

- Installed the shared Qt theme at startup, standardized table header weight and corrected narrow layouts in the manual-load editor, benchmarks, result envelopes and member detail report.
- Recorded offscreen verification at two window sizes and two scale factors in verification/STRUX_GLOBAL_UI_COVERAGE.md.

- Extended the interface pass to nested editors and reference dialogs. Model field labels now show readable names and the active unit.

## 2026-12-02 · Results and assessment follow-up

- Split Result Sheets into a separate ribbon tab so spreadsheet command names fit in full. Added View → Pop Out Model, which moves the live renderer and returns it on close. Results, Structural Result Spreadsheets, and Result Envelopes now use on-demand scrollbars.
- Grouped the Member Detail selectors in a dedicated panel with a separate export footer. Added a local NSCP 2015 PDF link to Academic Steel Assessment and preserved the bridge resistance verification gate.

## 2026-12-02 · Ribbon fit and native Results verification

- Aligned the eight ribbon tabs to a common three-row layout. Groups stretch to the available width, with compact captions used only when full names would overflow. Full names remain available in tooltips and command menus.
- Wrapped Applied Loads instructions and verified native Windows Results scrolling, model pop-out and return, benchmark walkthrough, report envelope recovery, and NSCP PDF handoff.

## 2026-12-02 · Architectural render and A1 poster

- Added View > Architectural Render. The standalone, project-based shade view shares geometry rendering with the A1 poster and offers pan, zoom and home framing.
- Updated the prepared landscape poster with the shaded waterfront perspective, aligned drawing panels and a clearer benchmark table. Retained the verified numerical evidence and academic limitations.

## 2026-12-02 · A1 poster layout and ribbon icon tiles

- Redesigned the poster with a larger architectural perspective, a contrasting structural inset, and a summary of model length, size, and equilibrium checks. Retained the technical evidence and A1 formats.
- Changed all eight ribbon tabs to two rows of icon tiles with larger symbols above the captions and command descriptions available on hover.

## 2026-12-02 · STRUX calculation publication

- Branded generated calculation PDFs with the STRUX lockup, Kombu Green cover and footer, warm cream pages, linen-striped tables, and matching plot accents. Retained the existing publication scope and companion CSV formats.

## 2026-12-02 · White drawing plates and fixed ribbon tiles

- Restored the original white structural plates and plate styling in the comprehensive report. Kept the STRUX theme on report pages.
- Gave the ribbon command tiles a fixed, uniform size with wrapped captions and full names in tooltips.

## 2026-12-02 · Draft frame drawing

- Added coordinate-based Line, Rectangle and Triangle commands under Drawing. Each creates draft frame members with the chosen project material and section, reuses matching joints, and validates the whole insertion together.

## 2026-12-02 · Academic Steel Assessment reference display

- Displayed the NSCP 2015 Volume I academic citation and ASEP source when the project has no candidate. Distinguished an academic reference, incomplete citation, and candidate pending bridge review while retaining the resistance gates.

## 2026-12-02 · Viewport drafting and compact dialog layouts

- Added Draw Line on Model with joint snapping, a drag preview, and material and section assignment. Esc opens the Model Editor draft for review.
- Gave Academic Steel Assessment a scrollable applicability table and a Reference and Demand tab. Reorganized Structural Drawings into Drawing Options, Sheet Preview, and an always-visible export footer.

## 2026-12-02 · Orbitable architecture and appearance modes

- Converted the standalone Architectural Render to a shaded 3D scene with orbit, pan, wheel zoom, and camera reset. Kept the fixed architectural projection used by poster exports.
- Added persistent Light Mode and Dark Mode in Commands > Appearance, including palette and engineering icon updates.

## 2026-12-02 · Compact Member Detail and draft edit history

- Reorganized the member and scenario controls, kept export actions below the report, and enabled continuous scrolling to the last overview section.
- Added Undo and Redo to Model Editor for recent draft changes. History resets after a successful save or project switch.

## 2026-12-02 · Visible drafting controls and Member Detail sections

- Put Draw Line on Model and Insert Shape in both the Model workspace and the Drawing ribbon. Kept the individual coordinate-based shape commands.
- Split Member Detail into Overview, Properties, Response and numerical tabs. Hid scenario controls until results are available and removed duplicate classification fields.

## 2026-12-02 · Full architectural framing and streamlined controls

- Framed the architectural bridge across the full canvas and kept it in view after rotation. Replaced the generic toolbar with Model-style Rotate, Pan, Zoom, Fit All, and Reset Camera controls.
- Put Light / Dark beside the STRUX logo and refined Dark Mode to charcoal. Consolidated result spreadsheets under Results > Result Tables and kept Save As under File.

## 2026-12-02 · Regression audit

- Bound the Result Tables menu directly to its ribbon button. Added Windows replay coverage for all four spreadsheet commands and repeated OpenGL pop-out and redock.
- Updated the workspace regression to check Save As in the File menu and removed the stale ribbon-tab count in the verification output.

## 2026-12-02 · Drafting a new structure

- Open blank projects on a 2D plan grid. Draw lines and rectangles on plan or elevation planes, assign material and section, and switch to the same draft in 3D.
- Added direct access to project property presets and XYZ coordinate drawing in Model Editor. Draft edits still use the existing undo, redo and STRUX project save workflows.
- Closed the optional external screenshot and Teams review at the user's request. The historical inventory and engineering assessment requirements are retained.

## 2026-12-02 · Drafting material choices

- Added the 13 compatible Material.zip presets to the drawing dialog. Using a preset creates or reuses a project material in the same undoable operation as the new frame.
- Updated Academic Steel Assessment wording to state the technical prerequisites for unity ratios without asking for a separate instructor approval.

## 2026-12-02 · Academic unity ratio example

- Added an editable steel tension example with two AISC LRFD limit states, governing resistance and scoped pass/fail.

## STRUX targeted corrective audit

Converted the main ribbon commands to a single row with horizontal overflow, reduced Model toolbar gaps, made the analytical node layer visible in both renderers, clarified drafting-plane previews, and surfaced the existing academic assessment audit statuses. [Corrective record](verification/STRUX_TARGETED_CORRECTIVE_AUDIT.md)

## STRUX interface refinement

Added zoom-aware node markers, slate-blue nodes, amber member selection, content-sized ribbon buttons, units in Quick Access, and a structured load and combination editor. [Verification](verification/STRUX_INTERFACE_REFINEMENT.md)

## STRUX supplementary interface corrections

Reduced ribbon-to-workspace spacing, matched Quick Access dropdown dimensions,
and aligned the selected-node color with the amber member indicator.
Reused the official STRUX icon for the Windows shortcut.
[Verification](verification/STRUX_SUPPLEMENTARY_INTERFACE.md)
