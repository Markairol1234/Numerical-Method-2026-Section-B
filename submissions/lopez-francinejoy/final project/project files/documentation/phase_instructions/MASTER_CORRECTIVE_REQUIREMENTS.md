# FORTH BRIDGE STRUCTURAL SOFTWARE — MASTER CONSOLIDATED CORRECTIVE REQUIREMENTS

# REFERENCE ONLY — INSTRUCTION PRIORITY

This document contains the complete 42-section consolidated corrective requirements derived from the user's application screenshots, reported defects, MABE interface references, renderer requirements, and subsequent development phases.

Treat this document as a permanent master requirements reference, NOT as a new immediate implementation task.

Save the complete document in:

`documentation/phase_instructions/MASTER_CORRECTIVE_REQUIREMENTS.md`

The current Phase 7 corrective implementation instructions remain authoritative.

The latest implementation checkpoint is:

`821f60df85c3814b82734446e34f86d82eae8785`

Branch:

`phase-7-interface-and-spreadsheets`

Phase 7 remains partial. Phase 8 has not started.

Your responsibilities regarding this reference are to:

- Preserve every requirement.
- Compare requirements against the actual current implementation.
- Identify requirements already implemented and verified.
- Assign unresolved requirements to their appropriate phases.
- Reconcile requirements with the existing screenshot defect register.
- Update the master agenda, task tracker, and renderer requirements.
- Prevent requirements from being forgotten.
- Avoid duplicate implementation and unnecessary modifications.

Any instruction within the following 42 sections to proceed immediately, implement later phases, or perform comprehensive verification is superseded by this reference-only instruction.

Do not restart Phase 7.

Do not start Phase 8 or subsequent phases without explicit authorization.

Acknowledge receipt of the complete 42-section document and confirm its preservation before proceeding with the separately authorized implementation task.

---

# ORIGINAL 42-SECTION CONSOLIDATED CORRECTIVE REQUIREMENTS

## 1. Primary instruction

Continue development from the latest actual repository state:

`C:\Projects\Forth_Bridge_Project`

Inspect the current branch, commit, working tree, implemented features, development records, and outstanding requirements before making changes.

This instruction supplements all previously authorized phases and implementation requirements. It does not authorize restarting completed phases, replacing working functions, or discarding previous improvements.

The final deadline remains December 2, 2026, Philippine time, before December 3.

Implement all necessary corrections directly in the actual application files when their respective phases are authorized. Do not merely provide recommendations, example scripts, mockups, or implementation plans.

Preserve what works. Fix what is incorrect. Add what is missing. Improve what is necessary. Verify everything affected.

## 2. Strict preservation requirements

Do not unnecessarily modify:

- Structural solver and mathematical formulations.
- Original bridge geometry and connectivity.
- Node and member identifiers.
- Material and section assignments.
- Support conditions.
- Existing load calculations and combinations.
- Local and global coordinate transformations.
- Internal force recovery.
- Displacement calculations.
- Result envelopes and governing scenario identification.
- Existing validation and benchmark functions.
- Project persistence and file protection.
- Existing functional GUI commands and keyboard shortcuts.
- Academic steel assessment limitations.
- Previously verified numerical results.
- Working dependencies and Windows compatibility.

The reference bridge contains 861 nodes, 2,008 members, 16 supports, 14 sections, and nine original basic load cases.

Do not alter these values to resolve display problems.

Use the existing validated functions, callbacks, data models, and calculation services wherever possible.

## 3. Review the current implementation

Perform an actual source-code and native Windows application audit.

The original manual screenshots and user observations show the following concerns:

- The ribbon and legacy application header consume excessive vertical space.
- The central model viewport is too small relative to the application window.
- The bridge sometimes appears extremely small.
- The bridge becomes partially clipped when enlarged or rotated.
- Model and load titles overlap descriptive text.
- Axis labels and tick labels overlap or extend outside the visible area.
- Load arrows are difficult to distinguish from the structural members.
- Force diagrams are difficult to interpret in the full-bridge view.
- Validation tables display very few rows.
- Results tables and member diagrams are vertically compressed or clipped.
- Numeric values and spreadsheet headers are truncated.
- Properties text wraps awkwardly in the narrow panel.
- Model Explorer labels and entity counts are truncated.
- Floating Model Explorer occupies excessive screen space.
- Several spreadsheet commands, particularly Members and other input spreadsheets, reportedly cannot be selected or displayed.
- Spreadsheet operations remain dependent on separate dialogs in the observed implementation.
- Model Editor preview displays the bridge with disproportionately scaled axes.
- Node identifiers appear to be sorted lexicographically rather than numerically.
- Several viewport icons are visually similar and difficult to distinguish.
- The renderer selector displays Matplotlib and OpenGL, but complete functional parity has not been established by the screenshots.

Treat these as original observed symptoms and user-reported defects.

