"""Consistency checks on the extracted dots that need no random-number generator (observations
1-6), plus two that read replay.py's output (7-8).

Reads <name>.csv and axes.csv (extract_figure_points.py), compare.csv (replay.py) and, for
observation 5, the mean lines and error bars drawn in the PDFs under sources/.

Run:  python checks.py
"""

import csv
from collections import defaultdict
from pathlib import Path

import fitz
import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
NAME = "Research-Square-2026-PMC13780952-10.21203--rs.3.rs-8369060--v1-rad51-rif1-foci-dot-plots"
PANELS = [("Figure 3", "L"), ("Figure S1", "P"), ("Figure S3", "I"), ("Figure S3", "K"), ("Figure S3", "M"),
          ("Figure S3", "O")]
# significance label printed above each panel (read from the figures)
STARS = {("Figure 3", "L"): "***", ("Figure S1", "P"): "ns", ("Figure S3", "I"): "***",
         ("Figure S3", "K"): "***", ("Figure S3", "M"): "***", ("Figure S3", "O"): "***"}


def load():
    dots = defaultdict(list)
    for r in csv.DictReader(open(HERE / f"{NAME}.csv", encoding="utf-8")):
        dots[(r["figure"], r["panel"], r["group"])].append(r)
    ticks = defaultdict(list)
    for r in csv.DictReader(open(HERE / "axes.csv", encoding="utf-8")):
        ticks[(r["figure"], r["panel"])].append((float(r["tick_y_pt"]), float(r["tick_label"]), r["tick_source"]))
    cmp_rows = {(r["figure"], r["panel"], r["group"], r["dot"]): r
                for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))}
    return dots, ticks, cmp_rows


def groups_of(dots, fp):
    return [k for k in dots if k[:2] == fp]


