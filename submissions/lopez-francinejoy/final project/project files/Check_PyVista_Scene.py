"""Checks the PyVista drawing code WITHOUT needing PyVista or a GPU.

It runs SolverApp._draw_pyvista_scene against a strict fake of the PyVista API
(unknown keyword arguments, bad connectivity, or mismatched array lengths all
fail), and also checks the Matplotlib fallback and Quick Find.

Run:  python check_pyvista_scene.py      (needs PyQt6 + the project files)
"""
import os
import sys
import time
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.chdir(HERE)
import numpy as np
import bridge_app as app

# ------------------------------------------------------------------ strict fake PyVista
def _cells(flat):
    n, i = 0, 0
    flat = np.asarray(flat)
    while i < len(flat):
        k = int(flat[i]); i += k + 1; n += 1
    assert i == len(flat), "malformed connectivity array"
    return n
class FakeMesh:
    def __init__(self, points, faces=None):
        self.points = np.asarray(points, float); assert self.points.ndim == 2 and self.points.shape[1] == 3
        self.faces = None if faces is None else np.asarray(faces)
        if self.faces is not None:
            assert self.faces.dtype.kind in "iu"
            self._check(self.faces, len(self.points))
        self._lines = None; self.point_data = {}; self.cell_data = {}
    @staticmethod
    def _check(flat, npts):
        i = 0
        while i < len(flat):
            k = int(flat[i]); idx = flat[i+1:i+1+k]; assert len(idx) == k and idx.min() >= 0 and idx.max() < npts, "bad index"; i += k + 1
    @property
    def lines(self): return self._lines
    @lines.setter
    def lines(self, v):
        v = np.asarray(v); assert v.dtype.kind in "iu"; self._check(v, len(self.points)); self._lines = v
    @property
    def n_cells(self):
        if self.faces is not None: return _cells(self.faces)
        if self._lines is not None: return _cells(self._lines)
        return len(self.points)            # PyVista makes one vertex cell per point
class FakeView:
    ALLOWED = {"scalars","rgb","smooth_shading","opacity","name","color","line_width","point_size","render_points_as_spheres","reset_camera"}
    def __init__(self, reject=()):
        self.reject = set(reject); self.meshes = []; self.calls = []; self._cam = "default-cam"; self.camera_sets = 0
    def clear(self): self.calls.append("clear"); self.meshes.clear()
    def set_background(self, c): self.bg = c
    def add_mesh(self, mesh, **kw):
        bad = (set(kw) - self.ALLOWED) | (set(kw) & self.reject)
        if bad: raise TypeError(f"unexpected keyword(s) {sorted(bad)}")
        sc = kw.get("scalars")
        if sc is not None:
            arr = mesh.point_data.get(sc, mesh.cell_data.get(sc)); assert arr is not None, "scalars array missing"
            expected = len(mesh.points) if sc in mesh.point_data else mesh.n_cells
            assert len(arr) == expected, f"scalars length {len(arr)} != {expected}"
            if kw.get("rgb"): assert np.asarray(arr).shape[1] == 3 and np.asarray(arr).dtype == np.uint8
        self.meshes.append((mesh, kw)); return object()
    def add_point_labels(self, pts, labels, font_size=None, show_points=None):
        assert len(pts) == len(labels); self.calls.append(("labels", len(labels)))
    def set_camera_position(self, v): self.calls.append(("iso", v)); self._cam = "iso-cam"
    def reset_camera(self, bounds=None): assert bounds is None or len(bounds) == 6; self.calls.append(("reset", bounds))
    def render(self): self.calls.append("render")
    @property
    def camera_position(self): return self._cam
    @camera_position.setter
    def camera_position(self, v): self.camera_sets += 1; self._cam = v
    def enable_anti_aliasing(self): self.calls.append("aa")
    def add_axes(self): self.calls.append("axes")
