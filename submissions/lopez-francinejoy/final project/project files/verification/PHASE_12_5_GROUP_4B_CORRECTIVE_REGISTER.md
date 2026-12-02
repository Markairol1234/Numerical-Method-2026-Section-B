# Group 4B corrective register

| Finding | Cause and correction | Evidence and scope |
|---|---|---|
| **APP-001 · P0** Application stays open after analysis in reported session | A modeless structural editor accepted the native close event without emitting the completion signal the main window uses to release it. Analysis could also service close events while synchronous work was in flight. Route accepted editor closure through QDialog completion, dispose of the active editor on confirmed main close, and defer a close request during analysis. Respect Save, Discard or Cancel. | Automated Qt signal and deferral checks. Controlled Windows entry-point replay with idle, active editor, requested during analysis, failed, repeated, dirty-cancel and solved states. The user’s exact session was unavailable. |
| **UI-001/002 · P1** Dark table bands and difficult readings | Fusion palette and application stylesheet did not consistently specify contrasting alternate or selected rows for Qt model/view tables. Explicit base, alternate, text and selection colors now cover QTableView and the standalone editor. Headers size from their labels. | Controlled Nodes, Members and Supports checks. Unchanged model files. See the controlled before and after screenshots and four-scale replay. |
| **UI-004/005 · P2** Compressed editor preview and confusing axes | Perspective and compact projected labels hid proportions and crossed text. Orthographic preview uses the model extents, enlarged fit and explicit CSV axes. Support flags show their binary unit and node coordinates show metres. | Controlled Windows editor capture. Preview labels distinguish CSV Z-up from analytical Y-up. Stored coordinates and solver transforms are unchanged. |
| **ENG-003 · P1** Flexure names imply section-axis hierarchy | Previous major/minor labels could imply verified physical section orientation. Label bending by actual axes. Local z uses Mz and local y uses My. | C1 M1 signed maxima reproduced for each axis. Existing demand and status records retained. |
| **ENG-001/002 · P1** Ambiguous assessment status | The evidence does not identify an applicable, verified instructor-approved resistance reference or verified physical dimensions, slenderness, connection demands, bracing and unbraced lengths. Nominal model properties and recovered demand are available. Show Not evaluated, with missing inputs, reference status, method and actual demand separately. | Phase 6 and Phase 4 reference audits. No numerical resistance or utilization values were produced. |
| **DOC-001/002 · P2** Academic credit and evidence inconsistency | Canonical credit now lists Professor Mark Airol B. Escranda. Removed duplicate institutional and degree abbreviations, retained BSCE - 3D. Current poster uses actual final suite and benchmark evidence and records source figure hashes. | About, indexed academic PDFs, editable materials and poster reproduction assets. |

| **UI-003 · P2** Truncated table fields | Labels, width and values shared the old fixed presentation. Derive width from the header and preserve full field tooltips; use scrolling on narrower windows. | Inspect node coordinates and restraint flags in `project_editor_dialog.py`. Controlled captures and focused model editor tests confirm IDs, editing and filtering remain intact. |
| **UI-006 · P2** Ambiguous expand/collapse behavior | Prior assessment headings looked like regular text in a long report. Present explicit individual Show/Hide text and retain Expand all/Collapse all. | Expanded local bending and inspected signed demand and prerequisites in `member_report_overview.py`. [Capture](phase12_5/Group4B-Assessment.png). |

APP-001 affects `bridge_app.py` and `project_editor_dialog.py`. UI-001 through
UI-005 affect the same files. ENG-001 through ENG-003 are shown through
`member_report_overview.py` and `steel_assessment.py`. Academic attribution is
centralized in `academic_metadata.json` and `academic_identity.py`.

The proven software defects above are corrected within controlled verification.
Engineering prerequisites remain open; the correction makes those gaps
visible. The user’s exact historical application state and human acceptance
remain outside the controlled verification.

[Final acceptance](PHASE_12_5_FINAL_ACCEPTANCE.md) ·
[Controlled Windows shutdown evidence](phase12_5/Group4B-Windows.txt) ·
[Before](phase12_5/Group4B-Editor-Before.png) · [After](phase12_5/Group4B-Model-Editor.png) · [DPI log](phase12_5/Group4B-DPI.txt) ·
[Required traceability](PHASE_10_5_REQUIREMENTS_TRACEABILITY.md)
