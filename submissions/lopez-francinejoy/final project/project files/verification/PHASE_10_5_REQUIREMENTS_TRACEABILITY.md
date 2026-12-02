# Phase 10.5 requirements traceability

Source: professor handout **Structural Software Final Project**, 24 pages, read from the local Downloads copy `Structural_Software_Final_Project_Template_Photos.pdf`. SHA-256 `b533efde3f46f057694f6bfd0066162efe0ed3690ad892fe3e4a903664fe6f69`. The exact suffixed filename in the brief was absent. The local copy matches the specified page count, drawing page and submission page. Pages 1–24 were rendered and visually reviewed. Pages 7–23 were also extracted as text for traceability. The photograph credits and teaching examples on pp. 13–14 and 18–20 provide context. App outputs and analytical tests provide verification evidence. The p. 22 weights below are the proposed rubric from the handout.

| ID | Page | Requirement and bridge applicability | Implementation and evidence | Status | Remaining action or clarification |
|---|---|---|---|---|---|
| SCOPE-01 | 2–7 | Forth Bridge is one of the listed structures. The complete package applies. | p. 5 project listing and `model_data` | Implemented with bounded limitations | The structure is listed. Bonus adjudication belongs to the instructor. |
| MODEL-01 | 7–8 | Editable 3D frame, clear units, properties and persistent model. | `bridge_core.py`, `model_database.py`, `project_workspace.py`, Phase 3 and 8.5 replay | Implemented and verified | Preserve declared linear frame assumptions, axes and project profile. |
| MODEL-02 | 8–9 | Document restraints, releases, diaphragm and stiffness assumptions. | Restraint CSV, model source, Phase 2 release rejection test, calculation report | Implemented with bounded limitations | Model uses its declared connection idealization. Physical release and stiffness validation require instructor clarification. |
| MODEL-03 | 9 | Detect invalid geometry, properties, instability and outdated results. | `model_database.py`, `solver_diagnostics.py`, Phase 2 baseline tests, stale export replay | Implemented and verified | Include saved-edit replay in final submission. |
| LOAD-01 | 10 | Self-weight and superimposed loads, transfer and units. Deck and railway loads apply to the bridge. | `bridge_core.py`, `load_audit.py`, `documentation/LOAD_MODEL.md`, take-off and load CSVs | Implemented with bounded limitations | Existing line/nodal transfer is documented. General automatic tributary-area loading is absent. Ask instructor whether a separate area-load example is required for this bridge. |
| LOAD-02 | 11 | Applicable wind and seismic procedure, project inputs, directional/torsional effects and verified code reference. | Existing academic static cases, load basis and resultants, calculation report flags NSCP items | Pending instructor clarification | Obtain approved NSCP 2015 reference, applicable bridge/site/exposure and seismic inputs, and directional/torsion requirements. |
| LOAD-03 | 12 | Separate cases, strength/service combinations, signed factors, envelopes, governors and limits of superposition. | `load_configuration.py`, `bridge_results.py`, Phase 5 envelope checks, report and CSVs | Implemented with bounded limitations | Instructor must approve applicability of the provisional factors and classifications. |
| RES-01 | 13 | End and station forces, sign/axes, units, peak locations and joint balance. | `member_reporting.py`, `detail_exports.py`, `solver_diagnostics.py`, Phase 5 and 9 evidence | Implemented and verified | Preserve local and global conventions and one-sided limits. |
| RES-02 | 14–15 | Joint translations/rotations, member movement, support actions, global balance and building-specific drift. | Results tables, sampled member translations, Phase 5 evidence and calculation report | Implemented with bounded limitations | Sampled local total translations differ in meaning from chord-relative deflections. No code-qualified bridge deflection limit. Building inter-story drift and floor response are not applicable to this single-deck bridge as modeled. Confirm any bridge-specific serviceability check with the instructor. |
| VAL-01 | 15–16 | Independent beam, cantilever and portal, reactions, forces, displacement, error, tolerance, equilibrium and invalid model checks. | `solver_benchmarks.py`, solver validation tests, Phase 2.5 benchmark CSV and current 548/548 replay, nine-case report | Implemented with bounded limitations | Software tolerances and comparison provenance are documented. Instructor acceptance of tolerance and any additional applicable refinement study remain open. |
| REP-01 | 17 | Automatic PDF of identity, modeling and loading, validation, results and limitations. | `calculation_package.py`, accepted calculation report and Phase 12 clean replay | Implemented with bounded limitations | Engineering reference approval is open. Verified resistance and demand/capacity are unavailable and the report states that boundary. |
| DWG-01 | 18 | Plan, principal elevation, representative section, model dimensions and grid references. | S-01 and S-02 show support grids with bubbles and overall span; S-05 uses a real X station, identifies the vertical bounds and dimensions the cross-bridge span | Implemented with bounded limitations | The model has one deck, no separately modeled roof. Numeric levels are shown as sheet annotations. |
| DWG-02 | 18 | Readable member IDs and section-size references. | S-05 numbered leaders and readable member/section ID schedule; optional selected ID in preview | Implemented with bounded limitations | Physical section sizes are unavailable. IDs cross-reference analytical properties. Confirm acceptable annotation coverage and physical dimension inputs with the instructor. |
| DWG-03 | 18, 23 | Sheet numbers, legends, scale, model/run identity and coordinated vector PDF. | `structural_drawings.py`, five-page S-01–S-05 vector set and matching report sheets | Implemented and verified | Fit-to-sheet is labeled NOT TO SCALE. GEO-001 remains open. |
| VIEW-01 | 19 | Shared geometry, navigation and visual/analytical distinction. | OpenGL and Matplotlib draw recorded incidences, dashed display-only context, Phase 8 native evidence and GEO-001 audit | Implemented with bounded limitations | Academic structural view consists of centerlines. Physical member profiles and dimensions are missing. Instructor clarification is required. |
| POST-01 | 20 | A1 landscape PDF and high-resolution PNG, annotated plan/elevation, renders, method/workflow, loads/results, evidence, limits and team. | [Phase 12 poster](../documentation/poster/Forth_Bridge_A1_Poster.pdf), sourced vector geometry, accepted response plots and 300 dpi PNG | Implemented with bounded limitations | Confirm exact team details and review an A1 physical proof. |
| DOC-01 | 7, 21, 23 | Validation report, manual, installation guide, contribution statement and live operation. | [Phase 11 documentation index](../documentation/INDEX.md) links the validation report, user manual, installation guide, demonstration, defense and editable contribution form | Implemented with bounded limitations | Confirm individual contributions and rehearse the live workflow. |
| SUB-01 | 7, 23 | Runnable application, source/dependencies, demonstration model, calculation PDF, vector set and CSVs. | Cumulative archive, launcher files, saved reference model and actual publication samples | Implemented and verified | See the Phase 12 final acceptance record for the combined release. |
| SUB-02 | 21, 23 | Final clean delivery and live change, rerun, exports, benchmark and individual defense. | Phase 12 clean installation, disposable edit and controlled native workflow | Pending human verification | Confirm contributions and complete the user-operated rehearsal. |

