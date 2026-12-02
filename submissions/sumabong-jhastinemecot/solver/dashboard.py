"""
Cube Structural Solver Rev. 3 -- Dashboard (with Results page)
================================================================================
Keep this file beside cube_solver_rev3.py, solver_rev3.py and test_cube_solver_rev3.py

    pip install PyQt6 matplotlib numpy openpyxl
    python dashboard.py
    python dashboard.py --input cube_solver_rev3_Metric.xlsx --units imperial

What is new compared with the previous dashboard
  * New "Results" page in the sidebar: runs the linear-elastic 3D frame solver,
    shows deformed shape, support reaction arrows, member force diagrams
    (N, Vy, Vz, My, Mz, T), and three result tables (displacements, reactions,
    member forces).  Nothing in the old pages was removed.
  * New "Solve Model" action in the Tools menu and toolbar (F7).
  * The Results page degrades gracefully if solver_rev3.py is missing:
    it shows a clear message instead of crashing.

SCOPE: the solver is verified against closed-form solutions (cantilever,
simply supported beam, axial bar) and against the solved-structure equilibrium
of the default cube.  See:  python solver_rev3.py --test
"""
from __future__ import annotations

import argparse
import copy
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import cube_solver_rev3 as core
except ImportError:
    sys.exit("cube_solver_rev3.py must be in the same folder as dashboard.py")

try:
    import solver_rev3 as solver
    SOLVER_AVAILABLE = True
except ImportError:
    solver = None
    SOLVER_AVAILABLE = False

DEFAULT_SETUP = dict(core.LOAD_SETUP)
LOAD_KINDS = {"roof_dead": "lineload", "roof_live": "lineload", "center_point": "force",
              "wind_total": "force", "seismic_total": "force", "delta_T": "temperature"}
LOAD_LABELS = {"roof_dead": "LC2 Roof dead load (per metre of beam)",
               "roof_live": "LC3 Roof live load (per metre of beam)",
               "center_point": "LC4 Point load at beam centre",
               "wind_total": "LC5/LC6 Wind total (split over roof nodes)",
               "seismic_total": "LC7/LC8 Seismic total (split over roof nodes)",
               "delta_T": "LC9 Temperature change"}
NAV_ITEMS = ["Overview", "Project & Libraries", "3D Model", "Load Cases",
             "Combinations", "Data Tables", "Results", "Validation & Export", "Report"]


# ==============================================================================
# 1.  SESSION  (Qt-free application state; fully testable without a display)
# ==============================================================================
class Session:
    def __init__(self):
        self.us = core.UNIT_SYSTEMS["Metric"]
        self.path = None
        self.dirty = False
        self.build_seconds = 0.0
        self.tests_summary = "not run (Tools > Run self-tests)"
        self.undo_stack, self.redo_stack = [], []
        self.solved = {}              # case_id -> solver.AnalysisResults
        self.solve_seconds = 0.0
        self.solve_error = None
        self.reset()

    @staticmethod
    def _fresh_inputs():
        inp = core.default_inputs()
        inp.sections = core.default_section_library()
        inp.materials = core.default_material_library()
        inp.project = {k: "" for k in core.PROJECT_FIELDS}
        inp.project["Model name"] = "Cube 6 m"
        return inp

    @property
    def project(self):
        p = {k: "" for k in core.PROJECT_FIELDS}
        p.update(self.inputs.project or {})
        return p

    def _snapshot(self):
        return copy.deepcopy((self.inputs, self.setup, self.temp_members))

    def _restore(self, snap):
        self.inputs, self.setup, self.temp_members = snap

    def rebuild(self):
        t0 = time.perf_counter()
        core.LOAD_SETUP.clear()
        core.LOAD_SETUP.update(self.setup)
        core.TEMPERATURE_MEMBERS = self.temp_members
        self.model = core.build_model(self.inputs, self.inputs.sections, self.inputs.materials)
        self.build_seconds = time.perf_counter() - t0
        self.solved.clear()             # model changed: previous analysis is stale
        self.solve_error = None

    def reset(self):
        self.inputs = self._fresh_inputs()
        self.setup = dict(DEFAULT_SETUP)
        self.temp_members = None
        self.rebuild()
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.path, self.dirty = None, False

    def _commit(self, label, mutate):
        snap = self._snapshot()
        try:
            mutate()
            self.rebuild()
        except Exception:
            self._restore(snap)
            self.rebuild()
            raise
        self.undo_stack.append((label, snap))
        self.redo_stack.clear()
        self.dirty = True

    def undo(self):
        if not self.undo_stack:
            return None
        label, snap = self.undo_stack.pop()
        self.redo_stack.append((label, self._snapshot()))
        self._restore(snap)
        self.rebuild()
        self.dirty = True
        return label

    def redo(self):
        if not self.redo_stack:
            return None
        label, snap = self.redo_stack.pop()
        self.undo_stack.append((label, self._snapshot()))
        self._restore(snap)
        self.rebuild()
        self.dirty = True
        return label

    # ---- analysis -----------------------------------------------------------
    def solve_all(self):
        """Solve every load case.  Returns (n_ok, seconds, error_message_or_None)."""
        self.solved.clear()
        self.solve_error = None
        if not SOLVER_AVAILABLE:
            self.solve_error = "solver_rev3.py not found beside dashboard.py"
            return 0, 0.0, self.solve_error
        t0 = time.perf_counter()
        n_ok = 0
        try:
            for cid in sorted(self.model.load_cases):
                self.solved[cid] = solver.solve(self.model, cid)
                n_ok += 1
        except Exception as exc:
            self.solve_error = f"{type(exc).__name__}: {exc}"
        self.solve_seconds = time.perf_counter() - t0
        return n_ok, self.solve_seconds, self.solve_error

    def solve_case(self, case_id):
        if not SOLVER_AVAILABLE:
            self.solve_error = "solver_rev3.py not found beside dashboard.py"
            return None
        try:
            self.solved[case_id] = solver.solve(self.model, case_id)
            self.solve_error = None
            return self.solved[case_id]
        except Exception as exc:
            self.solve_error = f"{type(exc).__name__}: {exc}"
            return None

    def is_solved(self, case_id):
        return case_id in self.solved

    # ---- edit operations ----------------------------------------------------
    def edit_member(self, mid, section_id, material_id, beta_deg, releases):
        if section_id not in self.inputs.sections.ids():
            raise KeyError(f"Unknown section '{section_id}'")
        if material_id not in self.inputs.materials.ids():
            raise KeyError(f"Unknown material '{material_id}'")

        def mutate():
            self.inputs.assignment[mid] = (section_id, material_id)
            self.inputs.beta[mid] = float(beta_deg)
            for end in ("i", "j"):
                self.inputs.releases.pop((mid, end), None)
                if releases.get(end):
                    self.inputs.releases[(mid, end)] = tuple(sorted(releases[end]))
        self._commit(f"Edit member M{mid}", mutate)

    def assign_category(self, assignment):
        for cat, (sec, mat) in assignment.items():
            if cat not in core.CATEGORIES:
                raise KeyError(f"Unknown category '{cat}'")
            if sec not in self.inputs.sections.ids():
                raise KeyError(f"Unknown section '{sec}'")
            if mat not in self.inputs.materials.ids():
                raise KeyError(f"Unknown material '{mat}'")

        def mutate():
            for mid, cat in self.inputs.categories.items():
                if cat in assignment:
                    self.inputs.assignment[mid] = tuple(assignment[cat])
        self._commit("Assign sections by category", mutate)

    def edit_node_support(self, nid, support):
        if support is not None and support not in core.SUPPORT_TYPES:
            raise KeyError(f"Unknown support type '{support}'")

        def mutate():
            if support is None:
                self.inputs.supports.pop(nid, None)
            else:
                self.inputs.supports[nid] = support
        self._commit(f"Edit support at N{nid}", mutate)

    def edit_project(self, project):
        def mutate():
            self.inputs.project = {k: str(project.get(k, "")) for k in core.PROJECT_FIELDS}
        self._commit("Edit project information", mutate)

    def edit_load_setup(self, setup, temp_members):
        for key, (val, unit) in setup.items():
            core.to_internal(val, unit, LOAD_KINDS[key])
        if temp_members is not None:
            bad = [x for x in temp_members if x not in self.model.members]
            if bad:
                raise ValueError(f"Unknown member id(s) for temperature load: {bad}")

        def mutate():
            self.setup = dict(setup)
            self.temp_members = None if temp_members is None else tuple(sorted(temp_members))
        self._commit("Edit load setup", mutate)

    def import_aisc(self, path):
        def mutate():
            self.inputs.sections.load_aisc(path, sorted({a[0] for a in self.inputs.assignment.values()}))
        self._commit("Import AISC sections", mutate)

    def set_units(self, name):
        if name not in core.UNIT_SYSTEMS:
            raise KeyError(name)
        self.us = core.UNIT_SYSTEMS[name]

    # ---- files --------------------------------------------------------------
    def load_workbook(self, path):
        inputs, us = core.read_inputs_workbook(path)
        old = self.inputs
        self.inputs = inputs
        try:
            self.rebuild()
        except Exception:
            self.inputs = old
            self.rebuild()
            raise
        if inputs.project is None or not inputs.project:
            inputs.project = {k: "" for k in core.PROJECT_FIELDS}
        self.us = us
        self.setup, self.temp_members = dict(DEFAULT_SETUP), None
        self.rebuild()
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.path, self.dirty = str(path), False

    def save_workbook(self, path):
        core.export_workbook(self.model, self.us, path, self.project)
        errs = core.verify_workbook(self.model, self.us, path, self.project)
        self.path, self.dirty = str(path), False
        return errs

    # ---- Quick Find ---------------------------------------------------------
    def find(self, query):
        m = self.model
        members, nodes, misses = set(), set(), []
        for tok in re.split(r"[,\s;]+", query.strip()):
            if not tok:
                continue
            t = tok.upper()
            mm, nn = re.fullmatch(r"M(\d+)(?:-(\d+))?", t), re.fullmatch(r"N(\d+)(?:-(\d+))?", t)
            hit = False
            if mm:
                lo, hi = int(mm.group(1)), int(mm.group(2) or mm.group(1))
                got = {i for i in m.members if lo <= i <= hi}
                members |= got
                hit = bool(got)
            elif nn:
                lo, hi = int(nn.group(1)), int(nn.group(2) or nn.group(1))
                got = {i for i in m.nodes if lo <= i <= hi}
                nodes |= got
                hit = bool(got)
            elif t in ("RELEASED", "RELEASE", "RELEASES"):
                got = {mb.id for mb in m.members.values() if mb.releases["i"] or mb.releases["j"]}
                members |= got
                hit = bool(got)
            elif t in ("PINNED", "SUPPORT", "SUPPORTS", "SUPPORTED"):
                got = {n.id for n in m.nodes.values() if n.support}
                nodes |= got
                hit = bool(got)
            else:
                got = {mb.id for mb in m.members.values()
                       if t in mb.category.upper() or t in mb.section_id.upper() or t in mb.material_id.upper()}
                members |= got
                hit = bool(got)
            if not hit:
                misses.append(tok)
        msg = f"Found {len(members)} member(s), {len(nodes)} node(s)" + (f"; no match for: {', '.join(misses)}" if misses else "")
        return members, nodes, msg

    # ---- derived data -------------------------------------------------------
    def pages(self):
        return core.page_list(self.model)

    def page_label(self, page):
        kind, pid = page
        if kind == "structure":
            return "Base structural model"
        if kind == "case":
            return f"CASE {pid}: {self.model.load_cases[pid].name}"
        return next(c.name for c in self.model.combinations if c.id == pid)

    def checks(self):
        return core.check_model(self.model, self.us)

    def library_counts(self):
        secs = list(self.model.sections)
        return len(list(self.model.materials)), len(secs), sum(1 for s in secs if not s.verified)

    def kpis(self):
        m, us = self.model, self.us
        total = 6 * len(m.nodes)
        restr = sum(sum(n.restraints) for n in m.nodes.values())
        weight = core.validate_case(m, m.load_cases[1])["intended"] if 1 in m.load_cases else 0.0
        att = [c for c in self.checks() if not c[1]]
        return {"nodes": str(len(m.nodes)), "members": str(len(m.members)), "dofs": f"{restr} / {total - restr}",
                "weight": us.fmt("force", weight, 2), "loads": str(len(m.load_cases)),
                "combos": str(len(m.combinations)),
                "checks": "all pass" if not att else f"{len(att)} to review",
                "checks_ok": not att, "n_attention": len(att)}

    def report(self):
        return core.build_report(self.model, self.us, self.tests_summary, self.project)

    def case_details(self, kind, pid):
        m, us = self.model, self.us
        if kind == "case":
            c = m.load_cases[pid]
            v = core.validate_case(m, c)
            return "\n".join([f"LOAD CASE {c.id}: {c.name}", f"Type: {c.type_label}   category: {c.category}",
                              c.description, c.sign_note, "",
                              f"Intended total : {us.fmt('force', v['intended'] or 0.0)}",
                              f"Computed total : {us.fmt('force', v['computed'])}",
                              f"Force equilibrium error : {us.out('force', v['force_error']):.6f} {us.label('force')}"])
        cb = next(x for x in m.combinations if x.id == pid)
        return "\n".join([f"COMBINATION {cb.id}: {cb.name}", cb.provision, "NOT verified against the printed code", ""] +
                         [f"  {f:g} x LC{i} {m.load_cases[i].name}" for i, f in cb.factors.items()])

    def tables(self):
        m, us = self.model, self.us
        L = us.label

        def n(q, v, nd=3):
            x = us.out(q, v)
            return f"{x:.4e}" if (abs(x) >= 1e6 or (0 < abs(x) < 1e-3)) else f"{x:.{nd}f}"
        T = {}
        T["Nodes"] = (["ID", f"X ({L('length')})", f"Y ({L('length')})", f"Z ({L('length')})", "DOFs", "Support", "Restrained DOFs"],
                      [[nd.id, n("length", nd.xyz[0]), n("length", nd.xyz[1]), n("length", nd.xyz[2]),
                        f"{nd.dofs[0]}-{nd.dofs[-1]}", nd.support or "-",
                        ", ".join(d for d, r in zip(core.DOF_NAMES, nd.restraints) if r) or "-"] for nd in m.nodes.values()])
        T["Members"] = (["ID", "Category", "i -> j", f"Length ({L('length')})", "Section", "Material", "Beta (deg)", "Releases", "Local x"],
                        [[mb.id, mb.category, f"{mb.i} -> {mb.j}", n("length", mb.length), mb.section_id,
                          mb.material_id, f"{mb.beta_deg:g}",
                          "; ".join(f"{e}:{'+'.join(sorted(r))}" for e, r in mb.releases.items() if r) or "-",
                          "(" + ", ".join(f"{v:+.0f}" for v in mb.axes[0]) + ")"] for mb in m.members.values()])
        T["DOFs"] = (["Node", "DOF no.", "DOF", "Type", "Status"],
                     [[nd.id, nd.dofs[k], core.DOF_NAMES[k], "Translation" if k < 3 else "Rotation",
                       "Restrained" if nd.restraints[k] else "Free"] for nd in m.nodes.values() for k in range(6)])
        T["Releases"] = (["Member", "End", "Node", "Released moment", "Local member DOF", "Note"],
                         [[mb.id, e, mb.i if e == "i" else mb.j, mom, core.member_dof_number(e, mom),
                           "member-end release, not a support"]
                          for mb in m.members.values() for e in ("i", "j") for mom in ("Mx", "Mz") if mom in mb.releases[e]])
        T["Materials"] = (["ID", "Name", "Grade", "Standard", f"E ({L('modulus')})", f"G ({L('modulus')})", "nu",
                           f"Fy ({L('stress')})", f"Fu ({L('stress')})", f"gamma ({L('density')})", f"alpha ({L('alpha')})"],
                          [[x["id"], x["name"], x["grade"], x["standard"], n("modulus", x["E"], 1),
                            n("modulus", x["G"], 1), f"{x['nu']:.2f}", n("stress", x["Fy"], 1),
                            n("stress", x["Fu"], 1), n("density", x["gamma"], 3), n("alpha", x["alpha"], 3)]
                           for x in m.materials])
        T["Sections"] = (["ID", "Name", "Status", f"d ({L('dim')})", f"bf ({L('dim')})", f"tw ({L('dim')})",
                          f"tf ({L('dim')})", f"A ({L('area')})", f"Iz strong ({L('inertia')})",
                          f"Iy weak ({L('inertia')})", f"J ({L('inertia')})"],
                         [[s.id, s.name, s.status, *(n("dim", v) if v is not None else "-" for v in (s.d, s.bf, s.tw, s.tf)),
                           n("area", s.A, 2), n("inertia", s.Iz, 1), n("inertia", s.Iy, 1), n("inertia", s.J, 2)]
                          for s in m.sections])
        rows = []
        for c in m.load_cases.values():
            v = core.validate_case(m, c)
            rows.append([c.id, c.name, c.category, c.type_label, n("force", v["intended"] or 0.0),
                         len(v["nodes"]), len(v["members"]), n("force", v["computed"]),
                         f"{us.out('force', v['force_error']):.6f}", f"{us.out('moment', v['moment_error']):.6f}"])
        T["Load cases"] = (["LC", "Name", "Cat.", "Type", f"Intended ({L('force')})", "Nodes", "Members",
                            f"Computed ({L('force')})", f"Force err ({L('force')})", f"Moment err ({L('moment')})"], rows)
        trows = []
        for c in m.load_cases.values():
            for r in core.temperature_rows(m, c):
                trows.append([r["member"], r["material"], f"{us.out('temperature', r['dT']):+.1f}",
                              n("alpha", r["alpha"], 3), f"{r['eps']:.4e}", n("length", r["length"]),
                              n("dim", r["dL"], 4), n("force", r["EA"], 1), core.RESTRAINT_TEXT[r["state"]],
                              "indeterminate" if r["N"] is None else n("force", r["N"], 3)])
        T["Temperature"] = (["Member", "Material", f"dT ({L('temperature')})", f"alpha ({L('alpha')})",
                             "eps = alpha*dT", f"L ({L('length')})", f"Free dL ({L('dim')})",
                             f"EA ({L('force')})", "Restraint state", f"N = -EA*eps ({L('force')})"], trows)
        T["Diaphragm"] = (["Eq.", "Slave node", "DOF", "Constraint equation (lengths in m)"],
                          [[k, e["slave"], e["dof"], e["text"]] for d in m.diaphragms
                           for k, e in enumerate(core.diaphragm_equations(m, d), 1)])
        T["Combinations"] = (["ID", "Method", "Name", "Factors", "Provision"],
                             [[c.id, c.method, c.name, " + ".join(f"{f:g}*LC{i}" for i, f in c.factors.items()),
                               c.provision] for c in m.combinations])
        return T


