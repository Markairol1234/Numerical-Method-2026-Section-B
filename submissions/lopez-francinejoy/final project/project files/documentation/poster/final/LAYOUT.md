# STRUX Forth Bridge A1 landscape layout

The poster is one 841 × 594 mm landscape sheet. The PDF retains vector text
and linework where the source is vector. The PNG uses 300 DPI and measures
9,933 × 7,015 pixels.

| Region | Content |
| --- | --- |
| Kombu banner | STRUX horizontal lockup, project title, team, institution, course and academic credit |
| Wide upper panel | Shaded architectural perspective with red steel, stonework and an illustrative waterfront |
| Upper right inset | Isometric structural centerlines from the same reference model |
| Summary strip | Model length, node and member totals, and passing equilibrium checks |
| Lower left | Annotated elevation and plan, model extents and supported workflows |
| Lower middle | Euler–Bernoulli method, applied loads, C1 deformation and M1 bending moment and shear |
| Lower right | C1 equilibrium, findings, independent displacement benchmark evidence and academic scope |
| Footer | Geometry, section, support and assessment limitations, with the report and validation references |

The generator checks the bundled model input hashes and archived figure
hashes against the accepted Group 4B evidence. It replays C1 shear and checks
the resulting minimum against the recorded value. The two presentations use
separate projections of the same reference model. The architectural context is display only.
Verified physical section dimensions are unavailable.
The earlier bundled layout is preserved in `../previous-layout/`.

To regenerate both formats from the project root, run
`.venv\Scripts\python.exe -B documentation\poster\generate_poster.py`.
An existing directory may be passed as the first argument. In STRUX,
**Commands > Publication > A1 Academic Poster** opens or exports the
prepared reference-model files as PDF or PNG.
