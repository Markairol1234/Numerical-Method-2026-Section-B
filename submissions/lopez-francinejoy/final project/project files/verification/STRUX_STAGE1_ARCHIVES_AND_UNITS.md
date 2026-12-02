# STRUX Stage 1 archive and units checkpoint

2026-11-30. Working branch `hmm`, local ref
`806e9ad4a2f10573433fe5d54ac60f19cb3cf7cd`. The accessible original
assignment is the three-ZIP reference audit and integration, Metric/English
switching, and a summary. Both supplied master-prompt text attachments are
byte-identical. The master prompt's new requirements are gated on this
original assignment.

| Original requirement | Status | Evidence and next action |
| --- | --- | --- |
| Inventory every archive member, data table, conversion and preset | Completed and verified | Compared all nine files byte for byte with the ZIP entries. Indexed workbook sheets, source formulas, slide titles, 41 combined materials, both alternate material variants, the conversions, and 2,299 shape presets. [Archive inventory](STRUX_REFERENCE_ARCHIVE_INVENTORY.md) |
| Surface missing archive content | Completed and verified for reference browsing | The three combined workbooks and selected fields were already used. Added six original companion files and a source menu to open all nine files or browse every worksheet in STRUX. The reference browser preserves raw cached cells and keeps the supplied engineering caveats. |
| Make source properties and shapes usable as project presets | Implemented and verified for schema-compatible rows | Project Editor → Materials or Sections → Operations → Add reference preset… adds 13 material presets and 1,660 AISC sections through the normal validated draft workflow. It does not assign them to members. All offered rows passed detached-project validation, and native English forms preserved exact SI values when adding A992 and W44X408. |
| Integrate source rows with unresolved analytical inputs | Blocked for analytical import | 28 combined-workbook material records stay reference-only, including SS1 with its flagged source unit basis and rows without the strength or other inputs required by the project schema. The 639 remaining AISC rows lack at least one positive area, principal catalog bending inertia or torsion value required by the schema. An engineering basis is needed before adding those rows as solver presets or replacing any historical bridge assignment. |
| Metric/English input and presentation | Partially implemented and verified | The status-bar selector drives load parameters, manual load sheets, project tables and forms, coordinate drawing, model properties, viewport axes, main validation and results, member diagrams, result spreadsheets and envelopes, benchmark values and material quantities. The native probe confirmed the selector and Commands fit at 760 logical pixels and unit switching preserves the canonical load values and dirty state. |
| Dynamic exports across the app | Partially implemented and verified | Converted validation, result spreadsheet, basic result, member-end, station, nodal, envelope, benchmark, take-off, applied-load and model-table CSV paths. The member detail and main calculation PDFs, calculation companion CSVs, and vector drawings now also follow the selector. The fixed bundled poster and archived publications retain their original publication units. |

## Conversion and verification

- Project storage, solver inputs, model coordinates, result provenance
  and tolerances use the existing SI basis. Display conversion is applied
  from SI values. Editing changes is reversed once when committed.
  Load parameter controls preserve the existing two-decimal SI project
  precision. Temperature changes scale without the absolute-temperature
  offset. The original workbook's psi factor is correct.
- Native Windows unit-selector replay passed at 760 logical pixels.
  It checked unit labels, model viewport axes, reference selectors,
  a converted reaction CSV, exact SI round trips, and clean shutdown.
- The in-app worksheet browser loaded all 39 sheets across five workbooks.
  The accompanying inventory contains 3,515 preset, conversion and formula
  records.
- The independent benchmark suite passed all 548 response checks.
  All six reference model CSV SHA-256 hashes match the previous audit.
- After receiving the six references, converted the Applied Loads
  presentation and CSV while keeping the model highlight record in SI.
  Thirteen targeted reference, load-audit and report tests passed. A
  disposable export generated both take-off PDFs using the reference
  quantities and verified the force units in their summary text.
- The first broad replay caught the header selector crowding out
  **Commands**. Moving the selector to the status bar addressed the
  compact regression. All 27 tests in the focused follow-up reported
  passing before the known offscreen teardown access violation.
- The 290-test cumulative run reported one member-detail compatibility
  error and then the known offscreen teardown access violation. Corrected
  the member-detail compatibility error and reran the affected test with
  the reference-library and benchmark suites. All eight passed and the
  focused process exited normally. The cumulative run predates this
  last correction.

## Stage gate and confirmed references

