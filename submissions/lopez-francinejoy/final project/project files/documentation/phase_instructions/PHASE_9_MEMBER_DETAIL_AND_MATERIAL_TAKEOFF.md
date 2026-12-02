# FORTH BRIDGE STRUCTURAL SOFTWARE
# PHASE 9 — COMPREHENSIVE MEMBER DETAIL REPORT AND MATERIAL TAKE-OFF

## 1. Implementation authorization and accepted baseline

Phase 8.5 has passed bounded software acceptance.

Phase 9 is now explicitly authorized.

Continue directly in the actual repository:

`C:\Projects\Forth_Bridge_Project`

Current branch:

`phase-8-5-integration-audit`

Latest accepted checkpoint:

`5ff47152ecd57527093edd394b1f80e4aa285303`

Latest cumulative verified archive:

`C:\Projects\Forth_Bridge_Phase8_5_Verified.zip`

Archive SHA-256:

`cc78a9e3357a84446c3debbc8c28c2b2c306ee2169bc70449cf05ffffbc5bda0`

Accepted baseline:

- 230 passing automated tests.
- Zero failures, errors, or skips.
- Three independent benchmarks passed.
- 711 packaged files.
- 710 verified payload hashes.
- 46 SVG assets.
- 23,305,785 previously verified exact numerical comparisons across 35 scenarios.
- 861 structural nodes.
- 2,008 structural members.
- 16 supports.
- 14 section definitions.
- Nine original basic load cases.
- 30 load combination definitions.
- Five existing workspaces.
- OpenGL default for Model and Loads on supported interactive systems.
- Matplotlib retained as an alternative and fallback.
- Existing result recovery and signed envelope infrastructure.
- Existing academic steel assessment infrastructure.
- Existing calculation report and CSV export functionality.
- Accepted Phase 7 interface and spreadsheet functionality.
- Accepted Phase 8 renderer functionality.
- Accepted Phase 8.5 cross-functional integration corrections.

Inspect the actual repository state before proceeding.

Create the local development branch:

`phase-9-member-detail-and-material-takeoff`

Create it from the latest valid accepted Phase 8.5 implementation.

If a newer authorized checkpoint exists, inspect and preserve it rather than automatically rolling back.

Do not push or merge without explicit authorization.

## 2. Governing project instructions

Read and reconcile:

