# Authorized provisional torsion for the academic bridge

Phase 2.5 authorization is recorded in phase_instructions/PHASE_2_5.md. The default bridge keeps legacy_polar. The model uses the polar sum Iy + Iz as the effective analysis J. This is a provisional academic idealization.

| Term | Meaning and units |
|---|---|
| Catalog J | The existing J_m4 supplied by sections.csv. For the original bridge these values have project provenance but no independent physical verification. |
| Polar second moment Ip | Iy + Iz in m⁴. This equals Saint-Venant J for a solid circular section, and the two values generally differ for other sections. |
| Effective analysis J | The property actually used by the solver in m⁴. legacy_polar uses the polar sum through the unchanged metric conversion. catalog_J uses the explicitly supplied section constant. |
| Torsional rigidity | G × effective J in kN·m², since G is in kPa. |
| Element torsional stiffness | G × effective J / L in kN·m per radian. The local torsional end actions are work-conjugate to rotations about the member axis. |

All 14 original sections remain provisional. The circular and solid elliptical benchmarks establish the mathematical implementation for independently known constants. The live bridge keeps its default input model, and the catalog-J experiment is sensitivity evidence only.

## Evidence required for a future change

Obtain credible original cross-section drawings or published engineering references, including shape classification, section dimensions and thicknesses. Establish section-specific Saint-Venant constants independently and document units, geometry, and derivation. Where historical properties are unavailable, any replacement academic idealization requires documented instructor approval. Missing dimensions cannot be inferred from a desired J.

A future default change needs reliable property evidence, an explicit decision, independent analytical checks in both bending planes and torsion, full-model sensitivity and equilibrium review, updated GUI/report/export disclosures, complete regression testing, and a recoverable versioned checkpoint. Physical validation of the original bridge torsional properties remains outstanding.

## User-visible records

The member detail panel shows catalog J, effective J, basis and verification status. The calculation PDF shows catalog and effective properties separately. The historical section export keeps its existing schema and catalog J_m4 meaning. Current report exports include torsional_properties.csv. A GUI results export writes a companion .torsion.csv with the section basis used by the solved model. Stations continue to mark torsional forces as unavailable; end-torque recovery remains supported.
