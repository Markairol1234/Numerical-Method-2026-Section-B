# STRUX Continuation Requirements

This supplement tracks the December master prompt and the separate Results,
Model Explorer and Properties revision. The earlier requirements and their
[acceptance record](STRUX_STAGE2_COMPLETION.md) remain the baseline.

## Prompt Checklist

- [x] **Master §§1–4, 9 and 75–79** — Preserve the project baseline,
  maintain progress records, and verify changes with focused tests.
- [x] **Master §§20–24** — Verify the Hot Rolled category and five
  provisional material presets, the AISC catalog and custom sections.
- [x] **Master §§30–61 and Results revision §§93–105** — Implement and
  verify the principal Results, Member Detail, Explorer and Properties
  improvements. Additional entity and scale coverage remains open.
- [x] **Master §§62–71** — Audit 50 ribbon controls and record their
  engineering icons and accessible command labels.
- [x] **Master §§78–84** — Verify the integrated application checkpoint
  and numerical preservation. Later changes have focused test records.
- [ ] **Master §§14–19** — Complete numerical resistance and unity
  checks once the engineering inputs and method are approved.
- [ ] **Master §§25–29, 72–74, 85–89 and Results revision §§106–111** —
  Finish cross-dialog coverage, receiving-machine acceptance and final
  consolidated documentation.
- [x] **Master §§90–95** — Prepare an eight-minute spoken script,
  timestamped demo route and likely questions for the verified academic scope.
- [ ] **Master §96** — Complete the human rehearsal and final sign-off.

## Publication and Help Follow-Up

Native Windows Qt verified five workflows. The solved Calculation
Report fit at 650 × 610 logical pixels, enabled analysis results and
disabled drawing controls when drawings were deselected. PDF and PNG
poster paths routed to the desktop launcher, their saved copies matched
the bundled files byte-for-byte, all five Help documents routed to
existing paths, and About fit at 590 × 480 with runtime details.
Desktop launch calls were intercepted for the routing checks.
All 13 identity, publication and poster tests passed.

## Same-Day Submission Candidate

- [x] Word-for-word eight-minute [script](../documentation/presentation/STRUX_EIGHT_MINUTE_SCRIPT.md).
- [x] [Timed demo, questions and rehearsal checklist](../documentation/presentation/STRUX_EIGHT_MINUTE_DEMO.md).
- [x] Updated [submission index](../FINAL_SUBMISSION_INDEX.md), including
  links to the final A1 PDF and PNG.
- [x] Built the ZIP from checkpoint `d6f8d27` and verified 1,159 payload
  hashes and 133 local references.
- [x] Opened the extracted project and application with the existing
  isolated Python. Checked both model presentations, Results, M1
  Member Detail and Material Take-Off. The reference solve took 4.80 s
  in this environment and passed 35 equilibrium checks. All 548
  independent checks passed. The model CSV hashes were unchanged.
- [x] Reopened the extracted 59-page report, five-page drawing set and
  A1 PDF. Verified the 300 DPI PNG and the packaged presentation links.
- [x] All 297 regression tests passed in 253.039 s and exited 0 with
  Windows Qt offscreen and single-threaded OpenBLAS and OMP.
- [ ] Receiving-machine installation and timed human rehearsal.
- [ ] Physical A1 proof and team/instructor sign-off.

Archive `Forth_Bridge_STRUX_Submission_Candidate_2026-12-02.zip`.
SHA-256 `8ffb84a4e3f40b40c836728f90d5e8965897dddbca96dc641699216c1aba5137`.
The reference comparison and numerical unity assessment remain open
for the access and engineering prerequisites in this record.

### Disposable Project Handoff Replay

- [x] Opened the submission candidate in its separate extracted directory
  and created a disposable project copy.
- [x] Changed deck dead load from 5 to 6 kN/m, confirmed the stale state,
  and saved the edit.
- [x] Reopened the saved copy in a fresh app process and reran analysis.
- [x] Verified C2 global FY of −53,406 kN in the regenerated CSV and the
  current analysis revision in the calculation PDF.
- [x] Confirmed the bundled model's revision was unchanged.

Used `verification/phase12_edit_probe.py` with the existing isolated
Python. An initial run completed the report assertions, then the
Windows console rejected a Unicode minus sign. The full extracted
replay passed with UTF-8 console output. The source probe now uses an
ASCII minus sign so its log also works on the original Windows encoding.
The application and submission archive were unchanged.

## Technical Table Navigation

