# Phase 1 automated GUI and reporting verification

A controlled Windows QApplication run uses temporary Qt settings. It validates the displayed member section and material, the support flag descriptions, both renderers, six input controls, result tables, and a save to a temporary project. The GUI assignment interaction was driven with simulated selector responses. The reopen request was checked without launching a second interactive window in that probe. Separate-process database loading and isolation were covered by the automated cantilever test.

```text
Platform, Qt, visible: windows 6.10.2 True
Tabs: ['Loads', 'Validation', 'Combinations', 'Results', 'Model']
Default renderer: Matplotlib
Renderer options: ['Matplotlib', 'OpenGL']
Support and assigned section/material details verified
Model Data menu: ['Model Data']
Loads QtAgg axes: 1
Model Matplotlib axes: 2
Tuple and QRect projection matrices match
OpenGL paint: 1466x725 framebuffer, 29 sampled colors, 1 bridge render items
GL version, GPU, error: b'4.6.0 - Build 32.0.101.6733' b'Intel(R) UHD Graphics' 0
Six GUI inputs analyzed: {'deck_dead_kNm': 8.0, 'railway_live_kNm': 4.5, 'point_total_kN': 30.0, 'cf_wind': 1.5, 'cs': 0.2, 'self_weight_factor': -0.5}
GUI edited analysis: Results for: BRIDGE SELF-WEIGHT deck dead kN/m: 8.0
OpenGL framebuffer after resize: 921 634
Renderer switched back to Matplotlib; redraw passed
Results table rows: 16 2008
GUI assignment persisted to temporary project, requested reopen, and invalidated prior results
Solving Dead, Live, and Wind cases...
Wrote temporary calculation PDF (4 pages)
Calculation PDF rendered to temporary destination: 71601 bytes
Clean shutdown: window closed
Python warnings: []
Qt messages: []
Dialogs: []
Unhandled callbacks: []
Elapsed seconds: 15.784
```

The standalone report generation check ran the 26 standard combinations in a temporary output directory, verified all 2,008 exported assignments and 14 catalog J values, and checked support flags and preservation of the maintained guide.

```text
Nodes/members/supports: 861/2008/16
Solver-axis bounds: X [0.000, 1457.200] m; Y [0.000, 107.000] m; Z [-18.960, 18.960] m
Self-weight total: 427546.619720 kN
Case 1 max displacement: 0.325539479 m
Equilibrium errors (kN), cases 1-9:
  1: 1.57160684e-09
  2: 9.4587449e-11
  3: 2.40106601e-10
  4: 4.97379915e-14
  5: 4.82032192e-11
  6: 1.13541319e-08
  7: 2.16914486e-10
  8: 2.52039172e-08
  9: 4.86124918e-10
Solving Dead, Live, and Wind cases...
Wrote temporary calculation PDF (4 pages)
Calculation report saved under temporary export directory.
Report exports verified: 2008 assignments, 14 catalog J values, live support flags; existing guide was preserved.
```

Manual verification remains pending. Follow the existing renderer checklist, then open a copied database folder, select a support and a member, change one assignment using the Model Data menu, and confirm the reopened project clears the results and displays the saved assignment. Repeat after a valid restraint or catalog CSV edit.
