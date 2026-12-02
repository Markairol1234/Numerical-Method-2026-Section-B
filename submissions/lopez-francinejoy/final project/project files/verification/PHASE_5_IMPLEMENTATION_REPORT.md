# Phase 5 partial checkpoint

Added local axial torque recovery for the supported frame loads with no distributed or interior couples. Existing solver stiffness, section catalog and effective torsion convention were preserved. Optional critical stations find interior roots of transverse shear piecewise. Shared GUI recovery provides the torque array for selected-member and Model diagrams. Signed station envelopes include torque with deterministic scenario ordering.

Outstanding: member displacement/chord recovery, scenario provenance, displacement and reaction envelopes, comprehensive UI and export integration, report integration, and full acceptance.

Additional checkpoint work: results CSV export adds a six-component station companion. Pure torque, signed envelope, UDL interior moment and cantilever interpolation checks pass. Interpolation does not include member load correction and is not yet wired into the renderer. Exact baseline comparison checked 2,666,982 legacy values. Phase 6 is pending.

194 tests passed, including all 191 prior tests. 548 existing benchmark response checks passed. All 35 default scenarios passed equilibrium and 2,666,982 legacy numerical components matched exactly. Offscreen Windows Qt recovered all 2,008 members and exported 43,470 station records including T_kNm. Native renderer and manual checks remain pending.

Continuation from b31d2cbe391ed827ffee858686541a7a4bbda936 added exact point-load sides, load-corrected interpolation, shared curved geometry, and selected scenario station/node companions. Signed nodal and support envelopes ran over all 35 default scenarios (861 nodes and 16 supports, 1.355-1.639 s across three runs). Native Qt verified the deformed shape in Matplotlib and OpenGL and exported 43,470 station and 861 nodal rows. All 30 isolated combinations passed equilibrium. A repeated comparison matched all 2,666,982 legacy values exactly. Full member envelope UI/export and complete report/provenance integration remain open.

Final continuation suite: 199 passing tests, including 194 preserved tests; 548 independent benchmark checks, zero failures.

Targeted checkpoint added snapshot-based Qt worker, staged station CSV, selected result provenance and raw member-end companion. See PHASE_5_TARGETED_CLOSEOUT.md for evidence and open acceptance checks.

Native project handoff verification is recorded in PHASE_5_NATIVE_ACCEPTANCE.md. Both report variants and CSV provenance matched across disposable A/B/A. The supported project-open action launches a detached process. The requested same-process gate remains open.

Phase 5 is complete for bounded automated software verification. The final authorization accepts the verified detached-process Open Project lifecycle. Same-process switching is optional. Human GUI and native chooser checks and physical and regulatory validation remain pending. See verification/PHASE_5_FINAL_ACCEPTANCE.md. Phase 6 requires separate authorization.