Some have subsequently been corrected or improved during Phase 7. Inspect the latest implementation and verification evidence before deciding whether additional work is necessary.

Do not assume that a visible button proves that its associated function works.

## 4. Correct the overall application layout

Improve the current interface toward the previously supplied MABE structural software references while retaining the Forth Bridge application's own identity.

Use the following layout hierarchy:

1. Compact application title bar.
2. Main command navigation and quick-access toolbar.
3. Compact grouped ribbon.
4. Central workspace with dockable side panels.
5. Context-sensitive viewport controls.
6. Collapsible diagnostics panel.
7. Compact status bar.

Preserve the existing five workspace tabs:

- Loads.
- Validation.
- Combinations.
- Results.
- Model.

Provide an integrated spreadsheet workspace where practical.

Do not allow the ribbon, workspace header, and repeated controls to consume unnecessary vertical space.

Reduce the height of the oversized Structural Load Solver header. Retain the project identity, revision, model counts, analysis status, Run Analysis command, and fullscreen command in a compact arrangement.

If this correction has already been implemented, preserve it.

Provide ribbon collapse and expansion.

Ensure that the application remains usable at different window sizes and Windows display scaling settings.

The separately supplied Section 27 takes precedence regarding the elimination of duplicated traditional menu and ribbon navigation.

## 5. Improve ribbon organization

Retain the eight ribbon categories:

- File.
- Home.
- Modify.
- View.
- Drawing.
- Spreadsheets.
- Advanced.
- Results.

Organize existing commands into meaningful groups.

### File

Project management, New, Open, Save, Save As, existing import/export functions, calculation reports, and supported printing functions.

### Home

Selection, model entities, project information, analysis execution, validation, and benchmarks.

### Modify

Existing validated editing, duplication, deletion, material assignment, section assignment, and supported bulk operations.

### View

Standard orientations, projection, rotate, pan, zoom, zoom extents, zoom box, reset camera, model settings, results settings, visibility, panels, and fullscreen.

### Drawing

Supported node and member creation, coordinate entry, grid settings, snapping, and drawing constraints.

Do not introduce unsupported geometry editing operations that bypass existing validation.

### Spreadsheets

All supported model input tables, loading tables, combinations, and result spreadsheets.

### Advanced

Existing load parameters, wind, seismic, thermal settings, benchmarks, and academic assessment configuration.

Do not introduce unsupported engineering calculation modules merely to resemble MABE.

### Results

Result scenarios, displacements, reactions, internal forces, envelopes, member inspection, academic assessment, result settings, and exports.

Ensure that every ribbon command invokes its intended function.

## 6. Improve icon design and usability

Use original, consistent engineering-style SVG icons stored locally in the repository.

Do not depend on internet resources for application icons.

Improve the distinction between:

- Isometric and orthographic views.
- XY, XZ, and YZ orientations.
- Positive and negative viewing directions.
- Rotate and pan.
- Zoom in and zoom out.
- Zoom extents and zoom box.
- Node and member selection.
- Grid and global axes.
- Supports and member releases.
- Wireframe and rendered modes.
- Model settings and results settings.
- Load arrows and reaction arrows.
- Deflection and force diagrams.
- Export and screenshot capture.
- Spreadsheet commands.

Use recognizable icons with appropriate tooltips and accessible names.

Major ribbon buttons should have readable text labels beneath or beside their icons.

Small viewport buttons may be icon-only when their meaning is clear and tooltips are available.

Use consistent icon dimensions, spacing, hover states, checked states, and disabled states.

Avoid identical icons for unrelated commands.

Reuse shared QAction instances or existing command handlers so menus, ribbons, shortcuts, and viewport buttons remain synchronized.

No decorative or nonfunctional buttons.

## 7. Prioritize spreadsheet accessibility defects

The user specifically reported that the Members spreadsheet and other spreadsheets were not displaying or could not be selected.

Treat this as a high-priority functional defect.

Inspect:

- Ribbon action registration.
- QAction signal connections.
- Incorrect callbacks.
- Lambda argument binding.
- Spreadsheet category identifiers.
- Combo box population.
- Current-index change handlers.
- Model Editor table switching.
- Table model initialization.
- Proxy model filtering.
- Data loading and refresh behavior.
- Dialog ownership and lifetime.
- Widget visibility.
- Incorrect enabled or disabled states.
- Exceptions occurring during table creation.
- Selection synchronization.
- Project data source references.
- Window sizing and high-DPI accessibility.

Determine the actual cause rather than applying speculative replacements.

Correct all confirmed defects.

Preserve the latest verified spreadsheet accessibility corrections.

## 8. Verify every spreadsheet individually

Verify access, data population, filtering, selection, and appropriate operations for every supported spreadsheet.

### Model input spreadsheets

- Nodes.
- Members.
- Supports.
- Materials.
- Sections.
- Project information and supported metadata.

### Loading spreadsheets

