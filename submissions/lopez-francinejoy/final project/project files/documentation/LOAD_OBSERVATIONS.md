# C1-C9 observations and later-phase verification

Status: pending later-phase investigation. Observations are not confirmed numerical defects.

The user manually inspected the nine load cases and identified concerns about load distribution and visualization.

Record these observations in the actual project documentation.

These are investigation requirements, not confirmed numerical defects.

### Phase 4 — Engineering load verification additions

C1 Self-weight:

- Verify gravity loading on every applicable structural member.
- Verify member weight from material unit weight, area, and length.
- Verify negative global Y direction.
- Prevent double counting.

C2 Deck dead load:

- Verify the intended deck-only application region.
- Verify tributary distribution and the declared 5 kN/m input.
- Distinguish additional permanent deck loading from structural self-weight.

C3 Railway live load:

- Verify the intended deck-only application region.
- Verify the declared 3 kN/m academic assumption.
- Document the difference between simplified railway loading and actual railway design loading.

C4 Point load:

- Determine whether the existing 20 kN total represents one concentrated load or multiple distributed concentrated loads.
- Inspect the actual application locations.
- Verify that all concentrated forces sum to the intended total.
- Distinguish nodal loads, member point loads, and distributed loads.
- Correct misleading terminology where justified.

C5 Wind X and C6 Wind Z:

- Audit the actual exposed structural components.
- Verify projected-area calculations.
- Verify longitudinal and transverse directions.
- Determine whether loads are applied directly to exposed members or through equivalent nodal distributions.
- Investigate whether deck-level concentration is justified.
- Independently verify resultant forces and resultant moments.
- Document provisional wind coefficients and assumptions.

C7 Seismic X and C8 Seismic Z:

- Audit the actual effective seismic weight.
- Verify the simplified seismic coefficient method.
- Investigate mass distribution throughout the structural system.
- Determine whether deck-level lumping is intentional and justified.
- Verify force directions, distributions, resultants, and moments.
- Distinguish seismic mass-based loading from wind pressure-based loading.

C9 Temperature:

- Verify the declared +15°C temperature change.
- Verify thermal strain and equivalent load formulations.
- Distinguish imposed thermal strain from externally applied mechanical forces.
- Verify free and restrained thermal response.
- Audit temperature input editability.
- Preserve independently verified thermal benchmarks.

All nine load cases must eventually be verified against their actual solver inputs rather than screenshots alone.

Do not fabricate NSCP compliance or alter engineering assumptions merely to improve visual appearance.

### Phase 5 — Results additions

- Verify thermal displacement, reactions, and internal forces.
- Distinguish externally applied loads from resulting member forces.
- Preserve signed force and displacement conventions.
- Ensure equivalent thermal load vectors are not confused with actual thermal restraint results.

### Phase 7 — Interface additions

- Improve load inspection and editing controls.
- Provide accessible applied-load information.
- Provide appropriate load tables and selected-member or selected-node inspection.
- Improve organization of load information without unnecessarily replacing existing working functions.

### Phase 8 — Renderer additions

Implement the following during the authorized renderer phase:

- Consistent load visualization data shared by Matplotlib and OpenGL.
- Distinct load-case colors.
- Clear load legends.
- Correct arrow directions and application locations.
- Optional load magnitude labels and units.
- Common-scale and normalized arrow scaling modes.
- Adjustable arrow density and size.
- Distinct point, nodal, and distributed load symbols.
- Dedicated thermal visualization modes.
- Separate optional equivalent thermal load vectors.
- Temperature labels and affected-member highlighting.
- Clear distinction between temperature coloring and structural failure coloring.
- Selected-member and selected-node load isolation.
- Camera preservation when switching load cases.
- Transparency and visibility controls.
- Readable global axis indicators.
- Verification of displayed loads against actual solver inputs.

Preserve all previously authorized OpenGL parity requirements.

Update:

- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `RENDERER_REQUIREMENTS.md`
- `PROJECT_REQUIREMENTS.md` where applicable

Record these additions as pending later-phase requirements.

Do not mark them implemented during Phase 3.

Phase 8 must implement OpenGL node and member mouse picking, with logical-to-framebuffer coordinate handling at 100%, 125%, 150% and 200% scaling, selection highlighting, properties/results synchronization and Matplotlib interaction parity. GLBridgeView handles pan, rotation and zoom; the existing mouse-pick callback belongs to the Matplotlib canvas. Phase 4.5 controlled Matplotlib picking passed at all four ratios.
