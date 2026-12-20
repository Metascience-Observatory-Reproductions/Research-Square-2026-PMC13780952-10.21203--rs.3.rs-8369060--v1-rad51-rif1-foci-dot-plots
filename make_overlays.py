"""Overlay the generated values on Figure 3L, Figure S1P and Figure S3I-O.

For each figure: left, the figure as published; right, the same crop, faded so that the markers
show against the red and black dots, with
  - every dot that replay.py reproduces circled in red,
  - the generated value drawn as a black + at the dot's own x position and at the y position of
    the generated value (converted with the panel's tick calibration from axes.csv),
  - every extracted dot that is not reproduced circled in grey,
  - each reproduced group labelled with its stream positions and recipe.

Writes overlays/figure_3_overlay.png, figure_S1_overlay.png and figure_S3_overlay.png. Needs
PyMuPDF, NumPy and matplotlib, and the PDFs under sources/. Run replay.py first: it writes compare.csv.
"""

import csv
from collections import defaultdict
from pathlib import Path

import fitz
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
NAME = "Research-Square-2026-PMC13780952-10.21203--rs.3.rs-8369060--v1-rad51-rif1-foci-dot-plots"
OUT = HERE / "overlays"
ZOOM = 6  # pixels per pt

# figure -> (file, page, output name, grid of crops in pt: rows of (panel, x0, y0, x1, y1)).
# Figure S3 shows only its four dot-plot panels (I, K / M, O), without the micrographs between them.
CROPS = {
    "Figure 3": ("10.21203--rs.3.rs-8369060--v1.pdf", 52, "figure_3_overlay.png",
                 [[("L", 225, 429, 301, 530)]]),
    "Figure S1": ("NIHPPRS8369060V1-supplement-1.pdf", 7, "figure_S1_overlay.png",
                  [[("P", 463.5, 516, 545, 616)]]),
    "Figure S3": ("NIHPPRS8369060V1-supplement-1.pdf", 9, "figure_S3_overlay.png",
                  [[("I", 232, 384, 307, 492), ("K", 467, 384, 541, 494)],
                   [("M", 232, 495, 307, 599), ("O", 467, 495, 541, 610)]]),
}
MIN_WIDTH_IN = 7.0


