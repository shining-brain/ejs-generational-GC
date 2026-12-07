#!/usr/bin/env python3
"""analyze_out91.py [OUTDIR] — BigKeep grid, GiY gPA896 vs Cheney cPA896, both prepare old pages ahead in GC time, no prefault. Medians.
Tables: total time G/C and GC time G/C, with and without prepared old pages."""
import glob, re, statistics as st, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "out91"
PAT = {"total": r"^Total execution:\s+([\d.]+)", "mut": r"^\s+Business logic:\s+([\d.]+)", "gc": r"^\s+GC overhead\(full\):\s+([\d.]+)"}
def med(n, v, m):
    rows = []
    for p in glob.glob(f"{OUT}/{n}.{v}.{m}.rep*.out"):
        d = {}
        for line in open(p, errors="replace"):
            for k, r in PAT.items():
                mm = re.match(r, line)
                if mm and k not in d: d[k] = float(mm.group(1))
        if len(d) == 3: rows.append(d)
    return {k: st.median(r[k] for r in rows) for k in PAT} if rows else None
NS, KS = [4, 16, 64, 256, 1024, 4096], [1, 2, 4, 8, 16, 32]
SURV = {1: "100%", 2: "50%", 4: "25%", 8: "12.5%", 16: "6.25%", 32: "3.1%"}
G_VM, C_VM = "gPA896", "cPA896"
for m, title in (("noprep", "no prefault, both populate ahead"),):
    for key, what in (("total", "total time"), ("gc", "GC time")):
        print(f"\n# {OUT}  BigKeep, {title}: {what} GiY / Cheney (below 1.000 = GiY faster), median\n")
        print("| array size | " + " | ".join(f"survive {SURV[k]}" for k in KS) + " |")
        print("|---|" + "---|" * len(KS))
        for N in NS:
            cells = []
            for K in KS:
                C, G = med(f"n{N}_k{K}", C_VM, m), med(f"n{N}_k{K}", G_VM, m)
                cells.append(f"{G[key]/C[key]:.3f}" if C and G else "-")
            print(f"| {N} elements ({8*N} B) | " + " | ".join(cells) + " |")
print("\n## seconds (median), no prefault, populate ahead: Cheney total / GC  vs  GiY total / GC\n")
print("| cell | Cheney | GiY | GC share (Cheney) |\n|---|---|---|---|")
for N in NS:
    for K in KS:
        C, G = med(f"n{N}_k{K}", C_VM, "noprep"), med(f"n{N}_k{K}", G_VM, "noprep")
        if C and G:
            print(f"| n{N} k{K} | {C['total']:.2f} / {C['gc']:.2f} | {G['total']:.2f} / {G['gc']:.2f} | {100*C['gc']/C['total']:.0f}% |")
