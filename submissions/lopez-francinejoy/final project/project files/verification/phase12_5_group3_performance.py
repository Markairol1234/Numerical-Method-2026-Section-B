"""Compare identical benchmark-family refresh workloads under the same Qt runtime."""
from pathlib import Path
import statistics
import subprocess
import sys
import time
import types

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PyQt6.QtWidgets import QApplication
import benchmark_inspection as current
import benchmark_walkthrough

benchmark_walkthrough.walkthrough_text = None  # Only the unchanged refresh path is measured.
before = types.ModuleType("baseline_benchmark_inspection")
exec(compile(subprocess.check_output(["git", "show", "abbf02f:benchmark_inspection.py"], cwd=ROOT),
             "Group 2 baseline", "exec"), before.__dict__)
app = QApplication([])


def measure(module):
    dialog = module.BenchmarkDialog(None)
    if module is current:
        dialog.tabs.setCurrentIndex(1)
    dialog.show()
    app.processEvents()
    samples = []
    for _ in range(7):
        start = time.perf_counter()
        for index in (1, 2, 0):
            dialog.selection.setCurrentIndex(index)
            app.processEvents()
            assert len(dialog._visible_rows()) == (216, 120, 68)[index]
        samples.append((time.perf_counter() - start) * 1000)
    dialog.close()
    app.processEvents()
    return samples


print("Windows Qt 6, Python", sys.version.split()[0], "screen DPR", app.primaryScreen().devicePixelRatio())
print("7 repetitions per version, 3 visible family switches per repetition, historical check table visible and Qt event processing.")
for label, module in (("Before", before), ("After", current)):
    samples = measure(module)
    print(f"{label} refresh min/median/max ms: {min(samples):.3f} / {statistics.median(samples):.3f} / {max(samples):.3f}")
