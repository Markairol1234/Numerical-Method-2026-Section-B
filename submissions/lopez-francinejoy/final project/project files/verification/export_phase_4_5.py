"""Compare GUI result CSV records directly against solved arrays."""
import csv
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bridge_core as core
from bridge_app import SolverApp
from bridge_reports import _member_end_forces


def main():
    model, _, _, results, _ = core.run_rev3_workflow()
    result = results[3]
    ends = _member_end_forces(model, result.displacements, {4: 1})
    state = SimpleNamespace(
        _current_result_label="C4",
        _current_reactions=result.reactions,
        _current_member_forces={m: tuple(vector[i] for i in (0,1,5))
                                for m,vector in ends.items()},
    )
    with TemporaryDirectory() as temp:
        path = Path(temp) / "signed results.csv"
        SolverApp._write_results_csv(state, str(path))
        with path.open(newline="",encoding="utf-8") as stream:
            label, header, *rows = csv.reader(stream)
        assert label == ["Result for", "C4"]
        assert header[2] == "Rx (kN)" and header[7] == "Moment M (kN.m)"
        assert len(rows) == 16 + 2008
        assert len({row[1] for row in rows}) == len(rows)
        for kind,key,*values in rows:
            expected = (result.reactions[int(key[1:])] if kind=="Reaction"
                        else state._current_member_forces[key])
            actual = values[:3] if kind == "Reaction" else values[3:]
            assert all(abs(float(x)-y) <= 5.01e-7 for x,y in zip(actual,expected))
        print("C4 result CSV: all 16 reactions and 2008 member rows match signed source values.")

if __name__ == "__main__":
    main()
