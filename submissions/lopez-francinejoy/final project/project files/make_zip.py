"""Package the project-root source, documentation, and setup files."""

from __future__ import annotations

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "Forth_Bridge_Project.zip"
INCLUDED_SUFFIXES = {".py", ".md", ".txt", ".bat", ".sh", ".json", ".csv"}
EXCLUDED_NAMES = {"__pycache__", ".venv", "forth_bridge_outputs"}


def project_files() -> list[Path]:
    """Return eligible top-level project files, excluding generated artifacts."""
    return sorted(
        path
        for path in ROOT.iterdir()
        if path.is_file()
        and path != ARCHIVE
        and path.suffix.lower() in INCLUDED_SUFFIXES
        and not any(part in EXCLUDED_NAMES for part in path.parts)
        and path.suffix.lower() != ".png"
    )


def make_zip() -> Path:
    """Create the distributable ZIP and return its path."""
    files = project_files()
    with ZipFile(ARCHIVE, "w", compression=ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, arcname=path.name)
    return ARCHIVE


if __name__ == "__main__":
    archive_path = make_zip()
    print(f"Created {archive_path.name} with {len(project_files())} project files.")
