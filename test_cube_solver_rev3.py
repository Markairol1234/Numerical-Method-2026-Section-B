"""
Automated tests for Cube Solver Rev. 3 (engine) and its dashboard contract.

Run from the folder that holds the scripts:
    python -m unittest test_cube_solver_rev3 -v
    (or: python -m pytest test_cube_solver_rev3.py -v   if pytest is installed)

Needs numpy, matplotlib, openpyxl.  The dashboard-contract test is skipped if
cube_solver_dashboard.py is not in the same folder.  No PyQt6 is needed here.
"""
import contextlib
import copy
import io
import math
import re
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import matplotlib

matplotlib.use("Agg")
import numpy as np
from matplotlib.figure import Figure
from openpyxl import load_workbook

import cube_solver_rev3 as core


def make_ax():
    fig = Figure(figsize=(6, 5))
    return fig, fig.add_subplot(111, projection="3d")


class ProjectInformation(unittest.TestCase):
    def test_fields_and_default_inputs(self):
        self.assertIn("Model name", core.PROJECT_FIELDS)
        self.assertIn("Company", core.PROJECT_FIELDS)
        self.assertIn("Designer", core.PROJECT_FIELDS)
        self.assertIsNone(core.default_inputs().project)          # attribute exists, "not set"

    def test_workbook_roundtrip_with_project(self):
        us = core.UNIT_SYSTEMS["Metric"]
        proj = {k: f"value of {k}" for k in core.PROJECT_FIELDS}
        proj["Project notes"] = ""                                  # an empty field must survive too
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "m.xlsx"
            model = core.build_model()
            core.export_workbook(model, us, path, proj)
            self.assertEqual(core.verify_workbook(model, us, path, proj), [])
            inputs, us2 = core.read_inputs_workbook(path)
            self.assertEqual(inputs.project, proj)
            self.assertEqual(us2.name, "Metric")

    def test_verify_detects_project_mismatch(self):
        us = core.UNIT_SYSTEMS["Metric"]
        a = {k: "A" for k in core.PROJECT_FIELDS}
        b = dict(a, Designer="B")
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "m.xlsx"
            model = core.build_model()
            core.export_workbook(model, us, path, a)
            errs = core.verify_workbook(model, us, path, b)
            self.assertTrue(any("Designer" in e for e in errs))

    def test_old_workbook_without_project_sheet_still_opens(self):
        us = core.UNIT_SYSTEMS["Imperial"]
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "old.xlsx"
            core.export_workbook(core.build_model(), us, path)
            wb = load_workbook(path)
            del wb["Project"]
            wb.save(path)
            inputs, us2 = core.read_inputs_workbook(path)
            self.assertEqual(inputs.project, {k: "" for k in core.PROJECT_FIELDS})
            self.assertEqual(us2.name, "Imperial")

    def test_existing_sheets_unchanged_metric_and_imperial(self):
        for name, us in core.UNIT_SYSTEMS.items():
            with tempfile.TemporaryDirectory() as d:
                path = Path(d) / "m.xlsx"
                model = core.build_model()
                core.export_workbook(model, us, path)                # old 3-argument call still works
                self.assertEqual(core.verify_workbook(model, us, path), [], name)
                inputs, _ = core.read_inputs_workbook(path)
                m2 = core.build_model(inputs=inputs)
                self.assertEqual(sorted(m2.nodes), sorted(model.nodes))
                for nid, n in model.nodes.items():
                    self.assertTrue(np.allclose(n.xyz, m2.nodes[nid].xyz, atol=1e-9), name)
                for mid, m in model.members.items():
                    self.assertEqual((m.i, m.j, m.section_id), (m2.members[mid].i, m2.members[mid].j, m2.members[mid].section_id))
                    self.assertEqual(m.releases, m2.members[mid].releases)


class Layers(unittest.TestCase):
    def test_default_layers(self):
        full, loads = core.default_layers("full"), core.default_layers("loads")
        self.assertEqual(set(full), set(core.LAYER_NAMES))
        self.assertEqual(set(loads), set(core.LAYER_NAMES))
        self.assertEqual(len(core.LAYER_NAMES), 11)
        self.assertTrue(full["local_axes"] and full["releases"] and full["dof_labels"])
        self.assertFalse(full["diaphragm"] or full["loads"])
        self.assertTrue(loads["diaphragm"] and loads["loads"])
        self.assertFalse(loads["local_axes"] or loads["releases"] or loads["dof_labels"])

    def test_layers_change_the_drawing(self):
        model, us = core.build_model(), core.UNIT_SYSTEMS["Metric"]
        _, ax_all = make_ax()
        core.draw_page(ax_all, model, us, ("structure", None))
        _, ax_none = make_ax()
        off = {k: False for k in core.LAYER_NAMES}
        core.draw_page(ax_none, model, us, ("structure", None), layers=off)
        self.assertGreater(len(ax_all.lines) + len(ax_all.collections), len(ax_none.lines) + len(ax_none.collections))
        self.assertEqual(len(ax_none.lines), 0)
        self.assertEqual(len(ax_none.texts), 0)
        _, ax_nomem = make_ax()
        core.draw_page(ax_nomem, model, us, ("structure", None), layers=dict(core.default_layers("full"), members=False))
        self.assertLess(len(ax_nomem.lines), len(ax_all.lines))

    def test_diaphragm_layer_only_draws_when_on(self):
        model, us = core.build_model(), core.UNIT_SYSTEMS["Metric"]
        _, a_on = make_ax()
        core.draw_page(a_on, model, us, ("case", 5))
        _, a_off = make_ax()
        core.draw_page(a_off, model, us, ("case", 5), layers=dict(core.default_layers("loads"), diaphragm=False))
        self.assertGreater(len(a_on.lines), len(a_off.lines))


