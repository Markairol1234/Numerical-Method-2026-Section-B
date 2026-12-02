"""Stage the existing result writers before publishing a fresh CSV bundle."""
from contextlib import contextmanager
from pathlib import Path
from shutil import copyfileobj
from tempfile import NamedTemporaryFile, TemporaryDirectory

from project_workspace import check_export_destination


@contextmanager
def adjacent_staging_file(destination):
    """Stage a replacement on the same volume with the destination folder's permissions."""
    with NamedTemporaryFile(prefix=".strux-stage-", suffix=destination.suffix,
                            dir=destination.parent, delete=False) as handle:
        staging = Path(handle.name)
    try:
        yield staging
    finally:
        staging.unlink(missing_ok=True)


def publish_result_files(writers, *, ensure_current):
    """Reject conflicts as a bundle and roll back files created by this operation."""
    folder = next(iter(writers)).parent
    for target in writers:
        check_export_destination(target)
        if target.exists():
            raise FileExistsError(f"{target.name} already exists. Choose a fresh export filename.")
    if not folder.is_dir():
        raise ValueError("Choose an existing results folder.")
    with TemporaryDirectory(dir=folder) as staging:
        draft = Path(staging)
        for target, writer in writers.items():
            writer(draft / target.name)
        if not ensure_current():
            raise ValueError("The result scope changed during export. Choose current results and try again.")
        created = []
        try:
            for target in writers:
                check_export_destination(target)
                with target.open("xb") as output:
                    created.append(target)
                    with (draft / target.name).open("rb") as source:
                        copyfileobj(source, output)
        except (OSError, ValueError):
            for target in created:
                target.unlink()
            raise


def publish_staged_file(source, target):
    """Publish the one existing worker staging file with exclusive destination creation."""
    check_export_destination(target)
    created = False
    try:
        with target.open("xb") as output:
            created = True
            with source.open("rb") as staged:
                copyfileobj(staged, output)
    except OSError:
        if created:
            target.unlink()
        raise
