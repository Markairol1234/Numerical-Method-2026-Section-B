# DWG-005 representative member labels

The supplement started at commit 9de386ec0a30abeaea80cc2466bc92e6835e53a6 on phase-10-5-corrective-and-requirements-audit. Its predecessor ZIP matched the recorded SHA-256. The original screenshot filename was unavailable in the inspected Downloads, OneDrive and attachment folders. The comparable before capture was reproduced through the accepted Windows entry point at effective device pixel ratio 1.5625 with the brief's visible options.

## Root cause and correction

The former selector picked the first member encountered in each group. Several had adjacent or coincident projected midpoints. Fixed text offsets and absent collision checks concentrated labels at the left terminal and first tower. The unchanged coordinate projection and common preview/export figure exposed the same layout.

- `drawing_annotations.py` ranks visible projected candidates by distance from previous labels, with deterministic length and ID tie breaks. It places a bounded set of representative IDs, normally at most one per visible group. It uses measured text dimensions and accounts for the sheet panel, nearby supports, existing notes and other labels. A short leader anchors each ID to the actual projected member. Coincident anchors and labels that cannot fit are omitted.
- `structural_drawings.py` supplies visible members and support artists after applying the sheet and group filters. S-05 retains its section reference schedule and uses the same placement for its numbered or member-ID callouts. A selected crossing member can be identified at its actual intersection. Visible selected member IDs are attempted first and excluded from representative duplication.
- `publication_dialogs.py` and `calculation_package.py` pass the existing ID choices to the vector set and allow the same choices for embedded report sheets. The set and the report retain their standard sheet visibility. Individual exports use the preview's visibility and filter. Existing revision and export destination guards were preserved.
- `test_phase_10_5_dwg005.py` adds four regressions for distribution across all four bridge quarters and input-order determinism, five-sheet text bounds and actual anchors, edited model and visibility/selected-ID behavior, and coincident-anchor suppression.

## Windows and visual results

The before and after previews use the same elevated display scale. With representative IDs on and selected ID off, the verified counts were 10 on S-01 elevation, 12 on S-02 plan, 13 on S-03 transverse projection, 14 on S-04 isometric and six on S-05 analytical section. All labels belonged to actual visible members. M1 appeared once as a selected member and was absent from the tower-leg filter. The attached evidence includes seven corrected preview captures and one before capture.

SVG identity matched the preview. Drawing-set PDF pages remained vector and visually readable. The individual S-01 PDF matched the corresponding set page pixel for pixel. All five embedded report drawings matched their set page raster apart from the report footer. The targeted report run generated an eight-page report with all five embedded drawing sheets.

Dense views intentionally omit some labels. Identical projected lines can obscure each other, and the sheet remains a fit-to-page academic view. Individual exports can isolate a member group. Human-operated review remains pending. GEO-001 remains open.

No analytical source, geometry, restraints, materials, sections, loads, combinations, result recovery or dependency pins changed. The prior 23,305,785 exact comparison results remain applicable. The two protected PDFs, three protected CSVs and preceding Phase 10.5 archive matched their records.

## Acceptance

DWG-005 is resolved under bounded software verification. Final discovery passed all 256 tests in 252.532 seconds, with no failures, errors or skips. The changed source is recoverable at 7f3b021. The native and edited-project replay passed. Phase 11 is ready for separate authorization and remains unstarted.
