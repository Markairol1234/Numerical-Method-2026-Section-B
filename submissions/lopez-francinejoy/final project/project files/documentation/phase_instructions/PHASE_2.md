# PHASE 2 — STRUCTURAL SOLVER CORRECTNESS, STABILITY, AND ANALYTICAL BENCHMARKS

## 1. Role, objective, and authorization

Act as the lead structural analysis software developer, computational mechanics engineer, numerical verification engineer, and software quality assurance engineer for my existing Forth Bridge structural analysis application.

Implement Phase 2 directly in the actual project files.

Your responsibilities include inspecting, analyzing, evaluating, implementing, integrating, testing, debugging, verifying, and documenting the structural solver.

Do not merely provide recommendations, theoretical explanations, sample code, or implementation plans.

The primary objective is to establish the mathematical correctness and numerical reliability of the existing academic structural analysis solver through independent analytical benchmarks, formulation audits, equilibrium verification, stability diagnostics, and comprehensive regression testing.

This application is an academic structural analysis model. It is not certified for professional structural design, actual bridge assessment, construction, or life-safety decisions.

This document contains the complete Phase 2 implementation instructions and authorization.

## 2. Verified project configuration

Working directory:

C:\Projects\Forth_Bridge_Project

Starting branch:

phase-1-database

Starting commit:

f39eebf8a825ad5042e50ea31445591cae577832

Authorized development branch:

phase-2-solver-validation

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

Use GitHub Desktop's bundled Git executable if Git is unavailable on PATH.

Phase 1 cumulative backup:

C:\Projects\Forth_Bridge_Phase1_Verified.zip

Recorded SHA-256:

7c6611ffa526cb7e02e0dccaf4eb6c9dc360f4aae6aeab495c30a0808f5f0810

Verify the actual archive and checksum before relying on them.

## 3. Verified Phase 1 baseline

The previous implementation report established:

- 149 passing automated tests.
- Zero test failures, errors, or skips.
- 141 previous tests preserved.
- Eight additional database and integration tests.
- 861 analytical nodes.
- 2,008 analytical members.
- 16 supports.
- 14 section definitions.
- Valid individual member section and material assignments.
- Nine basic load cases.
- Thirty defined load combinations.
- Twenty-six executed combinations.
- 2,229,238 numerical components exactly matching the Phase 0.5 integration baseline.
- Both Matplotlib and OpenGL operational in controlled Windows checks.
- Validated support, section, and material databases.
- Project-specific property loading.
- Assignment persistence.
- Stale-result invalidation.
- Successful controlled report generation.
- No reported solver warnings.

Manual GUI verification remains outstanding.

Treat these as previously reported verification results. Confirm the actual repository state before proceeding.

## 4. Permanent development instructions

The following restrictions remain mandatory:

1. Do not unnecessarily change or alter any existing function unless absolutely necessary.
2. Preserve existing working functionality.
3. Preserve the established project architecture wherever possible.
4. Preserve existing function names, arguments, and return interfaces wherever possible.
5. Preserve the original geometry, connectivity, node IDs, member IDs, and coordinate conventions.
6. Preserve validated Phase 1 databases and individual member assignments.
7. Preserve all verified Phase 0.5 improvements.
8. Do not introduce unrelated refactoring.
9. Do not replace the existing solver with an external black-box solver.
10. Do not fabricate engineering properties or benchmark results.
11. Do not weaken valid tests merely to obtain passing results.
12. Do not suppress legitimate numerical warnings.
13. Do not hide structural instability using arbitrary stiffness additions.
14. Do not silently modify engineering assumptions.
15. Do not change dependency versions unnecessarily.
16. Preserve Matplotlib and OpenGL.
17. Do not modify protected backups.
18. Do not push, publish, merge, or rebase.
19. Do not begin Phase 3.

Preserve what works. Fix what is incorrect. Add what is missing. Improve what is necessary. Verify everything affected.

A numerical result matching an old baseline is not automatically correct.

When independent verification establishes that an existing mathematical implementation is incorrect, document the defect and correct it using the smallest justified modification.

Changes to physical modeling assumptions, uncertain engineering properties, or the default torsional convention require explicit approval as described below.

## 5. Task 2.1 — Repository verification and recovery checkpoint

Before modifying any source files:

- Verify the actual working directory.
- Verify the current branch and commit.
- Verify the working tree is clean.
- Verify the isolated Python interpreter.
- Verify installed dependency versions.
- Verify the Phase 1 cumulative archive.
- Verify the existing protected backups.
- Read all permanent project governance documents.

Inspect:

- AGENTS.md
- MASTER_AGENDA.md
- TASK_TRACKER.md
- VERIFICATION.md
- PROJECT_REQUIREMENTS.md
- RENDERER_REQUIREMENTS.md
- CHANGELOG.md
- documentation/MODEL_DATABASE.md
- documentation/phase_instructions/PHASE_1.md
- verification/PHASE_1_IMPLEMENTATION_REPORT.md
- verification/PHASE_1_DATABASE_AUDIT.md
- verification/PHASE_1_ANALYSIS_COMPARISON.md
- verification/PHASE_1_TEST_RESULTS.txt
- verification/PHASE_1_GUI_VERIFICATION.md
- verification/PHASE_1_CHANGED_FILES.md

