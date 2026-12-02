# Member force recovery

Recovery is in the member local system, whose positive x-axis points from end i to end j. Components are N, Vy, Vz, T, My and Mz. N is positive in tension. The constant station torque is minus the local end-i torque; the supported element loading includes no distributed or internal applied couples. The solver still uses the provisional effective Iy + Iz convention for the bridge. Catalog J remains separate.

Legacy station grids remain the default API behavior for the five established components. The GUI additionally evaluates roots of transverse shear for bending extrema in each interval between point loads. The existing near-left sample convention approximates the left side of a discontinuity. Station envelopes summarize the values provided, with deterministic ties by scenario ID and station order. The GUI results export includes a separate six-component station CSV.

Member translation interpolation is linear axially and cubic Hermite transversely. Chord-relative translation subtracts the straight line between displaced endpoints. Endpoint translations and a nodal tip-load cantilever analytical solution are tested. Element-interior loads need a load-dependent correction for exact internal displacement. This checkpoint exposes the interpolation API; the application deformed shape still uses the preexisting display path.

## Continuation results

The GUI asks for exact side labels, so two records can share a station coordinate. Each force jump is minus the sum of the applied local point force components. Moment arms vanish at the load and the bending moments are continuous. The original public default still yields the legacy grid used by the regression comparison.

Load-corrected translation adds particular fields for uniform and concentrated forces, then subtracts the particular field's endpoint interpolation. Axial correction uses -q*x^2/2 and -P*(x-a)+ before division by EA. Both transverse axes use q*x^4/24 and P*(x-a)+^3/6 before division by the corresponding EI. The transverse subtraction uses the same cubic basis as the nodal field and preserves endpoint slopes. Uniform thermal strain enters the solved end DOFs and requires no additional non-affine correction. The drawn curve samples the recovered field and applies the user display scale.

Station exports now carry scenario type, ID, and side. The nodal companion contains six DOFs, translation magnitude and support actions where applicable. The signed envelope reducer retains the full simultaneous component state from the governing row, with deterministic ties, and has an independent test. It is not yet connected to the full-bridge results GUI.
