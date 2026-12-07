#!/usr/bin/env python3
"""analyze_out82.py — HotTable grid: GiY / Cheney total time, median. Usage: python3 analyze_out82.py [OUTDIR]"""
import glob, re, statistics as st, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "out82"
G, C = (sys.argv[2], sys.argv[3]) if len(sys.argv) > 3 else ("gSF896", "cN896")
PAT = {"total": r"^Total execution:\s+([\d.]+)", "mut": r"^\s+Business logic:\s+([\d.]+)", "gc": r"^\s+GC overhead\(full\):\s+([\d.]+)"}
def med(n, v):
    rows = []
    for p in glob.glob(f"{OUT}/{n}.{v}.rep*.out"):
        d = {}
        for line in open(p, errors="replace"):
            for k, r in PAT.items():
                m = re.match(r, line)
                if m and k not in d:
                    d[k] = float(m.group(1))
        if len(d) == 3:
            rows.append(d)
    return {k: st.median(r[k] for r in rows) for k in PAT} if rows else None
cells = {}
for p in glob.glob(f"{OUT}/h*_k*.{C}.rep1.out"):
    n = p.split("/")[-1].split(".")[0]
    h, k = map(int, re.match(r"h(\d+)_k(\d+)", n).groups())
    S, Cc = med(n, G), med(n, C)
    if S and Cc:
        cells[(h, k)] = (S, Cc)
ks = sorted({k for _, k in cells}, key=lambda k: 0 if k == 0 else 1 / k)
print(f"# {OUT}  HotTable: total time GiY / Cheney (below 1.000 = GiY faster), median\n")
print("| hot table | " + " | ".join(f"survive {0 if k == 0 else 100 / k:g}%" for k in ks) + " |")
print("|---|" + "---|" * len(ks))
for h in sorted({h for h, _ in cells}):
    print(f"| {h} KB | " + " | ".join(f"{cells[(h, k)][0]['total'] / cells[(h, k)][1]['total']:.3f}" if (h, k) in cells else "-" for k in ks) + " |")
print("\n## where the difference comes from, % of Cheney total time (positive = GiY better)\n")
print("| hot table | survive | Cheney s | GC share | mutator | GC | total |")
print("|---|---|---|---|---|---|---|")
for (h, k), (S, Cc) in sorted(cells.items()):
    t = Cc["total"]
    print(f"| {h} KB | {0 if k == 0 else 100 / k:g}% | {t:.2f} | {100 * Cc['gc'] / t:.1f}% | {100 * (Cc['mut'] - S['mut']) / t:+.2f} | "
          f"{100 * (Cc['gc'] - S['gc']) / t:+.2f} | {100 * (t - S['total']) / t:+.2f} |")