Create the local branch:

phase-2-solver-validation

Preserve phase-1-database unchanged.

Create a recoverable pre-implementation checkpoint.

Save this complete prompt permanently as:

documentation/phase_instructions/PHASE_2.md

## 6. Task 2.2 — Complete structural solver formulation audit

Inspect all relevant source files and trace the complete analysis workflow.

Pay particular attention to:

- bridge_core.py
- bridge_results.py
- bridge_app.py
- bridge_reports.py
- bridge_render.py
- model_editor.py
- forth_bridge_calculation_report.py
- Existing automated tests.
- Phase 1 database loaders.
- Existing model CSV files.

Identify the actual implemented structural analysis formulation.

Document:

- Analysis type.
- Element type.
- Linear or nonlinear assumptions.
- Small-displacement assumptions.
- Material behavior.
- Beam theory.
- Number of degrees of freedom per node.
- Element displacement ordering.
- Element force ordering.
- Global coordinate convention.
- Local coordinate convention.
- Local axis orientation.
- Sign conventions.
- Unit system.
- Stiffness assembly.
- Boundary-condition application.
- Equivalent nodal loads.
- Displacement solution.
- Reaction recovery.
- Member force recovery.
- Linear load combination procedure.
- Numerical solution method.
- Existing stability checks.

Do not claim support for formulations that are not implemented.

Explicitly distinguish Euler-Bernoulli, Timoshenko, truss, frame, and other element behavior where applicable.

Create a traceable formulation audit connecting mathematical equations to actual source functions.

## 7. Task 2.3 — Local element stiffness matrix verification

Audit the existing three-dimensional frame element stiffness matrix.

Verify the formulation of:

- Axial stiffness EA/L.
- Torsional stiffness GJ/L.
- Bending stiffness about the local y-axis.
- Bending stiffness about the local z-axis.
- Translational and rotational coupling.
- Element DOF ordering.
- Force and moment signs.
- Element length dependence.
- Property units and dimensional consistency.

Verify matrix properties where mathematically applicable:

- Symmetry.
- Finite numerical entries.
- Positive semidefinite behavior for an unconstrained elastic element.
- Expected rigid-body modes.
- Appropriate rank.
- Consistency under valid coordinate transformations.

Use independently derived reference matrices for representative test elements.

Test members with unequal Iy and Iz to detect accidental interchange of principal bending axes.

Test changes in E, G, A, Iy, Iz, J, and L independently.

Do not assume that passing a single beam example proves the complete element matrix is correct.

Correct independently demonstrated mathematical defects using targeted modifications.

## 8. Task 2.4 — Local-to-global coordinate transformations

Audit the existing coordinate transformation and orientation functions.

The previously identified solver convention is:

- Global X: longitudinal.
- Global Y: vertical.
- Global Z: transverse.

Verify the actual CSV coordinate mapping and preserve it.

Test:

- Members aligned with global X.
- Members aligned with global Y.
- Members aligned with global Z.
- Inclined members.
- Members with arbitrary three-dimensional orientations.
- Reversed member connectivity.
- Members nearly parallel to the reference orientation vector.
- Explicit member orientation information, if supported.

Verify:

- Unit-length local basis vectors.
- Orthogonality.
- Right-handed coordinate systems.
- Proper rotation matrix determinant.
- Correct displacement transformations.
- Correct force transformations.
- Correct stiffness transformations.
- Preservation of strain energy under coordinate transformation.
- Correct mapping of local bending axes.

Detect invalid or degenerate orientations.

Do not introduce arbitrary orientation changes that alter the existing bridge model without justification.

## 9. Task 2.5 — Torsional constant investigation

Phase 1 identified an important distinction:

The database records catalog torsional constant J, while the existing solver uses:

J_legacy = Iy + Iz

The polar second moment of area Iy + Iz is not generally equal to the Saint-Venant torsional constant J.

The conventional elastic torsional stiffness relationship is:

k_t = GJ/L

### 9.1 Audit the actual implementation

Identify every source location that calculates, stores, retrieves, displays, or uses:

- J
- Iy + Iz
- Torsional rigidity GJ
- Torsional stiffness
- Torsional moments
- Torsional rotations

Trace these properties through the solver, databases, GUI, reports, and exports.

Determine whether the existing catalog J values have reliable provenance and consistent units.

Inspect all 14 section definitions.

Do not assume that a property is verified simply because it appears in a CSV file.

### 9.2 Quantify the difference

Produce a section-by-section comparison containing:

- Section ID.
- Shape classification.
- Iy.
- Iz.
- Iy + Iz.
- Catalog J.
- Ratio of catalog J to legacy J.
- Percentage difference.
- Property source.
- Verification status.
- Engineering interpretation.

Identify sections for which the polar second moment approximation is inappropriate.

### 9.3 Independently verify torsional behavior

Create analytical pure-torsion benchmarks with explicitly known J values.

Verify:

