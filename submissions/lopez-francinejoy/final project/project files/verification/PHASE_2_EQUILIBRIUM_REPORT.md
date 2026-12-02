# Global and joint equilibrium

Reference: solver origin in metres. Applied forces are represented by the complete equivalent nodal vector, including original nodal loads, couples, and loads on restrained DOFs. Summing support forces with those forces gives global force residuals. The moment sum uses each position cross force plus its couple. The inclined benchmark verifies M_new = M_old - offset cross F.

Joint checks use K_full u - F - R and remove the ideal diaphragm actions where applicable. This equals the sum of transformed element end actions, with their equivalent member loads already subtracted, minus the original nodal actions and support reactions. Adding equivalent member loads again to recovered end actions would double-count them.

The advisory threshold is 1e-6 absolute plus 1e-9 times the action scale. Joint force and moment checks use largest corresponding nodal action scales. A ratio above one warns and a ratio above ten rejects the solution. These are numerical checks for the academic model. All 35 scenarios passed.

```text
F norm 2.6160805771233966e-08 combination 8 joint nodes 112 456
M norm 1.7577909841484395e-05 combination 8 joint nodes 112 456
joint F 6.012748496883633e-09 case 8 joint nodes 144 700
joint M 4.220813661657728e-09 combination 8 joint nodes 112 456
backward error 1.1233110231124556e-17 combination 21 joint nodes 25 486
```

PHASE_2_EQUILIBRIUM_RESULTS.csv records signed components, norms, applied/support scales, normalized residuals, governing nodes, tolerances and statuses.
