# PHASE 4 — LOAD CASES, LOAD GENERATORS, LOAD APPLICATION, AND LOAD COMBINATIONS

## 1. Authorization and development role

You are authorized to execute Phase 4 of the Forth Bridge Structural Software Development Master Agenda.

Act as the implementation developer, computational structural analysis developer, academic engineering verification engineer, and software quality assurance engineer.

This is an implementation task, not a planning-only task.

Directly implement all authorized improvements in the actual project files. Integrate the changes into the existing solver, model editor, GUI, renderers, reporting system, and project persistence architecture wherever applicable.

Test every affected function, resolve confirmed defects, preserve working functionality, and maintain a recoverable cumulative development baseline.

Do not merely provide recommendations, pseudocode, proposed scripts, or implementation plans.

The application is an academic structural analysis software project. It must not be represented as certified software for real-world bridge design, construction, structural safety assessment, or regulatory compliance.

## 2. Authorized workspace and development baseline

Repository:

`C:\Projects\Forth_Bridge_Project`

Expected current branch:

`phase-3-model-editor`

Expected baseline commit:

`1041489a56dc9412379048012d8cd8c43dcca5b2`

Create the development branch:

`phase-4-loads-and-combinations`

Use the existing isolated Python environment:

`C:\Projects\Forth_Bridge_Project\.venv\Scripts\python.exe`

Previously verified environment:

- Python 3.14.7
- NumPy 2.5.5
- SciPy 1.18.1
- Matplotlib 3.11.2
- PyQt6 6.10.2
- PyOpenGL 3.1.10
- pyqtgraph 0.14.0

Verify the actual environment before implementation.

Preserve the PyQt6 6.10.2 compatibility pin.

If Git is unavailable through PATH, locate the existing GitHub Desktop bundled Git executable.

Do not install unnecessary dependencies.

Do not push, publish, merge, force-push, rewrite Git history, or begin Phase 5.

## 3. Permanent development rules

Apply the following rules throughout implementation:

1. Preserve what works.
2. Fix what is incorrect.
3. Add what is missing.
4. Improve only what is necessary.
5. Verify everything affected.
6. Directly implement authorized changes in the actual files.
7. Do not unnecessarily alter working functions, classes, interfaces, or file structures.
8. Preserve existing public function signatures wherever practical.
9. Preserve the original bridge geometry and connectivity.
10. Preserve existing validated material and section databases.
11. Preserve existing support assumptions.
12. Preserve the Phase 2.5 torsional modeling convention.
13. Do not fabricate engineering properties, loading parameters, code provisions, or verification evidence.
14. Do not weaken existing tests merely to obtain passing results.
15. Do not silently suppress meaningful warnings or errors.
16. Obtain separate authorization for substantive engineering assumption changes.
17. Distinguish numerical software verification from physical validation and code compliance.
18. Preserve backward compatibility with existing valid project files.
19. Do not introduce unsupported analytical capabilities through misleading interface controls.
20. Keep all development cumulative and recoverable.

Confirmed computational defects may be corrected within the authorized scope when independently demonstrated.

Changes to the underlying physical loading assumptions require a documented engineering basis and separate authorization.

## 4. Permanent interruption recovery protocol

The previous Phase 3 implementation was interrupted by a usage limit and successfully resumed.

Establish a permanent recovery protocol for Phase 4 and all subsequent phases.

Create or update:

`DEVELOPMENT_PROGRESS.md`

Record:

- Active phase.
- Current branch.
- Starting baseline commit.
- Latest recoverable checkpoint.
- Completed tasks.
- Partially implemented tasks.
- Pending tasks.
- Modified files and functions.
- Tests already executed.
- Test results.
- Unresolved defects.
- Engineering decisions awaiting authorization.
- Exact next implementation step.
- Relevant verification evidence.

Update this file after each significant implementation milestone, not merely at the end of the phase.

Maintain recoverable local checkpoints where appropriate.

Do not describe an incomplete checkpoint as a verified final release.

If interrupted, resume by inspecting the actual working tree, Git history, saved instructions, and progress records.

Preserve valid existing modifications.

Do not unnecessarily restart the phase or revert completed work.

Add this permanent recovery protocol to `AGENTS.md` and the applicable project governance documents.

## 5. Read and preserve project governance

Inspect the actual repository and read the applicable documentation before modifying source code.

Include:

- `AGENTS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `VERIFICATION.md`
- `PROJECT_REQUIREMENTS.md`
- `RENDERER_REQUIREMENTS.md`
- `CHANGELOG.md`
- `documentation/MODEL_DATABASE.md`
- `documentation/TORSIONAL_MODELING_ASSUMPTION.md`
- `documentation/PROJECT_EDITOR.md`
- `documentation/LOAD_OBSERVATIONS.md`
- Previous phase instructions
- Phase 3 implementation and numerical comparison reports
- Existing load documentation
- Existing professor requirements available in the repository
- Existing user and installation guides

Locate equivalent files if the actual names differ.

Save this complete instruction in:

`documentation/phase_instructions/PHASE_4.md`

Treat the actual repository documentation as the persistent development record.

Do not depend on previous chat history to recover essential requirements.

If an authoritative professor instruction or engineering reference is unavailable, identify the missing source rather than inventing its contents.

## 6. Baseline verification and protected backup

Before implementation:

- Verify the repository path.
- Verify the current branch.
- Verify the complete baseline commit hash.
- Verify the working tree status.
- Inspect the existing Git history.
- Verify that Phase 3 remains recoverable.
- Preserve previous protected backups.
- Create a protected preimplementation backup outside the repository.
- Record its checksum.
- Create the authorized Phase 4 development branch.
- Run the complete existing automated test suite.
- Run the independent benchmark suite.
- Run the default full bridge analysis.
- Record the existing load vectors, load totals, combination factors, analysis results, diagnostics, and execution times.

Expected Phase 3 baseline:

- 176 automated tests passing.
- 548 independent benchmark response checks passing.
- 861 nodes.
- 2,008 members.
- 16 supports.
- 14 section definitions.
- Existing nominal BridgeSteel material definition.
- 9 basic load cases.
- 30 defined combinations.
- 26 combinations executed by the default workflow.
- 35 total executed scenarios.
- 2,666,982 numerical components previously matched against Phase 2.5.
- Zero solver warnings reported.

Investigate unexpected baseline discrepancies before proceeding.

Preserve existing user modifications if present.

## 7. Comprehensive load-generation architecture audit

Inspect the actual current implementations of:

- `bridge_core.py`
- `bridge_app.py`
- `bridge_results.py`
- `bridge_render.py`
- `bridge_reports.py`
- `forth_bridge_calculation_report.py`
- `model_editor.py`
- Existing load-generation modules
- Existing project persistence modules
- Existing load-case and combination databases
- Existing analytical tests
- Existing load exports
- Both renderer implementations

Identify the complete data flow from:

User input → project configuration → load generation → load assignment → coordinate transformation → equivalent element or nodal load vector → global assembly → solver → reactions and member results → visualization → reporting and export.

For every existing load generator, identify:

- Input parameters.
- Units.
- Default values.
- Physical assumptions.
- Applicable structural components.
- Selection criteria for loaded members or nodes.
- Local or global coordinate system.
- Direction and sign conventions.
- Distribution method.
- Equivalent nodal load formulation.
- Resultant forces.
- Resultant moments.
- Cache dependencies.
- GUI integration.
- Reporting integration.
- Existing validation evidence.
- Known limitations.

Determine whether any load generator contains hardcoded dependencies on the original Forth Bridge model.

Ensure unrelated new projects do not automatically receive inappropriate bridge-specific loading.

Create a detailed audit before changing engineering calculations.

## 8. Load data representation and sign conventions

Establish a consistent representation for supported loads using the existing architecture wherever practical.

Distinguish:

- Nodal concentrated forces.
- Nodal concentrated moments.
- Member concentrated forces.
- Member concentrated moments where supported.
- Uniformly distributed member loads.
- Other distributed member loads where supported.
- Equivalent nodal loads.
- Tributary area or line-load transfer.
- Imposed temperature changes.
- Thermal initial strain.
- Load combinations.

Clearly identify:

- Load-case identifier.
- Load type.
- Target node or member.
- Application location.
- Magnitude.
- Units.
- Direction.
- Coordinate system.
- Source or generating function.
- Modeling assumption.
- Verification status.

Preserve the documented global coordinate system:

- X = longitudinal.
- Y = vertical.
- Z = transverse.

Verify the actual implementation of coordinate transformations.

Use consistent units throughout the solver, GUI, reports, and exports.

Do not confuse:

- kN with N.
- kN/m with kN.
- kN/m² with kN/m.
- Mass with weight.
- Force with moment.
- Temperature change with mechanical force.
- Local axes with global axes.

Do not introduce unsupported load types merely to populate the interface.

## 9. Mandatory investigation of the user's C1–C9 observations

Read `documentation/LOAD_OBSERVATIONS.md`.

The user observed the following in the existing Loads tab:

- C1 Self-weight displays arrows throughout the bridge.
- C2 Deck dead load displays arrows primarily around the deck.
- C3 Railway live load appears similar to C2.
- C4 Point load appears distributed around the deck.
- C5 Wind X appears concentrated around the deck.
- C7 Seismic X appears visually similar to C5.
- C6 Wind Z appears as transverse loading across the deck region.
- C8 Seismic Z appears visually similar to C6.
- C9 Temperature highlights much of the bridge in red and displays additional arrows.

Treat these as investigation requirements, not confirmed numerical defects.

Determine whether each observation is caused by:

- Correct physical load application.
- Simplified academic load assumptions.
- Equivalent nodal load representation.
- Incorrect load distribution.
- Incorrect application locations.
- Incorrect load directions.
- Incorrect load visualization.
- Misleading terminology.
- Missing legend or explanatory information.

Do not modify the analytical loading merely to make the arrows appear more realistic.

For each case, produce a documented conclusion supported by the actual solver inputs and independently verified load totals.

## 10. C1 — Structural self-weight

Audit and verify the structural self-weight generator.

Confirm the applicable formulation for each member:

`W = gamma × A × L`

Where:

- gamma is the assigned material unit weight.
- A is the assigned cross-sectional area.
- L is the actual member length.

Verify:

- Individual member section assignments.
- Individual member material assignments.
- Correct material unit weight.
- Correct section area.
- Correct member length.
- Correct global gravity direction.
- Correct self-weight factor.
- Correct distributed-load transformation.
- Correct equivalent element or nodal loads.
- Correct treatment of inclined and vertical members.
- Correct resultant forces and moments.
- No double counting.
- No unintended inclusion of decorative geometry.

The existing default self-weight factor is reported as -1.00. Verify its actual implementation and sign convention.

Independently calculate the total structural weight from the active analytical member database.

Compare it against the assembled self-weight resultant.

Verify that changing one member's material, area, or length updates its self-weight appropriately.

Verify that the self-weight generator does not use obsolete group properties instead of individual assignments.

Preserve the existing default physical assumption unless a separately authorized change is required.

## 11. C2 — Deck dead load

Audit the existing additional deck dead load.

The existing default parameter is reported as 5 kN/m.

Verify the actual interpretation of this value:

- Load per individual member length.
- Load per longitudinal bridge length.
- Load per track or deck line.
- Total deck line load distributed among multiple members.
- Another explicitly documented interpretation.

Determine which interpretation is implemented.

Verify:

- Selection of loaded deck members.
- Deck boundaries.
- Applicable member lengths.
- Tributary distribution.
- Load sharing among parallel deck members.
- Negative global Y direction.
- Total applied force.
- Resultant moment.
- Equivalent nodal load consistency.
- No duplication of structural self-weight.

Do not assume that every selected deck member should receive the full 5 kN/m if the declared value represents a total shared line load.

Conversely, do not divide the load arbitrarily if it is explicitly defined per member.

Document the existing interpretation and identify any ambiguity.

If the intended interpretation cannot be established from the project requirements or authorized assumptions, preserve the current behavior provisionally and request clarification before changing the physical load basis.

Ensure the Phase 3 persisted deck load parameter continues to work.

## 12. C3 — Railway live load

Audit the existing railway live-load generator.

The existing default parameter is reported as 3 kN/m.

Verify:

- Intended application region.
- Actual loaded members.
- Track or deck load interpretation.
- Tributary distribution.
- Direction.
- Equivalent nodal loads.
- Total applied force.
- Resultant moment.
- Relationship to the deck dead-load generator.

Determine whether C2 and C3 intentionally use the same application region with different magnitudes.

If they do, explain why similar arrow locations may be correct.

Do not invent an actual railway design loading standard, train loading model, axle arrangement, dynamic amplification factor, or impact allowance.

Clearly identify the current railway loading as a simplified academic assumption unless authoritative evidence establishes otherwise.

Do not introduce moving-load analysis during Phase 4 unless it is already supported and explicitly required.

Record moving-load analysis as a possible future enhancement rather than misrepresenting it as implemented.

## 13. C4 — Concentrated load investigation

Conduct a dedicated investigation of the existing C4 point-load case.

The existing total parameter is reported as 20 kN.

Determine whether the current implementation represents:

- One concentrated force at one location.
- Multiple concentrated forces at several locations.
- Concentrated member loads distributed according to tributary length.
- Equivalent nodal forces.
- Another documented academic load arrangement.

Inspect the actual generated load records.

Verify:

- Number of concentrated loads.
- Target members or nodes.
- Application positions.
- Individual magnitudes.
- Direction.
- Sum of all concentrated forces.
- Resultant moment.
- Equivalent nodal load formulation.
- Member station-force recovery.
- Correct treatment of load discontinuities.

Confirm whether the total applied force equals the intended 20 kN.

If multiple concentrated loads are intentionally used, ensure the GUI and reports do not misleadingly imply that only one point load exists.

Use accurate terminology such as distributed concentrated loads or multiple member point loads where justified by the actual implementation.

Preserve the existing case identifier for backward compatibility.

Do not arbitrarily replace the existing arrangement with a single 20 kN force.

If the intended load arrangement is unclear, document the alternatives and request separate authorization before changing the default physical loading.

Preserve the point-load station recovery corrections established in Phase 2.

## 14. C5 and C6 — Wind loading

Audit longitudinal and transverse wind loading separately.

Existing cases:

- C5 Wind X.
- C6 Wind Z.

Previously reported assumptions include:

- Wind speed approximately 24.8 m/s.
- Wind force coefficient approximately 1.30.
- A simplified relationship between longitudinal and transverse wind resultants.

Verify these values against the actual current source and documentation.

Do not assume they remain unchanged.

For each wind direction, identify:

- Wind parameter source.
- Existing pressure formulation.
- Applicable exposed structural components.
- Projected-area calculation.
- Treatment of member orientation.
- Treatment of deck area.
- Treatment of towers, chords, diagonals, and other framing.
- Existing treatment of shielding or overlapping projected areas.
- Actual force application locations.
- Distribution to members or nodes.
- Global resultant force.
- Global resultant moment.
- Any equivalent-load transfer assumptions.

Determine why the current wind visualization appears concentrated around the deck.

Distinguish between:

- Wind physically applied to deck members.
- Wind calculated from the wider bridge but transferred to deck nodes.
- Wind applied to individual exposed members.
- Wind represented by an equivalent resultant.
- Incorrect or incomplete application.

An equivalent distribution must not be described as direct member loading if it is not.

Where an existing simplified transfer is used, verify its mathematical consistency with its declared academic assumptions.

Do not invent exposure categories, enclosure classifications, aerodynamic coefficients, gust factors, shielding factors, wind pressure values, or historical bridge wind properties.

Do not change the default physical wind model without a documented basis and separate authorization.

Where credible physical inputs are unavailable:

- Preserve the existing provisional academic model.
- Disclose its limitations.
- Identify the missing inputs.
- Separate computational verification from physical validation.

Ensure the existing editable wind coefficient reaches the actual generator.

Add appropriate validation for invalid or nonfinite parameters.

## 15. C7 and C8 — Seismic loading

Audit longitudinal and transverse seismic loading separately.

Existing cases:

- C7 Seismic X.
- C8 Seismic Z.

The existing simplified seismic coefficient is reported as Cs = 0.10.

Verify the actual source and implementation.

Identify:

- Existing effective seismic weight definition.
- Included structural weight.
- Included superimposed permanent loads.
- Any included live-load contribution.
- Existing mass or weight distribution.
- Existing simplified force-distribution method.
- Target nodes or members.
- Direction.
- Total seismic force.
- Resultant moment.
- Treatment of deck-level mass lumping.
- Treatment of structural framing mass.
- Existing torsional or directional assumptions.

Verify that the mathematical implementation is consistent with its declared simplified academic method.

Determine why the seismic cases appear visually similar to the wind cases.

Similar force directions or application regions do not establish that the two generators are physically equivalent.

Ensure the documentation distinguishes:

- Wind loading based on aerodynamic assumptions.
- Seismic loading based on inertial or equivalent-static assumptions.

Do not invent seismic hazard parameters, response modification factors, importance factors, site classifications, response spectra, fundamental periods, or code-specific mass participation assumptions.

Do not claim response-spectrum analysis, modal analysis, or dynamic seismic analysis if the solver only performs simplified equivalent-static analysis.

Do not change the existing physical seismic assumptions without separate authorization.

If the current deck-level distribution is a provisional simplification, disclose it and quantify its implemented resultant without representing it as validated real-bridge behavior.

Ensure the editable seismic coefficient reaches the actual load generator.

## 16. C9 — Thermal loading

Conduct a dedicated thermal-load audit.

The existing temperature change is reported as +15°C.

Verify the actual default value and thermal expansion properties.

Distinguish:

- Temperature change.
- Thermal expansion coefficient.
- Thermal strain.
- Equivalent element load vector.
- Equivalent assembled nodal load vector.
- Actual support reactions.
- Actual resulting member internal forces.
- Actual resulting displacement.

Verify that the existing thermal implementation remains consistent with the independent free-expansion and restrained-expansion benchmarks.

Confirm that changing the temperature input changes the thermal analysis appropriately.

Determine whether the current temperature parameter is editable and persistent.

If it is hardcoded, implement a compatible editable project-level temperature-change parameter while preserving the existing default.

Ensure temperature changes invalidate affected analysis results and caches.

Investigate why the current C9 display highlights much of the bridge in red.

Determine whether the red display represents:

- Thermally affected members.
- Imposed temperature change.
- Equivalent thermal loads.
- Another existing display convention.

Do not allow the thermal display to imply structural failure or overheating merely because the members are red.

Provide accurate labeling of the existing display.

Equivalent thermal load vectors must not be described as actual external mechanical loads or actual restraint reactions.

Do not calculate a net thermal force by summing absolute values of opposing equivalent nodal forces and presenting that quantity as a physical resultant.

Preserve the verified thermal solver formulations unless a confirmed computational defect requires correction.

Reserve major thermal visualization improvements for Phase 8.

## 17. Supported manual load assignment

Audit existing manual load-assignment capabilities.

Implement or complete the minimum practical supported load-editing functionality needed for the academic software requirements.

Where the current solver supports the relevant formulation, provide:

- Nodal force assignment.
- Nodal moment assignment.
- Member point-load assignment.
- Uniformly distributed member-load assignment.
- Load-case selection.
- Load magnitude editing.
- Direction selection.
- Supported application-position editing.
- Deletion of assigned loads.
- Validation of referenced nodes and members.
- Persistence with the active project.

Clearly distinguish automatically generated loads from manually assigned loads.

Prevent accidental double counting between generated and manual loads.

For member point loads, validate the application position against the member length or normalized position convention.

For distributed loads, clearly identify the magnitude units and direction.

Do not implement unsupported load formulations by silently approximating them without disclosure.

If area-load transfer is required, audit the existing tributary transfer capabilities and implement only a mathematically defined, independently testable academic transfer method.

Do not invent shell elements, plate elements, or surface-load analysis capabilities.

Do not allow unrelated new models to inherit original bridge-specific load selections.

Preserve the existing nine default bridge load cases.

## 18. Editable load parameters and project persistence

Preserve the existing six editable parameters:

- Deck dead load.
- Railway live load.
- Total point load.
- Wind force coefficient.
- Seismic coefficient.
- Self-weight factor.

Verify that every control reaches the actual corresponding generator.

Add appropriate supported controls for other existing load parameters where justified, including the thermal temperature change.

If wind speed or another parameter is currently hardcoded, determine whether it can be safely exposed without changing the underlying physical model.

Preserve existing defaults.

Validate all inputs.

Do not silently clamp invalid engineering inputs to unrelated values.

Ensure supported parameters are:

- Displayed with units.
- Editable.
- Saved with the active project.
- Restored when reopening.
- Preserved by Save As.
- Included in analysis configuration signatures.
- Reflected in generated load tables.
- Reflected in reports.
- Reflected in renderer load data.

Changes must invalidate affected analytical results.

Preserve the Phase 3 unsaved-change protection and project isolation mechanisms.

## 19. Directional load cases

Audit the existing positive and negative directional loading capabilities.

Determine whether the current implementation supports:

- Positive longitudinal loading.
- Negative longitudinal loading.
- Positive transverse loading.
- Negative transverse loading.
- Reversal through signed combination factors.
- Separate directional load-case definitions.

For the declared linear academic solver, verify the supported sign-reversal and superposition behavior independently.

Do not automatically assume that reversing a load vector represents a physically valid reversed wind or seismic model in every situation.

Where opposite-direction loading is mathematically supported, provide an accurately described mechanism.

Do not silently change the nine default cases or existing combination definitions.

If additional directional cases are needed for a verified requirement, document their scope and obtain authorization before changing the default analysis scenario set.

## 20. Audit all load combinations

Inspect all existing 30 combination definitions.

Previously reported configuration:

- 12 LRFD combinations.
- 14 ASD combinations.
- 4 thermal-related combinations.
- 26 combinations executed by the default workflow.

Verify the actual current configuration.

For every combination, record:

- Combination identifier.
- Name.
- Classification.
- Included basic load cases.
- Signed factors.
- Directional interpretation.
- Source.
- Verification status.
- Execution status.
- Reason for exclusion if not executed.

Validate:

- Unique identifiers.
- Valid case references.
- Finite numeric factors.
- Supported combination types.
- Duplicate or conflicting definitions.
- Missing references.
- Empty combinations.
- Stale combination caches.

Preserve the Phase 2 combination-cache correction.

Changing a combination factor must cause the correct recomputation.

Ensure the combination data displayed in the GUI matches the data used by the solver.

Do not silently replace the existing combination table.

## 21. LRFD, ASD, and engineering reference verification

Audit the declared LRFD and ASD combinations against available authoritative references.

The existing interface identifies NSCP factors as illustrative or unverified.

Preserve that disclosure until verification is supported.

Do not fabricate NSCP 2015 provisions, clause numbers, tables, load factors, or quotations.

If an instructor-approved copy of the applicable standard is unavailable:

- Record the missing reference.
- Retain the existing factors as provisional academic assumptions.
- Verify the mathematical application of the factors.
- Clearly identify code compliance as unverified.

Distinguish the computational ability to combine loads from verification that the selected factors are appropriate for a real bridge.

Investigate whether the current combinations are appropriate for the declared academic scope.

Do not represent building-oriented loading provisions as automatically applicable to an actual railway bridge.

Any proposed substantive change to the default combination factors requires an authoritative basis and separate authorization.

## 22. Thermal combination applicability

Investigate the four thermal-related combination definitions.

Determine:

- Their actual factors.
- Their included load cases.
- Why they are excluded from the default execution workflow.
- Whether the solver can mathematically execute them.
- Whether their physical or regulatory applicability has been established.

Where mathematically supported, test them in isolated academic verification runs.

Do not automatically activate them in the default bridge workflow.

Maintain the distinction between:

- Defined combinations.
- Computationally executable combinations.
- Combinations selected for the default workflow.
- Combinations with verified engineering applicability.

Preserve the existing default execution of 26 combinations unless separately authorized.

## 23. Combination editing and persistence

Implement or complete practical editing of supported load combinations.

Required capabilities where compatible with the existing interface:

- View combination definitions.
- Inspect included cases and factors.
- Add a user-defined combination.
- Edit supported combination factors.
- Delete user-defined combinations safely.
- Validate references.
- Save and reopen project-specific combinations.
- Execute selected supported combinations.
- Identify unexecuted combinations.

Protect the original default combination definitions from accidental destructive modification.

Provide a clear distinction between default and user-defined combinations.

Ensure modifications invalidate the relevant combination results.

Do not unnecessarily invalidate unrelated basic-case solutions when reliable dependency tracking permits reuse.

Do not introduce nonlinear superposition or unsupported analysis methods.

## 24. Independent load resultant verification

Create a dedicated load-audit and resultant-verification capability.

For every basic case, verify applicable:

- Total global X force.
- Total global Y force.
- Total global Z force.
- Total global X moment.
- Total global Y moment.
- Total global Z moment.
- Reference point for moments.
- Number of loaded nodes.
- Number of loaded members.
- Number of individual load records.
- Applicable loaded length.
- Applicable loaded area.
- Distribution assumptions.
- Input parameters and units.

Distinguish physical load records from equivalent assembled vectors.

Verify consistency between the declared load application and the solver's assembled representation.

Use independent calculations for appropriate small academic benchmark models.

Do not rely solely on global equilibrium as proof that a load generator is physically correct.

A solver can satisfy equilibrium while using an incorrect load distribution.

Preserve existing global force, global moment, and joint equilibrium diagnostics.

## 25. Applied-load inspection and tables

Provide a practical method to inspect the actual loads used by the solver.

Integrate with the existing Loads tab or an appropriate existing interface.

Support inspection by:

- Load case.
- Node identifier.
- Member identifier.
- Load type.
- Direction.
- Magnitude.
- Application location.
- Units.

Display relevant totals and assumptions.

Provide searchable or filterable load records where practical.

Allow export of the actual supported load data to CSV.

Clearly distinguish:

- Original physical load assignments.
- Generated load records.
- Equivalent element or nodal vectors.
- Combined load vectors.
- Resulting support reactions.

Do not display fabricated per-member forces when only an equivalent nodal representation exists.

Preserve existing Copy Detail and export functionality.

The full MABE-inspired spreadsheet redesign remains assigned to Phase 7.

## 26. Load visualization consistency

Perform the minimum visualization corrections required to ensure the current display is not misleading.

Verify that displayed load symbols correspond to actual load records or an explicitly identified equivalent representation.

For every case, check:

- Correct direction.
- Correct application location.
- Correct case selection.
- Correct association with the active project.
- Correct response to changed parameters.
- Correct distinction between point and distributed loads.
- Correct distinction between thermal strain and mechanical loads.
- Correct handling of zero loads.
- Correct removal of previous-case overlays.

Do not generate decorative arrows that imply unsupported load application.

Do not change the analytical loading to match a desired screenshot.

Preserve the existing renderer availability.

Do not perform the complete OpenGL redesign during Phase 4.

Record unresolved graphical improvements in `RENDERER_REQUIREMENTS.md`, including:

- Shared load visualization data.
- Distinct case colors.
- Readable legends.
- Magnitude labels and units.
- Adjustable arrow density.
- Common-scale and normalized scaling.
- Point and distributed load symbols.
- Dedicated thermal display modes.
- Optional equivalent thermal load vectors.
- Selected-member and selected-node isolation.
- Camera preservation.
- Transparency and visibility.
- High-DPI picking.
- Matplotlib and OpenGL parity.

These remain mandatory Phase 8 requirements.

Do not mark deferred graphical work as implemented.

## 27. Solver integration and cache invalidation

Ensure all supported loads reach the actual solver.

Verify:

- Local-to-global transformations.
- Global-to-local transformations where applicable.
- Equivalent element load vectors.
- Global assembly.
- Boundary-condition handling.
- Member-force recovery.
- Support reactions.
- Thermal initial-strain handling.
- Signed linear superposition.
- Load configuration signatures.
- Combination cache invalidation.
- Project switching.
- Failed-analysis handling.

Preserve the verified Phase 2 solver formulations.

Preserve the Phase 2.5 effective torsional convention:

`J_effective = Iy + Iz`

Retain the documented provisional status.

Do not change catalog J values or torsional assumptions during Phase 4.

Preserve the Phase 3 project isolation and recoverable persistence mechanisms.

Ensure the solver never reuses incompatible load data from a previously opened project.

## 28. Reporting and export integration

Update existing reports and exports as necessary to reflect actual Phase 4 functionality.

Include applicable:

- Load-case definitions.
- Input parameters.
- Units.
- Load application assumptions.
- Loaded structural regions.
- Distribution methods.
- Resultant forces.
- Resultant moments.
- Combination definitions.
- Combination factors.
- Execution status.
- Engineering reference status.
- Provisional assumptions.
- Relevant limitations.
- Current analysis identity.

Ensure reports are generated from the active saved or current valid project as appropriate.

Do not allow stale results to be exported as current.

Preserve the existing independent benchmark fixtures.

Preserve the Phase 2.5 catalog and effective torsion disclosures.

Do not change the existing meaning of `J_m4`.

Generate updated load-audit companion CSVs where appropriate.

The complete calculation-report redesign and coordinated vector drawings remain assigned to Phase 10.

## 29. Independent automated testing

Preserve all 176 existing valid automated tests.

Add dedicated Phase 4 tests covering at minimum the following areas.

### Load representation

- Valid load types.
- Units and sign conventions.
- Invalid references.
- Invalid application positions.
- Nonfinite parameters.
- Zero loads.
- Coordinate transformations.

### Self-weight

- Independent member weight calculation.
- Different section areas.
- Different material unit weights.
- Different member lengths.
- Inclined-member loading.
- Individual assignment behavior.
- Prevention of duplicate loading.

### Deck and railway loads

- Correct selected application region.
- Correct declared line-load interpretation.
- Tributary distribution.
- Total resultant verification.
- No unintended duplication.

### Concentrated loads

- Single supported point-load benchmark.
- Multiple concentrated-load benchmark.
- Correct total applied force.
- Correct application positions.
- Equivalent nodal consistency.
- Station-force discontinuity preservation.

### Wind and seismic generators

- Independent mathematical checks of the declared academic formulas.
- Correct parameter forwarding.
- Correct global directions.
- Correct implemented distributions.
- Correct resultant calculation.
- No contamination between load cases.

Do not describe these tests as physical validation of the original bridge.

### Thermal loads

- Free thermal expansion.
- Fully restrained thermal response.
- Temperature parameter changes.
- Zero temperature change.
- Supported sign reversal.
- Persistence.
- Correct distinction between equivalent loads and resulting reactions.

### Combinations

- Independent signed superposition.
- Factor editing.
- Negative factors.
- Invalid case references.
- Cache invalidation.
- Correct execution status.
- Thermal combination computation where supported.

### Project integration

- Load persistence.
- Save As isolation.
- Fresh-process versus switched-project results.
- Stale-result protection.
- Failed-analysis protection.
- Correct load inspection data.
- Correct report and export identity.

Use independent academic benchmark calculations.

Do not use the same production load generator as its own sole reference.

Use temporary projects for destructive or experimental tests.

Do not modify the original bridge model during testing.

## 30. Full bridge regression and engineering impact assessment

After implementation, rerun the original full bridge model.

Verify the original:

- 861 nodes.
- 2,008 members.
- 16 supports.
- 14 section definitions.
- Material definitions.
- Member assignments.
- Geometry.
- Connectivity.
- Default torsional convention.

Compare against the Phase 3 baseline.

Reproduce the scope of the previous 2,666,982-component comparison where applicable.

Compare:

- Basic-case load vectors.
- Individual load records.
- Total applied forces.
- Total applied moments.
- Combination definitions.
- Combination factors.
- Combined load vectors.
- Nodal translations.
- Nodal rotations.
- Member end forces.
- Existing station forces.
- Support reactions.
- Global force equilibrium.
- Global moment equilibrium.
- Joint equilibrium.
- Solver diagnostics.

Exact agreement is preferred for unchanged functionality.

However, do not preserve a demonstrably incorrect computational result merely to obtain exact regression agreement.

For every changed numerical result caused by an authorized correction, document:

- Previous implementation.
- Confirmed defect.
- Independent reference.
- Corrected implementation.
- Affected load cases.
- Affected combinations.
- Previous and corrected values.
- Absolute differences.
- Relative differences where meaningful.
- Near-zero comparison handling.
- Impact on existing analysis outputs.
- Verification evidence.

Separate confirmed computational corrections from proposed changes to physical assumptions.

Do not silently implement the latter.

Preserve the existing comparison-only reproducibility handling for the SciPy condition estimator.

All executed scenarios must satisfy the applicable equilibrium and numerical acceptance criteria.

## 31. Windows GUI verification

Run controlled Windows GUI checks using the actual application.

Verify:

- Application startup.
- Existing bridge loading.
- All nine default load-case selections.
- Existing six editable load parameters.
- Newly implemented supported parameters.
- Parameter validation.
- Manual load editing where implemented.
- Load assignment persistence.
- Load inspection tables.
- Combination inspection.
- Combination editing where implemented.
- Analysis execution.
- Stale-result indication.
- Failed-analysis handling.
- Project switching.
- Matplotlib load overlays.
- OpenGL load overlays.
- Correct removal of previous-case overlays.
- Result tables.
- Load export.
- Calculation report generation.
- Clean application shutdown.

Use temporary project copies for modifications.

Capture actual evidence where practical.

Provide a separate human-operated manual GUI checklist.

Do not claim that automated Qt interactions establish complete human usability verification.

Preserve previous pending manual verification requirements.

## 32. Required C1–C9 audit report

Create:

`verification/PHASE_4_C1_C9_LOAD_AUDIT.md`

For each case, document:

1. Case identifier and name.
2. Intended academic purpose.
3. Actual generator.
4. Input parameters.
5. Units.
6. Loaded structural region.
7. Number and type of load records.
8. Distribution method.
9. Resultant force.
10. Resultant moment.
11. Existing visualization behavior.
12. Explanation of the user's screenshot observation.
13. Confirmed computational defects.
14. Implemented corrections.
15. Preserved assumptions.
16. Independent verification performed.
17. Physical validation limitations.
18. Engineering reference status.
19. Remaining visualization work.
20. Final verification status.

The report must explicitly answer whether the observed deck-only or bridge-wide arrows accurately represent the implemented loading.

Do not describe unresolved physical assumptions as confirmed engineering correctness.

## 33. Documentation and verification records

Create the following files or clearly documented equivalents:

- `verification/PHASE_4_LOAD_ARCHITECTURE_AUDIT.md`
- `verification/PHASE_4_C1_C9_LOAD_AUDIT.md`
- `verification/PHASE_4_LOAD_RESULTANTS.csv`
- `verification/PHASE_4_COMBINATION_AUDIT.csv`
- `verification/PHASE_4_ENGINEERING_REFERENCE_STATUS.md`
- `verification/PHASE_4_BENCHMARK_RESULTS.csv`
- `verification/PHASE_4_TEST_RESULTS.txt`
- `verification/PHASE_4_ANALYSIS_COMPARISON.md`
- `verification/PHASE_4_EQUILIBRIUM_REPORT.md`
- `verification/PHASE_4_GUI_VERIFICATION.md`
- `verification/PHASE_4_IMPLEMENTATION_REPORT.md`
- `verification/PHASE_4_CHANGED_FILES.md`
- `verification/PHASE_4_CHECKSUMS.txt`

Create or update:

`documentation/LOAD_MODEL.md`

Document:

- Supported load types.
- Units.
- Sign conventions.
- Default cases.
- Default assumptions.
- Load generation.
- Load distribution.
- Load editing.
- Project persistence.
- Combination editing.
- Equivalent loads.
- Thermal loading.
- Validation rules.
- Load inspection.
- Known limitations.
- Engineering reference status.

Update:

- `AGENTS.md`
- `DEVELOPMENT_PROGRESS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `VERIFICATION.md`
- `PROJECT_REQUIREMENTS.md`
- `RENDERER_REQUIREMENTS.md`
- `CHANGELOG.md`
- Existing user guide where affected.