- [x] Benchmark Verification Checks page all table columns and rows.
- [x] Benchmark Model and Loads uses page buttons while retaining
  native scrolling. The scrollbar stays hidden. At 650 × 510 all six
  property rows were reachable.
- [x] Analysis Summary pages the Governing Responses table. A solved
  native run at 650 × 550 verified every column and opened the
  correct scenario and node from a later page.
- [x] Model Diagnostics and Numerical Method Information opened all
  tabs at 760 × 620. Their long text surfaces still need separate
  navigation checks.

The supported alternatives are row and column pages for tables and
page buttons with native input for long content. Keep table identities
and access to every field. The post-pagination suites passed 16 tests.
The final benchmark navigation change passed six focused tests.

### Long Technical Content

- [x] Numerical Method — Method and Numerical Checks.
- [x] Analysis Summary — Academic Limitations.
- [x] Model Diagnostics — Project and run identity.
- [x] About STRUX — Runtime details and approved academic notices.

These five checks ran in native Windows Qt after solving the reference
model. Long content uses Previous Page and Next Page with the native
scrollbars hidden. Ctrl+Home and Ctrl+End work when the content has
focus. Benchmark Model and Loads reuses the same page controls.
The technical dialogs were checked at 650 × 465 logical pixels and
About at 590 × 440. All 14 focused tests passed.

| Requirement | Prior Status | Change and Evidence | Remaining Work |
| --- | --- | --- | --- |
| Results header and empty state | Actions existed. The header competed for width with the status and empty tables repeated the instruction. | Grouped the four existing actions with ribbon icons. A single prompt appears before analysis. See the before and after captures below. | Broader DPI checks. |
| Support Reactions and Maximum Member Forces | Both tables and their result calculations existed in a narrow split view. | Full-width tabs and row controls in `bridge_app.py`. The Windows reference solve populated 16 support rows and 2,008 force rows. | Check additional project-specific reaction configurations. |
| Selected Member and Force Diagrams | End forces, scenario context and diagrams existed. The end-force table was clipped in the split view. | Separate tabs with a shared member selector, preserved result functions and right-aligned force values. | Broader compact-size diagram readability checks. |
| Explorer search, icons and navigation | Search, keyboard activation, tree categories and dock visibility already worked. | Shortened the placeholder, added engineering category icons and page controls, and preserved internal identifiers. Windows checks activated N1 and M1 via search. | Extended entity and display-scale audit. |
| Properties and shared sidebar | Dock resizing, node/member properties and Copy Detail already existed. Other supported entities used text summaries. | Increased the initial readable width, added a compact copy action, changed the empty prompt and enabled page navigation. Node and member selection updated the inspector. | Richer contextual grouping for other entities and full dock restoration replay. |
| Report and library layout | Member Detail result tabs, Take-Off and Reference Library already have pagination. | Reused established design and kept the existing report and library code for this batch. | Review the attached screenshot's long Member Detail Overview independently. |
| Hot-Rolled Steel and engineering assessment | Hot Rolled is an existing reference category. Assessment exposes demand and applicability. | Preserved catalog data, resistance prerequisites and current academic limitations. | Verify the supplied screenshot's expected category context. Numerical unity checks require verified resistance data, method and instructor-approved criteria. |
| Screenshot comparison and presentation | Integrated handoff and live demonstration/defense guides exist. | Reviewed the two in-chat captures for known layout gaps. A linked SharePoint image could not be opened through the available access. | Full reference comparison, written feedback and recording verification, and the final timed script. |

Windows captures from the live application at 1,150 × 720 logical pixels:
[Before](STRUX_Results_Before.png), [Empty Results After](STRUX_Results_After.png),
[Selected Member](STRUX_Results_Selected_Member.png), and
[Force Diagrams](STRUX_Results_Force_Diagrams.png).

The compact run also opened Force Diagrams at 760 × 680 logical pixels
and switched the end-force headers to English units. Existing selection
callbacks returned the selected member from Explorer to Results.
The live ribbon check reproduced and corrected a short-caption reset
when the Run Analysis action changed state.

`python -B -m unittest test_phase_7_targeted test_phase_8_5_integration
test_phase_9_reports -q` passed 11 tests using offscreen Qt.

## Member Detail Overview and Material Audit

The next Windows batch verified the unsolved scenario placeholder and
geometry matrix, the solved English scenario selector, next and previous
overview pages, expanded technical provenance, and continued access to
the station and extrema tabs. The axis sketch shares a row with the
geometry details. The local basis is shown as three rows with Global X,
Y and Z columns. The overview has no visible scrollbars and still
supports wheel navigation. [Compact capture](STRUX_Member_Overview_Compact.png).

