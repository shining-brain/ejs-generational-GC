#!/usr/bin/env python3
"""analyze_out81.py — 13 AWFY: GiY (same weak rule) vs Cheney. Usage: python3 analyze_out81.py [OUTDIR]"""
import glob, re, statistics as st, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "out81"
BENCH = "Storage Havlak CD Mandelbrot NBody DeltaBlue".split()
PAT = {"total": r"^Total execution:\s+([\d.]+)", "mut": r"^\s+Business logic:\s+([\d.]+)", "gc": r"^\s+GC overhead\(full\):\s+([\d.]+)"}
def med(b, v):
    rows = []
    for p in glob.glob(f"{OUT}/{b}.{v}.rep*.out"):
        d = {}
        for line in open(p, errors="replace"):
            for k, r in PAT.items():
                m = re.match(r, line)
                if m and k not in d:
                    d[k] = float(m.group(1))
        if len(d) == 3:
            rows.append(d)
    return ({k: st.median(r[k] for r in rows) for k in PAT}, len(rows)) if rows else (None, 0)
print(f"# {OUT}  6 AWFY (GC share >= 2.7%), young 0.5 MB, median (S/C below 1.000 = GiY faster)\n")
print("| benchmark | runs | Cheney s | GC share | S/C (same weak rule) | S/C (+FASTPATH) | mutator saved | GC extra (+FASTPATH) |")
print("|---|---|---|---|---|---|---|---|")
for b in BENCH:
    C, n = med(b, "cN896"); S, _ = med(b, "gS896"); F, _ = med(b, "gSF896")
    if not (C and S and F):
        print(f"| {b} | - |"); continue
    t = C["total"]
    print(f"| {b} | {n} | {t:.1f} | {100*C['gc']/t:.1f}% | {S['total']/t:.3f} | {F['total']/t:.3f} | "
          f"{100*(C['mut']-F['mut'])/t:+.2f}% | {100*(F['gc']-C['gc'])/t:+.2f}% |")