- Applied torsional moment.
- Support torsional reaction.
- Member end torsional moments.
- Angular rotation.
- Torsional rigidity.
- Sign convention.

Use the analytical relationship:

theta = TL/(GJ)

Where theta is the angle of twist in radians.

Test at least one circular section with a known analytical torsional constant and one suitable noncircular section with an independently established torsional constant.

### 9.4 Controlled comparison

Where valid source properties permit, implement an isolated experimental comparison of:

- Existing legacy torsional convention.
- Catalog Saint-Venant torsional constant convention.

Keep the existing default model unchanged during this investigation.

Compare the effects on:

- Nodal translations.
- Nodal rotations.
- Member axial forces.
- Member shear forces.
- Member bending moments.
- Member torsional moments.
- Support reactions.
- Governing displacement locations.
- Governing force locations.
- Numerical conditioning.
- Equilibrium residuals.

Use temporary models or isolated analysis configurations.

Do not overwrite the original database or default analysis exports with experimental results.

### 9.5 Engineering decision gate

I authorize the torsional formulation audit, independent benchmarks, and isolated numerical comparisons.

I do not yet authorize silently replacing the original default torsional convention.

Provide an evidence-based recommendation containing:

- Mathematical justification.
- Property provenance.
- Benchmark evidence.
- Full-model numerical impact.
- Remaining uncertainty.
- Required source changes.
- Proposed regression updates.

If catalog J values cannot be independently justified, retain their unverified status.

Continue other independent Phase 2 tasks while this decision remains pending.

Do not represent the default bridge torsional formulation as fully validated while this issue remains unresolved.

## 10. Task 2.6 — Global stiffness assembly and DOF verification

Audit the assembly of the global stiffness matrix.

Verify:

- Node-to-DOF mapping.
- Six-DOF ordering.
- Element-to-global index mapping.
- Correct accumulation of contributions from connected members.
- Symmetry of the assembled stiffness matrix.
- Consistent sparse matrix indexing, if applicable.
- Preservation of numerical precision.
- Absence of unintended duplicate contributions.
- Correct treatment of inactive or unsupported DOFs.

Test small independently assembled structures.

Include:

- A single element.
- Multiple connected elements.
- Elements with unequal properties.
- Elements with different orientations.
- Shared nodes.
- Multiple support configurations.

Verify that individual section and material assignments introduced in Phase 1 are correctly propagated into every element contribution.

## 11. Task 2.7 — Boundary conditions and support reactions

Audit all six-degree-of-freedom restraint handling.

Verify:

- Restrained translational DOFs.
- Restrained rotational DOFs.
- Free DOFs.
- Different restraint combinations.
- Correct reduced-system construction.
- Correct displacement reconstruction.
- Correct support reaction recovery.
- Correct force and moment signs.
- Loads applied directly at restrained DOFs.

Test fixed, pinned, and roller-type support idealizations using explicitly defined DOF restraints.

Verify reactions using independently calculated analytical results.

Confirm that all 16 original bridge support configurations remain unchanged.

Do not infer actual historical Forth Bridge support conditions from the academic model.

Prescribed nonzero displacements, elastic supports, and support settlements are outside this phase unless already implemented and necessary for existing correctness.

## 12. Task 2.8 — Member releases and end conditions

Inspect whether member end releases are currently implemented.

Determine whether the solver supports:

- Moment releases.
- Axial releases.
- Torsional releases.
- Other member-end DOF releases.

If releases are implemented, verify their mathematical treatment and force recovery.

Check static condensation or the actual release formulation used.

Verify that released force components satisfy the intended end condition.

Test valid released-member configurations independently.

Detect release combinations that create structural mechanisms.

If member releases are not implemented:

- Explicitly document the limitation.
- Prevent unsupported release data from being silently ignored.
- Preserve the current bridge idealization.
- Identify the smallest future implementation required.
- Do not invent release assignments for the original bridge.

Request approval before introducing a substantial new release formulation or changing original member end conditions.

## 13. Task 2.9 — Load vector and equivalent nodal force audit

Audit existing load-vector assembly as it relates to solver correctness.

Inspect:

- Nodal forces.
- Nodal moments.
- Member distributed loads.
- Member point loads.
- Equivalent nodal forces.
- Equivalent nodal moments.
- Self-weight application.
- Existing thermal load vectors.
- Local and global load transformations.

Verify:

- Correct force directions.
- Correct moment directions.
- Correct units.
- Correct element length dependence.
- Correct application to translational and rotational DOFs.
- Preservation of resultant forces and moments.
- Correct treatment of loads at restrained DOFs.
- Absence of accidental double counting.

Use independent simple-element benchmarks.

Correct verified mathematical implementation defects where necessary.

Do not redesign wind, seismic, load combinations, or code-based load generation during this phase.

Those remain assigned to Phase 4.

## 14. Task 2.10 — Structural instability and singularity detection

Improve existing diagnostics where necessary.

Detect and distinguish:

- Unrestrained rigid-body motion.
- Disconnected structural components.
- Isolated analytical nodes.
- Mechanisms.
- Insufficient support restraints.
- Zero-length elements.
- Invalid stiffness properties.
- Singular stiffness matrices.
- Invalid release configurations.
- Nonfinite solution values.

