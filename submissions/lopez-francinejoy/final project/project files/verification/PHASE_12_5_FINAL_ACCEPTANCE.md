# Phase 12.5 final technical acceptance record

Starting state was Group 4A at `4168afd88ef232e9df324730e5eaac2be94495e1` on
`phase-12-5-final-enhancement-and-academic-closeout`. This source checkpoint
carries L and M and the verifier for N. The adjacent release receipt records the
exact source commit, archive identity, entry inventory, clean extraction,
isolated installation, smoke replay and process exit. That receipt identifies
the actual published ZIP and its SHA-256.

| Gate | Evidence |
|---|---|
| Corrective work L | [Checkpoint](PHASE_12_5_GROUP_4B_L.md), [register](PHASE_12_5_GROUP_4B_CORRECTIVE_REGISTER.md), [Windows exit log](phase12_5/Group4B-Windows.txt), [editor before and after](PHASE_12_5_GROUP_4B_CORRECTIVE_REGISTER.md), [four Windows scales](phase12_5/Group4B-DPI.txt) and [benchmark-child cancellation](phase12_5/Group4B-Cancel.txt). The Windows process exited normally in all six close states. The latest pending close measured 2.9057 seconds including outstanding analysis. See the [final guard rerun](phase12_5/Group4B-Final-Guard-Replay.txt). |
| Academic work M | [Checkpoint](PHASE_12_5_GROUP_4B_M.md), [deliverable index](../FINAL_SUBMISSION_INDEX.md), and [poster generator](../documentation/poster/generate_poster.py). The canonical credit is Professor Mark Airol B. Escranda. |
| Publication | [Current calculation report](phase12_5/Group4B-Report/Academic-Calculation-Report.pdf), [accepted vector drawings](phase10_5_label_correction/Drawing-Set.pdf), [A1 PDF](../documentation/poster/Forth_Bridge_A1_Poster.pdf), [300 dpi PNG](../documentation/poster/Forth_Bridge_A1_Poster.png), [illustrated manual](../documentation/user_manual/Forth_Bridge_User_Manual.pdf) and [consolidated validation](../documentation/validation/Forth_Bridge_Validation_Report.pdf). Reviewed at screen scale. The A1 landscape PDF measures 841 × 594 mm. The raster is 9,933 × 7,015 pixels. |
| Technical tests | [274 tests passed in 171.784 s with zero failures, errors or skips](phase12_5/Group4B-Regression.txt), [shutdown-specific tests](../test_phase_12_5_group4b.py), [548 independent checks](phase12_5/Group4B-Independent-Benchmarks.csv), and [report replay](phase12_5/Group4B-Report-Replay.txt). All 35 executed default reference scenarios passed equilibrium. The expanded benchmark CSV and all three current calculation companion CSVs reproduced predecessor bytes. The suite used one BLAS thread; the application code and dependency pins were the release versions. The focused overlap was 11 tests. |
| Numerical preservation | Solver, recovery, renderer source, reference CSVs, dependency declaration, drawing logic and load settings preserved. The historical 23,305,785 exact comparisons across 35 runs retain coverage for unchanged computations. The current L/M runs did not rerun that historical comparison. |
| Assessment | Actual signed demands are shown with consistent local-axis labels. Retained J convention and catalog value. No approved applicable resistance reference was established. Serviceability, physical geometry intent of GEO-001 and use of provisional section, restraint, wind, seismic and combination inputs require independent engineering review. |
| Source scope | `bridge_app.py`, `project_editor_dialog.py`, `steel_assessment.py`, `member_report_overview.py`, `academic_identity.py` and metadata, academic publication inputs/outputs, regression and release helpers, and governance records. The pinned solver and reference geometry are unchanged. |
| Archive work N | `phase12_5_package.py` builds the committed payload, writes a non-self-referential checksum manifest, verifies ZIP and extracted bytes and checks relative entry-point links. Final evidence is in the external archive receipt. |
| Protected files | [SHA-256 record](phase12_5/Group4B-Protected.txt). The earlier Phase 12 fallback, historical original poster exports, and the calculation PDF and three CSVs from the user’s working tree were preserved. |
| Human work | [Checklist](../FINAL_USER_ACCEPTANCE_CHECKLIST.md). Confirm individual contributions, course disclosure requirements, human rehearsal, physical A1 print, instructor-directed engineering clarifications and submission. |

The original 19 milestone definitions and Checkpoints A–N are retained. N is
complete only after the archive-specific checks in the adjacent receipt pass.
