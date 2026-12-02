# Phase 2 solver formulation audit

Reference branch phase-1-database at f39eebf8a825ad5042e50ea31445591cae577832. Phase 1 ZIP bytes, integrity, interpreter and package versions were verified before branching. The all-refs recovery bundle is C:/Projects/Forth_Bridge_Phase2_Preimplementation.bundle.

| Source | Formulation or interface |
|---|---|
| model_database.load_database | Validates six model tables, preserves per-member section/material assignments, and maps CSV (x,y,z) to solver (x,z,y). Solver X is longitudinal, Y vertical, Z transverse. |
| bridge_core.local_axes, _rotation_matrix, _embed | Local x follows i to j. Global Y is the reference except near parallelism, when global Z is used. Cross products define a right-handed basis. The optional beta angle is an internal orientation API. The bridge does not specify per-member beta values in CSV. |
| _frame_stiffness_local, element_stiffness_global | Two-node prismatic linear elastic Euler-Bernoulli space frame, small displacement and rotation, six DOFs per node. No transverse shear deformation, warping, geometric stiffness, yielding, nonlinear contact, or buckling analysis. This is a frame element with bending, axial and torsion stiffness. |
| build_dof_map, FrameModel.assemble_stiffness | Order DX,DY,DZ,RX,RY,RZ at each end. Corresponding actions Fx,Fy,Fz,Mx,My,Mz. Positive moments/rotations follow the right-hand rule. Displacements are m, rotations rad, forces kN, moments kN.m, modulus kPa, A m², inertias m⁴. Restrained DOFs are removed. Sparse COO contributions accumulate into CSR. |
| equivalent_nodal_forces_distributed, equivalent_nodal_forces_point, self_weight_force, thermal_load_vector | Linear axial interpolation and cubic bending interpolation give consistent element loads. Distributed and point vectors use global direction input and local shape functions. Thermal loads use EA alpha dT with a self-equilibrating axial pair. |
| FrameModel._constraint_matrix, _reduced_system_cached | Optional ideal diaphragm relations are condensed as TᵀKT and TᵀF. The shipped model has no such constraints. SciPy SuperLU factors the reduced sparse matrix once per unchanged model. |
| solve_case, solve_combination, _compute_reactions | Supports act through K_full u - f_full at restrained DOFs, after removing ideal diaphragm actions where present. Combination vectors are signed linear sums. A full equivalent nodal vector keeps loads on restrained DOFs and applied couples. |
| bridge_reports._member_end_forces, bridge_results.station_forces_for_member | End forces are k_local d_local minus equivalent member loads. Station actions use a cut free body, including the point-force jump and its moment arm. Station torsion is still unavailable; recovered end torque is available. |
| model_editor, bridge_app, bridge_render | Editing validates and refreshes a project snapshot. GUI colors and details use active member assignments. Renderer geometry does not affect stiffness. |
| bridge_reports, forth_bridge_calculation_report | Reports use active model actions. Default generated scenario results use 9 cases and 26 combinations. Factors retain all 30 definitions. |

End releases have no analytical implementation: RELEASES is empty in the baseline. Nonempty release data now raises a diagnostic. A future formulation needs per-member released DOFs, consistent stiffness/load condensation and force recovery plus mechanism tests. Springs and settlement remain out of scope.

Confirmed defects: point loads were omitted from standalone station actions; the combination cache depended only on ID; optional diaphragm constraint rows could disagree with the sorted eliminated equations; failed GUI runs could display old results as current; the standalone generator used all 30 definitions as scenarios. These were corrected and tested. The bridge torsion convention is a physical modeling decision separate from those defects.
