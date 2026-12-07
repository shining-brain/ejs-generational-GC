#!/usr/bin/env python3
"""analyze_out66.py — does a different node size remove the 32-byte shift effect?

node2 = current node (left, right); node3 = every node also has `id`; mixed = only even-depth nodes have `id`.
cur = file as it is; pad = plus `var pad = {};` at the top (shifts later objects by 32 bytes).

Usage: python3 analyze_out66.py [OUTDIR]   (default out66)
"""
import glob
import os
import re
import statistics
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "out66"
RUNTIME = re.compile(r"^Total Runtime:\s+(\d+)us")
AVG = re.compile(r"^Avg alloc size:\s+([\d.]+) bytes")
ALLOCS = re.compile(r"^Total allocations:\s+(\d+)")


def parse(path):
    info = {}
    with open(path, errors="replace") as f:
        for line in f:
            for key, pat in (("rt", RUNTIME), ("avg", AVG), ("allocs", ALLOCS)):
                m = pat.match(line)
                if m and key not in info:
                    info[key] = float(m.group(1))
    return info


def main():
    names = sorted(os.path.basename(p)[:-4] for p in glob.glob(f"{OUT}/sbc/*.sbc"))
    print(f"# {OUT}  ReadBinaryTree: node size vs the 32-byte shift  (S=GiYSBF C=Cheney, 5 runs each, 5 iterations x 200 steps)")
    print("node2 = left, right ; node3 = left, right, id ; mixed = id only on even-depth nodes.")
    print("cur = file as it is ; pad = plus `var pad = {};` at the top (shifts later objects by 32 bytes).\n")
    print("| version | runtime S (s, median) | runtime C (s, median) | S/C | S/C per run (min - max) | GiY faster | avg alloc size (B) |")
    print("|---|---|---|---|---|---|---|")
    for n in names:
        s = {re.search(r"rep(\d+)", p).group(1): parse(p) for p in glob.glob(f"{OUT}/{n}.giysbf.rep*.out")}
        c = {re.search(r"rep(\d+)", p).group(1): parse(p) for p in glob.glob(f"{OUT}/{n}.cheney.rep*.out")}
        reps = sorted(r for r in set(s) & set(c) if "rt" in s[r] and "rt" in c[r])
        if not reps:
            continue
        sv = [s[r]["rt"] / 1e6 for r in reps]
        cv = [c[r]["rt"] / 1e6 for r in reps]
        ratios = [a / b for a, b in zip(sv, cv)]
        avg = s[reps[0]].get("avg")
        print(f"| {n} | {statistics.median(sv):.2f} | {statistics.median(cv):.2f} | "
              f"{statistics.median(sv) / statistics.median(cv):.3f} | {min(ratios):.3f} - {max(ratios):.3f} | "
              f"{sum(r < 1 for r in ratios)} / {len(ratios)} | {'-' if avg is None else f'{avg:.1f}'} |")


if __name__ == "__main__":
    main()