- `AGENTS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `PROJECT_REQUIREMENTS.md`
- `RENDERER_REQUIREMENTS.md`
- `DEVELOPMENT_PROGRESS.md`
- `VERIFICATION.md`
- `CHANGELOG.md`
- `documentation/phase_instructions/MASTER_CORRECTIVE_REQUIREMENTS.md`
- `documentation/RESULT_ENVELOPES.md`
- `documentation/RENDERER_PARITY_MATRIX.md`
- `documentation/UI_FUNCTION_MIGRATION_MAP.md`
- `documentation/SCREENSHOT_DEFECT_REGISTER.md`
- `verification/PHASE_5_FINAL_ACCEPTANCE.md`
- `verification/PHASE_6_FINAL_ACCEPTANCE.md`
- `verification/PHASE_7_FINAL_ACCEPTANCE.md`
- `verification/PHASE_8_FINAL_ACCEPTANCE.md`
- `verification/PHASE_8_5_FINAL_ACCEPTANCE.md`
- `verification/PHASE_8_5_INTEGRATION_MATRIX.md`

Read the applicable Phase 9 requirements from the master agenda and previously saved MABE-inspired interface requirements.

Inspect the actual professor-provided project requirements if available in the repository.

Do not claim to have inspected unavailable reference screenshots or documents.

The actual source code and authoritative model database remain the implementation authority.

## 3. Primary Phase 9 objectives

Implement two fully functional features:

### Feature A — Comprehensive Member Detail Report

An integrated member-level inspection and reporting interface that presents actual member geometry, properties, loading, displacements, internal forces, extrema, governing scenarios, envelopes, and applicable academic assessment information.

### Feature B — Material Take-Off

An integrated material quantity reporting interface that calculates analytical material quantities from the current structural model database.

Both features must:

- Operate on the actual current project.
- Use stable source identifiers.
- Use authoritative model and result records.
- Preserve engineering units and sign conventions.
- Support applicable selection synchronization.
- Support meaningful report and CSV exports.
- Handle stale or unavailable results correctly.
- Preserve project isolation.
- Prepare reusable data interfaces for Phase 10.

Do not provide mock interfaces, placeholder engineering values, or disconnected demonstration features.

Implement both features directly in the actual application files.

## 4. Strict preservation requirements

Do not unnecessarily change or alter any existing function unless absolutely necessary.

Preserve:

- Structural solver.
- Result recovery.
- Model geometry.
- Structural connectivity.
- Node and member identifiers.
- Materials.
- Section properties.
- Supports.
- Load definitions.
- Load combinations.
- Coordinate conventions.
- Existing numerical results.
- Result envelopes.
- Academic assessment limitations.
- Model editing.
- Project persistence.
- Existing spreadsheets.
- Existing selection synchronization.
- OpenGL default behavior.
- Matplotlib alternative and fallback.
- Accepted renderer performance improvements.
- Accepted Phase 7 interface.
- Existing report and export functionality.
- Phase 8.5 stale-result clearing.
- Phase 8.5 protected-output destination checks.

Do not introduce a competing structural solver.

Do not introduce a competing member force-recovery implementation.

Do not modify analytical calculations merely to simplify reporting.

Preserve the existing dependency configuration.

## 5. Inspect existing reusable infrastructure

Inspect applicable modules, including:

- `bridge_app.py`
- `bridge_core.py`
- `bridge_results.py`
- `bridge_reports.py`
- `bridge_render.py`
- `gl_viewer.py`
- `structural_workspace.py`
- `model_editor.py`
- `forth_bridge_calculation_report.py`

Locate any additional modules introduced during previous phases.

Identify existing implementations for:

- Member identity and geometry.
- Member length.
- Local coordinate systems.
- Material and section assignments.
- Member load records.
- Member end forces.
- Member station recovery.
- Recovered member displacement.
- Result extrema.
- Signed result envelopes.
- Governing scenario provenance.
- Academic assessment.
- Structural spreadsheet data models.
- Report generation.
- CSV export.
- Stable selection synchronization.
- Project and analysis revision tracking.

Reuse existing verified functions wherever practical.

Add new modules only when necessary for maintainability and clear separation of responsibilities.

Do not place all new functionality into a single oversized application method.

# PART A — MEMBER DETAIL REPORT

## 6. Member Detail Report entry points

Provide accessible Member Detail Report commands through appropriate existing application locations.

Inspect and integrate applicable entry points such as:

- Selected member in the Model viewport.
- Selected member in the Results viewport.
- Model Explorer member context menu.
- Properties panel.
- Members spreadsheet.
- Member result spreadsheet.
- Results ribbon.
- Existing member inspection commands.

Use shared actions rather than duplicating independent implementations.

The command must open the report for the correct selected member.

When no valid member is selected, provide an appropriate member-selection workflow or clear explanatory status.

Do not silently open an unrelated default member.

Do not introduce duplicate ribbon controls unnecessarily.

Preserve the existing compact ribbon organization.

## 7. Member Detail Report interface organization

Implement a professional, integrated member inspection window or dialog consistent with the existing application theme.

Use the previously discussed MABE Member Detail Report as a functional reference, not as a requirement to copy proprietary branding or visual assets.

Organize the report into clearly identifiable areas:

- Member identity and navigation.
- Geometry and local axes.
- Material and section properties.
- Scenario selection.
- Applicable loading information.
- Graphical result plots.
- Numerical extrema.
- Governing scenario information.
- Academic assessment.
- Export and report controls.

Use scrollable or resizable content where necessary.

Preserve readable typography, consistent spacing, and appropriate alignment.

Avoid oversized blank areas, overlapping controls, clipped labels, and unnecessary nested panels.

Support normal desktop use and constrained window sizes.

## 8. Member navigation and identification

Provide applicable:

- Current member ID.
- Previous member.
- Next member.
- Direct member selection.
- Member search.
- Current member position within the applicable member list.
- Select member in model.
- Close report.

Navigation must use actual stable member identifiers.

Do not assume member IDs are contiguous integers.

Handle deleted members, filtered member lists, and project changes safely.

Define whether previous and next navigation follows the complete member list or the active filtered selection.

Keep that behavior consistent and document it.

Changing the selected member must update all report sections together.

Do not leave diagrams or properties belonging to the previously selected member.

## 9. Member geometry and connectivity

Display authoritative available information:

- Member ID.
- Start node I.
- End node J.
- Start-node coordinates.
- End-node coordinates.
- Member length.
- Member orientation.
- Assigned group or classification, where available.
- Applicable member type.
- Applicable releases.
- Applicable offsets.
- Local coordinate axes.

Preserve the established global coordinate convention:

- X — Longitudinal.
- Y — Vertical.
- Z — Transverse.

Use the actual existing coordinate transformation.

Do not infer orientation from the current camera angle.

Clearly distinguish global coordinates from local member coordinates.

Display appropriate units.

## 10. Member material properties

Display the assigned material and its available authoritative properties.

Include applicable:

- Material ID.
- Material designation.
- Elastic modulus E.
- Shear modulus G.
- Poisson's ratio.
- Nominal yield strength.
- Nominal ultimate strength.
- Density or unit weight.
- Thermal expansion coefficient.
- Material property source.
- Applicable assumptions and limitations.

Use the actual current material record.

Do not hardcode the reference bridge material into every member report.

Support projects containing multiple materials.

Do not invent missing material properties.

Distinguish nominal, provisional, verified, and unavailable values where the database provides those distinctions.

## 11. Member section properties

Display the actual assigned section and available properties.

Include applicable:

- Section ID.
- Section designation.
- Cross-sectional area A.
- Second moment of area Iy.
- Second moment of area Iz.
- Torsional property J.
- Available section moduli.
- Available section dimensions.
- Applicable section classification.
- Property provenance.
- Documented assumptions.

Preserve the distinction between the legacy effective torsional property used by the solver and any separate catalog or provisional torsional property.

Do not silently substitute one property for another.

Do not invent fabrication dimensions, plate thicknesses, connection dimensions, or section capacities.

If section geometry is schematic, identify it as schematic.

## 12. Member orientation and local-axis illustration

Provide a compact member orientation illustration where practical.

Show:

- Node I.
- Node J.
- Local longitudinal axis.
- Applicable local transverse axes.
- Member station origin.
- Member station direction.

Use the actual local coordinate convention employed by the existing solver and recovery functions.

The illustration must help users interpret local displacement and force plots.

Do not introduce an inconsistent axis convention.

Do not present schematic section graphics as fabrication drawings.

## 13. Result scenario selection

Integrate the Member Detail Report with existing scenario definitions.

Support applicable:

- Basic load cases.
- LRFD combinations.
- ASD combinations.
- Executed thermal scenarios.
- User-defined cases.
- User-defined combinations.
- Result envelopes.

Use actual executed scenario records.

Display the active:

- Scenario type.
- Scenario ID.
- Scenario name.
- Applicable combination factors.
- Analysis revision.
- Result availability.

Do not present an unexecuted scenario as having valid numerical results.

Changing the scenario must update all applicable plots, extrema, and result records.

Do not unnecessarily rerun structural analysis merely because the user selects a different already executed scenario.

## 14. Member loading information

Display the actual loading information applicable to the selected member and scenario.

Include available:

- Member distributed loads.
- Member point loads.
- Load positions.
- Signed load magnitudes.
- Applicable load directions.
- Local or global coordinate basis.
- Load source records.
- Combination factors.
- Temperature changes.
- Applicable equivalent thermal actions.

Where appropriate, identify connected nodal loads separately.

Do not incorrectly classify connected nodal loads as loads distributed directly along the selected member.

Do not duplicate loads in the displayed summary.

Preserve the distinction between external mechanical loads and equivalent thermal actions.

Use actual authoritative scenario records.

## 15. Eight member result plots

Implement the following eight result plots where supported by the authoritative recovery data:

1. Local displacement Dy.
2. Local displacement Dz.
3. Axial force N.
4. Shear force Vy.
5. Shear force Vz.
6. Torsional moment T.
7. Bending moment My.
8. Bending moment Mz.

Use the actual existing member station and recovery functions.

Do not derive result diagrams from graphical viewport geometry.

Do not approximate force distributions using only end-force interpolation when authoritative station recovery already exists.

Do not fabricate unavailable displacement components.

If a required displacement representation is unavailable, inspect the existing recovery infrastructure before deciding whether a supported implementation is possible.

Document any genuine unsupported result component.

## 16. Local displacement plots

For Dy and Dz, identify the exact displacement representation being displayed.

Distinguish, where supported:

- Recovered total local member displacement.
- Local displacement relative to the member chord.
- Nodal translation components.
- Graphically scaled deformation.

Do not confuse visual deformation scale with actual physical displacement values.

Use actual displacement values in appropriate units, preferably mm for report readability.

Preserve the existing recovery convention.

If chord-relative displacement is available, identify it explicitly.

Do not report chord-relative displacement as total global displacement.

Do not introduce unsupported serviceability limits.

## 17. Internal force plot correctness

For N, Vy, Vz, T, My, and Mz, preserve:

- Actual member station positions.
- Actual local-axis convention.
- Signed force and moment values.
- Correct engineering units.
- Actual point-load discontinuities.
- Actual distributed-load behavior.
- Existing extrema recovery.
- Current scenario provenance.

Use kN for force components and kN·m for moment components where consistent with the existing application.

Preserve one-sided station values at discontinuities.

Do not connect discontinuous shear or other force values using misleading smooth interpolation.

Do not introduce artificial smoothing that changes the represented numerical results.

## 18. Plot presentation and engineering readability

Arrange the eight plots in a responsive report layout.

A two-column by four-row arrangement or equivalent responsive layout is acceptable.

Each plot must contain applicable:

- Component name.
- Engineering units.
- Member station axis.
- Node I and node J identification.
- Zero reference line.
- Signed numerical curve.
- Relevant extrema markers.
- Current scenario information.
- Readable axis labels.

Preserve the established positive and negative result color convention where practical.

Use red for positive and blue for negative values by default if consistent with existing settings.

Do not rely exclusively on color to communicate sign.

Use labels, axis position, and signed numerical values.

Handle zero-valued result components without misleading graphical magnification.

Avoid excessive annotation density.

## 19. Member station inspection

Provide practical station-level result inspection.

Where supported, allow the user to inspect a selected station along the member through:

- Plot cursor interaction.
- Station selection.
- Station input.
- Result table selection.

Display applicable:

- Station distance from node I.
- Normalized station position.
- Dy.
- Dz.
- N.
- Vy.
- Vz.
- T.
- My.
- Mz.
- Scenario identity.
- Units.

Use actual available station records or supported authoritative recovery evaluation.

If a value is interpolated for display, identify the interpolation method and do not misrepresent it as an independently recovered exact extremum.

Handle point-load discontinuities explicitly.

## 20. Numerical extrema summary

Provide a numerical extrema table for the eight applicable result components.

Include:

- Component.
- Signed minimum value.
- Minimum-value station.
- Signed maximum value.
- Maximum-value station.
- Applicable absolute maximum.
- Governing station.
- Engineering units.
- Governing scenario, where applicable.

Use the existing extrema infrastructure.

Do not confuse signed minimum with minimum absolute magnitude.

Do not determine critical values solely from a visually sampled plot when more accurate authoritative extrema are available.

Preserve full numerical precision internally.

Apply rounding only to displayed values.

Exports must preserve appropriate underlying numerical precision.

## 21. Member-level envelope selection

Integrate the existing Phase 5 envelope infrastructure.

Support applicable envelope scopes:

- Basic cases.
- LRFD combinations.
- ASD combinations.
- All combinations.
- All executed scenarios.
- Selected scenarios.

Do not create a separate competing envelope engine.

Use the existing authoritative signed minimum and maximum envelope records.

Display the actual scope and included scenarios.

Do not label an envelope as complete if required scenarios were not executed.

Handle unavailable or incomplete envelope scopes explicitly.

## 22. Envelope plot presentation

For supported result components, display:

- Signed minimum envelope.
- Signed maximum envelope.
- Zero reference line.
- Actual station coordinates.
- Governing scenario information.
- Appropriate envelope legend.

Use a readable translucent band between the minimum and maximum curves where practical.

Preserve one-sided discontinuities.

Do not fabricate continuous behavior across discontinuous stations.

Clearly distinguish an envelope from a single physical loading scenario.

Do not imply that all envelope extrema occur simultaneously.

Do not combine independent displacement extrema into a physically misleading deformed member shape.

Where displacement envelope recovery is not supported, clearly identify the limitation rather than fabricating data.

## 23. Governing scenario and station provenance

For each reported governing value, preserve:

- Member ID.
- Result component.
- Signed value.
- Governing scenario ID.
- Governing scenario type.
- Governing station.
- Applicable station side at a discontinuity.
- Analysis revision.
- Envelope scope.
- Units.

Provide meaningful access to governing scenario information through the extrema table or applicable inspection controls.

Where practical, allow the user to switch from an envelope governing value to its corresponding executed scenario.

Do not assume that one combination governs every result component.

Do not invent governing scenarios.

## 24. Member end-force information

Provide applicable member end-force information for node I and node J.

Use the existing end-force conventions.

Clearly identify whether displayed end forces represent:

- Local member end actions.
- Internal section-force values.
- Global transformed forces.
- Other existing documented conventions.

Do not incorrectly equate end actions and internal section forces where their sign conventions differ.

Use existing authoritative records.

Preserve engineering units and signs.

## 25. Academic assessment integration

Integrate the existing Phase 6 academic steel assessment records into the Member Detail Report.

Display applicable:

- Assessment status.
- Available analytical demand.
- Material and section information.
- Governing scenario.
- Governing station.
- Available applicability information.
- Required missing inputs.
- Reference availability.
- Documented limitations.

Where the existing assessment infrastructure provides verified information, display it accurately.

Do not implement a new resistance or design-code engine.

Do not invent:

- Member capacity.
- Resistance factors.
- Effective lengths.
- Slenderness classifications.
- Connection resistance.
- Utilization ratios.
- Design pass/fail results.
- Code compliance.
- Structural safety conclusions.

Numerical resistance and utilization must remain unavailable where required verified inputs or instructor-approved methods are missing.

## 26. Expandable assessment explanation

Provide an expandable assessment information section where practical.

Organize available information into:

- Current demand.
- Assessment applicability.
- Available inputs.
- Missing inputs.
- Method availability.
- Reference limitations.
- Academic interpretation.

If numerical assessment is unavailable, explain the specific reason.

Do not present an empty section that appears to indicate successful design.

Do not display a green pass status merely because the solver completed successfully.

Clearly distinguish analysis completion from design verification.

## 27. Member Detail Report selection synchronization

Integrate member selection with:

- Model Explorer.
- Properties.
- Members spreadsheet.
- Applicable result spreadsheets.
- Matplotlib viewport.
- OpenGL viewport.

Use stable member identifiers.

Verify applicable:

- Opening a report from the selected member.
- Navigating to another member.
- Selecting the report member in the viewport.
- Switching renderers.
- Switching workspaces.
- Closing the report.
- Deleting a selected member.
- Changing projects.

Do not create recursive selection-update loops.

Do not unexpectedly modify the model through report navigation.

## 28. Member Detail Report revision and stale-result handling

Associate every report with the correct:

- Project identity.
- Model revision.
- Analysis revision.
- Selected member.
- Active scenario.

When relevant model or load data changes, invalidate stale numerical report content.

Preserve valid geometry and property information where appropriate.

Do not display old diagrams or numerical extrema as current after:

- Structural editing.
- Load editing.
- Failed analysis.
- Rejected reopen.
- Project switching.
- Relevant combination changes.

Preserve the accepted Phase 8.5 stale-result clearing behavior.

If the selected member no longer exists, close or update the report safely.

## 29. Member report export functionality

Provide functional individual member reporting and export capabilities.

Required applicable outputs:

- Member Detail Report PDF.
- Member station results CSV.
- Member extrema CSV.
- Member envelope CSV where supported.

Provide HTML export if practical using the existing reporting infrastructure.

Do not introduce an unnecessary external dependency solely for HTML export.

Provide print functionality where supported by the existing Qt environment.

Use shared report data rather than independently recalculating values for each export format.

Exports must contain appropriate:

- Project identity.
- Member identity.
- Scenario or envelope scope.
- Model and analysis revision.
- Geometry.
- Material and section information.
- Result components.
- Engineering units.
- Extrema.
- Governing provenance.
- Academic limitations.

## 30. Member Detail Report PDF quality

Generate a readable individual member report.

Use an appropriate page layout.

Include:

- Report title.
- Project identity.
- Member identification.
- Geometry and property summary.
- Applicable loading summary.
- Result plots.
- Extrema tables.
- Governing scenario information.
- Academic assessment information.
- Relevant assumptions and limitations.

Use vector plot output where supported by the existing reporting stack.

Avoid rasterizing numerical plots unnecessarily.

Prevent:

- Clipped diagrams.
- Overlapping tables.
- Unreadable axis labels.
- Truncated member identifiers.
- Missing units.
- Broken page boundaries.

Verify actual generated PDF pages.

Do not claim report quality solely because a PDF file was successfully created.

## 31. Prepare member detail integration into the full calculation report

Provide an applicable Add to Full Report control or equivalent persistent member-report selection mechanism.

The user should be able to identify members intended for inclusion in the future comprehensive calculation report.

Use stable member identifiers.

Associate report selections with the correct project.

Handle deleted members safely.

Prepare a reusable member-detail data interface for Phase 10.

Do not comprehensively redesign the existing full calculation report during Phase 9.

The actual Phase 10 report must later consume the same authoritative member-detail data rather than duplicate the calculations.

If full-report inclusion is not yet implemented, clearly identify the selection as preparation for Phase 10.

Do not imply that selected member details already appear in the existing full report when they do not.

# PART B — MATERIAL TAKE-OFF

## 32. Material Take-Off implementation objective

Implement a functional Material Take-Off interface using the actual current structural model database.

The feature must provide an academic analytical quantity summary.

It must not be presented as a fabrication-ready bill of materials.

Use actual:

- Member connectivity.
- Member lengths.
- Material assignments.
- Section assignments.
- Cross-sectional areas.
- Available material density or unit weight.

Do not use graphical member dimensions as quantity inputs.

Do not infer fabrication quantities from schematic shaded geometry.

## 33. Material Take-Off interface integration

Provide an accessible Material Take-Off command through an appropriate existing application location.

Inspect the current workspace and spreadsheet architecture.

Prefer integration through an existing Results or Spreadsheets command, report panel, or compatible workspace mechanism.

Preserve the five accepted primary workspace tabs unless a separate workspace is genuinely necessary and compatible with the existing interface.

Do not unnecessarily redesign the main application layout.

Use existing spreadsheet and selection infrastructure where practical.

Provide a clear title identifying the current project and quantity scope.

## 34. Authoritative quantity data model

Implement a reusable quantity data interface based on the current model.

For each applicable member, retain:

- Member ID.
- Start node.
- End node.
- Actual analytical length.
- Material ID.
- Material designation.
- Section ID.
- Section designation.
- Available cross-sectional area.
- Available density or unit weight.
- Applicable analytical volume.
- Applicable analytical mass.
- Applicable analytical weight.
- Quantity availability status.
- Source provenance.

Use actual model records.

Do not hardcode the reference bridge member count or material properties.

Support other valid projects and multiple material assignments.

## 35. Analytical quantity calculation conventions

Use the existing authoritative model conventions for member lengths, cross-sectional properties, and material unit weight.

For academic quantity reporting, calculate analytical material volume from available section area and member length.

Use the existing documented material density or unit-weight convention to obtain mass and weight consistently.

Do not treat mass density and unit weight as interchangeable quantities.

Do not multiply by gravitational acceleration twice.

Do not introduce an inconsistent gravitational constant.

Document the units and conversion convention used.

Where only nominal unit weight is available, clearly identify any mass value derived from that nominal property.

Where a required property is missing or invalid, report the quantity as unavailable rather than inventing a value.

Preserve the existing solver self-weight implementation.

## 36. Grouping by material and section

Provide a grouped Material Take-Off summary.

Group members by actual:

- Material.
- Section.

Use stable material and section identifiers.

Do not merge different material or section records merely because their display names are similar.

Provide applicable group totals:

- Number of pieces.
- Total analytical length.
- Total analytical volume.
- Total analytical mass.
- Total analytical weight.

Support multiple materials and multiple sections.

Provide material subtotals and overall grand totals.

## 37. Material Take-Off spreadsheet columns

Provide applicable columns:

- Material ID.
- Material designation.
- Section ID.
- Section designation.
- Pieces.
- Total length in m.
- Section area in m².
- Analytical volume in m³.
- Material density or unit weight.
- Analytical mass in kg or tonnes.
- Analytical weight in kN.
- Quantity status.

Use meaningful engineering units in column headers.

Use appropriate numerical precision.

Keep underlying calculations at full available precision.

Do not calculate totals from rounded displayed values.

Ensure unavailable quantities are visibly distinguishable from numerical zero.

## 38. Detailed member quantity records

Provide access to the individual members contributing to each grouped quantity row.

Allow the user to inspect applicable:

- Member ID.
- Material.
- Section.
- Length.
- Volume.
- Mass.
- Weight.
- Quantity status.

Provide a detailed member-level view, expandable group, or equivalent functional inspection mechanism.

The sum of applicable detailed records must reconcile with the corresponding grouped totals.

Do not count a member multiple times because it appears in several graphical classifications.

## 39. Material Take-Off filtering and sorting

Provide functional:

- Material filtering.
- Section filtering.
- Member search where applicable.
- Numerical sorting.
- Text sorting.
- Clear filters.
- Show all.
- Copy selected rows.
- Copy with headers.
- CSV export.

Reuse the existing spreadsheet infrastructure.

Preserve numeric sorting rather than lexicographic sorting of formatted numerical strings.

Clearly distinguish:

- Complete project totals.
- Filtered visible totals.
- Selected group totals.

Do not silently replace the complete project total with a filtered subtotal.

## 40. Graphical selection integration

Allow the user to identify the structural members associated with a selected Material Take-Off group or detailed member row.

Integrate applicable selection with:

- OpenGL.
- Matplotlib.
- Model Explorer.
- Properties.
- Members spreadsheet.

Use stable member identifiers.

Provide a clear Select Members in Model action where appropriate.

Do not automatically select thousands of members on every incidental table interaction if that causes unnecessary performance problems.

Preserve existing multi-selection behavior.

Do not modify material assignments merely by selecting a quantity group.

## 41. Quantity scope and exclusions

Clearly identify which structural entities are included in the quantity report.

Use the existing model classification and actual analytical records.

Distinguish applicable:

- Structural members.
- Visual-only context geometry.
- Nonstructural decorative geometry.
- Connection details.
- Supports.
- Unmodeled fabrication components.

Do not include visual-only context geometry as structural material quantity.

Do not invent quantities for:

- Bolts.
- Rivets.
- Welds.
- Gusset plates.
- Connection plates.
- Coatings.
- Fabrication allowances.
- Construction waste.
- Unmodeled reinforcement.
- Unmodeled foundations.

Document exclusions.

Do not represent analytical member weight as the actual total historical bridge fabrication weight.

## 42. Self-weight reconciliation

Perform an independent academic consistency check between the Material Take-Off weight summary and the existing C1 self-weight calculation.

Inspect the actual self-weight implementation.

Determine whether both calculations use equivalent:

- Member scope.
- Member lengths.
- Section areas.
- Material unit weights.
- Applicable conversion conventions.

Report the applicable:

- Material Take-Off analytical weight.
- C1 structural self-weight magnitude.
- Absolute difference.
- Relative difference where meaningful.
- Quantity scope.
- Documented explanation of any discrepancy.

Use the actual current model data.

Do not hardcode an expected total.

Do not force the quantities to match by modifying the solver.

Do not silently adjust section areas or material properties.

Where the two calculations have different legitimate scopes, identify and explain the difference.

The reconciliation is an academic internal consistency check, not independent verification of the real bridge's weight or structural adequacy.

## 43. Quantity validation and missing properties

Handle applicable:

- Missing material assignments.
- Missing section assignments.
- Invalid connectivity.
- Invalid member lengths.
- Invalid section areas.
- Missing material density.
- Missing unit weight.
- Nonfinite numerical values.
- Unsupported quantity records.

Use existing model validation infrastructure.

Do not silently treat invalid or unavailable quantities as zero.

Provide:

- Valid quantity record count.
- Excluded record count.
- Unavailable quantity record count.
- Relevant diagnostic messages.

If the total excludes unavailable records, clearly identify it as a partial total.

Do not label incomplete quantities as complete project totals.

## 44. Live quantity updates and model revision tracking

Material Take-Off must reflect the current model revision.

Verify updates after:

- Adding a member.
- Deleting a member.
- Editing node coordinates.
- Changing member connectivity.
- Changing material assignments.
- Changing section assignments.
- Editing applicable material properties.
- Editing applicable section properties.
- Opening another project.
- Reopening a saved project.

Use appropriate model revision tracking.

Do not require structural reanalysis merely to calculate model-based material quantities.

Clearly distinguish material quantity availability from analysis-result availability.

The quantity report may remain valid when structural analysis results are stale, provided it uses the current valid model.

## 45. Material Take-Off export

Provide applicable:

- Grouped quantity CSV.
- Detailed member quantity CSV.
- Material Take-Off PDF.
- Copy selected rows.
- Copy with headers.

Export the correct project and model revision.

Include appropriate:

- Project identity.
- Quantity scope.
- Material and section identifiers.
- Member counts.
- Lengths.
- Areas.
- Volumes.
- Masses.
- Weights.
- Units.
- Availability status.
- Exclusions.
- Academic limitations.

Preserve numerical precision.

Clearly identify whether the export represents all records, filtered records, or selected records.

Do not silently export a different scope from the user's chosen scope.

## 46. Material Take-Off PDF presentation

Generate a readable academic quantity report.

Include:

- Project title.
- Report title.
- Model revision.
- Quantity methodology.
- Grouped material and section summary.
- Material subtotals.
- Grand totals.
- Applicable detailed member records.
- Self-weight reconciliation.
- Missing-property diagnostics.
- Scope exclusions.
- Academic limitations.

Provide appropriate table pagination.

Repeat column headers across pages where necessary.

Avoid clipped columns and unreadable numerical values.

Do not generate hundreds of unnecessary detailed pages by default.

Allow grouped summary and detailed export scopes where practical.

Inspect the actual generated PDF.

## 47. Prepare Material Take-Off integration into Phase 10

Provide a reusable quantity summary interface for the future comprehensive calculation report.

The Phase 10 report should be able to obtain:

- Material totals.
- Section totals.
- Overall member count.
- Total analytical length.
- Total analytical volume.
- Total analytical mass.
- Total analytical weight.
- Self-weight reconciliation.
- Missing-property diagnostics.
- Quantity scope and exclusions.

Do not duplicate quantity calculations in the future report implementation.

Do not comprehensively redesign the full calculation report during Phase 9.

# PART C — SHARED INTEGRATION AND VERIFICATION

## 48. Shared authoritative data and report architecture

Ensure that Member Detail Report and Material Take-Off use appropriate reusable data interfaces.

The same authoritative data should support:

- On-screen presentation.
- CSV export.
- Individual PDF reports.
- Future full calculation report integration.

Avoid maintaining separate numerical calculations for each output format.

Preserve project and revision provenance.

Separate presentation formatting from underlying numerical data where practical.

Do not introduce unnecessary architectural complexity.

## 49. Export destination protection

Preserve the Phase 8.5 protected-output corrections.

Before writing an export, verify applicable destination paths.

Protect:

- Structural model source files.
- Existing protected user-generated PDFs.
- Existing protected user-generated CSVs.
- Project database files.
- Other protected application files.

Check all companion output destinations before starting a multi-file export.

Do not partially publish a multi-file export merely because a later destination is invalid.

Use the existing safe export infrastructure where practical.

Provide appropriate cancellation and fresh-destination selection.

Use temporary output destinations during verification.

## 50. Interface consistency and responsive layout

Preserve the accepted Phase 7 interface design.

New controls must be consistent with:

- Existing theme.
- Compact ribbon dimensions.
- Existing icon style.
- Existing typography.
- Existing spacing.
- Existing panel outlines.
- Existing spreadsheet styling.
- Existing Properties and Model Explorer organization.

Reuse existing SVG assets where suitable.

Add new SVG assets only when necessary.

Ensure that any newly added assets are included in the cumulative distribution archive.

Support normal and constrained desktop layouts.

Avoid introducing unnecessary duplicate menu commands.

## 51. Keyboard interaction and accessibility

Preserve existing keyboard-focus behavior.

Ensure that applicable:

- Tab navigation.
- Shift+Tab navigation.
- Escape.
- Enter.
- Arrow keys.
- Text input.
- Spreadsheet navigation.
- Copy commands.
- Dialog controls.

Operate correctly.

Do not allow global viewport shortcuts to intercept text entry or report controls.

Provide meaningful tooltips and accessible control names.

Do not introduce accidental model editing through report keyboard interactions.

## 52. Performance and responsiveness

The reference model contains 2,008 members.

Member Detail Report must not unnecessarily recover or render all member diagrams when only one member is requested.

Use existing scenario and member result caches where valid.

Reuse existing envelope infrastructure.

Material Take-Off should aggregate current model data efficiently.

Avoid:

- Repeated structural analysis.
- Repeated full-model result recovery.
- Repeated full envelope reconstruction.
- Unnecessary renderer scene rebuilding.
- Excessive graphical object creation.
- Repeated calculation of unchanged quantities.

Use appropriate background processing for genuinely expensive existing operations where practical.

Preserve cancellation and stale-result protection.

Do not publish a background result if its project or revision has become obsolete.

Measure representative report-opening, member-navigation, envelope-display, quantity-generation, and export durations.

Report actual measurements rather than fabricated performance targets.

## 53. Project isolation and lifecycle

Verify both new features during:

- Initial application launch.
- Opening the reference bridge.
- Opening a disposable project.
- Project A to Project B to Project A switching.
- Saving and reopening a project.
- Editing the model.
- Editing loads.
- Successful analysis.
- Failed analysis.
- Application shutdown.

Prevent cross-project leakage of:

- Member identity.
- Material assignments.
- Section assignments.
- Member diagrams.
- Envelope records.
- Quantity totals.
- Report selections.
- Export provenance.

Invalidate or dispose of obsolete report state safely.

## 54. Preserve renderer integration

Preserve OpenGL as the default for Model and Loads on supported systems.

Preserve Matplotlib as an alternative and fallback.

Verify that the new member and quantity selection workflows operate correctly in both renderers.

Do not reopen Phase 8 for unrelated renderer improvements.

Do not introduce a new OpenGL implementation for report plots when the existing plotting infrastructure is appropriate.

Preserve the previously verified high-DPI node and member picking behavior.

Preserve the accepted renderer performance improvements.

## 55. Independent academic verification of member reports

Use existing benchmark models and suitable disposable verification fixtures.

Verify representative member-report values against independently established academic benchmark expectations and authoritative existing result records.

Include applicable:

- Member identity.
- Member length.
- Local axes.
- Material properties.
- Section properties.
- End-force conventions.
- Member station values.
- Signed extrema.
- Displacement representation.
- Point-load discontinuities.
- Governing scenario.
- Envelope minimum and maximum.

Use representative cases involving nonzero applicable force components.

Do not rely exclusively on screenshots to establish numerical correctness.

Do not alter benchmark expected values to obtain passing results.

Do not claim that agreement with academic benchmark models establishes real-world structural safety.

## 56. Independent academic verification of material quantities

Use small disposable verification models with independently established expected quantities.

Include applicable:

- One member.
- Multiple members with the same material and section.
- Multiple sections.
- Multiple materials.
- Different member lengths.
- Changed material assignments.
- Changed section assignments.
- Missing or invalid quantity inputs.
- Filtered and complete totals.

Verify group aggregation, member counts, analytical quantities, unit conversions, and unavailable-value handling.

Then exercise the full reference bridge model.

Confirm that all applicable reference structural members are accounted for.

Report actual group counts and actual computed totals.

Do not assume that the reference model contains exactly 14 nonempty material-section groups merely because 14 section definitions exist.

## 57. Automated regression testing

Preserve the accepted 230-test baseline.

Add focused tests for the new functionality.

Cover applicable:

- Member identity and navigation.
- Member geometry and properties.
- Local displacement representation.
- Six internal force components.
- Exact station provenance.
- One-sided point-load discontinuities.
- Signed extrema.
- Envelope scope.
- Governing scenario.
- Unavailable assessment values.
- Stale member-report rejection.
- Project isolation.
- Member report export.
- Material quantity aggregation.
- Multiple materials.
- Multiple sections.
- Unit conversion consistency.
- Missing-property handling.
- Self-weight reconciliation.
- Quantity revision updates.
- Selection synchronization.
- Protected export destinations.

Do not add redundant tests merely to increase the test count.

Do not weaken existing tests.

Run focused tests during implementation.

Run the complete automated test suite after final source changes.

Report:

- Total tests.
- Passed tests.
- Failures.
- Errors.
- Skips.
- Execution duration.
- Newly added tests.

## 58. Native Windows verification

Use the actual application entry point:

`C:\Projects\Forth_Bridge_Project\bridge_app.py`

Use the existing supported Windows environment.

Exercise representative native workflows:

1. Launch the application.
2. Open the reference bridge.
3. Select a member in OpenGL.
4. Open Member Detail Report.
5. Verify correct member identity.
6. Navigate to previous and next members.
7. Switch basic load cases.
8. Switch an executed LRFD combination.
9. Switch an executed ASD combination.
10. Inspect applicable thermal results.
11. Inspect all eight supported plots.
12. Inspect numerical extrema.
13. Inspect governing scenarios.
14. Inspect an applicable envelope.
15. Inspect academic assessment limitations.
16. Export an individual member PDF.
17. Export representative member result CSVs.
18. Open Material Take-Off.
19. Inspect material and section groups.
20. Inspect individual contributing members.
21. Sort and filter quantities.
22. Select a quantity group in the model.
23. Verify quantity totals.
24. Verify self-weight reconciliation.
25. Export grouped and detailed quantity CSVs.
26. Export Material Take-Off PDF.
27. Switch to Matplotlib.
28. Verify member selection synchronization.
29. Edit a disposable project.
30. Verify stale member-result handling.
31. Verify current material quantity updates.
32. Save and reopen the disposable project.
33. Verify project isolation.
34. Close the new interfaces.
35. Shut down the application.

Reuse valid existing Phase 7 and Phase 8 native verification where unaffected.

Do not repeat the entire historical native verification matrix.

## 59. High-DPI and constrained-layout verification

Verify the newly implemented report and quantity interfaces at:

- 100% display scaling.
- 125% display scaling.
- 150% display scaling.
- 200% display scaling.

Record actual measured device-pixel ratios.

Prioritize:

- Readable plots.
- Readable tables.
- Accessible navigation controls.
- Accessible export controls.
- Scroll behavior.
- Dialog resizing.
- No overlapping controls.
- No clipped essential content.
- Correct selection integration.

Reuse previously verified renderer picking evidence unless the relevant selection implementation changes.

Do not repeat every expensive analysis and export operation at every display scale.

## 60. Actual PDF and CSV verification

Generate representative member and material quantity reports using temporary destinations.

Inspect actual PDF pages.

Verify:

- Correct project.
- Correct member where applicable.
- Correct scenario.
- Correct model revision.
- Correct analysis revision where applicable.
- Correct numerical values.
- Correct units.
- Correct plot labels.
- Correct table contents.
- Correct governing scenario information.
- Appropriate academic limitations.
- Readable pagination.
- No significant clipping or overlap.

Inspect representative CSV records.

Compare exported numerical values against the authoritative data interfaces.

Do not treat successful file creation as sufficient export verification.

## 61. Numerical preservation

The previously accepted analytical evidence includes:

- 23,305,785 exact numerical comparisons.
- 35 scenarios.

Verify whether the following remain unchanged:

- Structural solver.
- Result recovery.
- Reference model inputs.
- Load definitions.
- Combination definitions.
- Benchmark implementation.
- Analytical configuration.
- Dependency pins.

If unchanged, reuse the previously valid numerical evidence.

Perform targeted verification of the newly implemented report and quantity data interfaces.

Do not repeat millions of numerical comparisons unnecessarily.

If an analytical change is unavoidable because of a confirmed defect:

- Document the defect.
- Explain why the change is necessary.
- Identify the affected calculations.
- Perform appropriate affected numerical regression.
- Preserve independent benchmark expectations.
- Report actual numerical consequences.

Do not modify analytical calculations for presentation convenience.

## 62. Screenshot and report evidence

Preserve existing valid verification evidence.

Store new Phase 9 evidence in:

`verification/phase9_member_detail_captures/`

`verification/phase9_material_takeoff_captures/`

Capture representative actual screenshots showing:

- Member Detail Report overview.
- Member geometry and properties.
- Eight applicable result plots.
- Signed extrema table.
- Envelope visualization.
- Governing scenario information.
- Academic assessment limitations.
- Member navigation.
- Material Take-Off grouped summary.
- Detailed member quantities.
- Filtered and complete totals.
- Self-weight reconciliation.
- Graphical member selection.
- Representative 200% display layout.

Store representative verified report samples in an appropriate Phase 9 verification output directory.

Visually inspect actual screenshots and generated report pages.

Avoid excessive duplicate evidence.

Do not claim visual acceptance solely because screenshots exist.

## 63. Protect existing user-generated files

Preserve:

- The modified user-generated calculation PDF.
- The distinct protected backup calculation PDF.
- All three protected user-generated CSV files.
- Existing trial logs.
- All earlier recovery archives.
- Phase 8 verified archive.
- Phase 8.5 verified archive.

Verify preservation using existing hashes or appropriate updated records.

Do not:

- Overwrite protected files.
- Delete protected files.
- Revert protected files.
- Stage protected user-generated outputs.
- Include protected user-generated outputs in the distribution archive.
- Perform destructive Git reset or cleanup.
- Restore an older archive over the current working repository.

Use disposable projects and temporary output destinations.

## 64. Maintain recoverable implementation checkpoints

The Codex session may be interrupted by usage limits.

Maintain recoverable progress throughout Phase 9.

Use coherent checkpoints:

### Phase 9A — Architecture and authoritative data interfaces

- Existing infrastructure inspection.
- Member report data interface.
- Quantity data interface.
- Revision and provenance integration.

### Phase 9B — Member Detail Report

- Member navigation.
- Geometry and properties.
- Scenario selection.
- Eight applicable plots.
- Numerical extrema.
- Envelopes.
- Governing provenance.
- Academic assessment.

### Phase 9C — Material Take-Off

- Individual quantity records.
- Grouped totals.
- Material subtotals.
- Filtering and sorting.
- Self-weight reconciliation.
- Selection integration.

### Phase 9D — Reports and exports

- Member PDF.
- Member CSVs.
- Quantity PDF.
- Quantity CSVs.
- Protected destinations.
- Phase 10 integration interfaces.

### Phase 9E — Final acceptance

- Focused tests.
- Complete regression.
- Native Windows verification.
- High-DPI verification.
- PDF inspection.
- Numerical preservation.
- Documentation.
- Cumulative packaging.

At each meaningful checkpoint, record:

- Last completed requirement.
- Actual source files changed.
- Tests completed.
- Verification evidence generated.
- Remaining requirements.
- Known errors or blockers.
- Next specific implementation action.
- Latest local Git checkpoint.

Create appropriate local commits at coherent implementation boundaries.

Do not wait until the entire phase is complete before recording recoverable progress.

If interrupted, resume from the actual repository state.

Do not restart completed implementation.

## 65. Update project documentation

Save this complete instruction in:

`documentation/phase_instructions/PHASE_9_MEMBER_DETAIL_AND_MATERIAL_TAKEOFF.md`

Create or update:

- `documentation/MEMBER_DETAIL_REPORT.md`
- `documentation/MATERIAL_TAKEOFF.md`
- `verification/PHASE_9_FINAL_ACCEPTANCE.md`
- `verification/PHASE_9_TESTS.txt`
- `verification/PHASE_9_NATIVE.txt`
- `documentation/UI_FUNCTION_MIGRATION_MAP.md`
- `documentation/SCREENSHOT_DEFECT_REGISTER.md`
- `DEVELOPMENT_PROGRESS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `VERIFICATION.md`
- `CHANGELOG.md`

