"""Publication credits for the distributed reference bridge."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def academic_identity():
    return json.loads((ROOT / "academic_metadata.json").read_text(encoding="utf-8"))


def is_reference_project(directory):
    return Path(directory).resolve() == (ROOT / "model_data").resolve()


def credit_lines(identity):
    return (
        " / ".join(identity["team"]),
        identity["institution"],
        f"{identity['program']} · {identity['course_section']}",
        f"{identity['subject']} · Professor: {identity['professor']}",
    )


def pdf_identity(identity, title):
    return {"Title": title, "Author": "; ".join(identity["team"]),
            "Subject": identity["subject"]}
