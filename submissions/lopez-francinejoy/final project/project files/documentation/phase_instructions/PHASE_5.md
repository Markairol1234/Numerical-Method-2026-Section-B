# PHASE 5 — COMPLETE STRUCTURAL ANALYSIS RESULTS, MEMBER FORCES, TORSION, DEFLECTIONS, AND ENVELOPES

## 1. Development authorization

You are authorized to begin Phase 5 of the Forth Bridge Structural Software development project.

Act as a senior computational structural analysis software developer, finite element analysis specialist, numerical verification engineer, Python developer, and PyQt6 application developer.

Your objective is to implement, integrate, independently verify, and document a complete structural analysis results system for the existing supported academic 3D frame model.

This is an actual implementation task.

Directly implement all necessary improvements in the existing project files.

Do not merely provide recommendations, example code, pseudocode, or proposed implementations.

Every completed task must be integrated into the actual application, tested, documented, and preserved in the cumulative project baseline.

The application remains an academic structural analysis tool. Do not represent it as certified engineering software or as suitable for real-world structural safety decisions.

## 2. Verified development baseline

Repository:

`C:\Projects\Forth_Bridge_Project`

Current verified branch:

`phase-4.5-comprehensive-audit`

Verified baseline commit:

`aab988b02cea67c13bf53a08fb63175d2d93dbb0`

Create the new development branch:

`phase-5-results-and-envelopes`

Use the existing Python environment:

`C:\Projects\Forth_Bridge_Project\.venv\Scripts\python.exe`

Verified cumulative archive:

`C:\Projects\Forth_Bridge_Phase4_5_Verified.zip`

Expected SHA-256:

`3b03a0f058c3808b2169cebc8339937c4c6e50ca04c81f90c101942ca8ed6554`

Expected baseline verification:

- 191 automated tests passed.
- Zero failures, errors, or skips.
- 548 independent benchmark response checks passed.
- 861 nodes.
- 2,008 members.
- 16 supports.
- 14 section definitions.
- Nine default basic load cases.
- 30 default combination definitions.
- 26 combinations executed by default.
- 35 default analysis scenarios.
- All 30 combination definitions computationally executable.
- 2,666,982 numerical components matched Phase 4 exactly.
- Seven confirmed Phase 4.5 defects corrected and regression-verified.
- Four high-severity and three medium-severity defects corrected.
- Verified cumulative archive contains 239 files.
- All 43 audit manifest checksums passed.

Verify the actual repository and baseline before modifying any files.

Do not push, merge, or begin Phase 6.

## 3. Permanent development rules

Follow all established project governance requirements.

Preserve what works.

Fix what is incorrect.

Add what is missing.

Improve only what is necessary.

Verify everything affected.

Do not unnecessarily alter working functions, classes, algorithms, interfaces, or file structures.

Do not perform broad stylistic refactoring.

Do not replace the existing solver architecture unless a confirmed computational defect requires a targeted correction.

Preserve:

- Original bridge geometry.
- Original connectivity.
- Node and member identifiers.
- Existing support assumptions.
- Existing section properties.
- Existing material properties.
- Existing load-generation assumptions.
- Existing default combination definitions and factors.
- Existing project editor functionality.
- Existing project persistence.
- Existing manual load functionality.
- Existing custom combination functionality.
- Existing dependency pins.
- Existing renderer functionality.
- Existing historical verification records.
- Existing valid automated tests.

Do not introduce arbitrary engineering assumptions.

Do not fabricate results, benchmark evidence, design capacities, or regulatory compliance.

Do not weaken existing tests to achieve passing results.

Do not change the original bridge model merely to obtain more favorable analysis results.

## 4. Preserve all Phase 4.5 corrections

The following seven verified corrections are mandatory regression requirements:

1. Load-vector cache invalidation after in-place load edits.
2. Normal validation of oversized numeric inputs.
3. CSV export protection against project database overwrite.
4. PDF report protection against project database overwrite.
5. Complete nested project paths in distributable archives.
6. Unique scenario identification and correct member-force cache behavior for same-named scenarios.
7. Corrected PDF table clipping and spacing.

Preserve project-open validation of manual load targets.

Preserve protection against reserved filenames, resolved aliases, symbolic links, existing hard links, and other verified destination-path cases.

Preserve active-project isolation and stale-result protection.

Do not reintroduce scenario identification based solely on display names.

## 5. Governance, backup, and interruption recovery

Read and follow:

