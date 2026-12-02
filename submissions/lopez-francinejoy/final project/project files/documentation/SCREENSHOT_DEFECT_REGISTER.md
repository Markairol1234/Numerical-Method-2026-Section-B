# Screenshot defect register

The Phase 7 corrective and supplementary requests supply the issue descriptions. Original user screenshot file paths are unavailable in this checkout. References below use only captured repository evidence. The [master corrective reference](phase_instructions/MASTER_CORRECTIVE_REQUIREMENTS.md) is preserved verbatim. The task tracker assigns unresolved work through Phase 12.

All entries are assigned to Phase 7 unless a limitation explicitly names Phase 8. Severity also sets corrective priority. SD01–SD10 and SD19 use project_editor_dialog.py and bridge_app.py. SD12–SD16 use bridge_app.py. SD17–SD20 use structural_workspace.py or the editor geometry. SD21–SD26 retain the existing ribbon and shared actions. SD27–SD28 use project_editor_dialog.py. SD11 is tracked in UI_FUNCTION_MIGRATION_MAP.md.

Automation is recorded in PHASE_7_CORRECTIVE_VERIFIED_TESTS.txt, including the targeted routing and sort test. Controlled native evidence is in PHASE_7_CORRECTIVE_FINAL_QT_*.txt and PHASE_7_CORRECTIVE_SELECTED_RESULTS.txt. Standard-scale after captures are linked below. Earlier evidence includes the Phase 7 bounded and enhancement capture sets. Acceptance remains partial where a check is outstanding.

| ID | Reported issue | Severity | Cause or reproduction | Correction or required action | After capture | Status |
| --- | --- | --- | --- | --- | --- | --- |
| SD01 | Members cannot open | High | Editor opened correct table at 100%; width exceeded 200% display | Compact editor; verified 2,008 rows at four scales | [Members](../verification/phase7_corrective_captures/1-Members.png) | Verified in controlled Qt |
| SD02 | Other categories inaccessible | High | Mixed modal and nonmodal paths; no wrong dataset reproduced | Reuse same live editor; five structural routes checked | [Sections](../verification/phase7_corrective_captures/1-Sections.png) | Verified for structural sheets |
| SD03 | Incorrect command routing | High | Baseline Members route matched; user failure not fully reproduced | Reopen and switch by named category | [Members](../verification/phase7_corrective_captures/1-Members.png) | Partial across legacy commands |
| SD04 | Node/member sort order | High | Proxy compared displayed CSV strings | Typed numeric sort; preserve source row and original value | [Nodes](../verification/phase7_corrective_captures/1-Nodes.png) | Verified |
| SD05 | Headers or values truncate | Medium | Narrow columns in wide datasets | Resizable headers and full-cell tooltips in structural sheets; Results horizontal scrolling | [Results](../verification/phase7_corrective_captures/1-Results.png) | Partial |
| SD06 | Column width and scrolling | Medium | Wide split between preview and table | Compact operations and resizable split | [Members](../verification/phase7_corrective_captures/1-Members.png) | Verified for structural sheet |
| SD07 | Entity selection inconsistent | High | Unconfirmed for current checkpoint | Preserve stable IDs across sorting, filtering and existing viewport sync | [Members](../verification/phase7_corrective_captures/1-Members.png) | Partial |
| SD08 | Disconnected dialogs | Medium | Five paths previously mixed modal/nonmodal | Reuse one nonmodal structural editor; preserve active-project boundary | [Members](../verification/phase7_corrective_captures/1-Members.png) | Verified for structural sheets |
| SD09 | Editor shortcuts/focus | High | Broader contexts remain unverified | Retain earlier focused text/numeric checks; verify other contexts | [Members](../verification/phase7_corrective_captures/1-Members.png) | Open |
| SD10 | Dropdown behavior | High | Unconfirmed for reported interaction | Named table switch checked; complete keyboard/modal checks | [Members](../verification/phase7_corrective_captures/1-Members.png) | Partial |
| SD11 | Legacy command audit | High | Static inventory exceeds behavioral evidence | Exercise remaining distinct handlers | — | Open |
| SD12 | Compressed Validation | Medium | Fixed-height sections and limited vertical budget | Vertical splitter, scrolling and minimum table heights | [Validation](../verification/phase7_corrective_captures/1-Validation.png) | Verified in controlled Qt |
| SD13 | Compressed Results | Medium | Tables competed with member diagram for height | Scrollable vertical split and resizable columns | [Results](../verification/phase7_corrective_captures/1-Results.png) | Verified in controlled Qt |
| SD14 | Partial member plots | Medium | Insufficient vertical budget | Scroll to member content and resize section | [Results](../verification/phase7_corrective_captures/1-Results.png) | Partial |
| SD15 | Properties wrap | Medium | Plain text in narrow dock | Escaped label/value rows; dock remains resizable | [Results](../verification/phase7_corrective_captures/1-Results.png) | Partial at narrow widths |
| SD16 | Disorganized engineering properties | Medium | Flat text display | Add explicit member length and scenario in read-only display | [Results](../verification/phase7_corrective_captures/1-Results.png) | Verified for selected member |
| SD17 | Explorer labels/counts truncate | Medium | Column width tied to dock | Size column to content and scroll horizontally | [Results](../verification/phase7_corrective_captures/1-Results.png) | Partial |
| SD18 | Narrow dock panels | Medium | Compact defaults trade width for viewport | Retain resizing and horizontal access | [Results](../verification/phase7_corrective_captures/1-Results.png) | Partial |
| SD19 | Oversized floating panels | Medium | Editor minimum width exceeded screen | Group secondary commands and clamp structural editor | [Members](../verification/phase7_corrective_captures/1-Members.png) | Verified for structural editor |
| SD20 | Dock restoration | Medium | Unconfirmed at current checkpoint | Native reset after hiding Explorer | [Results](../verification/phase7_corrective_captures/1-Results.png) | Verified for reset |
| SD21 | Ambiguous icons | Low | No new cause established | Retain 46 SVGs and verify distinct actions as needed | — | Open |
| SD22 | Unclear tooltips | Low | Individual failures unconfirmed | Retain command labels and provide full cell text | [Members](../verification/phase7_corrective_captures/1-Members.png) | Partial |
| SD23 | Ribbon overflow | Medium | Ribbon content larger than viewport | Existing ribbon scrollbar and menus retained; continue behavioral checks | — | Partial |
| SD24 | Duplicate controls | Medium | Old project banner duplicated commands | Prior checkpoint removed banner; shared actions retained | — | Verified previously |
| SD25 | Duplicate menu/ribbon navigation | Low | QMenuBar and ribbon both rendered the eight categories | Hide QMenuBar and retain identical actions in Quick Access Commands | [Before](../verification/phase7_section27_captures/1-before.png) · [After](../verification/phase7_section27_captures/1-workspace.png) | Verified at four native Windows scales |
| SD26 | Excessive interface height | Medium | Legacy header and fixed table allocation | Keep banner removal and use resizable sections | [Validation](../verification/phase7_corrective_captures/1-Validation.png) | Verified in controlled Qt |
| SD27 | Editor preview proportions | Medium | Default aspect was unrelated to geometry | Use CSV coordinate span for preview box aspect | [Members](../verification/phase7_corrective_captures/1-Members.png) | Partial; ticks can still crowd |
| SD28 | Preview and analysis axis conventions | Medium | Preview uses CSV order while solver uses its analysis convention | Explicit preview caption; preserve coordinate mapping | [Members](../verification/phase7_corrective_captures/1-Members.png) | Verified caption; Phase 8 parity pending |