Document:

- Actual member-report implementation.
- Actual result data sources.
- Local displacement convention.
- Internal force conventions.
- Envelope scope and provenance.
- Material quantity methodology.
- Units and conversion conventions.
- Quantity exclusions.
- Self-weight reconciliation.
- Export functionality.
- Performance measurements.
- Academic limitations.
- Verification evidence.
- Phase 10 integration interfaces.

Do not create unnecessary duplicate documentation.

## 66. Bounded Phase 9 acceptance requirements

Phase 9 may receive bounded software acceptance when:

### Member Detail Report

- Correct selected-member identity.
- Functional member navigation.
- Authoritative geometry and properties.
- Correct scenario selection.
- Eight applicable result plots or explicitly documented unsupported components.
- Correct local displacement representation.
- Correct six-component internal force results.
- Signed extrema.
- Correct station provenance.
- Applicable envelope visualization.
- Governing scenario information.
- Academic assessment limitations.
- Selection synchronization.
- Stale-result protection.
- Individual member PDF export.
- Applicable member CSV exports.
- Reusable Phase 10 report integration interface.

### Material Take-Off

- Authoritative individual member quantity records.
- Correct grouping by material and section.
- Correct member counts.
- Correct analytical lengths.
- Correct available volume, mass, and weight quantities.
- Correct unit conventions.
- Correct subtotals and grand totals.
- Functional filtering and sorting.
- Detailed member inspection.
- Graphical selection integration.
- Missing-property diagnostics.
- Self-weight reconciliation.
- Current model revision tracking.
- Grouped and detailed CSV exports.
- Material Take-Off PDF export.
- Reusable Phase 10 quantity integration interface.