All 11 tests in `test_phase_9_reports`, `test_phase_12_5_summary` and
`test_phase_7_targeted` passed. The historical Phase 9 thumb-drag capture
records the former layout, whose scrollbar was still visible.

The material audit found five Hot Rolled records in the source workbook,
all visible in Metric and Imperial reference views and all offered as
provisional project presets with source provenance. An applicability
replay verified eight categories for M1. Numerical resistance and unity
were unavailable for all eight. No new catalog entry or resistance rule
was needed. Across the Reference Library, Project Editor, Academic Steel
Assessment and Custom Section suites, all 26 tests passed.

Git history confirms that commit `e6aec03` removed the old By Utilization
display. It divided absolute axial force by gross-area yield force
and had no buckling, rupture, flexure or interaction verification.
The current application exposes academic applicability and recovered
demands. Nothing from the old contour was reintroduced.

## Properties Follow-Up

The shared inspector now groups node coordinates, connected members
and boundary conditions. Member rows identify the group and both ends
and separate material, section, axes and current analysis information.
Existing material, section, member group and scenario records use
the same read-only presentation. Native Qt verified five contexts
at 1,024 × 700 logical pixels: N1, M1, BridgeSteel, DECK_CHORD and Load
Case 1. Load selection still routed to Loads. The inspector hid its
scrollbar and retained page controls.

## Result Spreadsheets

Reused the Reference Library's row and column paging in the structural
result sheets. The first entity column stays visible. Native Windows
Qt at 760 × 560 logical pixels verified that all columns were
reachable without visible scrollbars in Nodal Displacements, Support
Reactions, Member End Forces and Member Station Results. A fifth check
selected M1 from a later sorted page and exported all 4,016 end-action
rows to a temporary CSV. Pagination applies only to the view.
The Phase 7 targeted and Reference Library suites passed all nine tests.
A separate clipboard check selected M1 on a later sorted page and copied
the complete row with its analysis revision.

## Result Envelope Preview

Grouped the existing compute, cancel, inspect and export actions.
Native Windows Qt at 760 × 620 logical pixels verified all 14 preview
columns across pages without visible scrollbars. The C1 torsion governor
for M1 opened the corresponding scenario station in Member Detail.
Preview row identity, result recovery and export scope were preserved.

## Packaging and Ribbon Check

Built and extracted `Forth_Bridge_STRUX_Continuation_Partial_0b86b14.zip`.
Verified 1,156 payload hashes and 131 local references. A native replay
from that extraction passed 35 equilibrium checks and 548 independent
benchmark checks, reopened Member Detail and the nodal spreadsheet,
and preserved all model CSV byte hashes.

After packaging, replaced generic ribbon glyphs where dedicated engineering
assets exist. The [ribbon register](STRUX_RIBBON_ICON_REGISTER.md) records
50 live command buttons and verifies their SVGs render at 16 px.
The short-caption check also passed both disabled and enabled states
using the tool button's native action-change event.

The first integrated reruns caught an obsolete label assertion and a
plain-text Properties compatibility regression. Corrected the expected
labels and restored the existing plain-text caller. The focused
torsion closeout test passed after the compatibility fix.

Native compact checks also passed with Windows Qt reporting device
pixel ratios of 1.5, 1.875, 2.25 and 3.0. Each run checked unsolved
Results, the Explorer search label and scrollbar policy, and Member
Detail Overview paging. Qt reduced the available logical window height
at higher scale factors.

The newer partial package `Forth_Bridge_STRUX_Continuation_Partial_2937481.zip`
contains the icon and compatibility fixes. Extraction verified 1,157
payload hashes and 131 local references. The extracted app launched,
retained the compact Run caption through analysis, and passed 35
equilibrium checks. Its SHA-256 is
`b76eb9bff4ebeb3a43384f07074653bcac03e46abeb5fb155e07a55a198f6216`.

In isolation, all 10 Phase 7 command assertions passed, then Windows
reported an access violation during process shutdown. Explicitly
disposing the fixture windows while Qt was active resolved the
isolated failure. The rerun passed all 10 tests and exited 0.
The eight Phase 7 workspace tests also passed and exited 0 in isolation.

The integrated Windows run with offscreen Qt and single-threaded BLAS
passed all 297 tests in 359.190 s and exited 0. It used the current
application code and began before the fixture-only cleanup.