### Additional viewport findings from the master reference

Original screenshot paths are unavailable. The findings below are user-reported observations. Related earlier captures are supporting context rather than proof of the original failure. Implementation and final acceptance remain open where shown.

| ID | Screenshot issue and area | Priority / phase | Cause and required action | Affected sources to inspect | Existing automated or native evidence and limitation |
| --- | --- | --- | --- | --- | --- |
| SD29 | Small central Model or Loads viewport | P1 / 7 layout, 8 fit | Compact layout already improved; verify full usable plotting area across docks and ribbon states | structural_workspace.py, bridge_app.py | Phase 7 bounded captures and Qt DPI logs demonstrate compact layout only |
| SD30 | Bridge becomes too small, clipped or cropped during zoom, rotation or resize | P1 / 8 | Root cause unconfirmed across views; verify extents, overlays, projection bounds and intentional zoom separately | bridge_app.py, gl_viewer.py | Earlier fit captures do not cover all camera transitions |
| SD31 | Model or Loads title, description and legend overlap | P1 / 8 | Cause unconfirmed; separate headings and legends from plot and verify at target scales | bridge_app.py, bridge_render.py | No corrective before/after pair for this symptom |
| SD32 | Axis labels and ticks overlap or extend outside viewport | P1 / 8 | Tick congestion observed in Phase 7 captures; verify projected spacing and clipping for both renderers | bridge_app.py, gl_viewer.py | Phase 7 capture evidence remains partial |
| SD33 | Load arrows blend into members or obscure geometry | P1 / 8 | Cause unconfirmed for each scenario; verify direction, scale, density, contrast and legends against actual C1–C9 and custom loads | bridge_app.py, bridge_render.py, gl_viewer.py | Retain load data audit; visual parity and before/after captures pending |
| SD34 | Full-bridge force diagrams are difficult to read | P1 / 8, 9 member detail | Density is reported; verify selective labels and readable signed diagrams against existing recovery | bridge_app.py, gl_viewer.py | Recovered values and station sheets verified; full-bridge visual check open |
| SD35 | Matplotlib and OpenGL interaction/display parity unestablished | P2 / 8 | Both options exist; complete parity matrix, picking, camera, stable default and fallback checks | bridge_app.py, gl_viewer.py | Prior controlled startup and deformation checks are scoped evidence only |

