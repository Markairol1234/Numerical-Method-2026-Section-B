# FORTH BRIDGE STRUCTURAL SOFTWARE
# PHASE 8 — OPENGL RENDERER, FUNCTIONAL PARITY, INTERACTION, AND STRUCTURAL VISUALIZATION

## 1. Implementation authorization and current baseline

Phase 7 has passed bounded software acceptance, including Supplementary Sections 29 and 30.

Phase 8 is now explicitly authorized.

Continue directly in the actual repository:

`C:\Projects\Forth_Bridge_Project`

Starting branch:

`phase-7-interface-and-spreadsheets`

Latest accepted checkpoint:

`81c64b29d32cd74f9c5f1051d5e0c8a617944f9e`

Latest verified cumulative archive:

`C:\Projects\Forth_Bridge_Phase7_Section30_Verified.zip`

Archive SHA-256:

`2fbd3fb83743d23a2eb29a0044b8e003628898f4f7e73eb334696623c5fdaa56`

Accepted baseline:

- 224 passing automated tests.
- Zero failures, errors, or skips.
- 615 packaged files.
- 614 verified payload hashes.
- 46 SVG assets.
- 23,305,785 exact numerical comparisons across 35 scenarios.
- 861 structural nodes.
- 2,008 structural members.
- 16 supports.
- 14 section definitions.
- Nine original basic load cases.
- Five functional workspaces.
- Seven regular ribbon categories and the File dropdown.
- Verified compact ribbon and workspace layout.
- Controlled native Windows verification at 100%, 125%, 150%, and 200% display scaling.

Inspect the actual repository state before implementation.

Create the local development branch:

`phase-8-opengl-renderer`

Create it from the latest accepted Phase 7 implementation after confirming the actual repository state.

Preserve all existing valid working-tree changes and protected user-generated outputs.

Do not restart previously completed phases.

Do not push or merge without explicit authorization.

## 2. Governing project requirements

Read and reconcile the applicable requirements in:

- `AGENTS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `PROJECT_REQUIREMENTS.md`
- `RENDERER_REQUIREMENTS.md`
- `DEVELOPMENT_PROGRESS.md`
- `VERIFICATION.md`
- `CHANGELOG.md`
- `documentation/phase_instructions/MASTER_CORRECTIVE_REQUIREMENTS.md`
- `documentation/phase_instructions/PHASE_7_SECTION_27.md`
- `documentation/phase_instructions/PHASE_7_SECTION_29.md`
- `documentation/phase_instructions/PHASE_7_SECTION_30.md`
- `documentation/UI_FUNCTION_MIGRATION_MAP.md`
- `documentation/SCREENSHOT_DEFECT_REGISTER.md`
- `verification/PHASE_7_FINAL_ACCEPTANCE.md`

Read any additional applicable saved instructions and renderer requirements.

Preserve the complete 42-section master corrective reference.

Specifically reconcile its requirements concerning:

- Viewport layout.
- Model extents.
- Coordinate conventions.
- Renderer parity.
- OpenGL display features.
- Member appearance.
- Navigation.
- Picking.
- Default renderer selection.
- Load visualization.
- Model View Settings.
- Results View Settings.
- Internal force diagrams.
- Reactions and deformation.
- Performance.
- Native Windows verification.

Use the actual source files as the implementation authority.

Do not assume that a feature is implemented merely because it appears in documentation or a settings dialog.

## 3. Primary Phase 8 objective

Improve the existing OpenGL renderer so that it supports the applicable functionality of Matplotlib while providing improved rendering quality, responsiveness, visual clarity, and interaction.

The user requires OpenGL to function as a genuine structural modeling and results visualization environment.

OpenGL must not remain a wireframe-only alternative.

When switching from Matplotlib to OpenGL, the user should retain access to the same applicable:

- Structural model.
- Display settings.
- Model elements.
- Load scenarios.
- Result scenarios.
- Selection capabilities.
- Navigation controls.
- Engineering visualization.
- Legends and annotations.
- Project-specific preferences.

The renderer may use a different internal implementation, but the user-facing behavior must remain consistent.

OpenGL should become the default renderer for the Loads and Model workspaces only after its required functionality has been implemented and verified.

Matplotlib must remain available as a fully functional alternative and fallback.

## 4. Preserve previously verified engineering functionality

Phase 8 primarily concerns visualization and interaction.

Preserve the existing:

- Structural model database.
- Node coordinates and identifiers.
- Member connectivity and identifiers.
- Materials and section definitions.
- Supports and boundary conditions.
- Structural solver.
- Coordinate transformations.
- Stiffness formulation.
- Load definitions.
- Load combinations.
- Internal force recovery.
- Displacement calculations.
- Result envelopes.
- Validation and benchmark calculations.
- Academic assessment limitations.
- Project persistence.
- CSV exports.
- Calculation report generation.
- Spreadsheet operations.
- Stable source-row identities.
- Numeric sorting.
- Invalid-operation rollback.
- Stale-result protection.

Do not change engineering values to improve visual appearance.

Do not alter the actual structural geometry to make the bridge easier to render.

Do not silently substitute approximate analytical results for actual computed results.

Preserve the distinction between academic verification and professional structural design certification.

Do not introduce unsupported claims concerning NSCP compliance, physical safety, resistance, utilization, or structural adequacy.

## 5. Inspect the actual renderer architecture

Inspect the actual implementation of all relevant files, including where applicable:

- `bridge_app.py`
- `bridge_render.py`
- `gl_viewer.py`
- `structural_workspace.py`
- `model_editor.py`
- `bridge_core.py`
- `bridge_results.py`
- `bridge_reports.py`
- `requirements.txt`

Locate any additional renderer modules, settings classes, camera controllers, interaction handlers, graphical adapters, and test files.

Identify:

- How Matplotlib creates and updates structural geometry.
- How OpenGL creates and updates structural geometry.
- How each renderer obtains model data.
- How display settings are stored and applied.
- How load and result scenarios are selected.
- How selection is synchronized.
- How camera state is stored.
- How viewport resizing is handled.
- How each renderer implements navigation.
- How renderer initialization and fallback operate.
- Which rendering features are currently missing or incomplete.
- Which functionality is duplicated unnecessarily.
- Which components can be shared safely.

Do not create a new competing renderer architecture unless the existing implementation cannot reasonably support the required functionality.

Use the smallest appropriate changes.

## 6. Establish a Matplotlib–OpenGL functional parity matrix

Before implementation, create or update:

`documentation/RENDERER_PARITY_MATRIX.md`

Compare actual Matplotlib and OpenGL behavior for each applicable feature.

Include at minimum:

| Feature | Matplotlib baseline | OpenGL baseline | Required OpenGL behavior | Implementation status | Verification evidence |
|---|---|---|---|---|---|
| Structural geometry | Inspect | Inspect | Equivalent model | Pending | Pending |
| Wireframe | Inspect | Inspect | Functional | Pending | Pending |
| Shaded members | Inspect | Inspect | Functional | Pending | Pending |
| Member colors | Inspect | Inspect | Functional | Pending | Pending |
| Transparency | Inspect | Inspect | Functional | Pending | Pending |
| Nodes | Inspect | Inspect | Functional | Pending | Pending |
| Supports | Inspect | Inspect | Functional | Pending | Pending |
| Releases | Inspect | Inspect | Applicable symbols | Pending | Pending |
| Grid | Inspect | Inspect | Functional | Pending | Pending |
| Global axes | Inspect | Inspect | Functional | Pending | Pending |
| Axis labels | Inspect | Inspect | Readable | Pending | Pending |
| Member labels | Inspect | Inspect | Functional | Pending | Pending |
| Node labels | Inspect | Inspect | Functional | Pending | Pending |
| Rotation | Inspect | Inspect | Consistent | Pending | Pending |
| Pan | Inspect | Inspect | Consistent | Pending | Pending |
| Zoom | Inspect | Inspect | Consistent | Pending | Pending |
| Zoom Extents | Inspect | Inspect | Functional | Pending | Pending |
| Zoom Box | Inspect | Inspect | Applicable support | Pending | Pending |
| Standard views | Inspect | Inspect | Functional | Pending | Pending |
| Projection | Inspect | Inspect | Functional | Pending | Pending |
| Camera preservation | Inspect | Inspect | Functional | Pending | Pending |
| Node picking | Inspect | Inspect | Functional | Pending | Pending |
| Member picking | Inspect | Inspect | Functional | Pending | Pending |
| Selection highlighting | Inspect | Inspect | Functional | Pending | Pending |
| Load visualization | Inspect | Inspect | Functional | Pending | Pending |
| Force diagrams | Inspect | Inspect | Functional | Pending | Pending |
| Reactions | Inspect | Inspect | Functional | Pending | Pending |
| Deformation | Inspect | Inspect | Functional | Pending | Pending |
| Legends | Inspect | Inspect | Functional | Pending | Pending |
| Fixed overlays | Inspect | Inspect | Functional | Pending | Pending |
| Settings preview | Inspect | Inspect | Functional | Pending | Pending |
| Image export | Inspect | Inspect | Functional | Pending | Pending |
| High-DPI behavior | Inspect | Inspect | Functional | Pending | Pending |

Expand this matrix to include every relevant existing renderer feature discovered during the source audit.

Do not mark a feature as verified solely because a method or control exists.

Exercise actual behavior.

Where a Matplotlib feature is itself defective, correct the confirmed defect rather than reproducing it in OpenGL.

## 7. Shared renderer settings and model data

Establish a consistent renderer-independent source of truth for applicable display settings.

Both renderers must consume the same authoritative:

- Structural model data.
- Entity identifiers.
- Coordinate conventions.
- Active load scenario.
- Active result scenario.
- Selection state.
- Visibility settings.
- Color assignments.
- Display preferences.
- Applicable camera settings.

Reuse existing shared settings structures where possible.

Avoid maintaining independent, conflicting copies of model data or engineering results.

Changes to applicable Model View Settings must affect the currently active renderer.

Switching renderers must not silently reset applicable display preferences.

Preserve project-specific settings and application defaults.

Do not introduce new incompatible persistence formats unnecessarily.

## 8. Remove PyVista from renderer selection

The user explicitly requests removal of the PyVista option from Model View Settings.

The available renderer choices must be:

- OpenGL.
- Matplotlib.

Remove PyVista from the user-facing renderer selection.

Inspect existing PyVista references, optional dependencies, legacy preferences, and initialization paths.

Handle previously saved PyVista preferences safely.

A legacy PyVista preference must resolve to an available supported renderer rather than causing application startup failure.

Do not remove unrelated modules or historical compatibility code merely because the user-facing option is removed.

Do not unnecessarily alter dependency pins.

Preserve Matplotlib.

Do not make PyVista a hidden requirement for OpenGL operation.

## 9. Coordinate conventions and geometric fidelity

Preserve the established model coordinate conventions.

The structural database uses the existing CSV coordinate fields.

The main structural display follows the established convention:

- Global X: longitudinal.
- Global Y: vertical.
- Global Z: transverse.

Preserve the existing validated coordinate transformation between stored coordinates and displayed coordinates.

Verify that both renderers display the same structural orientation.

Ensure that:

- Nodes occupy the correct positions.
- Members connect the correct nodes.
- Support symbols appear at the correct locations.
- Load arrows follow the correct global or local directions.
- Result diagrams follow the correct member local axes.
- Standard views follow the declared global coordinate system.

Preserve true geometric proportions.

The reference bridge is approximately 1,457.2 m long, 107 m high, and 50 m wide.

Do not distort the model into a cube-like bounding volume merely to fill the viewport.

Do not modify structural coordinates to improve apparent rendering.

Use camera framing, projection, and viewport calculations instead.

## 10. OpenGL wireframe and shaded rendering

Implement functional OpenGL member display modes equivalent to the applicable Matplotlib settings.

Required display modes:

### Wireframe

- Draw members using their actual centerline connectivity.
- Preserve member identity.
- Support assigned colors.
- Support visibility settings.
- Support selection highlighting.
- Maintain responsive interaction.

### Rendered or shaded mode

- Display members using appropriate three-dimensional graphical geometry.
- Use actual section dimensions and shape information where available and supported.
- Preserve member orientation and local-axis alignment.
- Apply material-like lighting.
- Support transparency.
- Support assigned colors.
- Support selection highlighting.

Use appropriate graphical representations for supported section types.

Where a section cannot be represented accurately from the available data, use a clearly identified schematic representation.

Do not invent missing section dimensions.

Do not represent schematic graphical geometry as verified fabrication geometry.

Keep graphical section representation separate from analytical section properties.

## 11. Default steel-tone material appearance

Rendered structural members should have a professional steel-tone finish by default.

Use an appropriate neutral metallic appearance with:

- Readable surface shading.
- Moderate highlights.
- Clear member edges.
- Visible differences between intersecting members.
- Sufficient contrast against the background.
- Consistent lighting across the structure.

The objective is material-like shading, not mandatory texture mapping.

Avoid:

- Excessively dark geometry.
- Completely black structural silhouettes.
- Excessively reflective surfaces.
- Distracting decorative effects.
- Artificial geometry changes.

The default steel appearance must not override an explicitly selected member-color mode.

Preserve user-configurable background and display preferences.

## 12. Member color coding and transparency

Implement applicable member color modes consistently across both renderers.

Support existing verified modes such as:

- Uniform structural color.
- Assigned member color.
- Material-based color.
- Section-based color.
- Member-type or group-based color.
- Selection highlighting.
- Applicable result-based color coding.

Use actual model attributes.

Maintain a readable legend when a categorical or numerical color mode is active.

Ensure that transparency settings affect rendered geometry correctly.

Where transparent geometry introduces depth-order limitations, document and address the practical rendering behavior.

Do not use transparency settings to conceal important structural elements unintentionally.

Do not fabricate numerical utilization ratios or capacity-based colors.

If academic steel assessment values are unavailable, retain the existing unavailable or unverified status.

## 13. Nodes, supports, releases, and contextual geometry

OpenGL must support the applicable structural graphical elements available in Matplotlib.

Implement or complete:

- Node markers.
- Node visibility.
- Node numbering.
- Member numbering.
- Support symbols.
- Support visibility.
- Applicable release symbols.
- Applicable rigid-offset visualization.
- Existing visual-context geometry.
- Existing member-end pullback settings.
- Selected entity highlighting.

Use actual structural database information.

Do not display a release, rigid offset, or support restraint that does not exist in the model.

Preserve the distinction between structural analytical elements and decorative or contextual geometry.

Provide readable graphical symbols at normal zoom levels.

Where appropriate, use screen-space marker sizing so that nodes and support symbols remain usable during navigation.

## 14. Grid, global axes, and coordinate labels

The user previously identified that grid and global-axis settings were not properly wired into the optional renderers.

Implement complete applicable OpenGL support for:

- Grid visibility.
- Global axes visibility.
- Coordinate reference lines.
- Axis labels.
- Axis direction indicators.
- Existing grid configuration.
- Existing background settings.

Ensure that the corresponding Model View Settings controls affect OpenGL immediately when previewed or applied.

Use the correct coordinate convention.

Global axis labels must remain readable.

Address the existing projected-axis crowding and overlapping tick labels.

Use appropriate:

- Tick spacing.
- Label placement.
- View-dependent visibility.
- Text contrast.
- Screen-space sizing.
- Responsive label density.

Do not remove all useful axis information merely to eliminate overlapping text.

Avoid overcrowding the structural model with unnecessary coordinate labels.

## 15. Consistent rotation behavior

The user previously reported inconsistent rotation direction and sensitivity between Matplotlib and OpenGL.

Inspect actual rotation behavior in both renderers.

Implement consistent user-facing rotation controls.

Requirements:

- Equivalent rotation direction for equivalent mouse movement.
- Predictable horizontal and vertical rotation.
- Appropriate sensitivity.
- Stable rotation around the intended model or camera target.
- No sudden camera jumps.
- No unexpected reversal of controls.
- Consistent interaction with orthographic and perspective projection.

Preserve the existing Rotate mode and Q shortcut.

Do not introduce conflicting shortcuts.

Where the renderers use different camera mathematics, map their interaction behavior to a consistent user-facing convention.

## 16. Consistent pan behavior

The user previously reported that OpenGL middle-mouse dragging rotated the model instead of panning.

Correct the behavior.

Middle-mouse dragging should pan the view consistently.

Preserve applicable existing pan interactions, including:

- Pan mode.
- W shortcut.
- Shift-drag where supported.
- Existing mouse and touchpad interaction conventions.

Panning must move the camera or viewing target appropriately without changing structural coordinates.

Panning must not unintentionally rotate the model.

Use consistent pan direction and sensitivity across both renderers.

Verify behavior at multiple zoom levels and projection modes.

## 17. Zoom and Zoom Extents

Implement consistent zoom behavior in OpenGL.

Support applicable:

- Mouse-wheel zoom.
- Touchpad zoom.
- Existing zoom controls.
- Zoom Extents.
- Double-click fit behavior.
- Zoom Box where supported by the existing application requirements.

Zoom must be smooth and predictable.

Avoid:

- Excessive zoom sensitivity.
- Camera jumps.
- Unexpected clipping.
- Unstable near and far clipping planes.
- Unnecessary camera resets.

Zoom Extents must fit the complete visible structural model within the actual available viewport.

Account for:

- Structural bounding geometry.
- Current viewport dimensions.
- Display aspect ratio.
- Current projection.
- Applicable visible elements.
- Reasonable graphical margins.

The fitted model should occupy a useful portion of the viewport without clipping.

Do not allow a full-bridge model to remain unnecessarily tiny within a large viewport.

Intentional clipping during manual zoom is acceptable.

Incorrect clipping immediately after Zoom Extents is not acceptable.

## 18. Standard views and projection

Support the applicable standard structural views already available in Matplotlib.

Include where supported:

- Isometric.
- XY.
- XZ.
- YZ.
- Opposite-direction standard views.
- Existing front, side, and top view commands.

Verify that each view corresponds to the declared global axes.

Implement functional projection selection:

- Orthographic.
- Perspective.

The user previously identified that projection settings were ignored by alternative renderers.

Changing projection must produce the appropriate camera behavior in OpenGL.

Preserve the current target and reasonable framing during projection changes.

Do not reset the model unnecessarily.

## 19. Camera preservation

OpenGL must preserve the user's camera state during routine application operations.

Preserve applicable:

- Camera orientation.
- Viewing target.
- Pan position.
- Zoom level.
- Projection mode.
- Camera distance.
- Relevant clipping settings.

Verify camera preservation during:

- Window resizing.
- Dock resizing.
- Ribbon collapse and expansion.
- Renderer redraw.
- Model View Settings changes.
- Results View Settings changes.
- Color changes.
- Transparency changes.
- Selection changes.
- Load-case switching.
- Combination switching.
- Result-component switching.
- Workspace switching.
- Expanded viewer.
- Fullscreen.

A deliberate Zoom Extents or Reset Camera command may reset the appropriate camera state.

A routine redraw must not behave like an unsolicited Reset Camera command.

Preserve separate workspace camera states where the existing application design requires them.

When switching renderers, transfer compatible camera state where practical.

Document any unavoidable renderer-specific differences.

## 20. Accurate OpenGL node and member picking

Inspect the existing OpenGL selection implementation.

Earlier audits indicated that an equivalent OpenGL picking path may be incomplete or absent.

Do not assume that correcting a coordinate conversion alone is sufficient.

Implement complete applicable:

- Node picking.
- Member picking.
- Selection highlighting.
- Entity identity resolution.
- Selection clearing.
- Selection synchronization.
- Applicable multi-selection behavior.

Use actual entity identifiers rather than unstable graphical array positions.

Selection must correctly identify the entity displayed beneath the cursor.

Handle:

- Different zoom levels.
- Different orientations.
- Orthographic projection.
- Perspective projection.
- Window resizing.
- Dock resizing.
- Dense member intersections.
- Node/member proximity.

Use appropriate picking tolerance and depth handling.

Do not select unrelated entities merely because their projected bounding boxes overlap.

Where multiple entities occupy nearly the same screen position, provide predictable selection behavior consistent with the existing application.

## 21. High-DPI picking correction

The user previously identified a selection offset associated with incorrect display-scale conversion.

Inspect the coordinate conventions used by:

- Qt mouse events.
- Qt widget geometry.
- Logical viewport coordinates.
- Physical framebuffer coordinates.
- OpenGL projection and unprojection.
- Picking buffers where applicable.

If the mouse position and viewport calculations both use logical pixels, do not multiply mouse coordinates by the display scale.

If an implementation uses physical framebuffer coordinates, perform the required conversion exactly once at the correct boundary.

Do not blindly remove all device-pixel-ratio handling.

The objective is a consistent coordinate pipeline without double scaling.

Add regression tests for both node and member picking at:

- 100% scaling.
- 125% scaling.
- 150% scaling.
- 200% scaling.

Verify actual projected entity positions against selection outcomes.

Include viewport resizing and dock resizing in the tests.

Test with representative entities located in different parts of the viewport.

Do not claim high-DPI picking is verified if only one node or one display scale was tested.

## 22. Selection synchronization

Preserve and extend the existing synchronization between:

- Structural viewport.
- Model Explorer.
- Properties.
- Structural spreadsheets.
- Applicable result inspection.

Selecting a node or member in OpenGL must update the correct corresponding entity in Properties and Model Explorer.

Selecting an entity through Model Explorer or an applicable spreadsheet must update the OpenGL selection highlight.

Preserve stable identifiers.

Do not create independent selection states that become inconsistent when switching renderers.

Preserve Copy Detail functionality.

Preserve applicable selection clearing and multi-selection behavior.

Do not introduce unintended model edits during graphical selection.

## 23. Load visualization architecture

OpenGL must visualize actual active load data rather than hardcoded demonstration arrows.

Use the same authoritative load definitions and applicable graphical data as Matplotlib.

Support the nine original basic load cases:

- C1 — Bridge self-weight.
- C2 — Bridge deck dead load.
- C3 — Railway live load.
- C4 — Bridge point load.
- C5 — Longitudinal wind.
- C6 — Transverse wind.
- C7 — Longitudinal seismic.
- C8 — Transverse seismic.
- C9 — Temperature.

Also support applicable:

- User-defined nodal forces.
- User-defined nodal moments.
- Member point loads.
- Member distributed loads.
- Existing load combinations.
- Signed combination factors.

Use actual current scenario information.

Preserve the existing load calculations and provisional engineering assumptions.

Do not change the underlying load formulation for graphical convenience.

## 24. Load arrows, symbols, directions, and scaling

Improve the clarity of graphical load visualization.

Implement applicable:

- Nodal force arrows.
- Nodal moment symbols.
- Member point-load arrows.
- Distributed-load arrows.
- Load-direction indicators.
- Load category colors.
- Load magnitude labels.
- Load legends.
- Arrow-scale controls.
- Selected-load highlighting.

Use actual load positions and directions.

Ensure that negative load values reverse the applicable graphical direction.

Member point loads must appear at their actual defined member station.

Distributed loads must follow their actual loaded members.

Avoid rendering all loads as indistinguishable overlapping arrows.

Use appropriate graphical density controls for large models.

Any graphical sampling or thinning must be clearly distinguishable from the actual analytical load inventory.

Do not silently omit analytical loads.

Preserve access to actual values through existing load inspection and spreadsheet functions.

Maintain a documented graphical scaling convention.

Do not imply that graphical arrow length is a physical displacement.

## 25. Thermal load visualization

Preserve the distinction between:

- Applied temperature change.
- Equivalent thermal nodal or member actions used by the existing formulation.
- Actual external mechanical forces.
- Computed structural response.

Temperature visualization must not misleadingly present equivalent thermal actions as independently applied external mechanical loads.

Use the existing verified thermal formulation and scenario metadata.

Display the actual temperature change in degrees Celsius.

Provide clear legends and explanatory labels.

Do not modify thermal calculations.

## 26. Load-case and combination switching

Verify OpenGL behavior when switching between:

- Original basic load cases.
- Existing LRFD combinations.
- Existing ASD combinations.
- Temperature scenarios.
- User-defined load cases.
- User-defined combinations.

Ensure that:

- The correct scenario becomes active.
- Previous graphical loads are cleared or updated appropriately.
- The correct current loads are displayed.
- Titles and legends match the selected scenario.
- Signed factors are respected.
- Camera state is preserved.
- Selection remains valid where applicable.
- No stale graphical data is presented as current.

Preserve the existing Loads workspace controls and scenario organization.

Do not introduce unnecessary analysis execution merely to change graphical display settings.

## 27. Model View Settings functional parity

Inspect the actual Model View Settings dialog.

Preserve the established General, Members, and Loads organization where applicable.

Ensure that every supported setting affects both renderers appropriately.

### General settings

Include applicable:

- Renderer selection.
- Grid.
- Global axes.
- Node visibility.
- Projection.
- Background color.
- Fit and camera preferences.

### Members settings

Include applicable:

- Member visibility.
- Wireframe or rendered mode.
- Member labels.
- Node labels.
- Label position.
- Member color mode.
- Transparency.
- End pullback.
- Support symbols.
- Release symbols.
- Rigid offsets.

### Loads settings

Include applicable:

- Load visibility.
- Active scenario following.
- Arrow scale.
- Load category colors.
- Magnitude labels.
- Applicable reaction display.

Preserve existing settings that are genuinely supported.

Do not leave controls enabled if they have no implementation effect.

Where a feature is genuinely unsupported, clearly identify its status instead of presenting a nonfunctional control.

## 28. Settings Preview, Apply, Cancel, and Set Default

Preserve the existing settings transaction behavior.

Verify:

### Preview

- Temporarily applies the proposed settings.
- Updates the active renderer.
- Does not prematurely persist the settings.
- Preserves appropriate camera state.

### Apply

- Commits the selected settings.
- Updates the active renderer.
- Preserves valid model and result state.

### Cancel

- Restores the previously committed settings.
- Reverts temporary preview changes.
- Does not leave unintended renderer changes.

### Set Default

- Persists the intended application defaults.
- Does not overwrite unrelated project data.
- Remains compatible with subsequent application launches.

Verify settings behavior in both renderers.

Verify switching renderers during applicable settings workflows.

Preserve existing persistence and stale-result rules.

## 29. Results visualization architecture

OpenGL must consume actual current structural results.

Use the existing verified result-recovery and envelope infrastructure.

Do not create a competing structural analysis or force-recovery implementation inside the renderer.

Keep the renderer responsible for presentation of authoritative results.

Preserve:

- Scenario identity.
- Result provenance.
- Current analysis revision.
- Local-axis conventions.
- Sign conventions.
- Units.
- Stale-result protection.
- Governing scenario information.
- Existing sampled-station limitations.

If results are unavailable, stale, or invalid, show the appropriate status.

Do not display outdated results as current.

## 30. Internal force diagrams

Implement applicable OpenGL internal force diagram visualization for all six member force components:

- Axial force N.
- Shear force Vy.
- Shear force Vz.
- Torsional moment T.
- Bending moment My.
- Bending moment Mz.

Use actual verified member-station results.

Do not generate arbitrary graphical curves based only on visual appearance.

Preserve:

- Member local axes.
- Signed force values.
- Correct units.
- Station locations.
- Applicable point-load discontinuities.
- Existing one-sided station values.
- Governing scenario information.

Display diagrams in the appropriate member-local orientation.

Use the existing positive and negative color convention unless the user explicitly selects another supported convention.

Default:

- Positive values: red.
- Negative values: blue.

Support:

- Diagram visibility.
- Diagram component selection.
- Diagram scale.
- Diagram transparency.
- Critical-value labels.
- Applicable numerical precision settings.
- Selected-member isolation where supported.

Avoid rendering every numerical label simultaneously when it makes the model unreadable.

Preserve access to actual numerical values.

## 31. Force-diagram geometry and discontinuities

Construct force-diagram geometry using actual station positions and signed recovered values.

Where applicable, use:

- Member-aligned diagram strips.
- Translucent diagram surfaces.
- Diagram boundary lines.
- Zero reference lines.
- Clearly differentiated positive and negative regions.

Preserve discontinuities associated with actual point loads or other verified discontinuous result states.

Do not smooth across a physical discontinuity merely to improve appearance.

Do not interpolate in a way that changes the governing numerical result.

Graphical interpolation must remain consistent with the underlying verified result representation.

Where graphical sampling is used for performance, preserve critical stations and discontinuities.

Do not alter the actual numerical results.

## 32. Reaction visualization

Implement applicable OpenGL reaction visualization using actual computed support reactions.

Support the applicable six global reaction components:

- Fx.
- Fy.
- Fz.
- Mx.
- My.
- Mz.

Provide independent component visibility where supported by Results View Settings.

Use appropriate:

- Force arrows.
- Moment symbols.
- Direction indicators.
- Magnitude labels.
- Units.
- Scaling.
- Colors.
- Legends.

Display reactions at their actual support locations.

Preserve the existing global coordinate convention.

Do not display reactions before valid analysis results exist.

Respect stale-result protection.

## 33. Deformed-shape visualization

Implement applicable OpenGL deformed-shape visualization using actual computed displacement results.

Preserve:

- Actual nodal translations.
- Applicable member displacement representation.
- Existing verified displacement conventions.
- Current scenario identity.
- Deformation scale.
- Undeformed reference geometry where supported.

Make the deformation scale clearly visible.

Do not imply that an exaggerated deformation scale represents the actual physical displacement.

Do not construct a supposedly physical deformed shape by combining incompatible independent envelope extrema from different scenarios.

For envelope results, preserve the existing compatible governing-state rules and limitations.

Do not introduce unsupported deformation recovery methods.

## 34. Result envelopes and academic assessment visualization

Preserve the existing verified result-envelope functionality.

Where envelope values are displayed, retain:

- Governing scenario identity.
- Governing member identity.
- Governing station.
- Signed minimum and maximum values.
- Applicable envelope scope.
- Current analysis provenance.

Do not combine incompatible result states into a misleading physical structural response.

Preserve the Phase 6 academic assessment status.

If numerical resistance or utilization is unavailable, do not generate artificial design ratios, capacity colors, or pass/fail claims.

Retain the actual unavailable, unverified, or unsupported status.

Comprehensive member detail reporting and material takeoff remain assigned to Phase 9.

## 35. Results View Settings functional parity

Inspect the actual Results View Settings implementation.

Preserve and complete applicable controls for:

- Scenario type.
- Scenario selection.
- Member result component.
- Force-diagram visibility.
- Reaction visibility.
- Independent reaction components.
- Deformation visibility.
- Deformation scale.
- Diagram scale.
- Diagram transparency.
- Positive and negative colors.
- Critical-value labels.
- Label precision.
- Applicable result legends.

Ensure that supported settings affect the active renderer.

Preserve Preview, Apply, Cancel, and Set Default behavior.

Do not introduce controls that merely change a checkbox without changing the visualization.

Verify actual graphical outcomes.

## 36. Preserve fixed screen-space informational overlays

Preserve all accepted Section 29 and Section 30 viewport presentation improvements.

Both renderers must support fixed screen-space informational overlays.

The following must remain independent of model zoom, pan, and rotation:

- Main viewport title.
- Load-case title.
- Load-case description.
- Magnitude and direction summary.
- Load legends.
- Result legends.
- Color-scale labels.
- Scenario information.
- Diaphragm information.
- Viewport control instructions.

Use the established preferred typography:

- Main title: 14 pt, bold.
- Description: 9 pt, regular.
- Magnitude and direction summary: 8 pt, regular.
- Vertical separation: approximately four logical pixels.

Preserve the accepted responsive compact mode for constrained viewports.

Maintain centered informational text where applicable.

Do not allow title and description overlap.

Do not enlarge informational text when the model is zoomed.

Entity-attached labels may follow model geometry, but their readability must remain controlled.

## 37. Preserve the accepted Phase 7 interface

Do not redesign the entire application interface during Phase 8.

Preserve:

- Compact Quick Access toolbar.
- File dropdown.
- Calculation Report icon.
- Seven regular ribbon categories.
- Existing shared command actions.
- Ribbon group separators.
- Compact ribbon dimensions.
- Full-width ribbon.
- Properties on the left.
- Model Explorer on the right.
- Workspace-level dock alignment.
- Matching panel outlines.
- Horizontal ribbon–workspace divider.
- All five workspace tabs.
- Dock recovery.
- Existing saved workspace migration.
- Reset Workspace Layout.
- Existing keyboard-focus corrections.

The accepted ribbon dimensions include:

- Navigation tabs: 30 logical pixels.
- Command buttons: 46 logical pixels.
- Icons: 19 logical pixels.
- Command labels: 9 pt.
- Group captions: 8 pt.
- Related button gaps: four logical pixels.

Do not unnecessarily alter these accepted dimensions.

Renderer-specific viewport controls may be improved where necessary, but preserve existing supported commands and visual consistency.

## 38. Keyboard shortcuts and interaction focus

Preserve the existing shortcut behavior, including applicable:

- Q — Rotate.
- W — Pan.
- R — Run Analysis.
- E — Expand Viewer.
- F11 — Fullscreen.
- F1 — Help.

Preserve other existing verified shortcuts.

Renderer-specific interaction handlers must not intercept text-entry or editing keys improperly.

Verify keyboard focus in:

- Text fields.
- Numeric inputs.
- Search fields.
- Spreadsheet cells.
- Dropdowns.
- Modal dialogs.
- Nonmodal dialogs.
- Properties.
- Model Explorer.

Preserve Tab and Shift+Tab traversal.

Preserve Escape dismissal and applicable selection clearing.

Preserve normal copy and paste.

Do not regress the keyboard-focus corrections completed during Phase 7.

## 39. Viewport expansion, fullscreen, and responsive layout

OpenGL must integrate correctly with the existing workspace layout.

Verify:

- Normal viewport.
- Expanded viewer.
- Fullscreen.
- Restored normal window.
- Maximized window.
- Constrained window.
- Ribbon collapse.
- Ribbon expansion.
- Dock resizing.
- Dock hiding and restoration.

Preserve camera state during these operations where appropriate.

Ensure that the OpenGL rendering surface updates to the actual available viewport dimensions.

Avoid:

- Black or blank rendering surfaces.
- Incorrect framebuffer sizing.
- Clipped controls.
- Persistent viewport stretching.
- Incorrect aspect ratios.
- Lost selection state.
- Unnecessary camera resets.

Maintain accessible controls at high DPI.

## 40. Rendering performance and responsiveness

The user wants OpenGL because it should provide smoother interaction than Matplotlib.

Measure actual performance on the reference bridge model.

Inspect and optimize confirmed bottlenecks in:

- Geometry generation.
- Vertex-buffer creation.
- Geometry updates.
- Draw-call count.
- Selection updates.
- Load-overlay updates.
- Result-overlay updates.
- Camera movement.
- Window resizing.
- Renderer switching.

Use appropriate batching, caching, and reusable graphical resources.

Avoid rebuilding the complete structural geometry for every camera movement.

Avoid creating thousands of unnecessary independent graphical objects when a more efficient existing approach is available.

Invalidate caches correctly when relevant model data changes.

Do not reuse stale geometry after project changes.

Do not trade engineering correctness for rendering speed.

Do not introduce an unnecessary dependency or large architectural rewrite solely for speculative performance improvements.

## 41. Performance comparison and evidence

Measure representative Matplotlib and OpenGL behavior using the same reference model and comparable display settings.

Record:

- Initial renderer creation time.
- Initial model rendering time.
- Representative rotation responsiveness.
- Representative pan responsiveness.
- Representative zoom responsiveness.
- Load-case switching time.
- Result-component switching time.
- Selection response time.
- Applicable redraw time.
- Renderer switching time.

Record the relevant environment and measurement method.

Where practical, measure frame timing or another reproducible responsiveness metric.

Do not invent FPS values.

Do not claim OpenGL is faster solely because it uses GPU rendering.

Report measured improvements and any remaining limitations.

The objective is smoother practical interaction, not an arbitrary performance claim.

## 42. Image export and screenshot functionality

Preserve applicable existing viewport image export commands.

Verify that OpenGL image export produces the intended structural visualization.

Where supported, exported images should include:

- Actual structural geometry.
- Current display settings.
- Current load or result scenario.
- Applicable legends.
- Informational titles.
- Appropriate background.
- Correct orientation.

Do not silently export an unrelated Matplotlib view when the user requests the current OpenGL view.

If an existing export implementation intentionally uses another rendering backend, clearly document its behavior and preserve the correct scenario and data.

Use temporary output destinations during verification.

Preserve protected-destination checks.

Preserve stale-result rejection where applicable.

Comprehensive vector engineering drawings remain assigned to Phase 10.

## 43. OpenGL initialization and fallback

OpenGL must initialize reliably in the existing Windows environment.

Preserve the established working dependency configuration, including the pinned PyQt6 version.

Inspect the actual installed OpenGL and optional rendering dependencies.

Handle:

- Missing optional dependencies.
- Unsupported OpenGL contexts.
- Graphics driver limitations.
- Context initialization failures.
- Rendering-surface creation failures.
- Runtime renderer errors.

If OpenGL cannot initialize or operate safely, fall back to Matplotlib.

The fallback must:

- Preserve the current project.
- Preserve current model data.
- Preserve current analysis results.
- Preserve applicable display settings.
- Preserve the current scenario.
- Provide a clear status message.
- Avoid repeated initialization loops.
- Avoid application crashes.

Do not hide renderer initialization failures.

Do not reinstall working dependencies unnecessarily.

Do not introduce PyQt6 6.11 or another incompatible dependency version without a demonstrated requirement and explicit justification.

## 44. OpenGL default renderer activation

Do not activate OpenGL as the default renderer prematurely.

First complete and verify the required OpenGL functionality.

After the required acceptance gates pass, configure OpenGL as the default renderer for:

- Loads workspace.
- Model workspace.

Matplotlib must remain selectable through Model View Settings.

Preserve applicable explicit user preferences.

Use a safe migration for legacy renderer defaults where necessary.

Verify that a fresh application launch selects the intended default renderer.

Verify that switching to Matplotlib remains functional.

Verify that a saved explicit Matplotlib preference is respected where appropriate.

Verify that OpenGL initialization failure activates the Matplotlib fallback.

Do not force OpenGL onto unsupported environments.

Do not declare default-renderer acceptance while critical renderer functionality remains missing.

## 45. Project isolation and renderer lifecycle

Verify that renderer state remains correct during project changes.

Exercise applicable:

- New Project.
- Open Project.
- Reopen Current Database.
- Save Project.
- Save As.
- Project A to Project B to Project A.
- Model edits.
- Analysis reruns.
- Application shutdown.

Ensure that:

- Geometry belongs to the current project.
- Selection belongs to the current project.
- Loads belong to the current project.
- Results belong to the current project.
- Renderer caches are invalidated appropriately.
- Old graphical objects are released.
- No stale geometry remains visible.
- No old project results are displayed as current.
- Graphics resources are released appropriately during shutdown.

Preserve all existing project persistence behavior.

Do not modify the reference model during destructive verification workflows.

Use disposable project copies.

## 46. Targeted automated regression tests

Preserve the accepted 224-test baseline.

Add focused regression coverage for applicable Phase 8 requirements.

Include tests for:

- Renderer selection.
- Legacy PyVista preference migration.
- OpenGL initialization fallback.
- Shared display settings.
- Coordinate mapping.
- Member geometry generation.
- Member color assignments.
- Transparency settings.
- Node and support visibility.
- Grid and axis settings.
- Projection switching.
- Rotation direction.
- Middle-mouse pan behavior.
- Zoom Extents.
- Camera preservation.
- Node picking.
- Member picking.
- High-DPI coordinate handling.
- Selection synchronization.
- Load scenario switching.
- Signed load visualization.
- Member point-load station placement.
- Distributed-load visualization.
- Thermal visualization distinctions.
- Six force-diagram components.
- Signed diagram values.
- Force-diagram discontinuities.
- Reaction components.
- Deformation visualization.
- Stale-result rejection.
- Fixed informational overlays.
- Settings preview and cancellation.
- Renderer switching.
- Project isolation.
- Existing keyboard-focus behavior.

Use appropriate unit, integration, and native verification methods.

Do not substitute mocked renderer success for actual OpenGL runtime verification.

Do not weaken existing functional tests.

Run focused tests during implementation.

Run the complete automated test suite after the final source changes.

## 47. Native Windows verification

Perform controlled native Windows verification using the actual application entry point.

Test at:

- 100% display scaling.
- 125% display scaling.
- 150% display scaling.
- 200% display scaling.

Use the reference bridge model and representative disposable verification models.

Verify actual OpenGL context creation.

Confirm the active renderer rather than assuming OpenGL is active because it was selected in a dropdown.

Exercise at minimum:

1. Application launch.
2. OpenGL initialization.
3. Matplotlib initialization.
4. Renderer switching.
5. Model workspace.
6. Loads workspace.
7. Results visualization.
8. Wireframe mode.
9. Shaded member mode.
10. Steel-tone appearance.
11. Assigned member colors.
12. Transparency.
13. Node visibility.
14. Support visibility.
15. Grid visibility.
16. Global axes.
17. Readable axis labels.
18. Standard views.
19. Orthographic projection.
20. Perspective projection.
21. Rotation.
22. Middle-mouse pan.
23. Zoom.
24. Zoom Extents.
25. Applicable Zoom Box.
26. Node picking.
27. Member picking.
28. Selection synchronization.
29. Nine original load cases.
30. Representative manual loads.
31. Representative combinations.
32. Six internal force components.
33. Applicable reaction components.
34. Deformed shape.
35. Results View Settings.
36. Model View Settings.
37. Settings preview and cancel.
38. Fixed informational overlays.
39. Dock resizing.
40. Ribbon collapse and expansion.
41. Expanded viewer.
42. Fullscreen.
43. Image export.
44. Project switching.
45. Stale-result protection.
46. OpenGL fallback.
47. Default renderer selection.
48. Application shutdown.

Use a representative verification matrix rather than unnecessarily repeating every expensive operation at every scale.

However, high-DPI picking, viewport sizing, essential navigation, and overlay behavior must be verified at all four scaling levels.

Distinguish controlled native Windows verification from actual human-operated verification.

## 48. Numerical preservation and analytical regression

The accepted baseline includes 23,305,785 exact numerical comparisons across 35 scenarios.

Phase 8 must preserve the analytical results.

Verify whether the following remain unchanged:

- Solver files.
- Recovery files.
- Structural model data.
- Load definitions.
- Combination definitions.
- Benchmark implementation.
- Analytical configuration.
- Dependency pins.

If these remain unchanged, reuse the previously valid numerical evidence.

Do not unnecessarily repeat millions of expensive numerical comparisons for presentation-only changes.

Perform targeted checks confirming that OpenGL graphical data corresponds to actual authoritative numerical values.

Where analytical code or inputs must change because of a confirmed defect, explicitly justify the change and perform the required affected numerical regression.

Do not silently modify analytical behavior.

Do not claim graphical agreement alone establishes analytical correctness.

## 49. Screenshot evidence and visual inspection

Capture actual native Windows screenshots.

Store them in:

`verification/phase8_renderer_captures/`

Include representative captures of:

- Matplotlib reference model.
- OpenGL wireframe model.
- OpenGL shaded model.
- Default steel-tone appearance.
- Assigned member colors.
- Section-based colors.
- Transparency.
- Node and support symbols.
- Grid and global axes.
- Orthographic projection.
- Perspective projection.
- Selected node and corresponding Properties.
- Selected member and corresponding Properties.
- Representative high-DPI picking.
- Nine original load cases.
- Representative manual load visualization.
- Representative load combination.
- Axial force diagram.
- Vy diagram.
- Vz diagram.
- Torsion diagram.
- My diagram.
- Mz diagram.
- Reactions.
- Deformed shape.
- Model View Settings.
- Results View Settings.
- OpenGL default renderer.
- Matplotlib fallback.
- Representative 200% display layout.

Capture before-and-after comparisons where useful.

Capture the same scenario before and after zoom, pan, and rotation to demonstrate fixed informational overlays.

Visually inspect the generated screenshots.

Do not claim visual acceptance solely because screenshot files were created.

Document any remaining graphical limitations.

## 50. Protect existing user-generated files

The repository contains pre-existing user-generated outputs and trial logs.

Protected outputs include:

- One modified calculation PDF.
- Three untracked CSV files.
- A separate protected backup version of the calculation PDF.

The two PDF versions are distinct.

Preserve both versions.

Record current hashes before implementation where appropriate.

Do not:

- Overwrite protected files.
- Delete protected files.
- Revert protected files.
- Stage protected files.
- Include protected files in the distribution archive.
- Perform destructive Git cleanup.

Preserve earlier verified archives.

Use disposable projects and temporary destinations for testing.

Do not remove earlier trial logs without authorization.

## 51. Implementation checkpoints and interruption recovery

The Codex session may be interrupted by usage limits.

Maintain recoverable progress throughout Phase 8.

Use coherent implementation checkpoints:

### Phase 8A — Renderer audit and shared settings

- Actual renderer audit.
- Parity matrix.
- Shared settings integration.
- Renderer selection.
- PyVista option removal.
- Safe fallback.

### Phase 8B — Structural rendering

- Wireframe.
- Shaded geometry.
- Steel appearance.
- Colors.
- Transparency.
- Nodes.
- Supports.
- Grid.
- Axes.

### Phase 8C — Navigation and selection

- Rotation.
- Pan.
- Zoom.
- Projection.
- Standard views.
- Camera preservation.
- Node and member picking.
- High-DPI correction.
- Selection synchronization.

### Phase 8D — Loads and results visualization

- Original and manual loads.
- Combinations.
- Thermal visualization.
- Six force diagrams.
- Reactions.
- Deformation.
- Settings integration.
- Fixed overlays.

### Phase 8E — Default renderer, verification, and packaging

- Performance measurements.
- Native Windows checks.
- Final regressions.
- OpenGL default activation.
- Fallback verification.
- Documentation.
- Cumulative packaging.

At meaningful checkpoints, update the existing development records with:

- Completed requirements.
- Actual source files changed.
- Tests completed.
- Current verification evidence.
- Remaining requirements.
- Known errors.
- Next specific implementation action.
- Latest valid local checkpoint.

Create appropriate local commits at coherent implementation boundaries.

Do not wait until the entire phase is finished before preserving recoverable progress.

Do not stop for unnecessary approval between routine authorized implementation checkpoints.

If interrupted, resume from the actual repository state rather than restarting Phase 8.

## 52. Update project documentation

Save the complete authorized Phase 8 instruction in:

`documentation/phase_instructions/PHASE_8_OPENGL_RENDERER.md`

Create or update:

- `documentation/RENDERER_PARITY_MATRIX.md`
- `documentation/RENDERER_IMPLEMENTATION.md`
- `RENDERER_REQUIREMENTS.md`
- `documentation/SCREENSHOT_DEFECT_REGISTER.md`
- `documentation/UI_FUNCTION_MIGRATION_MAP.md`
- `verification/PHASE_8_FINAL_ACCEPTANCE.md`
- `DEVELOPMENT_PROGRESS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `VERIFICATION.md`
- `CHANGELOG.md`