fake_pv = types.SimpleNamespace(PolyData=FakeMesh, Sphere=lambda radius, center: FakeMesh(np.array([center]) + 0.0))
S = app.SolverApp

def harness(**over):
    h = types.SimpleNamespace(
        _pyvista_module=fake_pv, _pyvista_camera_ready=False, model_view_settings=app.ViewSettings(),
        _display_force_diagram_segments={}, _display_deflected_segments=(), _selected=None,
        _model_text_labels=[], _current_member_forces=None, _active_renderer="PyVista")
    h._model_member_colors = types.MethodType(S._model_member_colors, h)
    h._axial_force_color = S._axial_force_color
    h._pyvista_add_mesh = S._pyvista_add_mesh
    h._draw_pyvista_scene = types.MethodType(S._draw_pyvista_scene, h)
    for k, v in over.items(): setattr(h, k, v)
    return h
bounds = app._model_display_bounds()
names = lambda view: [kw.get("name") for _m, kw in view.meshes]
M = len(app.MEMBERS)

# 1) wireframe: first draw sets the camera, second draw KEEPS it
h = harness(); v = FakeView()
h._draw_pyvista_scene(v, bounds, [])
print("wireframe actors:", names(v))
assert names(v) == ["members", "supports"]
members = v.meshes[0][0]; assert members.n_cells == M and len(members.cell_data["member_colors"]) == M
assert ("iso", "iso") in v.calls and any(c[0] == "reset" for c in v.calls if isinstance(c, tuple)) and h._pyvista_camera_ready
v._cam = "USER-ROTATED-CAMERA"
h._draw_pyvista_scene(v, bounds, [])
assert v.camera_sets == 1 and v._cam == "USER-ROTATED-CAMERA" and sum(1 for c in v.calls if isinstance(c, tuple) and c[0] == "iso") == 1
print("camera preserved across redraw: OK")

# 2) rendered tubes with pullback + transparency + nodes
h = harness(); h.model_view_settings.display_mode = "Rendered"; h.model_view_settings.end_pullback = True
h.model_view_settings.percent_of_length = 10; h.model_view_settings.transparency = 25; h.model_view_settings.show_nodes = True
v = FakeView(); t = time.perf_counter(); h._draw_pyvista_scene(v, bounds, []); dt = time.perf_counter() - t
print("rendered actors:", names(v), f"| scene build {dt*1000:.0f} ms for {M} members")
tube, kw = v.meshes[0]
assert len(tube.points) == M * 2 * 8 and len(tube.point_data["member_colors"]) == len(tube.points) and kw["opacity"] == 0.75 and kw["smooth_shading"]
assert "nodes" in names(v) and "supports" in names(v)

# 3) overlays, batched arrows, selection, labels
arrows = [((0, 0, 0), (0, 0, -2), "#8A4F24"), ((5, 0, 0), (5, 0, -3), "#8A4F24"), ((9, 1, 1), (12, 1, 1), "#3478C8")]
h = harness(_display_force_diagram_segments={"#C62828": [((0, 0, 0), (1, 1, 1))], "#2878B5": []},
            _display_deflected_segments=(((0, 0, 0), (0.1, 0, 0)),), _model_text_labels=[((i, 0, 0), f"L{i}") for i in range(600)])
v = FakeView(); h._draw_pyvista_scene(v, bounds, arrows)
print("overlay actors:", names(v))
assert names(v).count("arrows-#8A4F24") == 1 and "arrow-heads-#3478C8" in names(v) and "deflected" in names(v) and "force-diagram-#C62828" in names(v)
assert "force-diagram-#2878B5" not in names(v)
assert ("labels", 400) in v.calls                      # capped
assert v.meshes[[n for n in names(v)].index("arrow-heads-#8A4F24")][0].n_cells == 2 * 5       # 2 arrows x (4 tris + base)
# selection: a member and a node
h = harness(_selected="M1443"); v = FakeView(); h._draw_pyvista_scene(v, bounds, [])
sel = [m for m, kw in v.meshes if kw.get("name") == "selection"]; assert len(sel) == 1 and len(sel[0].points) == 16
h = harness(_selected=642); v = FakeView(); h._draw_pyvista_scene(v, bounds, []); assert "selection" in names(v)
h = harness(_selected="M99999"); v = FakeView(); h._draw_pyvista_scene(v, bounds, []); assert "selection" not in names(v)
print("selection highlight member/node/unknown: OK")

