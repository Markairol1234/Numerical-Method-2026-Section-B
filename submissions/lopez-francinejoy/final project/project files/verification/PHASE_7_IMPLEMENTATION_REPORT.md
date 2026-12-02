# Phase 7 interface and spreadsheet checkpoint

Baseline: accepted Phase 6 commit 9faa3ff063d2d01d89f59b832cddc80be47e3d8d. The Phase 6 archive digest matched the release. The all-ref preimplementation bundle was verified and its SHA-256 is recorded in DEVELOPMENT_PROGRESS.md.

| Checkpoint | Status |
| --- | --- |
| 7A | Eight ribbon and menu groups, shared QAction instances, four Quick Access commands, five preserved workspaces and a static baseline inventory of 160 connection sites. Complete command-by-command migration and visual verification remain open. |
| 7B | Searchable native Qt Model Explorer, docked original Properties panel with Copy Detail, node/member selection synchronization and persistent status strip. Dynamic analysis/loading hierarchy and persisted layout remain pending. |
| 7C | Nodes, members, supports, sections and materials use a proxy-backed QTableView. Sorting and filtering retain underlying row identity. Existing validated editor operations remain in place. Copy with headers and whole-record rectangular TSV paste are available. Paste preserves selected IDs and validates the draft as a unit. Direct geometry drawing, comprehensive result/load spreadsheets and spreadsheet find-and-replace remain open. |
| 7D | Controlled native Qt probe and a 1920×991 Qt view capture. It exercised menu/ribbon routing, selection, sort/filter, copying, rejected invalid paste and accepted a valid draft edit. Existing toolbar labels truncate at some widths. DPI and manual verification remain open. |
| 7E | Partial checkpoint. Final per-command audit, comprehensive native workflow, multiple display sizes and complete acceptance remain open. |

Application changes are in bridge_app.py, project_editor_dialog.py and structural_workspace.py. No solver, section, material or model inputs, dependency definitions or renderer algorithms changed. Existing Phase 6 numerical benchmark and regression evidence is retained rather than rerun for these interface changes. Existing project switching continues to use the detached-process architecture.

Latest checkpoint: 207 tests passed. Standard native Qt and controlled 150% scaling probes passed behavior checks. Visual review found truncated legacy toolbar labels at 150%; layout usability remains open. Captures are PHASE_7_MODEL_FINAL.png and PHASE_7_MODEL_SCALED.png.