Record:

- Original renderer limitations.
- Confirmed implementation causes.
- Actual source changes.
- Completed parity requirements.
- Shared settings behavior.
- Geometry representation.
- Coordinate conventions.
- Navigation behavior.
- Picking coordinate conventions.
- Load visualization.
- Results visualization.
- Performance measurements.
- Default renderer behavior.
- Fallback behavior.
- Verification evidence.
- Remaining limitations.
- Deferred requirements.

Do not create excessive duplicate documentation.

Preserve the existing project governance structure.

## 53. Phase 8 acceptance requirements

Phase 8 may receive bounded software acceptance when:

- OpenGL initializes successfully in the supported Windows environment.
- Matplotlib remains functional.
- PyVista is removed from the user-facing renderer choices.
- Applicable shared settings work in both renderers.
- Structural geometry remains correct.
- Wireframe and shaded modes function.
- Steel-tone rendering is implemented.
- Assigned colors and transparency function.
- Nodes and support symbols function.
- Grid and global axes function.
- Axis labels are readable within reasonable viewport constraints.
- Rotation and pan behave consistently.
- Middle-mouse dragging pans correctly.
- Zoom and Zoom Extents function.
- Projection settings function.
- Camera state is preserved appropriately.
- Node and member picking function.
- High-DPI picking passes at all four scaling levels.
- Selection synchronization functions.
- Original and applicable manual loads are visualized correctly.
- Six internal force components are supported.
- Applicable reactions and deformation are supported.
- Model and Results View Settings function.
- Informational overlays remain fixed.
- Existing Phase 7 interface behavior remains intact.
- OpenGL performance is measured.
- OpenGL becomes the default for Loads and Model after verification.
- Matplotlib fallback functions.
- Existing project isolation and stale-result protection remain intact.
- Automated regression tests pass.
- Applicable native Windows checks pass.
- Analytical evidence remains preserved or appropriately reverified.
- User-generated files remain protected.
- No unresolved critical or high-priority functional renderer defect remains.

