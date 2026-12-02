# PHASE 1 — SUPPORTS, SECTIONS, MATERIALS, AND DATABASE RECONSTRUCTION

## 1. Objective and authorization

Continue developing my existing Forth Bridge structural analysis software.

Implement Phase 1 directly in the actual project files. Do not merely provide recommendations, code examples, or implementation plans.

Establish validated, editable structural engineering databases and integrate them with the existing solver, GUI, rendering, and reporting systems.

This is an academic structural analysis application, not certified software for actual construction or professional structural safety decisions.

This prompt is the complete authorization for Phase 1. You do not need access to any previous ChatGPT conversation to execute it.

## 2. Project configuration

Working directory:
C:\Projects\Forth_Bridge_Project

Starting branch:
phase-0.5-integration

Verified baseline commit:
be6ccce45ed5da592924d10ad0b66a2d4b0f7066

Authorized development branch:
phase-1-database

Python interpreter:
C:\Projects\Forth_Bridge_Project\.venv\Scripts\python.exe

Deadline:
December 4, 2026

Verified environment:

- Python 3.14.7
- NumPy 2.5.5
- SciPy 1.18.1
- Matplotlib 3.11.2
- PyQt6 6.10.2
- PyOpenGL 3.1.10
- pyqtgraph 0.14.0

GitHub Desktop's bundled Git may be used if Git is unavailable on PATH.

## 3. Permanent development restrictions

- Do not unnecessarily change or alter any existing function unless absolutely necessary.
- Preserve all existing working functionality.
- Preserve geometry, connectivity, member IDs, node IDs, coordinate conventions, and default engineering properties.
- Preserve all verified Phase 0.5 improvements.
- Preserve existing function interfaces wherever possible.
- Do not rewrite the application.
- Do not introduce unnecessary architectural changes.
- Do not fabricate engineering properties.
- Do not weaken or remove valid tests.
- Do not change dependency versions unnecessarily.
- Do not remove Matplotlib or disable OpenGL.
- Do not modify the protected backups.
- Do not push, publish, merge, or rebase branches.
- Do not begin Phase 2.

Preserve what works. Fix what is incorrect. Add what is missing. Improve what is necessary. Verify everything affected.

## 4. Approved engineering decisions

The following decisions explicitly resolve the uncertainties identified during your inspection.

### 4.1 Support restraints

The current supports.csv contains TBD restraint definitions, while the existing solver supplies the actual analytical restraint conditions.

I authorize reconstructing the support database using the exact existing solver restraint definitions.

The previously identified default restraint tuple is:

UX = 1
UY = 1
UZ = 1
RX = 0
RY = 0
RZ = 0

Where 1 means restrained and 0 means free.

Verify this against the actual baseline source code before implementing it.

If confirmed, apply this existing analytical restraint configuration to the corresponding 16 original supports.

This is a migration of existing academic model assumptions, not a correction or verification of the actual historical Forth Bridge supports.

Retain appropriate provisional or unverified status labels.

Do not introduce new restraint assumptions.

### 4.2 Member section assignments

The current members.csv contains UNASSIGNED section identifiers.

I authorize reconstructing individual member section assignments from the exact existing solver group-to-section mappings.

Every member must receive the section identifier corresponding to its existing analytical section properties.

Do not change the section properties, geometry, connectivity, or group classification.

### 4.3 Member material assignments

The current members.csv contains UNASSIGNED material identifiers.

I authorize reconstructing individual member material assignments from the exact existing solver group-to-material mappings.

Preserve the material properties already used by the solver.

### 4.4 Section properties

Use the existing source definitions and original section property exports as the authoritative baseline for migration.

Preserve A, Iy, Iz, J, and all verified existing dimensions.

Do not invent missing dimensions or substitute commercial steel sections.

### 4.5 Material properties

Previously identified material values include:

- Material: BridgeSteel
- Designation: nominal ASTM A709 steel
- E: 200,000 MPa
- G: 76,923 MPa
- Fy: 345 MPa
- Fu: 450 MPa
- Unit weight: 77 kN/m³

These are audit references. Verify the exact source values before migrating them.

Preserve existing thermal expansion and Poisson's ratio values if explicitly defined.

Do not invent missing properties or silently recalculate independently specified properties.

### 4.6 Engineering corrections

No substantive changes to existing engineering assumptions are authorized in Phase 1.

The objective is database reconstruction and integration while preserving the original default analytical behavior.

If a genuine engineering inconsistency is discovered, document it and request approval before changing the underlying assumption.

You may proceed without requesting additional approval for the direct migration of existing verified solver properties.