def main():
    dots, ticks, cmp_rows = load()
    val = {k: np.array([float(r["value"]) for r in v]) for k, v in dots.items()}

    print("1. Axis calibration (value = a + b * y_pt from each panel's own ticks):")
    for fp in PANELS:
        t = ticks[fp]
        y, v = np.array([a for a, _, _ in t]), np.array([b for _, b, _ in t])
        b, a = np.polyfit(y, v, 1)
        n = {k[2]: len(dots[k]) for k in groups_of(dots, fp)}
        print(f"   {fp[0]}{fp[1]}: {len(t)} {t[0][2]} ticks ({v.min():g}-{v.max():g}), largest tick residual "
              f"{np.abs(a + b * y - v).max():.4f} axis units; dots per group {n}")

    print("2. Each group's dots fill a flat band with sharp edges (range, and a Kolmogorov-Smirnov test of "
          "uniformity on the group's own range):")
    for fp in PANELS:
        for k in groups_of(dots, fp):
            v = val[k]
            lo, hi = v.min(), v.max()
            p = stats.kstest((v - lo) / (hi - lo), "uniform").pvalue
            sd_norm = stats.shapiro(v).pvalue
            print(f"   {k[0]}{k[1]} {k[2]}: n={len(v)}, {lo:.2f} to {hi:.2f}, KS uniform p={p:.2f}, "
                  f"Shapiro-Wilk normality p={sd_norm:.1e}")

    print("3. Figure S3M, NT: dots that sit a whole number of axis units above the value at the same "
          "stream position (published - generated):")
    shifted = [r for k, r in cmp_rows.items() if k[:3] == ("Figure S3", "M", "NT") and r["claimed"] == "0"]
    offs = []
    for r in shifted:
        d = float(r["published"]) - float(r["generated"])
        offs.append(round(d))
        print(f"   dot {r['dot']:>3} (draw {r['draw']:>3}): generated {float(r['generated']):6.2f}, plotted "
              f"{float(r['published']):6.2f}, difference {d:+.3f} (nearest whole number {round(d):+d})")
    if shifted:
        gen = [float(r["generated"]) for r in shifted]
        allgen = sorted(float(r["generated"]) for k, r in cmp_rows.items() if k[:3] == ("Figure S3", "M", "NT"))
        rank = max(allgen.index(g) for g in gen) + 1
        nums = sorted(int(r["dot"]) for r in shifted)
        print(f"   {len(shifted)} dots; differences {sorted(offs)}; their generated values ({min(gen):.2f}-{max(gen):.2f}) "
              f"are all among the {rank} lowest of the group's 150 uniform(5, 38) values; they are dots "
              f"{nums[0]}-{nums[-1]} of 150")

    print("4. Without any generator: dot k of one group is an exact linear function of dot k of another "
          "group drawn at the same position in another panel (first and second groups separately; "
          "Figure S3M NT without the 15 dots of observation 3):")
    skip = {int(r["dot"]) - 1 for r in shifted}
    for idx, names in ((0, [("Figure 3", "L", "NT"), ("Figure S3", "I", "NT"), ("Figure S3", "K", "NT"),
                            ("Figure S3", "M", "NT")]),
                       (1, [("Figure 3", "L", "CHD5 si-1"), ("Figure S3", "I", "KO#3"), ("Figure S3", "K", "KO#3"),
                            ("Figure S3", "M", "KO#3")])):
        keep = np.array([i not in skip for i in range(150)])
        ref = val[names[0]][keep]
        for k in names[1:]:
            v = val[k][keep]
            b, a = np.polyfit(ref, v, 1)
            r = np.corrcoef(ref, v)[0, 1]
            print(f"   {k[0]}{k[1]} {k[2]} vs {names[0][0]}{names[0][1]} {names[0][2]} ({keep.sum()} dot pairs): "
                  f"r = {r:.6f}, {k[2]} = {a:.3f} + {b:.4f} x, largest residual {np.abs(a + b * ref - v).max():.3f}")
    gi, gs = val[("Figure S1", "P", "G1")], val[("Figure S1", "P", "S/G2")]
    print(f"   (Figure S1P, G1 vs S/G2 dot by dot: r = {np.corrcoef(gi, gs)[0, 1]:.3f}; they are different draws)")

    print("5. Mean and error bar drawn in each group vs the mean and SD/sqrt(n) of the group's dots "
          "(the legends say 'mean +/- SEM from three independent replicates'):")
    docs = {}
    for fp in PANELS:
        for k in groups_of(dots, fp):
            rs = dots[k]
            fn, pno = rs[0]["file"], int(rs[0]["page"])
            page = docs.setdefault(fn, fitz.open(str(HERE / "sources" / fn)))[pno - 1]
            xs = np.array([float(r["x_pt"]) for r in rs])
            ys = np.array([float(r["y_pt"]) for r in rs])
            v = val[k]
            b, a = np.polyfit(ys, v, 1)
            line = bar = None
            for d in page.get_drawings(extended=True):
                if d.get("type") != "s":
                    continue
                rr, ops = d["rect"], [it[0] for it in d["items"]]
                if not (rr.x0 < xs.mean() < rr.x1 and ys.min() - 2 < rr.y0 < ys.max() + 2 and rr.width < 15):
                    continue
                col = tuple(round(c, 2) for c in d.get("color") or ())
                if ops == ["l"] and col == (0.02, 0.2, 1.0):
                    line = a + b * rr.y0
                elif ops == ["l", "l", "l"] and rr.height < 6:
                    bar = (a + b * (rr.y0 + rr.y1) / 2, abs(b) * rr.height / 2)
            m, sem = v.mean(), v.std(ddof=1) / np.sqrt(len(v))
            print(f"   {k[0]}{k[1]} {k[2]}: dots mean {m:.2f}, SD/sqrt({len(v)}) {sem:.2f}; drawn mean line "
                  f"{line:.2f}, error bar {bar[0]:.2f} +/- {bar[1]:.2f}")

    print("6. Two-sample tests between the two groups of each panel (significance label printed in the figure):")
    for fp in PANELS:
        g = groups_of(dots, fp)
        a, b = val[g[0]], val[g[1]]
        t = stats.ttest_ind(a, b)
        w = stats.ttest_ind(a, b, equal_var=False)
        u = stats.mannwhitneyu(a, b)
        print(f"   {fp[0]}{fp[1]} ({g[0][2]} n={len(a)} vs {g[1][2]} n={len(b)}; printed '{STARS[fp]}'): Student t "
              f"p={t.pvalue:.1e}, Welch p={w.pvalue:.1e}, Mann-Whitney p={u.pvalue:.1e}")

    print("7. Figure S3O (not reproduced): range of each group compared with Figure S3K, whose groups are "
          "uniform(5, 40) and uniform(5, 53) draws:")
    for g in ("NT", "KO#3"):
        o, kk = val[("Figure S3", "O", g)], val[("Figure S3", "K", g)]
        print(f"   {g}: O {o.min():.2f}-{o.max():.2f} (mean {o.mean():.2f}), K {kk.min():.2f}-{kk.max():.2f} "
              f"(mean {kk.mean():.2f}); sorted O vs sorted K differ by up to "
              f"{np.abs(np.sort(o) - np.sort(kk)).max():.2f}, so O is not K's values reordered")

    kit = HERE / "rngdetect_replay_kit" / "published_values.csv"
    if kit.exists():
        print("8. The screen's replay kit (rngdetect_replay_kit/) lists PDF y coordinates of page 9 of the supplement; "
              "each is the y of a dot that replay.py reproduces:")
        ys, info = [], []
        for k, rs in dots.items():
            if k[0] == "Figure S3":
                for r in rs:
                    ys.append(float(r["y_pt"]))
                    info.append(cmp_rows[(k[0], k[1], k[2], r["dot"])])
        ys = np.array(ys)
        n = found = repro = 0
        for r in csv.DictReader(open(kit, encoding="utf-8")):
            if r["claimed"] != "1":
                continue
            n += 1
            i = int(np.argmin(np.abs(ys - float(r["published"]))))
            if abs(ys[i] - float(r["published"])) < 0.001:   # the points CSV keeps y to 4 decimals
                found += 1
                c = info[i]
                repro += c["claimed"] == "1" and abs(float(c["published"]) - float(c["generated"])) <= float(c["tolerance"])
        print(f"   {found} of {n} kit values are the y coordinate of an extracted dot; {repro} of them are dots "
              f"replay.py reproduces")


if __name__ == "__main__":
    main()