Distinguish genuine functional blockers from minor cosmetic limitations.

Do not indefinitely delay acceptance for optional rendering refinements.

Do not declare full renderer parity if essential functionality remains unimplemented.

If a required feature cannot be completed, identify the exact blocker and retain an appropriate partial acceptance status.

## 54. Maintain scope boundaries and development efficiency

The final project delivery target remains December 2, 2026, Philippine time.

Prioritize:

1. Renderer correctness and stability.
2. Functional parity.
3. Accurate interaction and selection.
4. Correct engineering visualization.
5. Reliable default renderer and fallback.
6. Necessary visual quality improvements.
7. Targeted verification and cumulative packaging.

Avoid:

- Unnecessary application-wide refactoring.
- Reimplementation of the structural solver.
- Repeating accepted Phase 7 corrections.
- Unrelated interface redesign.
- Speculative performance optimization.
- Unnecessary dependency changes.
- Repeated expensive numerical verification of unchanged analytical code.
- Excessive documentation duplication.
- Unrelated advanced engineering features.

The following remain assigned to later phases:

- Phase 8.5: targeted integration audit.
- Phase 9: comprehensive member detail reports and material takeoff.
- Phase 10: comprehensive calculation reports and vector drawings.
- Phase 11: A1 poster, user manual, and installation.
- Phase 12: final integration and delivery.

