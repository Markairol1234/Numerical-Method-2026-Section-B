# Structural vector drawings

Open **Drawing → Structural Drawings**. Preview one of five A3 landscape sheets and save a standalone SVG or PDF. **Save drawing set PDF** exports all five sheets with default visibility and the supplied author. The calculation report can append the same sheets.

| Sheet | Basis |
|---|---|
| S-01 | Principal longitudinal elevation, global X–Y |
| S-02 | Structural deck plan, global X–Z |
| S-03 | Full transverse projection, global Z–Y |
| S-04 | Orthographic isometric framing |
| S-05 | Representative analytical section A–A, projected into global Z–Y at one X station |

One figure generator serves each publication path. S-01 and S-02 show support-station grid bubbles, the plane reference, and the dimensioned overall X span. S-05 chooses the station with the most members in the plane and prefers the plane nearest midspan on ties. A project with no coplanar transverse lines uses the model midpoint. Solid lines are existing centerlines in the chosen plane, and circles indicate intersections from crossing members. The sheet identifies representative member and section IDs and dimensions the in-plane transverse bounds. A section ID refers to analytical property data. Physical profiles, connection detailing and fabrication sizes are unavailable.

Vertical sheets use upright pinned markers for the analytical UX/UY/UZ restraint tuple, fixed markers for all six DOFs, and a roller schematic for an unambiguous free in-plane horizontal axis. Other configurations and plan/isometric views use neutral marks with actual restraint flags in the legend. Overlapping projections can show multiple node anchors at the same page position. Existing OpenGL and Matplotlib markers assist viewport navigation. Properties supplies the actual restraint record.

Equal projected axes preserve model proportions. All outputs declare **NOT TO SCALE** because the figure fits the sheet. The title uses project metadata when present, the Forth Bridge label for the canonical bundled database, and the folder name for other metadata-free projects. Title blocks retain model revision and current analysis revision, or state that analysis is unavailable or stale. Reopen the preview if its project or analysis becomes stale. Publication checks fresh destinations and stages bytes before writing. Individual SVG and PDF exports retain the supported visibility and selection controls. Archive samples include all five SVGs and the coordinated PDF.

For the reference geometry, the sheet note retains GEO-001. S-03 projects the whole model, and S-05 describes a specific station. Optional dashed context remains separate from analytical members. The approved physical profile dimensions and a fabrication detail model are still needed for section-shape and connection drawings.