## Dialog Inventory

| Surface | Existing Coverage | Remaining Verification |
| --- | --- | --- |
| Member Detail and Material Take-Off | Responsive report pages and compact navigation | Recheck long solved labels at additional Windows scales |
| Reference Library and AISC Shapes | Catalog, conversion and property navigation | Check the archive worksheet viewer and large comparison records |
| Project Editor and Manual Load Sheet | Detached editing, validation and rollback checks | Audit table sizing and keyboard access across all sheet types |
| Custom Section Designer and Coordinate Drawing | Preserved existing preview and draft entry workflows | Audit compact advanced inputs and preview sizing |
| Result Spreadsheets and Result Envelopes | Current-result gating and export protection tests | Audit wide stations, end actions and envelope tables |
| Steel Assessment, Analysis Summary, Model Diagnostics, Numerical Method and Benchmarks | Compact and solved workflow checks | Audit wide verification tables and long fixture records |
| Structural Drawings and Calculation Report | PDF, vector and compact drawing checks | Check the longest report-selection descriptions |
| Model View Settings and Results View Settings | Native open/close and preview checks | Audit expanded controls at additional scales |
| Project dialogs, Help and About | Existing menu routes and project compatibility checks | Audit long paths and focus order |

### Compact Editing and Settings

Native Windows Qt opened Manual Nodal Loads, Create Node by Coordinates,
Custom Section Designer, Model View Settings and Results View Settings
at 650 × 550 logical pixels. The 31-row manual-load fixture verified
scrollbar-free paging, selection on a later page and search returning
to the first page. The coordinate dialog produced a draft record, and
the section designer showed its built-up rectangle editor. The two
settings dialogs fit at the tested size. The manual-load pager reuses
the existing table component and preserves underlying row IDs and CSV
headers. Coordinate guidance now wraps and the updated headings use
consistent capitalization.

The manual-load pager clears selection on page and search changes.
A focused check confirmed that the user must explicitly select a row
before applying row actions. The combined Custom Section Designer and
Phase 7 suites passed 19 tests. The two targeted manual transaction
tests passed again after the selection safeguard.

### Compact Project and Publication

Native Windows Qt opened Project Editor Nodes, Project Editor Sections,
Calculation Report, the STRUX welcome dialog and Structural Drawings
at 760 × 650 logical pixels. The report configuration now distributes
drawing options over two rows and uses consistent capitalization.
The unsolved report kept numerical sections disabled and drawing
sections available, and retained the internal option keys. Updated
the executable publication probes to match the visible labels.
The existing project editor and drawing layouts fit at the tested size.
All 22 editor and publication tests passed.

## Historical Reference Inventory

This optional screenshot and Teams review is closed as a work item at the user's request. The statuses below record what was available during the original review.

The professor's [existing requirements matrix](PHASE_10_5_REQUIREMENTS_TRACEABILITY.md)
already covers the assignment. The current Downloads handout has 24 pages
and matching topic headings for the project package, analysis, validation,
drawings, poster, rubric and submission. Its SHA-256 differs from the
previously recorded copy. The current copy's SHA-256 is
`ac50d38cb51096b28159f0d9019d97ff9433ae145e4e80dc40a0f0bac851953b`.
The heading check does not establish byte equivalence.

The written Teams feedback could not be opened through the available
access. A local copy of the recording was recovered in Downloads and
is reviewed below. The current review covers 11 numbered November 25 screenshots,
including REF-04 found beside the attachments in Downloads. The two
earlier in-chat STRUX screenshots were reviewed separately.

