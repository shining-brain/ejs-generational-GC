#!/usr/bin/env python3
"""analyze_out65.py — repeated runs of the current ReadBinaryTree (cur) and the same file plus one empty
object at the top (pad), to see how stable GiYSBF vs Cheney is.

Usage: python3 analyze_out65.py [OUTDIR]   (default out65)
"""
import glob
import re
import statistics
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "out65"
RUNTIME = re.compile(r"^Total Runtime:\s+(\d+)us")
GCTIME = re.compile(r"^\s+GC overhead\(full\):\s+([\d.]+) sec")


def parse(path):
    rt = gc = None
    with open(path, errors="replace") as f:
        for line in f:
            m = RUNTIME.match(line)
            if m:
                rt = int(m.group(1)) / 1e6
            m = GCTIME.match(line)
            if m and gc is None:
                gc = float(m.group(1))
    return rt, gc


def runs(f, cfg):
    out = {}
    for p in glob.glob(f"{OUT}/{f}.{cfg}.rep*.out"):
        r = int(re.search(r"rep(\d+)", p).group(1))
        out[r] = parse(p)
    return out


def main():
    print(f"# {OUT}  ReadBinaryTree repeated runs  (S=GiYSBF C=Cheney)")
    print("cur = benchmarks/ReadBinaryTree.js as it is; pad = same file plus `var pad = {};` at the top")
    print("(shifts every later object by 32 bytes). Runs are interleaved: rep1 cur S, cur C, pad S, pad C, rep2 ...\n")

    for f in ["cur", "pad"]:
        s, c = runs(f, "giysbf"), runs(f, "cheney")
        reps = sorted(set(s) & set(c))
        print(f"## {f}")
        print("| rep | runtime S (s) | runtime C (s) | S/C | GC S (s) | GC C (s) |")
        print("|---|---|---|---|---|---|")
        for r in reps:
            print(f"| {r} | {s[r][0]:.2f} | {c[r][0]:.2f} | {s[r][0] / c[r][0]:.3f} | {s[r][1]:.2f} | {c[r][1]:.2f} |")
        if reps:
            sv = [s[r][0] for r in reps]
            cv = [c[r][0] for r in reps]
            ratios = [s[r][0] / c[r][0] for r in reps]
            print(f"| median | {statistics.median(sv):.2f} | {statistics.median(cv):.2f} | "
                  f"{statistics.median(sv) / statistics.median(cv):.3f} | | |")
            print(f"| min - max | {min(sv):.2f} - {max(sv):.2f} | {min(cv):.2f} - {max(cv):.2f} | "
                  f"{min(ratios):.3f} - {max(ratios):.3f} | | |")
            print(f"\nGiY faster in {sum(x < 1 for x in ratios)} of {len(ratios)} reps.\n")


if __name__ == "__main__":
    main()
