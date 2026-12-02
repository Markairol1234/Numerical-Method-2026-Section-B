# Live demonstration guide

**Forth Bridge Structural Analysis Software**\
Roallos, Gene Lowelle / Lopez, Francine Joy\
Technological University of the Philippines – Manila\
Bachelor of Science in Civil Engineering · BSCE - 3D\
Numerical Method Solutions\
Professor: Mark Airol B. Escranda

Use the [installation guide](../../INSTALLATION_GUIDE.md) and [illustrated manual](../user_manual/Forth_Bridge_User_Manual.pdf).
Prepare one fresh project destination and two fresh export folders. Keep the
accepted bridge read-only during the defense. Open the app using the prepared
Windows environment. When possible, assign one presenter to drive and one to
explain the checks.

## Concise demonstration | about 8–10 minutes

| Time | Live action | Expected evidence |
|---|---|---|
| 0:00–1:15 | Open bundled model_data with File > Open Project. Show Model Explorer and Properties. Rotate, pan and use View > Zoom Extents. Show visible context in the structural drawing preview or use the context visualization on the poster. | 861 nodes, 2,008 members, 16 supports, 14 sections. Dashed context is display-only. |
| 1:15–2:00 | Inspect one member, its assigned section and material, a support record, and the Loads/Combinations workspaces. | Show C1, C2/C3 and C9, then the configured and executed combination distinction. Explain provisional load factors. |
| 2:00–3:45 | Run Home > Run Analysis. In Results choose C1, compare N860 FY and N143 UY, and show the deformed view and an M1 moment diagram. | At reference settings, +44,928 kN global FY, −0.32545 m global UY and approximately +221.8 kN·m positive M1 Mz near station 11.803 m. Visual deformation has an amplification factor. |
| 3:45–5:30 | Use File > Save As into a fresh folder and open that copy. Change Deck dead from 5 to 6 kN/m. Show the stale state, rerun, and inspect C2. | Show the updated input and C2 global vertical resultant. At identical reference geometry 8,901 m of applied deck-member line loading gives about −53,406 kN, compared with −44,505 kN before the change. |
| 5:30–7:00 | Export the current calculation report to a fresh folder. Select C2 in Results, then choose Current executed scenario and only the required sections for the demonstration. Use Drawing > Structural Drawings to save the drawing set PDF. | Check project path, revised analysis identity, load companion CSVs and five vector sheets. Review actual fresh files after publication. |
| 7:00–9:00 | In Validation select Re-run benchmarks and explain the cantilever. | +10 kN tip force on a 4 m cantilever, PL³/(3EIz) gives about +8.888889 mm. Show pass and explain idealized-solver versus historical-bridge validation. |

Timing is an estimate. If a full report reduction would exceed the slot,
deselect Governing force envelopes and Selected members for the live report.
Use the bounded bridge copy with its revised inputs during regeneration.
After the demo, retain evidence in its own folder.

## Extended demonstration | about 12–16 minutes

After showing the basic workflow, add the following checks.

1. Toggle analytical members and visual context in Structural Drawings.
   Show S-01 and S-05. Open a support and compare its actual UX/UY/UZ flags.
2. Use Results > Result Envelopes and select an executed basic scope. Read a
   signed extrema row with its member, location, side and scenario. A different
   component can have a different governor.
3. Double-click M1 in Model or open its Member Detail Report. Select C1,
   scroll the eight plots, check Scenario Stations, then mark Add to Full
   Report before exporting an appendix where time allows.
4. Open Material Take-Off, filter a section group, inspect member allocation
   and show C1 weight reconciliation. The nominal reference total is
   427,546.620 kN.
5. Review the technical defense notes. Explain what GEO-001 records, which
   assumptions still require instructor review, and why resistance or
   utilization is unavailable.

## Time-limited fallback

Clearly identify the [52-page report](../../verification/phase10_5_report_samples/Academic-Calculation-Report.pdf),
[vector set](../../verification/phase10_5_label_correction/Drawing-Set.pdf),
and [validation report](../validation/Forth_Bridge_Validation_Report.pdf) as
precomputed evidence. Keep the highest priority live checks in order: edit
a disposable copy, rerun it, inspect the changed result, regenerate an
appropriate output, and reproduce a benchmark. If a live check cannot be
completed, say which step remains pending and show the corresponding
recorded evidence with its revision.

## Short route | about 3–5 minutes

1. Open the bundled reference, show its inventory and run the reference scenarios.
2. Show C1 reaction, displacement, and M1 local bending. Open Numerical Method Information and show the reduced system size.
3. Open Independent Benchmarks, run the suite if time allows, and show the cantilever walkthrough and the independent reference.
4. Use the poster and recorded report for any unfinished live steps. Close the application normally and confirm it has exited.

If OpenGL is unavailable, use Matplotlib. Use local PDFs and CSVs if the classroom network is unavailable. Keep a prepared disposable project and fresh export folder ready. Label cached images and precomputed values with their source revision.

Open the prepared poster directly from **Commands > Publication > A1 Academic Poster**. For a separate presentation copy use **Save Poster As…**. [Controls and poster access](../VIEWPORT_NAVIGATION.md)
