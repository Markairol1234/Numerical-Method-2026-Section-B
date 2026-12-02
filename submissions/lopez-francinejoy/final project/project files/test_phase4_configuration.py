"""Independent resultants, project persistence and combination selection checks."""
from copy import deepcopy
import json
import os
import subprocess
import sys
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

import bridge_core as core
from load_audit import case_resultants, write_project_load_exports
from project_workspace import ProjectWorkspace, project_settings


def configuration():
    member, i, _ = core.MEMBERS[0]
    return {
        "manual_cases": [{"id": 100, "name": "Signed statics", "loads": [
            {"kind": "nodal_force", "direction": "Y-", "target": i, "value": 11},
            {"kind": "nodal_moment", "direction": "X+", "target": i, "value": 4},
            {"kind": "member_point", "direction": "Z-", "target": member,
             "value": 7, "position": 0.25},
            {"kind": "member_uniform", "direction": "Z+", "target": member, "value": 3},
        ]}],
        "user_combinations": [{"id": 101, "name": "Reverse", "factors": {"100": -2}}],
        "execute_combination_ids": [101],
    }


class TestProjectLoadConfiguration(unittest.TestCase):
    def test_independent_resultant_and_signed_response(self):
        model, _, _, results, executed = core.run_rev3_workflow(
            load_configuration=configuration()
        )
        self.assertEqual([case.id for case in model.load_cases], [*range(1, 10), 100])
        self.assertEqual([combo.id for combo, *_ in executed], [101])
        self.assertEqual(len(model.defined_combinations), 31)
        _, i, j = core.MEMBERS[0]
        start, end = np.array(core.NODES[i]), np.array(core.NODES[j])
        length = np.linalg.norm(end - start)
        force = np.array([0, -11, 3 * length - 7])
        moment = (np.array([4, 0, 0]) + np.cross(start, [0, -11, 0])
                  + np.cross(start + (end - start) / 4, [0, 0, -7])
                  + np.cross((start + end) / 2, [0, 0, 3 * length]))
        row = case_resultants(model, model.load_cases[-1])
        for prefix in ("physical_", "equivalent_"):
            actual = [row[prefix + key] for key in
                      ("Fx_kN", "Fy_kN", "Fz_kN", "Mx_kNm", "My_kNm", "Mz_kNm")]
            np.testing.assert_allclose(actual, np.r_[force, moment], atol=1e-8)
        combo = executed[0][0]
        _, solution = model.solve_combination(combo)
        np.testing.assert_allclose(solution, -2 * results[-1].displacements,
                                   rtol=1e-10, atol=1e-11)
        combo.factors[100] = 0.5
        _, solution = model.solve_combination(combo)
        np.testing.assert_allclose(solution, 0.5 * results[-1].displacements,
                                   rtol=1e-10, atol=1e-11)
        with TemporaryDirectory() as temp:
            write_project_load_exports(temp, model, {101})
            self.assertIn("Manual", (Path(temp) / "applied_loads.csv").read_text())
            self.assertIn("101,Reverse,User,100,0.5,True,True",
                          (Path(temp) / "combination_execution.csv").read_text())

    def test_save_reopen_edit_delete_and_isolate(self):
        original = ProjectWorkspace.open(core.DATA_DIR)
        cfg = configuration()
        original.set_load_configuration(cfg)
        with TemporaryDirectory() as temp:
            target = Path(temp) / "copy"
            original.save(target)
            reopened = ProjectWorkspace.open(target)
            self.assertEqual(reopened.settings["manual_cases"], cfg["manual_cases"])
            self.assertEqual(reopened.settings["execute_combination_ids"], [101])
            updated = deepcopy(cfg)
            updated["manual_cases"][0]["loads"][0]["value"] = 25
            updated["manual_cases"][0]["loads"].pop()
            updated["user_combinations"] = []
            updated["execute_combination_ids"] = []
            reopened.set_load_configuration(updated)
            reopened.save()
            self.assertEqual(project_settings(target)["manual_cases"], updated["manual_cases"])
            self.assertEqual(project_settings(target)["user_combinations"], [])
        self.assertNotIn("manual_cases", project_settings(core.DATA_DIR))

    def test_invalid_loads_cannot_replace_project_configuration(self):
        workspace = ProjectWorkspace.open(core.DATA_DIR)
        for key, invalid in (("target", -1), ("value", float("nan")), ("direction", "LOCAL")):
            cfg = configuration()
            cfg["manual_cases"][0]["loads"][0][key] = invalid
            with self.subTest(key=key), self.assertRaises(ValueError):
                workspace.set_load_configuration(cfg)
        cfg = configuration()
        cfg["manual_cases"][0]["loads"].append(cfg["manual_cases"][0]["loads"][0])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            workspace.set_load_configuration(cfg)
        cfg = configuration()
        cfg["manual_cases"] = []
        with self.assertRaisesRegex(ValueError, "Unknown combination case"):
            workspace.set_load_configuration(cfg)
        self.assertFalse(workspace.dirty)

    def test_model_only_cantilever_manual_moment_and_no_inherited_cases(self):
        from test_phase_3_editor import TestProjectWorkspace

        draft = TestProjectWorkspace().draft()
        draft.set_load_configuration({
            "manual_cases": [{"id": 100, "name": "Tip moment", "loads": [
                {"kind": "nodal_moment", "direction": "Z+", "target": 30, "value": 6}
            ]}],
            "user_combinations": [{"id": 101, "name": "Reverse", "factors": {"100": -1}}],
            "execute_combination_ids": [101],
        })
        with TemporaryDirectory() as temp:
            target = draft.save(Path(temp) / "cantilever")
            code = """
import json
import bridge_core as c
m, _, _, r, combos = c.run_rev3_workflow()
case = r[0]
print(json.dumps([len(m.load_cases), len(m.defined_combinations), combos[0][0].id,
    case.displacements[m.dof_map[30, 'DY']], case.reaction_moments[10][2]]))
"""
            run = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True,
                                 env={**os.environ, "FORTH_BRIDGE_MODEL_DATA": str(target)},
                                 check=True, text=True)
        cases, combinations, selected, displacement, reaction = json.loads(run.stdout)
        self.assertEqual((cases, combinations, selected), (1, 1, 101))
        self.assertAlmostEqual(displacement, 6 * 4**2 / (2 * 200e6 * .00012), places=12)
        self.assertAlmostEqual(reaction, -6, places=12)

    def test_renderer_combination_reverses_load_arrows_and_preserves_point_position(self):
        import bridge_app

        cfg = configuration()
        cfg["manual_cases"][0]["loads"][2]["position"] = 0.23456
        model, *_ = core.run_rev3_workflow(False, load_configuration=cfg)
        with patch.object(bridge_app, "draw_load_case") as draw:
            bridge_app.render_combination(model, model.defined_combinations[-1])
        rendered = draw.call_args.args[1]
        point = rendered.point_loads[0]
        distributed = rendered.distributed_loads[0]
        self.assertEqual((point.location, point.direction, point.magnitude), (0.23456, "Z+", 14))
        self.assertEqual((distributed.direction, distributed.magnitude), ("Z-", 6))
        self.assertEqual(rendered.nodal_loads[0].mx, -8)

    def test_independent_wind_and_seismic_station_shares(self):
        model, *_ = core.run_rev3_workflow(False)
        groups = {}
        for node in core.DECK_NODE_IDS:
            groups.setdefault(round(core.NODES[node][0], 8), []).append(node)
        stations = sorted(groups)
        lengths = {}
        areas = {}
        for index, station in enumerate(stations):
            left = (stations[index - 1] + station) / 2 if index else station
            right = (station + stations[index + 1]) / 2 if index + 1 < len(stations) else station
            height = max(p[1] for p in core.NODES.values() if abs(p[0] - station) <= 1e-6)
            height -= core.ROOF_ELEVATION
            for node in groups[station]:
                lengths[node] = (right - left) / len(groups[station])
                areas[node] = lengths[node] * height
        pressure = 0.5 * 1.25 * 24.8**2 / 1000 * 1.3
        weight = -sum(case_resultants(model, case)["physical_Fy_kN"]
                      for case in model.load_cases[:2])
        scales = (pressure * sum(areas.values()) / 4, None, 0.10 * weight, 0.10 * weight)
        span = stations[-1] - stations[0]
        for case, component, total in zip(model.load_cases[4:8], ("fx", "fz", "fx", "fz"), scales):
            for load in case.nodal_loads:
                expected = (pressure * areas[load.node_id] if total is None
                            else total * lengths[load.node_id] / span)
                self.assertAlmostEqual(getattr(load, component), expected, places=9)