- Basic load cases.
- Nodal forces.
- Nodal moments.
- Member point loads.
- Member distributed loads.
- Load combinations.
- Combination factors.

### Result spreadsheets

- Nodal displacements.
- Nodal rotations.
- Support reactions.
- Member end forces.
- Member station results.
- Result envelopes.
- Governing scenario records.
- Academic steel assessment records.

### Additional spreadsheets

- Material take-off, when implemented under its authorized phase.
- Other previously implemented and supported tables.

For the original bridge, verify that Nodes displays 861 records, Members displays 2,008 records, Supports displays 16 records, and Sections displays 14 records, subject to active filters.

Do not populate empty user-defined load spreadsheets with invented data. An empty spreadsheet is valid when the project contains no records of that type.

Provide a clear empty-state message.

## 9. Integrate spreadsheet workflows

The original implementation displayed several spreadsheet functions as separate modal dialogs.

Improve this toward a MABE-inspired spreadsheet workspace.

Where practical, provide:

- Central spreadsheet display.
- Spreadsheet category selector.
- Input and Results categories.
- Search and filtering.
- Selected entity information.
- Appropriate spreadsheet operation toolbar.
- Optional synchronized model preview.
- Scenario selector for result tables.
- Member selector for station results.
- Clear project and analysis revision information.

Reuse the existing validated Model Editor and result spreadsheet services.

Do not unnecessarily rewrite working table models.

Keep existing dialogs available where they remain useful, especially for detailed editing and validation.

Do not create two independent editable copies of project data.

If full embedding would introduce significant regression risk, preserve the working dialog architecture temporarily and document the remaining integration limitation.

Functional spreadsheet access is mandatory regardless of presentation architecture.

## 10. Improve spreadsheet operations

For supported editable input tables, provide appropriate operations such as:

- Add.
- Edit.
- Insert.
- Duplicate.
- Delete.
- Delete selected rows.
- Copy.
- Copy with headers.
- Paste.
- Select all.
- Search.
- Filter.
- Sort.
- Find and replace.
- Resize columns.
- Export CSV.
- Graphically select or inspect the corresponding entity.

Only expose operations supported by the existing validated data model.

Result spreadsheets must remain read-only.

Use proper numerical sorting for numeric identifiers and values.

For example, node identifiers must sort numerically as 1, 2, 3, …, 99, 100, rather than as strings.

Preserve stable entity identifiers when sorting and filtering.

Do not confuse visual row numbers with actual node or member identifiers.

Improve column sizing, header readability, horizontal scrolling, vertical scrolling, and full-value tooltips.

Preserve full numerical precision in the underlying data and exports.

Use configurable or appropriate display precision without modifying stored values.

Validate bulk edits before committing them. Invalid operations must not partially modify project data.

## 11. Improve Model Explorer

Provide a professional, compact, searchable hierarchical explorer.

Include supported categories for:

- Project.
- Geometry.
- Nodes.
- Members.
- Supports.
- Materials.
- Sections.
- Loading.
- Analysis.
- Results.
- Reports and material take-off when available.

Display actual record counts.

Prevent unnecessary truncation of category names and counts.

Improve tree expansion, collapse, scrolling, and selection behavior.

Avoid unexpectedly scrolling the explorer away from its parent categories without a convenient way to navigate back.

Support docked, floating, hidden, and restored states.

Provide a reliable Reset Workspace Layout command.

Use the previously requested MABE-inspired arrangement of Properties on the left and Explorer on the right as the proposed default, while allowing users to reposition both panels.

Do not sacrifice central viewport space to oversized default dock widths.

## 12. Improve the Properties panel

Replace excessively wrapped monospaced text presentation with a structured property inspector where practical.

Organize information into expandable groups.

### For selected nodes

- Node identifier.
- Global coordinates and units.
- Support conditions.
- Connected members.
- Available current displacement and reaction results.

### For selected members

- Member identifier.
- I and J nodes.
- Member length.
- Member type.
- Material.
- Section.
- Cross-sectional properties.
- Local axes.
- Applicable release conditions.
- Torsion convention and limitations.
- Selected result scenario.
- Current internal force information.
- Academic assessment status.

Clearly distinguish editable fields from read-only calculated information.

Use existing validated editing workflows for editable properties.

Retain Copy Detail.

Prevent awkward line breaks in identifiers, units, material names, and assessment statuses.

For multiple selections, display the actual selection count and common or mixed properties where supported.

## 13. Synchronize entity selection

Verify synchronization between:

- Model Explorer.
- Properties.
- Model viewport.
- Loads viewport where applicable.
- Input spreadsheets.
- Result spreadsheets.
- Selected member dropdown.
- Member result inspection.
- Quick Find.

Selecting a member in one supported location must identify the same member in other applicable views.

Use stable node and member identifiers.

Prevent recursive signal loops, duplicate events, stale selections, and incorrect selections after sorting or filtering.

