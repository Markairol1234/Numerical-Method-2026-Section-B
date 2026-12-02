# Phase 4.5 partial checkpoint

Starting commit 3e1d838be8e79f6f5031add30727937f244b885a. Branch phase-4.5-comprehensive-audit. The preimplementation bundle was verified and its digest is recorded in DEVELOPMENT_PROGRESS.md.

Two reproduced defects were corrected. A mutable load could leave both active and full case vectors and combinations stale. An integer outside floating-point range escaped validation as OverflowError. Both have focused regression tests. No engineering data or default model assumptions were edited.

## Solver and numerical verification

PHASE_4_5_ANALYSIS_COMPARISON.txt compares the complete 2,666,982-component scope to Phase 4. Every value matched exactly. All 35 default scenarios passed global and joint equilibrium. PHASE_4_5_COMBINATION_AUDIT.csv records the separate solve and equilibrium results for all 30 definitions. No numerical change to the default model was introduced. The changed API behavior scales a doubled test load and its linear displacement by two.

## GUI, renderer and end-to-end verification

The controlled native Windows check opened Qt, validated a custom draft, solved the chosen combination, changed controls to trigger stale status, and exercised Matplotlib and an OpenGL framebuffer with shared overlay segments. The calculation smoke generated a seven-page temporary PDF and checked its ten case resultants and combination execution rows. Save, reopen, isolation, rollback and signed application are exercised by existing automated tests. Human interaction and renderer fallback, picking, diagnostics and camera edge cases need broader audit.

## Performance and coverage

In the comparison run, current setup/basic cases/combinations took 0.188/1.574/0.334 s, versus 0.154/2.025/0.223 s at Phase 4. This is one concurrent run and is insufficient to establish a performance trend. See the comparison transcript for matrix sizes, individual stages and elapsed time. Long-session memory, renderer resources, plot refresh, report throughput and cold launch were not profiled.

The Python inventory and verified workflow list are in the audit inventory. Existing structural benchmarks and unit tests provide substantial coverage. Whole-application function-level coverage, defect discovery across each active module, full report/export permutations, and installation/launcher edge cases remain materially incomplete. The archive is a partial checkpoint. Phase 5 is not ready for sign-off under this audit.

The final suite passed 187 tests with zero failures, errors, or skips. All 548 benchmark response checks passed and pip check found no broken requirements.

Continuation corrected a third confirmed defect, a high-severity CSV overwrite of project input files. 188 tests passed. Exact numerical comparison, 30 isolated definitions and 548 benchmark checks were repeated successfully. Native renderer cycles, Unicode extraction and C4 CSV verification add evidence. The wider static behavioral review, resource measurements, launcher provisioning and full manual/format walkthrough remain pending. See the individual continuation reports.

Latest closeout attempt fixed two additional issues, a high-severity PDF/alias overwrite and a medium-severity incomplete archive. Five confirmed defects are regression verified in total (three high, two medium). 190 tests and 548 benchmarks passed. Default comparison and separate combination checks remained exact/passing. See PHASE_4_5_CLOSEOUT_MATRIX.md for evidence and open requirements. Phase 5 remains pending.

Bounded closeout completed for the automated Windows scope. See PHASE_4_5_CLOSEOUT_MATRIX.md for the final classifications and PHASE_4_5_BEHAVIORAL_REVIEW.md for bounded module coverage. Seven defects corrected. Phase 5 requires separate authorization.
