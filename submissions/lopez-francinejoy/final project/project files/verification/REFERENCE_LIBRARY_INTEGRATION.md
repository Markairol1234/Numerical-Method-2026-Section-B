# Reference-library integration verification · 2026-11-30

## Scope

Added a single **Model Data → Reference Libraries...** command that opens a
separate, searchable, read-only window. The window contains unit conversion
references and an interactive converter, the supplied RISA material records,
and AISC Shapes Database v16.0 in Imperial and Metric views. It does not add
catalog records to project CSVs, change assignments, or alter solver inputs.
No dependency or generated report changes were made.

## Source provenance

The original ZIPs remain at their supplied locations. Their SHA-256 values and
the exact workbook bytes bundled under `assets/reference_data/` were checked
against the corresponding ZIP entries:

| Supplied archive | Archive SHA-256 | Bundled workbook | Workbook SHA-256 |
|---|---|---|---|
| `Units.zip` | `c7cf371724a65641cf8b6ef77b3df7030f2f359195a642be1ab86440ea4d79d8` | `Units_Imperial_Metric.xlsx` | `9df5caaefbb7fc332ea7df2567b4f195c0a3fa2db622bc15656d5ff9c18ca959` |
| `Material.zip` | `410fecfcb6194d161ed8cbebccfd30482d49c6daf561859f488465a46c0e0600` | `RISA_Materials_Library.xlsx` | `3dfbb3b6c602ab067ac4fa0abfa5db3e224a1b31ef01e7a80d040a0ff508797a` |
| `Member Size.zip` | `ff5e18c9e061182f4d485b40dd800684d62e8e1b419947ce54f291f5f36ba367` | `aisc-shapes-database-v160-2.xlsx` | `d5e9a1083a6eb1b602d17f372a849de21a153f50d76bf77a5c4577ab7c74d510` |

The loader reads cached XLSX cell values using Python's standard library; it
does not execute workbook formulas. It displayed 20 conversion records, 16
unit-system rows, 41 materials, and 2,299 AISC shapes. The RISA workbook itself
flags the Stainless SS1 unit basis as uncertain. The AISC workbook's built-in
disclaimer requires competent examination and verification before application.
Neither source library has been independently validated for engineering use.

## Verification

Using the existing `.venv`:

- `$env:QT_QPA_PLATFORM='offscreen'; .\.venv\Scripts\python.exe -B -m unittest -v test_reference_library test_phase_1_database` — 12 tests passed.
- Python compilation of `reference_library.py`, `test_reference_library.py`, and `bridge_app.py` passed.
- A controlled offscreen main-window replay found the Model Data menu action,
  opened the reference dialog, and closed it; the process exited with status 0.
- SHA-256 checks confirmed all six `model_data/*.csv` inputs match the
  pre-change snapshot. The three original ZIPs also retain their recorded
  hashes. No report or drawing generation command was run.

The offscreen main-window replay emitted Matplotlib `RendererAgg` allocation
errors during painting and a pyqtgraph `MemoryError` during interpreter
shutdown. The menu action and reference dialog still completed. Cause was not
established; native on-screen visual review remains pending. No human-operated
GUI verification was performed.

## Working-copy context

The checkout is on branch `hmm`; `.git/refs/heads/hmm` points to
`a4ee55cffbfb444877b0d7bfb9fb2fbd971033a3`. A Git executable was unavailable,
so a full Git status could not be obtained. Existing STRUX title/icon edits in
`bridge_app.py` and the latest branding entry in `CHANGELOG.md` were inspected
and preserved.

Next action: review the three tabs in the native application. Keep these
libraries read-only unless a separately approved scope defines and verifies
their use as model inputs.