Provide meaningful diagnostics identifying affected nodes, members, components, or DOFs where feasible.

Do not silently continue after an invalid solution.

Do not automatically stabilize an invalid model by adding artificial springs or arbitrary diagonal stiffness.

Do not automatically use a pseudoinverse to disguise structural instability.

If a diagnostic pseudoinverse is used for investigation, clearly separate it from a valid production solution.

Add controlled invalid-model tests that confirm the solver rejects unstable or singular configurations appropriately.

## 15. Task 2.11 — Numerical conditioning and solution reliability

Audit the existing linear system solution method.

Determine whether the solver uses:

- Dense matrix solution.
- Sparse direct solution.
- Factorization reuse.
- Iterative solution.
- Other numerical techniques.

Preserve the existing efficient implementation unless a demonstrated defect requires modification.

Implement appropriate numerical diagnostics for:

- Ill-conditioned systems.
- Failed factorization.
- Excessive residuals.
- Nonfinite results.
- Extreme stiffness contrasts.
- Numerical sensitivity.

Avoid expensive dense matrix conversion for the full bridge model.

Recognize that translational and rotational DOFs have different dimensions.

Do not interpret an unscaled stiffness matrix condition number as a universal engineering acceptance criterion.

Where appropriate, investigate scaled conditioning estimates and normalized backward residuals.

Document:

- Diagnostic method.
- Scaling convention.
- Threshold justification.
- Computational cost.
- Limitations.

Distinguish numerical conditioning warnings from confirmed structural instability.

Do not introduce arbitrary acceptance thresholds without explanation.

## 16. Task 2.12 — Independent benchmark framework

Create a reproducible benchmark framework integrated with the existing automated tests.

Benchmark models must be independent of the original bridge geometry.

Use temporary project directories or isolated in-memory models.

Each benchmark must record:

- Benchmark identifier.
- Structural geometry.
- Material properties.
- Section properties.
- Boundary conditions.
- Load definition.
- Analytical assumptions.
- Independent reference equations or source.
- Expected results.
- Computed results.
- Units.
- Absolute error.
- Relative error where meaningful.
- Acceptance tolerance.
- Pass or fail status.

Reference solutions must not be generated by the same solver functions being tested.

Do not use previously computed solver outputs as independent analytical truth.

Use documented, reproducible calculations.

Distinguish analytical solutions from independent numerical reference solutions.

Do not claim instructor approval of tolerances unless documented approval exists.

## 17. Task 2.13 — Simply supported beam benchmarks

Create independently verifiable simply supported beam models.

Include applicable cases:

### Central concentrated load

Verify:

- Vertical reactions.
- Maximum bending moment.
- Shear force distribution.
- Midspan displacement.
- Symmetry.

For an ideal Euler-Bernoulli beam under a central point load P:

- Reaction at each support = P/2.
- Maximum moment magnitude = PL/4.
- Midspan deflection magnitude = PL³/(48EI).

### Uniformly distributed load

Verify:

- Vertical reactions.
- Maximum bending moment.
- Shear force distribution.
- Midspan displacement.

For a uniform load w:

- Reaction at each support = wL/2.
- Maximum moment magnitude = wL²/8.
- Midspan deflection magnitude = 5wL⁴/(384EI).

Use a discretization and load representation consistent with the implemented element formulation.

If midspan displacement is not directly available from the current result recovery implementation, use a node at the required location.

Test both principal bending directions using unequal section inertias.

## 18. Task 2.14 — Cantilever beam benchmarks

Create independently verifiable cantilever beam models.

Include applicable cases:

- Tip concentrated force.
- Tip bending moment.
- Uniformly distributed load.
- Loading about both principal bending axes.

For an ideal Euler-Bernoulli cantilever with a tip force P:

- Support force magnitude = P.
- Support moment magnitude = PL.
- Tip deflection magnitude = PL³/(3EI).
- Tip rotation magnitude = PL²/(2EI).

For a uniformly distributed load w:

- Support force magnitude = wL.
- Support moment magnitude = wL²/2.
- Tip deflection magnitude = wL⁴/(8EI).

For an applied tip moment M:

- Tip rotation magnitude = ML/(EI).
- Tip deflection magnitude = ML²/(2EI).

Verify reactions, displacements, rotations, member end forces, and equilibrium.

Use the appropriate principal moment of inertia for each loading direction.

## 19. Task 2.15 — Portal frame benchmarks

Create at least one independently verifiable planar portal frame embedded within the existing three-dimensional solver.

Use explicitly defined geometry, material properties, section properties, support conditions, and loads.

Include:

- A symmetric gravity-loading case.
- A lateral-loading case where practical.

Verify:

- Support reactions.
- Support moments.
- Joint translations.
- Joint rotations.
- Member axial forces.
- Member shear forces.
- Member bending moments.
- Joint equilibrium.
- Global equilibrium.

Obtain reference results using an independently derived analytical method or a separately implemented and documented reference calculation.

Do not reuse the production solver's stiffness assembly or transformation functions to generate expected results.