For every changed source file, identify:

- File name.
- Changed functions or classes.
- Reason for modification.
- Previous behavior.
- New behavior.
- Numerical impact.
- Potential regression risks.
- Verification performed.

## 34. Engineering decision and blocker handling

Phase 4 may reveal that some existing load assumptions lack sufficient physical provenance.

Do not resolve this by inventing more realistic-looking values.

Classify findings as:

- Verified computational behavior.
- Confirmed computational defect.
- Corrected computational defect.
- Provisional academic assumption.
- Unverified engineering reference.
- Physical validation unavailable.
- Separate authorization required.
- Deferred graphical improvement.

If a physical assumption requires modification, prepare a decision record containing:

- Existing assumption.
- Reason for concern.
- Available evidence.
- Missing evidence.
- Proposed alternatives.
- Computational implications.
- Affected load cases and combinations.
- Required authorization.

Continue independently with unaffected software tasks.

Do not unnecessarily stop the entire phase because one physical assumption lacks validation.

Where possible, complete software verification for the declared provisional academic model while clearly identifying outstanding engineering validation.

Do not automatically classify a materially incomplete software implementation as verified.

## 35. Phase 4 acceptance criteria

Phase 4 software verification may be declared complete only when:

- All nine default load generators have been audited.
- Actual load application locations and directions are documented.
- Load magnitudes and units are verified computationally.
- Existing self-weight uses the active individual assignments.
- Deck and railway load interpretations are documented.
- C4 concentrated-load distribution is explicitly identified.
- Wind and seismic generators are separately documented.
- Thermal loading is correctly distinguished from mechanical loading.
- Supported load parameters reach the actual generators.
- Supported load settings persist correctly.
- All 30 existing combination definitions have been audited.
- The default execution scope is explicitly documented.
- Combination factors are mathematically applied correctly.
- Unverified code provisions remain clearly identified.
- Supported manual load assignments function correctly.
- Applied-load inspection and exports reflect actual solver inputs.
- Load visualization does not knowingly misrepresent the analytical data.
- All 176 previous valid tests pass.
- All new Phase 4 tests pass.
- All 548 existing independent benchmark checks remain passing.
- Full bridge regression and impact assessment are completed.
- All executed scenarios satisfy applicable equilibrium checks.
- No unexplained numerical regression remains.
- No known critical Phase 4 software defect remains.
- The C1–C9 audit is completed.
- Persistent documentation is updated.
- Interruption recovery records are maintained.
- A recoverable cumulative backup is created.

