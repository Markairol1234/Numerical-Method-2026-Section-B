"""Export the active model's shaded architectural perspective as a PNG."""
from pathlib import Path
import sys

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from architectural_render import draw_architecture


def render(destination):
    figure = Figure(figsize=(18, 10), dpi=200)
    FigureCanvasAgg(figure)
    draw_architecture(figure.add_axes((0, 0, 1, 1)))
    figure.text(.027, .053, "Forth Bridge  /  STRUX", color="#F6F2EA", fontsize=21, weight="bold")
    figure.text(.027, .024, "Project-based architectural study  ·  Steel thickness and environment are illustrative",
                color="#F6F2EA", fontsize=10)
    with destination.open("xb") as stream:
        figure.savefig(stream, format="png", dpi=200)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: render_architecture.py NEW_OUTPUT.png")
    render(Path(sys.argv[1]))
