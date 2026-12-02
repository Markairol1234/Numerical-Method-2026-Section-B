# Phase 1 model database

The academic Forth Bridge application loads a complete project snapshot when it opens. It reports the first critical CSV error with file and record context and stops model loading. Legacy fallback messages are noncritical and appear in the GUI status bar. The shipped values are provisional academic assumptions.

## Files and units

| File | Fields and interpretation |
|---|---|
| nodes.csv | Positive, unique, consecutive node IDs. File coordinates x_m, y_m, z_m are in metres. The solver uses (x, z, y); exported node edits reverse that transform. Geometry status is retained. |
| members.csv | Unique member_id, start_node, end_node, group, section_id, material_id. Each incidence must reference existing nodes and have nonzero length. Individual section and material references are required for the modern schema. Existing group and geometry fields remain intact. |
| supports.csv | Unique node_id, flags UX, UY, UZ, RX, RY, RZ, status, notes. Flags are 0 or 1 in solver axes. Each row restrains at least one DOF, and the model requires at least one free DOF. The existing 16 locations retain (1,1,1,0,0,0). |
| sections.csv | section_id, name, shape_classification, area_m2, Iy_m4, Iz_m4, J_m4, torsion_basis, source, verification_status, notes. Required stiffness values are finite and positive. Physical dimensions, section moduli, warping constants and mass per metre were unavailable. |
| materials.csv | material_id, name, designation, E_MPa, G_MPa, poisson_ratio, Fy_MPa, Fu_MPa, unit_weight_kN_m3, alpha_micro_per_C, source, verification_status, notes. E, G, strengths and unit weight are positive and Fu is at least Fy. Poisson's ratio may be blank and otherwise must lie between -1 and 0.5. Thermal expansion is required for this model's thermal loads. |
| visual_context.csv | Finite endpoint coordinates in the same CSV convention. These are display overlays. |

## Baseline provenance

The 14 section entries match the Phase 0.5 source and historical section export. BridgeSteel preserves nominal ASTM A709 values of E 200,000 MPa, G 76,923 MPa, Fy 345 MPa, Fu 450 MPa, Poisson's ratio 0.30, unit weight 77 kN/m³ and thermal expansion 12 microstrain/°C. E and G retain their independently entered values.

Catalog J and polar Iy + Iz are separate. The migrated sections use legacy_polar for stiffness, preserving the original solver calculation and multiplication order. Catalog J is displayed and exported as a separate property. A custom section can explicitly use catalog_J when its independent J value is justified. Changing the migrated default torsion basis requires separate engineering approval.

## Editing and reopening

1. For experiments, copy all six CSVs to a new directory and use **Model Data → Open Database Folder**. The CLI equivalent is `python bridge_app.py --model-data DIRECTORY`. For solver and standalone reporting scripts, set `FORTH_BRIDGE_MODEL_DATA` before starting Python. Use a separate interpreter for each project.
2. Select a member in Model and use **Model Data → Assign Selected Member**. The selectors list valid catalog IDs. The editor validates the complete candidate first, then saves the member CSV atomically and requests a fresh window.
3. Edit support flags or catalog properties in the copied CSVs, then use **Reopen Current Database**. Reopening creates fresh solver caches and clears results. If the open snapshot changes, analysis and result export are blocked pending reopen. Existing results are marked stale. Support symbols identify locations; the selected-node details show exact restraints and provenance. Projects with rotational restraints show support moments in the Results table. The report generator writes a supplementary support-moment CSV for these projects.
4. Run the edited project again and compare the intended changes. Keep the original baseline, historical exports, and completed verification records intact.

The legacy opener recognizes the original 16 TBD support rows and the verified baseline catalogs when both catalog files are absent. It resolves absent or UNASSIGNED member references in memory via the original group maps for legacy projects only. Explicit invalid references and incomplete catalog pairs are rejected. Merely opening a legacy project never rewrites it.

The default analysis workflow retains 26 executed combinations and all 30 definitions. The existing standalone report generator has its own explicit scenario set. This phase does not add springs, settlement, an in-place multi-project solver, or a spreadsheet editor.


## Phase 2 verification

An explicit nonempty release value is rejected because analytical member end releases are unsupported. See verification/PHASE_2_TORSION_AUDIT.md for the isolated catalog-J experiment. The original academic legacy_polar basis is preserved while property provenance is unresolved.


## Phase 2.5 closeout

The authorized academic default remains legacy_polar. See TORSIONAL_MODELING_ASSUMPTION.md for the effective property, provenance and evidence needed for a future change. Existing J_m4 catalog columns retain their meaning. Supplementary exports carry effective values, basis and verification status.
