# STRUX bug audit

2026-11-30. Audited the active Windows checkout on branch `hmm`, local ref
`806e9ad4a2f10573433fe5d54ac60f19cb3cf7cd`. Git CLI and a local Graphify
graph were unavailable. The review covered the latest workspace, renderer,
settings, project save, shutdown, launcher resource, and poster paths.

| Reproduced issue | Correction |
| --- | --- |
| A selected member still appeared after analytical members were hidden. | Both renderers suppress the selection drawing while the layer is hidden and retain the selected member ID. |
| Architectural mode always drew shaded members even when Wireframe was selected. The Loads OpenGL renderer also shared the presentation's mesh settings. | Architectural mode honors its own display setting. The Loads renderer uses the same settings for its style, colors, and mesh inputs. |
| Closing a settings dialog via the window controls could retain a preview. | Rejecting Model or Results settings rolls back a preview. Apply still commits it. |
| Save As let an unavailable project metadata error escape its error handler. | Save As checks the active project and reports the error before opening a file chooser. |
| Qt cleanup ran deferred camera callbacks against deleted scrollbars. Matplotlib also retained hidden window managers for embedded load figures. | Deferred callbacks belong to their viewports. Embedded load figures use the existing Qt canvas without a pyplot window manager. The two offscreen regression tests explicitly dispose their windows. |

## Evidence

- The original offscreen shutdown replay reported two passing tests, then
  Windows access violation `0xC0000005`. Explicit cleanup exposed the
  deleted-scrollbar callbacks and the stale Matplotlib toolbar in the
  figure registry. After the app fixes, the explicit cleanup probe passed
  without either error. The updated focused regressions then ran twice
  with ordinary unittest invocation and exited with code zero both times.
- Native Windows replay exercised the two OpenGL presentations and
  hide/show of an already-selected analytical member. It confirmed that
  the selection ID and camera remained stable. The native reference
  launch and disposable `.strx` save and reopen probes passed and exited
  normally. Their chooser responses were supplied by the probe.
- The six reference CSV SHA-256 hashes matched the earlier STRUX checks.
  The preserved partial release ZIP and the final poster PDF and PNG
  matched their prior hashes.
- `.venv\Scripts\python.exe -B solver_benchmarks.py` passed all 548
  independent response checks. The embedded-icon probe matched all seven
  images in `STRUX.exe` against the ICO byte for byte.
- The final cumulative run used
  `.venv\Scripts\python.exe -B -X faulthandler -m unittest discover -s . -p 'test*.py' -v`.
  All 288 tests passed in 231.626 seconds. After printing `OK`, the aggregate
  offscreen process still exited with Windows access violation `0xC0000005`.
  Faulthandler had no Python frame or available C stack, and the Application
  log query returned no matching error event. The aggregate shutdown fault
  remains unresolved. The native replays and the two-test shutdown replays
  both exited normally. See `.test-tmp/strux-audit-final-verified.log`.

## A1 poster permission follow-up

Both final poster files had protected Windows ACLs carried over from a
private temporary directory. The poster directory itself granted Franc
access. Restored folder permission inheritance on the final PNG and PDF
with `icacls /reset` on those two files. Both SHA-256 hashes matched the
prior publication after repair.

The generator and Save As replacement now stage files next to the
destination so they inherit its permissions before publication. Open
distinguishes file-read failures from viewer-launch failures. Ten focused
poster and report tests passed. Generated and replaced both scratch
exports, verified their inherited permissions, and checked that staging
left no extra files. A read-only replay under the interactive Windows
account read both scratch exports and passed both bundled Open actions to
a mocked viewer, with no warning. It verified the app's file access and
handoff paths.

## OpenGL Loads redraw regression

On 2026-11-30, the Loads redraw referenced an undefined `system` when
updating the OpenGL scene. The same active unit system now feeds the
Matplotlib figure and OpenGL scene. The renderer selector remains in Model
View Settings and is available through Ctrl+M.

The isolated Windows Qt check opened valid OpenGL contexts in Loads and
Model, switched English and Metric with OpenGL active, and injected a
controlled runtime failure to verify both views returned to Matplotlib.
`python -B -m unittest test_phase_8_renderer test_phase4_load_audit -q`
passed all seven tests before the new unit propagation regression was added.
The new regression then passed independently. It exercises both settings
through the normal unit-change and redraw methods and asserts that neither
mode calls the fallback.
