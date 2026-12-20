"""Read the plotted dots of the per-cell dot plots out of the PDFs and convert them to axis units.

Needs PyMuPDF (`pip install pymupdf`) and two open-access files saved under sources/:

  sources/10.21203--rs.3.rs-8369060--v1.pdf       the preprint PDF from PMC (PMC13780952); main
                                                  Figure 3 is on page 52
  sources/NIHPPRS8369060V1-supplement-1.pdf       the supplementary PDF; Figure S1 is on page 7,
                                                  Figure S3 on page 9

Writes the two CSV files that every other script of this repository reads:

  axes.csv     the y-axis ticks of each panel: PDF y coordinate (pt) and tick label
  <name>.csv   one row per plotted dot: figure, panel, group, dot number (1 = first dot the PDF
               draws for the group), PDF x and y (pt) and the value read off the y axis

How it works. Every dot of these GraphPad Prism plots is a small filled circle (four Bezier curves,
about 1.3 pt wide), black for the first group and red for the second; its centre is the centre of
its bounding box. Dots are kept in the order in which the PDF draws them. The y axis is calibrated
from the panel's own tick marks, value = a + b * y_pt fitted by least squares (the largest tick
residual is printed):
  - Figure S3 has its ticks as vector lines, read directly;
  - Figure 3L and Figure S1P draw their axes in a way PyMuPDF does not return as lines, so the
    ticks are found on a 1200 dpi rendering of the strip between the tick labels and the axis
    (the method gives the Figure S3 ticks to within 0.01 pt of their vector positions).

Run:  python extract_figure_points.py
"""

import csv
import re
import sys
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
NAME = "Research-Square-2026-PMC13780952-10.21203--rs.3.rs-8369060--v1-rad51-rif1-foci-dot-plots"
OUT = HERE / f"{NAME}.csv"
AXES = HERE / "axes.csv"
ARTICLE = HERE / "sources" / "10.21203--rs.3.rs-8369060--v1.pdf"
SUPP = HERE / "sources" / "NIHPPRS8369060V1-supplement-1.pdf"

BLACK = (0.0, 0.0, 0.0)
RED = (1.0, 0.15, 0.0)

# figure, panel, file, page, dot box (x0, y0, x1, y1 in pt), groups by colour,
# y-axis ticks: ("vector", x of the tick lines) or ("raster", right edge of the tick labels)
PANELS = [
    ("Figure 3", "L", ARTICLE, 52, (250, 440, 300, 505), {BLACK: "NT", RED: "CHD5 si-1"}, ("raster", 249.74)),
    ("Figure S1", "P", SUPP, 7, (490, 545, 535, 600), {BLACK: "G1", RED: "S/G2"}, ("raster", 487.56)),
    ("Figure S3", "I", SUPP, 9, (255, 410, 305, 470), {BLACK: "NT", RED: "KO#3"}, ("vector", 257.1)),
    ("Figure S3", "K", SUPP, 9, (488, 410, 535, 472), {BLACK: "NT", RED: "KO#3"}, ("vector", 489.4)),
    ("Figure S3", "M", SUPP, 9, (255, 518, 305, 578), {BLACK: "NT", RED: "KO#3"}, ("vector", 256.5)),
    ("Figure S3", "O", SUPP, 9, (488, 530, 535, 590), {BLACK: "NT", RED: "KO#3"}, ("vector", 488.9)),
]


def drawings(page):
    return [d for d in page.get_drawings(extended=True) if d.get("type") not in ("clip", "group")]


def dots_in(page, box, colours):
    x0, y0, x1, y1 = box
    out = {name: [] for name in colours.values()}
    for order, d in enumerate(drawings(page)):
        r, ops = d["rect"], [it[0] for it in d["items"]]
        if d.get("type") != "f" or ops != ["c"] * 4 or not 1.0 < r.width < 2.0:
            continue
        x, y = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        fill = tuple(round(float(v), 2) for v in d["fill"])
        if x0 < x < x1 and y0 < y < y1 and fill in colours:
            out[colours[fill]].append((order, x, y))
    return out


