# STRUX Integrated Handoff

2026-12-02 · Windows · Development branch `hmm`

## Stage 1 — Reference Archives and Units

The [Stage 1 record](STRUX_STAGE1_ARCHIVES_AND_UNITS.md) maps the three
supplied archives and 3,515 inventory entries to the application and
records the Metric and English workflow. The integrated check reopened
the packaged STRUX project using the current loader. The reference
catalog retains source provenance and incomplete records remain
reference-only.

## Stage 2 — Implementation and Acceptance

The [53-section acceptance record](STRUX_STAGE2_COMPLETION.md) maps the
implemented features and their tests. The latest workspace change separates
Load-Case Validation and Benchmarks and adds row navigation. Earlier
checks cover Material Take-Off, Member Detail, Reference Library, AISC
Shapes, project and section editing, renderer presentation and poster delivery.

Broader workspace grid and manual interface coverage remains open.
Built-up component geometry beyond the supported rectangles remains
property-only. The architectural render uses documented approximations
where surveyed dimensions and construction details are unavailable.

## Stage 3 — Integrated Evidence

- Built `Forth_Bridge_STRUX_Integrated_Partial_2026-12-02.zip` with
  `verification/build_strux_stage2_snapshot.py`. Verified 1,149 payload
  hashes and 131 package links, including five offline Help routes.
  SHA-256 `e39d3eaa0e5d879c80efdfd6e6cc7905491da2717a29b99b8e49d86a015d7e5b`.
- Opened the extracted app using the existing isolated interpreter.
  The packaged `Forth Bridge.strx` reopened with 861 nodes and 2,008
  members. A fresh solve passed equilibrium for 9 cases and 26
  combinations, and 548 independent benchmark checks passed. All
  extracted model CSV byte hashes matched before and after.
- Ran `verification/phase10_edited_project_probe.py` from the extracted
  package. An edited detached frame produced a current-result PDF,
  correctly excluded stale results and exported drawing IDs from
  the edited model.
- Matplotlib and OpenGL each opened both presentations on this Windows
  machine. OpenGL produced a valid framebuffer. The elapsed switching
  and presentation smoke check measured 3.427 s for Matplotlib and
  3.508 s for OpenGL. This is a single-machine observation.
- The extracted poster PDF reopened at 841 × 594 mm. The PNG verified
  at 9,933 × 7,015 pixels with 299.9994 DPI metadata. The icon contains
  16, 24, 32, 48 and 256 px images, and the packaged launcher has a
  Windows PE header.
- The pre-Validation-layout integrated baseline passed `python -B -m
  unittest discover -q` with offscreen Qt and single-threaded BLAS.
  All 297 tests passed in 407.366 s with exit code 0. After the layout
  change, 32 tests passed from the Phase 7 workspace, commands and
  targeted suites, Reference Library and Phase 9 reports, also with
  exit code 0. A native solved window opened all five main tabs at
  1,024 × 700 logical pixels.

The archive is labeled partial pending broader UI verification and
receiving-machine acceptance. Physical A1 print proof, instructor review
of the academic engineering assumptions, and team acceptance are
tracked in the [final checklist](../FINAL_USER_ACCEPTANCE_CHECKLIST.md).