The member detail tables, PDF and CSV now convert station coordinates, signed
values and compatible envelope states. Assessment station and compatible demand
presentations also follow the selector. The benchmark schematic and numerical
walkthrough convert annotations, vectors and all four stiffness block unit
combinations. Matrix copy and export use the displayed matrix. A numerical
replay checked all four blocks, fixture text and unchanged source data.

Native Qt generated both member PDFs and opened the overview in both modes.
The smoke check confirmed the English station and force values in the member
CSV and converted compatible envelope state. The calculation package follows
the selector for properties, results, diagnostic vectors, benchmarks, diagrams,
load parameters, vector dimensions and load CSVs. On the actual reference
model, `python -B verification/strux_units_publication_probe.py` passed native
PDF text and companion CSV numerical checks with unchanged canonical load
parameters and current analysis state. The isolated interpreter's report,
publication, drawing, load audit, assessment and reference command passed
38 focused tests. A subsequent benchmark, matrix and assessment command passed
12. The first full discovery attempt hit an OpenBLAS allocation error. The
single-thread retry with `QT_QPA_PLATFORM=offscreen`, `OPENBLAS_NUM_THREADS=1`
and `OMP_NUM_THREADS=1` reported all 290 tests passing in 259.107 s, then
the process exited with code 1 during shutdown. It predates the final load
graphic and preset changes. The later load-audit, renderer, benchmark and
report run passed 21 tests with a clean exit. A native benchmark replay
passed all 548 response checks and checked the English fixture and matrix
labels. A separate render check confirmed English axes and legends on case
and combination plots.

Final focused verification exited cleanly with 51 passing tests:
`python -B -m unittest test_reference_library test_phase_3_editor
test_phase_9_reports test_phase4_load_audit test_phase_12_5_benchmarks
test_phase_12_5_group3 test_phase_10_publication test_phase_10_5_publication
test_phase_10_5_dwg005 test_phase_6_assessment -q`. All 1,673 offered presets
also passed a detached draft database validation together. Matplotlib's
user font-cache permission warning remained nonfatal in these checks.

The Member Report Overview now converts geometry, material and section
properties, plotted station coordinates and response quantities, extrema,
applied loads, local end actions, and assessment demands. Converted graphics
and text are derived from the original SI records. The focused offscreen run
`python -B -m unittest test_phase_9_reports test_phase_12_5_inspection
test_phase_12_5_summary test_reference_library -q` passed all 14 tests.
A separate plot replay verified 0.3048 m → 1 ft and ±4.4482216152605 kN → ±1
kip in scenario and envelope plots, scenario identifiers in envelope callouts,
and unchanged SI plot inputs. Matplotlib reported a font-cache permission
warning during the checks.

Analysis Summary, Method and Diagnostics now use the active unit system for
equilibrium components, residual norms, advisory limits and reference
coordinates. Summary governing values and station text also convert while
navigation retains canonical SI values. The command `python -B -m unittest
test_phase_12_5_inspection test_phase_12_5_summary test_reference_library -q`
passed all nine tests with the isolated project Python. Matplotlib reported a
permission warning for its user font cache. Live English window inspection
and end-to-end export coverage are still outstanding for this checkpoint.

Stage 1 has delivered the project-editor integration supported by the source
data and schema. The [item inventory](STRUX_REFERENCE_ARCHIVE_ITEMS.tsv) now
classifies all 3,515 entries. AISC section imports convert source area and
inertias from inch-based values and retain the catalog torsion basis and
provenance. Catalog Ix maps to solver local Iz and catalog Iy to local Iy,
consistent with the local property convention. The material imports use the
workbook's cached SI values with provisional academic provenance. The six
reference model CSV hashes match the previous checkpoint. The remaining
gate is the intended analytical treatment of reference-only entries and
acceptance of the cumulative verification scope.

The user asked to continue after receiving the Stage 1 results. This was
treated as acceptance of the reference-only handling of incomplete inputs.
Stage 2 is in progress and tracked in DEVELOPMENT_PROGRESS.md. The supplied Desktop
`AISC member shapes.xlsx` and the bundled AISC v16.0 workbook from
`Member Size.zip` match byte for byte by length and SHA-256
`d5e9a1083a6eb1b602d17f372a849de21a153f50d76bf77a5c4577ab7c74d510`.
The user supplied six image references in the conversation. They cover
validation layout, interface layout patterns, two take-off views,
the A1 composition, and the Forth Bridge photograph. The poster composition
is a full-width title and team banner, two upper render panels, and three
lower panels for plan and elevation, results and method, and validation and
limits. The photograph is architectural reference evidence.
Stage 3 integrated verification has not started.
