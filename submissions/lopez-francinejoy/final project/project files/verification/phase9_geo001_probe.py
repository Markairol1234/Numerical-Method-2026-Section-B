"""Controlled GEO-001 replay on the accepted model through bridge_app.main."""
from dataclasses import replace
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PyQt6.QtCore import QPoint, QPointF, QSettings, Qt, QTimer
from PyQt6.QtGui import QVector3D
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bridge_app as gui
import bridge_core as core


def replay(window):
    window.showMaximized()
    window.tabs.setCurrentWidget(window.tab_model)
    capture = ROOT / "verification/phase9_geo001_captures"
    capture.mkdir(exist_ok=True)
    config = replace(window.model_view_settings, projection="Orthographic", display_mode="Wireframe",
                     members_visible=True, grid=False, show_global_axes=False, pin_symbols=True,
                     show_nodes=False, show_load_arrows=False, renderer="OpenGL")
    window._apply_model_view_settings(config)
    QTest.qWait(250)
    assert core.DATA_DIR.resolve() == ROOT / "model_data"
    core.require_current_database()
    print(window._result_provenance()["project"], window._result_provenance()["model_revision"])
    print("Orthographic undeformed wireframe, members and supports visible, node markers and loads hidden.")
    endpoints = [(gui._pt(core.NODES[i]), gui._pt(core.NODES[j])) for _, i, j in core.MEMBERS]
    expected = {tuple(sorted(pair)) for pair in endpoints}
    absent = [(426, 511), (644, 729)]
    for renderer in ("OpenGL", "Matplotlib"):
        window._apply_model_view_settings(replace(config, renderer=renderer))
        QTest.qWait(180)
        assert window._active_renderer == renderer
        if renderer == "OpenGL":
            view = window._renderer_widgets["OpenGL"]
            assert view.isValid() and view._show_members and len(view._member_ids) == len(expected)
            drawn = {tuple(sorted(tuple(round(float(x), 3) for x in point) for point in pair))
                     for pair in view._member_points}
            rounded = {tuple(sorted(tuple(round(float(x), 3) for x in p) for p in pair))
                       for pair in expected}
            assert drawn == rounded
        else:
            view = window.model_canvas
            axes = window.model_axes
            artists = [art for art in axes.collections if art.get_gid() == "fb_members"]
            assert artists and all(art.get_visible() for art in artists)
            drawn = {tuple(sorted(map(tuple, pair))) for art in artists for pair in art._segments3d}
            assert drawn == expected
        for side, x, member in (("min-X", 0, "M1182"), ("max-X", 1457.2, "M1434")):
            window._select_structural_entity(None)
            if renderer == "OpenGL":
                view.setCameraPosition(pos=QVector3D(x+40 if x == 0 else x-40, 0, 52),
                                       distance=145, elevation=9, azimuth=-84)
            else:
                axes.view_init(elev=9, azim=-84)
                low = x - (19 if x == 0 else 99)
                axes.set(xlim=(low, low+118), ylim=(-23, 23), zlim=(36, 86))
                axes.set_box_aspect((118, 46, 50), zoom=1.15)
                view.draw()
            QTest.qWait(180)
            assert view.grab().save(str(capture / f"{renderer}-{side}.png"))
            if renderer == "OpenGL":
                index = view._member_ids.index(member)
                a, b = view._member_points[index]
                coords = view._project_points([(1-f)*a+f*b for f in (.3,.4,.5,.6,.7,.8)])[0]
                points = [QPoint(*map(round, pair)) for pair in coords]
                pos = next(p for p in points if view.rect().contains(p) and view.pick_entity(QPointF(p)) == member)
            else:
                ratio = view.device_pixel_ratio
                points = [QPoint(round(px/ratio), round(view.height()-py/ratio))
                          for (kind, key), (px, py) in zip(window._model_hit_items, window._model_hit_positions)
                          if kind == "member" and key == member]
                pos = next(p for p in points if view.rect().contains(p) and window._pick_model_entity(
                    p.x()*ratio, (view.height()-p.y())*ratio) == member)
            QTest.mouseClick(view, Qt.MouseButton.LeftButton, pos=pos)
            assert window._selected == member and member in window.detail.toPlainText()
            QTest.mouseDClick(view, Qt.MouseButton.LeftButton, pos=pos)
            report = window._member_report
            assert report.member.currentText() == member and report.isVisible()
            report.close()
            print(renderer, side, member, "pick and double-click report passed", flush=True)
        print(renderer, len(drawn), "wireframe segments match the complete analytical member table.", flush=True)
    assert all(tuple(sorted(gui._pt(core.NODES[n]) for n in pair)) not in expected for pair in absent)


def run(folder):
    original = gui.SolverApp
    def create_window():
        window = original()
        def inspect():
            code = 0
            try:
                replay(window)
            except Exception:
                import traceback
                traceback.print_exc()
                code = 1
            finally:
                window.close()
                QApplication.instance().exit(code)
        QTimer.singleShot(0, inspect)
        return window
    settings = QSettings(str(folder / "prefs.ini"), QSettings.Format.IniFormat)
    with patch("bridge_app.SolverApp", create_window), patch("bridge_app.QSettings", return_value=settings), patch("structural_workspace.QSettings", return_value=settings), patch("detail_dialogs.QSettings", return_value=settings):
        gui.main()


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        run(Path(folder))
