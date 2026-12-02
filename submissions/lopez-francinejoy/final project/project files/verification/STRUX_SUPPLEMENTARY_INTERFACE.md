# STRUX supplementary interface corrections

Baseline: 6729fc617dba3d50dfd09374e4547908e99fc384.
Branch: strux-targeted-corrective-audit.

| ID | Cause and correction |
|---|---|
| UI-07 | The ribbon always reserved horizontal scrollbar height, including when every command fit. The ribbon now shares one height across tabs and reserves scrollbar space only when the window is too narrow for a command page. Reduced the workspace top inset. |
| UI-08 | The unit combo used its independent size hint. Quick Access now uses the same dimensions for Commands and Engineering Units, with room for the existing unit names. No conversion or persistence handler changed. |
| UI-09 | The prior node selection overlay used olive and a fixed size. Selected nodes now use the existing amber member constant and follow the adaptive marker diameter with a 1.5× emphasis. Deselection removes the overlay and leaves the slate-blue default layer. |
| UI-10 | The Python launcher shortcut had an empty icon location. It now refers to the official seven-size strux-icon.ico. The existing Qt app and window icon configuration and pre-window Windows app identity already use STRUX branding. The shortcut target, arguments and working directory were verified unchanged. |

At 1450 × 844 logical pixels and 125% effective scaling, ribbon height
changed from 132 to 118, the caption-to-workspace gap from 30 to 11,
and usable Model viewer height from 398 to 417. Commands and units
changed from 75 × 23 and 119 × 24 to matching 119 × 24. The measured
gap includes the workspace frame and native Qt spacing.

Controlled Windows replay cycled seven ribbon and five workspace tabs,
verified selected-node color, resizing with zoom, and deselection in
Light OpenGL and Dark Matplotlib. The existing shortcut launched STRUX
and closed normally. Windows returned native small and large window icon
handles. Desktop/taskbar appearance and pinned icon caching remain
human visual checks.

[OpenGL capture](strux_supplement/STRUX-supplement-OpenGL.png) ·
[Matplotlib capture](strux_supplement/STRUX-supplement-Matplotlib.png) ·
[Native replay](strux_supplement/STRUX-supplement-native.txt)

The DPI probe checked every ribbon page at 100%, 125%, 150%, and 200%
in Light and Dark, including a 980-logical-pixel window. Paired dropdowns
matched at every scale. Ribbon height stayed constant across tabs within
each theme. At reduced widths the extra 14 pixels are reserved for
accessible horizontal scrolling. The shortcut was reopened and the
native Windows icon handle was verified again before normal process exit 0.

[Earlier layout](strux_refinement/STRUX-refine-layout-after-Light.png) ·
[DPI and narrow-width observations](strux_supplement/dpi.txt)

The two strengthened focused tests passed. Analytical source, input
tables, dependency pins, project load configuration, assessment methods,
and accepted academic deliverables remain identical to the baseline.

The cumulative suite passed 434 tests in 205.767 seconds with zero
failures, errors, or skips. Prior numerical evidence remains applicable
because the analytical sources and inputs were unchanged.
[Full test log](strux_supplement/regression.txt)
