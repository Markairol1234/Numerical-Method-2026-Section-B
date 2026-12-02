# STRUX workspace and A1 verification

2026-11-30. Verified in the active Windows checkout on branch `hmm`.
The branch ref was `a4ee55cffbfb444877b0d7bfb9fb2fbd971033a3`.
Git CLI was unavailable. The model CSV checksums matched the previous
STRUX record, and the poster generator also verified the accepted
reference input hashes and recorded figure hashes.

| Requested area | Result |
| --- | --- |
| Workspace | The seven ribbon tabs use fixed-height grouped grids. At 760 logical pixels all tab labels fit, all command buttons fit inside their page, and the ribbon has no scroll area. Model Explorer and Properties share a fixed right dock column. Existing side and floating placements are migrated into that column. |
| Synchronized presentations | Both choices use one Model viewport, active selection, camera, controls and model. Structural shows analytical centerlines by default. Architectural shows shaded schematic members with visual-only context enabled by default. The Layers menu controls analytical members and non-structural context. The test verified selection, elevation, azimuth, pan, zoom and displayed limits after switching. |
| Metadata and profile scope | Structural members carry the analytical role and catalog references. Visual context is separate and excluded from stiffness, mass and loading. The bundled section records state that physical dimensions are unavailable. Actual cross-section outlines require verified dimensions and are unresolved. |
| Palette and typography | Main surfaces use Warm Cream, Light Linen and Muted Tan, with the Kombu header, Olive selection and Café Noir detail. UI controls use Segoe UI. Numeric table cells, model properties and residuals use Consolas where formatted numerically. |
| Poster | The final PDF is a single 841 × 594 mm landscape page. The PNG is 9,933 × 7,015 pixels at 300 DPI. Both use the accepted reference model, matched views and Group 4B evidence. The generator replays and checks the C1 shear minimum. The final pair is separate from historical posters. |

## Commands and observed checks

- `.venv\Scripts\python.exe -B -m unittest test_phase_7_workspace test_phase_12_5_group4b1 -v`
  passed 10 tests in the focused replay.
- `.venv\Scripts\python.exe -B -m unittest discover -s . -p 'test*.py' -v`
  reported 285 passing tests in 291.852 seconds and exited with code zero.
  The log is `.test-tmp/strux-workspace-final-suite.log`.
- After the final metadata and default ribbon visibility adjustments, the
  focused presentation and layout tests both reported passing. Their
  offscreen process reproduced the previously recorded Windows
  `0xC0000005` teardown fault after printing `OK`.
- `.venv\Scripts\python.exe -B .test-tmp\strux-native-workspace.py`
  under Windows Qt checked the compact ribbon, fixed docks, both Matplotlib
  presentations and selection. It captured the compact and desktop layouts
  and exited with code zero on the final native replay.
- `.venv\Scripts\python.exe -B .test-tmp\strux-native-opengl.py` exercised
  both presentations with a valid Windows OpenGL context. Camera center,
  distance, elevation, azimuth and selected member matched across both
  switches. The probe exited with code zero.
- Contrast calculations gave a minimum of 5.12:1 for directional colors
  and 6.19:1 for the audited primary, secondary and status text on the two
  light surfaces. Selected black text on Olive was 5.07:1. The least
  contrasting tested validation banner was 5.74:1.
- `.venv\Scripts\python.exe -B solver_benchmarks.py` passed all
  548 independent checks.
- `.venv\Scripts\python.exe -B documentation\poster\generate_poster.py`
  generated the two output files under `documentation/poster/final`.
  Inspected the print raster and the PDF rendered with the Windows PDF engine.
  The review covered the banner, paired drawings, labels, formulas, plots,
  evidence table and footer. A physical print was not inspected.

[Poster layout specification](../documentation/poster/final/LAYOUT.md)

## Stage 2 structural section rendering

On 2026-11-30, native Windows Qt rendered a temporary in-memory W44X408
assignment in Matplotlib and OpenGL. Geometry checks compared its bounding
dimensions with the workbook and verified a custom tube's hollow outline,
member-end pullback and fallback on edited section properties. A detached
project retained the catalog assignment through save and reopen. Its take-off
matched length × area and volume × unit weight. The original bridge project
was not edited. `python -B -m unittest test_phase_8_renderer
test_reference_library test_phase_3_editor -q` passed all 21 tests. Geometry
uses idealized side surfaces. Catalog angles and historical assignments with
unverified dimensions retain schematic rendering.

## Stage 2 architectural presentation

The Architectural view uses the supplied photograph as a color reference
for the red steel finish. Its plinth surfaces are generated from the
existing closed visual-only edge sets, not from new analysis geometry.
Native Windows Qt verified the 12 plinths (72 faces), both Matplotlib
and OpenGL, the context toggle, and the Structural view's exclusion of
these surfaces. All six reference model CSV hashes matched before and
after the replay. The render remains schematic. The final A1 files
still require the Stage 2 composition and visual checks.
`python -B -m unittest test_phase_8_renderer test_phase_8_5_integration -q`
passed all seven tests with the isolated interpreter.

## Stage 2 poster and completion audit

2026-12-01. Compared the latest master prompt against the previous full
attachment. The only line difference is the removed pasted-text separator.
Rechecked completion evidence for the original archive inventory, native
unit switching, preset import, report panels, section preview and comparison,
and the two renderers. Earlier native checks support those milestones.
Custom section families and schematic architectural fidelity remain partial.
Full Stage 2 interface coverage, packaged acceptance and Stage 3 remain open.

Generated the reference-layout poster to an isolated output folder with
`python -B documentation/poster/generate_poster.py .test-tmp/a1-stage2`.
The generator checked the reference input and published evidence hashes and
replayed C1 shear against the accepted result. Reopened the single A1 PDF
with Windows Qt, checked the page dimensions and extracted section labels
and evidence values. Inspected the rendered PDF and downsampled PNG. The
PNG is 9,933 × 7,015 at 300 DPI. Backed up the original bundled poster pair
with byte-for-byte hash checks before replacing it with the verified files.

- PDF SHA-256 `6de150ff5a75ff367dc290afad6e587456928397feda8776b6fb4267e3fffb1e`
- PNG SHA-256 `a37bdd0ba1887d660b2fee61d85eba8eedb35050667e954b4c975768414f569a`

The focused publication, member report, catalog and renderer regression run
exited cleanly with all 25 tests passing. Command:
`python -B -m unittest test_phase_12_5_group4b1 test_phase_10_publication
test_phase_9_reports test_reference_library test_phase_8_renderer -q`.
