"""Render the Phase 2 benchmark CSV as a compact, two-page academic PDF."""
import csv
from pathlib import Path
import sys

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas


def make_pdf(csv_path, pdf_path, *, provisional_approved=False):
    with csv_path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    families = (
        ("simple", "Simply supported beams"), ("cantilever", "Cantilever beams"),
        ("portal", "Portal frames"), ("axial", "Axial tension and compression"),
        ("torsion", "Circular and elliptical torsion"), ("thermal", "Thermal expansion"),
    )
    pdf = Canvas(str(pdf_path), pagesize=A4)
    pdf.setTitle("Forth Bridge | Phase 2 solver verification")
    ink, muted, accent = (colors.HexColor(v) for v in ("#152936", "#415666", "#0C5C67"))

    def label(x, y, value, size=10, bold=False, color=ink):
        pdf.setFillColor(color)
        pdf.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        pdf.drawString(x, y, str(value))

    def frame(page, title, subtitle):
        label(48, 791, "FORTH BRIDGE  /  PHASE 2", 10, True, accent)
        label(48, 755, title, 25, True)
        label(48, 728, subtitle, 10, False, muted)
        pdf.setStrokeColor(accent)
        pdf.line(48, 708, 547, 708)
        label(48, 43, "Academic solver verification  |  " +
              ("Provisional bridge torsion" if provisional_approved else "Default bridge torsion unresolved"),
              9, False, muted)
        label(521, 43, f"{page} / 2", 9, False, muted)

    failed=sum(row["passed"]!="True" for row in rows)
    frame(1,"Structural solver benchmarks","Independent response checks, evaluated against the implemented 3D frame solver.")
    label(48,665,f"{len(rows)} checks evaluated   /   {failed} failures",18,True)
    label(48,622,"Benchmark family",10,True)
    label(346,622,"Checks",10,True)
    label(430,622,"Passed",10,True)
    y=593
    for prefix,name in families:
        group=[row for row in rows if row["benchmark"].startswith(prefix+"-")]
        pdf.setFillColor(colors.HexColor("#F1F6F7"))
        pdf.rect(48,y-9,499,26,fill=1,stroke=0)
        label(57,y,name,11)
        label(346,y,len(group),11)
        label(430,y,sum(row["passed"]=="True" for row in group),11)
        y-=34
    label(48,354,"Idealized supports and loading",12,True)
    pdf.setStrokeColor(accent)
    pdf.setLineWidth(2)
    for x, offset in ((60,85),(318,170)):
        pdf.line(x,280,x+170,280)
        pdf.line(x+offset,319,x+offset,284)
        pdf.line(x+offset,284,x+offset-5,292)
        pdf.line(x+offset,284,x+offset+5,292)
    for x in (60,230):
        pdf.line(x,279,x-8,266); pdf.line(x,279,x+8,266); pdf.line(x-8,266,x+8,266)
    pdf.line(318,294,318,262)
    label(60,242,"Simple span with centered load")
    label(318,242,"Cantilever with tip load")
    label(48,195,"Reference method",12,True)
    label(48,173,"Closed-form beam, axial, torsion and thermal equations. The portal reference")
    label(48,157,"uses independent dense planar stiffness assembled by energy integration.")
    label(48,121,"Benchmarks verify the formulation on idealized structures. The original")
    label(48,105,"bridge idealization and provisional section properties remain academic inputs.")
    pdf.showPage()

    frame(2,"Selected response comparisons","Computed and reference values are taken directly from the generated benchmark CSV.")
    scenarios=[
        ("simple-Y-2-1","midspan displacement","Simple span / central force"),
        ("simple-Z-2-2","midspan displacement","Simple span / uniform load"),
        ("cantilever-Y-1-1","tip displacement","Cantilever / tip force"),
        ("cantilever-Z-1-2","tip rotation","Cantilever / tip moment"),
        ("portal-lateral","N3 DX","Portal / lateral translation"),
        ("torsion-circle-3","tip twist","Circular section / twist"),
        ("torsion-ellipse-3","tip twist","Elliptical section / twist"),
        ("thermal-+35-free","tip translation","Thermal / free expansion"),
        ("thermal-+35-restrained","axial tension at local j end","Thermal / restraint force"),
    ]
    columns=[48,237,340,448]
    for x,heading in zip(columns,("Response","Reference","Computed","Abs. error")):
        label(x,661,heading,10,True)
    y=631
    for identifier,quantity,name in scenarios:
        row=next(item for item in rows if item["benchmark"]==identifier and item["quantity"]==quantity)
        label(columns[0],y,name,10)
        label(columns[1],y,f'{float(row["expected"]):.5g} {row["units"]}',9)
        label(columns[2],y,f'{float(row["actual"]):.5g} {row["units"]}',9)
        label(columns[3],y,f'{float(row["absolute_error"]):.2e}',9)
        y-=30
    label(48,326,"Numerical acceptance",12,True)
    label(48,302,"Response error <= absolute tolerance + 1e-9 times the absolute reference.")
    label(48,284,"Absolute tolerances: 1e-11 m/rad for displacement and rotation,")
    label(48,266,"1e-8 kN or kN.m for forces and moments on these small benchmarks.")
    label(48,230,"Reproduce",12,True)
    label(48,207,"python -B solver_benchmarks.py --csv verification/PHASE_2_BENCHMARK_RESULTS.csv",9)
    label(48,164,"Status of bridge torsion",12,True)
    label(48,142,"Circular and elliptical checks use independently known section constants.")
    if provisional_approved:
        label(48,124,"Legacy Iy + Iz is authorized provisionally for the academic bridge model.")
        label(48,108,"Physical validation of the bridge torsional properties remains outstanding.")
    else:
        label(48,124,"The bridge retains its legacy polar-sum default pending a property decision.")
    pdf.save()


if __name__ == "__main__":
    make_pdf(Path(sys.argv[1]),Path(sys.argv[2]), provisional_approved="--provisional-approved" in sys.argv[3:])