Clear invalid selections after deletion or project switching.

Ensure that selected entities remain visibly distinguishable from unselected geometry.

Do not alter the analytical model when merely selecting or highlighting an entity.

## 14. Correct the central viewport layout

The original model viewport was too vertically compressed.

The bridge sometimes occupied only a small fraction of the available area, while at other times parts of the model were clipped.

Investigate:

- Qt layout stretch factors.
- Widget minimum and maximum sizes.
- Figure canvas dimensions.
- Matplotlib axes positioning.
- OpenGL viewport dimensions.
- Aspect-ratio calculations.
- Camera distance and target.
- Orthographic projection bounds.
- Perspective projection.
- Near and far clipping planes.
- Resize handling.
- Fit-to-model calculations.
- Dock visibility and ribbon expansion.

Make the viewport the dominant visual element of the Model and Loads workspaces.

Remove unnecessary blank margins and redundant toolbar rows.

Ensure that viewport controls do not overlap or cover the model.

Preserve the user's camera during ordinary redraws, result changes, and settings updates.

## 15. Correct zoom extents and model fitting

Implement or correct reliable fit-to-model behavior.

Zoom Extents must display the entire visible structural model with appropriate margins.

The bridge must not be excessively small or partially clipped after fitting.

Account for:

- Actual model bounds.
- Current viewing orientation.
- Viewport aspect ratio.
- Orthographic or perspective projection.
- Visible geometry.
- Applicable load and result overlays.
- Window resizing.
- Expanded or collapsed panels.

Do not distort physical model proportions to fill the screen.

When the user intentionally zooms into a local region, clipping outside the viewport is expected. Do not automatically reset intentional zooming.

Distinguish intentional camera navigation from incorrect automatic fitting.

## 16. Correct Model Editor preview proportions and axes

The original Model Editor preview appeared disproportionately scaled relative to the actual bridge geometry.

Investigate its aspect ratio and coordinate convention.

The main application uses global X longitudinal, Y vertical, and Z transverse.

The observed editor preview labels Y as transverse and Z as vertical.

Verify the existing CSV-to-analysis coordinate transformation.

Either present the editor using the same display convention as the main viewer or clearly identify the source-coordinate convention and transformation.

Do not change the stored geometry or solver coordinates merely to make the labels consistent.

Preserve actual relative physical dimensions in the preview.

If a deliberately exaggerated visualization mode exists, label it explicitly and keep it separate from true-scale display.

## 17. Correct viewport text and legends

The original Loads screenshots showed overlapping titles, descriptive text, legends, and axis labels.

Separate these elements properly.

Use:

- A compact load or result scenario heading.
- A readable description area outside the plotting region where appropriate.
- A compact legend.
- Clearly identified units.
- Readable global axes.
- Appropriate tick spacing.
- Nonoverlapping critical-value labels.

Avoid placing long explanatory paragraphs directly over the model.

Use wrapping or expandable information panels for lengthy load descriptions.

Prevent clipping when rotating, resizing, or switching load cases.

Maintain readability at different display scaling settings.

## 18. Improve OpenGL renderer parity

Continue the previously authorized OpenGL renderer improvements when Phase 8 is authorized.

Audit the actual capabilities of Matplotlib and OpenGL individually.

Create or update a renderer parity matrix identifying:

- Feature.
- Matplotlib implementation.
- OpenGL implementation.
- Shared settings.
- Current verification status.
- Remaining limitations.

OpenGL must support the applicable functions available in Matplotlib.

Do not remove Matplotlib.

The renderer selector must contain Matplotlib and OpenGL only, consistent with the previously authorized removal of the PyVista option.

Preserve compatibility with previously saved renderer preferences.

If an obsolete PyVista preference is encountered, migrate it safely to an available renderer.

## 19. OpenGL display requirements

Implement and verify applicable support for:

- Wireframe geometry.
- Shaded member geometry.
- Material-like steel-tone rendering.
- Assigned member colors.
- Material-based coloring.
- Section-based coloring.
- Member-type coloring.
- Transparency.
- Node markers.
- Support symbols.
- Applicable member release symbols.
- Member and node identifiers.
- Independent labeling and color coding.
- Member visibility.
- Grid visibility.
- Global axes visibility.
- Readable axis labels.
- Background color.
- Selected entity highlighting.
- End pullback where supported.
- Orthographic projection.
- Perspective projection.

Use actual section geometry where sufficient verified geometric properties exist.

Where exact section geometry is unavailable, use a clearly identified schematic representation.

Do not fabricate section dimensions or modify analytical section properties for visual purposes.

Shading should improve visual depth and member distinction without requiring unnecessary texture mapping.

## 20. Improve model colors and visibility

The original full-bridge wireframe often appeared as a dense black silhouette.

Improve readability through appropriate:

