#!/usr/bin/env python3
"""analyze_out67.py — survival rate (out67) against GiYSBF vs Cheney (out53 median of 5, out54 1 run).

Usage: python3 analyze_out67.py
"""
import csv
import random
import re
import statistics as st

BENCH = "Bounce CD DeltaBlue Havlak List Mandelbrot NBody Permute Queens Richards Sieve Storage Towers".split()
PAT = {
    "total": re.compile(r"^Total execution:\s+([\d.]+) sec"),
    "gc": re.compile(r"^\s+GC overhead\(full\):\s+([\d.]+) sec"),
    "mut": re.compile(r"^\s+Business logic:\s+([\d.]+) sec"),
    "n": re.compile(r"^Minor GC count:\s+(\d+)"),
}
L2 = re.compile(r"^(L2_LINES_IN\.ALL)\s+whole=(-?\d+)\s+gc=(-?\d+)\s+mutator=(-?\d+)")


def parse(path):
    out = {}
    for line in open(path, errors="replace"):
        for k, p in PAT.items():
            m = p.match(line)
            if m and k not in out:
                out[k] = float(m.group(1))
        m = L2.match(line)
        if m:
            out["l2_whole"], out["l2_gc"], out["l2_mut"] = map(float, m.groups()[1:])
    return out


def med(cfg, kind, b, key):
    return st.median(parse(f"out53/{kind}/{cfg}/{b}.rep{r}.out")[key] for r in range(1, 6))


def survival(b):
    t = open(f"out67/{b}.out", errors="replace").read()
    so, sb = map(int, re.search(r"Young allocs \(before last GC\): (\d+) objs, (\d+) bytes", t).groups())
    co, cb = map(int, re.search(r"Copied by minor GC:\s+(\d+) objs, (\d+) bytes", t).groups())
    return so, sb, co, cb


raw = {(r["bench"], r["config"], r["part"]): r for r in csv.DictReader(open("out54/raw.csv"))}
rows = []
for b in BENCH:
    so, sb, co, cb = survival(b)
    S = {k: med("giysbf", "time", b, k) for k in ("total", "gc", "mut", "n")}
    C = {k: med("cheney", "time", b, k) for k in ("total", "gc", "mut", "n")}
    Sl = {k: med("giysbf", "cache", b, k) for k in ("l2_whole", "l2_gc", "l2_mut")}
    Cl = {k: med("cheney", "cache", b, k) for k in ("l2_whole", "l2_gc", "l2_mut")}
    rows.append(dict(
        b=b, surv_o=100 * co / so, surv_b=100 * cb / sb, gcs=C["n"], cb=cb, co=co,
        kb_per_gc=cb / C["n"] / 1024,
        tot=S["total"] / C["total"], mut=S["mut"] / C["mut"], gc=S["gc"] / C["gc"],
        gc_share=100 * C["gc"] / C["total"],
        gc_extra=100 * (S["gc"] - C["gc"]) / C["total"],
        mut_save=100 * (C["mut"] - S["mut"]) / C["total"],
        net=100 * (C["total"] - S["total"]) / C["total"],
        us_gc_s=1e6 * S["gc"] / S["n"], us_gc_c=1e6 * C["gc"] / C["n"],
        ns_b_extra=1e9 * (S["gc"] - C["gc"]) / cb,
        ns_o_extra=1e9 * (S["gc"] - C["gc"]) / co,
        l2w=Sl["l2_whole"] / Cl["l2_whole"], l2g=Sl["l2_gc"] / Cl["l2_gc"], l2m=Sl["l2_mut"] / Cl["l2_mut"],
        l2_saved_gc=(Cl["l2_gc"] - Sl["l2_gc"]) / C["n"], l2_saved_mut=(Cl["l2_mut"] - Sl["l2_mut"]) / C["n"],
    ))
rows.sort(key=lambda r: -r["surv_b"])


def rank(v):
    o = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
            j += 1
        for k in range(i, j + 1):
            r[o[k]] = (i + j) / 2
        i = j + 1
    return r


def pearson(x, y):
    mx, my = st.mean(x), st.mean(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) ** .5


def spearman(x, y):
    return pearson(rank(x), rank(y))


def pval(x, y, n=100000):
    random.seed(1)
    rx = rank(x)
    ry = rank(y)
    obs = abs(pearson(rx, ry))
    ry = ry[:]
    hit = 0
    for _ in range(n):
        random.shuffle(ry)
        if abs(pearson(rx, ry)) >= obs - 1e-12:
            hit += 1
    return (hit + 1) / (n + 1)


def fit(x, y):
    mx, my = st.mean(x), st.mean(y)
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sum((a - mx) ** 2 for a in x)
    return my - b * mx, b


