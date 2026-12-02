# Technical defense guide

**Forth Bridge Structural Analysis Software**\
Roallos, Gene Lowelle / Lopez, Francine Joy\
Technological University of the Philippines – Manila\
Bachelor of Science in Civil Engineering · BSCE - 3D\
Numerical Method Solutions\
Professor: Mark Airol B. Escranda

Use these explanations with the [validation report](../validation/Forth_Bridge_Validation_Report.pdf),
[load model](../LOAD_MODEL.md) and [envelope definitions](../RESULT_ENVELOPES.md).
Each presenter should relate the explanation to a confirmed contribution.

| Topic | Suggested answer |
|---|---|
| Method and scope | A linear elastic 3D frame represents axial, biaxial bending and torsional response. Six nodal DOFs carry three translations and three rotations. Idealized stiffness and small-displacement superposition support quick case and combination checks. |
| Axes | Solver coordinates are X longitudinal, Y vertical and Z transverse. CSV/editor coordinates put vertical at Z. Local x points from I to J. Solver-defined transverse axes and roll are shown in Member Detail. |
| Assembly and restraints | Transform each local member stiffness to global coordinates and assemble sparse K at connected node DOFs. Apply the recorded restraint flags, then solve the reduced free-DOF system. The 16 original supports restrain translations and permit rotations in the reference academic model. |
| Loads and solution | Self-weight uses area, length and unit weight. The solver assembles signed nodal and equivalent member loads, including thermal strain where configured. The other bridge generators use provisional tributary allocation or equivalent static inputs. The apparatus solves Ku = F and recovers reactions on restrained DOFs. |
| Force recovery | Transform solved displacements to local axes and account for applied element loads. Recover signed N, Vy, Vz, T, My and Mz along the member. Preserve separate left/right limits at point-load stations. |
| Combinations and envelopes | Add supported linear responses using each configured signed factor. A scoped envelope selects signed extrema with scenario, station and side. Read the compatible state for combined interpretation. Sampled local translations express total local movement at common stations. |
| Equilibrium | Compare applied loads and reactions for force and moment about the origin and inspect residuals at joints. The bridge criteria scale with the relevant magnitude. Equilibrium alone cannot establish that the model assumptions are physically correct. |
| Independent validation | Check beam displacements, reactions and actions against analytical references. The portal comparison uses independent planar assembly. The expanded runner evaluates absolute tolerance plus 1e-9 times the absolute reference. Near-zero values use the absolute error scale. Instructor acceptance of the tolerances remains pending. |
| Regression | The accepted 23,305,785 exact comparisons across 35 scenarios measure numerical consistency with prior software. The 548 independent response checks and the three GUI benchmark summaries address idealized fixtures. |
| Persistence and stale data | Project folders contain six model CSVs and optional settings. Valid saves are recoverable. The active data path and analytical revisions distinguish projects and runs. Edits can invalidate results and block their export until reanalysis. |
| Renderers | OpenGL and Matplotlib share analytical coordinates after display-axis mapping. OpenGL shaded profiles use schematic radii. The visual context adds neither stiffness nor mass nor loads. |
| Material quantities | Sum member centerline lengths, assigned area times length, and unit weight times volume. Derive mass from weight using gravity. Compare nominal weight with the C1 input basis. These are modeled quantities. |
| Reports and drawings | Calculations use the active model and applicable executed results. The five vector sheets use actual projected member data. S-05 intersects centerlines at X = 692.600 m for the reference, while S-03 projects the whole model. Read revisions and NOT TO SCALE labels. |
| GEO-001 | Two direct connections are absent at X = 0 m, with corresponding physical-model intent unresolved. The opposite terminal has corresponding analytical members. The software preserves the actual database and the disclosure. |
| NSCP and interpretation | Wind, seismic parameters, code factors and site applicability remain provisional pending instructor approval. Physical profile sizes, bridge serviceability criteria, verified numerical resistance and utilization are unavailable. The results serve the academic frame model. |

## Before speaking

- Show numbers with case, sign, units, member or node, and station as applicable.
- Identify any precomputed example and its recorded revision.
- Explain the model limitations and connect your role to a verified evidence item.

## Walkthrough sequence

Identify the fixture, restraints and signed load. Show the local and transformed
element matrices, assembled system and free-DOF reduction. In the +10 kN
cantilever example, convert the +0.008888889 m tip displacement to +8.888889 mm.
Compare the computed value to the independent beam equation using the tolerance
listed on the row. Distinguish error from residual and state the quantity and
units each measures.

For a member whose section orientation varies, describe both local bending
axes and the selected signed extrema. Explain which verified properties,
unbraced lengths, restraint conditions and approved provisions would be needed
before computing resistance or utilization. Use the application’s “Not
evaluated” status where those prerequisites are absent.

## Reference run at a glance

The bundled bridge has 5,166 equations before restraints. Of those, 48 are
restrained and 5,118 are solved. The stored nonzero counts are 93,318 for the
5,166 × 5,166 full stiffness and 92,606 for the 5,118 × 5,118 reduced stiffness.
The default analysis executes nine basic cases and 26 of 30 defined
combinations. On C1, reduced relative backward error was approximately
8.63 × 10⁻¹⁸, force residual 1.88 × 10⁻⁹ kN, and moment residual about the model
origin 1.09 × 10⁻⁶ kN·m. These are separate checks. The exact values and units
appear in the [reference evidence](../../verification/phase12_5/Group4B-Poster-Data.json).