The rubric allocates 30% numerical correctness and validation, 20% loads and code implementation, 15% modeling and usability, 15% results and interpretation, 10% reports and drawings, and 10% poster/documentation/defense. This matrix records software evidence and remaining inputs. Instructor approval is pending on the listed engineering items.

Phase 12 reviewed the actual handout, including all six rubric categories and the final submission checklist. Building floor/story drift is not applicable to the single-deck model. The current poster, technical evidence and user actions are indexed in [Final submission index](../FINAL_SUBMISSION_INDEX.md).

Phase 12.5 Group 3 strengthens VAL-01 through graphical beam and portal fixtures, live comparison and actual small-matrix walkthroughs. RES-01 gains scenario/station navigation and REP-01 gains easier shared access. See the [Group 3 verification record](PHASE_12_5_GROUP_3.md) for native and independent evidence. Instructor-dependent tolerances and design inputs retain their original status.

## Phase 12.5 Group 4A status

- Numerical correctness and validation: implemented and regression-verified, including 548 independent checks and 35 reference scenarios. Tolerance approval remains instructor-dependent.
- Loading and code basis: bounded academic inputs and explicit pending code applicability. No claim of professional design verification.
- Modeling and usability: implemented with controlled Windows and disposable-project verification.
- Results and interpretation: implemented for the present linear frame scope; governing response and both point-load limits verified.
- Reports and drawings: current sample and accepted vector drawing workflow verified; physical profile and connection details remain open.
- Poster, documentation and defense: current A1, editable manual and validation updated and verified digitally; human rehearsal, physical proof and contribution confirmation pending Group 4B. No grading or bonus determination is asserted.

[Group 4A acceptance and source evidence](PHASE_12_5_GROUP_4A.md)

## Group 4B evidence

The academic identity, numerical method and benchmark evidence, A1 poster, and updated calculation report are indexed in the final submission index. Engineering prerequisites and instructor acceptance remain open.

[Final acceptance](./PHASE_12_5_FINAL_ACCEPTANCE.md)

## Supplied PowerPoint cross-check

Reviewed the requirements text on slides 7–23 of
`Structural_Software_Final_Project_Template_Photos.pptx` against the
current STRUX implementation and the submission evidence.

| Slides | Current Coverage | Acceptance Limits |
| --- | --- | --- |
| 7–9 | Editable 3D frame, model persistence, explicit restraints, validation, and stale-result detection | GEO-001 and physical connection/release assumptions still require review. |
| 10–12 | Self-weight reconciliation, bridge gravity loads, point and line loads, academic wind/seismic cases, factored combinations and envelopes | General area-load generation is missing. Confirm its applicability to the bridge. The handout requires an instructor-approved NSCP 2015 copy and verified wind/seismic inputs and combination factors. |
| 13–16 | Signed member forces, station diagrams, support reactions, translations and rotations, equilibrium and independent beam, cantilever and frame benchmarks | Floor/roof drift and story response apply to building models. The bridge still needs approved serviceability criteria and instructor acceptance of the numerical tolerances. |
| 17 | Calculation PDF with run identity, model data, results, checks and limitations | The slide requires verified member design as a prerequisite for capacity and demand/capacity ratios. The bridge currently reports demand and applicability. |
| 18–19 | Model-generated vector plan, elevations and representative section, plus Architectural and Structural presentations with shared geometry and view controls | Published drawing scale is labeled fit-to-sheet. Physical section dimensions and detailing are unverified, and assumed profiles remain schematic. |
| 20–23 | A1 PDF/PNG, runnable package, saved project, manual, validation report, contribution form and eight-minute materials. A disposable model edit, rerun and regenerated result were verified. | Human rehearsal, individual contributions, physical proof and instructor sign-off remain acceptance activities. |
