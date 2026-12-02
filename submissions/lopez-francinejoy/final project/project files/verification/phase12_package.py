"""Package and verify the committed Phase 12 release payload."""
from hashlib import sha256
from pathlib import Path, PurePosixPath
import stat
import subprocess
import sys
from zipfile import ZIP_DEFLATED, ZipFile

PREFIX = "Forth_Bridge_Project/"
MANIFEST = "verification/PHASE_12_CHECKSUMS.txt"
PROTECTED = "forth_bridge_outputs/Forth_Bridge_Calculation_Report.pdf"
REQUIRED = {
    "bridge_app.py", "bridge_core.py", "bridge_results.py", "bridge_render.py", "gl_viewer.py",
    "project_workspace.py", "calculation_package.py", "structural_drawings.py",
    "requirements.txt", "run_app.bat", "run_app.sh", "FINAL_SUBMISSION_INDEX.md",
    "FINAL_USER_ACCEPTANCE_CHECKLIST.md", "INSTALLATION_GUIDE.md",
    "documentation/poster/Forth_Bridge_A1_Poster.pdf", "documentation/poster/Forth_Bridge_A1_Poster.png",
    "documentation/poster/generate_poster.py", "documentation/poster/credits.json",
    "documentation/user_manual/Forth_Bridge_User_Manual.pdf", "documentation/user_manual/manual.json",
    "documentation/validation/Forth_Bridge_Validation_Report.pdf", "documentation/validation/validation.json",
    "documentation/presentation/LIVE_DEMONSTRATION_GUIDE.md",
    "documentation/presentation/TECHNICAL_DEFENSE_GUIDE.md",
    "documentation/presentation/TEAM_CONTRIBUTION_STATEMENT.md",
    "verification/PHASE_12_FINAL_ACCEPTANCE.md", "verification/phase12/TESTS.txt",
    "verification/phase12/INSTALLATION.txt", "verification/phase12/NATIVE.txt",
    "verification/phase12/INDEPENDENT_BENCHMARKS.csv", "verification/phase12/GUI_BENCHMARKS.txt",
    "verification/phase10_5_report_samples/Academic-Calculation-Report.pdf",
    "verification/phase10_5_label_correction/Drawing-Set.pdf", "test_bridge.py",
    *(f"model_data/{table}.csv" for table in ("nodes", "members", "supports", "materials", "sections", "visual_context")),
    *(f"verification/phase10_5_report_samples/{stem}.csv"
      for stem in ("applied_loads", "load_resultants", "combination_execution")),
}


def committed_payload():
    tree = subprocess.check_output(["git", "ls-tree", "-rz", "HEAD"])
    with subprocess.Popen(["git", "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as git:
        for entry in filter(None, tree.split(b"\0")):
            header, encoded = entry.split(b"\t", 1)
            mode, kind, blob = header.split()
            assert mode in {b"100644", b"100755"} and kind == b"blob"
            name = encoded.decode()
            if name == PROTECTED:
                continue
            assert not ({".venv", ".git", "__pycache__"} & set(PurePosixPath(name).parts))
            assert not name.lower().endswith((".zip", ".pyc", ".bundle"))
            git.stdin.write(blob + b"\n")
            git.stdin.flush()
            size = int(git.stdout.readline().split()[-1])
            payload = git.stdout.read(size)
            assert len(payload) == size and git.stdout.read(1) == b"\n"
            yield name, payload
        git.stdin.close()
        assert git.wait() == 0


def verify(path, extract_to=None):
    with ZipFile(path) as archive:
        entries = archive.infolist()
        names = {item.filename for item in entries}
        assert len(names) == len(entries) == len({name.casefold() for name in names})
        for item in entries:
            name = item.filename
            assert name.startswith(PREFIX) and all(part not in {"", ".", ".."} for part in name.split("/"))
            assert not ({"\\", ":", "\0"} & set(name)) and not stat.S_ISLNK(item.external_attr >> 16)
        checks = dict(line.split("  ", 1)[::-1]
                      for line in archive.read(PREFIX + MANIFEST).decode().splitlines())
        assert {PREFIX + MANIFEST, *(PREFIX + name for name in checks)} == names
        assert REQUIRED <= set(checks), REQUIRED - set(checks)
        assert sum(name.startswith("assets/icons/") and name.endswith(".svg") for name in checks) == 46
        assert archive.testzip() is None
        assert all(sha256(archive.read(PREFIX + name)).hexdigest() == digest for name, digest in checks.items())
        if extract_to:
            archive.extractall(extract_to)
            assert all(sha256((extract_to / PREFIX / name).read_bytes()).hexdigest() == digest
                       for name, digest in checks.items())
        print(f"{len(names)} entries and {len(checks)} payload hashes verified.")


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "manifest":
        with Path(MANIFEST).open("x", encoding="utf-8") as file:
            for name, payload in committed_payload():
                if name != MANIFEST:
                    file.write(f"{sha256(payload).hexdigest()}  {name}\n")
    elif mode == "archive":
        path = Path(sys.argv[2])
        with ZipFile(path, "x", ZIP_DEFLATED, compresslevel=6) as archive:
            for name, payload in committed_payload():
                archive.writestr(PREFIX + name, payload)
        verify(path)
        digest = sha256(path.read_bytes()).hexdigest()
        with Path(str(path) + ".sha256").open("x", encoding="utf-8") as sidecar:
            sidecar.write(f"{digest}  {path.name}\n")
        print(digest)
    elif mode == "extract":
        verify(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        raise SystemExit(f"Unknown mode: {mode}")
