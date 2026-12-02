# Independent benchmark results

Run from the checkout with `.\.venv\Scripts\python.exe -B solver_benchmarks.py --csv verification\PHASE_2_BENCHMARK_RESULTS.csv`. The PDF uses these CSV rows, with a reproducible renderer in render_phase_2_benchmarks.py. The PDF is two pages and includes idealized support/load diagrams. Both rendered pages were visually reviewed.

The synthetic beam uses E=200e6 kPa, G=80e6 kPa, A=0.02 m², Iy=6e-5 m⁴, Iz=1.2e-4 m⁴, unless a benchmark supplies other values. Beam length is 4 m. The simply supported benchmark restrains both transverse translations at both ends, plus one axial translation and one torsional rotation. The cantilever root is fully restrained. Transverse benchmarks apply a 10 kN force, 3 kN/m line load, or 6 kN.m tip moment according to the case. Directions, signs, and individual responses are keyed in the runner and CSV.

| Family | Independent reference |
|---|---|
| Simple span, both principal planes | P/2 or wL/2 reactions, PL/4 or wL²/8 midspan moment, PL³/(48EI) or 5wL⁴/(384EI) midspan deflection, symmetry and end shear. |
| Cantilever, both principal planes | PL³/(3EI), PL²/(2EI), ML²/(2EI), ML/EI, wL⁴/(8EI), wL³/(6EI), and exact root force/moment balances. |
| Fixed-base portal | 5 m bay and 3 m columns. Two 8 kN downward joint loads or one 12 kN lateral force. Independent dense planar assembly uses separately integrated Hermite curvature, planar coordinate transformations and an independent displacement solve. It compares translations, rotations, reactions and member actions. |
| Axial | PL/EA for signed 25 kN tip loads, differing A/E, 4–7 m spans and reversed connectivity. Root force and signed local tension are compared. This is first-order compression. |
| Torsion | TL/(GJ), end moments ±T. Circle radius 0.08 m, J=pi*r⁴/2. Solid ellipse semiaxes 0.12 and 0.06 m, J=pi*a³*b³/(a²+b²). Signed torques of 12 kN.m, 3 and 5 m lengths, and varied G. |
| Thermal | ±35°C, alpha 12e-6/°C. Free movement alpha*dT*L and zero axial force, or restrained N=-EA*alpha*dT. |

All 548 response checks passed. Errors and actual values are recorded in the CSV. The absolute tolerances are 1e-11 m/rad and 1e-8 kN/kN.m with relative 1e-9. These values exceed observed roundoff for the small, well-posed systems while remaining tight enough to reject sign, unit, stiffness and axis mistakes. Relative error is omitted for reference values within absolute tolerance of zero. No instructor-approved engineering tolerances are asserted.

Cantilever refinement used 1, 2, 4 and 8 elements. The simple span used 2, 4 and 8 so midspan was an explicit node. Compatible Euler-Bernoulli interpolation and consistent loading reproduced the targeted nodal responses at every mesh size. This is an implementation check, with no independent claim about bridge mesh or idealization adequacy.