### Shared requirements

- Existing application functionality preserved.
- OpenGL and Matplotlib remain functional.
- Existing 230-test baseline preserved.
- New regression tests pass.
- Applicable native Windows checks pass.
- New interfaces remain usable at supported display scaling.
- Actual report outputs inspected.
- Numerical evidence preserved or appropriately reverified.
- Protected user-generated files preserved.
- No unresolved critical or high-priority functional defect remains.

Do not declare complete functionality when required numerical data is unavailable.

Document genuine limitations explicitly.

Do not indefinitely delay bounded acceptance for minor cosmetic improvements or optional features outside the authorized scope.

## 67. Phase 10 readiness assessment

After completing Phase 9, identify the actual reusable infrastructure available for Phase 10.

Include:

- Member Detail Report data interface.
- Selected-member report inclusion mechanism.
- Member result plots.
- Member extrema tables.
- Envelope provenance.
- Academic assessment records.
- Material Take-Off grouped summary.
- Detailed quantity records.
- Self-weight reconciliation.
- Existing calculation report infrastructure.
- Existing PDF generation.
- Existing vector plotting capabilities.
- Current model geometry and coordinate data.

Identify any actual blocker affecting the comprehensive calculation report or vector engineering drawing deliverables.

Do not implement Phase 10 prematurely.