Closeout update: SD09–SD10 now include the dropdown/table ShortcutOverride regression and controlled modal checks. SD11 remains open for uncaptured legacy behavioral variants. SD25 remains verified under supplementary Section 27. Renderer findings SD29–SD35 retain their pending Phase 8 scopes. Phase 8.5 cross-phase integration and Phases 9–12 deliverables remain separately assigned.

### Section 28

| ID | Reported issue | Priority / phase | Evidence and correction | Status |
| --- | --- | --- | --- | --- |
| SD36 | Missing Model Explorer in image(20261126-234707).png | High / 7 | Original image unavailable. Reproduced persisted hidden and off-screen floating conditions. Added restore actions, floating title recovery and explicit reset. See section28 capture set and native logs. | Controlled Qt verified at four scales. Human verification pending. |

Section 29 consolidates File and Quick Access (SD24–SD25), restores legacy hidden Explorer once after backing up its layout (SD36) and moves fixed load text outside the canvas (SD31). Review of the 200% capture confirms readable controls but a constrained plot and axis crowding (SD29–SD32).

Section 29 closeout verified File alignment, wider Explorer defaults and compact workspace fit with both docks displayed. Capture evidence is in verification/phase7_section29_closeout_captures. Renderer-specific tick overlap remains assigned to Phase 8. The two filename-only user screenshot references are preserved in the closeout brief.

### Section 30

The attached references are Screenshot 2026-11-27 115622.png (Home ribbon), 115439.png (full application) and 115743.png (workspace). Native before and after captures and replay are linked in [the acceptance record](../verification/PHASE_7_FINAL_ACCEPTANCE.md#section-30-targeted-acceptance).

| ID | Affected area and issue | Priority / severity / phase | Confirmed cause and correction | Evidence and acceptance |
| --- | --- | --- | --- | --- |
| SD37 | Home and other ribbon pages had weak group separation, oversized buttons and excess height (115622, 115439) | Medium / usability / 7 | Wide command padding, tall navigation and unmarked group boundaries. Shared metrics and one-pixel separators now distinguish existing groups. | Home before/after and four-scale native geometry checks. Bounded verified. |
| SD38 | File corner overlapped the first Home command visually (115622, 115439) | High / usability / 7 | The corner wrapper extended below the shorter File button. A transparent compact corner and inset indicator leave the command area clear. | Before/after, native File click and geometry across all seven pages. Bounded verified. |
| SD39 | Properties lacked a continuous title-to-content outline (115743, 115439) | Medium / visual / 7 | The inner card and native dock title were painted separately. Added a shared mouse-transparent dock outline. | Full-window before/after and native dock reset, float and hide checks. Bounded verified. |
| SD40 | Explorer lacked a continuous outline (115743, 115439) | Medium / visual / 7 | Native dock title and pane lacked a common perimeter. Shared the Properties outline and retained the existing widths. | Full-window before/after and native dock checks. Existing tree overflow at constrained widths remains scrollable. Bounded verified. |
| SD41 | Workspace tabs and contents lacked a common outer boundary and ribbon divider (115743, 115439) | Medium / visual / 7 | The old tab border framed only the content, with no full-width divider. Added a common central frame and a one-pixel workspace divider. | Full-window and constrained captures show three aligned areas. Native checks passed at four scales. Bounded verified. |

Affected application files for SD37–SD41 are structural_workspace.py and bridge_app.py. The focused automated test checks separator placement, caption alignment, File clearance and the divider. User-operated visual review remains pending.

### Phase 8 partial renderer checkpoint

SD29–SD32 now have native OpenGL extent and overlay evidence. GL uses aspect-aware fitting and screen-space projected labels with collision suppression. The accepted Qt informational labels stayed fixed through navigation. SD33 has controlled C1–C9 and manual Loads captures. SD34 has native evidence for each force component and deformation. SD35 remains open for the parity and default-renderer gates in the Phase 8 acceptance record. Controlled native evidence is separate from human review.

### Phase 8 closeout

SD29–SD35 have targeted Windows closeout evidence for default-fit Model and Loads, fixed legends through navigation, projected axes, live load highlighting, force diagrams, camera transfer and overview. The closeout captures are under verification/phase8_closeout_captures. At high zoom, model edges or projected axes can leave the viewport as expected. Human review remains pending.

### Phase 8.5 integration evidence

The disposable edited-project capture shows the signed combination in Model and Properties. The failed rerun capture shows the same selected member with its structural properties retained and the failed analysis values cleared. See verification/phase8_5_integration_captures and the I04 row of the integration matrix.

Phase 9 delivered member detail and analytical material quantities. Controlled screenshots at four measured scales are recorded in verification/phase9_member_detail_captures and verification/phase9_material_takeoff_captures. Human-operated visual review remains pending.
