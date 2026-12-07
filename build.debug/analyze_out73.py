#!/usr/bin/env python3
"""analyze_out73.py — GiY vs Cheney at several young sizes (median over reps).

Usage: python3 analyze_out73.py [OUTDIR]   (default out73)
"""
import glob
import re
import statistics as st
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "out73"
BENCH = ["DeltaBlue", "Sieve", "CD", "Storage", "Havlak"]
YOUNG = {896: "0.5 MB", 2048: "1.5 MB", 4096: "3.3 MB", 8192: "6.9 MB"}
PAT = {
    "total": re.compile(r"^Total execution:\s+([\d.]+) sec"),
    "mut": re.compile(r"^\s+Business logic:\s+([\d.]+) sec"),
    "gc": re.compile(r"^\s+GC overhead\(full\):\s+([\d.]+) sec"),
    "n": re.compile(r"^Minor GC count:\s+(\d+)"),
}


def parse(p):
    out = {}
    for line in open(p, errors="replace"):
        for k, r in PAT.items():
            m = r.match(line)
            if m and k not in out:
                out[k] = float(m.group(1))
    return out


def med(b, v, k):
    rows = [parse(p) for p in glob.glob(f"{OUT}/{b}.{v}{k}.rep*.out")]
    rows = [r for r in rows if len(r) == len(PAT)]
    if not rows:
        return None
    return {x: st.median(r[x] for r in rows) for x in PAT}


print(f"# {OUT}  young size: GiY (S) vs Cheney (C), no -pg, median\n")
print("| benchmark | young | minor GCs | C total (s) | S/C total | C GC share | GC S/C | mutator saved | GC extra | net saved |")
print("|---|---|---|---|---|---|---|---|---|---|")
for b in BENCH:
    for k, y in YOUNG.items():
        S, C = med(b, "g", k), med(b, "c", k)
        if S is None or C is None:
            print(f"| {b} | {y} | - | - | - | - | - | - | - | - |")
            continue
        t = C["total"]
        print(f"| {b} | {y} | {C['n']:.0f} | {t:.1f} | {S['total'] / t:.3f} | {100 * C['gc'] / t:.1f}% | {S['gc'] / C['gc']:.3f} | "
              f"{100 * (C['mut'] - S['mut']) / t:+.2f}% | {100 * (S['gc'] - C['gc']) / t:+.2f}% | {100 * (t - S['total']) / t:+.2f}% |")