Manual GUI verification may remain separately pending if clearly disclosed.

Physical validation and regulatory compliance may remain unverified for the declared academic assumptions.

Do not confuse software acceptance with certification of the original bridge.

## 36. Local commit and cumulative archive

After successful automated verification, inspect the complete Git diff.

Verify:

- No unintended geometry changes.
- No unintended connectivity changes.
- No unauthorized material or section changes.
- No unauthorized support changes.
- No unauthorized torsional assumption changes.
- No unrelated source modifications.
- No unnecessary dependencies.
- No tracked virtual environment.
- No tracked Python caches.
- No temporary test projects.
- No credentials or sensitive environment data.
- No accidental deletion of historical verification records.

Create a local commit using an appropriate message, preferably:

`Implement verified load generation, load assignment, and combination management`

Create the cumulative verified archive outside the repository:

`C:\Projects\Forth_Bridge_Phase4_Verified.zip`

Include all required cumulative:

- Source code.
- Model databases.
- Project configuration.
- Load definitions.
- Combination definitions.
- Tests.
- Documentation.
- Verification records.
- Required application assets.

Exclude unnecessary caches, virtual environments, credentials, and temporary artifacts.

Verify archive integrity.

Record its SHA-256 checksum.

Preserve previous protected backups.

If software acceptance remains materially incomplete, create an accurately labeled partial checkpoint and partial archive instead.

