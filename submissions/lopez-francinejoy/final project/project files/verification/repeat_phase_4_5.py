"""Bounded repeated report and solve profile using disposable outputs."""
import os
from pathlib import Path
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bridge_core import run_rev3_workflow
from forth_bridge_calculation_report import write_calculation_report


def memory():
    command = ("$p=Get-Process -Id " + str(os.getpid()) +
               "; [math]::Round($p.WorkingSet64 / 1MB, 1)")
    return subprocess.check_output(["powershell.exe","-NoProfile","-Command",command],
                                   text=True,timeout=15).strip()


with TemporaryDirectory() as temp:
    samples = {"analysis": [], "report": []}
    print("Initial working set MiB:",memory(),flush=True)
    for index in range(4):
        start=perf_counter()
        _,_,_,results,combos=run_rev3_workflow()
        assert len(results)==9 and len(combos)==26
        samples["analysis"].append(perf_counter()-start)
        start=perf_counter()
        path=write_calculation_report(Path(temp)/"repeat.pdf")
        assert path.stat().st_size>0
        samples["report"].append(perf_counter()-start)
        print(f"Cycle {index+1}, working set MiB: {memory()}",flush=True)
    for label,values in samples.items():
        print(label, "seconds min/median/max:",
              f"{min(values):.3f}/{median(values):.3f}/{max(values):.3f}",flush=True)
