# PHASE 3 — MODEL EDITOR, PROJECT PERSISTENCE, DATA VALIDATION, AND PROJECT ISOLATION

## 1. Authorization and development role

You are authorized to execute Phase 3 of the Forth Bridge Structural Software Development Master Agenda.

Act as the implementation developer, structural analysis software developer, quality assurance engineer, and regression testing engineer for this academic software project.

This is an implementation task, not a planning-only task.

Directly implement all authorized changes in the actual project files. Integrate every completed function with the existing application, test it, resolve detected defects, and preserve the cumulative development baseline.

Do not merely provide suggested code, pseudocode, implementation instructions, or descriptions of functionality.

The application is an academic structural analysis model. Do not represent it as certified software for real-world bridge design, construction, or safety assessment.

## 2. Authorized workspace and baseline

Use the following unified repository:

`C:\Projects\Forth_Bridge_Project`

Expected current branch:

`phase-2.5-torsion-closeout`

Expected baseline commit:

`7dac5aecf70be39a3894297c0f4eb90acd783464`

Create the following development branch from the verified baseline:

`phase-3-model-editor`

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

Verify the actual installed versions before implementation.

Preserve the PyQt6 6.10.2 compatibility pin.

If Git is unavailable through PATH, locate the existing GitHub Desktop bundled Git executable.

Do not install unnecessary dependencies.

Do not push, merge, publish, force-push, rewrite existing history, or start Phase 4.

## 3. Permanent development rules

Follow these rules throughout implementation:

1. Preserve what works.
2. Fix what is incorrect.
3. Add what is missing.
4. Improve only what is necessary.
5. Verify everything affected.
6. Implement all authorized changes directly in the actual files.
7. Do not unnecessarily refactor, rename, reorganize, or replace existing working functions.
8. Preserve existing public function signatures wherever practical.
9. Preserve working solver formulations unless a confirmed defect requires correction.
10. Preserve the original bridge geometry, connectivity, material properties, section properties, support assumptions, and default load assumptions.
11. Do not fabricate engineering properties, analysis results, verification evidence, or code compliance.
12. Do not weaken tests merely to make them pass.
13. Do not suppress meaningful errors or warnings.
14. Obtain separate authorization for substantive engineering assumption changes.
15. Clearly distinguish implemented, automatically verified, manually verified, provisional, and blocked functionality.

## 4. Read and preserve project governance

Before implementation, inspect the actual repository and read all applicable governance and verification documents, including:

