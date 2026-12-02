"""Build and verify the current Stage 2 delivery without changing historical releases."""
import argparse
from hashlib import sha256
from pathlib import Path, PurePosixPath
from subprocess import check_output
from zipfile import ZIP_DEFLATED, ZipFile

import phase12_5_package as previous


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "verification/STRUX_STAGE2_PAYLOAD_SHA256.txt"
SUPPLEMENTAL = {
    "verification/STRUX_STAGE2_COMPLETION.md",
    "verification/build_strux_stage2_snapshot.py",
    "test_custom_section_designer.py",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("extraction", type=Path)
    options = parser.parse_args()
    if options.extraction.exists():
        raise FileExistsError(options.extraction)
    tracked = check_output(["git", "ls-files", "-z"], cwd=ROOT).decode("utf-8").split("\0")
    deliverables = {path.relative_to(ROOT).as_posix()
                    for path in (ROOT / "documentation/strux-stage2").iterdir() if path.is_file()}
    names = (set(tracked) - {"", MANIFEST}) | deliverables | SUPPLEMENTAL
    release = previous.release
    release.MANIFEST = MANIFEST
    release.REQUIRED.update(deliverables | SUPPLEMENTAL | {
        "STRUX.exe", "run_app.bat",
        "documentation/poster/final/STRUX_Forth_Bridge_A1_Final.pdf",
        "documentation/poster/final/STRUX_Forth_Bridge_A1_Final.png",
    })
    checksums = []
    with ZipFile(options.archive, "x", ZIP_DEFLATED, compresslevel=4) as archive:
        for name in sorted(names):
            parts = PurePosixPath(name).parts
            path = ROOT / name
            if (not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(ROOT)
                    or {".git", ".test-tmp", ".venv", "__pycache__"} & set(parts)
                    or path.suffix.lower() in {".pem", ".key", ".pfx", ".p12"}
                    or path.name.startswith(".env")):
                raise ValueError(f"Unexpected release input: {name}")
            content = path.read_bytes()
            archive.writestr(release.PREFIX + name, content)
            checksums.append(f"{sha256(content).hexdigest()}  {name}\n")
        archive.writestr(release.PREFIX + MANIFEST, "".join(checksums))
    release.verify(options.archive, options.extraction)
    previous.check_links(options.extraction.resolve() / release.PREFIX)
    print(f"SHA-256 {sha256(options.archive.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
