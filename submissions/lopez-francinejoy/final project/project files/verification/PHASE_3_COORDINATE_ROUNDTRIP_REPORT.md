# Coordinate verification

The file reads and editor preview use (X longitudinal, Y transverse, Z vertical). The database maps to solver (X, Z, Y) and the node writer applies the inverse. Main Matplotlib and OpenGL display vertical values in the plot Z coordinate. Solver load and support directions are global solver axes. The solver report geometry is solver-axis data.

A temporary asymmetric node (2, -7, 11) in file coordinates cycles to (2, 11, -7) in solver coordinates. Three consecutive open/save cycles preserved the original meaning and values exactly. The regression also deletes the unreferenced node while preserving existing node IDs. The changed-project GUI probe checks a distinct transverse edit after opening in each renderer. No original bridge coordinates were edited.
