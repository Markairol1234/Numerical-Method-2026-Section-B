# Torsional decision and property flow

Approved decision: preserve legacy_polar in the academic bridge. The 14 migrated catalog J values are 20% to 37.5% below the effective legacy values. The generated PHASE_2_5_TORSIONAL_PROPERTIES.csv contains IDs, names, shape assumptions, both inertias, polar sum, catalog and effective J, ratios, percentages, units, sources, and status.

model_database validates the section catalog and member references. bridge_core.member_section_id selects the assigned catalog entry. resolve_torsion validates and distinguishes the polar, catalog, and effective values and includes source and status. The original metric conversion order is retained. The per-member element cache includes resolved torsion metadata and applies the effective value in the local GJ/L block. Global assembly transforms that block and accumulates it with the other members. FrameModel snapshots the active section convention and rejects a configuration change before reusing a factorization.

Nodal rotations and member end torque follow the assembled model. End-force recovery uses the same effective stiffness. Station torsion remains unavailable. GUI and PDF labels and the companion metadata CSV all use the same resolver or the analysis snapshot. Reports preserve the existing catalog J_m4 column.

The Phase 2 experimental output records a maximum 0.072809076 m change in a translation component and 3159.04767 kN·m change in member end torque. The input policy swap was in memory, so these remain experimental results and did not become the default. Phase 2.5 repeated the isolation on a synthetic member: switching the basis without clearing the cache gave the independently expected twist, prevented reusing the old model under the changed policy, and reproduced the original displacement exactly after restoration. No full-bridge experimental rerun was needed. Loading a different project uses a separate solver process and its validated tables.

Physical evidence and the approval gate for future changes are listed in documentation/TORSIONAL_MODELING_ASSUMPTION.md.