- Default member line widths.
- Member-type or section color coding.
- Neutral steel-tone rendered appearance.
- Background contrast.
- Transparency.
- Selection highlighting.
- Visibility filters.
- Zoom-dependent label density.
- Grid contrast.

Preserve the existing user-configurable color options.

Do not hard-code one color scheme that overrides user preferences.

Provide legends for color-coded analytical displays.

Do not use design utilization colors unless valid numerical utilization values actually exist.

## 21. OpenGL navigation and camera behavior

Make OpenGL interaction consistent with Matplotlib wherever applicable.

Verify:

- Mouse rotation.
- Middle-button panning.
- Shift-drag panning.
- Wheel zoom.
- Supported pinch zoom.
- Zoom extents.
- Zoom box.
- Reset camera.
- Double-click fit.
- Isometric view.
- XY, XZ, and YZ views.
- Opposite viewing directions.
- Orthographic and perspective switching.
- Camera preservation during redraw.
- Camera preservation during resize.
- Camera preservation during load-case changes.
- Camera preservation during result-mode changes.

Correct inconsistent rotation direction and sensitivity.

Preserve existing keyboard shortcuts:

- Q for Rotate.
- W for Pan.
- R for Run Analysis.
- E for Expand Viewer where implemented.
- F11 for Fullscreen.
- F1 for supported controls or help.

Avoid triggering shortcuts while users are entering spreadsheet values or editing text.

## 22. OpenGL node and member picking

Implement or correct accurate node and member selection.

Inspect the actual coordinate systems used by:

- Qt mouse events.
- Logical widget pixels.
- Physical framebuffer pixels.
- Device pixel ratio.
- Projection matrices.
- Viewport dimensions.
- Screen-space picking.

Do not blindly multiply mouse coordinates by display scaling when the event and picking viewport already use the same logical coordinate system.

Use the correct transformation for the actual implementation.

Test node and member selection at:

- 100% scaling.
- 125% scaling.
- 150% scaling.
- 200% scaling.

Verify picking after rotation, pan, zoom, resizing, projection changes, and renderer switching.

Include selection tests for overlapping geometry where practical.

Ensure selected identifiers correspond to the actual clicked entity.

## 23. OpenGL default renderer

After OpenGL passes the required functional and rendering verification, make it the default renderer for:

- Loads workspace.
- Model workspace.

Retain Matplotlib as an available renderer.

Respect explicit user renderer preferences.

Provide a safe fallback to Matplotlib if OpenGL initialization fails or is unavailable.

Display the actual active renderer in the status information.

Do not silently claim OpenGL is active when Matplotlib is being used.

Do not make an incomplete or unstable OpenGL implementation the default merely to satisfy the requested preference.

## 24. Improve load visualization

Verify all nine original basic load cases individually:

- C1 Bridge Self-Weight.
- C2 Deck Dead Load.
- C3 Railway Live Load.
- C4 Point Load.
- C5 Wind X.
- C6 Wind Z.
- C7 Seismic X.
- C8 Seismic Z.
- C9 Temperature.

Also verify supported user-defined loads and combinations.

Display actual applied load data rather than decorative arrows.

Preserve the existing load definitions and calculation values.

Ensure appropriate:

- Load locations.
- Load directions.
- Arrowheads.
- Category colors.
- Load magnitudes.
- Units.
- Arrow scaling.
- Legend information.
- Point-load representation.
- Distributed-load representation.
- Nodal force representation.
- Nodal moment representation.
- Thermal load identification.

Distinguish equivalent analytical thermal actions from externally applied mechanical loads.

Provide adjustable arrow size and appropriate display density.

Prevent load arrows from turning the entire bridge into an unreadable solid shape.

Use the same underlying load information in both renderers.

Changing display scale or visibility must not change analytical load magnitudes.

## 25. Improve Model View Settings

Preserve the existing General, Members, and Loads tabs.

### General

Retain and verify:

- Renderer.
- Show Grid.
- Show Nodes.
- Show Global Axes.
- Projection.
- Fit view when geometry changes.
- Background color.

### Members

Retain and verify:

- Members On.
- Labeling.
- Label Location.
- Wireframe.
- Rendered.
- End Pullback.
- Percent of Length.
- Color Coding.
- Transparency.
- Pin Symbols.
- Applicable rigid-offset display.
- Show Node Numbers.
- Show Member Numbers.

Unsupported rigid offsets or releases must not be fabricated. Clearly disable unsupported display options where appropriate.

### Loads

Retain and verify:

- Show Load Arrows.
- Load source or scenario selection.
- Show Reaction Arrows.
- Arrow Scale.
- Category-based coloring.
- Category color selection.

Verify that applicable settings affect both Matplotlib and OpenGL.

Preserve Preview, Apply, Cancel, and Set as Default.

Preview must not permanently commit changes.

Cancel must restore the previous settings.

Apply must update the intended settings.