## 68. Scope boundaries and deadline

The final delivery target remains December 2, 2026, Philippine time.

Prioritize:

1. Correct authoritative member result reporting.
2. Correct member extrema and governing provenance.
3. Correct material quantity aggregation.
4. Correct unit conventions.
5. Stale-result protection.
6. Functional report exports.
7. Phase 10 integration readiness.
8. Automated and native verification.
9. Cumulative packaging.

Avoid:

- Unnecessary structural solver changes.
- Unnecessary renderer redesign.
- Reopening accepted Phase 7 interface corrections.
- New unsupported design-code engines.
- Fabricated structural resistance calculations.
- Fabrication-ready quantity claims.
- Speculative performance optimization.
- Unnecessary dependency changes.
- Excessive documentation duplication.
- Repeating unaffected historical verification.
- Unrelated advanced engineering features.

The following remain assigned to later phases:

- Phase 10: Comprehensive calculation report and vector engineering drawings.
- Phase 11: A1 presentation poster, user manual, and installation documentation.
- Phase 12: Final integration, delivery verification, and submission packaging.

Do not start Phase 10 without explicit authorization.

## 69. Final local checkpoint and cumulative package

After successful Phase 9 acceptance, create the final local commit on:

`phase-9-member-detail-and-material-takeoff`