def render(page, clip):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def main():
    OUT.mkdir(exist_ok=True)
    key = lambda r: (r["figure"], r["panel"], r["group"], r["dot"])
    cmp_rows = {key(r): r for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))}
    ticks = defaultdict(list)
    for r in csv.DictReader(open(HERE / "axes.csv", encoding="utf-8")):
        ticks[(r["figure"], r["panel"])].append((float(r["tick_y_pt"]), float(r["tick_label"])))
    to_pt = {}  # value -> y_pt, from the panel's own ticks
    for k, t in ticks.items():
        a, b = np.polyfit([v for _, v in t], [y for y, _ in t], 1)
        to_pt[k] = (a, b)

    dots = []
    for r in csv.DictReader(open(HERE / f"{NAME}.csv", encoding="utf-8")):
        c = cmp_rows[key(r)]
        tol = float(c["tolerance"]) if c["tolerance"] else None
        ok = bool(c["generated"]) and c["claimed"] == "1" and abs(float(c["published"]) - float(c["generated"])) <= tol
        a, b = to_pt[(r["figure"], r["panel"])]
        dots.append({"figure": r["figure"], "panel": r["panel"], "group": r["group"], "x": float(r["x_pt"]),
                     "y": float(r["y_pt"]), "ok": ok, "draw": c["draw"], "recipe": c["recipe"],
                     "y_gen": a * float(c["generated"]) + b if ok else None,
                     "diff_pt": abs(float(r["y_pt"]) - (a * float(c["generated"]) + b)) if ok else None})

    docs = {}
    for fig, (fname, pno, out_name, grid) in CROPS.items():
        f = [d for d in dots if d["figure"] == fig]
        doc = docs.setdefault(fname, fitz.open(str(HERE / "sources" / fname)))
        page = doc[pno - 1]
        sim = [d for d in f if d["ok"]]
        nrow, ncol = len(grid), len(grid[0])
        clips = [[fitz.Rect(*c[1:]) for c in row] for row in grid]
        col_w = [max(clips[r][c].width for r in range(nrow)) for c in range(ncol)]
        row_h = [max(cl.height for cl in clips[r]) for r in range(nrow)]
        k = max(ZOOM / 200, MIN_WIDTH_IN / (2 * sum(col_w)))     # inches per pt
        top, bottom = 0.55, 0.45
        W, H = 2 * sum(col_w) * k + 0.1, sum(row_h) * k + top + bottom
        fig_ = plt.figure(figsize=(W, H), dpi=200)
        for side in (0, 1):
            for r in range(nrow):
                for c in range(ncol):
                    panel = grid[r][c][0]
                    clip = clips[r][c]
                    img = render(page, clip)
                    if side:
                        img = (255 - 0.45 * (255 - img.astype(float))).astype(np.uint8)
                    x0 = (side * (sum(col_w) * k + 0.1) + sum(col_w[:c]) * k) / W
                    y0 = (bottom + sum(row_h[r + 1:]) * k) / H
                    ax = fig_.add_axes([x0, y0, clip.width * k / W, clip.height * k / H])
                    ax.imshow(img, extent=[clip.x0, clip.x1, clip.y1, clip.y0], interpolation="lanczos")
                    ax.set_xlim(clip.x0, clip.x1)
                    ax.set_ylim(clip.y1, clip.y0)
                    ax.axis("off")
                    if side:
                        draw_markers(ax, [d for d in f if d["panel"] == panel], dense=fig != "Figure S1")
        fig_.text(0.25, 1 - 0.12 / H, f"{fig} as published", ha="center", va="top", fontsize=8)
        fig_.text(0.75, 1 - 0.08 / H, f"{fig}: {len(sim)} of {len(f)} dots reproduced by\n"
                  f"NumPy np.random.seed(42); np.random.uniform()", ha="center", va="top", fontsize=8)
        handles = [
            Line2D([], [], ls="", marker="o", mfc="none", mec="#d62728", label="published dot, reproduced"),
            Line2D([], [], ls="", marker="+", color="black", label="generated value"),
            Line2D([], [], ls="", marker="o", mfc="none", mec="0.45", label="published dot, not reproduced"),
        ]
        worst = max(d["diff_pt"] for d in sim)
        fig_.legend(handles=handles, loc="lower center", ncol=3, fontsize=6.5, frameon=False,
                    bbox_to_anchor=(0.5, 0.17 / H))
        fig_.text(0.5, 0.04 / H, f"largest |published - generated| in this figure: {worst:.3f} pt on the page; "
                  "right-hand copy faded so the markers show", ha="center", va="bottom", fontsize=5.5, color="0.3")
        fig_.savefig(OUT / out_name)
        plt.close(fig_)
        print(f"{out_name}: {len(sim)} of {len(f)} dots reproduced; largest difference {worst:.3f} pt")


def draw_markers(ax, f, dense):
    scale = 0.55 if dense else 1.0   # dense 150-dot groups get smaller markers
    sim = [d for d in f if d["ok"]]
    other = [d for d in f if not d["ok"]]
    ax.scatter([d["x"] for d in other], [d["y"] for d in other], s=22 * scale, facecolors="none",
               edgecolors="0.45", linewidths=0.6 * scale)
    ax.scatter([d["x"] for d in sim], [d["y"] for d in sim], s=22 * scale, facecolors="none",
               edgecolors="#d62728", linewidths=0.7 * scale)
    ax.scatter([d["x"] for d in sim], [d["y_gen"] for d in sim], s=10 * scale, marker="+", color="black",
               linewidths=0.6 * scale)
    groups = defaultdict(list)
    for d in sim:
        groups[d["group"]].append(d)
    for group, g in groups.items():
        draws = sorted(int(d["draw"]) for d in g)
        n_all = len([d for d in f if d["group"] == group])
        label = f"draws {draws[0]}-{draws[-1]}\n{g[0]['recipe']}"
        if len(g) < n_all:
            label += f"\n{len(g)} of {n_all} dots"
        ax.annotate(label, (np.mean([d["x"] for d in g]), min(d["y"] for d in g) - 1.0), ha="center",
                    va="bottom", fontsize=4.2, color="#d62728",
                    bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="#d62728", lw=0.3, alpha=0.85))


if __name__ == "__main__":
    main()
