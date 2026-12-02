"""Render the editable page-based academic documents using the existing Matplotlib runtime."""
import json
from pathlib import Path
import sys
from textwrap import wrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from academic_identity import academic_identity, credit_lines, pdf_identity
INK = "#102c3c"
TEAL = "#00736f"
matplotlib.rcParams.update({"pdf.fonttype": 42, "font.family": "DejaVu Sans"})


def publish(source):
    document = json.loads(source.read_text(encoding="utf-8-sig"))
    pages = document["pages"]
    identity = academic_identity() if document.get("academic_cover") else None
    metadata = pdf_identity(identity, document["title"]) if identity else {"Title": document["title"]}
    with PdfPages(source.with_name(document["output"]), metadata=metadata) as pdf:
        for index, page in enumerate(pages, 1):
            fig = plt.figure(figsize=(8.27, 11.69), facecolor="white")
            fig.add_artist(Rectangle((0,.951),1,.049,transform=fig.transFigure,color=INK))
            fig.text(.073,.972,"FORTH BRIDGE  /  " + document["series"].upper(),fontsize=11,color="white",weight="bold")
            fig.text(.073,.921,page["title"],fontsize=22,color=INK,weight="bold",va="top")
            fig.text(.073,.856,page["intro"],fontsize=10.5,color=TEAL,va="top",linespacing=1.4,wrap=True)
            y = .812
            for label, body in page["sections"]:
                fig.text(.073,y,label,fontsize=12,color=INK,weight="bold",va="top")
                y -= .025
                lines = [line for paragraph in body.splitlines() for line in wrap(paragraph,88)]
                fig.text(.073,y,"\n".join(lines),fontsize=10.4,va="top",color=INK,linespacing=1.43)
                y -= len(lines)*.0185+.024
            credits = credit_lines(identity) if index == 1 and identity else ()
            if "image" in page:
                if y < .343:
                    raise ValueError(f"Page {index} has insufficient room for its illustration")
                bottom = .173 if credits else .094
                picture = fig.add_axes((.073,bottom,.854,y-bottom-.016))
                picture.imshow(plt.imread(ROOT/page["image"]))
                picture.axis("off")
                fig.text(.073,bottom-.015,page["caption"],fontsize=8.4,color=TEAL,va="top")
            elif y < (.157 if credits else .08):
                raise ValueError(f"Page {index} exceeds its text area")
            fig.text(.073,.037,"Academic software  /  " + document.get("revision", "Phase 11 documentation of d35f914"),fontsize=8,color=TEAL)
            fig.text(.925,.037,f"{index:02d} / {len(pages):02d}",fontsize=8,color=TEAL,ha="right")
            for row, line in enumerate(credits):
                fig.text(.073, .128-row*.018, line, fontsize=9.3, color=INK, va="top")
            pdf.savefig(fig)
            plt.close(fig)


if __name__ == "__main__":
    for filename in sys.argv[1:]:
        publish(Path(filename).resolve())