Produce the cumulative verified archive:

`C:\Projects\Forth_Bridge_Phase9_Verified.zip`

Include all cumulative accepted implementation files from Phase 0 through Phase 9.

Include:

- Required application source files.
- Structural solver.
- Renderer implementation.
- Member Detail Report implementation.
- Material Take-Off implementation.
- Required model data.
- Nested model-data directories.
- Required SVG assets.
- Dependency specifications.
- Launch scripts.
- Automated tests.
- Project documentation.
- Existing acceptance records.
- Phase 9 acceptance record.
- Applicable verification logs.
- Applicable screenshots.
- Representative verified report samples.
- Existing report and export functionality.

Exclude:

- Virtual environments.
- Temporary files.
- Caches.
- Disposable verification projects.
- Protected user-generated outputs.
- Unnecessary trial logs.
- Previous ZIP archives.

Preserve all earlier verified and partial recovery archives.

Verify:

- ZIP integrity.
- Complete file inventory.
- Required application source files.
- Required model-data directories.
- Required SVG assets.
- Payload hashes.
- Archive SHA-256.

If acceptance remains incomplete, produce an appropriately labeled partial archive.

Do not label incomplete functionality as verified.

Do not push or merge.

## 70. Required completion report

Return a concise but complete report containing:

1. Final Phase 9 acceptance status.
2. Starting and final Git checkpoints.
3. Actual source files changed.
4. Member Detail Report entry points.
5. Member navigation functionality.
6. Geometry and property reporting.
7. Scenario selection.
8. Local displacement representation.
9. Eight applicable result plot statuses.
10. Internal force result verification.
11. Numerical extrema verification.
12. Member station provenance.
13. Envelope scope and visualization.
14. Governing scenario verification.
15. Academic assessment integration.
16. Member selection synchronization.
17. Stale-result handling.
18. Member PDF export verification.
19. Member CSV export verification.
20. Full-report inclusion preparation.
21. Material Take-Off interface.
22. Actual reference member count included.
23. Actual material and section group counts.
24. Actual total analytical member length.
25. Actual total available analytical volume.
26. Actual total available analytical mass.
27. Actual total available analytical weight.
28. Material quantity methodology and units.
29. Self-weight reconciliation.
30. Quantity exclusions and missing properties.
31. Grouped and detailed quantity export verification.
32. Material Take-Off PDF verification.
33. Quantity update behavior.
34. Project isolation.
35. Renderer integration.
36. Performance measurements.
37. New automated regression tests.
38. Complete automated test results.
39. Native Windows verification results.
40. High-DPI verification results.
41. Screenshot and report evidence paths.
42. Numerical preservation status.
43. Protected-file preservation.
44. Remaining limitations.
45. Remaining human-operated verification requirements.
46. Phase 10 integration interfaces.
47. Phase 10 readiness.
48. Final local branch and commit.
49. Final cumulative archive path.
50. ZIP inventory and payload hash verification.
51. Archive SHA-256.

