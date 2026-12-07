#!/usr/bin/env python3
# analyze_out106.py — prefetch off (out106) vs prefetch on (out104), cAVXp896 vs gSFIAMs896.
import re, glob, statistics
C, G = "cAVXp896", "gSFIAMs896"
def v(t, p):
    m = re.search(p, t); return float(m.group(1)) if m else None
def med(pat, key):
    xs = []
    for f in glob.glob(pat):
        t = open(f).read()
        x = v(t, r"Total execution:\s+([\d.]+)") if key == "t" else v(t, r"GC overhead\(full\):\s+([\d.]+)")
        if x is not None: xs.append(x)
    return statistics.median(xs)
surv = {}
for p in ("KeepRate", "TreeKeep"):
    for k in (1, 2, 4, 8, 16, 32):
        t = open(f"out100/{p}_k{k}.out").read()
        a = re.search(r"Young allocs \(before last GC\):\s+(\d+) objs", t); c = re.search(r"Copied by minor GC:\s+(\d+) objs", t)
        surv[p, k] = int(c.group(1)) / int(a.group(1)) * 100

print("# out106  关掉预取（core 2 和 CPU 8 的 MSR 0x1A4 = 0xf）：Cheney（cAVXp896）对 GiY（gSFIAMs896）\n")
print("预取开着的数字来自 out104（同样两个 VM）。每格 3 次中位数。时间比 = GiY ÷ Cheney，小于 1 = GiY 快。\n")
print("## 先确认预取真的关掉了（k1，整个程序，perf stat :u）\n")
print("| 程序 | VM | 硬件预取请求 l2_rqsts.all_pf 开 → 关 | 预取 RFO 去 DRAM 开 → 关 | demand L2 miss 开 → 关 | stalls_l2_miss 开 → 关 | resource_stalls.sb 开 → 关 |")
print("|---|---|---|---|---|---|---|")
def perf(f):
    d = {}
    for line in open(f):
        s = line.split(",")
        if len(s) > 3 and s[0].isdigit(): d[s[2].split(":")[0]] = int(s[0])
    return d
M = lambda x: f"{x/1e6:.1f}M"
for p in ("KeepRate", "TreeKeep"):
    for vm, name in ((C, "Cheney"), (G, "GiY")):
        on, off = perf(f"out106/{p}_k1.{vm}.pfon.perf"), perf(f"out106/{p}_k1.{vm}.pfoff.perf")
        cols = ["l2_rqsts.all_pf", "ocr.all_pf_rfo.l3_miss.any_snoop", "l2_rqsts.all_demand_miss", "cycle_activity.stalls_l2_miss", "resource_stalls.sb"]
        print(f"| {p} | {name} | " + " | ".join(f"{M(on[c])} → {M(off[c])}" for c in cols) + " |")

for p in ("KeepRate", "TreeKeep"):
    print(f"\n## {p}\n")
    print("| 存活率（对象） | GC Cheney 开 → 关 | GC GiY 开 → 关 | GC 时间比 开 → 关 | 总时间 Cheney 开 → 关 | 总时间 GiY 开 → 关 | 总时间比 开 → 关 |")
    print("|---|---|---|---|---|---|---|")
    for k in (1, 2, 4, 8, 16, 32):
        r = {}
        for d, tag in (("out104", "on"), ("out106", "off")):
            for vm in (C, G):
                for key in ("g", "t"):
                    r[tag, vm, key] = med(f"{d}/{p}_k{k}.{vm}.rep*.out", key)
        f = lambda vm, key: f"{r['on', vm, key]:.3f} → {r['off', vm, key]:.3f} s" if key == "g" else f"{r['on', vm, key]:.2f} → {r['off', vm, key]:.2f} s"
        ratio = lambda key: f"{r['on', G, key]/r['on', C, key]:.3f} → {r['off', G, key]/r['off', C, key]:.3f}"
        print(f"| {surv[p, k]:.2f}% | {f(C,'g')} | {f(G,'g')} | {ratio('g')} | {f(C,'t')} | {f(G,'t')} | {ratio('t')} |")