def label_at(words, x_right, y):
    lab = [w[4] for w in words if abs((w[1] + w[3]) / 2 - y) < 4 and x_right - 20 < w[2] < x_right + 1.5
           and re.fullmatch(r"\d+", w[4])]
    return float(lab[0]) if lab else None


def vector_ticks(page, tick_x, box):
    words = page.get_text("words")
    ticks = []
    for d in drawings(page):
        r, ops = d["rect"], [it[0] for it in d["items"]]
        if (d.get("type") == "s" and ops == ["l"] and r.height == 0 and 1.5 < r.width < 2.6
                and abs(r.x0 - tick_x) < 0.3 and box[1] - 10 < r.y0 < box[3] + 10):
            lab = label_at(words, r.x0, r.y0)
            if lab is not None:
                ticks.append((r.y0, lab))
    return sorted(ticks)


def raster_ticks(page, x_lab_right, box, dpi=1200):
    words = page.get_text("words")
    clip = fitz.Rect(x_lab_right + 0.2, box[1] - 10, x_lab_right + 8, box[3] + 10)
    pm = page.get_pixmap(clip=clip, dpi=dpi, colorspace=fitz.csGRAY)
    a = np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.width)
    dark = a < 128
    col = dark.sum(0)
    ax = int(np.argmax(col))                      # the axis line: the longest dark column
    while ax > 0 and col[ax - 1] > 0.5 * col.max():
        ax -= 1
    rows = dark[:, :max(ax - 1, 1)].sum(1)        # tick marks: dark runs left of the axis
    is_tick = rows > 0.6 * rows.max()
    ticks, i, step = [], 0, 72 / dpi
    while i < len(is_tick):
        if is_tick[i]:
            j = i
            while j < len(is_tick) and is_tick[j]:
                j += 1
            y = clip.y0 + ((i + j - 1) / 2 + 0.5) * step
            lab = label_at(words, x_lab_right, y)
            if lab is not None:
                ticks.append((y, lab))
            i = j
        else:
            i += 1
    return sorted(ticks)


def main():
    for f in (ARTICLE, SUPP):
        if not f.exists():
            sys.exit(f"missing {f}: save the open-access PDFs under sources/ first (see the README)")
    docs = {ARTICLE: fitz.open(str(ARTICLE)), SUPP: fitz.open(str(SUPP))}
    rows, axes_rows = [], []
    for fig, panel, pdf, pno, box, colours, (kind, tx) in PANELS:
        page = docs[pdf][pno - 1]
        ticks = vector_ticks(page, tx, box) if kind == "vector" else raster_ticks(page, tx, box)
        ty = np.array([t[0] for t in ticks])
        tv = np.array([t[1] for t in ticks])
        b, a = np.polyfit(ty, tv, 1)
        print(f"{fig}{panel}: {len(ticks)} {kind} ticks {', '.join(f'{v:g}' for v in tv)}; "
              f"value = {a:.4f} + {b:.6f} * y_pt; largest tick residual {np.abs(a + b * ty - tv).max():.4f}")
        for y, v in ticks:
            axes_rows.append({"figure": fig, "panel": panel, "file": pdf.name, "page": pno, "tick_source": kind,
                              "tick_y_pt": f"{y:.3f}", "tick_label": f"{v:g}"})
        for group, ds in dots_in(page, box, colours).items():
            ds.sort()
            for k, (order, x, y) in enumerate(ds, 1):
                rows.append({"figure": fig, "panel": panel, "group": group, "dot": k, "file": pdf.name,
                             "page": pno, "draw_order": order, "x_pt": f"{x:.3f}", "y_pt": f"{y:.4f}",
                             "value": f"{a + b * y:.4f}"})
            print(f"    {group}: {len(ds)} dots")
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(AXES, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(axes_rows[0]))
        w.writeheader()
        w.writerows(axes_rows)
    print(f"wrote {OUT.name}: {len(rows)} dots; wrote {AXES.name}")


if __name__ == "__main__":
    main()
