"""Regenerate the per-cell dot plots of Figure 3L, Figure S1P and Figure S3I, K, M with NumPy and
compare every plotted dot with the generated value.

Reads the dots extracted from the PDFs (<name>.csv and axes.csv, written by
extract_figure_points.py). Writes compare.csv: one row per plotted dot with the value read off the
figure (published), the generator's exact output (generated) and published - generated (diff).

A dot counts as reproduced when it lies within 0.1 pt of the generated value on the page
(0.1 pt is 1/720 inch, under one pixel at 6 pixels per point); the tolerance is converted to axis
units with the panel's own tick calibration. The largest difference among the claimed dots is
printed (0.045 pt). Exits non-zero unless every claimed dot is
reproduced.

Recipe: every panel is NumPy's legacy generator after np.random.seed(42), one call of
np.random.uniform(low, high, n) per group, in the order the groups are plotted.
"""

import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NAME = "Research-Square-2026-PMC13780952-10.21203--rs.3.rs-8369060--v1-rad51-rif1-foci-dot-plots"
TOL_PT = 0.1

# (figure, panel): draws skipped after the seed, then (group, low, high, n) in drawing order
RECIPES = {
    ("Figure 3", "L"): (0, [("NT", 65, 100, 150), ("CHD5 si-1", 10, 40, 150)]),
    ("Figure S1", "P"): (60, [("G1", 75, 95, 30), ("S/G2", 75, 95, 30)]),
    ("Figure S3", "I"): (0, [("NT", 20, 65, 150), ("KO#3", 15, 49, 150)]),
    ("Figure S3", "K"): (0, [("NT", 5, 40, 150), ("KO#3", 5, 53, 150)]),
    ("Figure S3", "M"): (0, [("NT", 5, 38, 150), ("KO#3", 8, 30, 150)]),
}
# Figure S3M, NT: dots that sit a whole number of axis units above their generated value
# (checks.py, observation 3); listed as not reproduced.
SHIFTED = {("Figure S3", "M", "NT"): {5, 6, 7, 11, 22, 27, 30, 33, 41, 43, 59, 67, 69, 73, 78}}


def main():
    pts = defaultdict(list)
    with open(HERE / f"{NAME}.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            pts[(r["figure"], r["panel"], r["group"])].append(r)
    ticks = defaultdict(list)
    with open(HERE / "axes.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ticks[(r["figure"], r["panel"])].append((float(r["tick_y_pt"]), float(r["tick_label"])))
    slope = {k: abs(np.polyfit([t[0] for t in v], [t[1] for t in v], 1)[0]) for k, v in ticks.items()}

    rows, n_claimed, n_ok, worst_pt = [], 0, 0, 0.0
    not_claimed = defaultdict(int)
    for key in sorted({(k[0], k[1]) for k in pts}, key=lambda k: (k[0] != "Figure 3", k)):
        tol = TOL_PT * slope[key]
        if key in RECIPES:
            skip, groups = RECIPES[key]
            rs = np.random.RandomState(42)
            rs.random_sample(skip)
            pos = skip
            for group, low, high, n in groups:
                gen = rs.uniform(low, high, n)
                dots = pts[(*key, group)]
                assert len(dots) == n, (key, group, len(dots))
                for i, r in enumerate(dots):
                    pub, g = float(r["value"]), float(gen[i])
                    d = pub - g
                    claimed = int(r["dot"]) not in SHIFTED.get((*key, group), set())
                    rows.append({"figure": key[0], "panel": key[1], "group": group, "dot": r["dot"],
                                 "seed": 42, "draw": pos + i, "recipe": f"uniform({low}, {high})",
                                 "published": r["value"], "generated": repr(g),
                                 "diff": "0" if d == 0 else f"{d:.2e}", "tolerance": f"{tol:.4f}",
                                 "claimed": int(claimed)})
                    if claimed:
                        n_claimed += 1
                        n_ok += abs(d) <= tol
                        worst_pt = max(worst_pt, abs(d) / slope[key])
                    else:
                        not_claimed[f"{key[0]}{key[1]} {group}"] += 1
                pos += n
        else:
            for group in sorted({k[2] for k in pts if k[:2] == key}, key=lambda g: g != "NT"):
                for r in pts[(*key, group)]:
                    rows.append({"figure": key[0], "panel": key[1], "group": group, "dot": r["dot"],
                                 "seed": "", "draw": "", "recipe": "", "published": r["value"],
                                 "generated": "", "diff": "", "tolerance": "", "claimed": 0})
                    not_claimed[f"{key[0]}{key[1]} {group}"] += 1
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    by_panel = defaultdict(lambda: [0, 0])
    for r in rows:
        if r["claimed"]:
            by_panel[f"{r['figure']}{r['panel']}"][0] += 1
            by_panel[f"{r['figure']}{r['panel']}"][1] += abs(float(r["published"]) - float(r["generated"])) <= float(r["tolerance"])
    for p, (n, ok) in by_panel.items():
        print(f"{p}: {ok} of {n} plotted dots reproduced")
    for g, n in not_claimed.items():
        print(f"not reproduced: {g}: {n} dots")
    print(f"largest |published - generated| among claimed dots: {worst_pt:.3f} pt")
    print(f"{n_ok} of {n_claimed} claimed dots reproduced by np.random.seed(42); np.random.uniform() "
          f"(within {TOL_PT} pt); wrote compare.csv")
    return 0 if n_ok == n_claimed else 1


if __name__ == "__main__":
    sys.exit(main())