# ==============================================================================
# 2.  QT LAYER
# ==============================================================================
try:
    from PyQt6.QtCore import QProcess, QSize, Qt
    from PyQt6.QtGui import QAction, QActionGroup, QBrush, QColor, QFontDatabase, QKeySequence
    from PyQt6.QtWidgets import (QAbstractItemView, QApplication, QCheckBox, QComboBox, QDialog,
                                 QDialogButtonBox, QDoubleSpinBox, QFileDialog, QFormLayout, QFrame,
                                 QGridLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget, QMainWindow,
                                 QMessageBox, QPushButton, QSplitter, QStackedWidget, QStyle, QTableWidget,
                                 QTableWidgetItem, QTabWidget, QTextEdit, QToolBar, QVBoxLayout, QWidget)
except ImportError:
    if __name__ == "__main__":
        sys.exit("PyQt6 is not installed.  Run:  pip install PyQt6")
    raise

import matplotlib
matplotlib.use("QtAgg")
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas   # noqa: E402
from matplotlib.figure import Figure                                              # noqa: E402

APP_STYLE = """
QMainWindow, QWidget { background: #101722; color: #e8eef7; font-family: Segoe UI; font-size: 10pt; }
QLabel#title { font-size: 22pt; font-weight: 700; color: #f3f6fb; }
QLabel#heading { font-size: 13pt; font-weight: 700; color: #f3f6fb; }
QLabel#muted { color: #9ba9bd; }
QFrame#card { background: #192433; border: 1px solid #2b3a4d; border-radius: 12px; }
QListWidget { background: #131d2a; border: none; padding: 8px; }
QListWidget::item { padding: 13px 10px; border-radius: 8px; color: #bdc9d9; }
QListWidget::item:selected { background: #246bce; color: white; }
QPushButton { background: #246bce; color: white; border: none; padding: 8px 13px; border-radius: 7px; font-weight: 600; }
QPushButton:hover { background: #3482ef; }
QPushButton:disabled { background: #3a4656; color: #7d8a9c; }
QPushButton#secondary { background: #2b394b; }
QPushButton#secondary:hover { background: #38495f; }
QPushButton#solve { background: #1b7f5c; font-size: 12pt; padding: 12px 18px; }
QPushButton#solve:hover { background: #24a074; }
QComboBox, QTextEdit, QTableWidget, QLineEdit, QDoubleSpinBox { background: #151f2d; border: 1px solid #314156; border-radius: 6px; padding: 5px; }
QHeaderView::section { background: #25364b; color: #e8eef7; padding: 7px; border: none; }
QCheckBox { spacing: 8px; }
QTabWidget::pane { border: 1px solid #2b3a4d; border-radius: 6px; }
QTabBar::tab { background: #192433; padding: 8px 14px; border-top-left-radius: 6px; border-top-right-radius: 6px; color: #bdc9d9; }
QTabBar::tab:selected { background: #246bce; color: white; }
QMenuBar { background: #131d2a; }
QMenuBar::item:selected, QMenu::item:selected { background: #246bce; }
QMenu { background: #192433; border: 1px solid #2b3a4d; }
QToolBar { background: #131d2a; border: none; spacing: 4px; padding: 3px; }
QToolButton { padding: 5px 9px; border-radius: 6px; }
QToolButton:hover { background: #2b394b; }
QStatusBar { background: #131d2a; }
"""
GOOD, WARN, BLUE, RED = "#4cd08a", "#ffcf70", "#65b7ff", "#ff6b6b"


