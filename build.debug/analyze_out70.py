#!/usr/bin/env python3
"""analyze_out70.py — HotChase grid: GiY vs Cheney by hot data size, survival and pointer steps.

Usage: python3 analyze_out70.py [OUTDIR]   (default out70)
"""
import glob
import re
import statistics as st
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "out70"
PAT = {
    "total": re.compile(r"^Total execution:\s+([\d.]+) sec"),
    "mut": re.compile(r"^\s+Business logic:\s+([\d.]+) sec"),
    "gc": re.compile(r"^\s+GC overhead\(full\):\s+([\d.]+) sec"),
}


def parse(path):
    out = {}
    for line in open(path, errors="replace"):
        for k, p in PAT.items():
            m = p.match(line)
            if m and k not in out:
                out[k] = float(m.group(1))
    return out


def med(name, vm, key):
    v = [parse(p).get(key) for p in glob.glob(f"{OUT}/{name}.{vm}.rep*.out")]
    v = [x for x in v if x is not None]
    return st.median(v) if v else None


names = sorted({re.match(r".*/(h\d+_k\d+_s\d+)\.", p).group(1) for p in glob.glob(f"{OUT}/h*.out")})
cells = {}
for n in names:
    h, k, s = map(int, re.match(r"h(\d+)_k(\d+)_s(\d+)", n).groups())
    S = {x: med(n, "giy896", x) for x in PAT}
    C = {x: med(n, "che896", x) for x in PAT}
    if None in S.values() or None in C.values():
        continue
    cells[(h, k, s)] = (S, C)

print(f"# {OUT}  HotChase: run time GiY / Cheney (below 1.000 = GiY faster), median")
print("Each node is 32 B, so hot data size = 32 B x 2^bits. survival = 1 / keep, and keep 0 = almost nothing survives.\n")
for s in sorted({c[2] for c in cells}):
    print(f"## {s} pointer steps per allocated object")
    ks = sorted({c[1] for c in cells}, key=lambda k: 0 if k == 0 else 1 / k)
    print("| hot data | " + " | ".join(f"survive {0 if k == 0 else 100 / k:.0f}%" for k in ks) + " |")
    print("|---|" + "---|" * len(ks))
    for h in sorted({c[0] for c in cells}):
        row = []
        for k in ks:
            c = cells.get((h, k, s))
            row.append("-" if c is None else f"{c[0]['total'] / c[1]['total']:.3f}")
        print(f"| {32 * (1 << h) / 1048576:g} MB | " + " | ".join(row) + " |")
    print()

print("## where the difference comes from, % of Cheney total time (positive = GiY better)")
print("| hot data | survive | steps | Cheney s | GC share | mutator | GC | total |")
print("|---|---|---|---|---|---|---|---|")
for (h, k, s), (S, C) in sorted(cells.items(), key=lambda kv: kv[1][0]["total"] / kv[1][1]["total"]):
    t = C["total"]
    print(f"| {32 * (1 << h) / 1048576:g} MB | {0 if k == 0 else 100 / k:.0f}% | {s} | {t:.2f} | {100 * C['gc'] / t:.1f}% | "
          f"{100 * (C['mut'] - S['mut']) / t:+.2f} | {100 * (C['gc'] - S['gc']) / t:+.2f} | {100 * (t - S['total']) / t:+.2f} |")
