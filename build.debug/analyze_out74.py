#!/usr/bin/env python3
"""analyze_out74.py — median times by test and VM. Usage: python3 analyze_out74.py [OUTDIR]"""
import glob, re, statistics as st, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "out74"
PAT = {"total": r"^Total execution:\s+([\d.]+)", "mut": r"^\s+Business logic:\s+([\d.]+)", "gc": r"^\s+GC overhead\(full\):\s+([\d.]+)", "n": r"^Minor GC count:\s+(\d+)"}
rows = {}
for p in glob.glob(f"{OUT}/*.rep*.out"):
    t, v = p.split("/")[-1].split(".")[:2]
    d = {}
    for line in open(p, errors="replace"):
        for k, r in PAT.items():
            m = re.match(r, line)
            if m and k not in d:
                d[k] = float(m.group(1))
    if len(d) == 4:
        rows.setdefault((t, v), []).append(d)
print("| test | VM | runs | total s (min..max) | mutator s | GC s | minor GCs |")
print("|---|---|---|---|---|---|---|")
for (t, v), r in sorted(rows.items()):
    tot = [x["total"] for x in r]
    print(f"| {t} | {v} | {len(r)} | {st.median(tot):.3f} ({min(tot):.3f}..{max(tot):.3f}) | {st.median(x['mut'] for x in r):.3f} | {st.median(x['gc'] for x in r):.3f} | {r[0]['n']:.0f} |")
