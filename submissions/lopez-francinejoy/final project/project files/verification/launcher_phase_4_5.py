"""Run the actual Windows launcher with isolated, preprovisioned dependencies."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
with TemporaryDirectory(prefix="forth-launcher-") as temp:
    base=Path(temp)
    root=base/"Bridge with spaces"
    root.mkdir()
    with ZipFile(ROOT.parent/"Forth_Bridge_Phase4_5_Continuation_Partial.zip") as package:
        for entry in package.infolist():
            assert (root/entry.filename).resolve().is_relative_to(root)
        package.extractall(root)
    subprocess.run([sys.executable,"-B","-m","venv","--without-pip",str(root/".venv")],
                   check=True,timeout=45)
    site=root/".venv"/"Lib"/"site-packages"
    site.mkdir(parents=True,exist_ok=True)
    inherited=ROOT/".venv"/"Lib"/"site-packages"
    (site/"approved_dependencies.pth").write_text(str(inherited)+"\n",encoding="utf-8")
    shutil.copy2(root/"bridge_app.py",root/"launcher_gui.py")
    (root/"bridge_app.py").write_text(
        "from PyQt6.QtWidgets import QApplication\n"
        "from launcher_gui import SolverApp\n"
        "app=QApplication([])\n"
        "window=SolverApp()\n"
        "app.processEvents()\n"
        "print('Windows batch launcher initialized Qt from:', __import__('sys').executable)\n"
        "window._skip_project_close_prompt=True\nwindow.close()\n",encoding="utf-8")
    run=subprocess.run(["cmd.exe","/d","/c",str(root/"run_app.bat")],cwd=base,
                       stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=60,
                       env={**os.environ,"PIP_NO_INDEX":"1","PIP_DISABLE_PIP_VERSION_CHECK":"1",
                            "PYTHONDONTWRITEBYTECODE":"1"})
    print(run.stdout)
    if run.stderr:
        print(run.stderr,file=sys.stderr)
    assert run.returncode==0,run.returncode
    assert "Windows batch launcher initialized Qt from:" in run.stdout
