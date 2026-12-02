# C1-C9 load audit

| Case | Implemented load and assumptions |
| --- | --- |
| C1 | Every analytical member contributes weight density times area times length. The gravity factor defaults to -1 on global Y. |
| C2 | 5 kN/m uniformly along selected deck members. The selected member length controls the transfer. |
| C3 | 3 kN/m uniformly along the same deck selection. Whether the original stated intent was a track-wide intensity remains unverified. |
| C4 | 20 kN total spread by member length over selected member midpoints. The loads remain discrete member point applications for station-force recovery. |
| C5-C6 | Wind at the modeled deck nodes using tributary length and local height. The 24.8 m/s velocity, 1.3 coefficient and one-quarter longitudinal reduction are provisional. No exposed-member pressure calculation was verified. |
| C7-C8 | Academic horizontal base shear from Cs = 0.10 on the structural weight plus deck dead load, applied by deck-length tributaries. Site-specific seismic response remains unverified. |
| C9 | Default uniform +15 degrees Celsius, now editable. The applied thermal strain and equivalent axial pairs are distinct from the solved reactions and member force response. |

The accompanying CSV records physical and equivalent components, counts and summed line-load lengths. Total exposed surface area is undefined for the nodal transfer model. No default generator, factor, geometry or material assumption was changed.

## Observed Loads-tab behavior

- C1 arrows span the bridge because the generator acts on all 2,008 analytical members. The physical resultant is -427,546.619720 kN along Y.
- C2 and C3 look alike because both act on 590 deck members with the same Y- line-load glyphs and case-relative scale. Their summed assigned length is 8,901 m and their Y resultants are -44,505 and -26,703 kN respectively.
- C4 looks spread around the deck because the academic model distributes 20 kN over 590 actual midpoint point-load records by member length. There is neither one global 20 kN point nor a continuous UDL. Default combinations provisionally classify C4 as D.
- C5 and C6 display deck-node arrows because both generators transfer the actions to 425 deck nodes. Transverse uses station projected area (top-chord height above roof datum times tributary length). At 1.25 kg/m3 and 24.8 m/s, basic velocity pressure is 0.3844 kPa, before the 1.3 coefficient. The modeled projected area is approximately 47,636.10 m2. C6 applies +23,804.711892 kN in Z. C5 applies one quarter, +5,951.177973 kN in X, redistributed by tributary length. This surrogate does not establish actual exposed component or longitudinal wind pressure.
- C7 and C8 resemble their wind counterparts because of the same deck-node locations and direction-specific arrows. C7 and C8 use tributary length and effective weight 472,051.619720 kN times Cs = 0.10, yielding +47,205.161972 kN in each respective case. The self-weight visualization/control factor does not redefine this nominal mass basis. No dynamic, modal or site-specific response has been verified.
- C9 red member highlights show heating across all 2,008 modeled members. Blue signifies cooling. Axial arrows indicate the imposed expansion/contraction convention. The independently assembled equivalent system has near-zero net force and moment about the model origin. Actual restraint reactions and displacement come from the solve. The former are case results rather than the sum of absolute equivalent element end actions.

The resultants CSV records the six signed force and moment components and reference location. Manual comparisons and approval would be needed before revising the coursework assumptions, particularly C3 track-intensity interpretation, C4 placement, wind exposure and seismic mass placement.