If using an independent numerical reference, clearly identify it as numerical rather than closed-form analytical.

## 20. Task 2.16 — Axial tension and compression benchmarks

Create controlled axial member models.

Verify:

- Axial tension.
- Axial compression.
- Axial displacement.
- Axial stiffness.
- Support reactions.
- Member end force signs.
- Correct identification of tension and compression.

For a linear elastic prismatic axial member:

delta = PL/(EA)

Verify the effect of changing:

- E.
- A.
- L.
- Applied axial load.

Test reversed member connectivity and different global orientations.

Do not confuse local element end-force signs with physical tension or compression classification.

Do not claim buckling resistance or nonlinear compression behavior from a first-order linear elastic benchmark.

## 21. Task 2.17 — Pure torsion benchmarks

Complete the independent torsion tests specified in Task 2.5.

Verify:

- Torsional rotation.
- Applied torque.
- Reaction torque.
- Member torsional end forces.
- Torsional sign conventions.
- Dependence on G, J, and L.

Test a model with explicitly verified torsional properties.

If the existing production solver cannot use the appropriate J without changing its default convention, test the candidate formulation in an isolated configuration.

Report the legacy and candidate results separately.

Do not declare the legacy default validated merely because the candidate formulation passes.

## 22. Task 2.18 — Thermal expansion benchmarks

Verify the existing thermal load implementation using independently defined simple models.

### Free thermal expansion

For a uniform temperature change:

delta = alpha × delta_T × L

Verify:

- Expected axial expansion or contraction.
- Negligible axial restraint force when expansion is permitted.
- Correct sign for heating and cooling.

### Fully restrained thermal expansion

For a uniform temperature change with axial expansion prevented:

N = EA × alpha × delta_T

Verify:

- Correct axial force magnitude.
- Compression during restrained heating.
- Tension during restrained cooling.
- Support reaction consistency.
- Appropriate displacement restraints.

Use explicitly defined thermal expansion coefficients.

Do not invent missing thermal properties for the original bridge.

Do not introduce thermal gradients or temperature-dependent material behavior unless already implemented.

## 23. Task 2.19 — Global force equilibrium

Implement or strengthen global force equilibrium verification.

For each supported analysis case and executed combination, verify the relationship between applied external forces and support reactions.

Report signed residuals in:

- Global X.
- Global Y.
- Global Z.

Also report:

- Resultant residual magnitude.
- Applied load magnitude or suitable reference scale.
- Normalized residual.
- Absolute acceptance tolerance.
- Relative acceptance tolerance.
- Pass, warning, or fail status.

Ensure loads applied directly at restrained DOFs are included correctly.

Use consistent units.

Avoid double counting member loads and their equivalent nodal representations.

Do not treat equilibrium alone as proof of correct structural response.

## 24. Task 2.20 — Global moment equilibrium

Implement or strengthen global moment equilibrium verification.

Use a clearly declared reference point.

Include:

- Applied nodal moments.
- Moments generated by applied forces about the reference point.
- Equivalent member load moments where applicable.
- Support reaction forces and their moment arms.
- Support reaction moments.

Verify moment residuals about global X, Y, and Z.

Report units consistently, preferably kN·m where compatible with the existing project convention.

Test:

- A cantilever.
- A simply supported beam.
- A portal frame.
- A three-dimensional inclined structure.
- The full bridge model.

Verify that changing the reference point produces mathematically consistent equilibrium results.

Do not double count equivalent nodal loads and original member loads.

Document tolerances using appropriate moment scales.

## 25. Task 2.21 — Joint equilibrium verification

Implement or strengthen joint-level equilibrium diagnostics.

For each analytical joint, account for:

- Connected member end forces.
- Connected member end moments.
- External nodal forces and moments.
- Equivalent member load contributions, as required by the adopted force convention.
- Support reactions where applicable.

Transform member end actions into a consistent global coordinate system.

Explicitly document whether recovered member end forces include fixed-end or equivalent-load corrections.

Avoid double counting these contributions.

Report residual forces and moments by joint.

Identify:

- Maximum joint force residual.
- Maximum joint moment residual.
- Governing node.
- Governing case or combination.
- Diagnostic tolerance.

Test joint equilibrium on independent benchmark structures before applying it to the full bridge.

## 26. Task 2.22 — Linear superposition verification

Verify linear superposition for the supported first-order linear elastic analysis.

Compare:

- Separate load-case solutions.
- Direct solution of the combined load vector.
- Factored superposition of individual load-case results.

Verify consistency for:

- Nodal translations.
- Nodal rotations.
- Member end forces.
- Support reactions.

Use positive and negative load factors.

Include at least one mixed-direction loading example.

Preserve the existing 30 combination definitions and 26 executed combinations.

Do not activate the four previously unexecuted combinations.

Do not claim code compliance for existing load combination factors.

Code verification remains assigned to Phase 4.

## 27. Task 2.23 — Discretization and convergence checks

Investigate the effect of member subdivision for representative benchmark structures.

Compare suitable discretizations such as:

- One element.
- Two elements.
- Four elements.
- Eight elements.

Evaluate:

- Displacement accuracy.
- Reaction accuracy.
- Member force accuracy.
- Recovery of intermediate response where supported.
- Computational behavior.

Recognize that certain Euler-Bernoulli element responses can be exact at nodes for compatible loading and interpolation.

Do not fabricate a convergence trend where exact results are expected.

Do not modify or subdivide the original Forth Bridge geometry during this phase.

Document whether the current bridge model has undergone any independent mesh or idealization adequacy assessment.

## 28. Task 2.24 — Numerical error and acceptance tolerances

Establish a documented verification tolerance framework.

Use:

Absolute error = |computed - reference|

Relative error = |computed - reference| / |reference|

For nonzero reference values, report relative error where meaningful.

For zero or near-zero reference values, use an appropriate absolute tolerance.

Do not divide by arbitrarily small reference values and misrepresent the resulting percentage.

Use tolerances appropriate to:

- Units.
- Structural response magnitude.
- Floating-point precision.
- Matrix conditioning.
- Analytical formulation.
- Numerical discretization.

Distinguish:

- Analytical benchmark tolerances.
- Numerical regression tolerances.
- Force equilibrium tolerances.
- Moment equilibrium tolerances.
- Joint equilibrium tolerances.
- Conditioning warning thresholds.

Provide justification for every acceptance criterion.

Identify tolerances that still require instructor approval.

Do not loosen tolerances simply because a test fails.

## 29. Task 2.25 — Automated test implementation

Preserve all 149 existing valid tests.

Add focused test modules following the existing repository's test conventions.

Suggested organization, subject to existing architecture:

- test_solver_formulation.py
- test_solver_benchmarks.py
- test_solver_stability.py
- test_solver_equilibrium.py
- test_solver_transformations.py
- test_solver_torsion.py

Avoid unnecessary duplication of existing test coverage.

New tests must cover:

- Element stiffness.
- Coordinate transformations.
- Global assembly.
- Support conditions.
- Existing release behavior.
- Equivalent nodal loads.
- Singular and unstable structures.
- Numerical diagnostics.
- Simply supported beams.
- Cantilever beams.
- Portal frames.
- Axial tension and compression.
- Torsion.
- Thermal expansion.
- Global force equilibrium.
- Global moment equilibrium.
- Joint equilibrium.
- Linear superposition.
- Relevant discretization checks.

Every discovered and corrected defect must receive a dedicated regression test.

Do not modify expected values without mathematical justification.

If an old test encodes an incorrect formulation, preserve its intended verification purpose, document the defect, and replace the incorrect expectation with an independently established result.

## 30. Task 2.26 — Solver performance and computational efficiency

Measure the performance of the existing full-model analysis.

Record:

- Model loading time.
- Stiffness assembly time.
- Matrix solution or factorization time.
- Basic load-case analysis time.
- Combination processing time.
- Diagnostic processing time.
- Total analysis time.
- Memory usage where practical.

Use the same environment and comparable execution conditions.

Preserve existing factorization reuse and efficient sparse operations where applicable.

Do not sacrifice correctness for speed.

Do not introduce unrelated performance optimization.

Investigate substantial performance regressions introduced by Phase 2 diagnostics.

Document any necessary accuracy-versus-performance trade-offs.

## 31. Task 2.27 — Full Forth Bridge regression verification

Run the complete original bridge analysis after implementing the authorized Phase 2 changes.

Verify preservation of:

- 861 nodes.
- 2,008 members.
- 16 supports.
- 14 section definitions.
- Existing material definitions.
- Individual member assignments.
- Geometry.
- Connectivity.
- Support configurations.
- Default load parameters.
- Nine basic load cases.
- Thirty combination definitions.
- Twenty-six executed combinations.

Compare the new results against the verified Phase 1 commit:

f39eebf8a825ad5042e50ea31445591cae577832

Compare all available:

- Load vectors.
- Nodal translations.
- Nodal rotations.
- Member end forces.
- Member end moments.
- Support reactions.
- Combination results.
- Global force equilibrium.
- Global moment equilibrium.
- Joint equilibrium.
- Solver diagnostics.
- Performance measurements.

Perform an equivalent comprehensive numerical comparison to the previous 2,229,238-component verification.

Separate results into:

1. Unchanged numerical behavior.
2. Expected floating-point differences.
3. Differences caused by independently verified mathematical corrections.
4. Experimental differences caused by candidate modeling assumptions.
5. Unexplained differences requiring investigation.

Do not require incorrect results to remain unchanged.

Every substantive numerical change must have a documented mathematical explanation and independent verification.

Do not mix experimental torsional results with the default baseline.

## 32. Task 2.28 — GUI integration and diagnostic presentation

Preserve the existing PyQt6 interface.

Make only necessary targeted changes to present Phase 2 solver diagnostics.

Where supported by the current interface, ensure users receive meaningful information about:

- Invalid structural models.
- Singular systems.
- Unstable configurations.
- Failed analysis.
- Numerical conditioning warnings.
- Equilibrium verification.
- Benchmark verification status.

Prevent failed or invalid analyses from appearing as successful.

