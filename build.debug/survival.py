#!/usr/bin/env python3
"""survival.py — survival rate table from run_out67.sh output.

Usage: python3 survival.py OUTDIR
"""
import re
import sys

OUT = sys.argv[1]
BENCH = "Bounce CD DeltaBlue Havlak List Mandelbrot NBody Permute Queens Richards Sieve Storage Towers".split()
SEEN = re.compile(r"^Young allocs \(before last GC\):\s+(\d+) objs, (\d+) bytes")
COPIED = re.compile(r"^Copied by minor GC:\s+(\d+) objs, (\d+) bytes")
GCS = re.compile(r"^Minor GC count:\s+(\d+)")


def parse(path):
    info = {}
    try:
        with open(path, errors="replace") as f:
            for line in f:
                for key, pat in (("seen", SEEN), ("copied", COPIED), ("gcs", GCS)):
                    m = pat.match(line)
                    if m:
                        info[key] = tuple(int(x) for x in m.groups())
    except FileNotFoundError:
        pass
    return info


print(f"# {OUT}  Survival rate (Cheney, 1 run)\n")
print("Survival rate = data copied out of the young space by minor GC / data allocated in the young space.")
print("Bytes include the object header.\n")
print("| benchmark | minor GCs | survival (objects) | survival (bytes) |")
print("|---|---|---|---|")
for b in BENCH:
    i = parse(f"{OUT}/{b}.out")
    if "seen" not in i or "copied" not in i:
        print(f"| {b} | - | - | - |")
        continue
    (so, sb), (co, cb) = i["seen"], i["copied"]
    print(f"| {b} | {i['gcs'][0]} | {100.0 * co / so:.2f}% | {100.0 * cb / sb:.2f}% |")
