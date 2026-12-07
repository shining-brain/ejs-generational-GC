#!/usr/bin/env python3
"""analyze_out62.py — tables for out62 (ReadBinaryTree, two best settings from the sweeps).

Usage: python3 analyze_out62.py [OUTDIR]   (default out62; median over reps)
"""
import glob
import os
import re
import statistics
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "out62"
DEPTHS = ["o14_n13_w250", "o15_n13_w250"]
CFGS = ["giysbf", "cheney"]
LABELS = ["L2_LINES_IN.ALL", "L2_RFO_MISS(write)", "L2_DEMAND_RD_MISS"]
SLOTS = {
    "default": ["l2_lines_in", "l2_rfo_miss", "l2_demand_rd_miss"],
    "stallA": ["cycles", "stalls_total", "stalls_mem_any"],
    "stallB": ["stalls_l1d_miss", "stalls_l2_miss", "stalls_l3_miss"],
}
PARTS = ["whole", "gc", "mutator"]
LINE = re.compile(r"^(\S+)\s+whole=(-?\d+)\s+gc=(-?\d+)\s+mutator=(-?\d+)")
RUNTIME = re.compile(r"^Total Runtime:\s+(\d+)us")
MINOR = re.compile(r"^Minor GC count:\s+(\d+)")


def parse(path):
    vals, info = {}, {}
    if not os.path.exists(path):
        return None, info
    with open(path, errors="replace") as f:
        for line in f:
            m = LINE.match(line)
            if m and m.group(1) in LABELS:
                vals[LABELS.index(m.group(1))] = tuple(int(x) for x in m.groups()[1:])
            m = RUNTIME.match(line)
            if m:
                info["runtime"] = int(m.group(1)) / 1e6
            m = MINOR.match(line)
            if m:
                info["minor_gc"] = int(m.group(1))
    return (vals if len(vals) == 3 else None), info


def load():
    """data[cfg][depth][metric][part]; info[cfg][depth] from the default pass."""
    data = {c: {d: {} for d in DEPTHS} for c in CFGS}
    info = {c: {} for c in CFGS}
    for p, names in SLOTS.items():
        for c in CFGS:
            for d in DEPTHS:
                runs = [parse(f) for f in sorted(glob.glob(f"{OUT}/{d}/{p}.{c}.rep*.out"))]
                if p == "default":
                    info[c][d] = {k: statistics.median(r[1][k] for r in runs if k in r[1])
                                  for k in ("runtime", "minor_gc") if any(k in r[1] for r in runs)}
                vals = [r[0] for r in runs if r[0]]
                for i, n in enumerate(names):
                    data[c][d][n] = (dict(zip(PARTS, (statistics.median(v[i][k] for v in vals) for k in range(3))))
                                     if vals else None)
    return data, info


def g(data, c, d, m, part):
    v = data[c][d].get(m)
    return None if v is None else v[part]


def pct(a, b):
    return "-" if a is None or not b else f"{100.0 * a / b:6.3f}%"


def ratio(a, b):
    return "-" if a is None or not b else f"{a / b:6.3f}"


def old_tree_mb(d):
    return ((1 << (d + 1)) - 1) * 64 / 2**20


