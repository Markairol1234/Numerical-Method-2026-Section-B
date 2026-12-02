"""Build the enhanced release from Git and validate the actual extracted bytes."""
from ast import Assign, Name, literal_eval, parse
from hashlib import sha256
from pathlib import Path, PurePosixPath
import re
import sys
from urllib.parse import unquote, urlsplit
from zipfile import ZIP_DEFLATED, ZipFile

import phase12_package as release

release.MANIFEST = "verification/PHASE_12_5_RELEASE_SHA256.txt"
release.REQUIRED.update({
    "academic_metadata.json",
    "poster_publication.py",
    "architectural_render.py",
    "model_line_drawing.py",
    "documentation/poster/final/STRUX_Forth_Bridge_A1_Final.pdf",
    "documentation/poster/final/STRUX_Forth_Bridge_A1_Final.png",
    "verification/phase12_5_group4b1_native.py",
    "test_phase_12_5_group4b1.py",
    "documentation/VIEWPORT_NAVIGATION.md",
    "verification/PHASE_12_5_GROUP_4B_1.md",
    "verification/phase12_5/Group4B1-Windows-Final.txt",
    "verification/phase12_5/Group4B1-Regression-Final.txt",
    "verification/PHASE_12_5_FINAL_ACCEPTANCE.md",
    "verification/PHASE_12_5_GROUP_4B_CORRECTIVE_REGISTER.md",
    "verification/phase12_5/Group4B-Regression.txt",
    "verification/phase12_5/Group4B-Windows.txt",
    "verification/phase12_5/Group4B-Independent-Benchmarks.csv",
    "verification/phase12_5/Group4B-Poster-Data.json",
    "verification/phase12_5/Group4B-Model-Viewport.png",
    "verification/phase12_5/Group4B-Model-Editor.png",
    "verification/phase12_5/Group4B-Report/Academic-Calculation-Report.pdf",
    "documentation/presentation/POSTER_PRESENTATION_NOTES.md",
    "documentation/poster/assets/C1-deformation.png",
    "documentation/poster/assets/C1-M1-Mz.png",
    "verification/phase12_5_group4b_native.py",
    "verification/phase12_5_package.py",
    "test_phase_12_5_group4b.py",
})
release.REQUIRED.update(
    f"verification/phase12_5/Group4B-Report/{name}.csv"
    for name in ("load_resultants", "applied_loads", "combination_execution")
)


def build(path):
    checks = []
    with ZipFile(path, "x", ZIP_DEFLATED, compresslevel=6) as archive:
        for name, payload in release.committed_payload():
            file = PurePosixPath(name)
            if (file.suffix.lower() in {".pem", ".key", ".pfx", ".p12"}
                    or file.name.startswith(".env")
                    or {"secrets", ".pytest_cache", ".forth-save"} & set(file.parts)
                    or name == "model_data/project.json"):
                raise ValueError(f"Unexpected release file: {name}")
            archive.writestr(release.PREFIX + name, payload)
            checks.append(f"{sha256(payload).hexdigest()}  {name}\n")
        archive.writestr(release.PREFIX + release.MANIFEST, "".join(checks))


def check_links(root):
    documents = (
        "FINAL_SUBMISSION_INDEX.md", "FINAL_USER_ACCEPTANCE_CHECKLIST.md", "documentation/INDEX.md",
        "documentation/VIEWPORT_NAVIGATION.md", "verification/PHASE_12_5_GROUP_4B_1.md",
        "documentation/presentation/LIVE_DEMONSTRATION_GUIDE.md",
        "documentation/presentation/TECHNICAL_DEFENSE_GUIDE.md",
        "documentation/presentation/POSTER_PRESENTATION_NOTES.md",
        "verification/PHASE_12_5_FINAL_ACCEPTANCE.md",
    )
    references = []
    for name in documents:
        document = root / name
        matches = re.findall(r"\]\(([^)]+)\)", document.read_text(encoding="utf-8"))
        for value in matches:
            url = urlsplit(value.strip("<>"))
            if not url.scheme and url.path:
                references.append((document.parent / unquote(url.path)).resolve())
    help_source = parse((root / "academic_help.py").read_text(encoding="utf-8"))
    help_routes = next(literal_eval(node.value) for node in help_source.body if isinstance(node, Assign)
                       and any(isinstance(target, Name) and target.id == "HELP_DOCUMENTS" for target in node.targets))
    references.extend(root / name for name in help_routes.values())
    missing = [str(path) for path in references if not path.is_relative_to(root) or not path.exists()]
    if missing:
        raise ValueError(f"Broken or external relative references: {missing}")
    print(f"{len(references)} local references verified including {len(help_routes)} offline Help routes.")


if __name__ == "__main__":
    mode, destination, extraction = sys.argv[1:]
    path = Path(destination)
    root = Path(extraction).resolve()
    if root.exists():
        raise FileExistsError(root)
    if mode == "build":
        build(path)
    elif mode != "extract":
        raise ValueError(mode)
    release.verify(path, root)
    check_links(root / release.PREFIX)
