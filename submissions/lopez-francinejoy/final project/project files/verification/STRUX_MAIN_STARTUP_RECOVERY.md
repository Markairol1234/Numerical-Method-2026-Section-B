# STRUX main startup recovery

Restored bridge_core.py, bridge_reports.py, gl_viewer.py and test_bridge.py
from 46696ab on top of 7aed717. Windows Qt opened SolverApp and solved
9 cases and 26 combinations. Using the isolated Windows Python,
python -B -m unittest test_bridge test_phase_12_5_summary
test_phase_12_5_inspection -q passed 143 tests. The model data and
historical outputs were preserved.
