#!/usr/bin/env python3
"""analyze_out54.py — tables for out54 (Top-Down stall cycles + L3 metrics).

Usage: python3 analyze_out54.py [OUTDIR]   (default out54; median over reps)
"""
import glob
import os
import re
import statistics
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "out54"
BENCH = "Bounce CD DeltaBlue Havlak List Mandelbrot NBody Permute Queens Richards Sieve Storage Towers".split()
CFGS = ["giysbf", "cheney"]
LABELS = ["L2_LINES_IN.ALL", "L2_RFO_MISS(write)", "L2_DEMAND_RD_MISS"]
SLOTS = {
    "stallA": ["cycles", "stalls_total", "stalls_mem_any"],
    "stallB": ["stalls_l1d_miss", "stalls_l2_miss", "stalls_l3_miss"],
    "l3A": ["ocr_l3_miss", "ocr_l3_hit", "llc_miss"],
    "l3B": ["l2_out_nonsilent", "llc_ref", "ld_ret_l3_miss"],
}
PARTS = ["whole", "gc", "mutator"]
LINE = re.compile(r"^(\S+)\s+whole=(-?\d+)\s+gc=(-?\d+)\s+mutator=(-?\d+)")


def parse(path):
    vals = {}
    with open(path, errors="replace") as f:
        for line in f:
            m = LINE.match(line)
            if m and m.group(1) in LABELS:
                vals[LABELS.index(m.group(1))] = tuple(int(x) for x in m.groups()[1:])
    return vals if len(vals) == 3 else None


def load():
    """data[cfg][bench][metric][part] = median over reps (None if missing)."""
    data = {c: {b: {} for b in BENCH} for c in CFGS}
    for p, names in SLOTS.items():
        for c in CFGS:
            for b in BENCH:
                reps = [parse(f) for f in sorted(glob.glob(f"{OUT}/{p}/{c}/{b}.rep*.out"))]
                reps = [r for r in reps if r]
                for i, n in enumerate(names):
                    data[c][b][n] = ({part: statistics.median(r[i][k] for r in reps)
                                      for k, part in enumerate(PARTS)} if reps else None)
    return data


def g(d, c, b, m, part):
    v = d[c][b].get(m)
    return None if v is None else v[part]


def pct(a, b):
    return "-" if a is None or not b else f"{100.0 * a / b:6.3f}%"


def ratio(a, b):
    return "-" if a is None or not b else f"{a / b:6.3f}"


def main():
    d = load()
    print(f"# {OUT}  (median over reps; S=GiYSBF C=Cheney)\n")

    print("## 1. Top-Down stall cycles as % of the SAME config's cycles of that part")
    print("L2-bound = stalls_l1d_miss - stalls_l2_miss ; L3-bound = stalls_l2_miss - stalls_l3_miss ; DRAM-bound = stalls_l3_miss\n")
    for part in PARTS:
        print(f"### {part}")
        print("| bench | cfg | cycles(1e9) | stalls_total | mem_any | L1D-miss | L2-bound | L3-bound | DRAM-bound |")
        print("|---|---|---|---|---|---|---|---|---|")
        for b in BENCH:
            for c in CFGS:
                cyc = g(d, c, b, "cycles", part)
                l1 = g(d, c, b, "stalls_l1d_miss", part)
                l2 = g(d, c, b, "stalls_l2_miss", part)
                l3 = g(d, c, b, "stalls_l3_miss", part)
                l2b = None if l1 is None or l2 is None else l1 - l2
                l3b = None if l2 is None or l3 is None else l2 - l3
                print(f"| {b} | {c} | {'-' if cyc is None else f'{cyc/1e9:.2f}'} | "
                      f"{pct(g(d, c, b, 'stalls_total', part), cyc)} | {pct(g(d, c, b, 'stalls_mem_any', part), cyc)} | "
                      f"{pct(l1, cyc)} | {pct(l2b, cyc)} | {pct(l3b, cyc)} | {pct(l3, cyc)} |")
        print()

    print("## 2. Cycles saved by GiYSBF per level, as % of Cheney cycles of that part  ((C - S) / C_cycles)")
    print("Positive = GiYSBF stalls less. 'total cycles' column = overall cycle difference for reference.\n")
    for part in PARTS:
        print(f"### {part}")
        print("| bench | total cycles | L2-bound | L3-bound | DRAM-bound | stalls_total |")
        print("|---|---|---|---|---|---|")
        for b in BENCH:
            cc = g(d, "cheney", b, "cycles", part)

            def lvl(c):
                l1, l2, l3 = (g(d, c, b, m, part) for m in ("stalls_l1d_miss", "stalls_l2_miss", "stalls_l3_miss"))
                if None in (l1, l2, l3):
                    return None
                return l1 - l2, l2 - l3, l3

            ls, lc = lvl("giysbf"), lvl("cheney")
            cells = []
            cs = g(d, "giysbf", b, "cycles", part)
            cells.append("-" if cs is None or not cc else pct(cc - cs, cc))
            for i in range(3):
                cells.append("-" if ls is None or lc is None else pct(lc[i] - ls[i], cc))
            st, ct = g(d, "giysbf", b, "stalls_total", part), g(d, "cheney", b, "stalls_total", part)
            cells.append("-" if st is None or ct is None else pct(ct - st, cc))
            print(f"| {b} | " + " | ".join(cells) + " |")
        print()

    print("## 3. L3 metrics (absolute, 1e6) and S/C ratio")
    print("ocr_l3_miss = data reads missing L3 (incl. HW prefetch) ~ lines from DRAM; l2_out_nonsilent ~ L3 lines in;")
    print("llc_* = core demand requests to L3 (longest_lat_cache); ld_ret_l3_miss = retired loads served beyond L3.\n")
    metrics = ["ocr_l3_miss", "ocr_l3_hit", "l2_out_nonsilent", "llc_ref", "llc_miss", "ld_ret_l3_miss"]
    for part in PARTS:
        print(f"### {part}")
        print("| bench | " + " | ".join(f"{m} S | C | S/C" for m in metrics) + " | L3 miss rate S | C |")
        print("|---|" + "---|---|---|" * len(metrics) + "---|---|")
        for b in BENCH:
            cells = []
            for m in metrics:
                s, c = g(d, "giysbf", b, m, part), g(d, "cheney", b, m, part)
                cells += ["-" if s is None else f"{s/1e6:.2f}", "-" if c is None else f"{c/1e6:.2f}", ratio(s, c)]
            for c in CFGS:
                mi, hi = g(d, c, b, "ocr_l3_miss", part), g(d, c, b, "ocr_l3_hit", part)
                cells.append("-" if mi is None or hi is None or mi + hi == 0 else f"{100.0*mi/(mi+hi):.1f}%")
            print(f"| {b} | " + " | ".join(cells) + " |")
        print()


if __name__ == "__main__":
    main()
