#!/usr/bin/env python3
"""analyze_out83.py [OUTDIR] — HotTable with/without old-space prefault. Medians."""
import glob, re, statistics as st, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "out83"
CELLS = "h512_k2 h1024_k2 h2048_k2 h4096_k2 h1024_k1 h2048_k1 h4096_k1".split()
PAT = {"total": r"^Total execution:\s+([\d.]+)", "mut": r"^\s+Business logic:\s+([\d.]+)", "gc": r"^\s+GC overhead\(full\):\s+([\d.]+)"}
EVS = ["mem_load_retired.l2_miss", "mem_load_retired.l3_miss"]
def med(n, v):
    rows = []
    for p in glob.glob(f"{OUT}/{n}.{v}.rep*.out"):
        d = {}
        for line in open(p, errors="replace"):
            for k, r in PAT.items():
                m = re.match(r, line)
                if m and k not in d: d[k] = float(m.group(1))
        try:
            for line in open(p[:-4] + ".perf"):
                f = line.split(",")
                if len(f) > 2 and f[2] in EVS: d[f[2]] = float(f[0])
        except OSError: pass
        if len(d) == 5: rows.append(d)
    return {k: st.median(r[k] for r in rows) for k in rows[0]} if rows else None
def name(n):
    h, k = n.split("_k"); return f"{int(h[1:])//1024 or 0.5:g} MB" if int(h[1:]) >= 1024 else "0.5 MB", {"2": "50%", "1": "100%"}[k]
print(f"# {OUT}  HotTable, young 0.5 MB, one program at a time, median (G/C below 1.000 = GiY faster)\n")
print("| hot table | survive | G/C no prefault | G/C prefault | mutator saved (prefault) | GC extra (prefault) | L2 miss C→G (prefault) | L3 miss C→G (prefault) |")
print("|---|---|---|---|---|---|---|---|")
for n in CELLS:
    C, G, Cp, Gp = (med(n, v) for v in ("cN896", "gSF896", "cNp896", "gSFp896"))
    if not all((C, G, Cp, Gp)): print(f"| {n} | - |"); continue
    h, s = name(n); t = Cp["total"]
    print(f"| {h} | {s} | {G['total']/C['total']:.3f} | {Gp['total']/Cp['total']:.3f} | {100*(Cp['mut']-Gp['mut'])/t:+.2f}% | {100*(Gp['gc']-Cp['gc'])/t:+.2f}% | "
          f"{Cp[EVS[0]]/1e6:.1f}M→{Gp[EVS[0]]/1e6:.1f}M | {Cp[EVS[1]]/1e6:.1f}M→{Gp[EVS[1]]/1e6:.1f}M |")
print("\n## seconds (median): total / mutator / GC\n")
print("| cell | Cheney | GiY | Cheney prefault | GiY prefault |\n|---|---|---|---|---|")
for n in CELLS:
    r = [med(n, v) for v in ("cN896", "gSF896", "cNp896", "gSFp896")]
    print(f"| {n} | " + " | ".join(f"{x['total']:.2f} / {x['mut']:.2f} / {x['gc']:.3f}" if x else "-" for x in r) + " |")