def main():
    data, info = load()
    print(f"# {OUT}  ReadBinaryTree  (S=GiYSBF C=Cheney, median of 3 runs)")
    print("o = old tree depth, n = new tree depth built each step, w = random root-to-leaf walks on the old tree")
    print("each step. Old tree is built and read once at start. 11 iterations x 200 steps.\n")

    print("## 0. Run time")
    print("| config | old tree (MB, ~64B/node) | runtime S (s) | runtime C (s) | S/C | minor GC S | minor GC C |")
    print("|---|---|---|---|---|---|---|")
    for d in DEPTHS:
        s, c = info["giysbf"].get(d, {}), info["cheney"].get(d, {})
        rs, rc = s.get("runtime"), c.get("runtime")
        print(f"| {d} | {old_tree_mb(int(d[1:3])):.1f} | {'-' if rs is None else f'{rs:.2f}'} | "
              f"{'-' if rc is None else f'{rc:.2f}'} | {ratio(rs, rc)} | "
              f"{s.get('minor_gc', '-'):.0f} | {c.get('minor_gc', '-'):.0f} |")
    print()

    print("## 1. Top-Down stall cycles as % of the SAME config's cycles of that part")
    print("L2-bound = stalls_l1d_miss - stalls_l2_miss ; L3-bound = stalls_l2_miss - stalls_l3_miss ; DRAM-bound = stalls_l3_miss\n")
    for part in PARTS:
        print(f"### {part}")
        print("| config | cfg | cycles(1e9) | stalls_total | mem_any | L1D-miss | L2-bound | L3-bound | DRAM-bound |")
        print("|---|---|---|---|---|---|---|---|---|")
        for d in DEPTHS:
            for c in CFGS:
                cyc = g(data, c, d, "cycles", part)
                l1 = g(data, c, d, "stalls_l1d_miss", part)
                l2 = g(data, c, d, "stalls_l2_miss", part)
                l3 = g(data, c, d, "stalls_l3_miss", part)
                l2b = None if l1 is None or l2 is None else l1 - l2
                l3b = None if l2 is None or l3 is None else l2 - l3
                print(f"| {d} | {c} | {'-' if cyc is None else f'{cyc/1e9:.2f}'} | "
                      f"{pct(g(data, c, d, 'stalls_total', part), cyc)} | {pct(g(data, c, d, 'stalls_mem_any', part), cyc)} | "
                      f"{pct(l1, cyc)} | {pct(l2b, cyc)} | {pct(l3b, cyc)} | {pct(l3, cyc)} |")
        print()

    print("## 2. Cycles saved by GiYSBF per level, as % of Cheney cycles of that part  ((C - S) / C_cycles)")
    print("Positive = GiYSBF stalls less. 'total cycles' column = overall cycle difference for reference.\n")
    for part in PARTS:
        print(f"### {part}")
        print("| config | total cycles | L2-bound | L3-bound | DRAM-bound | stalls_total |")
        print("|---|---|---|---|---|---|")
        for d in DEPTHS:
            cc = g(data, "cheney", d, "cycles", part)

            def lvl(c):
                l1, l2, l3 = (g(data, c, d, m, part) for m in ("stalls_l1d_miss", "stalls_l2_miss", "stalls_l3_miss"))
                if None in (l1, l2, l3):
                    return None
                return l1 - l2, l2 - l3, l3

            ls, lc = lvl("giysbf"), lvl("cheney")
            cs = g(data, "giysbf", d, "cycles", part)
            cells = ["-" if cs is None or not cc else pct(cc - cs, cc)]
            for i in range(3):
                cells.append("-" if ls is None or lc is None else pct(lc[i] - ls[i], cc))
            st, ct = g(data, "giysbf", d, "stalls_total", part), g(data, "cheney", d, "stalls_total", part)
            cells.append("-" if st is None or ct is None else pct(ct - st, cc))
            print(f"| {d} | " + " | ".join(cells) + " |")
        print()

    print("## 3. VM default L2 counters (absolute, 1e6) and S/C ratio")
    print("l2_lines_in = L2_LINES_IN.ALL ; l2_rfo_miss = L2_RFO_MISS (writes) ; l2_demand_rd_miss = L2_DEMAND_RD_MISS (reads)\n")
    metrics = SLOTS["default"]
    for part in PARTS:
        print(f"### {part}")
        print("| config | " + " | ".join(f"{m} S | C | S/C" for m in metrics) + " |")
        print("|---|" + "---|---|---|" * len(metrics))
        for d in DEPTHS:
            cells = []
            for m in metrics:
                s, c = g(data, "giysbf", d, m, part), g(data, "cheney", d, m, part)
                cells += ["-" if s is None else f"{s/1e6:.2f}", "-" if c is None else f"{c/1e6:.2f}", ratio(s, c)]
            print(f"| {d} | " + " | ".join(cells) + " |")
        print()


if __name__ == "__main__":
    main()
