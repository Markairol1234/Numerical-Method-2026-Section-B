# Phase 3 project editor

Current STRUX file commands use portable `.strx` projects. The table editor
and engineering conventions below still apply. The directory workflow remains
available through **File > Open Legacy Database Folder**. See the
[STRUX project-file guide](../INSTALLATION_GUIDE.md#strux-project-files) for
the current Open, Save, and Recent Files behavior.

## Directory format

A project folder contains the six documented model CSVs. A repository root containing model_data can also be opened. Optional project.json is version 1 and stores the project name, load profile and the six supported load parameters at the controls' existing two-decimal precision. Existing projects with no metadata keep their original bridge profile and defaults. The profile model_only is used for new, empty projects. They can be saved and edited. The bridge's load generators are withheld from these projects. No general-purpose load or combination-factor editor has been introduced. The 30 built-in combination definitions remain available when the bridge profile applies, with 26 in the default run.

## Edit and save

Open **Model Data → Edit Project Tables** or **New Project**. The five tables offer Add, Edit, Duplicate, Delete, Inspect and a text filter. Member editing offers valid node, group, section and material choices. Bulk changes require confirmation with a record count. Inspect shows dependencies for the selected record or the selected member's length and local axes. The editor provides a Matplotlib geometry preview with selected nodes, members and restraints. The saved analysis window retains the existing Matplotlib and OpenGL views.

Node coordinates in the editor follow the file convention (X longitudinal, Y transverse, Z vertical) in metres. The solver uses (X longitudinal, Y vertical, Z transverse). Both model renderers map the solver coordinates back to the vertical-Z display arrangement. Load and restraint flags use solver axes. Reports label the solver convention. Node IDs need only be positive and unique. The solver uses separate dense array positions ordered by ID, leaving the original numbering unchanged.

Record changes are validated before accepting a draft edit. Referential errors, malformed headers/records, unsupported releases/roll data, invalid property values and zero-length members block the change. Coincident centers and parallel incidences are reported for review and retained. Dependent members and support records block deletion or ID changes. Isolated and under-restrained projects can be saved as drafts, with analysis blocked. Physical stability and conditioning are checked by the solver. E and G remain independent values, and significant inconsistency with an entered Poisson ratio produces a warning.

**Save Project** writes a validated batch using a journal that keeps the previous files until the commit marker is present. On failure it restores the previous revision and the draft stays dirty. An interrupted journal blocks open/analysis. With all project windows closed, an interrupted save can be recovered explicitly by invoking project_workspace.recover_save with the affected database path. A folder intentionally opened for editing must be writable. **Save As** requires a new destination and does not copy old generated outputs. Existing legacy data can be normalized in memory for editing and is written only on explicit save.

## Project lifecycle and results

Switching projects starts a clean solver process after the candidate passes setup checks. The current window remains usable if opening fails. Incomplete or model-only projects open in the editor rather than receiving inapplicable bridge loads. Closing or replacing a dirty draft or changed load controls asks for Save, Discard, or Cancel. Failed saves leave edits available. Cancel preserves the current window and its edits.

A project revision includes all input CSVs and project.json. Saved geometry changes cause a fresh application process, so prior stiffness, load, renderer, selection and report caches cannot carry across projects. Changing the active load controls makes results stale and clears tables and export eligibility until reanalysis. The calculation report independently solves from the active project and selected load parameters. The standalone reporter loads saved project parameters. Both identify active geometry and retain the effective-J and catalog-J disclosures.

Manual testing remains pending. See verification/PHASE_3_GUI_VERIFICATION.md.