Clearly distinguish:

- Implemented.
- Automatically verified.
- Controlled native Windows verified.
- Previously verified and still applicable.
- Human-operated verified.
- Deferred.
- Unsupported.
- Blocked.

Do not fabricate numerical quantities, engineering results, performance measurements, or verification evidence.

## 71. Final implementation instruction

Proceed with the authorized Phase 9 implementation.

Implement the comprehensive Member Detail Report.

Implement the Material Take-Off.

Use the existing authoritative model database, result recovery, and envelope infrastructure.

Implement all authorized functionality directly in the actual application files.

Do not provide only recommendations, pseudocode, example implementations, or a development plan.

Do not unnecessarily change or alter any existing function unless absolutely necessary.

Preserve all previously verified working functionality.

Preserve the documented academic limitations.

Prepare reusable report data interfaces for Phase 10.

Complete applicable automated testing, native Windows verification, PDF inspection, documentation, local checkpoints, and cumulative packaging.

Maintain recoverable progress throughout the implementation.

Maintain the December 2 delivery target.

Do not push, merge, or begin Phase 10 without explicit authorization.

Preserve what works.

Fix what is incorrect.

Add what is missing.

Improve what is necessary.

Verify everything affected.

Proceed with Phase 9 now.
The authorized [Revised Targeted Closeout](PHASE_9_REVISED_CLOSEOUT.md) supplements this brief with Sections 72–100.

[Final Targeted Defect Correction](PHASE_9_FINAL_CORRECTION.md) supplements the brief with Sections 101–112.
