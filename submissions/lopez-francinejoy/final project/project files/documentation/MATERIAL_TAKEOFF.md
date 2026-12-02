# Analytical material take-off

Open **Results → Material Take-Off**. The database supplies one record per structural member. A row's length is the three-dimensional distance between its connected nodes. Volume is length × assigned section area. Weight in kN is volume × assigned nominal material unit weight in kN/m³. Dividing weight in newtons by 9.80665 m/s² gives derived mass in kg, following the existing cross-check convention. Neither shading radii nor apparent viewport dimensions enter the calculation.

Material and section groups use stable IDs. Material and section filters and the member-ID search apply to the detail, group and subtotal tabs. The totals tab shows both whole-project and visible totals. Sort by a column header or select rows and copy them with headers. **Show group members** drills down. **Select in model** highlights the contributing members in the Model viewport. The first member anchors Properties, Explorer and the linked spreadsheets.

Missing or nonpositive inputs produce an unavailable field and a diagnostic. Aggregation counts the unavailable rows and marks incomplete totals as partial. The validated project loader can reject malformed databases before individual rows are available. Report that diagnostic and correct the database through the existing editor. The report can read a valid newly saved database without analysis. Reopen the running project before reconciling an edited database against its C1 configuration.

The C1 comparison uses the magnitude of the active generator factor times the solver's structural self-weight. It compares analytical member weights only. A nonunit factor deliberately scales the C1 magnitude. Visual context, foundations, connections, rivets, coats, waste and fabrication allowances are excluded.

Grouped CSV, detailed CSV and summary PDF export the visible scope. Filter terms and revision identifiers accompany the CSVs. The PDF shows the entire project total alongside the visible subtotal. Select a fresh file name for each export.

Phase 10 can call `member_reporting.takeoff(window)` to obtain per-member records, material-section groups, material subtotals, project totals, scope and reconciliation. Use `grouped(rows)` and `totals(rows)` for a selected subset. The quantities describe the academic model.

