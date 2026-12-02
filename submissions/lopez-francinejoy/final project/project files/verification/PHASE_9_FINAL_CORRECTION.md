# Phase 9 final targeted correction

The work started from 9bc269338f80f57cbe2687e4bace5220086f8d1c on phase-9-member-detail-and-material-takeoff. The previous closeout ZIP matched its recorded SHA-256. The protected calculation PDF, three CSVs and prior trial files were already present in the working tree. The matching M1658 overview and M1 PDF screenshots were inspected, along with the existing exported M1 Basic cases sample.

## Scrolling

The production application entry point reproduced the freeze on M1658 under C1 Bridge Self-Weight at DPR 1.25. The vertical position stayed at 1451 after both a wheel detent and a 7-pixel event over the canvas. Matplotlib's Qt canvas consumed wheel input to emit plot scroll events. The report plots have no wheel-dependent interaction. A scoped Qt filter now routes those canvases, the fixed report heading, and the nested technical text viewport to the overview's own scrollbar. Qt retains its normal angle-delta handling. Vertical pixel deltas move that scrollbar once by the supplied amount.

The replay covered the diagram interior and margin, the header, ordinary sections, technical details, up/down deltas, successive small deltas, PageDown and scrollbar thumb dragging. A viewport wheel event still zoomed OpenGL. Report reuse, the station and extrema tabs, and stale export protection passed. Pixel-delta gestures were synthesized on Windows. Physical touchpad and corrected-build human testing remain pending.

## Dy and Dz envelopes and PDF

Individual executed scenarios already supplied authoritative recovered local translations at regular and case-specific stations. The former report passed only the force-envelope records to the plotter. The revised adapter reduces signed total local Dy and Dz values over the physical stations shared by every included executed scenario. The two components retain compatible governing values and stable case identities. This involves no new solver or interpolation. A shared station can include a force jump. Its translation is continuous and its side is empty. These are sampled bounds, so independent bounds can have different physical governors. Chord-relative deflection, continuous extrema and serviceability ratios are outside the definition.

For M1 Basic cases, the Windows probe independently checked 42 translation rows and every min/max governor against the nine executed scenarios. The 150 force rows matched the existing force reduction exactly. Force export kept its previous columns and records. A separate Translation Envelope CSV retains precision, provenance and the two-component governing state. A force-only payload is plotted in six panels with one availability notice. An M1 envelope with translations supplies eight real diagrams and replaces the blank panels. The revised PDF includes station direction, signed bounds, governors, sampling and the executed scope. Existing output protections are in place.

## Preservation

The production changes touch detail_dialogs.py, detail_exports.py, member_report_overview.py and the member-report interface in member_reporting.py. Solver, force recovery, model, load definitions, benchmarks, dependency pins and project persistence have no changes. Material Take-Off's quantity functions remain identical. The former 23,305,785 comparisons across 35 scenarios remain applicable. Phase 10 can request sampled translations with the optional include_translations argument. The force-only interface remains the default for existing callers.


At 125 and 200 percent scaling the final replay moved M1658's vertical position from 1451 to 1511 after one detent and to 1518 after a 7-pixel event. The six-page sample was inspected at pages 4–6. Page 4 shows eight plot bands with separated titles, signed callouts and the station direction. Page 5 retains the selected-scenario extrema and academic limitations. Page 6 lists all nine executed cases and their governors. M1 sampled extrema in mm were Dy −15.72286935 (C1) to +7.236181673 (C9), and Dz −2.431272387 (C9) to +106.4473699 (C8). Both protected PDFs and the three CSVs matched their established verification values.

**Bounded software acceptance passed.** The final offscreen suite ran 241 tests in 304.113 seconds with zero failures, errors or skips. The three added tests cover single-pass wheel handling, signed sample alignment and force preservation, and compact force-only rendering. The final controlled Windows replay passed. Phase 10 awaits separate authorization.
