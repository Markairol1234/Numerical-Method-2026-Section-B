# Coordinate and transformation verification

The tests cover global X, Y, and Z, an arbitrary 3D chord, a chord nearly parallel to the global Y reference, reversed incidences, and a 27-degree roll. Basis rows are unit, orthogonal and right-handed with determinant +1. T maps global displacements and rotations to local DOFs. Tᵀ maps local forces and moments to global actions. K_global = Tᵀ K_local T conserves strain energy and virtual work.

Tests compare stiffness actions and strain energy, verify independent axial response with reversed and inclined incidence, and compare both in-plane axes of a portal using its independently integrated element matrices. Zero-length and nonfinite orientation are rejected. Model CSV and default orientation assumptions were preserved.
