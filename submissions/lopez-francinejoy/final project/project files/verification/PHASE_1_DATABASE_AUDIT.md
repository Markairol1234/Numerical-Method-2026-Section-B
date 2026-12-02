# Phase 1 pre-implementation database audit

Source checkpoint: be6ccce45ed5da592924d10ad0b66a2d4b0f7066.
Verified all-refs bundle: C:/Projects/Forth_Bridge_Phase1_Preimplementation.bundle.
SHA-256: 13d911bc7dd5084e0f91559a037fa86e9ecced6576937ebdc1309437c9ced6ec.

- nodes.csv supplies 861 conceptual points. Core maps file (x,y,z) to analytical (x,z,y); six-DOF full vectors use consecutive node IDs.
- members.csv supplies 2,008 incidences and groups; both reference columns were UNASSIGNED. No orientation/release columns were present in this baseline. Core implements the existing orientation rules and has an empty release map.
- supports.csv listed 16 locations as TBD. Every baseline tuple is (1,1,1,0,0,0). Solver already applies six restraint flags to the DOF map; recovery was limited to force components.
- The 14 original export rows match baseline A, Iy, Iz, J and member counts exactly. No physical member dimensions were present. The stiffness routine uses the legacy polar sum Ix + Iy; catalog J is distinct and cannot replace that default without changing results.
- BridgeSteel baseline is nominal ASTM A709: E=200000 MPa, G=76923 MPa, nu=0.30, Fy=345 MPa, Fu=450 MPa, unit weight=77 kN/m3, alpha=12 microstrain/degC. The old thermal load description incorrectly says 11.7; the solver uses 12. The numerical property is authoritative.
- Core member properties feed stiffness, mass/weight, thermal loads and member force recovery. GUI color/labels/utilization and report exports also indexed sections/materials by group. bridge_render consumes resolved geometry/attributes provided by GUI. bridge_results delegates member-force recovery to the solver.
- model_editor contains file writers and in-memory geometry validation; there was no integrated project switch or property editing dialog. Its node writer exported the analytical axis order without reversing the CSV transform. Historical output CSVs and calculation report were inspected; generated outputs are preserved.