Set as Default must persist the appropriate display preferences.

## 26. Improve Results View Settings

Expand the existing Results View Settings toward the previously supplied MABE reference while retaining all working controls.

Provide organized sections or tabs for:

- Scenario selection.
- Member results.
- Reactions.
- Deflections where applicable.
- Result display settings.

Retain all six internal force components:

- Axial N.
- Shear Vy.
- Shear Vz.
- Torsion T.
- Moment My.
- Moment Mz.

Provide applicable controls for:

- Force diagram visibility.
- Critical magnitudes.
- Decimal places.
- Diagram size.
- Diagram transparency.
- Member labeling.
- Label location.
- Independent color coding.
- Reaction component visibility.
- Reaction arrow size.
- Deformation display scale.

Preserve the existing positive-red and negative-blue force diagram convention unless the user explicitly changes it.

Clearly identify local and global axes.

Preserve Preview, Apply, Cancel, and Set as Default behavior.

## 27. Improve internal force diagrams

The original full-bridge force diagrams were difficult to interpret because of model density, overlapping labels, and limited viewport space.

Improve the presentation of all six force components.

Use actual recovered station results.

Preserve:

- Signed internal forces.
- Local member axes.
- Station locations.
- Point-load discontinuities.
- Governing scenario information.
- Units.
- Compatible simultaneous force states.

Provide readable diagram strips or equivalent supported representations along the member geometry.

Distinguish positive and negative values clearly.

Avoid displaying excessive labels across the entire bridge.

Provide selected-member and critical-member labeling modes.

Allow inspection of individual members without requiring the user to interpret thousands of overlapping diagrams.

Do not calculate new forces merely for visualization when verified results are already available.

## 28. Improve reaction and deformation displays

Provide independent display controls for available global reaction components:

- Fx.
- Fy.
- Fz.
- Mx.
- My.
- Mz.

Use appropriate force and moment units.

Clearly distinguish translational reactions from reaction moments.

Provide readable reaction arrows and symbols.

For deformation visualization, retain the undeformed reference geometry and identify the selected scenario and deformation scale.

Do not represent an envelope assembled from incompatible scenarios as one physical deformed shape.

Preserve stale-result protections.

## 29. Improve Validation workspace

The original Validation workspace displayed only a small portion of the load-case and benchmark tables.

Correct its vertical layout.

Ensure:

- Load-case validation table can display multiple rows simultaneously.
- All nine original cases remain accessible.
- Benchmark table can display all three benchmark categories.
- Filter and sort controls remain functional.
- Export CSV remains functional.
- Copy remains functional.
- Re-run Benchmarks remains functional.
- Diaphragm information remains visible.
- Full numerical values are accessible.
- Scrollbars operate correctly.

Use sensible splitter sizing or scrollable content.

Do not change benchmark calculations or tolerances simply to improve appearance.

The visible PASS status establishes only the applicable implemented checks, not physical validation or regulatory compliance of the real bridge.

## 30. Improve Results workspace

The original Results workspace had compressed support reaction tables, member force tables, and partially visible diagrams.

Improve layout using appropriate stretch factors, splitters, tabs, or scrollable sections.

Ensure readable access to:

- Current result scenario.
- Support reactions.
- Maximum member forces.
- Selected member.
- Member end forces.
- Internal force diagrams.
- Result envelopes.
- Calculation report export.
- Academic steel assessment.
- Result CSV export.

Allow columns to expand or provide full-value tooltips.

Ensure plots are not cut off at the bottom of the workspace.

Provide a convenient expanded member result view.

Preserve the underlying numerical results.

## 31. Detailed member report integration

Continue the authorized Phase 9 member-detail requirements without prematurely duplicating existing functions.

Provide a detailed member report containing:

- Member identifier.
- I and J nodes.
- Member length.
- Material.
- Section.
- Local axes.
- Selected scenario or envelope scope.
- Local transverse deflections Dy and Dz where supported.
- Axial N.
- Shear Vy.
- Shear Vz.
- Torsion T.
- Moment My.
- Moment Mz.
- Signed extrema.
- Governing station.
- Governing scenario.
- Applicable limitations.

Provide previous and next member navigation.

Use actual station results and existing envelope services.

Clearly distinguish sampled deflection extrema from exact analytical extrema.

Include appropriate report export and integration with the full calculation report under the authorized reporting phase.

Do not fabricate capacity checks, utilization values, or code compliance.

## 32. Material take-off integration

Continue the authorized material take-off requirements using the actual model database.

Provide supported quantities including:

- Material.
- Section.
- Member type.
- Piece count.
- Total member length.
- Volume where available.
- Mass where available.
- Weight.

Calculate quantities consistently from the actual analytical member inventory and documented material and section properties.

Clearly identify provisional quantities and assumptions.

Cross-check totals against the existing model inventory and applicable self-weight calculations.

Do not double-count members or include decorative geometry as analytical steel quantities.

