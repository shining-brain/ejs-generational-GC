#!/usr/bin/env python3
"""analyze_out92.py [OUTDIR] — 6 AWFY, fair Cheney vs GiY (one-pass array copy), no prefault, both populate ahead in GC time. Medians.
Also shows out84 (old Cheney vs older GiY, prepared) for comparison."""
import glob, re, statistics as st, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "out92"
PAT = {"total": r"^Total execution:\s+([\d.]+)", "mut": r"^\s+Business logic:\s+([\d.]+)", "gc": r"^\s+GC overhead\(full\):\s+([\d.]+)",
       "n": r"^Minor GC count:\s+(\d+)"}
def med(out, b, v):
    rows = []
    for p in glob.glob(f"{out}/{b}.{v}.rep*.out"):
        d = {}
        it = 0
        for line in open(p, errors="replace"):
            if "iterations" in line or "average" in line: it += 1
            for k, r in PAT.items():
                m = re.match(r, line)
                if m and k not in d: d[k] = float(m.group(1))
        d["it"] = it
        if len(d) == len(PAT) + 1: rows.append(d)
    return {k: st.median(r[k] for r in rows) for k in rows[0]} if rows else None
print(f"# {OUT}  6 AWFY, young 0.5 MB, no prefault, both populate ahead in GC time, median (G/C below 1.000 = GiY faster)\n")
print("| benchmark | Cheney s | GC share | G/C now | G/C out89 (prepared pages) | GC s Cheney / GiY | mutator saved | same GC count |")
print("|---|---|---|---|---|---|---|---|")
for b in "Storage Havlak CD Mandelbrot NBody DeltaBlue".split():
    C, G = med(OUT, b, "cPA896"), med(OUT, b, "gPA896")
    C4, G4 = med("out89", b, "cNIp896"), med("out89", b, "gSFIANp896")
    if not (C and G): print(f"| {b} | - |"); continue
    t = C["total"]
    old = f"{G4['total']/C4['total']:.3f}" if C4 and G4 else "-"
    print(f"| {b} | {t:.1f} | {100*C['gc']/t:.1f}% | {G['total']/t:.3f} | {old} | {C['gc']:.2f} / {G['gc']:.2f} | {100*(C['mut']-G['mut'])/t:+.2f}% | "
          f"{'yes' if C['n'] == G['n'] and C['it'] == G['it'] else 'NO'} |")