Do not push or merge.

## 37. Required final implementation report

At completion, provide a detailed report containing:

1. Phase 4 completion status.
2. Repository path.
3. Active branch.
4. Starting baseline commit.
5. New local commit.
6. Working tree status.
7. Protected backup location.
8. Load architecture audit findings.
9. C1 self-weight findings.
10. C2 deck dead-load findings.
11. C3 railway live-load findings.
12. C4 concentrated-load findings.
13. C5 longitudinal wind findings.
14. C6 transverse wind findings.
15. C7 longitudinal seismic findings.
16. C8 transverse seismic findings.
17. C9 thermal-load findings.
18. Explanation of all nine screenshot observations.
19. Implemented load-editing capabilities.
20. Implemented parameter controls.
21. Load persistence verification.
22. Directional loading capabilities.
23. Combination audit findings.
24. LRFD and ASD reference status.
25. Thermal combination execution status.
26. Applied-load inspection capabilities.
27. Load visualization corrections.
28. Confirmed computational defects corrected.
29. Files and functions modified.
30. Existing tests preserved.
31. New tests added.
32. Total tests passed, failed, errored, and skipped.
33. Independent benchmark results.
34. Full bridge numerical regression results.
35. Numerical impact of authorized corrections.
36. Global force and moment equilibrium results.
37. Joint equilibrium results.
38. Windows GUI verification results.
39. Report and export verification results.
40. Engineering assumptions preserved.
41. Engineering decisions awaiting authorization.
42. Physical validation limitations.
43. Manual GUI verification remaining.
44. Deferred Phase 7 and Phase 8 improvements.
45. Interruption recovery record location.
46. Cumulative archive location.
47. Archive SHA-256 checksum.
48. Whether Phase 5 is ready for separate authorization.

Include actual verification evidence and corresponding file paths.

Do not invent completion percentages, passing tests, or engineering compliance.

## 38. Execution instruction

Proceed with the authorized Phase 4 implementation now.

Work sequentially through the requirements.

Do not stop after producing an implementation plan.

Directly inspect, implement, integrate, test, debug, verify, document, commit locally, and archive the authorized work.

Maintain the permanent interruption recovery record throughout implementation.

Pause only for genuine blockers, unexpected baseline discrepancies, unresolved substantive engineering decisions, or consequential operations outside the authorized scope.

Continue unaffected software tasks when possible.

Do not begin Phase 5 without separate user authorization.

END OF PHASE 4 INSTRUCTIONS.