class DrawPage(unittest.TestCase):
    def test_every_page_both_unit_systems(self):
        for name, us in core.UNIT_SYSTEMS.items():
            model = core.build_model()
            for page in core.page_list(model):
                _, ax = make_ax()
                title, lines, glyphs = core.draw_page(ax, model, us, page, True, True, None)
                self.assertTrue(title, (name, page))
                self.assertTrue(lines and all(isinstance(x, str) for x in lines), (name, page))
                self.assertEqual(len(glyphs), len(core.page_glyphs(model, page)))
                self.assertGreater(len(ax.lines), 0)

    def test_draw_page_is_repeatable(self):
        model, us = core.build_model(), core.UNIT_SYSTEMS["Metric"]
        _, ax = make_ax()
        core.draw_page(ax, model, us, ("case", 2))
        n1 = (len(ax.lines), len(ax.texts))
        core.draw_page(ax, model, us, ("case", 2))                 # ax.clear() inside: no accumulation
        self.assertEqual(n1, (len(ax.lines), len(ax.texts)))

    def test_legend_reports_equilibrium_and_scope(self):
        model, us = core.build_model(), core.UNIT_SYSTEMS["Metric"]
        text = "\n".join(core.page_legend_lines(model, us, ("case", 5)))
        self.assertIn("WIND X", text)
        self.assertIn("Force equilibrium error", text)
        self.assertIn("no structural response", text.lower())
        combo = "\n".join(core.page_legend_lines(model, us, ("combo", 1)))
        self.assertIn("NOT verified", combo)

    def test_page_filenames_unique(self):
        model = core.build_model()
        names = [core.page_filename(p) for p in core.page_list(model)]
        self.assertEqual(len(names), len(set(names)))
        self.assertTrue(all(n.endswith(".png") for n in names))