## 33. Academic assessment limitations

Preserve the previously established Phase 6 limitations.

Numerical steel resistance and utilization remain unavailable until the required instructor-approved reference, verified material and section properties, applicable member lengths, restraint details, connection details, and resistance factors are available.

Do not invent:

- Design capacities.
- Demand-capacity ratios.
- Code compliance.
- Passing design checks.
- Governing design clauses.
- Missing connection properties.
- Verified resistance factors.

Display unavailable calculations clearly and consistently.

Do not present the academic bridge model as a verified real-world structural design.

## 34. Performance and responsiveness

Improve interface responsiveness without unnecessary architectural changes.

Investigate expensive operations caused by:

- Repeated table population.
- Repeated geometry reconstruction.
- Unnecessary renderer recreation.
- Repeated figure redraws.
- Recursive selection signals.
- Repeated result extraction.
- Excessive label rendering.
- Unnecessary full-model calculations.
- Frequent camera resets.

Reuse existing caches and background workers where appropriate.

Preserve analysis revision tracking and stale-result protection.

Measure representative before-and-after performance rather than claiming improvements without evidence.

Ensure that spreadsheet switching, filtering, selection, renderer switching, and load-case switching remain responsive.

## 35. Verification of actual functionality

Perform native Windows GUI verification, not solely static inspection or offscreen tests.

Test each affected workflow individually.

At minimum, verify:

1. Application launch.
2. Original bridge loading.
3. All eight ribbon tabs.
4. Every supported spreadsheet command.
5. Nodes, Members, Supports, Materials, and Sections table population.
6. Numeric sorting.
7. Filtering and selection.
8. Valid and invalid spreadsheet edits on disposable projects.
9. Model Explorer synchronization.
10. Properties synchronization.
11. Dock movement and restoration.
12. Ribbon collapse and expansion.
13. All five existing workspaces.
14. Model and Loads viewport expansion.
15. Zoom extents.
16. Standard views.
17. Orthographic and perspective projection.
18. Matplotlib and OpenGL switching.
19. Node and member picking.
20. All nine original load-case visualizations.
21. All six member force components.
22. Reaction display.
23. Deformation display.
24. Settings Preview, Apply, Cancel, and Set as Default.
25. Results table readability.
26. Validation table readability.
27. Member report access where implemented.
28. CSV and existing PDF exports.
29. Project save and reopen.
30. Analysis revision and stale-result behavior.
31. Clean application shutdown.

Test representative screen sizes and Windows DPI scaling levels.

Distinguish automated native GUI verification from actual human manual testing.

Perform these checks under their appropriate authorized phases and reuse applicable existing verification evidence.

## 36. Numerical regression protection

Preserve all previously accepted numerical verification evidence.

Review whether the current changes affect the solver, model data, load calculations, result recovery, or numerical export services.

If those components are unchanged, retain applicable prior verification evidence and perform focused regression checks.

If analytical components are changed, rerun the affected numerical verification suites.

Verify that interface and rendering operations do not modify structural results.

Do not repeatedly run expensive unrelated verification suites without a technical reason.

Do not reduce essential numerical verification merely to meet the deadline.

## 37. Screenshot acceptance requirements

Capture actual screenshots from the updated application.

Include representative screenshots of:

- Complete application layout.
- All eight ribbon tabs.
- Loads workspace.
- Validation workspace.
- Combinations workspace.
- Results workspace.
- Model workspace.
- Nodes spreadsheet.
- Members spreadsheet.
- Supports spreadsheet.
- Materials spreadsheet.
- Sections spreadsheet.
- Loading spreadsheets.
- Result spreadsheets.
- Model Explorer.
- Properties.
- Model View Settings.
- Results View Settings.
- Matplotlib full-bridge view.
- OpenGL full-bridge view.
- OpenGL rendered view.
- Load visualization.
- Force diagrams.
- Selected member inspection.
- Expanded viewport.
- Material take-off and detailed member report when implemented.

Visually inspect the screenshots.

Do not accept screenshots that show overlapping text, inaccessible commands, clipped tables, unreadable properties, or incorrect automatic model fitting.

Do not use mockups as implementation evidence.

## 38. Documentation and development tracking

Update the existing project records rather than creating unnecessary duplicate documentation.

Maintain:

- DEVELOPMENT_PROGRESS.md
- MASTER_AGENDA.md
- TASK_TRACKER.md
- VERIFICATION.md
- CHANGELOG.md
- RENDERER_REQUIREMENTS.md
- UI_FUNCTION_MIGRATION_MAP.md
- SCREENSHOT_DEFECT_REGISTER.md

Record:

- User-reported defects.
- Confirmed root causes.
- Actual files changed.
- Implemented corrections.
- Existing functions preserved.
- Spreadsheet accessibility results.
- Renderer parity results.
- Native GUI verification.
- Numerical regression results.
- Remaining limitations.
- Human manual verification requirements.

