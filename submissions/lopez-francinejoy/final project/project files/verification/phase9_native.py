"""Controlled native Phase 9 checks using temporary copies and isolated preferences."""
import csv
import os
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def run(base):
    project = base / "reference"
    shutil.copytree(ROOT / "model_data", project)
    os.environ["FORTH_BRIDGE_MODEL_DATA"] = str(project)
    from PyQt6.QtCore import QSettings
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtTest import QTest
    import bridge_app as gui
    import member_reporting as data
    from detail_dialogs import MemberDialog, QuantityDialog
    import detail_exports as out
    from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg

    app = QApplication([])
    prefs = QSettings(str(base/"prefs.ini"),QSettings.Format.IniFormat)
    with patch("bridge_app.QSettings",return_value=prefs), patch("structural_workspace.QSettings",return_value=prefs), patch("detail_dialogs.QSettings",return_value=prefs):
        w = gui.SolverApp()
        w.showMaximized()
        QTest.qWait(120)
        w.run_analysis()
        assert w._analysis_state()=="current"
        captures = ROOT/"verification"
        md = captures/"phase9_member_detail_captures"
        mq = captures/"phase9_material_takeoff_captures"
        md.mkdir(exist_ok=True)
        mq.mkdir(exist_ok=True)
        samples = captures/"phase9_report_samples"
        samples.mkdir(exist_ok=True)
        sample_output = base / "exports"
        sample_output.mkdir()
        from dataclasses import replace
        from project_workspace import ProjectWorkspace
        from PyQt6.QtWidgets import QFileDialog
        start = perf_counter()
        d = MemberDialog(w,"M1")
        d.show()
        QTest.qWait(80)
        scale = round(d.devicePixelRatioF()*100)
        print("Native DPR",scale/100,"report seconds",perf_counter()-start,flush=True)
        assert d.detail and d.detail["geometry"]["member"]=="M1",d.status.text()
        assert len(d.findChild(FigureCanvasQTAgg).figure.axes)==8
        assert d.grab().save(str(md/f"{scale}-Member.png"))
        start = perf_counter()
        d.step(1)
        assert d.detail["geometry"]["member"]==w._selected=="M2"
        d.step(-1)
        print("Two member navigation steps",perf_counter()-start)
        current = d.detail
        statuses = {r["category"]:r["resistance"] for r in current["assessment"]}
        assert len(statuses)==8 and all(v is None for v in statuses.values())
        if scale==125:
            for method in ("LRFD","ASD","Basic"):
                key = next(k for k,v in w._result_scenarios().items() if v[1]==method)
                d.scenario.setCurrentIndex(next(i for i in range(d.scenario.count()) if d.scenario.itemData(i)==key))
                assert d.detail["metadata"]["scenario_id"]==key[1]
            d.scenario.setCurrentIndex(next(i for i in range(d.scenario.count()) if d.scenario.itemData(i)==("case",9)))
            assert any(r["kind"]=="temperature_loads" for r in d.detail["loads"])
            start=perf_counter()
            d.scope.setCurrentText("Basic cases")
            assert d.envelope and d.detail
            print("Basic-case envelope seconds",perf_counter()-start)
            assert d.grab().save(str(md/"125-Envelope.png"))
            for tab in (0,3,4,6):
                d.tabs.setCurrentIndex(tab)
                assert d.grab().save(str(md/f"125-Detail-{tab}.png"))
            with patch.object(QFileDialog,"getSaveFileName",return_value=(str(sample_output/"Member-M1.pdf"),"PDF")):
                d.export()
            assert (sample_output/"Member-M1.pdf").is_file()
            shutil.copyfile(sample_output/"Member-M1.pdf", samples/"Member-M1.pdf")
            for name,rows in (("stations",d.detail["stations"]),("extrema",d.detail["extrema"]),("envelope",d.envelope)):
                path=base/(name+".csv")
                d.export_kind.setCurrentText({"stations":"Station CSV","extrema":"Extrema CSV","envelope":"Envelope CSV"}[name])
                with patch.object(QFileDialog,"getSaveFileName",return_value=(str(path),"CSV")):
                    d.export()
                with path.open(encoding="utf-8-sig") as stream:
                    recorded=list(csv.DictReader(stream))
                assert len(recorded)==len(rows)
                key={"stations":"Dz_mm","extrema":"signed_value","envelope":"min"}[name]
                assert float(recorded[-1][key])==rows[-1][key]
                print(name,len(rows))
        d.close()
        d.reload_guard.stop()
        start=perf_counter()
        q=QuantityDialog(w)
        q.show()
        QTest.qWait(80)
        print("Take-off open seconds",perf_counter()-start,q.snapshot["total"],q.snapshot["difference_kN"])
        assert len(q.groups)==14 and len(q.visible)==2008
        assert q.grab().save(str(mq/f"{scale}-Takeoff.png"))
        if scale==125:
            q.export_kind.setCurrentText("Summary PDF")
            with patch.object(QFileDialog,"getSaveFileName",return_value=(str(sample_output/"Material-Takeoff.pdf"),"PDF")):
                q.export()
            assert (sample_output/"Material-Takeoff.pdf").is_file()
            shutil.copyfile(sample_output/"Material-Takeoff.pdf",samples/"Material-Takeoff.pdf")
            q.section.setCurrentIndex(1)
            assert 0<len(q.visible)<2008 and len(q.groups)==1
            assert abs(sum(r["weight_kN"] for r in q.visible)-q.groups[0]["weight_kN"])<1e-6
            for name,rows in (("grouped",q.groups),("detailed",q.visible)):
                path=base/(name+".csv")
                q.export_kind.setCurrentText("Grouped CSV" if name=="grouped" else "Detailed CSV")
                with patch.object(QFileDialog,"getSaveFileName",return_value=(str(path),"CSV")):
                    q.export()
                with path.open(encoding="utf-8-sig") as stream:
                    records=list(csv.DictReader(stream))
                assert float(records[-1]["weight_kN"])==rows[-1]["weight_kN"]
                print(name,len(rows))
            q.tabs.setCurrentIndex(3)
            assert q.grab().save(str(mq/"125-Reconciliation.png"))
            q.tabs.setCurrentIndex(1)
            assert q.grab().save(str(mq/"125-Members.png"))
            q.tabs.setCurrentIndex(0)
            view=q.tabs.currentWidget()
            view.selectRow(0)
            q.select_model()
            ids=w._quantity_selection_ids()
            assert len(ids)==len(q.visible) and w._renderer_widgets["OpenGL"]._selected_id==ids
            assert w.grab().save(str(mq/"125-Group.png"))
            w._apply_model_view_settings(replace(w.model_view_settings, renderer="Matplotlib"))
            w._show_quantity_members(ids)
            assert len(w._model_selection_artist._segments3d)==len(ids)
            w._select_structural_entity("M1")
            assert not w._quantity_selection_ids()
            edit=ProjectWorkspace.open(project)
            record=dict(edit.rows["nodes.csv"][0])
            record["z_m"]=str(float(record["z_m"])+.05)
            edit.edit("nodes.csv",0,record)
            edit.save()
            assert w._analysis_state()=="stale"
            try:
                d.ensure_current()
            except ValueError:
                pass
            else:
                raise AssertionError("Stale report accepted")
            revised=data.takeoff(w)
            assert revised["model_revision"]!=q.snapshot["model_revision"]
            assert revised["total"]["length_m"]!=q.snapshot["total"]["length_m"]
            assert revised["c1_mag_kN"] is None
            print("Both renderer group selections, stale export rejection and saved-edit quantity update passed.")
        q.close()
        w.close()
        app.processEvents()


if __name__=="__main__":
    with TemporaryDirectory() as folder:
        run(Path(folder))

