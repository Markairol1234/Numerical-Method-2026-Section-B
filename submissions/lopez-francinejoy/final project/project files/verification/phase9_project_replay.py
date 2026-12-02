"""Separate native application processes reload a changed project with overlapping IDs."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def visit(project, destination):
    os.environ["FORTH_BRIDGE_MODEL_DATA"] = str(project)
    from PyQt6.QtCore import QSettings, QTimer
    from PyQt6.QtWidgets import QApplication
    from detail_dialogs import MemberDialog, QuantityDialog
    import bridge_app
    original = bridge_app.SolverApp
    def launch():
        window = original()
        def inspect():
            try:
                window.run_analysis()
                dlg = MemberDialog(window,"M1")
                assert dlg.detail
                q = QuantityDialog(window)
                case = dlg.detail["metadata"]
                assert case["project"] == q.snapshot["project"] == str(project)
                dlg.include.setChecked(True)
                dlg.close()
                reopened=MemberDialog(window,"M1")
                assert reopened.include.isChecked()
                values=dict(project=case["project"], revision=case["model_revision"], length=q.snapshot["total"]["length_m"],
                            displacement=dlg.detail["stations"][-1]["Dy_mm"])
                destination.write_text(json.dumps(values))
                reopened.close()
                q.close()
                window.close()
            finally:
                QApplication.instance().quit()
        QTimer.singleShot(0,inspect)
        return window
    prefs=QSettings(str(destination.parent/"prefs.ini"),QSettings.Format.IniFormat)
    with patch.object(bridge_app,"SolverApp",launch), patch("bridge_app.QSettings",return_value=prefs), patch("structural_workspace.QSettings",return_value=prefs), patch("detail_dialogs.QSettings",return_value=prefs):
        bridge_app.main()


if __name__=="__main__":
    if len(sys.argv)>1:
        visit(Path(sys.argv[1]),Path(sys.argv[2]))
    else:
        from project_workspace import ProjectWorkspace
        with TemporaryDirectory() as temp:
            base=Path(temp)
            project=ProjectWorkspace.open(ROOT/"model_data")
            a,b=base/"A",base/"B"
            project.save(a)
            row=dict(project.rows["nodes.csv"][0])
            row["z_m"]=str(float(row["z_m"])+.05)
            project.edit("nodes.csv",0,row)
            project.save(b)
            visits=[]
            for idx,folder in enumerate((a,b,a)):
                output=base/f"{idx}.json"
                subprocess.run([sys.executable,__file__,str(folder),str(output)],check=True,timeout=160)
                visits.append(json.loads(output.read_text()))
            assert visits[0]==visits[2]
            assert all(visits[0][key]!=visits[1][key] for key in visits[0])
            print("Native application entry, disposable A/B/A reopen, selection persistence, revision, length and signed displacement:")
            print(json.dumps(visits,indent=2))

