#!/usr/bin/env python3
"""summarize.py — tables for one run of run_readbinarytree.sh / run_binarytree.sh.

Usage: python3 summarize.py OUTDIR
Reads OUTDIR/{giysbf,cheney}.out, OUTDIR/stallA.{giysbf,cheney}.out, OUTDIR/stallB.{giysbf,cheney}.out.
"""
import os
import re
import sys

OUT = sys.argv[1]
CFGS = ["giysbf", "cheney"]
PARTS = ["whole", "gc", "mutator"]
LABELS = ["L2_LINES_IN.ALL", "L2_RFO_MISS(write)", "L2_DEMAND_RD_MISS"]
FILES = {
    "": ["l2_lines_in", "l2_rfo_miss", "l2_demand_rd_miss"],
    "stallA.": ["cycles", "stalls_total", "stalls_mem_any"],
    "stallB.": ["stalls_l1d_miss", "stalls_l2_miss", "stalls_l3_miss"],
}
LINE = re.compile(r"^(\S+)\s+whole=(-?\d+)\s+gc=(-?\d+)\s+mutator=(-?\d+)")
INFO = {
    "runtime": re.compile(r"^Total Runtime:\s+(\d+)us"),
    "gc_time": re.compile(r"^\s+GC overhead\(full\):\s+([\d.]+) sec"),
    "minor_gc": re.compile(r"^Minor GC count:\s+(\d+)"),
    "fwd_per_gc": re.compile(r"^\s+Forward per GC:\s+([\d.]+)"),
}


def parse(path):
    vals, info = {}, {}
    if not os.path.exists(path):
        return vals, info
    with open(path, errors="replace") as f:
        for line in f:
            m = LINE.match(line)
            if m and m.group(1) in LABELS:
                vals[LABELS.index(m.group(1))] = dict(zip(PARTS, (int(x) for x in m.groups()[1:])))
            for key, pat in INFO.items():
                m = pat.match(line)
                if m and key not in info:
                    info[key] = float(m.group(1))
    return vals, info


def load():
    data = {c: {} for c in CFGS}
    info = {}
    for prefix, names in FILES.items():
        for c in CFGS:
            vals, inf = parse(f"{OUT}/{prefix}{c}.out")
            if prefix == "":
                info[c] = inf
            for i, n in enumerate(names):
                data[c][n] = vals.get(i)
    return data, info


def g(data, c, m, part):
    v = data[c].get(m)
    return None if v is None else v[part]


def pct(a, b):
    return "-" if a is None or not b else f"{100.0 * a / b:.3f}%"


def ratio(a, b):
    return "-" if a is None or not b else f"{a / b:.3f}"


def num(v, scale, fmt):
    return "-" if v is None else format(v / scale, fmt)


def main():
    data, info = load()
    s, c = info.get("giysbf", {}), info.get("cheney", {})
    print(f"# {OUT}  (S=GiYSBF C=Cheney, 1 run each)\n")

    print("## 0. Run time and GC")
    print("| | GiYSBF | Cheney | S/C |")
    print("|---|---|---|---|")
    rs, rc = s.get("runtime"), c.get("runtime")
    print(f"| runtime (s) | {num(rs, 1e6, '.2f')} | {num(rc, 1e6, '.2f')} | {ratio(rs, rc)} |")
    gs, gcc = s.get("gc_time"), c.get("gc_time")
    print(f"| GC time (s) | {num(gs, 1, '.3f')} | {num(gcc, 1, '.3f')} | {ratio(gs, gcc)} |")
    print(f"| minor GC count | {num(s.get('minor_gc'), 1, '.0f')} | {num(c.get('minor_gc'), 1, '.0f')} | |")
    print(f"| copied objects per GC | {num(s.get('fwd_per_gc'), 1, '.0f')} | {num(c.get('fwd_per_gc'), 1, '.0f')} | |")
    print()

    print("## 1. Top-Down stall cycles as % of the SAME config's cycles of that part")
    print("L2-bound = stalls_l1d_miss - stalls_l2_miss ; L3-bound = stalls_l2_miss - stalls_l3_miss ; DRAM-bound = stalls_l3_miss\n")
    print("| part | cfg | cycles(1e9) | stalls_total | mem_any | L1D-miss | L2-bound | L3-bound | DRAM-bound |")
    print("|---|---|---|---|---|---|---|---|---|")
    for part in PARTS:
        for cfg in CFGS:
            cyc = g(data, cfg, "cycles", part)
            l1 = g(data, cfg, "stalls_l1d_miss", part)
            l2 = g(data, cfg, "stalls_l2_miss", part)
            l3 = g(data, cfg, "stalls_l3_miss", part)
            l2b = None if l1 is None or l2 is None else l1 - l2
            l3b = None if l2 is None or l3 is None else l2 - l3
            print(f"| {part} | {cfg} | {num(cyc, 1e9, '.2f')} | "
                  f"{pct(g(data, cfg, 'stalls_total', part), cyc)} | {pct(g(data, cfg, 'stalls_mem_any', part), cyc)} | "
                  f"{pct(l1, cyc)} | {pct(l2b, cyc)} | {pct(l3b, cyc)} | {pct(l3, cyc)} |")
    print()

    print("## 2. Cycles saved by GiYSBF per level, as % of Cheney cycles of that part  ((C - S) / C_cycles)")
    print("Positive = GiYSBF stalls less. 'total cycles' column = overall cycle difference for reference.\n")
    print("| part | total cycles | L2-bound | L3-bound | DRAM-bound | stalls_total |")
    print("|---|---|---|---|---|---|")
    for part in PARTS:
        cc = g(data, "cheney", "cycles", part)

        def lvl(cfg):
            l1, l2, l3 = (g(data, cfg, m, part) for m in ("stalls_l1d_miss", "stalls_l2_miss", "stalls_l3_miss"))
            return None if None in (l1, l2, l3) else (l1 - l2, l2 - l3, l3)

        ls, lc = lvl("giysbf"), lvl("cheney")
        cs = g(data, "giysbf", "cycles", part)
        cells = ["-" if cs is None else pct(cc - cs, cc)]
        for i in range(3):
            cells.append("-" if ls is None or lc is None else pct(lc[i] - ls[i], cc))
        st, ct = g(data, "giysbf", "stalls_total", part), g(data, "cheney", "stalls_total", part)
        cells.append("-" if st is None or ct is None else pct(ct - st, cc))
        print(f"| {part} | " + " | ".join(cells) + " |")
    print()

    print("## 3. VM default L2 counters (absolute, 1e6) and S/C ratio")
    print("l2_lines_in = L2_LINES_IN.ALL ; l2_rfo_miss = L2_RFO_MISS (writes) ; l2_demand_rd_miss = L2_DEMAND_RD_MISS (reads)\n")
    metrics = FILES[""]
    print("| part | " + " | ".join(f"{m} S | C | S/C" for m in metrics) + " |")
    print("|---|" + "---|---|---|" * len(metrics))
    for part in PARTS:
        cells = []
        for m in metrics:
            vs, vc = g(data, "giysbf", m, part), g(data, "cheney", m, part)
            cells += [num(vs, 1e6, ".2f"), num(vc, 1e6, ".2f"), ratio(vs, vc)]
        print(f"| {part} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
