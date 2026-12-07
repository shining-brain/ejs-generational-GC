#!/usr/bin/env python3
"""analyze_out85.py [OUTDIR] — GiY with one inline-cache pass vs Cheney, old pages prepared. Medians."""
import glob, re, statistics as st, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "out85"
PAT = {"total": r"^Total execution:\s+([\d.]+)", "mut": r"^\s+Business logic:\s+([\d.]+)", "gc": r"^\s+GC overhead\(full\):\s+([\d.]+)",
       "core": r"^GC core total:\s+([\d.]+)", "n": r"^Minor GC count:\s+(\d+)"}
def med(b, v):
    rows = []
    for p in glob.glob(f"{OUT}/{b}.{v}.rep*.out"):
        d = {}
        for line in open(p, errors="replace"):
            for k, r in PAT.items():
                m = re.match(r, line)
                if m and k not in d: d[k] = float(m.group(1))
        if len(d) == len(PAT): rows.append(d)
    return {k: st.median(r[k] for r in rows) for k in PAT} if rows else None
print(f"# {OUT}  old pages prepared, young 0.5 MB, median (G/C below 1.000 = GiY faster)\n")
print("| benchmark | Cheney s | G/C (out84 GiY) | G/C (one IC pass) | GC s: Cheney / GiY / GiY one pass | GC outside core, us per GC: Cheney / GiY / one pass | GC count same |")
print("|---|---|---|---|---|---|---|")
for b in "Mandelbrot NBody DeltaBlue CD".split():
    C, G, I = (med(b, v) for v in ("cNp896", "gSFp896", "gSFIp896"))
    if not (C and G and I): print(f"| {b} | - |"); continue
    t = C["total"]; o = lambda x: 1e6 * (x["gc"] - x["core"]) / x["n"]
    print(f"| {b} | {t:.1f} | {G['total']/t:.3f} | {I['total']/t:.3f} | {C['gc']:.2f} / {G['gc']:.2f} / {I['gc']:.2f} | {o(C):.1f} / {o(G):.1f} / {o(I):.1f} | {'yes' if C['n'] == G['n'] == I['n'] else 'NO'} |")
