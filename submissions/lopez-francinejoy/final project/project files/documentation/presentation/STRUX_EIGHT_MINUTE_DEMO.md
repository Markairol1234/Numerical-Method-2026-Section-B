# STRUX Eight-Minute Live Demo

Open the [spoken script](STRUX_EIGHT_MINUTE_SCRIPT.md), reference project,
and prepared PDF evidence before presenting. Use Metric units.

| Time | What to Say | What to Click | Expected Screen | Key Point |
| --- | --- | --- | --- | --- |
| 0:00–0:40 | Introduce the team and objective. | Launch STRUX. Use **File → Open Project** if needed. | Reference project. | Keep the bundled project unchanged. |
| 0:40–1:25 | Explain inventory and presentation modes. | **Model**, then **View → Architectural** and **Structural**. | Both presentations of the bridge. | Visual context is display-only. |
| 1:25–2:20 | Explain nodes, members and section properties. | Search **M1** in **Model Explorer**, press Enter, and show **Properties**. Open **Reference Libraries** if time permits. | M1 and material or section reference. | Source category and material grade are distinct. |
| 2:20–3:10 | Describe restraints, basic cases and combinations. | **Loads → C1**, then **Combinations**. | Self-weight and configured combinations. | Identify provisional inputs. |
| 3:10–4:20 | Explain stiffness, restraints and solution recovery. | **Home → Run Analysis**, then wait for Validation. | Solved case statuses. | Explain the method during the solve. |
| 4:20–5:35 | Explain reactions, forces and displacement. | **Results → Support Reactions → Maximum Member Forces**. Select a row and open **Force Diagrams**. | Scenario and selected member diagrams. | Reaction directions are global and member actions are local. |
| 5:35–6:30 | Explain station, axes and academic assessment. | **Results** ribbon → **Member Detail Report**. Select M1 and C1, then show **Report Overview** and **Scenario Stations**. | Axis matrix and signed forces. | Unity depends on verified resistance. |
| 6:30–7:15 | Show quantity reconciliation and export actions. | **Results** ribbon → **Material Take-Off → Totals and Reconciliation → C1 Reconciliation**. Point to **Publish Report**, **Results CSV**, or **Structural Drawings**. | Weight comparison and export routes. | Use prepared output to stay on time. |
| 7:15–8:00 | Close with evidence and remaining limits. | **Validation → Benchmarks**, then the prepared poster. | Benchmark results and poster. | Numerical verification and engineering acceptance are separate. |

If analysis is still running at 4:20, show the prepared
[calculation report](../strux-stage2/Forth%20Bridge%20Calculation%20Report.pdf)
and [C1 result image](../strux-stage2/C1%20Deformation%20and%20Reactions.png).
Identify them as evidence from an earlier verified run. If an export is
slow, use the [vector drawings](../strux-stage2/Forth%20Bridge%20Structural%20Drawings.pdf)
and [A1 poster](../poster/final/STRUX_Forth_Bridge_A1_Final.pdf).

## Likely Questions

| Question | Answer |
| --- | --- |
| Why a 3D frame? | It represents connectivity, translations and rotations in three dimensions, with axial, shear, bending and torsional responses under the declared idealization. |
| How was the solver checked? | We compared independent fixtures against known results and checked equilibrium for the reference run. |
| What does negative axial force mean? | Under the displayed sign convention it indicates compression. Member Detail shows the local axes and station origin. |
| Can you give a historical bridge unity ratio? | That requires a verified resistance model, qualified inputs and an applicable limit state. We can show recovered demand and academic applicability. |
| Why reconcile take-off with C1? | It checks consistency between nominal quantities and modeled self-weight. Physical dimensions require separate evidence. |
| What can you export? | Calculation PDF, result CSVs, vector drawings and the prepared A1 poster formats. |

## Rehearsal Checklist

- [ ] Extract to a fresh folder and open STRUX on the receiving machine.
- [ ] Check the model, Metric units, renderer, and display space.
- [ ] Rehearse with a timer and agree who speaks and who operates STRUX.
- [ ] Open both poster formats and inspect the A1 print proof if available.
- [ ] Confirm team credits and contributions.
- [ ] Have a fresh export folder and the prepared fallback visuals ready.
