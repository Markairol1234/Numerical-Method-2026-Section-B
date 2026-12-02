# Phase 4.5 closeout status

| Area | Status | Evidence or remaining work |
| --- | --- | --- |
| Three checkpoint fixes | Verified | The new 190-test run includes the original cache, oversized numeric input and CSV overwrite regressions. |
| File-write audit | Corrected and regression-verified in part | PDF and CSV destination checks share one guard. It covers case-insensitive names, resolved aliases, symlinks and existing hard links. The architecture has six project CSV inputs plus project.json. Archive utility now includes model_data. Interrupted multi-file exports, junction permutations and arbitrary read-only destinations still need testing. |
| Per-module behavioral review | Unresolved | Reviewed export functions in bridge_app, bridge_reports, bridge_results, load_audit and forth_bridge_calculation_report, project_workspace validation and both renderer input handlers. 41 files previously passed syntax checks. Full module-by-module behavioral records are absent. |
| Sustained resources | Verified in part | RESOURCE_CLOSEOUT records four analysis/report cycles. Working-set samples 78.8, 102.8, 31.6, 68.3 and 51.4 MiB do not show monotonic growth. Outstanding: repeated detached switching, dialog cycles and Qt lifetime process counts. |
| Launcher | Verified in part | Windows batch file launched from a different working directory with spaces and selected the disposable .venv. It used preinstalled packages via a path file and disabled index access. Clean dependency downloads and POSIX runtime are unverified. |
| High DPI | Verified in part | Controlled Qt mouse events selected a node and member at device ratios 1, 1.25, 1.5 and 2 on the Matplotlib Model canvas. Real monitor scale changes remain manual. OpenGL has gesture handling and no equivalent mouse-picking path, so renderer picking parity is deferred. |
| Reports and export | Verified in part | Reviewed all seven rendered default PDF pages at overview scale. No obvious clipping or overlap observed. Count/sign checks for C4 CSV remain valid. Dense table text warrants full-resolution verification. Other export permutations remain open. |
| Continuous workflow | Unresolved | Saved-project replay, GUI analysis and export were exercised separately. A continuous model-edit/open/save/report/restore GUI sequence remains open. |
| Numerical regression | Verified | 190 tests, 548 benchmark checks, 35 equilibrium scenarios, 30 isolated combination definitions, 2,666,982 exact Phase 4 values. |
| Engineering inputs | Verified preserved | Source changes affect export paths and packaging. No model database or dependency edits. Physical and regulatory validation remain external. |
| Acceptance | Partial | Outstanding automated scope prevents unconditional software acceptance. Phase 5 remains pending. |


## Latest bounded verification

| Area | Status | Evidence |
| --- | --- | --- |
| Per-module review | Verified for bounded core scope | PHASE_4_5_BEHAVIORAL_REVIEW.md identifies functions, behavior and limitations. |
| File integrity | Verified | BOUNDED_INTEGRITY log checks junctions, case, read-only, ordinary overwrite, hard links and second-write failure. Project Save rollback covered by existing suite. The companion set is sequential rather than transactional. |
| Resource lifecycle | Verified for bounded probes | Four real edit dialogs closed with explicit deferred deletion. Three tracked detached Qt probe children exited. Earlier renderer cycles preserved. Long-running renderer/process behavior and human switching remain outside this sample. |
| Report layout | Corrected and regression-verified | Default pages 2, 4 and 5 inspected at 1.75x before and after. Case labels, diagnostic headers and table gaps corrected. Seven-page custom PDF smoke and C4 CSV evidence preserved. |
| Runtime workflow | Verified for automated path | BOUNDED_E2E log shows temporary section edit, Qt analysis and export, PDF, save, clean closure, reopened fresh-process digests and restored original. Native file-picker clicks and manual edit forms remain manual verification. |
| Provisioning | Environment-limited | Preprovisioned Windows batch and Unicode extraction passed. No network provisioning or POSIX compatibility claim. |
| OpenGL picking | Deferred to Phase 8 | Existing event handlers have no equivalent mouse selection callback. Documented in renderer requirements, agenda, tracker and Phase 8 planning notes. |
| Regression | Verified | 191 tests and 548 benchmarks passed. Exact 2,666,982-component comparison, 35 default scenarios and 30 isolated definitions passed. |
| Acceptance | Verified for bounded automated Windows scope | Seven confirmed defects corrected, including four high and three medium. Human walkthrough and structural validation remain open. |
