"""Disposable Windows path integrity and failed write probes."""
import os
from pathlib import Path
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from project_workspace import check_export_destination
from bridge_results import write_envelope_csv
from load_audit import write_project_load_exports
from bridge_core import run_rev3_workflow

with TemporaryDirectory() as t:
    base=Path(t)
    project=base/"project"
    project.mkdir()
    original=project/"project.json"
    original.write_bytes(b'{"sentinel":true}')
    alias=base/"alias"
    junction=subprocess.run(["cmd","/d","/c","mklink","/J",str(alias),str(project)],
                            capture_output=True,text=True)
    if junction.returncode==0:
        try:
            try:
                check_export_destination(alias/"PROJECT.json")
            except ValueError:
                print("Junction plus case-insensitive protected name rejected.")
            else:
                raise AssertionError("Junction protected destination accepted")
        finally:
            os.rmdir(alias)
    else:
        print("Junction creation unavailable:",junction.stderr.strip())
    assert original.read_bytes()==b'{"sentinel":true}'
    output=project/"envelope.csv"
    output.write_bytes(b"read only")
    output.chmod(stat.S_IREAD)
    try:
        try:
            write_envelope_csv(output,{})
        except PermissionError:
            print("Read-only existing CSV rejected and original bytes preserved.")
        else:
            raise AssertionError("Read-only output was written")
        assert output.read_bytes()==b"read only"
    finally:
        output.chmod(stat.S_IWRITE|stat.S_IREAD)
    write_envelope_csv(output,{})
    assert output.read_bytes()!=b"read only"
    print("Ordinary existing destination rewrites successfully.")
    rejected=project/"applied_loads.csv"
    rejected.hardlink_to(original)
    model,*_=run_rev3_workflow(False)
    try:
        write_project_load_exports(project,model,set())
    except ValueError:
        assert not (project/"load_resultants.csv").exists()
        assert original.read_bytes()==b'{"sentinel":true}'
        print("Companion preflight rejects a protected alias before publishing any file.")
    else:
        raise AssertionError("Companion hard link was accepted")

    rejected.unlink()
    rejected.mkdir()
    try:
        write_project_load_exports(project,model,set())
    except OSError as failure:
        assert (project/"load_resultants.csv").is_file()
        assert not (project/"combination_execution.csv").exists()
        assert original.read_bytes()==b'{"sentinel":true}'
        print(f"Second output fails ({type(failure).__name__}); first completed CSV and project inputs survive.")
    else:
        raise AssertionError("Folder destination unexpectedly accepted")
