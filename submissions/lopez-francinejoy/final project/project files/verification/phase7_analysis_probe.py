"""Check default bridge results reached through the reorganized native UI."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import numpy as np
from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import QApplication
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bridge_core as core
from bridge_app import SolverApp

app = QApplication([])
with TemporaryDirectory() as folder:
    settings = QSettings(folder + "/layout.ini", QSettings.Format.IniFormat)
    with patch("structural_workspace.QSettings", return_value=settings):
        window = SolverApp()
    window._workspace_actions["Run Analysis"].trigger()
    assert window._analysis_state() == "current"
    assert len(window.results_by_case) == 9 and len(window.combination_analysis) == 26
    reference, _, _, cases, combinations = core.run_rev3_workflow()
    for case in cases:
        result = window.results_by_case[case.load_case_id]
        np.testing.assert_array_equal(result.displacements,case.displacements)
        for node,value in case.reactions.items():
            np.testing.assert_array_equal(result.reactions[node],value)
    for current, expected in zip(window.combination_analysis, combinations, strict=True):
        assert current[0].id==expected[0].id and current[1:]==expected[1:]
    window.ribbon.hide()
    assert window._analysis_state() == "current"
    window.param_temperature.setValue(16)
    assert window._analysis_state() == "stale"
    window._skip_project_close_prompt = True
    window.close()
print("Native Quick Access action solved 9 cases and 26 combinations; displacements, reactions and combination maxima match direct workflow exactly. Display changes preserve results; temperature edit marks them stale.")