| Reference | Filename | Status |
| --- | --- | --- |
| REF-01 | Screenshot 2026-11-25 174506.png | Reviewed — bridge unity contour and AISC 360 label |
| REF-02 | Screenshot 2026-11-25 174526.png | Reviewed — modal, spectrum and moving-load status messages |
| REF-03 | Screenshot 2026-11-25 174620.png | Reviewed — member results, unity labels and disabled force diagram |
| REF-04 | Screenshot 2026-11-25 174625.png | Reviewed from Downloads — reaction directions and moment filters |
| REF-05 | Screenshot 2026-11-25 174641.png | Reviewed — member results settings and preview/apply controls |
| REF-06 | Screenshot 2026-11-25 174657.png | Reviewed — diagram toggle and dependent controls |
| REF-07 | Screenshot 2026-11-25 174705.png | Reviewed — local bending diagram with signed values |
| REF-08 | Screenshot 2026-11-25 174717.png | Reviewed — axial diagram, precision and transparency settings |
| REF-09 | Screenshot 2026-11-25 174720.png | Reviewed — axial diagram scaling |
| REF-10 | Screenshot 2026-11-25 174724.png | Reviewed — basic case selector and bridge unity contour |
| REF-11 | Screenshot 2026-11-25 174729.png | Pending Reference Review |
| REF-12 | Screenshot 2026-11-25 174754.png | Pending Reference Review |
| REF-13 | Screenshot 2026-11-25 174759.png | Reviewed — local Z shear diagram setting |
| REF-14 | Screenshot 2026-11-25 174804.png | Pending Reference Review |
| REF-15 | Screenshot 2026-11-25 174815.png | Pending Reference Review |
| REF-16 | Screenshot 2026-11-25 175017.png | Pending Reference Review |
| REF-17 | Screenshot 2026-11-25 175034.png | Pending Reference Review |
| REF-18 | Screenshot 2026-11-25 175038.png | Pending Reference Review |
| REF-19 | Screenshot 2026-11-25 175200.png | Pending Reference Review |
| REF-20 | Screenshot 2026-11-25 175206.png | Pending Reference Review |
| REF-21 | Screenshot 2026-11-25 175335.png | Pending Reference Review |
| REF-22 | Screenshot 2026-11-25 175357.png | Pending Reference Review |
| REF-23 | Screenshot 2026-11-25 175405.png | Pending Reference Review |
| REF-24 | Screenshot 2026-11-25 175705.png | Pending Reference Review |
| REF-25 | Screenshot 2026-11-25 175715.png | Pending Reference Review |
| REF-26 | Screenshot 2026-11-25 175719.png | Pending Reference Review |
| REF-27 | Screenshot 2026-11-25 175742.png | Pending Reference Review |
| REF-28 | Screenshot 2026-11-25 175755.png | Pending Reference Review |
| REF-29 | Screenshot 2026-11-25 175802.png | Pending Reference Review |
| REF-30 | Screenshot 2026-11-25 175813.png | Pending Reference Review |

## Recovered Recording and Unity-Check Review

The local file Screen Recording 2026-11-28 184936.mp4 is 4:10.466 long.
SHA-256 `c6063781bbc74baa26fd36a13df70981c74b6102e8d871899af627a4258699aa`.
Reviewed 42 visual samples at six-second intervals, with selected
frames inspected at original resolution. Audio was not reviewed.

| Time | Reference Evidence | STRUX Status |
| --- | --- | --- |
| 0:06–0:24 | Rendered example building and model navigation | Architectural and Structural presentations already available. |
| 0:30–0:54 | Member code-check ratios displayed on the example frame | STRUX shows analytical force colors. Bridge unity ratios require a verified resistance basis. |
| 1:00–1:30 | Member detail, diagrams and a focused plot | Member Detail already provides properties, diagrams, signed extrema and station navigation. |
| 1:36–1:48 | AWC NDS-18 ASD timber design check in the example | The example method applies to the displayed timber member. It supplies no bridge steel resistance basis. |
| 2:48–3:54 | Wall-panel details, region results and code checks | These panels describe building elements outside the bridge frame model. |
| 4:00–4:06 | Hot Rolled Steel tab in an AISC 360-16 LRFD code-check results table | STRUX has five Hot Rolled material presets. The video shows a results classification with ratios and capacities. Equivalent numerical results remain blocked for the reference bridge. |

Fresh reference C1 output for M1 at end I, station 0 m, was N −259.717 kN,
Vy −72.709 kN, Vz +2.173 kN, T +37.126 kN·m, My −18.297 kN·m and
Mz −207.276 kN·m. These values form one compatible signed demand state.
They are an example and do not identify a governing unity station.

| Check | Available Evidence | Needed to Report Unity |
| --- | --- | --- |
| Axial tension | Signed N | Verified Fy and Fu, net and effective area, documented connections |
| Axial compression | Signed N | Verified section classification, effective lengths, restraints and buckling basis |
| Flexure about local z | Mz | Verified section modulus, classification, unbraced length and restraints |
| Flexure about local y | My | Verified section modulus, classification, unbraced length and restraints |
| Local Y shear | Vy | Verified shear area and web geometry |
| Local Z shear | Vz | Verified shear area and web geometry |
| Torsion | T | Verified torsional and warping properties and restraint conditions |
| Combined axial and flexure | Compatible N, My and Mz at a shared station | Verified axial and flexural resistance and approved interaction method |

