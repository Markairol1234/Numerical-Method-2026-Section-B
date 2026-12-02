"""Bounded clean-extraction and saved-project checks."""
import json
import os
from pathlib import Path
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from project_workspace import ProjectWorkspace
from test_phase4_configuration import configuration


def main():
    archive = ROOT.parent / "Forth_Bridge_Phase4_5_Partial.zip"
    with TemporaryDirectory(prefix="forth-audit-") as temp:
        root = Path(temp)
        extracted = root / "Bridge with spaces é"
        with ZipFile(archive) as package:
            assert package.testzip() is None
            for entry in package.infolist():
                assert (extracted / entry.filename).resolve().is_relative_to(extracted)
            package.extractall(extracted)
        probe = (
            "import json,bridge_core as c; "
            "m,d,v,r,x=c.run_rev3_workflow(); "
            "print(json.dumps([len(c.NODES),len(c.MEMBERS),len(c.SUPPORTS),"
            "len(m.load_cases),[k.id for k,*_ in x],"
            "[q.equilibrium_error for q in r]]))"
        )
        print("Previously verified archive extracted to a Unicode path with spaces.", flush=True)
        runs = []
        for _ in range(3):
            start = perf_counter()
            run = subprocess.run([sys.executable,"-B","-c",probe],cwd=extracted,
                                 capture_output=True,text=True,check=True,timeout=45)
            counts = json.loads(run.stdout)
            assert counts[:4] == [861,2008,16,9] and len(counts[4]) == 26
            runs.append(perf_counter() - start)
        print("Extracted startup plus default solve, 3 runs. Seconds:",
              min(runs),median(runs),max(runs),flush=True)
        candidate = ProjectWorkspace.open(ROOT / "model_data")
        candidate.set_load_configuration(configuration())
        target = candidate.save(root / "Alternative project é")
        assert ProjectWorkspace.open(target).settings["execute_combination_ids"] == [101]
        cmd = [sys.executable,"-B","-c",probe]
        env = {**os.environ, "FORTH_BRIDGE_MODEL_DATA": str(target)}
        first = subprocess.check_output(cmd,cwd=ROOT,env=env,timeout=45)
        second = subprocess.check_output(cmd,cwd=ROOT,env=env,timeout=45)
        assert first == second
        model = json.loads(first)
        assert model[:5] == [861,2008,16,10,[101]]
        assert max(model[5]) < 1e-6
        print("Saved custom project reopened and exactly matched two fresh-process solves.",
              flush=True)


if __name__ == "__main__":
    main()