## 5. Task 1.1 — Workspace verification and backup

Read the existing:

- AGENTS.md
- MASTER_AGENDA.md
- TASK_TRACKER.md
- VERIFICATION.md
- PROJECT_REQUIREMENTS.md
- RENDERER_REQUIREMENTS.md
- CHANGELOG.md
- verification/REPOSITORY_INTEGRATION_REPORT.md

Verify the working directory, Git status, baseline commit, interpreter, and protected backups.

Create the local branch phase-1-database from the verified baseline.

Preserve phase-0.5-integration unchanged.

Establish a recoverable pre-implementation checkpoint.

Save this complete implementation prompt permanently as:

documentation/phase_instructions/PHASE_1.md

Create the required documentation directories if necessary.

## 6. Task 1.2 — Database and source audit

Inspect:

- bridge_core.py
- bridge_app.py
- bridge_render.py
- bridge_results.py
- bridge_reports.py
- model_editor.py
- forth_bridge_calculation_report.py
- test_bridge.py
- test_phase_0_5_regressions.py
- model_data/nodes.csv
- model_data/members.csv
- model_data/supports.csv
- model_data/visual_context.csv
- original_exports/section_properties.csv
- Relevant existing outputs and documentation

Trace the actual property flow through the solver, GUI, renderer, and reports.

Identify hardcoded properties, group-based assignments, coordinate transformations, validation mechanisms, and existing database interfaces.

Record the pre-implementation audit.

## 7. Task 1.3 — Six-degree-of-freedom support database

Complete supports.csv with explicit validated fields for:

- Node identifier
- UX
- UY
- UZ
- RX
- RY
- RZ
- Status
- Notes

Preserve existing support locations and analytical behavior.

Update the solver to obtain individual restraint configurations from the validated database.

Support different valid restraint configurations for individual nodes.

Validate duplicate supports, missing nodes, missing fields, invalid restraint values, and unsupported configurations.

Do not silently replace invalid data with default restraints.

Ensure reaction recovery and existing support displays remain consistent.

Do not introduce advanced springs or settlement features during this phase.

## 8. Task 1.4 — Section database reconstruction

Create:

model_data/sections.csv

Include applicable fields for:

- Unique section ID
- Section name
- Shape classification
- Cross-sectional area A
- Second moment of area Iy
- Second moment of area Iz
- Torsional constant J
- Verified existing dimensions
- Property source
- Verification status
- Notes

Inspect the actual section count. The previously identified model contains approximately 14 section groups.

Preserve all existing numerical properties and units.

Distinguish torsional constant J from polar second moment of area.

Do not fabricate section moduli, warping constants, plate dimensions, or other unavailable properties.

Derived properties may be included only when mathematically justified and clearly identified.

Validate unique IDs, required fields, finite values, positive required stiffness properties, and valid references.

## 9. Task 1.5 — Material database reconstruction

Create:

model_data/materials.csv

Include applicable fields for:

- Unique material ID
- Material name
- Material designation
- Elastic modulus E
- Shear modulus G
- Poisson's ratio, if available
- Yield strength Fy
- Ultimate tensile strength Fu
- Unit weight
- Thermal expansion coefficient, if available
- Property source
- Verification status
- Notes

Preserve exact existing material values.

Document units, nominal academic assumptions, and unavailable properties.

Validate unique identifiers, required properties, finite values, positive stiffness properties, valid strength values, and material references.

Do not silently recalculate existing material constants.

## 10. Task 1.6 — Individual member assignments

Complete the individual section and material references in members.csv using the verified existing mappings.

Every active analytical member must resolve to a valid section and material.

The expected original model contains 2,008 members.

Preserve all member IDs, start and end nodes, groups, connectivity, orientation information, releases where present, and analytical geometry.

Implement documented legacy compatibility where necessary.

Legacy projects may use their existing verified group mappings when explicit assignments are absent.

An explicitly invalid reference must produce a diagnostic rather than silently selecting a default property.

Do not silently overwrite legacy project files when opening them.

## 11. Task 1.7 — Solver integration

Make the smallest necessary changes to existing property-loading and lookup functions.

Ensure the solver uses validated member-specific properties for:

- Axial stiffness
- Bending stiffness
- Torsional stiffness
- Element stiffness assembly
- Self-weight generation
- Existing thermal loads
- Member force recovery
- Nodal displacements
- Support reactions
- Existing load cases and combinations

Changing one member's section or material assignment must affect the intended member without unintentionally changing every member in its group.

Preserve the original default analysis behavior.

Preserve all six editable load controls from Phase 0.5.

Preserve all 30 combination definitions and the existing execution of 26 combinations.

