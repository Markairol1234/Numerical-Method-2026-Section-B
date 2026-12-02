# Group 4A corrective register

Starting revision 06de8104dcb3780acfe5be71eb7ea633f93f2571. Reviewed Group 3 captures and handout pages 16–23. Prior captures are before-state evidence. Group 4A output and logs are indexed in the acceptance record.

| ID | Priority | Reproduction and observed cause | Change and verification |
|---|---|---|---|
| UI-001 | P2 | Open Portal in Independent Benchmarks. The schematic is held at its minimum height and the properties share a dense paragraph. | Make the fixture expand, disclose actual restrained DOFs separately from load pattern/family, and add a material and section table. Verify all fixture selection geometry, controls and DPI. |
| UI-002 | P2 | Open a small fixture reduced matrix. Fixed column width favors one precision and mixed stiffness units are implicit. | Size columns for precision and explain the row/column unit pairs. Preserve actual labels, copy and export. |
| UI-003 | P2 | Inspect the C1 Summary. Component shorthand lacks context, and moments absent from the reference representation are labeled unavailable. | Define axes/components, distinguish unrestrained rotations, and clarify the navigation action. |
| UI-004 | P2 | Open Diagnostics without a current run. The Findings list lacks an explicit unavailable check. | Classify unavailable equilibrium data. Preserve joint navigation, run status and unresolved criteria. |
| UI-005 | P2 | Open Method Information for the solved bridge. Inventory appears as a flat list. | Group context, model, DOF and sparse matrix information. Retain the actual method and scope. |
| UI-006 | P2 | Follow M1602 torsion from Summary. The entire row is highlighted and status omits the exact governing value. | Select the component cell, center it and show station fraction, side and signed value. Verify C1 torsion and M1 bending. |
| UI-007 | P1 usability | Group 3 Ctrl+S triggers the shared Load PNG action while Save Project has no conventional shortcut. Source and menu agree. Two competing Ctrl+S handlers were absent. | Assign Ctrl+S/Shift+S to Save Project/Save As and Ctrl+Alt+P/Shift+P to image output. Test Qt dispatch and revise Help. |
| PUB-001 | Investigation | Use an existing companion, fail a staging writer, or inject a race on the second final destination. Group 3 preflight and exclusive publication have different purposes. | Retained the verified publication architecture and added failure-during-publication coverage. Multi-file publication includes best-effort rollback of owned files. It does not establish filesystem transaction semantics. |
| PST-001–010 | P2 publication | Existing generator uses a Phase 8 capture, counts and selected hardcoded numbers, legacy GUI samples, stale page references and ambiguous workflow order. | Use current application capture, structured report/run evidence, independent CSV, actual discovery suite count, source inventory, clearer formulas and explicit verification lineage. Verify A1 PDF and PNG visually and programmatically. |
| PST candidate raster resolution | Rejected defect | A lower-resolution uploaded preview does not establish local raster generation failure. | Verify the generated PNG dimensions and DPI directly. |

Cross-renderer isolation, dedicated Model-tab image export, print approval and broader human acceptance remain deferred. The original and historical academic files remain available from Git and the protected archive.