Ensure old results are not displayed as current results following a failed or invalidated analysis.

Do not implement the comprehensive Phase 7 interface redesign.

Do not implement the Phase 8 renderer redesign.

Preserve Matplotlib as the current default renderer.

Verify that both Matplotlib and OpenGL remain operational.

## 33. Task 2.29 — Calculation report and validation integration

Ensure existing report-generation functions can access the new verification information.

Include or make available:

- Declared solver formulation.
- Analysis assumptions.
- Independent benchmark results.
- Absolute and relative errors.
- Verification tolerances.
- Force equilibrium.
- Moment equilibrium.
- Joint equilibrium.
- Numerical diagnostics.
- Known limitations.
- Torsional convention status.

Do not misrepresent unverified properties or modeling assumptions.

Do not claim that the complete original bridge model is independently validated merely because simplified benchmarks pass.

Do not perform the comprehensive Phase 10 report redesign.

Preserve existing report-generation functionality.

Generate controlled report outputs in temporary directories during testing.

## 34. Task 2.30 — Windows GUI regression verification

Perform controlled Windows application checks covering:

- Application startup.
- Original project loading.
- Model tab.
- Loads tab.
- Analysis execution.
- Result tables.
- Solver diagnostics.
- Existing property displays.
- Individual assignment persistence.
- Stale-result invalidation.
- Matplotlib rendering.
- OpenGL rendering.
- Renderer switching.
- All six editable load controls.
- Invalid-model handling.
- Clean shutdown.

Preserve the Phase 0.5 projectionMatrix compatibility fix.

Preserve all verified Phase 1 database behavior.

Distinguish automated GUI checks from actual manual interaction.

Maintain the outstanding manual GUI checklist.

Do not claim manual verification unless it has actually been performed.

## 35. Task 2.31 — Validation report and benchmark deliverables

Create reproducible benchmark outputs suitable for the academic project.

Include:

- Benchmark descriptions.
- Model diagrams where practical.
- Geometry and properties.
- Support and loading definitions.
- Analytical equations.
- Reference calculations.
- Computed results.
- Absolute errors.
- Relative errors.
- Tolerances.
- Pass or fail status.
- Interpretation.
- Limitations.

Produce machine-readable benchmark results in CSV or JSON.

Provide a reproducible command for running the benchmark suite independently.

Generate a concise validation PDF if compatible with the existing report architecture.

Ensure the validation PDF is derived from actual benchmark execution results rather than hardcoded passing values.

Keep validation outputs coordinated with the current solver version and commit.

## 36. Task 2.32 — Documentation and verification records

Update:

- AGENTS.md, where necessary.
- MASTER_AGENDA.md.
- TASK_TRACKER.md.
- VERIFICATION.md.
- CHANGELOG.md.
- Relevant solver documentation.
- Relevant database documentation.
- Relevant user guide sections.

Create the following records:

- verification/PHASE_2_SOLVER_AUDIT.md
- verification/PHASE_2_STIFFNESS_VERIFICATION.md
- verification/PHASE_2_TRANSFORMATION_VERIFICATION.md
- verification/PHASE_2_TORSION_AUDIT.md
- verification/PHASE_2_STABILITY_DIAGNOSTICS.md
- verification/PHASE_2_BENCHMARK_RESULTS.csv
- verification/PHASE_2_BENCHMARK_REPORT.md
- verification/PHASE_2_EQUILIBRIUM_REPORT.md
- verification/PHASE_2_SUPERPOSITION_REPORT.md
- verification/PHASE_2_ANALYSIS_COMPARISON.md
- verification/PHASE_2_PERFORMANCE_REPORT.md
- verification/PHASE_2_GUI_VERIFICATION.md
- verification/PHASE_2_TEST_RESULTS.txt
- verification/PHASE_2_CHANGED_FILES.md
- verification/PHASE_2_IMPLEMENTATION_REPORT.md
- verification/PHASE_2_CHECKSUMS.txt

Combine records only when doing so improves maintainability without losing required evidence.

For every modified function, document:

- File.
- Function name.
- Previous behavior.
- Identified deficiency.
- Modification.
- Mathematical justification.
- Affected functionality.
- Associated tests.
- Regression results.

Record all remaining limitations and deferred decisions.

## 37. Task 2.33 — Final automated verification

Execute the complete automated test suite.

Report:

- Original test count.
- Preserved test count.
- New test count.
- Total test count.
- Passed tests.
- Failed tests.
- Errors.
- Skipped tests.
- Execution duration.

Do not claim success while critical tests fail.

Investigate and resolve all detected implementation defects within the authorized scope.

Repeat affected regression tests after each correction.

Run the final complete suite after all modifications.

Verify the final full-model analysis and report-generation workflow.

## 38. Task 2.34 — Engineering decision and scope control

Classify findings as:

- Confirmed mathematical implementation defect.
- Confirmed software implementation defect.
- Numerical limitation.
- Unverified engineering property.
- Unverified physical modeling assumption.
- Missing feature.
- Future enhancement.

You are authorized to correct confirmed mathematical and software implementation defects within Phase 2.

