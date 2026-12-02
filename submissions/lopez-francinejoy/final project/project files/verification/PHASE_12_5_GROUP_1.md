# Phase 12.5 Group 1 verification

Recorded 2026-11-28 Philippine time. Branch `phase-12-5-final-enhancement-and-academic-closeout`; starting commit `26673c06202ec6dbe0bb0cfba5459b3239da8ecf`.

| Checkpoint | Status | Evidence |
|---|---|---|
| 12.5A | Complete | [Capability and requirements matrix](PHASE_12_5_ENHANCEMENT_MATRIX.md), [saved implementation brief](../documentation/phase_instructions/PHASE_12_5_FINAL_ENHANCEMENT.md) and comparison against the actual handout and Phase 12 implementation. |
| 12.5B | Complete within confirmed metadata | One [academic metadata file](../academic_metadata.json) feeds the reference bridge report, academic publication generator, poster and About. The README, submission index, demonstration, defense and contribution statement carry the same confirmed details. |
| 12.5C–N | Pending | Pause after Group 1 for the user to assess remaining allowance. Next checkpoint 12.5C. |

## Verification

- **31 focused tests passed in 71.086 s.** Ran `python -m unittest -v test_academic_identity test_phase_7_commands test_phase_7_workspace test_phase_10_publication test_phase_10_5_publication test_phase_10_5_dwg005` with the project interpreter. The three new tests verify credit order/subject and PDF metadata, reference-directory isolation, and missing Help-file feedback.
- **Controlled Windows Qt at 125%.** The [probe](phase12_5_identity_probe.py) drove Commands → Help and About. All five document actions handed the expected local files to the mocked OS opener. Controls and Shortcuts uses the original shared action. The About manual button targeted the packaged PDF. The [capture](phase12_5/About.png) shows the verified base revision, runtime versions, team, scope, and limits. Human review and real shell file associations remain separate checks.
- **Digital publication checks.** Visually inspected the poster, the manual and validation covers, the manual Help instructions and the calculation cover. Confirmed the credit text and PDF author/subject metadata. Poster size 841 × 594 mm, PNG 9,933 × 7,015 at 299.9994 dpi. Illustrated manual 9 pages, validation report 6 pages. Physical print approval remains pending.
- **Reference report replay.** Solved 9 cases and 26 combinations with the existing Windows environment, and published a [52-page report](phase12_5/Academic-Calculation-Report.pdf) scoped to the 9 cases plus three companion CSVs. The final run wrote the report and companions in 17.73 s from an already analyzed model. PDF text on pages 2–51 matched the accepted comprehensive sample exactly. The updated S-05 callouts on p. 52 matched the six member references, station and span in the already approved DWG-005 appendix. All three companion CSVs matched the accepted report sample byte-for-byte.
- **Analysis isolation.** The reference database fingerprint and current analysis revision remained stable during publication. The analysis revision was `62f6bc3859f5b6daa372b567d58f62c99c73607f80513d63e074437aaa883e06`. Reports for a different project folder keep their own project title and optional author. Confirmed by scope-guard test; a full detached-project publication replay was outside this checkpoint. Analytical inputs, solver, recovery and dependency pins match the Phase 12 source. Full-suite and independent benchmark reruns belong to 12.5K; Phase 12 evidence remains available.

## Attribution and preservation

The title page of the provided handout, `Structural_Software_Final_Project_Template_Photos.pdf`, identifies Mark Airol B. Escranda. It is used as handout presenter attribution. Instructor role, institutional logo use and each person's contributions still require confirmation. The contribution statement includes a verification checklist for both members.

The accepted Phase 12 ZIP still hashes to `70043e7e89abd876f9f597aa378987fb4d45c19b373948f1bbc4e3fb89861079`. Its poster, manual and validation editions remain available. Historical calculation and drawing records were retained. User-modified report SHA-256 `fb1689071df22c56dd945fc4f485616592b45dd658bab6782b9f56c58cac057f` matches the preserved-output record from Phase 7. The user's report, three working CSVs and other pre-existing uncommitted files are outside the checkpoint.