Do not prematurely implement unrelated later-phase deliverables.

Do not begin Phase 9 without explicit authorization.

## 55. Final local commit and cumulative package

After successful Phase 8 acceptance, create a final local commit on:

`phase-8-opengl-renderer`

Produce the cumulative verified archive:

`C:\Projects\Forth_Bridge_Phase8_Verified.zip`

The archive must include all cumulative accepted implementation files from previous phases and Phase 8.

Include:

- Required application source files.
- Renderer source files.
- Structural solver.
- Required model data.
- Nested model-data directories.
- Existing SVG assets.
- Required new assets.
- Dependency specifications.
- Launch scripts.
- Automated tests.
- Project documentation.
- Renderer parity matrix.
- Phase 8 acceptance record.
- Performance evidence.
- Native Windows verification evidence.
- Applicable screenshots.
- Existing report and export functionality.

Exclude:

- Virtual environments.
- Temporary files.
- Caches.
- Disposable verification projects.
- Protected user-generated outputs.
- Unnecessary trial logs.
- Earlier ZIP archives.

Preserve the existing Phase 7 verified recovery archive.

Verify:

- ZIP integrity.
- Complete file inventory.
- Required source files.
- Required model-data directories.
- Required SVG assets.
- Payload hashes.
- Archive SHA-256.

