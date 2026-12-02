"""Bounded native Qt dialog and detached child lifecycle probe."""
import ctypes
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import perf_counter, sleep

from PyQt6 import sip
from PyQt6.QtCore import QCoreApplication, QEvent, QProcess, QTimer
from PyQt6.QtWidgets import QApplication

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bridge_app import SolverApp

app=QApplication([])
window=SolverApp()
app.processEvents()
for index in range(4):
    opened=[]
    def dismiss():
        dialog=app.activeModalWidget()
        opened.append(dialog)
        dialog.reject()
    QTimer.singleShot(0,dismiss)
    window._edit_load_configuration()
    assert len(opened)==1 and not opened[0].isVisible()
    opened[0].deleteLater()
    QCoreApplication.sendPostedEvents(None,QEvent.Type.DeferredDelete)
    assert sip.isdeleted(opened[0])
print("Four load dialogs opened, closed and processed deferred deletion.")
kernel=ctypes.WinDLL("kernel32",use_last_error=True)
kernel.OpenProcess.restype=ctypes.c_void_p
kernel.WaitForSingleObject.argtypes=(ctypes.c_void_p,ctypes.c_uint)
kernel.CloseHandle.argtypes=(ctypes.c_void_p,)
with TemporaryDirectory() as t:
    for index in range(3):
        marker=Path(t)/str(index)
        code="from pathlib import Path; import sys,time; time.sleep(.2); Path(sys.argv[1]).touch()"
        ok,pid=QProcess.startDetached(sys.executable,["-B","-c",code,str(marker)])
        assert ok and pid
        handle=kernel.OpenProcess(0x00100000,False,pid)
        if handle:
            try:
                assert kernel.WaitForSingleObject(handle,10000)==0
            finally:
                kernel.CloseHandle(handle)
        deadline=perf_counter()+2
        while not marker.exists() and perf_counter()<deadline:
            sleep(.01)
        assert marker.exists()
print("Three detached probe children completed and no tracked child remained running.")
window._skip_project_close_prompt=True
window.close()
app.processEvents()
assert not window.isVisible()
print("Application window closed.")
