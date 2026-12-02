"""Rebuild the A1 academic poster from tracked model data and recorded evidence."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
from contextlib import ExitStack
from shutil import copyfile
import sys
from textwrap import fill

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle
from math import cos, sin, radians

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
import bridge_core as core
from academic_identity import academic_identity, credit_lines, pdf_identity
from architectural_render import draw_architecture
from bridge_reports import _member_end_forces
from bridge_results import station_forces_for_member
from drawing_annotations import cut_at_station, representative_station
from structural_drawings import DrawingModel, project_point

from project_workspace import LOAD_DEFAULTS
from result_publication import adjacent_staging_file
from strux_brand import (
    BONE, CAFE_NOIR, HORIZONTAL_LOGO, KOMBU_GREEN, LIGHT_LINEN, MOSS_GREEN,
    MUTED_TAN, WARM_CREAM,
)

EVIDENCE = ROOT / "verification/phase12_5"
metrics = json.loads((EVIDENCE / "Group4B-Poster-Data.json").read_text(encoding="utf-8"))
if core.DATA_DIR != ROOT / "model_data":
    raise ValueError("Generate the poster with the bundled reference model active.")
for name, expected in metrics["model_inputs"].items():
    source = (core.DATA_DIR / name).read_bytes().replace(b"\r\n", b"\n")
    if sha256(source).hexdigest() != expected:
        raise ValueError(f"Reference input differs from the verified poster evidence: {name}")
suite = (ROOT / metrics["publication_assets"]["regression"]).read_text(encoding="utf-8-sig")
match = re.search(r"^Ran (\d+) tests? in [\d.]+s\s+OK\s*\Z", suite, re.MULTILINE)
if not match:
    raise ValueError("A passing cumulative Group 4B regression log is required to generate the poster.")
tests_passed = int(match[1])
nodes, members, supports, materials, sections = metrics["inventory"]
if (nodes, members, supports, materials, sections) != tuple(map(
    len, (core.NODES, core.MEMBERS, core.SUPPORTS, core.MATERIALS, core.SECTIONS)
)):
    raise ValueError("The publication inventory differs from the reference database.")
benchmark_file = ROOT / metrics["publication_assets"]["benchmarks"]
with benchmark_file.open(encoding="utf-8", newline="") as stream:
    benchmarks = list(csv.DictReader(stream))
benchmark_examples = (
    ("Cantilever", "cantilever-Y-2-1", "tip displacement"),
    ("Simple beam", "simple-Y-2-1", "midspan displacement"),
    ("Fixed portal", "portal-lateral", "N3 DX"),
)
c1 = metrics["c1"]
dims = [max(axis) - min(axis) for axis in zip(*core.NODES.values(), strict=True)]

INK = KOMBU_GREEN
ACCENT = KOMBU_GREEN
MUTED = CAFE_NOIR
PALE = LIGHT_LINEN
PAPER = WARM_CREAM
WHITE = "#FFFCF6"

fig = plt.figure(figsize=(841/25.4, 594/25.4), facecolor=PAPER)
plt.rcParams["pdf.fonttype"] = 42
identity = {**academic_identity(), "course_section": "BSCE - 3H"}
model = DrawingModel("Forth Bridge", "accepted", core.NODES, core.MEMBERS, core.SUPPORTS, core.MEMBER_GROUPS)


def rect(x, y, w, h, color):
    fig.add_artist(Rectangle((x,y), w,h, transform=fig.transFigure, facecolor=color, edgecolor="none", zorder=-2))


def write(x, y, value, size=20, color=INK, weight="normal"):
    fig.text(x,y,value,ha="left",va="top",fontsize=size,color=color,weight=weight,linespacing=1.32)


def block(x, y, value, width=65, size=19):
    write(x,y,fill(value,width),size)


def header(x, y, title):
    write(x, y, title, 27, INK, "bold")


def poster_projection(view, point):
    x, y = project_point(view, point)
    if view == "isometric":
        angle = radians(17)
        return x*cos(angle)-y*sin(angle), x*sin(angle)+y*cos(angle)
    return x, y


def lines(view, members):
    return [[poster_projection(view, core.NODES[node]) for node in (a,b)] for _,a,b in members]


def geometry(view, bounds):
    ax = fig.add_axes(bounds)
    section = view == "section"
    members = core.MEMBERS
    if section:
        station = representative_station(model)
        members, crossings = cut_at_station(model,station)
        ax.scatter(*zip(*crossings.values()),s=18,facecolors="white",edgecolors=ACCENT,zorder=4)
    ax.add_collection(LineCollection(lines(view,members), colors=INK, linewidths=.9, alpha=.9))
    if view in {"elevation","plan"}:
        stations = sorted({core.NODES[node][0] for node in core.SUPPORTS})
        for x in stations:
            ax.axvline(x,color="#96b3b5",lw=.75,ls=":",zorder=-1)
        support_points = [project_point(view,core.NODES[node]) for node in core.SUPPORTS]
        ax.scatter(*zip(*support_points),s=13,marker="s",color="#925734",zorder=4)
    ax.autoscale()
    if view == "isometric":
        points = [poster_projection(view, point) for point in core.NODES.values()]
        points.extend(poster_projection(view, point) for segment in core.VISUAL_CONTEXT for point in segment)
        for setter, axis in zip((ax.set_xlim, ax.set_ylim), zip(*points, strict=True), strict=True):
            low, high = min(axis), max(axis)
            padding = (high - low) * .025
            setter(low - padding, high + padding)
    if view == "elevation":
        for number, x in enumerate(stations, 1):
            ax.text(x, 121, str(number), ha="center", va="bottom", fontsize=12, color=MUTED)
        ax.set_ylim(-12, 145)
    ax.set_aspect("equal",adjustable="box")
    ax.axis("off")


def image(bounds, name, base=HERE/"assets"):
    ax=fig.add_axes(bounds)
    ax.imshow(plt.imread(base/name))
    ax.axis("off")


rect(0,.877,1,.123,KOMBU_GREEN)
rect(.026,.902,.004,.075,MOSS_GREEN)
write(.042,.979,"FORTH BRIDGE",49,BONE,"bold")
write(.044,.921,"3D STRUCTURAL ANALYSIS  /  ACADEMIC FRAME MODEL",16,BONE)
image((.505,.923,.113,.046), HORIZONTAL_LOGO.name, HORIZONTAL_LOGO.parent)
for index, line in enumerate(credit_lines(identity)):
    write(.653,.981-index*.024,line,19 if index == 0 else 16,BONE)

rect(.026,.640,.600,.215,WHITE)
rect(.644,.640,.330,.215,KOMBU_GREEN)
for x in (.026,.350,.674):
    rect(x,.073,.300,.505,WHITE)
    rect(x,.574,.300,.004,MOSS_GREEN)
x1,x2,x3=.040,.364,.688

header(.040,.841,"Architectural perspective")
write(.658,.841,"Structural model",27,BONE,"bold")
bridge_panel = (.039,.672,.574,.134)
draw_architecture(fig.add_axes(bridge_panel), aspect=(.574*841)/(.134*594))
rect(.657,.672,.304,.134,PALE)
geometry("isometric",(.661,.675,.296,.128))
write(.040,.660,"Shaded red steel and illustrative waterfront",16,MUTED)
write(.658,.660,"Analytical centerlines from the same model",15,BONE)

rect(.026,.590,.948,.038,PALE)
for x, value, label in (
    (.045, f"{dims[0]:,.1f} m", "MODEL LENGTH"),
    (.282, f"{nodes:,}", "NODES"),
    (.514, f"{members:,}", "MEMBERS"),
    (.746, f"{metrics['equilibrium_passed']}", "EQUILIBRIUM CHECKS PASSED"),
):
    write(x,.620,value,21,INK,"bold")
    write(x+.073,.615,label,12,MUTED)

header(x1,.560,"Plan and elevation")
write(x1,.522,"Elevated railway frame and numbered support stations",16)
write(x1,.472,"Longitudinal elevation · global X–Y",15,MUTED,"bold")
geometry("elevation",(.039,.350,.278,.152))
write(x1,.330,"Deck plan · global X–Z",15,MUTED,"bold")
geometry("plan",(.039,.260,.278,.080))
write(x1,.247,f"X {dims[0]:,.3f} m   /   Y {dims[1]:.3f} m   /   Z {dims[2]:.3f} m",16,MUTED)
write(x1,.220,f"{nodes:,} nodes  /  {members:,} members  /  {supports} supports",17)
write(x1,.190,f"{materials} material  /  {sections} sections",16)
write(x1,.155,"Supported workflows",19,ACCENT,"bold")
block(x1,.129,"Model editing, analytical and context layers, load combinations, reactions, member force recovery, and report exports.",54,16)

header(x2,.560,"Results and method")
block(x2,.523,"Linear elastic Euler–Bernoulli frame, six DOFs per node. Assemble transformed element stiffness and solve the restrained system with sparse SuperLU.",62,14)
write(x2,.458,r"$K_e=T_e^{\mathsf{T}}k_eT_e\qquad K_r u_r=F_r$",18)
write(x2,.425,f"{metrics['cases']} cases / {metrics['executed_combinations']} executed combinations",15)
write(x2,.402,f"C1 weight; C2 deck {LOAD_DEFAULTS['deck_dead_kNm']:g} kN/m; "
      f"C3 rail {LOAD_DEFAULTS['railway_live_kNm']:g} kN/m; C4 point {LOAD_DEFAULTS['point_total_kN']:g} kN",14)
write(x2,.382,"C5–C8 wind and seismic; C9 thermal strain",14)
write(x2,.352,"C1 self-weight deformation",17,ACCENT,"bold")
image((.363,.255,.274,.084),"C1-deformation.png")
scale = metrics["poster_figures"]["deformation"]["scale"]
write(x2,.250,f"Blue: deformation ×{scale:g} · grey: undeformed",13,MUTED)
write(x2,.223,"M1 / C1 bending moment and shear",17,ACCENT,"bold")
for graphic in metrics["poster_figures"].values():
    if sha256((ROOT / graphic["path"]).read_bytes()).hexdigest() != graphic["sha256"]:
        raise ValueError(f"Unverified poster graphic: {graphic['path']}")

def c1_shear():
    frame, _, _, _, _ = core.run_rev3_workflow(run_analysis=False)
    self_weight = frame.load_cases[0]
    if (self_weight.id != 1 or not self_weight.self_weight
            or self_weight.distributed_loads or self_weight.point_loads):
        raise ValueError("Expected the reference C1 self-weight load case.")
    result = frame.solve_case(self_weight)
    end = _member_end_forces(frame, result.displacements, {1: 1})["M1"]
    _, transform = core.element_stiffness_global("M1")
    equivalent, _ = core.self_weight_force("M1", self_weight)
    local = transform @ equivalent
    length = core.member_length_m("M1")
    uniform = (local[:3] + local[6:9]) / length
    data = station_forces_for_member("M1", end, length, uniform, [], critical=True, exact_sides=True)
    if not np.isclose(min(data["shear_y_kN"]), c1["m1_vy"]["signed_value"], atol=1e-5, rtol=0):
        raise ValueError("Replayed C1 shear differs from the accepted evidence.")
    ax = fig.add_axes((.522,.111,.108,.085))
    ax.plot(data["stations_m"], data["shear_y_kN"], color=KOMBU_GREEN, lw=2)
    ax.axhline(0, color=MUTED_TAN, linewidth=1)
    ax.set(xlabel="Station (m)", ylabel="Vy (kN)", facecolor=PAPER)
    ax.tick_params(labelsize=12, colors=INK)
    ax.xaxis.label.set_size(13)
    ax.yaxis.label.set_size(13)


image((.362,.096,.145,.107),"C1-M1-Mz.png")
c1_shear()
m1 = c1["m1_mz"]
tor = c1["m1602_t"]

header(x3,.560,"Validation and limits")
write(x3,.520,"C1 equilibrium and findings",18,ACCENT,"bold")
write(x3,.491,f"Backward error {c1['backward']:.2e} (dimensionless)",15)
write(x3,.470,f"Force {c1['force']:.2e} kN · Moment {c1['moment']:.2e} kN·m",15)
write(x3,.447,f"N143 UY {c1['uy_n143']:+.5f} m · N860 FY {c1['fy_n860']:+,.0f} kN",15)
write(x3,.425,f"M1 Mz max {m1['signed_value']:+.1f} kN·m · Vy min {c1['m1_vy']['signed_value']:+.1f} kN",14)
write(x3,.404,f"M1602 T min {tor['signed_value']:+,.1f} kN·m",14)
write(x3,.375,"Independent displacement checks · metres",17,ACCENT,"bold")
columns = (x3, x3+.091, x3+.157, x3+.225)
rect(x3-.003,.326,.273,.026,PALE)
for x, label in zip(columns, ("Fixture", "Reference", "Computed", "Abs. error"), strict=True):
    write(x,.345,label,15,INK,"bold")
criteria = set()
for i, (label, fixture, response) in enumerate(benchmark_examples):
    if i % 2 == 0:
        rect(x3-.003,.299-i*.024,.273,.023,PAPER)
    matches = [r for r in benchmarks if r["benchmark"] == fixture and r["quantity"] == response]
    if len(matches) != 1 or matches[0]["units"] != "m" or matches[0]["passed"] != "True":
        raise ValueError(f"Missing or invalid passing displacement check: {fixture} {response}")
    row = matches[0]
    criteria.add((float(row["absolute_tolerance"]), float(row["relative_tolerance"])))
    values = (label, f"{float(row['expected']):.5e}", f"{float(row['actual']):.5e}",
              f"{float(row['absolute_error']):.2e}" if float(row["absolute_error"]) else "0")
    for x, value in zip(columns, values, strict=True):
        write(x,.320-i*.024,value,15)
if len(criteria) != 1:
    raise ValueError("Displayed displacement checks have different tolerances.")
absolute, relative = next(iter(criteria))
write(x3,.237,f"Displacement error ≤ {absolute:.0e} m + {relative:.0e} × |reference|",16,MUTED)
bench_pass = sum(row["passed"] == "True" for row in benchmarks)
if not benchmarks or bench_pass != len(benchmarks):
    raise ValueError("The independent benchmark evidence is incomplete or failed.")
write(x3,.211,f"{bench_pass}/{len(benchmarks)} expanded benchmark checks",19,ACCENT,"bold")
write(x3,.185,f"{tests_passed} Group 4B tests · {metrics['equilibrium_passed']} bridge scenarios in equilibrium",17)
write(x3,.160,"Historical: 23,305,785 exact comparisons across 35 runs",16)
write(x3,.136,f"C1 take-off: {metrics['takeoff']:,.3f} kN nominal weight",16,MUTED)

write(x3,.110,"Academic loads and nominal section properties",14,MUTED)

rect(0,0,1,.057,PALE)
write(.032,.042,"LIMITS   GEO-001 terminal geometry intent is open. Section sizes and supports are provisional. Serviceability and resistance remain unverified.",18,INK)
pages = metrics["report_pages"]
page_refs = ", ".join(str(page) for page in pages.values())
write(.032,.018,f"Evidence: calculation report pp. {page_refs}, drawings S-01–S-05, consolidated validation report, and final Phase 12.5 verification.",15,MUTED)

if __name__ == "__main__":
    from PIL import Image

    destination = Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else HERE / "final"
    if len(sys.argv) > 2 or not destination.is_dir():
        raise SystemExit("Usage: generate_poster.py [existing output directory]")
    with ExitStack() as staging:
        base = destination / "STRUX_Forth_Bridge_A1_Final"
        pdf, png = base.with_suffix(".pdf"), base.with_suffix(".png")
        candidates = {target: staging.enter_context(adjacent_staging_file(target)) for target in (pdf, png)}
        fig.savefig(candidates[pdf], dpi=300, metadata=pdf_identity(identity, identity["title"]))
        fig.savefig(candidates[png], dpi=300)
        with Image.open(candidates[png]) as raster:
            if raster.size != (9933, 7015) or any(abs(dpi - 300) > .01 for dpi in raster.info["dpi"]):
                raise ValueError("The candidate raster is not A1 at 300 dpi.")
            raster.verify()
        if not candidates[pdf].read_bytes().startswith(b"%PDF-"):
            raise ValueError("The candidate publication is not a PDF.")
        previous = {}
        published = []
        try:
            for target, source in candidates.items():
                if target.exists():
                    backup = staging.enter_context(adjacent_staging_file(target))
                    copyfile(target, backup)
                    previous[target] = backup
                source.replace(target)
                published.append(target)
        except OSError:
            for target in reversed(published):
                if target in previous:
                    previous[target].replace(target)
                else:
                    target.unlink()
            raise