class PlotCanvas(FigureCanvas):
    """3D drawing.  Geometry comes from the engine's draw_page(); the Results
    page uses draw_results() below to show the deformed shape, reactions, and
    member force diagrams."""

    VIEWS = {"iso": (22, -55), "xy": (0, 0), "-xy": (0, 180), "xz": (90, -90),
             "-xz": (-90, -90), "yz": (0, -90), "-yz": (0, 90)}

    def __init__(self, parent=None):
        self.fig = Figure(figsize=(7, 5), facecolor="white")
        self.ax = self.fig.add_axes([0.0, 0.0, 1.0, 0.93], projection="3d")
        super().__init__(self.fig)
        self.title_obj = self.fig.suptitle("", fontsize=12, fontweight="bold", y=0.985)
        self.elev, self.azim, self.zoom = 22.0, -55.0, 1.0
        self.ax.view_init(self.elev, self.azim)
        self.mpl_connect("button_release_event", lambda e: self._remember())
        self.mpl_connect("scroll_event", self._on_scroll)

    def _remember(self):
        self.elev, self.azim = self.ax.elev, self.ax.azim

    def _apply_camera(self):
        self.ax.view_init(self.elev, self.azim)
        self.ax.set_box_aspect((1, 1, 1), zoom=self.zoom)
        self.draw_idle()

    def _on_scroll(self, event):
        self.zoom_by(1.1 if event.step > 0 else 1 / 1.1)

    def set_view(self, name):
        self.elev, self.azim = self.VIEWS[name]
        self.zoom = 1.0
        self._apply_camera()

    def rotate(self, d_azim, d_elev):
        self._remember()
        self.azim += d_azim
        self.elev = max(-90.0, min(90.0, self.elev + d_elev))
        self._apply_camera()

    def zoom_by(self, factor):
        self.zoom = max(0.4, min(3.0, self.zoom * factor))
        self.ax.set_box_aspect((1, 1, 1), zoom=self.zoom)
        self.draw_idle()

    def extents(self):
        self.zoom = 1.0
        self._apply_camera()

    def plot(self, model, us, page=("structure", None), grid=True, band=True, layers=None, highlight=None):
        self._remember()
        title, lines, glyphs = core.draw_page(self.ax, model, us, page, band, grid, layers)
        f = us.unit("length").factor
        members, nodes = highlight or (set(), set())
        for mid in members:
            if mid in model.members:
                m = model.members[mid]
                a, b = model.nodes[m.i].xyz * f, model.nodes[m.j].xyz * f
                self.ax.plot(*zip(core.P(a), core.P(b)), color="#ffd400", lw=7, alpha=0.6, zorder=1)
        for nid in nodes:
            if nid in model.nodes:
                self.ax.scatter(*core.P(model.nodes[nid].xyz * f), s=260, facecolor="none",
                                edgecolor="#ffb300", linewidths=3, depthshade=False, zorder=20)
        self.title_obj.set_text(title + ("" if page[0] == "structure" else "\nSchematic loads - not a structural analysis"))
        self._apply_camera()
        return lines

    def plot_results(self, model, us, results, case_label, scale=100.0, show_deformed=True,
                     show_reactions=True, diagram=None, grid=True):
        """Draw the deformed shape, reactions, and (optionally) one force diagram."""
        self._remember()
        self.ax.clear()
        draw_results(self.ax, model, us, results, scale=scale,
                     show_deformed=show_deformed, show_reactions=show_reactions,
                     diagram=diagram, grid=grid)
        self.title_obj.set_text(f"Results: {case_label}")
        self._apply_camera()


# ==============================================================================
# 3.  RESULTS DRAWING  (deformed shape, reactions, member force diagrams)
# ==============================================================================
DIAGRAM_COLORS = {"N": "#e5372b", "Vy": "#2a6fb0", "Vz": "#1b7f5c",
                  "My": "#7b3fb3", "Mz": "#c2571a", "T": "#4b5d73"}
DIAGRAM_LABELS = {"N": "Axial force N", "Vy": "Shear Vy", "Vz": "Shear Vz",
                  "My": "Moment My", "Mz": "Moment Mz", "T": "Torsion T"}


def draw_results(ax, model, us, results, scale=100.0, show_deformed=True,
                 show_reactions=True, diagram=None, grid=True):
    """Draw the deformed cube, support reactions, and one member force diagram."""
    f = us.unit("length").factor
    Lc = model.cube_size * f
    # base undeformed structure (thin grey)
    for m in model.members.values():
        a, b = model.nodes[m.i].xyz * f, model.nodes[m.j].xyz * f
        ax.plot(*zip(core.P(a), core.P(b)), color="#b8c0cc", lw=1.4, alpha=0.7, zorder=1)
    # deformed shape
    if show_deformed and results is not None:
        for mid, (pi, pj) in results.deformed_shape.items():
            m = model.members[mid]
            d_i = (pi - model.nodes[m.i].xyz) * scale
            d_j = (pj - model.nodes[m.j].xyz) * scale
            a = (model.nodes[m.i].xyz + d_i) * f
            b = (model.nodes[m.j].xyz + d_j) * f
            ax.plot(*zip(core.P(a), core.P(b)), color="#0d3b66", lw=2.6, zorder=3)
    # nodes
    for n in model.nodes.values():
        p = n.xyz * f
        ax.scatter(*core.P(p), color="#222222", s=26, depthshade=False, zorder=6)
        top = n.xyz[1] > model.cube_size / 2
        off = 0.12 * (p - np.array([Lc / 2] * 3))
        off[1] = 0.06 * Lc if top else -0.16 * Lc
        ax.text(*core.P(p + off), f"N{n.id}", fontsize=8, fontweight="bold",
                color="#8b0000", ha="center", va="center")
    # reactions
    if show_reactions and results is not None:
        Fmax = 1.0
        for r in results.reactions.values():
            Fmax = max(Fmax, abs(r[1]))
        for nid, r in results.reactions.items():
            if nid not in model.nodes:
                continue
            p = model.nodes[nid].xyz * f
            for k, (comp, cvec) in enumerate((("FX", np.array([1, 0, 0])),
                                              ("FY", np.array([0, 1, 0])),
                                              ("FZ", np.array([0, 0, 1])))):
                val = r[k]
                if abs(val) < 1e-6:
                    continue
                mag = 0.18 * Lc * (abs(val) / Fmax)
                direction = cvec if val > 0 else -cvec
                ax.quiver(*core.P(p), *core.P(direction * mag), color="#c2185b",
                          linewidth=2.2, arrow_length_ratio=0.28, zorder=8)
                lbl = f"{comp}={us.out('force', val):+.3f}"
                ax.text(*core.P(p + direction * mag * 1.15), lbl, color="#c2185b",
                        fontsize=7, fontweight="bold", ha="center")
    # force diagram on each member
    if diagram and results is not None:
        col = DIAGRAM_COLORS.get(diagram, "#c2185b")
        vmax = 0.0
        for mf in results.member_forces.values():
            vmax = max(vmax, max(abs(v) for v in mf[diagram]))
        vmax = max(vmax, 1e-9)
        for mid, mf in results.member_forces.items():
            if mid not in model.members:
                continue
            m = model.members[mid]
            pi = model.nodes[m.i].xyz
            pj = model.nodes[m.j].xyz
            vals = mf[diagram]
            xs = mf["x"]
            L = m.length
            for k in range(len(xs)):
                frac = xs[k] / L
                base_pt = pi + frac * (pj - pi)
                # offset perpendicular to member, in the plane of the diagram
                axis = m.axes[2] if diagram in ("My", "Vz", "Mz") else m.axes[1]
                off = axis * (vals[k] / vmax) * 0.10 * Lc
                ax.plot(*zip(core.P(base_pt * f), core.P((base_pt + off) * f)),
                        color=col, lw=1.0, alpha=0.85, zorder=4)
    # axes and grid
    lo, hi = -0.38 * Lc, 1.15 * Lc
    ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_zlim(lo, hi)
    ax.set_box_aspect((1, 1, 1))
    u = us.label("length")
    ax.set_xlabel(f"Z ({u})"); ax.set_ylabel(f"X ({u})"); ax.set_zlabel(f"Y ({u})")
    ax.grid(bool(grid))


# ==============================================================================
# 4.  UTILITY WIDGETS
# ==============================================================================
def card(title, value, note=""):
    frame = QFrame()
    frame.setObjectName("card")
    lay = QVBoxLayout(frame)
    h = QLabel(title.upper()); h.setObjectName("muted")
    v = QLabel(str(value)); v.setStyleSheet(f"font-size: 25pt; font-weight: 700; color: {BLUE};")
    n = QLabel(note); n.setObjectName("muted"); n.setWordWrap(True)
    lay.addWidget(h); lay.addWidget(v); lay.addWidget(n)
    frame.value_label, frame.note_label = v, n
    return frame


def make_table():
    t = QTableWidget()
    t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    t.setAlternatingRowColors(True)
    t.verticalHeader().setVisible(False)
    return t


def fill_table(table, headers, rows):
    table.clear()
    table.setColumnCount(len(headers))
    table.setRowCount(len(rows))
    table.setHorizontalHeaderLabels(headers)
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            item = QTableWidgetItem(str(v))
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(r, c, item)
    table.resizeColumnsToContents()


def mono_text():
    w = QTextEdit()
    w.setReadOnly(True)
    w.setFont(QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont))
    return w


class LoadSetupDialog(QDialog):
    def __init__(self, parent, setup, temp_members):
        super().__init__(parent)
        self.setWindowTitle("Load case setup")
        self.setMinimumWidth(540)
        form = QFormLayout()
        self.spins, self.units = {}, {}
        for key, label in LOAD_LABELS.items():
            val, unit = setup[key]
            row = QWidget(); h = QHBoxLayout(row); h.setContentsMargins(0, 0, 0, 0)
            spin = QDoubleSpinBox()
            spin.setDecimals(3)
            spin.setRange(-1e6 if key == "delta_T" else 0.0, 1e6)
            spin.setValue(float(val))
            combo = QComboBox()
            combo.addItems([u for u, (k, _) in core.LOAD_UNITS.items() if k == LOAD_KINDS[key] and u != "kN.m"])
            combo.setCurrentText(unit)
            h.addWidget(spin); h.addWidget(combo)
            form.addRow(label, row)
            self.spins[key], self.units[key] = spin, combo
        self.temp_edit = QLineEdit("ALL" if temp_members is None else ", ".join(str(x) for x in temp_members))
        form.addRow("LC9 members (ALL or e.g. 1,2,3,4)", self.temp_edit)
        note = QLabel("Units are validated: a distributed load needs kN/m, a force kN, a temperature degC.")
        note.setObjectName("muted")
        box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        box.accepted.connect(self.accept); box.rejected.connect(self.reject)
        outer = QVBoxLayout(self)
        outer.addLayout(form); outer.addWidget(note); outer.addWidget(box)

    def result_values(self):
        setup = {k: (self.spins[k].value(), self.units[k].currentText()) for k in self.spins}
        txt = self.temp_edit.text().strip()
        members = None if txt.upper() in ("", "ALL") else tuple(int(x) for x in txt.replace(";", ",").split(",") if x.strip())
        return setup, members


