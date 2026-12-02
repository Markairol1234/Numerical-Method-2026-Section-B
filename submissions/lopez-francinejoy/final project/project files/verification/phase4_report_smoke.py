"""Render a calculation report and validate companion CSVs in a temporary directory."""
import csv
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from forth_bridge_calculation_report import write_calculation_report
from test_phase4_configuration import configuration

with TemporaryDirectory() as tmp:
    path = Path(tmp) / "calculation.pdf"
    write_calculation_report(path, load_configuration=configuration())
    assert path.read_bytes().startswith(b"%PDF")
    with path.with_name("combination_execution.csv").open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert {row["id"] for row in rows if row["executed"] == "True"} == {"101"}
    with path.with_name("load_resultants.csv").open(newline="", encoding="utf-8") as stream:
        assert len(list(csv.DictReader(stream))) == 10
    print("Calculation PDF, 10 case resultants and selected combination 101 verified.")