- `AGENTS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `VERIFICATION.md`
- `DEVELOPMENT_PROGRESS.md`
- `PROJECT_REQUIREMENTS.md`
- `RENDERER_REQUIREMENTS.md`
- `CHANGELOG.md`
- All applicable previous phase instructions.
- Existing solver documentation.
- Existing results documentation.
- Phase 4.5 implementation report.
- Phase 4.5 bug register.
- Phase 4.5 closeout matrix.
- Existing independent benchmark records.

Save these instructions as:

`documentation/phase_instructions/PHASE_5.md`

Create a protected preimplementation backup outside the repository.

Verify its integrity and record its checksum.

Preserve all earlier backups and cumulative archives.

Maintain `DEVELOPMENT_PROGRESS.md` after every significant implementation milestone.

Record:

- Completed tasks.
- Partially completed tasks.
- Pending tasks.
- Modified files.
- Modified functions.
- Engineering decisions.
- Executed tests.
- Verification results.
- Confirmed defects.
- Current blockers.
- Exact next implementation step.

Maintain recoverable local checkpoints.

If interrupted, resume from the actual working tree and recorded progress.

Do not restart completed implementation unnecessarily.

## 6. Phase 5 results architecture audit

Before implementation, inspect the actual existing results architecture.

Identify how the application currently calculates, stores, retrieves, displays, and exports:

- Nodal displacements.
- Nodal rotations.
- Element end forces.
- Member station forces.
- Support reactions.
- Support moments.
- Torsional moments.
- Load-case results.
- Load-combination results.
- Existing force diagrams.
- Existing deflected shapes.
- Existing envelopes.
- Existing member inspection.
- Existing result tables.
- Existing report outputs.

Inspect the actual responsibilities of:

- `bridge_core.py`
- `bridge_results.py`
- `bridge_app.py`
- `bridge_render.py`
- `bridge_reports.py`
- `forth_bridge_calculation_report.py`
- Other relevant active modules.

Do not assume that historical implementation reports accurately describe the current source.

Identify which capabilities are already implemented, incomplete, incorrect, duplicated, or missing.

Preserve verified existing implementations.

Establish a single consistent results-data interface wherever practical without unnecessarily replacing working architecture.

The solver, GUI, renderers, CSV exports, and reports must obtain consistent numerical results from the active analysis.

## 7. Local coordinate systems and sign conventions

Establish and document the actual local member coordinate convention.

Verify:

- Local x-axis orientation from member start node to end node.
- Local y-axis orientation.
- Local z-axis orientation.
- Right-handed coordinate system.
- Local-to-global transformations.
- Global-to-local transformations.
- Transformation of forces.
- Transformation of moments.
- Transformation of translations.
- Transformation of rotations.

Preserve the existing global coordinate convention:

- Global X: longitudinal direction.
- Global Y: vertical direction.
- Global Z: transverse direction.

Verify the actual CSV coordinate mapping.

Do not silently change existing coordinate conventions.

Document the sign convention for all six internal force components:

- N: axial force.
- Vy: local y-direction shear.
- Vz: local z-direction shear.
- T: torsional moment about local x.
- My: bending moment about local y.
- Mz: bending moment about local z.

Explicitly distinguish element nodal end-action signs from internal section-force signs.

Use a consistent documented internal-force convention throughout the application.

Where practical, provide a local-axis and sign-convention illustration.

Do not assume that local y or local z automatically represents the major bending axis.

Determine major and minor axes from actual section properties and the implemented section orientation.

## 8. Complete six-component member force recovery

Ensure every supported frame member has recoverable internal forces:

- Axial force N.
- Shear force Vy.
- Shear force Vz.
- Torsional moment T.
- Bending moment My.
- Bending moment Mz.

Use the actual solved element displacement state and applied element loads.

Recover forces consistently with the existing finite element formulation.

Verify all relevant contributions from:

- Nodal forces.
- Nodal moments.
- Member point loads.
- Uniformly distributed member loads.
- Generated bridge loads.
- Thermal effects.
- Signed load combinations.

Do not infer internal forces from visual appearance.

Do not use absolute values as a substitute for signed force recovery.

Do not report unavailable components as zero.

Distinguish:

- Calculated zero.
- Not applicable.
- Not calculated.
- Unavailable.
- Invalid or stale result.

## 9. Axial force recovery

Verify axial force recovery for:

- Pure tension.
- Pure compression.
- Axial nodal loading.
- Axial member point loading.
- Axial uniformly distributed loading.
- Inclined members.
- Arbitrarily oriented 3D members.
- Free thermal expansion.
- Restrained thermal expansion.
- Signed load combinations.

Verify that the documented tension and compression signs are consistent across:

- Solver outputs.
- Member end forces.
- Station forces.
- Result tables.
- Diagrams.
- Envelopes.
- CSV exports.
- Reports.

Add independent analytical tests.

## 10. Shear force recovery

Verify both local shear components independently.

Include:

- Local y-direction loading.
- Local z-direction loading.
- Point loads.
- Uniformly distributed loads.
- Multiple supported loads on one member.
- Inclined members.
- Arbitrarily oriented members.
- Signed combinations.

Verify the correct shear variation along each member.

Verify the shear discontinuity across concentrated member forces.

Do not interchange Vy and Vz.

Verify the relationship between shear and bending moment using the documented sign convention.

## 11. Bending moment recovery

Verify bending moments about both local transverse axes.

Include:

- Pure bending.
- Cantilever bending.
- Simply supported bending.
- Point-loaded members.
- Uniformly loaded members.
- Combined transverse loading.
- Arbitrarily oriented members.
- Signed combinations.

Verify:

- End moments.
- Intermediate moments.
- Positive and negative moments.
- Moment continuity where applicable.
- Critical moment locations.
- Zero crossings where applicable.
- Relationship between shear and moment.

Do not interchange My and Mz.

Do not infer major or minor bending solely from the component name.

## 12. Torsional moment recovery

Implement or complete torsional moment recovery for the existing supported frame formulation.

Verify:

- Torsional end actions.
- Internal torsional moment.
- Local x-axis moment transformation.
- Torsional rotation.
- Pure torsion benchmark.
- Combined axial, bending, and torsional response.
- Signed combination response.
- Torsional station results.
- Torsional envelopes.
- Torsional diagrams.
- Torsional CSV exports.

Preserve the established provisional academic torsional stiffness convention:

`J_effective = Iy + Iz`

Preserve the distinction between catalog J and effective J.

Preserve the existing meaning of exported `J_m4`.

Do not silently replace the effective torsion constant with the catalog value.

Document that the polar second moment convention is not generally equivalent to the Saint-Venant torsion constant for noncircular sections.

Do not claim physical torsional validation beyond the actual supported formulation and independent academic benchmarks.

## 13. Member end-force verification

Verify member end forces at both member ends.

Distinguish:

- Element nodal actions.
- Internal section forces immediately inside the member.
- Applied end loads.
- Recovered support or joint forces.

Ensure consistent transformations and signs.

Verify that the station-force recovery agrees with the appropriate internal end-section values.

Investigate discrepancies rather than forcing incompatible end-action conventions to match.

Preserve existing joint equilibrium verification.

## 14. Member station-force recovery

Implement complete station-force recovery for all six internal force components.

Use the actual member length and local coordinate.

Support:

- Physical station coordinate in meters.
- Normalized station coordinate from 0 to 1.
- Member start station.
- Member end station.
- Intermediate stations.
- Concentrated-load locations.
- Critical locations where analytically supported.

Preserve existing station sampling where it remains useful.

Do not rely exclusively on a fixed number of equally spaced stations for determining extrema.

Ensure that station results include:

- Member ID.
- Scenario type.
- Scenario ID.
- Scenario display name.
- Station coordinate.
- Normalized station.
- Discontinuity side where applicable.
- All six signed internal force components.
- Units.
- Result validity.

Ensure consistent station ordering.

Avoid duplicate station records unless required to represent distinct left-hand and right-hand limits.

## 15. Point-load discontinuities

Verify the treatment of concentrated member loads.

At each applicable concentrated-load position, recover:

- Left-hand internal force state.
- Right-hand internal force state.

Represent discontinuities explicitly.

Do not approximate a concentrated load as a distributed load merely to simplify plotting.

Do not average left-hand and right-hand values when doing so conceals a physical discontinuity.

Verify the correct jumps in axial force or shear force for supported concentrated forces.

Verify moment continuity across concentrated forces where applicable.

If concentrated member moments are not supported by the existing load model, document that limitation rather than inventing support.

Test:

- Single point load.
- Multiple point loads.
- Positive and negative loads.
- Point loads near member boundaries.
- Point loads at supported boundary positions.
- Combined point and distributed loads.
- Signed combinations.

Ensure diagrams represent discontinuities correctly.

Ensure extrema calculations consider both sides of each discontinuity.

## 16. Distributed-load force variation

Verify internal force variation under supported uniform member loads.

Include:

- Axial distributed loading.
- Transverse distributed loading.
- Local y-direction loading.
- Local z-direction loading.
- Combined distributed and concentrated loading.
- Arbitrarily oriented members.
- Positive and negative combination factors.

Verify the appropriate constant, linear, or polynomial variation dictated by the actual supported formulation.

Use analytical equilibrium relationships to verify force recovery.

Do not substitute straight-line interpolation between end forces when distributed loading produces nonlinear internal-force variation.

## 17. Critical stations and exact extrema

Implement critical-station detection where analytically supported.

Evaluate applicable:

- Member endpoints.
- Concentrated-load locations.
- Left-hand and right-hand discontinuity values.
- Roots of shear corresponding to bending moment extrema.
- Roots of other relevant force derivatives.
- Deflection extrema where the implemented displacement formulation supports them.

For piecewise force functions, evaluate each valid interval separately.

Reject roots outside their valid intervals.

Handle:

- Zero-length intervals.
- Coincident critical stations.
- Constant force components.
- Near-zero coefficients.
- Repeated roots.
- Numerical tolerance.
- Floating-point boundary behavior.

Do not claim exact extrema for quantities calculated only through sampling.

Where exact recovery is unavailable, identify the result as sampled or approximate and record the sampling method.

Provide deterministic tie handling.

Verify critical locations using independent analytical examples.

## 18. Nodal translations and rotations

Ensure the complete six-degree-of-freedom nodal displacement state is available:

- UX.
- UY.
- UZ.
- RX.
- RY.
- RZ.

Provide appropriate units:

- Translations in meters or millimeters.
- Rotations in radians, with clearly labeled optional degree conversion.

Verify:

- Global component values.
- Local transformations where displayed.
- Translation magnitude.
- Restrained DOF behavior.
- Free DOF behavior.
- Signed combinations.
- Thermal displacement.
- Result validity.

Do not mix translations and rotations in a single displacement magnitude.

Do not calculate a vector magnitude from incompatible envelope component extrema.

## 19. Member displacement and deflection recovery

Audit the existing displacement interpolation.

Implement or complete member displacement recovery consistent with the supported element formulation.

Distinguish:

- Nodal translations.
- Nodal rotations.
- Interpolated member displacement.
- Absolute displacement in global coordinates.
- Local member displacement.
- Deflection relative to the displaced member chord.
- Resultant translation magnitude.

Account for member orientation.

Where supported by the formulation, include load-dependent displacement contributions needed for accurate within-member deflection.

Do not assume that nodal displacement interpolation alone reproduces the exact deflection field under every member load.

Document whether each result is:

- Exact for the supported analytical case.
- Finite element interpolated.
- Load-corrected.
- Sampled.
- Approximate.

Verify against independent simply supported and cantilever benchmarks.

Verify that recovered member displacement matches solved nodal translations at the endpoints.

Do not present visually amplified deformation as actual physical displacement.

## 20. Support reactions and moments

Ensure complete support reaction recovery.

Provide:

- FX.
- FY.
- FZ.
- MX.
- MY.
- MZ.

Use the actual support restraint configuration.

Verify:

- Translational restraint reactions.
- Rotational restraint moments.
- Global coordinate conventions.
- Reaction signs.
- Reactions under manual loads.
- Reactions under generated loads.
- Reactions under signed combinations.
- Thermal restraint reactions.
- Force equilibrium.
- Moment equilibrium.

Clearly identify the reference point used for global moment equilibrium.

Preserve existing joint equilibrium verification.

Do not imply that equilibrium alone establishes numerical accuracy.

Provide support identifiers and associated node identifiers.

## 21. Thermal result verification

Preserve the existing C9 temperature load and editable temperature setting.

Verify the existing supported uniform-temperature formulation.

Include independent checks for:

- Free axial expansion.
- Fully restrained axial expansion.
- Positive temperature change.
- Negative temperature change.
- Zero temperature change.
- Combined thermal and mechanical loading.
- Signed thermal combination factors.

Distinguish:

- Thermal strain.
- Thermal expansion.
- Equivalent element loads.
- Internal axial force.
- Support reactions.
- Actual displacement.

Do not interpret equivalent thermal forces as ordinary externally applied mechanical loads.

Do not introduce unsupported thermal gradients or thermal bending assumptions.

Preserve the default temperature change of +15 °C unless explicitly authorized otherwise.

## 22. Scenario identity and results provenance

Every result must be associated with the correct analysis scenario.

Preserve the Phase 4.5 correction for same-named scenarios.

Use stable scenario identities that distinguish:

- Basic load cases.
- Load combinations.
- Custom load cases.
- Custom combinations.

Do not use display names as unique identifiers.

Include the actual factor definitions in cache dependencies where required.

Ensure result identity accounts for:

- Active project.
- Active model revision.
- Active analysis revision.
- Scenario type.
- Scenario ID.
- Relevant load factors.
- Relevant model and load inputs.

Verify that two scenarios with identical display names but different factors produce and retrieve the correct results independently.

Verify that editing a scenario invalidates affected results.

Do not retrieve results from an unrelated project with matching member or scenario identifiers.

## 23. Signed load-combination result recovery

Verify that existing linear superposition is applied consistently to supported linear analysis results.

Include:

- Nodal translations.
- Nodal rotations.
- Member end forces.
- Member station forces.
- Torsional moments.
- Support reactions.
- Support moments.
- Supported member displacement fields.

Verify:

- Positive factors.
- Negative factors.
- Zero factors.
- Multiple contributing cases.
- Custom combinations.
- Thermal combinations.
- Same-named combinations.

For linear results, verify representative combined responses against independently calculated weighted sums.

Where practical, compare selected combinations against a directly assembled combined-load solve.

Do not apply linear superposition to nonlinear quantities or unsupported analysis types.

Do not combine already calculated absolute maxima as though they were signed response states.

## 24. Signed member force envelopes

Implement or complete signed member force envelopes for all six components:

- N.
- Vy.
- Vz.
- T.
- My.
- Mz.

For every member and component, provide:

- Maximum signed value.
- Minimum signed value.
- Maximum absolute magnitude.
- Signed value associated with maximum absolute magnitude.
- Governing scenario for the maximum.
- Governing scenario for the minimum.
- Governing scenario for maximum absolute magnitude.
- Governing station for each extremum.
- Discontinuity side where applicable.
- Units.
- Result validity.

Use only valid, current, successfully executed analysis scenarios.

Do not silently include unexecuted combinations.

Do not silently exclude executed combinations from a selected envelope scope.

Support clearly identified envelope scopes where applicable:

- Basic load cases.
- Executed strength combinations.
- Executed service combinations.
- All executed combinations.
- User-selected valid scenarios.

Use the actual existing combination classifications.

Do not classify unverified combinations as code-compliant strength or service combinations.

If no valid scenarios exist in the selected scope, report that no envelope is available.

## 25. Station-wise envelopes

Implement station-wise signed maximum and minimum force envelopes where required for member diagrams and inspection.

Account for differing point-load positions and critical stations across scenarios.

Use a consistent evaluation strategy that preserves physical station locations.

At discontinuities, retain distinct left-hand and right-hand evaluations.

Do not compare different physical stations merely because they share the same array index.

Clearly distinguish:

- Station-wise envelope.
- Member-wide extrema.
- Individual scenario diagram.

Ensure the displayed governing scenario corresponds to the actual selected station and component.

## 26. Displacement and reaction envelopes

Implement appropriate signed envelopes for:

- Nodal translation components.
- Nodal rotation components.
- Translation magnitude.
- Support force components.
- Support moment components.
- Supported member deflection quantities.

For vector magnitudes, calculate the magnitude from each compatible scenario state before determining the governing envelope.

Do not construct a fictitious displacement vector using maximum components from different scenarios.

Identify the governing node, member, support, scenario, and station where applicable.

Document the exact scope of each envelope.

## 27. Governing scenarios and compatible simultaneous force states

This requirement is mandatory for future Phase 6 design checks.

At each governing member force location, retain or recover the complete compatible six-component force state from the same:

- Member.
- Scenario.
- Station.
- Discontinuity side.
- Analysis revision.

For example, when axial compression governs, the associated Vy, Vz, T, My, and Mz must come from that same scenario and station.

Do not construct a fictitious combined force state using unrelated component extrema.

Do not combine:

- Maximum axial compression from one combination.
- Maximum bending from another combination.
- Maximum torsion from another location.

Provide an appropriate results interface through which Phase 6 can evaluate compatible force states across relevant scenarios and stations.

Do not assume that the scenario governing one individual force component will necessarily govern a future interaction equation.

Do not implement steel capacity or interaction equations during Phase 5.

## 28. Serviceability results

Provide the supported displacement and deflection quantities needed for academic serviceability evaluation.

Include where applicable:

- Maximum vertical displacement.
- Maximum longitudinal displacement.
- Maximum transverse displacement.
- Maximum translation magnitude.
- Member-relative deflection.
- Governing scenario.
- Governing node or member.
- Governing station.

Clearly distinguish absolute displacement from member-relative deflection.

Do not invent allowable displacement limits.

Do not automatically apply ordinary building span-to-deflection limits to the Forth Bridge.

If an existing illustrative limit is retained, identify it explicitly as provisional and document its source and applicability limitations.

Provide configurable evaluation against user-approved limits only where consistent with the existing architecture.

When no verified limit exists, report the calculated response without claiming pass or fail.

Do not introduce unsupported building story-drift calculations for the bridge.

## 29. Member force diagrams

Implement or complete diagrams for:

- Axial force.
- Local y shear.
- Local z shear.
- Torsional moment.
- Local y bending.
- Local z bending.

Support the actual existing result-view architecture.

Provide:

- Selected scenario.
- Selected member.
- Selected force component.
- Physical member station.
- Signed numerical values.
- Units.
- Zero reference line.
- Positive and negative regions.
- Maximum and minimum values.
- Governing locations.
- Concentrated-load discontinuities.
- Appropriate diagram scaling.

Use actual recovered force data.

Do not use synthetic curves, placeholder values, or arbitrary diagram shapes.

For concentrated-load discontinuities, display the appropriate jump rather than a misleading sloped connection.

For distributed loading, preserve the actual recovered force variation.

Support individual scenario diagrams and clearly labeled envelope diagrams.

Do not display an envelope as though it represents one simultaneous structural response.

## 30. Deformed shape visualization

Implement or complete the existing deformed shape functionality.

Use the actual active analysis displacement results.

Provide:

- Undeformed reference geometry.
- Deformed geometry.
- Selected analysis scenario.
- Deformation scale factor.
- Actual displacement values.
- Appropriate units.
- Governing displacement location.
- Clear identification of amplified deformation.

Use supported member displacement interpolation where applicable.

Preserve the original analytical geometry.

Changing the visual deformation scale must not modify solver inputs or analytical results.

Do not construct a physically fictitious deformed shape from independent displacement envelope extrema.

If an envelope visualization is provided, clearly identify it as an envelope quantity rather than a simultaneous displaced structure.

Verify the displayed deformation direction against actual solved displacement vectors.

## 31. Results tables

Implement or improve the existing results tables without prematurely redesigning the entire application.

Provide accessible tables for:

- Nodal translations and rotations.
- Support reactions and moments.
- Member end forces.
- Member station forces.
- Member force extrema.
- Member force envelopes.
- Governing scenarios and stations.
- Supported displacement and deflection extrema.

Include appropriate:

- Identifiers.
- Scenario names and unique identities.
- Component names.
- Units.
- Signed values.
- Result validity.
- Sorting.
- Filtering or search where practical.
- Selection synchronization where supported.

Preserve sufficient internal numerical precision.

Display rounding must not alter the underlying results used for calculations.

Avoid unnecessarily loading millions of table cells into the GUI simultaneously.

Use efficient selected-member views, filtering, pagination, or existing model/view mechanisms where appropriate.

The complete spreadsheet interface redesign remains assigned to Phase 7.

## 32. Member results inspection

Provide an accessible member results inspection workflow using the existing GUI architecture.

For a selected member, provide:

- Member ID.
- Start and end node IDs.
- Member length.
- Assigned section.
- Assigned material.
- Local axes.
- Selected scenario.
- Member end forces.
- Member station forces.
- Six force components.
- Supported displacement and deflection quantities.
- Signed maximum and minimum values.
- Governing scenario and station.
- Force diagrams.
- Applicable envelope results.

Allow inspection of a specific member station where practical.

Ensure selecting a different member updates all associated result information.

Ensure selecting a different scenario updates the actual results rather than only changing labels.

Do not prematurely implement the complete Phase 9 member detail report system.

## 33. Matplotlib and OpenGL integration

Integrate Phase 5 results into the existing renderer architecture.

Establish consistent numerical result data for both renderers.

The renderer must not independently invent or recalculate engineering results using incompatible assumptions.

Preserve existing Matplotlib functionality.

Preserve existing OpenGL functionality.

Ensure existing supported result overlays consume the correct active-project results.

Where practical, expose renderer-independent data for:

- Member force diagrams.
- Result component values.
- Deflected geometry.
- Governing result locations.
- Result color mapping.
- Result legends.
- Scenario identity.
- Units.
- Deformation scale.

Do not prematurely implement the complete Phase 8 renderer redesign.

The Phase 4.5 audit established that OpenGL node and member mouse picking is not currently implemented.

Preserve this finding in the Phase 8 requirements.

Do not falsely claim OpenGL picking or complete renderer parity is implemented.

Keep Matplotlib as the default until the authorized Phase 8 OpenGL acceptance requirements are satisfied.

## 34. Result visualization settings

Within the existing supported interface, ensure applicable settings function correctly:

- Result component selection.
- Case selection.
- Combination selection.
- Envelope scope selection.
- Diagram visibility.
- Diagram scale.
- Deformation scale.
- Undeformed geometry visibility.
- Numerical label visibility.
- Result legend visibility.
- Units.

Preserve existing settings wherever possible.

Do not allow visual-only settings to invalidate valid analytical results unnecessarily.

Ensure visual settings do not alter the underlying numerical values.

Do not introduce nonfunctional controls.

Any new visible control must have actual implemented behavior.

## 35. CSV export integration

Implement or complete CSV exports for the Phase 5 results.

Provide applicable exports for:

- Nodal translations and rotations.
- Support reactions and moments.
- Member end forces.
- Member station forces.
- Member force extrema.
- Member force envelopes.
- Governing scenarios.
- Compatible simultaneous force states.
- Supported displacement and deflection results.

Preserve existing export schemas where practical.

If schema extensions are necessary, document them and preserve backward compatibility where reasonable.

Include:

- Stable identifiers.
- Scenario type.
- Scenario ID.
- Scenario display name.
- Component.
- Units.
- Signed values.
- Physical station.
- Normalized station.
- Discontinuity side where applicable.
- Governing scenario.
- Result validity.
- Envelope scope where applicable.

Use sufficient numerical precision for verification and downstream calculations.

Do not silently export rounded GUI display values as the full-precision analytical data.

Preserve Phase 4.5 file-write protection.

Do not allow any results export to overwrite essential project input files.

Handle failed writes clearly.

Do not claim multi-file exports are atomic unless that behavior is actually implemented and verified.

## 36. Calculation report integration

Update the existing calculation report sufficiently to incorporate Phase 5 results.

Include applicable:

- Analysis scenario identity.
- Local axes and sign conventions.
- Six internal force components.
- Member end-force summaries.
- Member station-force summaries.
- Torsional results.
- Signed member force extrema.
- Governing scenarios and stations.
- Support force and moment summaries.
- Nodal displacement summaries.
- Member deflection summaries.
- Envelope scope.
- Independent verification findings.
- Engineering assumptions.
- Known limitations.

Use companion CSV files for extensive detailed result records where appropriate.

Do not create an unnecessarily enormous PDF containing every station of every member and scenario.

Ensure the report accurately identifies the associated detailed exports.

Preserve the Phase 4.5 PDF layout corrections.

Inspect affected PDF pages for clipping, overlap, unreadable tables, and incorrect pagination.

Do not prematurely implement the complete Phase 10 report and drawing redesign.

## 37. Result caching and stale-result protection

Audit all new and existing result caches affected by Phase 5.

Ensure correct cache dependencies for:

- Active project.
- Geometry.
- Connectivity.
- Material assignments.
- Section assignments.
- Support restraints.
- Generated loads.
- Manual loads.
- Load combinations.
- Executed scenario selection.
- Temperature settings.
- Relevant analysis options.

Invalidate affected results when analytical inputs change.

Preserve valid results when only visual settings change.

Verify:

- In-place load edits.
- Same-named scenarios.
- Model editing.
- Load editing.
- Combination editing.
- Project switching.
- Failed analysis.
- Repeated analysis.
- Renderer switching.
- Report generation.
- CSV export.

Do not allow stale envelopes to remain marked current.

Do not allow failed analysis to expose previous results as the latest valid analysis.

Preserve the verified Phase 4.5 cache corrections.

## 38. Independent analytical verification

Preserve all existing 548 independent benchmark response checks.

Add meaningful independent Phase 5 benchmarks.

Use simple academic analytical models with independently established reference responses.

Include applicable tests for:

- Pure axial tension.
- Pure axial compression.
- Pure torsion.
- Cantilever with end point load.
- Cantilever with uniform load.
- Simply supported beam with point load.
- Simply supported beam with uniform load.
- Off-center point load.
- Multiple point loads.
- Combined point and distributed loading.
- Bending about both local transverse axes.
- Arbitrarily oriented 3D member.
- Combined axial, shear, bending, and torsional response.
- Free thermal expansion.
- Restrained thermal expansion.
- Positive and negative combination factors.
- Same-named scenarios.
- Signed envelopes.
- Critical station recovery.
- Compatible simultaneous force-state retrieval.
- Nodal translations and rotations.
- Member-relative deflection.
- Support reactions and moments.

Compare applicable:

- End forces.
- Station forces.
- Discontinuity values.
- Critical locations.
- Displacements.
- Rotations.
- Reactions.
- Moments.
- Envelope extrema.
- Governing scenario identities.

Reference values must be independent of the implementation being tested.

Do not generate expected benchmark results by calling the same production function under test.

Document absolute errors and relative errors where meaningful.

Use justified numerical tolerances.

For near-zero reference quantities, use appropriate absolute tolerances.

## 39. Full Forth Bridge model verification

Execute the complete original bridge model.

Preserve the expected default configuration:

- 861 nodes.
- 2,008 members.
- 16 supports.
- 14 section definitions.
- Nine default basic load cases.
- 30 default combination definitions.
- 26 default executed combinations.
- 35 default analysis scenarios.

Verify all six member force components across the applicable executed scenarios.

Verify:

- Complete member end-force recovery.
- Complete member station-force recovery.
- Torsional recovery.
- Nodal translations and rotations.
- Support forces and moments.
- Signed extrema.
- Governing scenarios.
- Governing stations.
- Compatible force states.
- Supported displacement and deflection recovery.
- Result exports.
- Report integration.

Verify that each valid member is represented in the selected envelope scope.

For a member-wide envelope format containing one row per member and force component, the default bridge should produce 12,048 rows for one complete six-component envelope scope:

2,008 members × 6 components = 12,048 rows.

If the actual export uses a different documented schema, verify the corresponding expected record count.

Do not hardcode expected results or generate placeholder rows to satisfy a record count.

Separately verify the four normally unexecuted thermal combinations without changing the default execution selection.

## 40. Numerical regression against Phase 4.5

Rerun all 191 existing valid automated tests.

Preserve all seven Phase 4.5 bug regressions.

Rerun all 548 existing independent benchmark checks.

Reproduce the previous 2,666,982-component comparison scope where applicable.

Compare:

- Geometry.
- Connectivity.
- Material properties.
- Section properties.
- Support restraints.
- Load vectors.
- Combination factors.
- Nodal displacements.
- Nodal rotations.
- Member end forces.
- Existing station forces.
- Support reactions.
- Global force equilibrium.
- Global moment equilibrium.
- Joint equilibrium.
- Solver diagnostics.

Require exact agreement for unchanged deterministic functionality where practical.

Phase 5 introduces new and potentially corrected result-recovery quantities.

Do not preserve an independently demonstrated incorrect station-force or deflection result merely to obtain exact regression agreement.

For every justified numerical change, document:

- Previous behavior.
- Confirmed deficiency.
- Affected files and functions.
- Independent reference.
- Corrected behavior.
- Previous numerical value.
- Corrected numerical value.
- Absolute difference.
- Relative difference where meaningful.
- Affected members and scenarios.
- Verification evidence.

Distinguish changes to result recovery from changes to the underlying solved structural response.

Investigate every unexplained numerical difference.

## 41. GUI and end-to-end verification

Launch the actual Windows application.

Verify the existing application workflow and newly implemented Phase 5 results.

Test:

- Opening the original bridge.
- Executing analysis.
- Selecting basic load cases.
- Selecting combinations.
- Selecting envelope scopes.
- Selecting member force components.
- Inspecting member end forces.
- Inspecting member station forces.
- Inspecting torsion.
- Inspecting nodal translations and rotations.
- Inspecting support reactions and moments.
- Inspecting member deflections.
- Inspecting governing scenarios and stations.
- Displaying force diagrams.
- Displaying deformed shapes.
- Changing visual scales.
- Exporting result CSVs.
- Generating the calculation report.
- Editing a load.
- Confirming stale-result invalidation.
- Reanalyzing.
- Confirming updated results.
- Switching projects.
- Restoring the original project.
- Clean application shutdown.

Use controlled Qt interaction where practical.

Test same-named scenarios through the actual result-selection workflow.

Clearly distinguish automated Qt verification from genuine human-operated GUI verification.

Preserve the outstanding manual GUI checklist.

## 42. Performance and memory verification

Measure the performance impact of the new results system.

Record applicable:

- Basic analysis time.
- Combination analysis time.
- Member station recovery time.
- Critical-station evaluation time.
- Envelope generation time.
- Results table loading time.
- Member inspection response time.
- CSV export time.
- Report generation time.
- Memory usage.

Use the full bridge model.

Use bounded repeated measurements and report the number of repetitions.

Avoid unnecessary repeated recovery of identical results.

Avoid storing redundant copies of large numerical arrays where practical.

Avoid creating all possible member diagrams simultaneously.

Do not introduce speculative optimizations.

Optimize only where supported by measured evidence or demonstrated architectural necessity.

Preserve numerical correctness and project isolation.

## 43. Edge cases and failure handling

Test applicable:

- Empty result selection.
- No executed combinations.
- Unexecuted scenario selection.
- Failed analysis.
- Stale results.
- Zero-force members.
- Constant-force members.
- Near-zero numerical values.
- Multiple equal extrema.
- Coincident critical stations.
- Point loads at supported endpoints.
- Negative factors.
- Zero factors.
- Same-named scenarios.
- Invalid member identifiers.
- Invalid station coordinates.
- Invalid envelope scopes.
- Nonfinite inputs.
- Project switching.
- Missing output directories.
- Protected export destinations.

The application must either handle supported conditions correctly or reject unsupported conditions with understandable diagnostics.

Do not conceal invalid results using fabricated zero values.

## 44. Required documentation

Create or update:

- `documentation/RESULTS_ARCHITECTURE.md`
- `documentation/LOCAL_AXES_AND_SIGN_CONVENTIONS.md`
- `documentation/MEMBER_FORCE_RECOVERY.md`
- `documentation/DISPLACEMENT_AND_DEFLECTION_RECOVERY.md`
- `documentation/RESULT_ENVELOPES.md`
- `documentation/RESULTS_EXPORT_SCHEMA.md`
- `verification/PHASE_5_BASELINE_AUDIT.md`
- `verification/PHASE_5_BENCHMARK_REPORT.md`
- `verification/PHASE_5_TEST_RESULTS.txt`
- `verification/PHASE_5_ANALYSIS_COMPARISON.md`
- `verification/PHASE_5_FULL_MODEL_RESULTS.md`
- `verification/PHASE_5_ENVELOPE_VERIFICATION.md`
- `verification/PHASE_5_GUI_VERIFICATION.md`
- `verification/PHASE_5_EXPORT_VERIFICATION.md`
- `verification/PHASE_5_PERFORMANCE_REPORT.md`
- `verification/PHASE_5_CHANGED_FILES.md`
- `verification/PHASE_5_IMPLEMENTATION_REPORT.md`
- `verification/PHASE_5_CHECKSUMS.txt`

Equivalent consolidated documentation is acceptable if all required information and evidence remain clearly identifiable.

Update all applicable governance files.

For every changed source file and important function, document:

- Reason for modification.
- Previous behavior.
- Implemented behavior.
- Affected components.
- Verification evidence.
- Remaining limitations.

## 45. Phase boundaries

Do not prematurely implement unrelated future phases.

Phase 6 remains responsible for:

- Steel capacity calculations.
- Buckling checks.
- Flexural strength checks.
- Shear strength checks.
- Interaction equations.
- Utilization ratios.
- Design-code verification.

Phase 7 remains responsible for:

- Complete MABE-inspired interface improvements.
- Expanded spreadsheet functionality.
- Advanced application organization.

Phase 8 remains responsible for:

- Complete OpenGL renderer parity.
- OpenGL node and member picking.
- High-DPI OpenGL selection.
- Shaded structural geometry.
- Improved navigation.
- Full renderer settings integration.
- OpenGL becoming the default for Model and Loads after verification.
- Removal of the PyVista option from Model View Settings.
- Preservation of Matplotlib as an available renderer.

Phase 9 remains responsible for:

- Complete member detail reports.
- Material take-off.

Phase 10 remains responsible for:

- Complete calculation report redesign.
- Coordinated vector structural drawings.

Phase 11 remains responsible for:

- A1 presentation poster.
- Complete user manual.
- Installation guide.

Phase 12 remains responsible for:

- Final integration.
- Complete acceptance testing.
- Final distributable package.

Implement only the results functionality and necessary supporting integration authorized for Phase 5.

## 46. Phase 5 acceptance criteria

Phase 5 may receive automated software acceptance only when:

- The actual existing results architecture has been audited.
- Local axes and sign conventions are documented and verified.
- All six supported member force components are recoverable.
- Member end-force recovery is verified.
- Member station-force recovery is verified.
- Point-load discontinuities are handled correctly.
- Distributed-load force variation is verified.
- Critical stations are evaluated where analytically supported.
- Exact and sampled extrema are clearly distinguished.
- Nodal translations and rotations are available.
- Supported member displacement and deflection recovery is verified.
- Support forces and moments are available.
- Thermal response is verified within the existing formulation.
- Signed envelopes are implemented.
- Governing scenario identities and stations are retained.
- Compatible simultaneous force states are recoverable.
- Serviceability quantities are available without fabricated limits.
- Force diagrams use actual numerical results.
- Deformed shapes use actual compatible displacement states.
- Existing results tables and member inspection are integrated.
- CSV exports contain correct values and identifiers.
- Calculation report integration is verified.
- Active-project isolation remains functional.
- Stale-result protection remains functional.
- All 191 existing valid tests pass.
- All new regression tests pass.
- All 548 existing independent benchmark checks pass.
- New independent Phase 5 benchmarks pass.
- All 35 default scenarios pass applicable equilibrium verification.
- All 30 default combination definitions remain computationally executable.
- No unexplained numerical regression remains.
- All seven Phase 4.5 bug corrections remain intact.
- No known unresolved critical or high-severity software defect prevents acceptance.
- Original model data remains protected.
- Remaining manual verification and engineering validation limitations are disclosed.
- Documentation and recovery records are complete.

Do not claim complete physical or regulatory validation.

Do not claim that the application is guaranteed to contain no bugs.

If substantive requirements remain incomplete, report partial status and identify the exact remaining tasks.

## 47. Local commit and cumulative archive

Inspect the complete Git diff.

Verify that all source modifications are necessary and authorized.

Verify that no unnecessary virtual environments, caches, temporary projects, credentials, or unrelated files are tracked.

Verify the original bridge input data integrity.

Create an appropriate final local commit, preferably:

`Implement verified structural results recovery and governing envelopes`

Create:

`C:\Projects\Forth_Bridge_Phase5_Verified.zip`

Verify:

- Archive integrity.
- Nested project paths.
- Required model files.
- Required application files.
- Required test files.
- Required documentation.
- Verification evidence.
- Manifest completeness.
- SHA-256 checksum.

Preserve all earlier backups and archives.

If Phase 5 remains incomplete, create an accurately labeled partial checkpoint and archive instead.

Do not push or merge.

## 48. Required final implementation report

Provide a comprehensive final report containing:

- Phase 5 completion status.
- Repository path.
- Active branch.
- Starting baseline commit.
- Final local commit.
- Working tree status.
- Existing results architecture findings.
- Implemented results capabilities.
- Preserved existing functionality.
- Local-axis verification.
- Sign-convention verification.
- Six-component force recovery verification.
- End-force verification.
- Station-force verification.
- Point-load discontinuity verification.
- Distributed-load verification.
- Critical-station verification.
- Torsional verification.
- Nodal displacement and rotation verification.
- Member deflection verification.
- Support reaction verification.
- Thermal verification.
- Signed envelope verification.
- Governing scenario verification.
- Compatible force-state verification.
- Results table verification.
- Member inspection verification.
- Force diagram verification.
- Deformed shape verification.
- GUI integration verification.
- Matplotlib integration verification.
- Existing OpenGL integration status.
- CSV export verification.
- Calculation report verification.
- Existing tests preserved.
- New tests added.
- Complete automated test results.
- Independent benchmark results.
- Full bridge numerical regression.
- Global and joint equilibrium results.
- Full model envelope record counts.
- Performance measurements.
- Confirmed defects and corrections.
- Files and functions modified.
- Remaining limitations.
- Remaining manual GUI verification.
- Remaining physical and regulatory validation.
- Protected backup location.
- Cumulative archive location.
- Archive checksum.
- Whether Phase 6 is ready for separate authorization.

Provide actual evidence and file paths.

Do not invent implementation statistics, numerical values, test results, or completion claims.

## 49. Final execution instruction

Proceed with Phase 5 implementation now.

Inspect the actual existing code before modifying it.

Preserve all verified functionality.

Directly implement every necessary Phase 5 improvement in the actual project files.

Independently verify the numerical results.

Integrate the completed functionality into the application.

Maintain recoverable progress throughout implementation.

Correct confirmed defects using minimal targeted modifications.

Do not unnecessarily change working functions.

Do not stop after producing recommendations.

Do not push, merge, or begin Phase 6.

END OF PHASE 5 INSTRUCTIONS.