# ==============================================================================
# 5.  DASHBOARD
# ==============================================================================
class Dashboard(QMainWindow):
    def __init__(self):
        super().__init__()
        self.session = Session()
        self.band_on = True
        self.model_grid = True
        self.load_grid = True
        self.result_grid = True
        self.model_layers = core.default_layers("full")
        self.load_layers = core.default_layers("loads")
        self.sel_members, self.sel_nodes = set(), set()
        self.load_pages = []
        self.result_case_id = 1
        self.proc = None
        self.actions_list = []
        self._busy = False
        self.setWindowTitle("Cube Structural Solver - Rev. 3 Dashboard")
        self.resize(1500, 940)
        self._build_actions()
        self._build_menus()
        self._build_toolbar()
        self._build_body()
        self._build_statusbar()
        self.setStyleSheet(APP_STYLE)
        self.refresh_all()
        self.statusBar().showMessage("Ready.  Ctrl+1..9 jump between pages; F7 solves all load cases; F1 lists every shortcut.", 8000)

    def _act(self, text, slot, shortcut=None, tip=None, icon=None, checkable=False, checked=False):
        a = QAction(text, self)
        if icon is not None:
            a.setIcon(self.style().standardIcon(icon))
        if shortcut:
            a.setShortcut(QKeySequence(shortcut))
        if tip:
            a.setStatusTip(tip)
            a.setToolTip(f"{tip}  ({shortcut})" if shortcut else tip)
        if checkable:
            a.setCheckable(True); a.setChecked(checked); a.toggled.connect(slot)
        else:
            a.triggered.connect(lambda _checked=False, s=slot: s())
        self.actions_list.append(a)
        return a

    def _build_actions(self):
        SP = QStyle.StandardPixmap
        self.act_new = self._act("&New model", self.new_model, "Ctrl+N", "Reset to the default cube model", SP.SP_FileIcon)
        self.act_open = self._act("&Open workbook...", self.import_excel, "Ctrl+O", "Load a model workbook written by this program", SP.SP_DialogOpenButton)
        self.act_save = self._act("&Save workbook", self.save_workbook, "Ctrl+S", "Save the model as an Excel workbook", SP.SP_DialogSaveButton)
        self.act_save_as = self._act("Save workbook &as...", self.export_excel, "Ctrl+Shift+S", "Save the workbook under a new name")
        self.act_images = self._act("Export &images...", self.export_images, "Ctrl+E", "Write PNG images of the model and load cases")
        self.act_report = self._act("Export &report...", self.export_report, "Ctrl+R", "Write the verification report as text")
        self.act_quit = self._act("&Quit", self.close, "Ctrl+Q", "Exit", SP.SP_DialogCloseButton)
        self.act_undo = self._act("&Undo", self.undo, "Ctrl+Z", "Undo the last model edit", SP.SP_ArrowBack)
        self.act_redo = self._act("&Redo", self.redo, "Ctrl+Y", "Redo the undone edit", SP.SP_ArrowForward)
        self.act_find = self._act("&Quick find", self.focus_find, "Ctrl+F", "Jump to Quick Find in the 3D Model page")
        self.act_project = self._act("&Project information...", lambda: self.nav.setCurrentRow(1), "Ctrl+I", "Open the Project & Libraries page")
        self.act_load_setup = self._act("Load case &setup...", self.edit_load_setup, "Ctrl+L", "Edit load magnitudes (units are validated)")
        self.act_aisc = self._act("Import &AISC sections...", self.import_aisc, None, "Replace embedded section values by the AISC database values")
        self.act_metric = self._act("Metric (SI)", lambda on: on and self.set_units("Metric"), None, "m, mm, kN, MPa", checkable=True, checked=True)
        self.act_imperial = self._act("Imperial", lambda on: on and self.set_units("Imperial"), None, "ft, in, kip, ksi", checkable=True)
        grp = QActionGroup(self); grp.setExclusive(True)
        grp.addAction(self.act_metric); grp.addAction(self.act_imperial)
        self.units_group = grp
        self.act_validate = self._act("&Validate model", self.validate, "F5", "Re-run all model and load checks", SP.SP_DialogApplyButton)
        self.act_tests = self._act("Run &self-tests", self.run_tests, "F6", "Run the engine's automated tests in the background", SP.SP_MediaPlay)
        self.act_solve = self._act("&Solve model (all load cases)", self.solve_model, "F7", "Run the linear-elastic 3D frame solver on every load case", SP.SP_MediaPlay)
        self.act_solve_case = self._act("Solve &current case", self.solve_current_case, "F8", "Run the solver on the load case shown on the Results page")
        self.act_prev = self._act("&Previous load page", lambda: self.step_load(-1), "PgUp", "Previous load case / combination", SP.SP_MediaSeekBackward)
        self.act_next = self._act("&Next load page", lambda: self.step_load(1), "PgDown", "Next load case / combination", SP.SP_MediaSeekForward)
        self.act_grid = self._act("&Grid", self.toggle_grid, "G", "Show or hide the grid", checkable=True, checked=True)
        self.act_band = self._act("Load &band", self.toggle_band, "B", "Filled band for distributed loads", checkable=True, checked=True)
        self.act_iso = self._act("Isometric view", lambda: self.set_view("iso"), "Alt+1", "ISO")
        self.act_xy = self._act("XY view", lambda: self.set_view("xy"), "Alt+2", "Front elevation")
        self.act_xz = self._act("XZ view (plan)", lambda: self.set_view("xz"), "Alt+3", "Plan, looking down")
        self.act_yz = self._act("YZ view", lambda: self.set_view("yz"), "Alt+4", "Side elevation")
        self.act_zoom_in = self._act("Zoom &in", lambda: self.zoom(1.2), "Ctrl+=", "Zoom in")
        self.act_zoom_out = self._act("Zoom &out", lambda: self.zoom(1 / 1.2), "Ctrl+-", "Zoom out")
        self.page_actions = [self._act(f"Go to {name}", lambda i=i: self.nav.setCurrentRow(i), f"Ctrl+{i + 1}",
                                       f"Open the {name} page") for i, name in enumerate(NAV_ITEMS)]
        self.act_keys = self._act("&Keyboard shortcuts", self.show_shortcuts, "F1", "List every keyboard shortcut")
        self.act_about = self._act("&About", self.show_about, None, "About this program")

    def _build_menus(self):
        mb = self.menuBar()
        m = mb.addMenu("&File")
        for a in (self.act_new, self.act_open, self.act_save, self.act_save_as):
            m.addAction(a)
        m.addSeparator(); m.addAction(self.act_images); m.addAction(self.act_report)
        m.addSeparator(); m.addAction(self.act_quit)
        m = mb.addMenu("&Edit")
        for a in (self.act_undo, self.act_redo, self.act_find):
            m.addAction(a)
        m = mb.addMenu("&Model")
        for a in (self.act_project, self.act_load_setup, self.act_aisc):
            m.addAction(a)
        units = m.addMenu("&Unit system")
        units.addAction(self.act_metric); units.addAction(self.act_imperial)
        m = mb.addMenu("&View")
        pages = m.addMenu("&Go to page")
        for a in self.page_actions:
            pages.addAction(a)
        m.addSeparator()
        for a in (self.act_iso, self.act_xy, self.act_xz, self.act_yz, self.act_zoom_in, self.act_zoom_out):
            m.addAction(a)
        m.addSeparator()
        for a in (self.act_grid, self.act_band, self.act_prev, self.act_next):
            m.addAction(a)
        m = mb.addMenu("&Tools")
        m.addAction(self.act_validate); m.addAction(self.act_tests)
        m.addSeparator()
        m.addAction(self.act_solve); m.addAction(self.act_solve_case)
        m = mb.addMenu("&Help")
        m.addAction(self.act_keys); m.addAction(self.act_about)

    def _build_toolbar(self):
        tb = QToolBar("Main", self); tb.setObjectName("Main"); tb.setIconSize(QSize(18, 18))
        tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        for a in (self.act_open, self.act_save, None, self.act_undo, self.act_redo, None,
                  self.act_validate, self.act_tests, None, self.act_solve, None,
                  self.act_prev, self.act_next, None, self.act_images):
            if a is None:
                tb.addSeparator()
            else:
                tb.addAction(a)
        self.addToolBar(tb)

    def _build_body(self):
        root = QWidget(); root_lay = QHBoxLayout(root); root_lay.setContentsMargins(0, 0, 0, 0)
        nav = QFrame(); nav.setFixedWidth(220); nav.setStyleSheet("background:#131d2a;")
        nav_lay = QVBoxLayout(nav)
        brand = QLabel("CUBE  /  REV. 3"); brand.setStyleSheet(f"font-size:17pt;font-weight:800;padding:12px;color:{BLUE};")
        nav_lay.addWidget(brand)
        self.nav = QListWidget()
        self.nav.addItems(NAV_ITEMS)
        nav_lay.addWidget(self.nav, 1)
        foot = QLabel("LINEAR-ELASTIC SOLVER\nVerified against closed-form benchmarks")
        foot.setObjectName("muted"); foot.setWordWrap(True)
        nav_lay.addWidget(foot)
        root_lay.addWidget(nav)
        content = QWidget(); content_lay = QVBoxLayout(content)
        content_lay.setContentsMargins(22, 14, 22, 14)
        header = QHBoxLayout()
        titles = QVBoxLayout()
        self.title_lbl = QLabel("Structural Solver Dashboard"); self.title_lbl.setObjectName("title")
        self.subtitle_lbl = QLabel(""); self.subtitle_lbl.setObjectName("muted")
        titles.addWidget(self.title_lbl); titles.addWidget(self.subtitle_lbl)
        header.addLayout(titles, 1)
        header.addWidget(QLabel("Units"))
        self.unit_combo = QComboBox(); self.unit_combo.addItems(list(core.UNIT_SYSTEMS))
        self.unit_combo.currentTextChanged.connect(self.set_units)
        header.addWidget(self.unit_combo)
        content_lay.addLayout(header)
        self.stack = QStackedWidget()
        content_lay.addWidget(self.stack, 1)
        root_lay.addWidget(content, 1)
        self.setCentralWidget(root)
        for builder in (self._page_overview, self._page_project, self._page_model, self._page_loads,
                        self._page_combos, self._page_tables, self._page_results, self._page_checks,
                        self._page_report):
            self.stack.addWidget(builder())
        self.nav.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.nav.setCurrentRow(0)

    def _page(self, title):
        w = QWidget(); lay = QVBoxLayout(w)
        lay.addWidget(QLabel(title, objectName="heading"))
        return w, lay

    def _page_overview(self):
        w, l = self._page("Project overview")
        row = QHBoxLayout()
        self.cards = {"nodes": card("Nodes", "8", "Model joints"),
                      "members": card("Members", "12", "Columns, roof beams, tie beams"),
                      "dofs": card("DOFs restrained / free", "-", "6 per node"),
                      "loads": card("Load cases", "9", "Dead, live, wind, seismic, temperature"),
                      "combos": card("Combinations", "-", "Generated templates; not code-verified"),
                      "checks": card("Model checks", "-", "See Validation & Export")}
        for c in self.cards.values():
            row.addWidget(c)
        l.addLayout(row)
        info = QFrame(); info.setObjectName("card"); il = QVBoxLayout(info)
        il.addWidget(QLabel("Current model status", objectName="heading"))
        self.overview_text = QTextEdit(); self.overview_text.setReadOnly(True)
        il.addWidget(self.overview_text)
        l.addWidget(info, 1)
        disclaimer = QLabel("Rev. 3 now solves the linear-elastic 3D frame.  Benchmarks confirm the solver "
                            "against closed-form solutions.  Load combination factors remain unverified against NSCP.")
        disclaimer.setWordWrap(True)
        disclaimer.setStyleSheet(f"color:{WARN};font-weight:700;padding:8px;")
        l.addWidget(disclaimer)
        return w

    def _page_project(self):
        w, l = self._page("Project information & libraries")
        split = QHBoxLayout()
        left, right = QFrame(), QFrame(); left.setObjectName("card"); right.setObjectName("card")
        lf = QFormLayout(left); lf.addRow(QLabel("Project information", objectName="heading"))
        self.project_edits = {k: QLineEdit() for k in core.PROJECT_FIELDS}
        for k, e in self.project_edits.items():
            lf.addRow(k, e)
        btn = QPushButton("Apply project information"); btn.clicked.connect(lambda _=False: self.apply_project())
        lf.addRow(btn)
        rf = QFormLayout(right); rf.addRow(QLabel("Member sizes by category", objectName="heading"))
        self.cat_section, self.cat_material = {}, {}
        for cat in core.CATEGORIES:
            row = QWidget(); h = QHBoxLayout(row); h.setContentsMargins(0, 0, 0, 0)
            sc, mc = QComboBox(), QComboBox(); h.addWidget(sc); h.addWidget(mc)
            rf.addRow(cat, row); self.cat_section[cat], self.cat_material[cat] = sc, mc
        b2 = QPushButton("Apply to all members of each category"); b2.clicked.connect(lambda _=False: self.apply_categories())
        b3 = QPushButton("Import AISC shapes database..."); b3.setObjectName("secondary")
        b3.clicked.connect(lambda _=False: self.import_aisc())
        rf.addRow(b2); rf.addRow(b3)
        self.lib_label = QLabel(""); self.lib_label.setWordWrap(True); self.lib_label.setObjectName("muted")
        rf.addRow(self.lib_label)
        split.addWidget(left, 1); split.addWidget(right, 1)
        l.addLayout(split); l.addStretch(1)
        return w

    def _page_model(self):
        w, l = self._page("3D structural model")
        split = QSplitter(Qt.Orientation.Horizontal)
        self.model_canvas = PlotCanvas()
        split.addWidget(self.model_canvas)
        tabs = QTabWidget()
        view = QWidget(); vg = QGridLayout(view)
        names = [("ISO", "iso"), ("XY", "xy"), ("XZ", "xz"), ("YZ", "yz"), ("-XY", "-xy"), ("-XZ", "-xz"), ("-YZ", "-yz")]
        for k, (label, key) in enumerate(names):
            b = QPushButton(label); b.setObjectName("secondary")
            b.clicked.connect(lambda _=False, key=key: self.set_view(key))
            vg.addWidget(b, k // 4, k % 4)
        for k, (label, fn) in enumerate([("Zoom +", lambda: self.zoom(1.2)), ("Zoom -", lambda: self.zoom(1 / 1.2)),
                                          ("Extents", lambda: self.model_canvas.extents())]):
            b = QPushButton(label); b.setObjectName("secondary")
            b.clicked.connect(lambda _=False, fn=fn: fn())
            vg.addWidget(b, 2, k)
        vg.addWidget(QLabel("Rotation step"), 3, 0, 1, 2)
        self.step_spin = QDoubleSpinBox(); self.step_spin.setRange(1.0, 90.0); self.step_spin.setValue(11.25)
        self.step_spin.setSuffix(" deg"); vg.addWidget(self.step_spin, 3, 2, 1, 2)
        for k, (label, da, de) in enumerate([("Left", -1, 0), ("Right", 1, 0), ("Up", 0, 1), ("Down", 0, -1)]):
            b = QPushButton(label); b.setObjectName("secondary")
            b.clicked.connect(lambda _=False, da=da, de=de: self.model_canvas.rotate(da * self.step_spin.value(),
                                                                                     de * self.step_spin.value()))
            vg.addWidget(b, 4, k)
        self.grid_cb = QCheckBox("Show grid"); self.grid_cb.setChecked(True)
        self.grid_cb.toggled.connect(self.toggle_grid); vg.addWidget(self.grid_cb, 5, 0, 1, 4)
        vg.setRowStretch(6, 1); tabs.addTab(view, "View")
        lay_w = QWidget(); ll = QVBoxLayout(lay_w); self.layer_cbs = {}
        for key, name in core.LAYER_NAMES.items():
            if key in ("diaphragm", "loads"):
                continue
            cb = QCheckBox(name); cb.setChecked(self.model_layers[key])
            cb.toggled.connect(lambda on, key=key: self.set_layer(self.model_layers, key, on))
            ll.addWidget(cb); self.layer_cbs[key] = cb
        ll.addStretch(1); tabs.addTab(lay_w, "Layers")
        insp = QWidget(); il = QVBoxLayout(insp)
        fr = QHBoxLayout()
        self.find_edit = QLineEdit(); self.find_edit.setPlaceholderText("Quick find: M5  N3  column  W250  pinned  released")
        self.find_edit.returnPressed.connect(self.on_find)
        fb = QPushButton("Find"); fb.clicked.connect(lambda _=False: self.on_find())
        cb_ = QPushButton("Clear"); cb_.setObjectName("secondary"); cb_.clicked.connect(lambda _=False: self.clear_selection())
        fr.addWidget(self.find_edit, 1); fr.addWidget(fb); fr.addWidget(cb_)
        il.addLayout(fr)
        self.sel_label = QLabel("Selected: 0 members, 0 nodes"); self.sel_label.setObjectName("muted")
        il.addWidget(self.sel_label)
        self.inspector = QStackedWidget()
        self.inspector.addWidget(self._info_page())
        self.inspector.addWidget(self._node_page())
        self.inspector.addWidget(self._member_page())
        il.addWidget(self.inspector, 1); tabs.addTab(insp, "Inspector")
        self.model_tabs = tabs
        split.addWidget(tabs); split.setStretchFactor(0, 4); split.setStretchFactor(1, 2)
        l.addWidget(split, 1)
        return w

    def _info_page(self):
        w = QLabel("Use Quick find, or pick a row in Data Tables, to select\na node or a member.  "
                   "Select exactly one to edit it here.")
        w.setAlignment(Qt.AlignmentFlag.AlignCenter); w.setObjectName("muted")
        return w

    def _node_page(self):
        w = QWidget(); f = QFormLayout(w)
        self.n_title, self.n_coord, self.n_dofs, self.n_restr = QLabel(), QLabel(), QLabel(), QLabel()
        self.n_support = QComboBox(); self.n_support.addItems(["None"] + list(core.SUPPORT_TYPES))
        btn = QPushButton("Apply support"); btn.clicked.connect(lambda _=False: self.apply_node())
        f.addRow(self.n_title); f.addRow("Coordinates", self.n_coord); f.addRow("Global DOFs", self.n_dofs)
        f.addRow("Support type", self.n_support); f.addRow("Restrained", self.n_restr); f.addRow(btn)
        return w

    def _member_page(self):
        w = QWidget(); f = QFormLayout(w)
        self.m_title, self.m_info, self.m_axes = QLabel(), QLabel(), QLabel(); self.m_axes.setWordWrap(True)
        self.m_section, self.m_material = QComboBox(), QComboBox()
        self.m_beta = QDoubleSpinBox(); self.m_beta.setRange(-360.0, 360.0); self.m_beta.setDecimals(2); self.m_beta.setSuffix(" deg")
        self.m_rel = {(e, k): QCheckBox(f"{k} released at end {e}") for e in ("i", "j") for k in ("Mx", "Mz")}
        btn = QPushButton("Apply changes"); btn.clicked.connect(lambda _=False: self.apply_member())
        f.addRow(self.m_title); f.addRow("Geometry", self.m_info); f.addRow("Section", self.m_section)
        f.addRow("Material", self.m_material); f.addRow("Beta angle", self.m_beta)
        for cb in self.m_rel.values():
            f.addRow(cb)
        f.addRow("Local axes", self.m_axes); f.addRow(btn)
        return w

    def _page_loads(self):
        w, l = self._page("Load-case viewer")
        bar = QHBoxLayout()
        self.load_combo = QComboBox(); self.load_combo.currentIndexChanged.connect(self.refresh_load_plot)
        bar.addWidget(QLabel("Select case or combination")); bar.addWidget(self.load_combo, 1)
        for text, fn in (("<  Prev", lambda: self.step_load(-1)), ("Next  >", lambda: self.step_load(1))):
            b = QPushButton(text); b.setObjectName("secondary"); b.clicked.connect(lambda _=False, fn=fn: fn())
            bar.addWidget(b)
        l.addLayout(bar)
        opts = QHBoxLayout()
        self.load_grid_cb = QCheckBox("Grid"); self.load_grid_cb.setChecked(True)
        self.load_grid_cb.toggled.connect(self.toggle_load_grid)
        self.band_cb = QCheckBox("Load band"); self.band_cb.setChecked(True); self.band_cb.toggled.connect(self.toggle_band)
        opts.addWidget(self.load_grid_cb); opts.addWidget(self.band_cb)
        self.load_layer_cbs = {}
        for key in ("member_labels", "node_labels", "supports", "diaphragm", "loads", "global_axes"):
            cb = QCheckBox(core.LAYER_NAMES[key]); cb.setChecked(self.load_layers[key])
            cb.toggled.connect(lambda on, key=key: self.set_layer(self.load_layers, key, on))
            opts.addWidget(cb); self.load_layer_cbs[key] = cb
        opts.addStretch(1); l.addLayout(opts)
        split = QSplitter(Qt.Orientation.Horizontal)
        self.load_canvas = PlotCanvas(); split.addWidget(self.load_canvas)
        self.legend = mono_text(); split.addWidget(self.legend)
        split.setStretchFactor(0, 4); split.setStretchFactor(1, 2)
        l.addWidget(split, 1)
        note = QLabel("Arrow and band sizes are schematic only; they are not proportional force diagrams.")
        note.setObjectName("muted"); l.addWidget(note)
        return w

    def _page_combos(self):
        w, l = self._page("Load combinations")
        self.combo_table = make_table(); self.combo_table.cellDoubleClicked.connect(self.on_combo_double)
        l.addWidget(self.combo_table, 1)
        hint = QLabel("Double-click a row to draw that combination in the Load Cases page.  "
                      "Combination factors are NOT verified against the printed NSCP.")
        hint.setObjectName("muted"); l.addWidget(hint)
        return w

    def _page_tables(self):
        w, l = self._page("Data tables")
        self.table_tabs = QTabWidget(); self.table_widgets = {}
        for name in ("Nodes", "Members", "DOFs", "Releases", "Materials", "Sections", "Load cases",
                     "Temperature", "Diaphragm", "Combinations"):
            t = make_table(); self.table_widgets[name] = t; self.table_tabs.addTab(t, name)
        self.table_widgets["Nodes"].itemSelectionChanged.connect(lambda: self.on_table_selected("Nodes", "node"))
        self.table_widgets["Members"].itemSelectionChanged.connect(lambda: self.on_table_selected("Members", "member"))
        l.addWidget(self.table_tabs, 1)
        hint = QLabel("Select a row in Nodes or Members to highlight it in the 3D Model page.")
        hint.setObjectName("muted"); l.addWidget(hint)
        return w

    # ---------------------------------------------------------------- RESULTS PAGE
    def _page_results(self):
        w, l = self._page("Analysis results")
        # top bar: solve, prev/next, case selector
        top = QHBoxLayout()
        self.solve_btn = QPushButton("▶  Solve all load cases")
        self.solve_btn.setObjectName("solve")
        self.solve_btn.clicked.connect(lambda _=False: self.solve_model())
        top.addWidget(self.solve_btn)
        top.addWidget(QLabel("  Case:"))
        self.result_case_combo = QComboBox()
        self.result_case_combo.currentIndexChanged.connect(self.refresh_result_plot)
        top.addWidget(self.result_case_combo, 1)
        for text, fn in (("<  Prev", lambda: self.step_result_case(-1)), ("Next  >", lambda: self.step_result_case(1))):
            b = QPushButton(text); b.setObjectName("secondary")
            b.clicked.connect(lambda _=False, fn=fn: fn())
            top.addWidget(b)
        l.addLayout(top)
        # options row
        opts = QHBoxLayout()
        self.result_grid_cb = QCheckBox("Grid"); self.result_grid_cb.setChecked(True)
        self.result_grid_cb.toggled.connect(self.toggle_result_grid)
        self.deformed_cb = QCheckBox("Deformed shape"); self.deformed_cb.setChecked(True)
        self.deformed_cb.toggled.connect(lambda _=False: self.refresh_result_plot())
        self.reactions_cb = QCheckBox("Reactions"); self.reactions_cb.setChecked(True)
        self.reactions_cb.toggled.connect(lambda _=False: self.refresh_result_plot())
        opts.addWidget(self.result_grid_cb); opts.addWidget(self.deformed_cb); opts.addWidget(self.reactions_cb)
        opts.addWidget(QLabel("Diagram:"))
        self.diagram_combo = QComboBox()
        self.diagram_combo.addItems(["None", "N", "Vy", "Vz", "My", "Mz", "T"])
        self.diagram_combo.currentIndexChanged.connect(self.refresh_result_plot)
        opts.addWidget(self.diagram_combo)
        opts.addWidget(QLabel("Deflection scale:"))
        self.scale_spin = QDoubleSpinBox(); self.scale_spin.setRange(1.0, 5000.0); self.scale_spin.setValue(100.0)
        self.scale_spin.setSuffix(" ×"); self.scale_spin.valueChanged.connect(self.refresh_result_plot)
        opts.addWidget(self.scale_spin)
        opts.addStretch(1)
        l.addLayout(opts)
        # canvas + status
        split = QSplitter(Qt.Orientation.Horizontal)
        self.result_canvas = PlotCanvas(); split.addWidget(self.result_canvas)
        right = QWidget(); rv = QVBoxLayout(right)
        self.result_status = QTextEdit(); self.result_status.setReadOnly(True)
        self.result_status.setMaximumHeight(220)
        self.result_status.setFont(QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont))
        rv.addWidget(QLabel("Equilibrium and status", objectName="heading"))
        rv.addWidget(self.result_status)
        rv.addStretch(1)
        split.addWidget(right); split.setStretchFactor(0, 3); split.setStretchFactor(1, 2)
        l.addWidget(split, 1)
        # tables
        tabs = QTabWidget()
        self.res_disp_table = make_table()
        self.res_react_table = make_table()
        self.res_force_table = make_table()
        tabs.addTab(self.res_disp_table, "Displacements")
        tabs.addTab(self.res_react_table, "Reactions")
        tabs.addTab(self.res_force_table, "Member forces")
        l.addWidget(tabs, 1)
        return w

    def _page_checks(self):
        w, l = self._page("Validation & export")
        buttons = QHBoxLayout()
        for text, fn, secondary in (("Run model checks", self.validate, False),
                                     ("Open edited workbook", self.import_excel, True),
                                     ("Export Excel workbook", self.export_excel, False),
                                     ("Save model/load images", self.export_images, True)):
            b = QPushButton(text)
            if secondary:
                b.setObjectName("secondary")
            b.clicked.connect(lambda _=False, fn=fn: fn())
            buttons.addWidget(b)
        buttons.addStretch(1); l.addLayout(buttons)
        self.warn_label = QLabel(""); l.addWidget(self.warn_label)
        self.check_table = make_table(); l.addWidget(self.check_table, 1)
        return w

    def _page_report(self):
        w, l = self._page("Verification report")
        b = QPushButton("Export report..."); b.clicked.connect(lambda _=False: self.export_report())
        row = QHBoxLayout(); row.addWidget(b); row.addStretch(1); l.addLayout(row)
        self.report_view = mono_text(); l.addWidget(self.report_view, 1)
        self.console = mono_text(); self.console.setMaximumHeight(160)
        self.console.setPlaceholderText("Self-test output appears here (Tools > Run self-tests, F6)")
        l.addWidget(self.console)
        return w

    def _build_statusbar(self):
        self.lbl_sel = QLabel("Selected: 0 members, 0 nodes")
        self.lbl_lib = QLabel(""); self.lbl_time = QLabel(""); self.lbl_state = QLabel("")
        sb = self.statusBar()
        for lbl in (self.lbl_sel, self.lbl_lib, self.lbl_time, self.lbl_state):
            sb.addPermanentWidget(lbl)

    # ---------------------------------------------------------------- refresh
    def refresh_all(self):
        self._busy = True
        s = self.session
        k = s.kpis()
        for key, c in self.cards.items():
            c.value_label.setText(k[key])
        self.cards["checks"].value_label.setStyleSheet(f"font-size: 25pt; font-weight: 700; color: {GOOD if k['checks_ok'] else WARN};")
        self.cards["checks"].note_label.setText("All checks pass" if k["checks_ok"] else "Includes unverified items - review them")
        nm, ns, nu = s.library_counts()
        p = s.project
        self.subtitle_lbl.setText(f"{p['Model name'] or 'untitled'}  |  {s.us.description}  |  "
                                  f"3D model, loads, linear-elastic solver, Excel reports")
        self.overview_text.setPlainText("\n".join(self._overview_lines(k, nm, ns, nu)))
        for key, e in self.project_edits.items():
            e.setText(p[key])
        m = s.model
        for cat in core.CATEGORIES:
            cur = next(mb for mb in m.members.values() if mb.category == cat)
            for combo, ids, now in ((self.cat_section[cat], m.sections.ids(), cur.section_id),
                                     (self.cat_material[cat], m.materials.ids(), cur.material_id)):
                combo.blockSignals(True); combo.clear(); combo.addItems(ids); combo.setCurrentText(now); combo.blockSignals(False)
        self.lib_label.setText(f"Libraries: {nm} material(s), {ns} section(s); {nu} section(s) UNVERIFIED (embedded values).")
        self.load_pages = s.pages()
        idx = self.load_combo.currentIndex()
        self.load_combo.blockSignals(True); self.load_combo.clear()
        for pg in self.load_pages:
            self.load_combo.addItem(s.page_label(pg))
        self.load_combo.setCurrentIndex(max(0, min(idx, len(self.load_pages) - 1))); self.load_combo.blockSignals(False)
        for name, (headers, rows) in s.tables().items():
            if name == "Combinations":
                fill_table(self.combo_table, ["ID", "Name", "Method", "Load cases / factors", "Verification"],
                           [[c.id, c.name, c.method, ", ".join(f"LC{i}: {f:+g}" for i, f in c.factors.items()),
                             "NOT VERIFIED" if not c.verified else "Verified"] for c in m.combinations])
            fill_table(self.table_widgets[name], headers, rows)
        self._fill_checks()
        self.report_view.setPlainText(s.report())
        self.unit_combo.blockSignals(True); self.unit_combo.setCurrentText(s.us.name); self.unit_combo.blockSignals(False)
        (self.act_metric if s.us.name == "Metric" else self.act_imperial).setChecked(True)
        self.act_undo.setEnabled(bool(s.undo_stack)); self.act_redo.setEnabled(bool(s.redo_stack))
        self.lbl_lib.setText(f"  {nm} materials | {ns} sections  ")
        self.lbl_time.setText(f"  model rebuilt in {s.build_seconds * 1000:.0f} ms  ")
        self._set_state_badge(k)
        # result case combo
        self.result_case_combo.blockSignals(True); self.result_case_combo.clear()
        for cid in sorted(m.load_cases):
            tag = "" if cid in s.solved else "  (not solved)"
            self.result_case_combo.addItem(f"LC{cid}: {m.load_cases[cid].name}{tag}")
        try:
            self.result_case_combo.setCurrentIndex(sorted(m.load_cases).index(self.result_case_id))
        except ValueError:
            self.result_case_combo.setCurrentIndex(0)
        self.result_case_combo.blockSignals(False)
        self.setWindowTitle(f"{Path(s.path).name if s.path else 'untitled model'}{' *' if s.dirty else ''} - Cube Structural Solver Rev. 3")
        self._busy = False
        self._show_inspector()
        self.refresh_plots()
        self.refresh_result_plot()

    def _overview_lines(self, k, nm, ns, nu):
        s = self.session; p = s.project
        lines = [f"Model: {p['Model name'] or 'untitled'}"
                 + (f"   |   {p['Company']}" if p["Company"] else "")
                 + (f"   |   {p['Designer']}" if p["Designer"] else ""),
                 f"Unit system: {s.us.name}   |   Cube edge: {s.us.fmt('length', s.model.cube_size, 3)}",
                 f"Nodes: {k['nodes']}  |  Members: {k['members']}  |  DOFs restrained / free: {k['dofs']}",
                 f"Load cases: {k['loads']}  |  Combinations: {k['combos']}  |  Total self-weight: {k['weight']}",
                 f"Libraries: {nm} material(s), {ns} section(s), {nu} unverified", "",
                 "Analysis status:",
                 f"  Solver: {'available' if SOLVER_AVAILABLE else 'solver_rev3.py NOT FOUND'}",
                 f"  Load cases solved: {len(s.solved)} of {len(s.model.load_cases)}",
                 (f"  Last solve: {s.solve_seconds * 1000:.0f} ms"
                  if s.solve_seconds else "  No analysis performed yet - press F7 or use the Results page"),
                 "",
                 "Features available:",
                 "  - 3D node/member model with local axes, supports, releases, beta angles, 11 drawing layers",
                 "  - 9 load cases and generated LRFD/ASD combination templates",
                 "  - Linear-elastic 3D frame solver (verified against closed-form benchmarks)",
                 "  - Deformed shape, reactions, and member force diagrams (N, V, M, T)",
                 "  - Load-vector validation, workbook export/round-trip, undo/redo of every edit",
                 "",
                 "Engineering notes:",
                 "  - Benchmark suite: python solver_rev3.py --test",
                 "  - Combination factors are not verified against the printed NSCP",
                 "  - Embedded W310X38.7 / W250X49.1 properties are unverified until AISC is imported"]
        return lines

    def _set_state_badge(self, k):
        if k["checks_ok"]:
            self.lbl_state.setText("  MODEL OK  ")
            self.lbl_state.setStyleSheet(f"background:{GOOD}; color:#06210f; font-weight:700; border-radius:6px;")
        else:
            self.lbl_state.setText(f"  {k['n_attention']} TO REVIEW  ")
            self.lbl_state.setStyleSheet(f"background:{WARN}; color:#2b1d00; font-weight:700; border-radius:6px;")

    def _fill_checks(self):
        checks = self.session.checks()
        rows = [[name, "PASS" if ok else "REVIEW", detail] for name, ok, detail in checks]
        fill_table(self.check_table, ["Check", "Status", "Details"], rows)
        for r, row in enumerate(rows):
            self.check_table.item(r, 1).setForeground(QBrush(QColor(GOOD if row[1] == "PASS" else WARN)))
        passed = sum(1 for c in checks if c[1])
        self.warn_label.setText(f"Warning log: {len(checks) - passed} item(s) to review, {passed}/{len(checks)} checks passed.")
        self.warn_label.setStyleSheet(f"color:{GOOD if passed == len(checks) else WARN}; font-weight:700;")

    def refresh_plots(self, *_):
        if self._busy:
            return
        s = self.session
        hl = (set(self.sel_members), set(self.sel_nodes))
        self.model_canvas.plot(s.model, s.us, ("structure", None), grid=self.model_grid,
                               band=self.band_on, layers=self.model_layers, highlight=hl)
        self.refresh_load_plot()

    def refresh_load_plot(self, *_):
        if self._busy or not self.load_pages:
            return
        s = self.session
        idx = max(0, self.load_combo.currentIndex())
        page = self.load_pages[idx]
        hl = (set(self.sel_members), set(self.sel_nodes))
        lines = self.load_canvas.plot(s.model, s.us, page, grid=self.load_grid, band=self.band_on,
                                      layers=self.load_layers, highlight=hl)
        self.legend.setPlainText("\n".join(lines))

    # ---------------------------------------------------------------- RESULTS
    def _current_result_case(self):
        idx = self.result_case_combo.currentIndex()
        ids = sorted(self.session.model.load_cases)
        if idx < 0 or idx >= len(ids):
            return None
        return ids[idx]

    def step_result_case(self, delta):
        n = self.result_case_combo.count()
        if n:
            self.result_case_combo.setCurrentIndex((self.result_case_combo.currentIndex() + delta) % n)

    def toggle_result_grid(self, on):
        self.result_grid = bool(on); self.refresh_result_plot()

    def solve_model(self):
        if not SOLVER_AVAILABLE:
            QMessageBox.warning(self, "Solver not found",
                                "solver_rev3.py is not beside dashboard.py.\n\nPlace solver_rev3.py in the same folder and try again.")
            return
        self.nav.setCurrentRow(NAV_ITEMS.index("Results"))
        self.solve_btn.setEnabled(False)
        self.solve_btn.setText("Solving ...")
        QApplication.processEvents()
        n_ok, secs, err = self.session.solve_all()
        self.solve_btn.setEnabled(True)
        self.solve_btn.setText("▶  Solve all load cases")
        if err:
            QMessageBox.warning(self, "Solve failed", err)
        else:
            self.statusBar().showMessage(f"Solved {n_ok} load case(s) in {secs * 1000:.0f} ms", 8000)
        self.refresh_all()

    def solve_current_case(self):
        if not SOLVER_AVAILABLE:
            QMessageBox.warning(self, "Solver not found",
                                "solver_rev3.py is not beside dashboard.py.")
            return
        cid = self._current_result_case()
        if cid is None:
            return
        self.statusBar().showMessage(f"Solving LC{cid} ...")
        QApplication.processEvents()
        res = self.session.solve_case(cid)
        if res is None:
            QMessageBox.warning(self, "Solve failed", self.session.solve_error or "unknown error")
        else:
            self.statusBar().showMessage(f"Solved LC{cid}", 5000)
        self.refresh_all()

    def refresh_result_plot(self, *_):
        if self._busy:
            return
        s = self.session
        cid = self._current_result_case()
        if cid is None:
            return
        self.result_case_id = cid
        model = s.model
        us = s.us
        if cid not in s.solved:
            # draw plain structure with a hint
            self.result_canvas.ax.clear()
            core.draw_structure(self.result_canvas.ax, model, us, mode="loads", grid=self.result_grid,
                                layers=dict(core.default_layers("loads"), loads=False, diaphragm=False))
            self.result_canvas.title_obj.set_text(f"LC{cid}: {model.load_cases[cid].name} - not solved yet")
            self.result_canvas.draw_idle()
            self.result_status.setPlainText("Press Solve (F7) or the Solve button to run the analysis.")
            fill_table(self.res_disp_table, ["info"], [["not solved"]])
            fill_table(self.res_react_table, ["info"], [["not solved"]])
            fill_table(self.res_force_table, ["info"], [["not solved"]])
            return
        res = s.solved[cid]
        diagram = self.diagram_combo.currentText()
        if diagram == "None":
            diagram = None
        self.result_canvas.plot_results(model, us, res, f"LC{cid}: {model.load_cases[cid].name}",
                                        scale=self.scale_spin.value(),
                                        show_deformed=self.deformed_cb.isChecked(),
                                        show_reactions=self.reactions_cb.isChecked(),
                                        diagram=diagram, grid=self.result_grid)
        eq = res.equilibrium
        lines = [f"Load case {cid}: {model.load_cases[cid].name}",
                 f"Deformed-shape scale: {self.scale_spin.value():.0f}×",
                 "",
                 "SOLVED-STRUCTURE EQUILIBRIUM",
                 f"  sum|F| = {eq['max_F_residual']:.3e} N",
                 f"  sum|M| = {eq['max_M_residual']:.3e} N.m",
                 f"  ok = {eq['ok']}",
                 "",
                 "MAXIMA THIS CASE"]
        max_u = max(max(abs(v[k]) for k in range(3)) for v in res.displacements.values())
        max_r = max(max(abs(v[k]) for k in range(3)) for v in res.reactions.values()) if res.reactions else 0.0
        max_N = max(max(abs(v) for v in mf["N"]) for mf in res.member_forces.values())
        max_M = max(max(abs(v) for v in mf["Mz"]) for mf in res.member_forces.values())
        lines += [f"  max |translation| = {us.out('length', max_u):.4e} {us.label('length')}",
                  f"  max |reaction|    = {us.out('force', max_r):.4f} {us.label('force')}",
                  f"  max |N|           = {us.out('force', max_N):.4f} {us.label('force')}",
                  f"  max |Mz|          = {us.out('moment', max_M):.4f} {us.label('moment')}"]
        if res.warnings:
            lines += ["", "WARNINGS"] + [f"  - {w}" for w in res.warnings]
        self.result_status.setPlainText("\n".join(lines))
        # tables
        d_rows = [[nid, f"{us.out('length', d[0]):+.4e}", f"{us.out('length', d[1]):+.4e}",
                   f"{us.out('length', d[2]):+.4e}", f"{d[3]:+.3e}", f"{d[4]:+.3e}", f"{d[5]:+.3e}"]
                  for nid, d in sorted(res.displacements.items())]
        fill_table(self.res_disp_table,
                   ["Node", f"UX ({us.label('length')})", f"UY ({us.label('length')})", f"UZ ({us.label('length')})",
                    "RX (rad)", "RY (rad)", "RZ (rad)"], d_rows)
        r_rows = [[nid, f"{us.out('force', r[0]):+.4f}", f"{us.out('force', r[1]):+.4f}",
                   f"{us.out('force', r[2]):+.4f}", f"{us.out('moment', r[3]):+.4f}",
                   f"{us.out('moment', r[4]):+.4f}", f"{us.out('moment', r[5]):+.4f}"]
                  for nid, r in sorted(res.reactions.items())]
        fill_table(self.res_react_table,
                   ["Node", f"FX ({us.label('force')})", f"FY ({us.label('force')})", f"FZ ({us.label('force')})",
                    f"MX ({us.label('moment')})", f"MY ({us.label('moment')})", f"MZ ({us.label('moment')})"], r_rows)
        f_rows = []
        for mid, mf in sorted(res.member_forces.items()):
            f_rows.append([mid,
                           f"{us.out('force', mf['N'][0]):+.4f}", f"{us.out('force', mf['N'][-1]):+.4f}",
                           f"{us.out('force', max(abs(v) for v in mf['Vy'])):.4f}",
                           f"{us.out('force', max(abs(v) for v in mf['Vz'])):.4f}",
                           f"{us.out('moment', max(abs(v) for v in mf['My'])):.4f}",
                           f"{us.out('moment', max(abs(v) for v in mf['Mz'])):.4f}",
                           f"{us.out('moment', max(abs(v) for v in mf['T'])):.4f}"])
        fill_table(self.res_force_table,
                   ["Member", f"N_i ({us.label('force')})", f"N_j ({us.label('force')})",
                    f"max |Vy| ({us.label('force')})", f"max |Vz| ({us.label('force')})",
                    f"max |My| ({us.label('moment')})", f"max |Mz| ({us.label('moment')})",
                    f"max |T| ({us.label('moment')})"], f_rows)

    # ---------------------------------------------------------------- selection / inspector
    def select_items(self, members, nodes):
        self.sel_members, self.sel_nodes = set(members), set(nodes)
        txt = f"Selected: {len(self.sel_members)} members, {len(self.sel_nodes)} nodes"
        self.sel_label.setText(txt); self.lbl_sel.setText("  " + txt + "  ")
        self._show_inspector(); self.refresh_plots()

    def clear_selection(self):
        self.select_items(set(), set())

    def _show_inspector(self):
        s = self.session; m = s.model; us = s.us
        self.sel_members = {i for i in self.sel_members if i in m.members}
        self.sel_nodes = {i for i in self.sel_nodes if i in m.nodes}
        if len(self.sel_nodes) == 1 and not self.sel_members:
            n = m.nodes[next(iter(self.sel_nodes))]
            self.n_title.setText(f"<b>Node N{n.id}</b>")
            self.n_coord.setText(f"X {us.out('length', n.xyz[0]):.3f}, Y {us.out('length', n.xyz[1]):.3f}, "
                                 f"Z {us.out('length', n.xyz[2]):.3f} {us.label('length')}")
            self.n_dofs.setText(f"{n.dofs[0]} - {n.dofs[-1]}  (UX UY UZ RX RY RZ)")
            self.n_support.setCurrentText(n.support or "None")
            self.n_restr.setText(", ".join(d for d, r in zip(core.DOF_NAMES, n.restraints) if r) or "none (all free)")
            self.inspector.setCurrentIndex(1)
        elif len(self.sel_members) == 1 and not self.sel_nodes:
            mb = m.members[next(iter(self.sel_members))]
            self.m_title.setText(f"<b>Member M{mb.id}</b>  ({mb.category})")
            self.m_info.setText(f"N{mb.i} -> N{mb.j},  L = {us.fmt('length', mb.length)}")
            for combo, ids, cur in ((self.m_section, m.sections.ids(), mb.section_id),
                                     (self.m_material, m.materials.ids(), mb.material_id)):
                combo.blockSignals(True); combo.clear(); combo.addItems(ids); combo.setCurrentText(cur); combo.blockSignals(False)
            self.m_beta.setValue(mb.beta_deg)
            for (e, k), cb in self.m_rel.items():
                cb.setChecked(k in mb.releases[e])
            self.m_axes.setText("\n".join(f"{nm} = ({v[0]:+.3f}, {v[1]:+.3f}, {v[2]:+.3f})" for nm, v in zip("xyz", mb.axes)))
            self.inspector.setCurrentIndex(2)
        else:
            self.inspector.setCurrentIndex(0)

    def on_find(self):
        members, nodes, msg = self.session.find(self.find_edit.text())
        self.select_items(members, nodes)
        self.model_tabs.setCurrentIndex(2)
        self.statusBar().showMessage(msg, 6000)

    def focus_find(self):
        self.nav.setCurrentRow(2); self.model_tabs.setCurrentIndex(2); self.find_edit.setFocus()

    def on_table_selected(self, table_name, kind):
        t = self.table_widgets[table_name]
        rows = t.selectionModel().selectedRows()
        if rows and not self._busy:
            ident = int(t.item(rows[0].row(), 0).text())
            self.select_items({ident} if kind == "member" else set(), {ident} if kind == "node" else set())

    def on_combo_double(self, row, col):
        ident = int(self.combo_table.item(row, 0).text())
        for i, pg in enumerate(self.load_pages):
            if pg == ("combo", ident):
                self.load_combo.setCurrentIndex(i); self.nav.setCurrentRow(3); return

    def step_load(self, d):
        n = self.load_combo.count()
        if n:
            self.load_combo.setCurrentIndex((self.load_combo.currentIndex() + d) % n)

    # ---------------------------------------------------------------- view controls
    def set_view(self, key):
        self.model_canvas.set_view(key)

    def zoom(self, factor):
        self.model_canvas.zoom_by(factor)

    def set_layer(self, layers, key, on):
        layers[key] = bool(on); self.refresh_plots()

    def toggle_grid(self, on):
        self.model_grid = bool(on); self.refresh_plots()

    def toggle_load_grid(self, on):
        self.load_grid = bool(on); self.refresh_plots()

    def toggle_band(self, on):
        self.band_on = bool(on); self.refresh_plots()

    # ---------------------------------------------------------------- edits
    def _guard(self, fn, ok_msg):
        try:
            fn()
        except Exception as exc:
            QMessageBox.warning(self, "Cannot apply", f"{type(exc).__name__}: {exc}")
            self.refresh_all(); return
        self.refresh_all()
        self.statusBar().showMessage(ok_msg, 6000)

    def apply_member(self):
        if len(self.sel_members) != 1:
            return
        mid = next(iter(self.sel_members))
        rel = {e: {k for (ee, k), cb in self.m_rel.items() if ee == e and cb.isChecked()} for e in ("i", "j")}
        self._guard(lambda: self.session.edit_member(mid, self.m_section.currentText(),
                                                      self.m_material.currentText(), self.m_beta.value(), rel),
                    f"Applied changes to M{mid}")

    def apply_node(self):
        if len(self.sel_nodes) != 1:
            return
        nid, txt = next(iter(self.sel_nodes)), self.n_support.currentText()
        self._guard(lambda: self.session.edit_node_support(nid, None if txt == "None" else txt),
                    f"Support at N{nid} set to {txt}")

    def apply_project(self):
        data = {k: e.text() for k, e in self.project_edits.items()}
        self._guard(lambda: self.session.edit_project(data), "Project information updated")

    def apply_categories(self):
        data = {cat: (self.cat_section[cat].currentText(), self.cat_material[cat].currentText())
                for cat in core.CATEGORIES}
        self._guard(lambda: self.session.assign_category(data), "Sections assigned by category")

    def edit_load_setup(self):
        dlg = LoadSetupDialog(self, self.session.setup, self.session.temp_members)
        if dlg.exec():
            try:
                setup, members = dlg.result_values()
            except ValueError as exc:
                QMessageBox.warning(self, "Invalid input", str(exc)); return
            self._guard(lambda: self.session.edit_load_setup(setup, members),
                        "Load setup updated; load cases and combinations rebuilt")

    def undo(self):
        label = self.session.undo()
        if label:
            self.refresh_all(); self.statusBar().showMessage(f"Undone: {label}", 6000)

    def redo(self):
        label = self.session.redo()
        if label:
            self.refresh_all(); self.statusBar().showMessage(f"Redone: {label}", 6000)

    def set_units(self, name):
        if name in core.UNIT_SYSTEMS and name != self.session.us.name:
            self.session.set_units(name); self.refresh_all()
            self.statusBar().showMessage(f"Display units: {self.session.us.description}", 5000)

    # ---------------------------------------------------------------- files
    def _confirm_discard(self):
        if not self.session.dirty:
            return True
        r = QMessageBox.question(self, "Unsaved changes", "Discard the unsaved changes?",
                                 QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        return r == QMessageBox.StandardButton.Yes

    def new_model(self):
        if self._confirm_discard():
            self.session.reset(); self.clear_selection(); self.refresh_all()

    def import_excel(self):
        if not self._confirm_discard():
            return
        path, _ = QFileDialog.getOpenFileName(self, "Open edited solver workbook", "", "Excel Workbook (*.xlsx)")
        if path:
            self.open_path(path)

    def open_path(self, path):
        try:
            self.session.load_workbook(path)
        except Exception as exc:
            QMessageBox.critical(self, "Workbook import failed", f"{type(exc).__name__}: {exc}")
            return
        self.sel_members, self.sel_nodes = set(), set()
        self.refresh_all()
        QMessageBox.information(self, "Workbook loaded",
                                f"Model inputs loaded from:\n{path}\n\nReview the model checks and warnings before use.")

    def save_workbook(self):
        if self.session.path is None:
            self.export_excel()
        else:
            self._save_to(self.session.path)

    def export_excel(self):
        default = f"cube_solver_rev3_{self.session.us.name}.xlsx"
        path, _ = QFileDialog.getSaveFileName(self, "Export solver workbook", default, "Excel Workbook (*.xlsx)")
        if path:
            self._save_to(path)

    def _save_to(self, path):
        try:
            errs = self.session.save_workbook(path)
        except Exception as exc:
            QMessageBox.critical(self, "Export failed", f"{type(exc).__name__}: {exc}")
            return
        self.refresh_all()
        QMessageBox.information(self, "Export complete",
                                f"Workbook saved:\n{path}\n\nRound-trip verification: "
                                + ("PASS" if not errs else "\n".join(errs[:10])))

    def export_images(self):
        folder = QFileDialog.getExistingDirectory(self, "Choose image output folder")
        if not folder:
            return
        s = self.session
        combos = QMessageBox.question(self, "Combinations",
                                      f"Also export the {len(s.model.combinations)} combination images?\n"
                                      f"(No = structure and load cases only)",
                                      QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes
        try:
            todo = [p for p in s.pages() if combos or p[0] != "combo"]
            for k, p in enumerate(todo, 1):
                self.statusBar().showMessage(f"Rendering {k}/{len(todo)}: {s.page_label(p)}")
                QApplication.processEvents()
                core.render_page_png(s.model, s.us, p, str(Path(folder) / core.page_filename(p)),
                                     self.band_on, self.load_grid,
                                     self.load_layers if p[0] != "structure" else self.model_layers)
        except Exception as exc:
            QMessageBox.critical(self, "Image export failed", f"{type(exc).__name__}: {exc}"); return
        QMessageBox.information(self, "Images saved", f"Saved {len(todo)} PNG files to:\n{folder}")

    def export_report(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save report", "cube_rev3_verification_report.txt", "Text (*.txt)")
        if path:
            Path(path).write_text(self.session.report(), encoding="utf-8")
            self.statusBar().showMessage(f"Report written to {path}", 6000)

    def import_aisc(self):
        path, _ = QFileDialog.getOpenFileName(self, "AISC shapes database", "", "Excel Workbook (*.xlsx)")
        if path:
            self._guard(lambda: self.session.import_aisc(path),
                        "AISC section properties imported for every assigned section")

    # ---------------------------------------------------------------- tools, help, close
    def validate(self):
        self.refresh_all(); self.nav.setCurrentRow(NAV_ITEMS.index("Validation & Export"))
        att = [c for c in self.session.checks() if not c[1]]
        self.statusBar().showMessage("All checks pass" if not att else
                                     f"{len(att)} item(s) to review - see the warning log", 8000)

    def run_tests(self):
        if self.proc is not None and self.proc.state() != QProcess.ProcessState.NotRunning:
            return
        self.console.clear(); self.nav.setCurrentRow(NAV_ITEMS.index("Report"))
        self.act_tests.setEnabled(False)
        self.proc = QProcess(self)
        self.proc.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.proc.readyReadStandardOutput.connect(self._on_test_output)
        self.proc.finished.connect(lambda *_: self._on_tests_finished())
        self.proc.start(sys.executable, [str(Path(core.__file__).resolve()), "--test"])
        self.statusBar().showMessage("Running self-tests in the background...")

    def _on_test_output(self):
        self.console.append(bytes(self.proc.readAllStandardOutput()).decode("utf-8", errors="replace").rstrip())

    def _on_tests_finished(self):
        self._on_test_output()
        self.act_tests.setEnabled(True)
        lines = self.console.toPlainText().strip().splitlines()
        last = next((ln for ln in reversed(lines) if "tests passed" in ln), "finished (no summary found)")
        self.session.tests_summary = last.strip() + " (cube_solver_rev3.py --test)"
        self.report_view.setPlainText(self.session.report())
        self.statusBar().showMessage(f"Self-tests: {last.strip()}", 10000)

    def show_shortcuts(self):
        lines = [f"{a.shortcut().toString():<14} {a.text().replace('&', '')}"
                 for a in self.actions_list if not a.shortcut().isEmpty()]
        lines += ["Mouse drag      rotate the 3D view", "Mouse wheel     zoom the 3D view"]
        QMessageBox.information(self, "Keyboard shortcuts", "\n".join(lines))

    def show_about(self):
        QMessageBox.information(self, "About",
                                f"Cube Structural Solver Dashboard\nEngine: cube_solver_rev3.py ({core.REV})\n"
                                f"Solver: solver_rev3.py ({'loaded' if SOLVER_AVAILABLE else 'NOT FOUND'})\n\n"
                                "The solver is verified against closed-form benchmarks.\n"
                                "Run: python solver_rev3.py --test\n\n"
                                "NSCP combination factors and embedded section properties are flagged as unverified.")

    def closeEvent(self, event):
        if self.session.dirty:
            r = QMessageBox.question(self, "Unsaved changes", "Quit and discard the unsaved changes?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if r != QMessageBox.StandardButton.Yes:
                event.ignore(); return
        event.accept()


def main():
    ap = argparse.ArgumentParser(description="Cube Solver Dashboard")
    ap.add_argument("--input", help="model workbook to open at start-up")
    ap.add_argument("--units", help="Metric or Imperial")
    args, qt_args = ap.parse_known_args()
    app = QApplication([sys.argv[0]] + qt_args)
    app.setStyle("Fusion")
    win = Dashboard()
    if args.input:
        win.open_path(args.input)
    if args.units:
        win.set_units(args.units.capitalize())
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    import numpy as np  # noqa: E402  (only needed for the results drawing)
    main()