- `AGENTS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `VERIFICATION.md`
- `PROJECT_REQUIREMENTS.md`
- `RENDERER_REQUIREMENTS.md`
- `CHANGELOG.md`
- `documentation/MODEL_DATABASE.md`
- `documentation/TORSIONAL_MODELING_ASSUMPTION.md`
- `documentation/phase_instructions/PHASE_1.md`
- `documentation/phase_instructions/PHASE_2.md`
- Existing Phase 2.5 instructions and verification records
- Existing installation instructions and user guides

Locate equivalent files if their actual names differ.

Save this complete Phase 3 instruction in:

`documentation/phase_instructions/PHASE_3.md`

Treat the repository documentation as the persistent development record.

Do not depend on previous chat history to recover essential development requirements.

## 5. Baseline verification and protected backup

Before changing source code:

- Verify the current repository path.
- Verify the branch and complete commit hash.
- Verify the working tree is clean.
- Inspect existing Git history and remote configuration.
- Verify that the Phase 2.5 baseline is recoverable.
- Preserve existing protected archives.
- Create a protected pre-Phase-3 backup outside the working repository.
- Record the backup checksum.
- Create the authorized Phase 3 branch.
- Run the complete existing automated test suite.
- Run the independent analytical benchmarks.
- Run the default full bridge analysis.
- Record baseline execution times, warnings, diagnostics, and numerical results.

Expected Phase 2.5 baseline:

- 167 automated tests passing.
- 548 independent benchmark response checks passing.
- 861 nodes.
- 2,008 members.
- 16 supports.
- 14 section definitions.
- Existing nominal BridgeSteel material definition.
- 9 basic load cases.
- 30 defined combinations.
- 26 combinations executed by the default workflow.
- 35 total executed analysis scenarios.
- 2,410,434 numerical components previously matched against Phase 2.

Investigate any unexpected baseline discrepancy before proceeding.

Do not overwrite or discard existing user modifications.

## 6. Audit existing project and model architecture

Inspect all relevant source files and actual database locations, including:

- `bridge_app.py`
- `bridge_core.py`
- `model_editor.py`
- `bridge_render.py`
- `bridge_results.py`
- `bridge_reports.py`
- `forth_bridge_calculation_report.py`
- `gl_viewer.py`
- Existing database loading and validation modules
- Existing project persistence functions
- Existing tests
- Existing model CSV files

Identify:

- How the active project is represented.
- How project paths are resolved.
- How nodes and members are loaded.
- How supports, materials, and sections are resolved.
- How individual member assignments are stored.
- How model changes propagate to the solver.
- How both renderers obtain model geometry.
- How load generators access the active model.
- How analysis results and stiffness matrices are cached.
- How reports obtain their model and analysis data.
- Whether global variables or imported module state can retain information from a previous project.
- Which model editing functions already exist and work correctly.
- Which required functions are missing or defective.

Reuse existing working architecture wherever possible.

Create a clear audit record before making major modifications.

## 7. Project data architecture

Establish a consistent active-project data representation using the existing architecture where practical.

The active project must consistently identify:

- Project name and location.
- Node records.
- Member records.
- Support records.
- Section definitions.
- Material definitions.
- Individual member assignments.
- Supported load configuration.
- Supported combination configuration.
- Torsional modeling convention.
- Visual context data where applicable.
- Project modification state.
- Analysis validity state.

Maintain one authoritative active model representation or an equivalent synchronized architecture.

Prevent the solver, GUI, renderer, and reporting modules from unintentionally using different model versions.

Avoid introducing unnecessary frameworks or large architectural rewrites.

Maintain backward compatibility with valid existing bridge project files.

If project metadata or schema versioning is required, implement a minimal documented format.

Do not silently reinterpret existing project data.

## 8. Node editor

Implement or complete functional node editing.

Required operations:

- View all nodes in a structured table.
- Add a node.
- Edit an existing node.
- Delete an unreferenced node.
- Select a node by its identifier.
- Search and filter node records.
- Edit coordinates with clearly identified units.
- Display the selected node in the active model view where supported.
- Validate changes before applying them.
- Save changes to the active project.
- Reopen and recover the saved values.

Validate:

- Unique node identifiers.
- Valid numeric coordinates.
- Finite coordinate values.
- Missing identifiers.
- Coincident or duplicate-coordinate nodes.
- Isolated nodes.
- References from connected members, supports, and loads.

Do not silently merge coincident nodes.

Do not silently delete connected members or supports when deleting a node.

For referenced nodes, block deletion and explain the dependencies unless an explicit, safely confirmed dependency-handling operation is supported.

Preserve the original 861-node bridge dataset.

Perform destructive editing tests only in temporary project copies.

## 9. Member editor

Implement or complete functional member editing.

Required operations:

- View all members.
- Add a member.
- Edit a member.
- Delete a member.
- Edit start and end node references.
- Edit supported member group information.
- Assign a valid section.
- Assign a valid material.
- Inspect member length.
- Inspect supported local-axis information.
- Select and highlight members where existing renderer capabilities permit.
- Search and filter member records.
- Save and reopen member changes.

Validate:

- Unique member identifiers.
- Existing start and end nodes.
- Distinct start and end nodes.
- Nonzero member length.
- Valid section references.
- Valid material references.
- Duplicate or overlapping connectivity.
- Supported element formulations.
- Supported member orientation data.
- Unsupported release definitions.

Do not automatically reject legitimate parallel members solely because their connectivity matches another member; identify them for explicit validation according to the model schema.

Do not introduce unsupported end-release behavior.

Phase 2 established that unsupported end releases must be rejected rather than silently ignored. Preserve that protection.

Preserve all original 2,008 bridge members and their existing assignments.

## 10. Support editor

Implement or complete support editing using the validated six-degree-of-freedom database established in Phase 1.

Support restraint fields:

- UX
- UY
- UZ
- RX
- RY
- RZ

Use the existing convention:

- 0 = free
- 1 = restrained

Required operations:

- View support records.
- Add a support at a valid node.
- Edit individual restraints.
- Remove a support.
- Inspect the associated node.
- Display supported restraint information.
- Save and reopen the edited support database.

Validate:

- Existing node references.
- Duplicate support records.
- Valid restraint values.
- Missing or malformed fields.
- Unsupported restraint types.

Retain Phase 2 instability and mechanism diagnostics.

Do not introduce elastic springs, support settlements, nonlinear supports, or other unsupported boundary conditions during this phase.

Preserve the original 16 support records and their provisional restraint assumptions.

## 11. Section editor

Implement or complete editing of the validated section database.

Support all existing section properties, including applicable fields for:

- Section identifier.
- Section name or description.
- Section classification.
- Cross-sectional area.
- Iy.
- Iz.
- Catalog J.
- Existing known section dimensions.
- Property source and verification status.

Required operations:

- Add a valid section.
- Edit an existing section.
- Duplicate a section under a unique identifier.
- Delete an unused section.
- Assign a section to individual members.
- Inspect members using a selected section.
- Save and reopen section definitions.

Validate numeric values, units, finite values, required positive properties, and references.

Block deletion of referenced sections unless the references are explicitly and validly reassigned.

Do not fabricate unknown section dimensions or section properties.

Preserve all 14 original section definitions.

Preserve the Phase 2.5 distinction between catalog J and effective torsional J.

The authorized default convention remains:

`J_effective = Iy + Iz`

This is a provisional academic modeling assumption, not a physically verified Saint-Venant torsion constant for the original bridge.

Do not replace the convention or change catalog J values without separate authorization.

## 12. Material editor

Implement or complete editing of the validated material database.

Support existing material properties and metadata, including where available:

- Material identifier.
- Material name.
- Material classification.
- Elastic modulus E.
- Shear modulus G.
- Yield strength Fy.
- Ultimate strength Fu.
- Unit weight.
- Poisson's ratio.
- Thermal expansion coefficient.
- Property source.
- Verification status.

Required operations:

- Add a material.
- Edit a material.
- Duplicate a material.
- Delete an unused material.
- Assign materials to members.
- Inspect members using a selected material.
- Save and reopen material definitions.

Validate required properties and their units.

Do not silently recalculate G from E and Poisson's ratio or overwrite existing independent material properties.

Identify potentially inconsistent properties through meaningful diagnostics.

Preserve the existing nominal BridgeSteel material and its provisional assumptions.

Do not introduce unsupported nonlinear material behavior or unverified material design capacities.

## 13. Individual and bulk member assignments

Provide functional assignment controls for:

- Member section.
- Member material.
- Existing supported member grouping.

Support individual assignment and practical multi-member assignment where compatible with the existing interface.

Before applying bulk changes:

- Identify the affected members.
- Validate the proposed section or material.
- Show or otherwise clearly communicate the affected record count.
- Require confirmation for consequential bulk changes.
- Preserve unrelated member properties.

After applying changes:

- Update the active model.
- Refresh property displays.
- Refresh affected renderer data.
- Mark analysis results stale.
- Invalidate affected stiffness and load caches.
- Persist the changes when saved.

Verify that changing one member does not unintentionally modify every member belonging to its original group.

## 14. Coordinate system consistency

Conduct a dedicated coordinate-system audit.

The documented solver convention is:

- Global X = longitudinal.
- Global Y = vertical.
- Global Z = transverse.

Earlier project source used a CSV-to-solver coordinate mapping involving `(x_m, z_m, y_m)`.

Inspect the actual current implementation rather than assuming this mapping remains unchanged.

Verify consistency across:

- CSV loading.
- Node editor input.
- Node editor display.
- CSV writing.
- Solver coordinates.
- Matplotlib coordinates.
- OpenGL coordinates.
- Member lengths.
- Local-axis transformations.
- Load directions.
- Support directions.
- Report coordinates.
- Project reopening.

Use a temporary asymmetric test model with distinct X, Y, and Z coordinates to detect accidental coordinate swapping.

Perform repeated save-and-reopen cycles.

Verify that coordinates do not change unexpectedly during round trips.

Preserve the original bridge geometry exactly.

Document the authoritative coordinate convention and every required conversion.

If an existing coordinate mapping defect is confirmed, correct it using the smallest appropriate change and add a dedicated regression test.

## 15. Project lifecycle: New, Open, Save, Save As

Implement or complete functional project lifecycle operations.

### New Project

Allow creation of a valid new project using an appropriate minimal project structure.

Do not automatically insert the full Forth Bridge model into every new project.

An empty project may be saved and edited, but analysis must be blocked until a valid analyzable model exists.

Ensure required database files and metadata are created correctly.

### Open Project

Allow opening a valid project directory or supported project file.

Validate the candidate project before replacing the active project.

If opening fails:

- Preserve the previous valid active project.
- Explain the failure.
- Do not leave partially loaded model state.
- Do not retain mixed data from both projects.

### Save Project

Persist the current model and supported project settings.

Use safe file-writing procedures.

Prevent partial or corrupt multi-file saves wherever practical through staging, validation, backup, and rollback procedures.

Do not report a successful save if any required operation failed.

### Save Project As

Allow saving the active model into a separate project location.

Preserve required project data.

Do not unintentionally overwrite the original project.

Ensure the new project can be opened independently.

Verify that subsequent edits in the copied project do not modify the original project.

Handle existing destination paths, permission failures, invalid paths, and interrupted operations appropriately.

## 16. Unsaved changes and editing protection

Maintain a reliable modified or dirty state.

Mark the project modified after successful model edits.

Distinguish:

- Unsaved project changes.
- Stale analysis results.
- Invalid model state.
- Current valid analysis results.

These are separate states.

When closing, opening another project, or creating a new project with unsaved changes, provide appropriate choices:

- Save.
- Discard.
- Cancel.

Cancel must preserve the current project and its edits.

A failed save must not silently discard unsaved changes.

Avoid marking the project modified for purely visual operations such as camera rotation, zooming, or selecting members, unless an explicitly persistent view setting is changed.

## 17. Comprehensive model validation

Integrate existing Phase 1 database validation and Phase 2 solver diagnostics into the model editing workflow.

Validate applicable conditions, including:

- Missing required files.
- Malformed CSV records.
- Duplicate identifiers.
- Missing node references.
- Missing material references.
- Missing section references.
- Invalid support references.
- Invalid restraint values.
- Invalid numeric properties.
- Nonfinite coordinates or properties.
- Zero-length members.
- Isolated nodes.
- Disconnected components.
- Coincident nodes.
- Unsupported end releases.
- Invalid load references.
- Invalid combination references.
- Insufficient restraints.
- Structural mechanisms.
- Singular stiffness matrices.
- Poor conditioning.

Distinguish blocking errors from nonblocking warnings.

Include useful diagnostics identifying the relevant file, record, field, node, or member.

Do not silently repair engineering data without authorization.

Do not permit analysis of a model containing blocking validation errors.

Allow incomplete models to be edited where appropriate without falsely representing them as analyzable.

## 18. Analysis invalidation and result consistency

Implement or verify a reliable analysis invalidation mechanism.

Analysis results must become stale when analysis-affecting data changes, including:

- Node coordinates.
- Member connectivity.
- Member additions or deletions.
- Support restraints.
- Section assignments.
- Material assignments.
- Section stiffness properties.
- Material stiffness properties.
- Unit weight.
- Thermal expansion properties.
- Effective torsional convention.
- Applicable load parameters.
- Combination factors.
- Other analysis-affecting project settings.

After invalidation:

- Do not present old results as current.
- Do not display stale force diagrams as newly calculated results.
- Do not generate reports containing stale results without explicit, unmistakable handling.
- Do not export stale results as current results.
- Prevent stale result tables from being associated with the wrong model.
- Refresh the analysis status indicator.

A successful analysis must associate results with the correct active model revision and analysis configuration.

A failed analysis must not restore or expose previous results as current.

Preserve the Phase 2 and Phase 2.5 failed-analysis protections.

Purely visual operations must not unnecessarily invalidate valid analytical results.

## 19. Cache isolation and project switching

Audit every applicable cache, including:

- Model database caches.
- Member geometry caches.
- Element stiffness caches.
- Global stiffness caches.
- Load-vector caches.
- Combination caches.
- Result caches.
- Station-force caches.
- Envelope caches where existing.
- Renderer geometry caches.
- Member selection and property caches.
- Reporting data caches.

Ensure project switching cannot reuse incompatible data from the previous project.

Use model revision identifiers, project identity, configuration signatures, or equivalent reliable mechanisms.

Preserve the Phase 2.5 separation between legacy and catalog torsional stiffness conventions.

Do not disable all caching unnecessarily.

Invalidate only the appropriate caches where reliable dependency tracking exists.

Test project switching with:

- Two projects using different geometry.
- Two projects using the same identifiers but different properties.
- Two projects using different supports.
- Two projects using different material assignments.
- Two projects using different section assignments.
- Two projects using different load configurations.

Compare each switched-project analysis against an independent fresh-process analysis of the same project.

## 20. Load configuration compatibility

Preserve all existing nine load cases and their default behavior.

Preserve the six existing editable load controls:

- Deck dead load.
- Railway live load.
- Total point load.
- Wind force coefficient.
- Seismic coefficient.
- Self-weight factor.

Ensure these settings continue to reach the actual load generators.

Where the existing project format supports persistent load settings, ensure they are saved and restored correctly.

If persistence is missing, implement the minimum compatible project-level persistence needed for reliable reopening.

Preserve the existing 30 combination definitions and the default execution of 26 combinations.

Do not change the physical distribution of C1–C9 during Phase 3 solely because of their visual appearance.

Do not change wind, seismic, thermal, or NSCP assumptions without separate authorization.

If model editing exposes a hardcoded dependency on the original bridge, identify it and provide safe validation or an appropriate compatible correction.

Do not apply bridge-specific loads to unrelated new models without a valid application basis.

Record unresolved load-generator limitations for Phase 4.

## 21. GUI integration

Integrate all implemented model editing functions into the actual PyQt6 application.

Use the existing Model Data menu and existing interface organization wherever practical.

Provide accessible editing functions for:

- Nodes.
- Members.
- Supports.
- Sections.
- Materials.
- Assignments.
- Project creation.
- Project opening.
- Project saving.
- Save As.
- Model validation.

Ensure controls perform real operations.

Do not create placeholder buttons or decorative functionality.

Maintain consistent selection, validation feedback, and model status.

Preserve the existing working interface, including:

- Loads tab.
- Validation tab.
- Combinations tab.
- Results tab.
- Model tab.
- Existing analysis controls.
- Existing load controls.
- Existing renderer settings.
- Existing keyboard shortcuts.

Do not perform the major MABE-inspired interface redesign during Phase 3.

That remains assigned to Phase 7.

## 22. Matplotlib and OpenGL integration

Ensure both existing renderers obtain geometry and applicable display information from the active project.

Verify:

- Node additions and edits.
- Member additions and edits.
- Member deletion.
- Support changes.
- Section assignments.
- Material assignments.
- Model reopening.
- Project switching.
- Selection reset when selected records no longer exist.
- Refresh after model changes.

Preserve camera settings where appropriate during ordinary editing.

Do not preserve incompatible selection or geometry state across different projects.

Do not undertake the full OpenGL renderer redesign during this phase.

Preserve Matplotlib and OpenGL availability.

The authorized OpenGL default-renderer transition remains assigned to Phase 8 after renderer parity and stability verification.

## 23. Reporting and export integration

Ensure existing report and export functions use the correct active project and current analysis results.

Verify that reports and exports correctly identify:

- Active project.
- Node and member counts.
- Support records.
- Section assignments.
- Material assignments.
- Relevant load configuration.
- Analysis status.
- Torsional modeling convention.
- Existing modeling limitations.

Preserve the Phase 2.5 disclosure of catalog J and effective J.

Do not change the existing meaning of the `J_m4` export column.

Generate reports from temporary edited projects and compare their numerical content against independent fresh-process results.

Ensure reports do not accidentally use the original bridge database when another project is active.

Do not undertake the complete calculation-report redesign or vector drawing development during Phase 3.

Those remain assigned to later phases.

## 24. Mandatory addition to the master agenda: C1–C9 load observations

The user manually inspected the nine load cases and identified concerns about load distribution and visualization.

Record these observations in the actual project documentation.

These are investigation requirements, not confirmed numerical defects.

### Phase 4 — Engineering load verification additions

C1 Self-weight:

- Verify gravity loading on every applicable structural member.
- Verify member weight from material unit weight, area, and length.
- Verify negative global Y direction.
- Prevent double counting.

C2 Deck dead load:

- Verify the intended deck-only application region.
- Verify tributary distribution and the declared 5 kN/m input.
- Distinguish additional permanent deck loading from structural self-weight.

C3 Railway live load:

- Verify the intended deck-only application region.
- Verify the declared 3 kN/m academic assumption.
- Document the difference between simplified railway loading and actual railway design loading.

C4 Point load:

- Determine whether the existing 20 kN total represents one concentrated load or multiple distributed concentrated loads.
- Inspect the actual application locations.
- Verify that all concentrated forces sum to the intended total.
- Distinguish nodal loads, member point loads, and distributed loads.
- Correct misleading terminology where justified.

C5 Wind X and C6 Wind Z:

- Audit the actual exposed structural components.
- Verify projected-area calculations.
- Verify longitudinal and transverse directions.
- Determine whether loads are applied directly to exposed members or through equivalent nodal distributions.
- Investigate whether deck-level concentration is justified.
- Independently verify resultant forces and resultant moments.
- Document provisional wind coefficients and assumptions.

C7 Seismic X and C8 Seismic Z:

- Audit the actual effective seismic weight.
- Verify the simplified seismic coefficient method.
- Investigate mass distribution throughout the structural system.
- Determine whether deck-level lumping is intentional and justified.
- Verify force directions, distributions, resultants, and moments.
- Distinguish seismic mass-based loading from wind pressure-based loading.

C9 Temperature:

- Verify the declared +15°C temperature change.
- Verify thermal strain and equivalent load formulations.
- Distinguish imposed thermal strain from externally applied mechanical forces.
- Verify free and restrained thermal response.
- Audit temperature input editability.
- Preserve independently verified thermal benchmarks.

All nine load cases must eventually be verified against their actual solver inputs rather than screenshots alone.

Do not fabricate NSCP compliance or alter engineering assumptions merely to improve visual appearance.

### Phase 5 — Results additions

- Verify thermal displacement, reactions, and internal forces.
- Distinguish externally applied loads from resulting member forces.
- Preserve signed force and displacement conventions.
- Ensure equivalent thermal load vectors are not confused with actual thermal restraint results.

### Phase 7 — Interface additions

- Improve load inspection and editing controls.
- Provide accessible applied-load information.
- Provide appropriate load tables and selected-member or selected-node inspection.
- Improve organization of load information without unnecessarily replacing existing working functions.

### Phase 8 — Renderer additions

Implement the following during the authorized renderer phase:

- Consistent load visualization data shared by Matplotlib and OpenGL.
- Distinct load-case colors.
- Clear load legends.
- Correct arrow directions and application locations.
- Optional load magnitude labels and units.
- Common-scale and normalized arrow scaling modes.
- Adjustable arrow density and size.
- Distinct point, nodal, and distributed load symbols.
- Dedicated thermal visualization modes.
- Separate optional equivalent thermal load vectors.
- Temperature labels and affected-member highlighting.
- Clear distinction between temperature coloring and structural failure coloring.
- Selected-member and selected-node load isolation.
- Camera preservation when switching load cases.
- Transparency and visibility controls.
- Readable global axis indicators.
- Verification of displayed loads against actual solver inputs.

Preserve all previously authorized OpenGL parity requirements.

Update:

- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `RENDERER_REQUIREMENTS.md`
- `PROJECT_REQUIREMENTS.md` where applicable

Record these additions as pending later-phase requirements.

Do not mark them implemented during Phase 3.

## 25. Independent automated testing

Preserve all 167 existing valid automated tests.

Add dedicated Phase 3 tests covering at minimum:

### Model editing

- Node creation, editing, and deletion.
- Member creation, editing, and deletion.
- Support restraint editing.
- Section creation and editing.
- Material creation and editing.
- Individual member assignments.
- Bulk assignments where implemented.
- Referenced-record deletion protection.

### Validation

- Duplicate identifiers.
- Invalid references.
- Nonfinite coordinates.
- Invalid properties.
- Zero-length members.
- Unsupported releases.
- Malformed project data.
- Invalid support records.

### Persistence

- New project creation.
- Save and reopen.
- Save As.
- Repeated coordinate round trips.
- Original project preservation.
- Invalid project opening.
- Failed-save handling.
- Unsaved changes protection.

### Numerical integration

Use small independent academic benchmark models to verify that editing relevant properties produces the expected analytical changes.

Examples:

- Changing member length.
- Changing elastic modulus.
- Changing section area.
- Changing bending stiffness.
- Changing support restraints.
- Changing material unit weight.

Compare against independently established analytical reference values.

Do not use the same solver implementation as its own sole reference.

### Project isolation

- Fresh analysis versus switched-project analysis.
- Repeated A-to-B-to-A switching.
- Same identifiers with different properties.
- Cache invalidation after edits.
- Failed-analysis result invalidation.
- Correct renderer model identity.
- Correct report and export model identity.

All tests must be reproducible.

Use temporary directories and test project copies.

Do not modify the original bridge model during destructive tests.

## 26. Full bridge numerical regression

After implementation, rerun the complete original bridge model.

Compare against the protected Phase 2.5 baseline.

Verify:

- 861 nodes.
- 2,008 members.
- 16 supports.
- 14 section definitions.
- Existing material definitions.
- All original individual assignments.
- Original geometry and connectivity.
- Original default load assumptions.
- 9 basic load cases.
- 30 combination definitions.
- 26 executed combinations.
- 35 executed scenarios.
- Applied load vectors.
- Nodal displacements.
- Nodal rotations.
- Member end forces.
- Support reactions.
- Existing station-force results where available.
- Global force equilibrium.
- Global moment equilibrium.
- Joint equilibrium.
- Solver diagnostics.

Use the previously verified 2,410,434-component comparison as a reference and reproduce its scope.

Compare additional data if required by Phase 3.

Exact numerical agreement is preferred for unchanged model behavior.

Use justified tolerances where exact agreement is inappropriate.

Preserve the documented comparison-only random seed handling for SciPy condition-estimator reproducibility without unnecessarily changing production behavior.

Investigate every unexplained numerical difference.

Do not change valid baseline results merely to satisfy a visual or interface preference.

If a confirmed existing defect requires a numerical change, document its cause, independent verification, affected results, and engineering implications.

Obtain separate authorization if the correction changes substantive engineering assumptions.

## 27. Windows GUI verification

Run controlled Windows GUI checks using the actual application.

Verify:

- Application startup.
- Existing bridge opening.
- New project creation.
- Node editing.
- Member editing.
- Support editing.
- Section editing.
- Material editing.
- Assignment changes.
- Model validation.
- Save and reopen.
- Save As.
- Unsaved changes handling.
- Invalid project handling.
- Stale result indication.
- Successful reanalysis.
- Failed-analysis handling.
- Project switching.
- Matplotlib refresh.
- OpenGL refresh.
- Existing load controls.
- Existing load-case selection.
- Existing combination selection.
- Existing result tables.
- Report generation.
- Clean application shutdown.

Use temporary project copies for modifications.

Record actual evidence of controlled checks.

Do not claim that simulated Qt interactions establish complete human usability verification.

Provide a separate manual GUI verification checklist for the user.

Preserve previous pending manual verification items.

## 28. Documentation and verification records

Update the persistent project documentation.

Create the following verification records or clearly documented equivalent files:

- `verification/PHASE_3_MODEL_EDITOR_AUDIT.md`
- `verification/PHASE_3_IMPLEMENTATION_REPORT.md`
- `verification/PHASE_3_TEST_RESULTS.txt`
- `verification/PHASE_3_ANALYSIS_COMPARISON.md`
- `verification/PHASE_3_PROJECT_ISOLATION_REPORT.md`
- `verification/PHASE_3_COORDINATE_ROUNDTRIP_REPORT.md`
- `verification/PHASE_3_GUI_VERIFICATION.md`
- `verification/PHASE_3_CHANGED_FILES.md`
- `verification/PHASE_3_CHECKSUMS.txt`

Create or update appropriate documentation explaining:

- Project directory structure.
- Project file format.
- Supported model data fields.
- Coordinate conventions.
- Model editing procedures.
- Project creation.
- Save and Save As behavior.
- Validation rules.
- Unsaved changes handling.
- Result invalidation.
- Project switching.
- Cache isolation.
- Known limitations.

Update:

- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `VERIFICATION.md`
- `CHANGELOG.md`
- Existing user guide and setup documentation where affected.

For every changed source file, document:

- File name.
- Changed functions or classes.
- Reason for modification.
- Previous behavior.
- New behavior.
- Potential regression risks.
- Verification performed.

## 29. Phase 3 acceptance criteria

Phase 3 software verification may be declared complete only when:

- All required supported model editing operations are functional.
- Project creation, opening, saving, and Save As work.
- Project data persists correctly.
- Coordinate round trips are verified.
- Validation prevents invalid analysis.
- Referenced-record deletion is handled safely.
- Unsaved changes are protected.
- Stale results cannot masquerade as current results.
- Project switching does not contaminate solver, renderer, or report state.
- Both renderers correctly obtain active-project data.
- Existing load controls remain functional.
- All 167 previous valid tests pass.
- All new Phase 3 tests pass.
- All 548 independent benchmark response checks remain passing.
- The original full bridge model passes regression verification.
- All 35 default scenarios pass the applicable equilibrium checks.
- No unexplained numerical regression remains.
- No known critical Phase 3 software defect remains.
- Documentation is updated.
- The C1–C9 later-phase requirements are saved in the actual repository.
- A recoverable cumulative backup is created.

Manual interaction verification may remain separately pending if clearly disclosed.

Physical validation of the original bridge's torsional properties remains outside Phase 3.

Do not claim that software verification establishes physical validation of the original bridge or regulatory compliance.

## 30. Local commit and cumulative archive

After successful automated verification, inspect the complete Git diff.

Ensure:

- No unintended original model changes.
- No unrelated source modifications.
- No unnecessary dependencies.
- No tracked virtual environment.
- No tracked Python caches.
- No temporary test projects.
- No credentials or sensitive environment data.
- No accidental deletion of previous verification records.

Create a local commit using an appropriate message, preferably:

`Implement validated model editing, project persistence, and analysis state isolation`

Create the cumulative verified archive outside the repository:

`C:\Projects\Forth_Bridge_Phase3_Verified.zip`

Include all required cumulative project files, source code, model data, tests, documentation, and verification records.

Exclude unnecessary caches, virtual environments, credentials, and temporary artifacts.

Verify archive integrity and record its SHA-256 checksum.

Preserve all previous protected backups.

If Phase 3 remains materially incomplete, use an accurately labeled partial checkpoint and archive instead of falsely naming it verified.

Do not push or merge.

## 31. Required final implementation report

At completion, provide a detailed report containing:

1. Phase 3 completion status.
2. Repository path.
3. Active branch.
4. Baseline commit.
5. New local commit.
6. Working tree status.
7. Protected backup location.
8. Implemented model editing functions.
9. Implemented project lifecycle functions.
10. Coordinate-system audit findings.
11. Data validation improvements.
12. Unsaved changes protection.
13. Analysis invalidation improvements.
14. Cache and project isolation improvements.
15. Confirmed defects corrected.
16. Files and functions modified.
17. Existing tests preserved.
18. New tests added.
19. Total tests passed, failed, errored, and skipped.
20. Independent benchmark results.
21. Full bridge numerical regression results.
22. Equilibrium verification results.
23. Windows GUI verification results.
24. Report and export verification results.
25. Manual GUI verification items remaining.
26. Engineering assumptions preserved.
27. C1–C9 requirements added to later phases.
28. Remaining limitations and blockers.
29. Cumulative archive location.
30. Archive SHA-256 checksum.
31. Whether Phase 4 is ready for separate authorization.

Include actual verification evidence and paths to the corresponding records.

Do not report unsupported completion percentages or invented test results.

## 32. Execution instruction

Proceed with the authorized Phase 3 implementation now.

Work sequentially through the requirements, preserving the existing verified baseline.

Do not stop after producing an implementation plan.

Directly implement, integrate, test, debug, verify, document, commit locally, and archive the completed work.

Pause only when encountering a genuine blocker, an unexpected baseline discrepancy, an unresolved engineering decision requiring authorization, or a consequential operation outside the authorized scope.

Do not begin Phase 4 until the user provides separate authorization.

END OF PHASE 3 INSTRUCTIONS.