Do not activate the four previously unexecuted combinations.

## 12. Task 1.8 — GUI integration

Inspect existing model property displays, member information, support tables, section tables, material tables, and property selectors.

Make the necessary targeted changes so existing GUI features display and use the active databases.

Ensure:

- Correct section and material references.
- Correct support restraints.
- Correct property values and units.
- Valid property selectors.
- Project-specific database loading.
- Persistence through existing supported editing workflows.
- Analysis-result invalidation when analytical properties change.
- Meaningful diagnostics for invalid data.

Preserve the existing GUI layout and working controls.

Full model editor redesign remains assigned to Phase 3.

Advanced spreadsheet and interface improvements remain assigned to Phase 7.

## 13. Task 1.9 — Rendering and reporting integration

Ensure both Matplotlib and OpenGL remain operational.

Update existing property lookups where necessary so renderer labels, support displays, and reports reflect the active databases.

Do not invent physical section shapes where dimensions are unavailable.

Preserve Matplotlib as the default renderer until Phase 8.

Ensure consistency between solver properties, GUI displays, rendering information, calculation reports, and property exports.

Do not implement the comprehensive renderer redesign or calculation report redesign during this phase.

## 14. Task 1.10 — Validation and diagnostics

Create or improve centralized validation where necessary.

Detect:

- Duplicate node IDs.
- Duplicate member IDs.
- Duplicate section IDs.
- Duplicate material IDs.
- Missing node references.
- Missing section references.
- Missing material references.
- Invalid support references.
- Duplicate support definitions.
- Invalid restraint values.
- Nonfinite numerical properties.
- Invalid required stiffness properties.
- Zero-length members.
- Ambiguous assignments.
- Missing required database files.
- Malformed CSV records.

Distinguish critical errors from noncritical warnings.

Prevent analysis when required analytical data is invalid.

Identify the affected file, record, property, and reason in diagnostic messages.

Reuse existing validation mechanisms where appropriate.

Do not silently repair invalid engineering data.

## 15. Task 1.11 — Persistence and project isolation

Verify that reconstructed databases can be loaded, displayed, saved through existing supported workflows, reopened, and used for repeated analysis.

Test the original model and separate temporary test projects.

Verify that one project's properties cannot contaminate another project's analysis state.

Inspect the existing CSV-to-solver coordinate transformation.

Preserve the original coordinate convention.

Document unrelated persistence defects for Phase 3 unless they directly prevent Phase 1 operation.

## 16. Task 1.12 — Dedicated automated regression tests

Preserve all 141 existing valid tests.

Add focused regression tests covering:

### Supports

- Valid six-DOF restraints.
- Different restraint configurations.
- Invalid values.
- Missing node references.
- Duplicate supports.
- Correct boundary-condition application.
- Reaction recovery for independently verifiable simple models.

### Sections and materials

- Valid database loading.
- Duplicate identifiers.
- Invalid properties.
- Missing references.
- Preservation of original properties.
- Individual member assignments.

### Solver integration

- Independent member property lookup.
- Axial stiffness response to controlled property changes.
- Bending stiffness response to controlled property changes.
- Self-weight response to controlled section or material changes.
- Thermal property propagation where applicable.
- Default model regression.
- Legacy project compatibility.

### Persistence

- Save and reopen consistency.
- Invalid database rejection.
- Project-specific property isolation.
- Result invalidation after supported analytical property edits.

Use temporary projects for testing.

Use independently derived analytical reference solutions where appropriate.

Document justified numerical tolerances.

Do not generate expected analytical results using the same implementation being tested.

If an existing test specifically assumes obsolete hardcoded storage, preserve its underlying engineering verification and document any necessary adjustment.

## 17. Task 1.13 — Full-model regression verification

Execute the entire automated test suite.

Previous verified baseline:

- 141 passing tests.
- Zero failures.
- Zero errors.
- Zero skips.

Report the actual updated test count.

Execute the complete Forth Bridge analysis.

Verify preservation of:

- 861 nodes.
- 2,008 members.
- 16 supports.
- 9 basic load cases.
- 30 defined combinations.
- 26 executed combinations.
- Geometry and connectivity.
- Default restraint behavior.
- Default section and material properties.
- Default load parameters.

Compare the results against commit be6ccce using identical inputs.

Compare all available:

- Load vectors.
- Nodal translations and rotations.
- Member end forces.
- Support reactions.
- Force equilibrium residuals.
- Moment equilibrium residuals.
- Combination results.
- Solver warnings.

The previous integration compared 2,229,238 numerical values exactly.

Perform an equivalent comprehensive comparison.

