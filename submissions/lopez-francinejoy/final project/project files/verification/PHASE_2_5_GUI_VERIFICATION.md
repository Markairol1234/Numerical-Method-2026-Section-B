# Controlled Windows GUI and report verification

Automated Qt probes used copied inputs and temporary settings. The database reopen was observed as an action request. Matplotlib and OpenGL were exercised on the Windows graphics context. The temporary calculation PDF was also parsed for both J headings, the active basis and the physical-validation disclosure. The standalone and GUI CSVs were inspected. The updated two-page benchmark PDF was rendered and visually inspected.

```text
Platform, Qt, visible: windows 6.10.2 True
Tabs: ['Loads', 'Validation', 'Combinations', 'Results', 'Model']
Default renderer: Matplotlib
Renderer options: ['Matplotlib', 'OpenGL']
Support, material, section and catalog/effective J disclosures verified
Model Data menu: ['Model Data']
Loads QtAgg axes: 1
Model Matplotlib axes: 2
Tuple and QRect projection matrices match
OpenGL paint: 1466x725 framebuffer, 29 sampled colors, 1 bridge render items
GL version, GPU, error: b'4.6.0 - Build 32.0.101.6733' b'Intel(R) UHD Graphics' 0
Six GUI inputs analyzed: {'deck_dead_kNm': 8.0, 'railway_live_kNm': 4.5, 'point_total_kN': 30.0, 'cf_wind': 1.5, 'cs': 0.2, 'self_weight_factor': -0.5}
GUI edited analysis: Results for: BRIDGE SELF-WEIGHT deck dead kN/m: 8.0
OpenGL framebuffer after resize: 921 606
Renderer switched back to Matplotlib; redraw passed
Results table rows: 16 2008
GUI result CSV layout preserved; companion torsion CSV records the used convention
GUI assignment persisted to temporary project, requested reopen, and invalidated prior results
Solving Dead, Live, and Wind cases...
Wrote temporary calculation PDF (5 pages)
Calculation PDF rendered to temporary destination: 78351 bytes
Invalid model diagnostic shown and previous displayed analysis invalidated
Clean shutdown: window closed
Python warnings: []
Qt messages: []
Dialogs: []
Unhandled callbacks: []
Elapsed seconds: 17.38

Standalone report generation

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
Wrote temporary calculation PDF (5 pages)
Calculation report saved to temporary output.
Inspected temporary PDF, analysis text, unchanged catalog CSV schema, and 14 companion records.
```

Manual verification remains pending. Follow the renderer checklist, open a copied model, inspect member torsion labels, export results and inspect its companion .torsion.csv, and reopen after an assignment change. No actual manual interaction was performed.