print("# survival vs efficiency (S=GiYSBF C=Cheney; time and L2 from out53 median of 5; survival from out67)\n")
print("## per benchmark")
print("| bench | surv bytes % | surv objs % | copied KB/GC | total S/C | mutator S/C | GC S/C | GC share C % | GC extra % | mutator saved % | net saved % | L2 in gc S/C | L2 in mut S/C | L2 in whole S/C |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in rows:
    print(f"| {r['b']} | {r['surv_b']:.2f} | {r['surv_o']:.2f} | {r['kb_per_gc']:.1f} | {r['tot']:.3f} | {r['mut']:.3f} | {r['gc']:.3f} | {r['gc_share']:.2f} | {r['gc_extra']:+.2f} | {r['mut_save']:+.2f} | {r['net']:+.2f} | {r['l2g']:.3f} | {r['l2m']:.3f} | {r['l2w']:.3f} |")

print("\n## rank correlation with survival (bytes): Spearman, p (permutation, 2-sided), and without Storage")
print("| metric | all 13: rho | p | no Storage: rho | p |")
print("|---|---|---|---|---|")
ns = [r for r in rows if r["b"] != "Storage"]
for key, name in [("gc", "GC time S/C"), ("gc_extra", "GC extra time, % of C total"), ("gc_share", "GC share of C total"),
                  ("tot", "total time S/C"), ("mut", "mutator time S/C"), ("mut_save", "mutator saved, % of C total"), ("net", "net saved, % of C total"),
                  ("l2g", "L2 lines in, gc S/C"), ("l2m", "L2 lines in, mutator S/C"), ("l2w", "L2 lines in, whole S/C")]:
    x, y = [r["surv_b"] for r in rows], [r[key] for r in rows]
    xn, yn = [r["surv_b"] for r in ns], [r[key] for r in ns]
    print(f"| {name} | {spearman(x, y):+.2f} | {pval(x, y):.4f} | {spearman(xn, yn):+.2f} | {pval(xn, yn):.4f} |")

print("\n## GC time per minor GC against KB copied per GC: time = a + b * KB")
x = [r["kb_per_gc"] for r in rows]
for name, key in (("Cheney", "us_gc_c"), ("GiYSBF", "us_gc_s")):
    y = [r[key] for r in rows]
    a, b = fit(x, y)
    print(f"{name}: a = {a:.1f} us per GC, b = {b:.3f} us per KB, Pearson r = {pearson(x, y):+.3f}")
    xn, yn = [r["kb_per_gc"] for r in ns], [r[key] for r in ns]
    a, b = fit(xn, yn)
    print(f"  no Storage: a = {a:.1f}, b = {b:.3f}, r = {pearson(xn, yn):+.3f}")
print("\n| bench | KB/GC | us/GC S | us/GC C | extra us/GC | extra ns per copied object | extra ns per copied KB | L2 lines saved/GC in gc | in mutator |")
print("|---|---|---|---|---|---|---|---|---|")
for r in rows:
    print(f"| {r['b']} | {r['kb_per_gc']:.1f} | {r['us_gc_s']:.1f} | {r['us_gc_c']:.1f} | {r['us_gc_s'] - r['us_gc_c']:+.1f} | {r['ns_o_extra']:+.1f} | {r['ns_b_extra'] * 1024:+.0f} | {r['l2_saved_gc']:+.0f} | {r['l2_saved_mut']:+.0f} |")

print("\n## copied data per second of run time, against GC extra time")
print("| bench | copied MB/s (C total time) | GC extra % | copied lines/GC | L2 lines saved/GC in gc | saved - copied |")
print("|---|---|---|---|---|---|")
for r in rows:
    r["mbs"] = r["cb"] / 1048576 / (r["gcs"] * r["us_gc_c"] / 1e6 * 100 / r["gc_share"])
    lines = r["kb_per_gc"] * 1024 / 64
    print(f"| {r['b']} | {r['mbs']:.1f} | {r['gc_extra']:+.2f} | {lines:.0f} | {r['l2_saved_gc']:.0f} | {r['l2_saved_gc'] - lines:+.0f} |")
x, y = [r["mbs"] for r in rows], [r["gc_extra"] for r in rows]
print(f"\ncopied MB/s vs GC extra %: Pearson r = {pearson(x, y):+.3f}, Spearman = {spearman(x, y):+.2f}")
xn, yn = [r["mbs"] for r in ns], [r["gc_extra"] for r in ns]
print(f"no Storage: Pearson r = {pearson(xn, yn):+.3f}, Spearman = {spearman(xn, yn):+.2f}")
x, y = [r["kb_per_gc"] * 1024 / 64 for r in rows], [r["l2_saved_gc"] for r in rows]
a, b = fit(x, y)
print(f"L2 lines saved per GC = {a:.0f} + {b:.2f} * copied lines, Pearson r = {pearson(x, y):+.3f}")
xn, yn = [r["kb_per_gc"] * 1024 / 64 for r in ns], [r["l2_saved_gc"] for r in ns]
a, b = fit(xn, yn)
print(f"no Storage: {a:.0f} + {b:.2f} * copied lines, r = {pearson(xn, yn):+.3f}")
