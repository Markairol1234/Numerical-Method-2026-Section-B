"""Check final standalone Qt fixture and matrix presentation at native scaling."""
import json
from pathlib import Path
import os
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from PyQt6.QtWidgets import QApplication, QComboBox, QMainWindow, QTabWidget, QTableView

from benchmark_inspection import BenchmarkDialog
from benchmark_matrix_dialog import matrix_dialog
from benchmark_walkthrough import capture_fixture
from solver_benchmarks import run_benchmarks
from strux_ui import apply_application_style


def run():
    output = Path(os.environ["FORTH_G3_EVIDENCE"])
    app = QApplication([])
    app.setStyle("Fusion")
    parent = QMainWindow()
    apply_application_style(app)
    captured = {}
    rows = run_benchmarks(lambda name, *args: captured.update({name: capture_fixture(*args)}))
    assert all(row.passed for row in rows)
    captured = json.loads(json.dumps(captured))
    bench = BenchmarkDialog(parent)
    bench.fixtures = captured
    bench._refresh()
    bench.show()
    app.processEvents()
    for i, name in enumerate(("Cantilever", "Simply supported beam", "Portal frame")):
        bench.selection.setCurrentIndex(i)
        assert bench.selection.currentText() == name
        for j in range(bench.pattern.count()):
            bench.pattern.setCurrentIndex(j)
            app.processEvents()
            fixture = bench.schematic.fixture
            assert fixture is captured[bench.pattern.currentData()]
            assert bench.properties.model().rowCount() == 6
            assert "Restrained DOFs:" in bench.fixture.text()
    print("All seven selectable benchmark load patterns use their captured fixture and restrained DOFs.")
    dialog = matrix_dialog(parent, "portal-lateral", captured["portal-lateral"])
    dialog.show()
    app.processEvents()
    picker = next(box for box in dialog.findChildren(QComboBox) if box.accessibleName() == "Stiffness matrix")
    table = dialog.findChild(QTabWidget).widget(0).findChild(QTableView)
    for label, width in (("Element local stiffness", 12), ("Element transformed stiffness", 12),
                         ("Full assembled stiffness", 24), ("Reduced stiffness", 12)):
        picker.setCurrentText(label)
        app.processEvents()
        assert table.model().rowCount() == width
        metrics = table.verticalHeader().fontMetrics()
        assert table.verticalHeader().width() >= max(metrics.horizontalAdvance(value)
                                                    for value in table.model().index_labels) + 12
    assert dialog.height() <= dialog.screen().availableGeometry().height() - 25
    assert dialog.grab().save(str(output / ("Group4A-Matrix-After.png" if dialog.devicePixelRatioF() < 1.5
                                          else "Group4A-Matrix-DPI-200.png")))
    print("All four matrix choices have correct dimensions and readable frozen DOF headers. Qt DPR",
          dialog.devicePixelRatioF())


if __name__ == "__main__":
    run()