Prefer exact numerical agreement where the analytical inputs and operations remain unchanged.

Document and justify any floating-point tolerances.

Investigate substantive differences before declaring completion.

Do not force incorrect results to match the baseline.

## 18. Task 1.14 — GUI and renderer regression

Perform controlled verification covering:

- Application startup.
- Original project loading.
- Model tab.
- Loads tab.
- Existing support displays.
- Existing section and material displays.
- Member property assignments.
- Matplotlib rendering.
- OpenGL rendering.
- Renderer switching.
- Editable load controls.
- Analysis execution.
- Result displays.
- Clean shutdown.

Preserve the Phase 0.5 OpenGL projectionMatrix compatibility fix.

Document any manual GUI checks that remain unverified.

Do not claim manual verification unless actually performed.

## 19. Task 1.15 — Documentation and verification records

Update:

- AGENTS.md, if necessary.
- MASTER_AGENDA.md.
- TASK_TRACKER.md.
- VERIFICATION.md.
- CHANGELOG.md.
- Relevant database documentation.
- Relevant existing user guide sections.

Create:

- verification/PHASE_1_DATABASE_AUDIT.md
- verification/PHASE_1_IMPLEMENTATION_REPORT.md
- verification/PHASE_1_TEST_RESULTS.txt
- verification/PHASE_1_ANALYSIS_COMPARISON.md
- verification/PHASE_1_GUI_VERIFICATION.md
- verification/PHASE_1_CHANGED_FILES.md
- verification/PHASE_1_CHECKSUMS.txt

Document database schemas, units, sources, assumptions, migration procedures, validation rules, modified functions, reasons for changes, tests, numerical comparisons, limitations, and deferred tasks.

Distinguish implemented, unit-tested, integration-tested, full-model verified, and manually verified functionality.

## 20. Task 1.16 — Local commit and cumulative backup

After successful automated verification, review the complete Git diff.

Confirm that no unrelated changes, credentials, virtual environment binaries, or unnecessary caches are included.

I authorize a local commit on phase-1-database after successful verification.

Suggested commit message:

Implement validated support, section, and material databases with solver integration

Create a cumulative backup at:

C:\Projects\Forth_Bridge_Phase1_Verified.zip

Exclude virtual environment binaries, Python caches, unrelated temporary files, and redundant backup archives.

Verify archive integrity and record its SHA-256 checksum.

Preserve all previous protected backups.

Do not push, publish, merge, or open a pull request.

## 21. Acceptance criteria

Phase 1 may be considered implementation-complete and automatically verified only when:

- The correct unified repository is used.
- The Phase 0.5 baseline remains recoverable.
- Six-DOF support definitions are validated and used by the solver.
- All 16 original supports preserve their default analytical behavior.
- sections.csv and materials.csv contain verified baseline properties.
- All 2,008 analytical members resolve to valid individual assignments.
- The solver uses individual member assignments.
- Existing GUI, renderer, and report properties are consistent.
- Invalid required data is rejected with meaningful diagnostics.
- Existing valid tests and new regression tests pass.
- Full-model results match the baseline within justified tolerances.
- Phase 0.5 improvements remain operational.
- Documentation and verification records are updated.
- A verified local commit and cumulative backup are created.

Record manual verification separately.

If critical requirements remain unsatisfied, report the blocker rather than declaring complete verification.

## 22. Final implementation report

Provide:

1. Completion status.
2. Actual project directory.
3. Development branch.
4. Baseline and new commit hashes.
5. Database audit findings.
6. Support implementation.
7. Section implementation.
8. Material implementation.
9. Member assignment implementation.
10. Solver integration.
11. GUI integration.
12. Renderer and reporting integration.
13. Validation capabilities.
14. Modified files and functions.
15. Original and updated test counts.
16. Independent analytical test results.
17. Full-model numerical comparison.
18. Geometry and property preservation.
19. Manual verification requirements.
20. Unexpected issues and decisions.
21. Remaining blockers.
22. Backup location and checksum.
23. Phase 2 readiness assessment.

## 23. Execute now

I authorize the direct implementation of all Phase 1 tasks described above.

The migration of existing hardcoded support, section, and material definitions into validated databases is explicitly approved.

You do not need further approval merely because existing CSV entries are marked TBD or UNASSIGNED, provided their replacements are obtained from the verified existing solver definitions.

Execute all tasks sequentially.

Do not unnecessarily stop after each successful task.

Pause only for genuine blockers, unavailable required engineering data, substantive engineering decisions, or essential permission requests.

Do not begin Phase 2.

Begin Phase 1 implementation now.