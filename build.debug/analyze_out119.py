#!/usr/bin/env python3
# analyze_out119.py — out119（128 B 大规模）：10 次时间的平均 / 最小 / 最大，停顿和 DRAM 计数。
import re, glob, statistics as st

def num(text, pat):
    return float(re.search(pat, text).group(1))

def gc_part(text, label):
    # 计数行格式：<label> whole=... gc=... mutator=...，取 gc 那一项
    return int(re.search(label + r"\s+whole=\d+\s+gc=(\d+)", text).group(1))

print("# out119  128 B 对象大规模测试（TreeBU_128，young 7428.63 KB，各 10 次）\n")
print("| | Cheney | GiY | GiY ÷ Cheney |")
print("|---|---|---|---|")
res = {}
for v in ("cR9216", "gR9216"):
    runs = [open(f).read() for f in sorted(glob.glob(f"out119/time/{v}.rep*.out"))]
    res[v] = {"total": [num(t, r"Total execution:\s+([\d.]+)") for t in runs],
              "gc": [num(t, r"GC overhead\(full\):\s+([\d.]+)") for t in runs]}
    res[v]["mut"] = [a - b for a, b in zip(res[v]["total"], res[v]["gc"])]
c, g = res["cR9216"], res["gR9216"]
for key, name in (("total", "总时间"), ("gc", "GC"), ("mut", "mutator")):
    mc, mg = st.mean(c[key]), st.mean(g[key])
    print(f"| {name} 平均（秒） | {mc:.3f} | {mg:.3f} | **{mg/mc:.3f}** |")
    print(f"| {name} 最小 ~ 最大 | {min(c[key]):.3f} ~ {max(c[key]):.3f} | {min(g[key]):.3f} ~ {max(g[key]):.3f} | |")
    print(f"| {name} 标准差 | {st.stdev(c[key]):.3f} | {st.stdev(g[key]):.3f} | |")
wins = sum(1 for a, b in zip(c["total"], g["total"]) if b < a)
print(f"\n10 轮里 GiY 总时间更快的轮数：{wins} / 10（同一轮里 Cheney 和 GiY 紧挨着跑）。")
print(f"Cheney 最慢的一次 {max(c['total']):.3f} s，GiY 最慢的一次 {max(g['total']):.3f} s；Cheney 最快的一次 {min(c['total']):.3f} s。\n")

print("GC 期间的计数（百万，各 1 次）：\n")
print("| | Cheney | GiY |")
print("|---|---|---|")
s = {v: open(f"out119/pmu/{v}.stall.out").read() for v in res}
l3 = {v: open(f"out119/pmu/{v}.l3.out").read() for v in res}
cyc = {v: gc_part(s[v], "L2_LINES_IN.ALL") for v in res}           # 事件 1 = 总周期
for label, name in ((r"L2_RFO_MISS\(write\)", "因 L2 缺失停住的周期"), ("L2_DEMAND_RD_MISS", "因 L3 缺失停住的周期（等 DRAM）")):
    a, b = gc_part(s["cR9216"], label), gc_part(s["gR9216"], label)
    print(f"| {name} | {a/1e6:.0f}（{100*a/cyc['cR9216']:.0f}%） | {b/1e6:.0f}（{100*b/cyc['gR9216']:.0f}%） |")
print(f"| GC 总周期 | {cyc['cR9216']/1e6:.0f} | {cyc['gR9216']/1e6:.0f} |")
for label, name in (("L2_LINES_IN.ALL", "L3 缺失"), (r"L2_RFO_MISS\(write\)", "写前从 DRAM 读"), ("L2_DEMAND_RD_MISS", "读数据从 DRAM 来")):
    a, b = gc_part(l3["cR9216"], label), gc_part(l3["gR9216"], label)
    print(f"| {name} | {a/1e6:.1f} | {b/1e6:.1f} |")
