#!/usr/bin/env python3
"""analyze_out60.py — ReadBinaryTree parameter sweep (runtime only, median of reps).

Usage: python3 analyze_out60.py [OUTDIR]   (default out60)
"""
import glob
import os
import re
import statistics
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "out60"
RUNTIME = re.compile(r"^Total Runtime:\s+(\d+)us")
GCTIME = re.compile(r"^\s+GC overhead\(full\):\s+([\d.]+) sec")
FORWARD = re.compile(r"^\s+Forward per GC:\s+([\d.]+)")


def parse(path):
    info = {}
    with open(path, errors="replace") as f:
        for line in f:
            for key, pat in (("runtime", RUNTIME), ("gc", GCTIME), ("fwd", FORWARD)):
                m = pat.match(line)
                if m and key not in info:
                    info[key] = float(m.group(1))
    if "runtime" in info:
        info["runtime"] /= 1e6
    return info


def med(name, cfg, key):
    vals = [parse(f).get(key) for f in glob.glob(f"{OUT}/{name}.{cfg}.rep*.out")]
    vals = [v for v in vals if v is not None]
    return statistics.median(vals) if vals else None


def main():
    names = sorted(os.path.basename(f)[:-4] for f in glob.glob(f"{OUT}/sbc/*.sbc"))
    rows = []
    for n in names:
        s, c = med(n, "giysbf", "runtime"), med(n, "cheney", "runtime")
        if s is None or c is None:
            continue
        rows.append((s / c, n, s, c, med(n, "cheney", "gc"), med(n, "cheney", "fwd")))
    print(f"# {OUT}  ReadBinaryTree parameter sweep  (S=GiYSBF C=Cheney, median of 3 runs, 3 iterations x 100 steps)")
    print("o = old tree depth, n = new tree depth, w = walks per step. Sorted by S/C (smaller = GiY better).\n")
    print("| config | runtime S (s) | runtime C (s) | S/C | GC share C | copied objects per GC C |")
    print("|---|---|---|---|---|---|")
    for r, n, s, c, gc, fwd in sorted(rows):
        share = "-" if gc is None else f"{100 * gc / c:.1f}%"
        print(f"| {n} | {s:.2f} | {c:.2f} | {r:.3f} | {share} | {'-' if fwd is None else f'{fwd:.0f}'} |")


if __name__ == "__main__":
    main()