If Phase 8 acceptance remains incomplete, create an appropriately labeled partial archive instead.

Do not label an incomplete implementation as verified.

Do not push or merge.

## 56. Required completion report

Return a concise but complete report containing:

1. Final Phase 8 acceptance status.
2. Starting and final Git checkpoints.
3. Actual renderer architecture findings.
4. Original OpenGL limitations reproduced.
5. Matplotlib–OpenGL parity results.
6. PyVista removal and legacy preference behavior.
7. Shared settings implementation.
8. Wireframe rendering outcome.
9. Shaded rendering outcome.
10. Steel-tone appearance.
11. Section geometry representation and limitations.
12. Member color and transparency behavior.
13. Node and support visualization.
14. Grid and global-axis behavior.
15. Rotation behavior.
16. Middle-mouse pan behavior.
17. Zoom and Zoom Extents behavior.
18. Projection and standard views.
19. Camera preservation.
20. Node picking.
21. Member picking.
22. High-DPI picking results.
23. Selection synchronization.
24. Nine original load-case visualization results.
25. Manual-load and combination visualization.
26. Thermal visualization.
27. Six internal force diagram components.
28. Reaction visualization.
29. Deformed-shape visualization.
30. Model View Settings verification.
31. Results View Settings verification.
32. Fixed informational overlay verification.
33. Performance measurements.
34. OpenGL default renderer behavior.
35. Matplotlib fallback behavior.
36. Existing Phase 7 interface preservation.
37. Actual source files changed.
38. Reasons for material source-code changes.
39. New regression tests.
40. Complete automated test results.
41. Native Windows verification results.
42. Actual screenshot evidence paths.
43. Numerical preservation status.
44. User-generated file preservation.
45. Remaining limitations.
46. Remaining human-operated verification requirements.
47. Final local branch and commit.
48. Final cumulative archive path.
49. Archive inventory and payload hash verification.
50. Archive SHA-256.
51. Phase 8.5 readiness.