class PngExport(unittest.TestCase):
    def test_png_written_and_backend_untouched(self):
        model, us = core.build_model(), core.UNIT_SYSTEMS["Metric"]
        matplotlib.use("pdf", force=True)
        before = matplotlib.get_backend()
        try:
            with tempfile.TemporaryDirectory() as d:
                for page in (("structure", None), ("case", 1), ("combo", 1)):
                    out = Path(d) / core.page_filename(page)
                    core.render_page_png(model, us, page, str(out), True, True, None)
                    self.assertTrue(out.exists())
                    self.assertEqual(out.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
                    self.assertGreater(out.stat().st_size, 5000)
            self.assertEqual(matplotlib.get_backend().lower(), before.lower())
        finally:
            matplotlib.use("Agg", force=True)


class Report(unittest.TestCase):
    def test_report_contents(self):
        model = core.build_model()
        proj = {k: "" for k in core.PROJECT_FIELDS}
        proj.update({"Model name": "Cube 6 m", "Designer": "Tester"})
        for name, us in core.UNIT_SYSTEMS.items():
            text = core.build_report(model, us, "44 of 48 tests passed", proj)
            for must in ("PROJECT INFORMATION", "Cube 6 m", "Tester", us.description, "SUPPORTS", "MEMBERS", "SECTIONS",
                         "MATERIALS", "LOAD CASES", "LOAD COMBINATIONS", "MODEL CHECKS", "44 of 48 tests passed",
                         "ASSUMPTIONS AND WARNINGS", "SCOPE LIMITATION", "UNVERIFIED"):
                self.assertIn(must, text, (name, must))
            for c in model.load_cases.values():
                self.assertIn(c.name, text)
            self.assertIn(us.label("length"), text)

    def test_report_defaults(self):
        text = core.build_report(core.build_model(), core.UNIT_SYSTEMS["Metric"])
        self.assertIn("not run", text)


class SelfTestsAndCli(unittest.TestCase):
    def test_summary_line_for_dashboard(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ok = core.run_self_tests()
        self.assertTrue(ok)
        self.assertTrue(any("tests passed" in ln for ln in buf.getvalue().splitlines()))

    def test_verify_loads_uses_input_workbook_and_project(self):
        us = core.UNIT_SYSTEMS["Metric"]
        proj = {k: "" for k in core.PROJECT_FIELDS}
        proj["Model name"] = "Edited cube"
        with tempfile.TemporaryDirectory() as d:
            src, out = Path(d) / "edited.xlsx", Path(d) / "out"
            core.export_workbook(core.build_model(), us, src, proj)
            wb = load_workbook(src)
            ws = wb["Beta Angles"]
            self.assertEqual(ws["A2"].value, 1)
            ws["C2"] = 30.0                                          # edit beta of member 1
            wb.save(src)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = core.main(["--verify-loads", "--input", str(src), "--outdir", str(out)])
            self.assertEqual(rc, 0, buf.getvalue())
            wb2 = load_workbook(out / "cube_solver_rev3_Metric.xlsx")
            self.assertEqual(wb2["Beta Angles"]["C2"].value, 30.0)    # edited model was used, not the default cube
            got = {r[0]: r[1] for r in wb2["Project"].iter_rows(min_row=2, max_col=2, values_only=True)}
            self.assertEqual(got["Model name"], "Edited cube")
            self.assertTrue((out / "cube_solver_rev3_report.txt").exists())
            self.assertEqual(len(list((out / "rev3_images").glob("*.png"))), len(core.page_list(core.build_model())))


class Benchmarks(unittest.TestCase):
    """Independent hand-calculation checks of the existing load machinery (not new features)."""

    def test_fixed_end_uniform_load(self):
        L, w = 5.0, 12.0
        f = core.fe_uniform_local(L, (0.0, -w, 0.0))
        self.assertAlmostEqual(f[1], -w * L / 2)
        self.assertAlmostEqual(f[5], -w * L ** 2 / 12)
        self.assertAlmostEqual(f[11], w * L ** 2 / 12)

    def test_fixed_end_midspan_point_load(self):
        L, P = 6.0, 20.0
        f = core.fe_point_local(L, 0.5, (0.0, -P, 0.0))
        self.assertAlmostEqual(f[1], -P / 2)
        self.assertAlmostEqual(f[7], -P / 2)
        self.assertAlmostEqual(f[5], -P * L / 8)
        self.assertAlmostEqual(f[11], P * L / 8)

    def test_gravity_total_equals_weight_and_equilibrium(self):
        model = core.build_model()
        for c in model.load_cases.values():
            v = core.validate_case(model, c)
            self.assertLess(v["force_error"], 1e-6, c.name)
            self.assertLess(v["moment_error"], 1e-6, c.name)
        c2 = model.load_cases[2]                                    # 5 kN/m on 4 roof beams of 6 m
        self.assertAlmostEqual(core.validate_case(model, c2)["computed"], 5000.0 * 24.0, places=6)

    def test_unit_conversions_exact(self):
        self.assertAlmostEqual(core.to_internal(1.0, "kip", "force"), 4448.2216152605, places=6)
        self.assertAlmostEqual(core.to_internal(10.0, "kN/m", "lineload"), 10000.0)
        with self.assertRaises(ValueError):
            core.to_internal(5.0, "kN", "lineload")


class DashboardContract(unittest.TestCase):
    """Every core.<name> the dashboard reads must exist in the engine (this is what was broken before)."""

    def test_names_used_by_dashboard_exist(self):
        path = HERE / "cube_solver_dashboard.py"
        if not path.exists():
            self.skipTest("cube_solver_dashboard.py not beside the tests")
        src = path.read_text(encoding="utf-8")
        names = set(re.findall(r"\bcore\.([A-Za-z_]\w*)", src))
        missing = sorted(n for n in names if not hasattr(core, n))
        self.assertEqual(missing, [], f"dashboard uses engine names that do not exist: {missing}")

    def test_signatures_used_by_dashboard(self):
        model, us = core.build_model(), core.UNIT_SYSTEMS["Metric"]
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "x.xlsx"
            proj = {k: "" for k in core.PROJECT_FIELDS}
            core.export_workbook(model, us, path, proj)                 # (model, us, path, project)
            self.assertEqual(core.verify_workbook(model, us, path, proj), [])
        text = core.build_report(model, us, "not run", proj)            # (model, us, tests_summary, project)
        self.assertIsInstance(text, str)
        _, ax = make_ax()
        out = core.draw_page(ax, model, us, ("structure", None), True, True, core.default_layers("full"))
        self.assertEqual(len(out), 3)

    def test_session_style_sequence(self):
        """Same call sequence Session uses: fresh inputs + project, deep copy, rebuild, save, reload."""
        inp = core.default_inputs()
        inp.sections, inp.materials = core.default_section_library(), core.default_material_library()
        inp.project = {k: "" for k in core.PROJECT_FIELDS}
        inp.project["Model name"] = "Cube 6 m"
        snap = copy.deepcopy(inp)
        model = core.build_model(snap, snap.sections, snap.materials)
        us = core.UNIT_SYSTEMS["Metric"]
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "s.xlsx"
            core.export_workbook(model, us, path, snap.project)
            loaded, _ = core.read_inputs_workbook(path)
            self.assertFalse(loaded.project is None or not loaded.project)   # the check Session.load_workbook makes
            self.assertEqual(loaded.project["Model name"], "Cube 6 m")
            core.build_model(loaded, loaded.sections, loaded.materials)


if __name__ == "__main__":
    unittest.main(verbosity=2)
