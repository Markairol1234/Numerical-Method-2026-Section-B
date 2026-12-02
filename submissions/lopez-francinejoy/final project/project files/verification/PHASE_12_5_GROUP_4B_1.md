# Phase 12.5 Group 4B.1 supplementary acceptance

Starting checkpoint `614b3796d10d708a175e0ae8a2a5f7fd0fa6c10b` on
`phase-12-5-final-enhancement-and-academic-closeout`. This supplement retains
the prior 19 original milestones and 14 technical checkpoints.

| Finding | Reproduction, cause and correction | Evidence and disposition |
|---|---|---|
| 4B.1-PUB-01 · P2 | Commands > Publication offered no reference poster route. Add one QAction submenu to the existing publication interface. Open the two accepted assets through Qt's local desktop service. Stage and verify byte copies, protect bundled and recovered originals, and confirm ordinary replacement. | Controlled routing, save, cancellation, missing/inaccessible source handling, protected destinations, and byte comparisons. [Menu capture](phase12_5/Group4B1-Poster-Menu.png) |
| 4B.1-NAV-01 · P1 | Send a wheel event with a 30-unit vertical pixel delta and a zero angle delta. OpenGL previously requested a factor of 1. Apply pixel fallback and cap unusually large input increments. | Synthetic Qt pixel-delta movement changes camera zoom in both renderers. Physical device and driver gestures require human testing. |
| 4B.1-NAV-02 · P1 | Press and release far apart without an intervening move. OpenGL previously used only the move-time flag and entered picking. Classify release displacement and apply any remaining movement. Clear interrupted drag state on lost capture, focus, or visibility for both canvas types. | Independent event tests and native camera comparisons cover rotation, panning, scroll, fit, interruption and selection. Ordinary Matplotlib panning is bounded by available scroll range. |
| 4B.1-UI-01 · P2 | Inspect the existing editor contrast and the viewport help hint. The previous common hint advertised pinch in both renderers even though only Matplotlib subscribes to the Qt pinch gesture. Label the shared vertical scroll control. | Model Editor retains alternating row presentation and the CSV-coordinate preview. Current editor checks cover effective Qt scales of 100%, 125%, 150%, and 200%. Device-specific display acceptance remains pending. [Editor capture](phase12_5/Group4B1-Editor.png) |
| 4B.1-UI-02 · P2 | At 100% scaling, the Sections spreadsheet ellipsized BOTTOM_TRANSVERSE and other reference identifiers. The prior width used the header only. Size core identifier and name columns to their contents, capped for very long project values. Preserve resizing, horizontal scrolling, and full-value tooltips. | [Before](phase12_5/Group4B1-Editor-Before.png) and [after](phase12_5/Group4B1-Editor.png). The native replay checks the reference section names against the rendered column width. |
| 4B.1-LIFE-01 · P0 when reproduced | Check closure after solution and while the project has unsaved edits. Group 4B's shutdown guard remains in place. | Controlled process exit, dirty Cancel and Discard, modeless result spreadsheet, pending close during analysis, and cancelled benchmark process checks. Human shutdown on the usual hardware remains pending. |

- **A–C:** [Native replay](phase12_5/Group4B1-Windows-Final.txt), [shutdown matrix](phase12_5/Group4B1-Lifecycle.txt), [four Qt scales](phase12_5/Group4B1-DPI.txt), [table palette audit](phase12_5/Group4B1-Table-Audit.txt) and [supported controls](../documentation/VIEWPORT_NAVIGATION.md).
- **D:** The accepted A1 poster, academic metadata, manual, calculations,
  drawings and validation assets retain their Group 4B bytes. Professor
  Mark Airol B. Escranda is identified in the accepted academic materials.
  [Submission index](../FINAL_SUBMISSION_INDEX.md)
- **E:** [Cumulative regression](phase12_5/Group4B1-Regression-Final.txt). The solver,
  recovery, model inputs and requirement pins stay at the accepted baseline.
  The accepted 548 independent comparisons and 23,305,785 exact recovery comparisons remain
  the numerical baseline. The Windows palette replay also exercised the installed benchmark walkthrough. The current native run records all 35 default
  equilibrium checks.
- **F:** Final archive, extraction, launcher, checksums and actual package
  smoke evidence are identified by the adjacent release receipt.

[GEO-001 and engineering limitations](PHASE_12_5_FINAL_ACCEPTANCE.md) and
[remaining physical-device, print, contribution and rehearsal checks](../FINAL_USER_ACCEPTANCE_CHECKLIST.md)
remain separately tracked. [Protected file hashes](phase12_5/Group4B1-Protected.txt)

The diagnostic palette audit covers active text, base, alternate, selection and
selection text colors. The four-scale replay uses Qt effective scaling.
Physical pointer devices, monitor configurations, hover/inactive rendering
on the user's computer and the desktop viewer's rendering are human checks.

The four added tests also passed after an explicit skip condition was added
for the two OpenGL tests on installations without the optional renderer.