Clearly distinguish:

- Implemented.
- Automatically verified.
- Controlled native Windows verified.
- Human-operated verified.
- Deferred.
- Unsupported.
- Blocked.

Do not fabricate verification results.

Do not claim that the user's personal monitor and graphics configuration has been verified without supporting evidence.

## 57. Final implementation instruction

Implement the authorized Phase 8 requirements directly in the actual application files.

Do not provide only recommendations, pseudocode, example implementations, or a development plan.

Do not unnecessarily change or alter any existing function unless absolutely necessary.

Preserve every previously verified working function.

Correct confirmed renderer defects.

Implement missing applicable renderer functionality.

Improve rendering quality, interaction, responsiveness, and engineering visualization.

Make OpenGL the default renderer for Loads and Model only after the required verification succeeds.

Retain Matplotlib as a fully functional alternative and fallback.

Preserve all accepted Phase 7 interface improvements.

Maintain recoverable implementation checkpoints.

Complete the applicable automated tests, native Windows verification, documentation, local commits, and cumulative packaging.

Maintain the December 2 delivery target.

Do not push, merge, or start subsequent phases without explicit authorization.

Preserve what works.

Fix what is incorrect.

Add what is missing.

Improve what is necessary.

Verify everything affected.

Proceed with the actual Phase 8 implementation now.