# Torsional convention investigation

For the frame element, torque equals GJ/L times relative twist. The section table stores J in m⁴; Phase 1 preserved the legacy Iy+Iz for the original bridge. That sum is the polar second moment, equal to Saint-Venant J for a solid circular section and generally inappropriate as a torsional property for built-up noncircular sections. All 14 catalog sections are assumed built-up steel with unavailable verified dimensions. The Phase 0.5 source and original export establish provenance within this project. They do not substantiate the catalog values as measured or derived historical bridge properties.

`element_stiffness_global` chooses the section basis. The solver recovers torsional nodal rotations and local signed end torques. Catalog J is exported separately. The GUI has no dedicated torsional constant or station torsion display. The circular and solid-ellipse benchmarks verified TL/(GJ), support and end torques using independent closed-form constants.

Run verification/compare_torsion_phase_2.py to reproduce the isolated experiment. Only the in-memory torsion policy changes; neither CSVs nor bridge output files are written.

```text
Experimental comparison only; standard 9 cases + 26 combinations.
Section | shape | Iy | Iz | Iy+Iz | catalog J | J/legacy | percent | source | status
MAIN_TOWER_LEG | assumed built-up steel | 0.8 | 0.8 | 1.6 | 1 | 0.625 | -37.5% | Phase 0.5 solver be6ccce; original_exports/section_properties.csv | PROVISIONAL_ACADEMIC
PIER | assumed built-up steel | 2 | 2 | 4 | 3 | 0.75 | -25% | Phase 0.5 solver be6ccce; original_exports/section_properties.csv | PROVISIONAL_ACADEMIC
UPPER_CHORD | assumed built-up steel | 0.3 | 0.3 | 0.6 | 0.4 | 0.666667 | -33.33% | Phase 0.5 solver be6ccce; original_exports/section_properties.csv | PROVISIONAL_ACADEMIC
LOWER_CHORD | assumed built-up steel | 0.25 | 0.25 | 0.5 | 0.35 | 0.7 | -30% | Phase 0.5 solver be6ccce; original_exports/section_properties.csv | PROVISIONAL_ACADEMIC
MAIN_DIAGONAL | assumed built-up steel | 0.05 | 0.05 | 0.1 | 0.08 | 0.8 | -20% | Phase 0.5 solver be6ccce; original_exports/section_properties.csv | PROVISIONAL_ACADEMIC
MAIN_POST | assumed built-up steel | 0.1 | 0.1 | 0.2 | 0.15 | 0.75 | -25% | Phase 0.5 solver be6ccce; original_exports/section_properties.csv | PROVISIONAL_ACADEMIC
DECK_CHORD | assumed built-up steel | 0.02 | 0.02 | 0.04 | 0.03 | 0.75 | -25% | Phase 0.5 solver be6ccce; original_exports/section_properties.csv | PROVISIONAL_ACADEMIC
DECK_WEB | assumed built-up steel | 0.005 | 0.005 | 0.01 | 0.008 | 0.8 | -20% | Phase 0.5 solver be6ccce; original_exports/section_properties.csv | PROVISIONAL_ACADEMIC
DECK_POST | assumed built-up steel | 0.005 | 0.005 | 0.01 | 0.008 | 0.8 | -20% | Phase 0.5 solver be6ccce; original_exports/section_properties.csv | PROVISIONAL_ACADEMIC
FLOOR_BEAM | assumed built-up steel | 0.01 | 0.01 | 0.02 | 0.015 | 0.75 | -25% | Phase 0.5 solver be6ccce; original_exports/section_properties.csv | PROVISIONAL_ACADEMIC
DECK_PLAN_BRACE | assumed built-up steel | 0.002 | 0.002 | 0.004 | 0.003 | 0.75 | -25% | Phase 0.5 solver be6ccce; original_exports/section_properties.csv | PROVISIONAL_ACADEMIC
BOTTOM_TRANSVERSE | assumed built-up steel | 0.01 | 0.01 | 0.02 | 0.015 | 0.75 | -25% | Phase 0.5 solver be6ccce; original_exports/section_properties.csv | PROVISIONAL_ACADEMIC
TOP_TRANSVERSE | assumed built-up steel | 0.01 | 0.01 | 0.02 | 0.015 | 0.75 | -25% | Phase 0.5 solver be6ccce; original_exports/section_properties.csv | PROVISIONAL_ACADEMIC
TOP_LATERAL | assumed built-up steel | 0.004 | 0.004 | 0.008 | 0.006 | 0.75 | -25% | Phase 0.5 solver be6ccce; original_exports/section_properties.csv | PROVISIONAL_ACADEMIC
Legacy:
Condition estimate=345136.345; force residual=2.61608058e-08 kN; moment residual=1.75779098e-05 kN.m
Catalog J (experimental):
Condition estimate=356520.652; force residual=1.44388643e-08 kN; moment residual=1.03911372e-05 kN.m
translations m | max change 0.072809076 at combination 8, 694, component 3 | legacy peak 2.43294776 at combination 8, 673, component 3 | catalog peak 2.50164009 at combination 8, 673, component 3
rotations rad | max change 0.00177235126 at combination 8, 785, component 1 | legacy peak 0.0458272983 at case 8, 128, component 1 | catalog peak 0.0472292088 at case 8, 128, component 1
axial kN | max change 717.395051 at combination 8, M1589, component 1 | legacy peak 69959.2782 at combination 1, M1877, component 1 | catalog peak 69962.6081 at combination 1, M1877, component 1
shear kN | max change 175.46529 at combination 8, M1445, component 2 | legacy peak 16804.1017 at combination 8, M1877, component 2 | catalog peak 16824.7195 at combination 8, M1877, component 2
bending kN.m | max change 2686.15844 at combination 8, M1874, component 2 | legacy peak 117628.712 at combination 8, M1877, component 3 | catalog peak 117773.036 at combination 8, M1877, component 3
torsion kN.m | max change 3159.04767 at combination 8, M1576, component 1 | legacy peak 14430.9279 at combination 8, M1577, component 2 | catalog peak 11329.9962 at combination 8, M1577, component 2
support reactions kN | max change 557.56567 at combination 8, 728, component 1 | legacy peak 69959.2782 at combination 1, 860, component 2 | catalog peak 69962.6081 at combination 1, 860, component 2
```

Component numbers are one-based within each displayed subset. End actions retain i/j order. Lower numerical residuals cannot establish better property provenance. Retain the original academic default pending verified section geometry or independently derived J values and explicit approval. A subsequent change should update the supported section rows and rebaseline the bridge comparison and report assumptions. This engineering decision is the Phase 2 acceptance blocker.
