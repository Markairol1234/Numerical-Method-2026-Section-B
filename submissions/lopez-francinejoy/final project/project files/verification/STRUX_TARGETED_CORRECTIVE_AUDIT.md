# STRUX targeted corrective audit

Starting revision: `1f8410b07cecfca23bc276203b33eaa720045e13` in
`C:/Projects/Forth_Bridge_Francine_1f8410b`. The starting checkout was clean
and detached. Corrective branch: `strux-targeted-corrective-audit`.

| Finding | Correction and evidence |
|---|---|
| RIB-01 · Ribbon used a fixed two-row command grid. | Each of the seven command pages uses one row, retains its command groups and scrolls horizontally at narrow widths. File remains a menu. The focused regression covers all groups and checks access to the final command through the scroll area. |
| VIEW-01 · Default toolbar margins and spacing left unused vertical room. | Reduced the Model layout gap from 6 to 4 logical pixels and toolbar vertical padding from 5 to 2 pixels per edge. At the same 1450 × 850 Windows window size ribbon height changed from 182 to 132, and the Model view stack grew from 314 to 391 logical pixels. [Capture](strux_corrective/STRUX-ribbon-after.png) |
| NODE-01 · Very small depth-tested OpenGL markers and depth-sorted Matplotlib markers could be obscured by framing. | Use contrasting node markers. OpenGL paints the explicit marker layer above member geometry. Matplotlib gives the visible marker layer explicit draw priority. Marker visibility remains controlled by the existing Nodes action. Both renderers toggled on and off during native replay. [OpenGL](strux_corrective/STRUX-nodes-OpenGL.png) · [Matplotlib](strux_corrective/STRUX-nodes-Matplotlib.png) |
| ED-01 · Fine drafting intervals could generate crowded labels; plane-only views lacked an explanation. | Adaptive tick density is independent of grid snapping. The preview explains the active drafting slice. XY, XZ and YZ continue to show only entities on the selected plane. 3D and all three slice modes opened in the native replay. |
| ASM-01 · Member Detail flattened different reference and method states to the same generic wording. | Display the category's actual audit status and method status. Its signed demand and missing inputs remain visible. `Not evaluated` remains the outcome for the unverified bridge. The separate academic axial-tension example does not establish resistance for this historical bridge. |

The native replay opened the five Model Data categories with 861, 16, 14,
2,008 and one rows respectively. The bundled model ran 35/35 equilibrium
checks. M1 Member Detail opened and normal Qt process exit returned 0.
The independent suite passed 548 response checks. Solver, recovery, reference
input tables, assessment calculations and dependency pins match the starting
revision. No reports or academic assets were regenerated.

The software evidence does not establish historical restraint or section details,
slenderness, connections, applicable provisions, verified design resistance,
or instructor approval. Physical touchpad and mouse behavior, all display modes,
and a complete human command-by-command audit remain outside the evidence above.

Launch from the existing STRUX desktop shortcut linked to this checkout.

The Windows layout replay exercised Light and Dark at effective DPR 1.0,
1.25, 1.5 and 2.0, and invoked fullscreen and Model pop-out. At reduced width
the focused ribbon regression verified access to overflow commands. A
disposable project saved and reopened a +21°C setting and passed database
validation without blockers or warnings. A second native reference run
exported a PDF into a temporary folder and shut down normally.

The final Python 3.14.7 / PyQt6 6.10.2 discovery run passed 432 tests in
213.527 seconds with zero failures, errors, or skips.
[Regression log](strux_corrective/STRUX-regression.txt)
