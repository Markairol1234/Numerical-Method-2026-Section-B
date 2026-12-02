# Phase 12 final acceptance

## Release decision

The technical release is accepted for the declared academic software scope.
Academic submission remains conditional on verified team/institution details,
individual contributions and the pending human and instructor reviews. The
[submission index](../FINAL_SUBMISSION_INDEX.md) identifies the actual files.
The archived release is identified by the committed
[payload manifest](PHASE_12_CHECKSUMS.txt) and the detached ZIP SHA-256.
The detached release verification also records the final Git commit and the
post-packaging smoke result.

## Baseline and changes

Started at `f0c881f155ce13aaac83a425c6610f5a49876bdc` on
`phase-11-academic-deliverables-and-documentation`. Phase 12 is on
`phase-12-final-integration-and-submission`. The application source revision
is the same as the accepted base. No production application function changed.
The poster generator, reproducible validation source, release probes,
verification, submission index and instructions changed.

The original October poster had a larger hero and compact title but left
wide gaps between evidence blocks. The Phase 11 version had a stronger grid
and up-to-date evidence, with a deeper header and smaller visuals. Phase 12
retained its three-column structure, reduced the header, enlarged the
model and response graphics, used a compact workflow and added a Windows
application capture. The poster remains A1 landscape with model-derived
geometry and the accepted numerical values.

## Checkpoints

| Checkpoint | Evidence and disposition |
|---|---|
| 12A | Reconciled all six rubric categories and final submission requirements against the actual 24-page handout. See the [existing matrix](PHASE_10_5_REQUIREMENTS_TRACEABILITY.md). Eligibility for the listed-structure bonus is subject to the instructor. |
| 12B | Final 841 × 594 mm poster PDF and 9,933 × 7,015 PNG at 299.9994 dpi. Reviewed [original](phase12/Poster-original-1.png), [prior](phase12/Poster-before.png), [final](phase12/Poster-final-1.png) and [enlarged final](phase12/Poster-detail-1.png) views. Both original files retained their hashes. |
| 12C | The Phase 11 ZIP verified at 882 entries and 881 payloads. Fresh extraction and new Python 3.14.7 environment worked in a path with spaces. PyQt6 6.10.2, optional OpenGL dependencies, imports and pip check passed. The Windows batch launcher opened the reference window and exited 0. See [installation log](phase12/INSTALLATION.txt). |
| 12D | Controlled Windows at DPR 1.25 opened all five workspaces, loaded icons, fit and rotated the model, exercised two renderers and controlled fallback, six force overlays, deformation, M1 member report and envelopes, take-off filtering and CSV, 52-page report and companion CSVs, five SVGs and vector set. DWG-005 was replayed with current labels. Member double-click dispatch used an injected member hit. Earlier native pixel picking evidence is retained. See [native log](phase12/NATIVE.txt). |
| 12E | Final suite and independent benchmark replay used the freshly provisioned extracted candidate. See the test result below and [independent evidence](phase12/INDEPENDENT_BENCHMARKS.csv). |
| 12F | Verified the comprehensive report and coordinated drawing set. The clean report matched the accepted text on benchmark, equilibrium, reaction, displacement, envelope and member-extrema pages. The manual remains nine pages, and installation and validation reflect fresh evidence. During the disposable rehearsal C2 changed from 5 to 6 kN/m, showed stale results, persisted on reopen and regenerated a current report with −53,406 kN resultant. The reference model remained unchanged. |
| 12G | Engineering limitations remain open as listed below. |
| 12H–12I | [Submission index](../FINAL_SUBMISSION_INDEX.md) and [human checklist](../FINAL_USER_ACCEPTANCE_CHECKLIST.md) complete. User actions remain pending. |
| 12J–12K | Local committed release, manifest, archive integrity, extraction and launch evidence. The integrity and launch receipt accompanies the archive. |

The test probe initially used a tuple comparison path that did not select a
scenario in Qt. The corrected probe matched scenario IDs explicitly and the
remaining checks passed. This changed only verification code. Application
publication and stale-state protection passed. No new production defect
was established.

## Numerical results and limitations

All 35 reference scenarios passed equilibrium. Peak force residual was
2.61608058e-8 kN, and peak moment residual was 1.75779098e-5 kN·m.
The accepted inventory is 861 nodes, 2,008 members, 16 supports, one material,
14 sections, nine basic cases and 30 configured combinations, with 26
combinations executed by default. Example reproduced values for C1 were
N860 global FY +44,927.9984 kN and N143 global UY −0.325453056 m. The three
GUI benchmarks passed at 1e-6 percent relative tolerance. All 548 expanded
response checks passed. The original 23,305,785 exact numerical comparisons
remain applicable historical evidence for unchanged analytical code, model
data and dependency declarations.

Protected PDFs, three protected CSVs, recovered historic poster files and
accepted predecessor archives matched prior hashes or backup bytes.
Pre-existing working outputs and untracked records stay outside the release.

GEO-001 terminal intent remains open. Instructor review is needed for
NSCP 2015 applicability, wind and seismic inputs, tolerances, connection
and restraint assumptions, physical section geometry, effective torsion
assumptions, bridge serviceability and design resistance/utilization.
The software supports academic modeling and analysis. Actual bridge design
adequacy remains outside the evidence. Human-operated rehearsal and A1
physical print review remain pending.

Final unittest discovery passed all 256 tests in 283.632 seconds with zero
failures, errors or skips. The tests ran once against application revision
f0c881f in the freshly provisioned extracted environment. See the full
[test log](phase12/TESTS.txt) and [GUI benchmark values](phase12/GUI_BENCHMARKS.txt).