# 4) older PyVista lacking a kwarg: retried without it, not a crash
h = harness(); h.model_view_settings.display_mode = "Rendered"
v = FakeView(reject={"smooth_shading", "reset_camera"}); h._draw_pyvista_scene(v, bounds, [])
assert "members" in names(v) and "smooth_shading" not in v.meshes[0][1]
print("kwarg degradation: OK")

# 5) a failing draw falls back instead of crashing
rec = []
h = harness(); 
bad = FakeView(); bad.add_mesh = lambda *a, **k: (_ for _ in ()).throw(ValueError("simulated VTK failure"))
h._renderer_widgets = {"PyVista": bad}
h._fall_back_to_matplotlib = lambda renderer, exc: rec.append((renderer, str(exc)))
S._update_alternative_renderer(h, bounds, [])
print("fallback triggered:", rec); assert rec == [("PyVista", "simulated VTK failure")]
h2 = types.SimpleNamespace(model_view_settings=app.ViewSettings(renderer="PyVista"), _active_renderer="Matplotlib"); calls = []
h2._set_model_renderer = lambda r: calls.append(r)
shown = []
app.QMessageBox = types.SimpleNamespace(warning=lambda *a, **k: shown.append(a[2]), Icon=None)
S._fall_back_to_matplotlib(h2, "PyVista", RuntimeError("boom"))
assert len(shown) == 1 and "RuntimeError: boom" in shown[0] and "Matplotlib" in shown[0]
assert h2.model_view_settings.renderer == "Matplotlib" and calls == ["Matplotlib"]
h3 = harness(_active_renderer="Matplotlib"); S._update_alternative_renderer(h3, bounds, [])   # no-op, no error

# 6) Quick Find
class Edit:
    def __init__(self, t): self.t = t
    def text(self): return self.t
class Rec:
    def __init__(self): self.text = ""
    def setText(self, t): self.text = t
def qf(text, renderer="PyVista"):
    log = []; v = FakeView()
    h = types.SimpleNamespace(quick_find_edit=Edit(text), quick_find_status=Rec(), _selected=None, _active_renderer=renderer,
        _renderer_widgets={"PyVista": v, "OpenGL": types.SimpleNamespace(fit_all=lambda b: log.append(("gl", b)))},
        _show_detail=lambda i: log.append(("detail", i)), _draw_model=lambda: log.append("draw"))
    h._focus_renderer_on = types.MethodType(S._focus_renderer_on, h)
    S._quick_find(h); return h, log, v
h, log, v = qf("m1443, n642, zzz")
print("quick find:", h._selected, "|", h.quick_find_status.text); assert h._selected == "M1443" and "also found: N642" in h.quick_find_status.text and "not found: ZZZ" in h.quick_find_status.text
assert ("detail", "M1443") in log and "draw" in log and any(c[0] == "reset" for c in v.calls if isinstance(c, tuple))
h, log, v = qf("n642"); assert h._selected == 642 and h.quick_find_status.text == "Selected N642"
h, log, v = qf("nothing"); print("no match:", h.quick_find_status.text); assert h._selected is None and h.quick_find_status.text.startswith("No match")
h, log, v = qf("M5", "OpenGL"); assert any(isinstance(c, tuple) and c[0] == "gl" and len(c[1]) == 3 for c in log)
h, log, v = qf("M5", "Matplotlib"); assert h._selected == "M5" and not v.calls          # highlight only, no camera call
print("ALL PYVISTA SCENE CHECKS PASSED")