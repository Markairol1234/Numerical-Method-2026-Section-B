# STRUX interface refinement

The local branch `strux-targeted-corrective-audit` started this pass at
`0f6982cf711a50299f6dfa3ab6d808a323a335a6`. Launch through the existing
**STRUX - Francine 1f8410b** desktop shortcut. The checked-out code lives in
`C:/Projects/Forth_Bridge_Francine_1f8410b`.

| Requirement | Cause and correction |
|---|---|
| UI-01 | Node markers had a fixed size. Model and Loads markers now use bounded camera-relative sizing. OpenGL updates the existing scatter item's size when the camera paints. Matplotlib updates the existing scatter artist when the zoom or fit changes. Results has plots and tables without a separate interactive bridge camera. |
| UI-02 | The single-row ribbon assigned every command 100 logical pixels. Width now follows the widest line in each label, including room for menus. Single-row scrolling and the 4-pixel Model toolbar gap remain. |
| UI-03 | The unit selector occupied status-bar space. Quick Access now places the same selector after Commands. It uses the existing conversion handler and persists the chosen system in workspace settings. |
| UI-04 | Member selection shared the olive node indicator color. Single selected members now use #D98A40 in both renderers. Group and node selections retain their prior styles. |
| UI-05 | Default model nodes used orange. Their color is #64849A. Support geometry and selected nodes retain their original colors. |
| UI-06 | The main load editor exposed raw JSON although STRUX already had validated load assignments and an execution model. Four tabs expose generated and manual cases, reuse assignment editing, allow user factors by case, and select default or explicit execution. The existing project validator commits the draft on Validate and Apply. Cancel leaves it untouched. JSON is no longer required in this dialog. |

At 125% effective scaling with an identical 1450 × 844 logical window,
ribbon height was 135 pixels before and after. The combined widths of the
52 command buttons fell from 5,200 to 4,354 pixels. Individual widths
changed from 100 to 58–106 to fit the labels. The Model stack grew from
1083 × 356 to 1083 × 368 pixels. The controlled layout probe opened Light
and Dark at 100%, 125%, 150%, and 200% effective scale.

OpenGL distance, fit, and close readings were 2.68, 4.13, and 8.03 device
pixels at 125%. Matplotlib at fit and 2× measured 5.40 and 10.79 square
points. Its existing minimum zoom is Fit. The marker range is bounded
to 1.5–8 logical pixels. The captures show selected M1 and default markers
with nodes enabled or disabled. Hardware gestures and visual acceptance on
the user's displays remain human checks.

The solver, recovery, model input tables, generated load definitions,
combination factors, dependency pins, reports, and accepted academic assets
were preserved. The independent benchmark rerun matched the baseline CSV
byte for byte across 548 checks. The native reference solve passed all 35
equilibrium checks. The historical numerical comparisons were not rerun.

[Layout measurements](strux_refinement/layout.txt) ·
[Before](strux_refinement/STRUX-refine-layout-before-Light.png) ·
[After](strux_refinement/STRUX-refine-layout-after-Light.png) ·
[OpenGL distant](strux_refinement/STRUX-refine-OpenGL-distant.png) ·
[Matplotlib close](strux_refinement/STRUX-refine-Matplotlib-close.png) ·
[Native replay](strux_refinement/native.txt) ·
[Regression log](strux_refinement/regression.txt)

Academic assessment still depends on verified engineering inputs and
instructor approval. Existing Not evaluated results retain their meaning.

The native workflow opened Modify’s structured editor, cancelled an
untouched draft, then applied an in-memory trial. Applied case 100 had
an independently checked global FY of −3 kN. Explicit selection ran
combination 101 only, and its equilibrium passed. Applying the draft
invalidated prior results. The trial was discarded on close; the
separate persistence regression saved and reopened a disposable
configuration containing all four supported load kinds.

Quick Access unit switching preserved base-unit parameters and current
results before and after analysis. The saved unit preference restored
in a new STRUX window. The existing shortcut still targets
`C:/Projects/Forth_Bridge_Francine_1f8410b/bridge_app.py` via the existing
isolated Python environment.

[Structured editor](strux_refinement/STRUX-refine-loads-0.png) ·
[Manual assignment draft](strux_refinement/STRUX-refine-manual-draft.png) ·
[Combination draft](strux_refinement/STRUX-refine-combination-draft.png)

A development regression run detected a parentless stand-alone load
sheet incompatibility and a pre-relocation toolbar assertion. The
stand-alone interface was restored and the toolbar regression now
asserts the positions of both the Commands and units widgets.

Final discovery passed 434 tests in 195.335 seconds with zero failures,
errors, or skips. All three verified release archives matched their
previous SHA-256 records. The older checkout still points to c6316c1.