You are authorized to implement the independent benchmark framework, equilibrium verification, and numerical diagnostics.

You are not authorized to silently change:

- Original bridge geometry.
- Original support idealization.
- Original member releases.
- Original material assumptions.
- Unverified section properties.
- Default legacy torsional convention.
- Load combination factors.
- Wind or seismic assumptions.

For decisions requiring approval, provide a concise evidence-based recommendation.

Continue independent authorized tasks instead of unnecessarily stopping the entire phase.

If a pending decision prevents full acceptance, clearly identify Phase 2 as partially verified rather than complete.

## 39. Task 2.35 — Local commit and cumulative backup

Review the complete Git diff.

Confirm that all changes are relevant to Phase 2.

Exclude:

- Virtual environment binaries.
- Python caches.
- Credentials.
- Unrelated temporary files.
- Redundant archives.
- Unnecessary large generated files.

If all mandatory Phase 2 acceptance criteria are satisfied, create a local commit on:

phase-2-solver-validation

Suggested commit message:

Validate structural solver formulations, analytical benchmarks, stability, and equilibrium

Create a cumulative backup:

C:\Projects\Forth_Bridge_Phase2_Verified.zip

Verify archive integrity.

Record the SHA-256 checksum in a separate checksum file.

Preserve all earlier protected backups.

If an engineering decision remains unresolved, you may create a clearly labeled local checkpoint commit containing the successfully verified work.

In that situation, use a backup name such as:

C:\Projects\Forth_Bridge_Phase2_Partial.zip

Do not label incomplete verification as fully verified.

Do not push, publish, merge, or open a pull request.

## 40. Mandatory Phase 2 acceptance criteria

Phase 2 may be considered implementation-complete and automatically verified only when:

- The verified Phase 1 baseline remains recoverable.
- All relevant solver formulations have been audited.
- Element stiffness has been independently verified.
- Coordinate transformations have been independently verified.
- Global stiffness assembly has been verified.
- Boundary-condition application has been verified.
- Existing member release behavior is verified or its unsupported status is clearly documented.
- Structural instability and singularity diagnostics operate correctly.
- Numerical conditioning diagnostics are documented and tested.
- Simply supported beam benchmarks pass.
- Cantilever beam benchmarks pass.
- Portal frame benchmarks pass.
- Axial tension and compression benchmarks pass.
- Pure torsion benchmarks pass for the applicable formulation.
- The default torsional convention has an explicit documented engineering resolution or remains an identified acceptance blocker.
- Thermal expansion benchmarks pass.
- Global force equilibrium is verified.
- Global moment equilibrium is verified.
- Joint equilibrium is verified.
- Linear superposition is verified.
- All valid previous tests pass.
- All new mandatory tests pass.
- Full-model regression differences are explained.
- Geometry and database integrity are preserved.
- Existing GUI and renderer functionality remains operational.
- Benchmark evidence is reproducible.
- Documentation is complete.
- A verified local commit and cumulative backup are created.

Record manual GUI verification separately.

Do not claim professional engineering certification or actual bridge safety verification.

## 41. Final implementation report

Provide a comprehensive final report containing:

1. Phase 2 completion status.
2. Actual working directory.
3. Development branch.
4. Starting and final commit hashes.
5. Solver formulation audit findings.
6. Confirmed mathematical defects.
7. Confirmed software defects.
8. Implemented corrections.
9. Local stiffness matrix verification.
10. Coordinate transformation verification.
11. Global assembly verification.
12. Boundary-condition verification.
13. Member release findings.
14. Torsional constant investigation.
15. Legacy-versus-catalog torsional comparison.
16. Required torsional engineering decision.
17. Stability diagnostics.
18. Numerical conditioning diagnostics.
19. Simply supported beam results.
20. Cantilever beam results.
21. Portal frame results.
22. Axial tension and compression results.
23. Pure torsion results.
24. Thermal expansion results.
25. Global force equilibrium results.
26. Global moment equilibrium results.
27. Joint equilibrium results.
28. Linear superposition results.
29. Discretization findings.
30. Benchmark tolerance justification.
31. Automated test results.
32. Full-model numerical comparison.
33. Geometry and database preservation.
34. Performance comparison.
35. GUI and renderer verification.
36. Modified files and functions.
37. Generated validation deliverables.
38. Remaining manual verification.
39. Remaining engineering limitations.
40. Outstanding approval requirements.
41. Backup location and SHA-256 checksum.
42. Phase 3 readiness assessment.

Clearly distinguish verified results from assumptions, experimental results, and unresolved issues.

## 42. Execute now

I authorize the direct implementation of all Phase 2 tasks within the stated scope.

Do not merely describe what should be implemented.

Inspect the actual files, implement the required changes, integrate them with the existing application, run independent benchmarks, correct confirmed defects, perform regression verification, and save the cumulative project state.

Execute tasks sequentially where dependencies require it.

Continue independent tasks when a separate engineering decision remains pending.

Pause only for genuine blockers, essential permission requests, or substantive engineering decisions requiring approval.

Preserve all working functionality and all previous verified development improvements.

Do not begin Phase 3.

Begin Phase 2 implementation now.