Save this consolidated instruction in the appropriate existing phase-instructions directory.

Do not mark an item complete merely because a button, dialog, or setting exists.

## 39. Implementation priority and deadline

Follow this priority order within the authorized implementation phases.

### Priority 0 — Functional blockers

- Inaccessible Members and other spreadsheets.
- Broken command connections.
- Incorrect data population.
- Incorrect entity selection.
- Application crashes.
- Stale or incorrect result presentation.
- Project data integrity problems.

### Priority 1 — Essential usability

- Viewport sizing and fit.
- Validation and Results workspace clipping.
- Spreadsheet readability.
- Properties readability.
- Docking and layout restoration.
- Overlapping titles and labels.
- Functional icon organization.

### Priority 2 — Renderer completion

- OpenGL functional parity.
- Picking accuracy.
- Camera behavior.
- Rendering quality.
- Load and result overlays.
- Verified OpenGL default and Matplotlib fallback.

### Priority 3 — Remaining authorized deliverables

- Detailed member reports.
- Material take-off.
- Calculation report improvements.
- Vector drawings.
- A1 presentation poster.
- User manual.
- Installation instructions.
- Final integration and packaging.

Do not spend excessive time on cosmetic details while functional blockers or professor-required deliverables remain incomplete.

Continue from the actual completed phase state. Do not restart previously completed work.

## 40. Git and cumulative package requirements

Preserve existing verified commits and recoverable checkpoints.

Inspect the current branch before deciding whether another branch is necessary.

Do not unnecessarily create competing development branches.

Commit completed and verified corrections locally.

Do not push or merge without explicit authorization.

Ensure that all implemented improvements are included in the cumulative source files.

When producing the next verified package, include:

- All application source files.
- All required model data.
- Nested model-data directories.
- Local icon assets.
- Required dependencies.
- Launch scripts.
- Tests.
- Documentation.
- Verification records.
- Applicable reports and drawings.
- Actual verification screenshots.

Exclude unnecessary caches, temporary files, virtual environments, and unrelated user-generated outputs.

Verify archive integrity and provide its SHA-256 checksum.

If acceptance requirements remain incomplete, identify the package as partial rather than verified.

## 41. Required completion report

After implementing the authorized corrections, provide a concise but complete report containing applicable:

1. Starting branch and commit.
2. Current branch and final commit.
3. Confirmed root causes of spreadsheet accessibility problems.
4. Spreadsheet commands corrected.
5. Spreadsheet verification matrix.
6. Interface layout improvements.
7. Viewport fitting corrections.
8. Icon improvements.
9. Properties and Explorer improvements.
10. Coordinate convention verification.
11. Renderer parity matrix.
12. OpenGL default status.
13. Matplotlib fallback status.
14. Load visualization verification.
15. Result visualization verification.
16. Selection and high-DPI verification.
17. Native Windows GUI verification.
18. Numerical regression verification.
19. Tests passed, failed, and not executed.
20. Files changed and reasons.
21. Actual screenshot paths.
22. Remaining defects and limitations.
23. Updated phase status.
24. Package path and checksum, if produced.
25. Recommended next authorized implementation task.

Clearly distinguish implemented, automatically verified, manually verified, partially implemented, and blocked features.

## 42. Final instruction

When the respective implementation phase is authorized, proceed with actual implementation.

Do not stop after presenting an audit or proposed solution.

Resolve confirmed defects directly in the repository, integrate the improvements, perform appropriate verification, and preserve all previously working functions.

The objective is a complete, reliable, professional academic structural analysis application inspired by MABE's organization and usability, without compromising existing numerical correctness or introducing unsupported engineering claims.

Prioritize functional completeness, verified results, usability, and the December 2 deadline.

Do not unnecessarily alter any working function unless absolutely necessary.

---

# END OF 42-SECTION MASTER CORRECTIVE REQUIREMENTS

## Reference receipt confirmation

This document is reference only.

Do not execute all 42 sections as a single implementation task.

Confirm:

1. All 42 numbered sections were received.
2. The complete document was preserved in the specified project documentation file.
3. Requirements already completed during Phase 7 will not be unnecessarily repeated.
4. Remaining screenshot issues will be tracked in the existing screenshot defect register.
5. Renderer-specific requirements will be preserved for Phase 8.
6. Member reporting and material take-off requirements will be preserved for Phase 9.
7. Reporting and drawing requirements will be preserved for Phase 10.
8. Final documentation and packaging requirements will be preserved for Phases 11 and 12.
9. The latest authorized Phase 7 instructions remain authoritative.
10. No subsequent phase will begin without explicit authorization.

Preserve the current branch, verified checkpoints, existing user-generated files, and previously verified numerical functionality.

Acknowledge receipt and preservation of this reference before proceeding with the separately authorized Phase 7 final closeout.