All categories also require an instructor-approved bridge standard,
edition, factors and governing combinations. BridgeSteel remains
provisional and all reference section rows are assumed academic inputs.
A fresh applicability check verified blank resistance and unity for
all eight categories. All five Phase 6 assessment tests passed.

### Assessment Reference and Input Validation

- [x] Applied the previously staged assessment interface revision to
  `hmm`. Long provenance fields no longer widen the dialog at the
  tested width. The path and full revision remain available in tooltips.
- [x] Linked the accessible [FHWA Bridge Standards Notice](https://www.fhwa.dot.gov/bridge/structures/policy.cfm)
  and [FHWA Steel Girder Example](https://www.fhwa.dot.gov/bridge/lrfd/us_ds1.cfm)
  as guidance. The AISC URLs returned HTTP 403 on direct access.
  Empty project reference metadata displays Not Specified.
  Neither source was recorded as an approved project assessment method.
- [x] Reject nonfinite or out-of-range stations, nonpositive lengths and
  nonfinite member actions before reporting compatible demand. Existing
  tests verify signed recovery and exact discontinuity-side selection.
- [x] Export applicability before a solve without executed demand.
  A native Windows replay exported all eight categories before and
  after a solve and included the executed demand only in the solved
  file. Resistance and utilization remained blank.
- [x] Verified Segoe UI and shared STRUX controls at 760 logical pixels,
  all five offline Help destinations and 548 independent solver checks.
- [x] Opened Loads, Validation, Combinations, Results and Model at
  760 × 680 and 1,150 × 720 and verified the shared Segoe UI font.
- [x] Full Windows regression passed all 297 tests in 247.623 seconds
  with exit code 0. Verified the final link targets separately after
  replacing the links during the run.
- [ ] Bridge unity calculations require approved methods and verified
  resistance inputs. The outstanding reference list and full visual
  review are tracked separately above.

The next five solved checks selected C4, confirmed member-only
recovery, displayed stations in English units, preserved the exact
right-hand station across category changes, and verified filtering
without a repeat recovery call. The assessment and report suites
passed all 10 focused tests.

### November 25 Screenshot Comparison

Reviewed REF-01 through REF-10 and REF-13. The screenshots show a
conceptual MABE bridge with 1,065 nodes and 2,910 elements. Its unity
contours and displayed AISC 360 result are comparison evidence for
presentation. The accepted STRUX model has 861 nodes and 2,008 members.
The screenshots do not supply a transferable design basis, section
verification, member restraints or governing combinations for STRUX.

The STRUX Results View Settings already provides force-component
selection, a reaction filter, magnitude visibility, precision, scale
and transparency. A compact Qt check at 540 × 450 verified those
controls, Preview, Cancel rollback, Apply and Set as Default. STRUX
offers all reactions or a single selected component. REF-04 shows
independent multiselect controls. REF-02 shows modal, response-spectrum
and moving-load features outside the accepted static frame scope.
Six focused settings and assessment tests passed. No application
changes were needed for the controls already present.

### Copilot Turnover Follow-Up

- [x] Checked the clean `hmm` history and existing stage records against
  the turnover prompt. The prompt repeats the earlier master scope.
- [x] Closed the REF-04 selection gap in `bridge_app.py`. Results View
  Settings offers Custom with six force and moment component choices.
  Existing All and single-component preferences still load. Selected
  force components contribute to the displayed vector.
- [x] Verified a solved reference-model preview with Fy and Mz selected,
  vertical force masking, an empty selection, preference loading, and
  rollback on Cancel. The reference model has pinned supports, so this
  replay did not exercise a nonzero custom moment glyph.
- [ ] Numerical unity requires verified resistance inputs and method.

#### Restrained Support Replay

- [x] Solved a disposable model with six restrained degrees of freedom
  at N638. Recovered forces (−13, +17, −19) kN and moments
  (+23, −29, +31) kN·m matched the independent load balance.
- [x] Verified all six single-component labels, force directions and
  moment glyph signs.
- [x] Verified simultaneous Fy and Mz on Matplotlib and OpenGL.
  Fixed an observed overlap by grouping custom labels per support.
- [x] Verified stale results clear the reaction arrows and glyphs.
- [x] Confirmed the bundled model revision stayed unchanged.

`python -B verification/phase8_support_probe.py` exited 0. The
historical screenshot was preserved by making capture opt-in.
