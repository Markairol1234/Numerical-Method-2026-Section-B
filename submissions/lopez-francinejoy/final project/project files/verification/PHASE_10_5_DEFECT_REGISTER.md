# Phase 10.5 defect register

The original screenshot `Screenshot 2026-11-28 064659.png` shows the same S-01 appearance reproduced in `phase10_5_captures/elevation-before.png`. See `PHASE_10_5_NATIVE.txt` for controlled replays.

| Finding | Severity | Reproduction and root cause | Corrective action and evidence |
|---|---|---|---|
| VIS-001 | P1 | Open S-01 from the old report, standalone output or preview. The plotting marker was a generic down-pointing triangle centered on the node, independent of restraint metadata. | One shared sheet-rendering path now uses a node-anchored upright pin for UX/UY/UZ, a schematic fixed or roller symbol where unambiguous, and a neutral square keyed to actual DOFs for other records or viewing directions. The original reference has 16 pinned idealizations, with overlap where distinct support nodes project to the same point. Tested centerline coordinates, glyph orientation, restraints, preview, SVG, PDF and embedded sheets. OpenGL uses an upright apex-at-node pyramid and Matplotlib an upward viewport marker. They did not share the inverted publication glyph. The viewport control now calls them support markers and directs users to Properties for the restraint data. |
| VIS-002 and DWG-001 | P2 | Inspect the old four views. Plain axis ticks, a bounding note and optional IDs lacked drawing station references, dimensions and a readable member schedule. | Added support station grid bubbles, overall dimension and extension lines, level notes, section cross-reference and representative tagged members with analytical section IDs on S-05. Equal plotting axes preserve the bridge proportions. |
| DWG-002 | P2 | Open default report or drawing. The no-metadata fallback published its storage directory `model_data`. | Existing project metadata takes priority. The canonical bundled database displays Forth Bridge and an independent database uses its own configured name or folder fallback. Tested an independent directory also called model_data. |
| DWG-003 | P2 | Review scale line on old reports and drawings. Fit-to-sheet had no explicit NTS designation. | Preview, SVG, PDF, and report sheets declare NOT TO SCALE and show exact modeled dimensions. |
| DWG-004 | P1 | The full transverse projection superimposed the entire model and could not identify a physical plane. | Kept S-03 and added A–A as S-05. Uses actual coplanar incidences and interpolated centerline crossings. Physical shapes and connections remain unavailable. |
| PUB-001 | P1 | The old drawing command exported only one sheet per PDF. | Added one coordinated, five-page vector drawing-set command. Verified all sheet labels and absence of raster image objects. |
| PUB-002 | P1 | Review preview export after an analysis revision change. Previous code compared only the model revision and exported the already rendered preview. | Present and compare project source, display identity, model revision and current analysis revision. Reject stale preview and use current options for export. Controlled Qt replay simulated a changed run at export time. |
| PUB-003 | P2 | Inject a drawing-writer failure after its first bytes. Previous exporter left a partial destination blocking retry. | Render into temporary staging before creating the fresh destination. The failure regression confirms no partial output. Existing targets remain protected. |
| PUB-004 | P1 | Open S-05 at native device pixel ratio 1.875. The Matplotlib preview resized the figure to a wide, shallow widget without scaling figure fonts as a unit. Labels, sheet heading and footer overlapped while exports were clear. | Render the shared vector sheet to an SVG preview with preserved A3 aspect. Capture the same sheet at the same scale and verify the Qt SVG renderer and fitted proportions. |
| GEO-001 | Instructor clarification | Existing analytical terminal asymmetry predates this phase. | Remains open. Original analytical records and the disclosure remain in reports and drawings. See PHASE_9_GEO001_GEOMETRY_AUDIT.md. |

Projects with nonstandard physical supports and profiles require approved input data. The symbols communicate the analytical restraint idealization.

## DWG-005 representative member labels

DWG-005 (P2). The first member of each group and uniform offsets caused terminal overlap. The correction ranks projected visible members by separation, places labels with measured clearance and leaders, and suppresses crowded labels. All five views were inspected at DPR 1.5625. The drawing set and embedded report sheets matched. See PHASE_10_5_LABEL_CORRECTION.md.

## Phase 12 final submission

Phase 12 clean replay reproduced the DWG-005 results. A native verification script initially failed to select a tuple-valued scenario using Qt findData. The probe now uses explicit comparison and passed on replay. No release application defect was established. GEO-001 remains open.
