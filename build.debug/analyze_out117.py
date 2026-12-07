#!/usr/bin/env python3
# analyze_out117.py — 中等寿命对象，young 放进 L2（896）/ L3（9216）对照。
import re, glob, math
CF = {"L2": ("cR896", "gR896"), "L3": ("cR9216", "gR9216")}
def rd(f):
    s = open(f).read(); r = {}
    for k, p in (("total", r"Total execution:\s+([\d.]+)"), ("gc", r"GC overhead\(full\):\s+([\d.]+)"), ("n", r"Minor GC count:\s+(\d+)"),
                 ("young", r"Young after aux:\s+([\d.]+)"), ("fwd", r"Forward operations:\s+(\d+)")):
        m = re.search(p, s); r[k] = float(m.group(1)) if m else None
    for lab, k in (("L2_LINES_IN.ALL", "a"), (r"L2_RFO_MISS\(write\)", "b"), ("L2_DEMAND_RD_MISS", "c")):
        m = re.search(lab + r"\s+whole=(\d+)\s+gc=(\d+)\s+mutator=(\d+)", s)
        if m: r[k] = tuple(int(x) for x in m.groups())
    return r
def best(p, v): return min((rd(f) for f in glob.glob(f"out117/time/{p}.{v}.rep*.out")), key=lambda r: r["total"])
def ev(g, p, v): return rd(f"out117/{g}/{p}.{v}.out")
progs = sorted({re.sub(r"\.\w+R\d+\.rep\d\.out$", "", f.split("/")[-1]) for f in glob.glob("out117/time/*.out")},
               key=lambda x: [int(t) if t.isdigit() else t for t in re.split(r"MidMix|_s|_L", x)])
M = lambda x: f"{x/1e6:.1f}"
pct = lambda a, b: f"{100*a/b:.0f}%" if b else "—"
print("# out117  长寿 + 中寿混合（MidMixN：每 N 棵永久留 1 棵），young 放进 L2 / L3 对照\n")
print("L2 档：预算 896 KB，young 524.63 KB（L2 1 MB 装得下）。L3 档：预算 9216 KB，young 7428.63 KB（L2 + L3 ≈ 9.25 MB 装得下）。两边 young 一样。")
print("比 = GiY ÷ Cheney，小于 1 = GiY 好。时间 PMU 关 2 次取小的；其他计数各 1 次，都只算用户态。预取开着。\n")
print("## 一、总结：每个程序的总时间比和 GC 时间比\n")
print("| 程序 | L2 档 总时间比 | L2 档 GC 比 | L3 档 总时间比 | L3 档 GC 比 | GC 占比 Cheney（L2 / L3） | 最快的 Cheney / 最快的 GiY（秒） | 比 |")
print("|---|---|---|---|---|---|---|---|")
for p in progs:
    row = [p]; share = []; bc = bg = 1e9
    for cfg, (c, g) in CF.items():
        a, b = best(p, c), best(p, g)
        row += [f"**{b['total']/a['total']:.3f}**", f"{b['gc']/a['gc']:.3f}"]; share.append(pct(a["gc"], a["total"]))
        bc = min(bc, a["total"]); bg = min(bg, b["total"])
    print("| " + " | ".join(row) + f" | {share[0]} / {share[1]} | {bc:.2f} / {bg:.2f} | **{bg/bc:.3f}** |")
print("\n「最快的」= 两档里各自最快的那次，用来回答：GiY 能不能赢过 Cheney 最好的设置。\n")
for p in progs:
    print(f"## {p}\n")
    print("| 档 | GC 次数 | 复制次数（百万） | 总时间 C / G | 比 | GC C / G | 比 | mutator 比 |")
    print("|---|---|---|---|---|---|---|---|")
    for cfg, (c, g) in CF.items():
        a, b = best(p, c), best(p, g)
        print(f"| {cfg} | {int(a['n'])} | {a['fwd']/1e6:.1f} | {a['total']:.2f} / {b['total']:.2f} | **{b['total']/a['total']:.3f}** | {a['gc']:.3f} / {b['gc']:.3f} | **{b['gc']/a['gc']:.3f}** | "
              f"{(b['total']-b['gc'])/(a['total']-a['gc']):.3f} |")
    print()
    print("GC 期间（百万次，C / G）：停顿周期 = CPU 因 L2 / L3 缺失停住的周期，括号里是占 GC 周期的比例。\n")
    print("| 档 | GC 周期 | 因 L2 缺失停住 | 因 L3 缺失停住 | 搬进 L2 的行 | L2 读缺失 | L3 缺失 | 写前从 DRAM 读 | 读数据从 DRAM 来 | L2 踢出放进 L3 | L2 踢出不放进 L3 |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for cfg, (c, g) in CF.items():
        s1, s2 = ev("stall", p, c), ev("stall", p, g); l1, l2 = ev("l2", p, c), ev("l2", p, g)
        t1, t2 = ev("l3", p, c), ev("l3", p, g); f1, f2 = ev("fill", p, c), ev("fill", p, g)
        cy = lambda s: s["a"][1]
        print(f"| {cfg} | {M(cy(s1))} / {M(cy(s2))} | {M(s1['b'][1])}（{pct(s1['b'][1], cy(s1))}）/ {M(s2['b'][1])}（{pct(s2['b'][1], cy(s2))}） | "
              f"{M(s1['c'][1])}（{pct(s1['c'][1], cy(s1))}）/ {M(s2['c'][1])}（{pct(s2['c'][1], cy(s2))}） | {M(l1['a'][1])} / {M(l2['a'][1])} | "
              f"{M(l1['c'][1])} / {M(l2['c'][1])} | {M(t1['a'][1])} / {M(t2['a'][1])} | {M(t1['b'][1])} / {M(t2['b'][1])} | {M(t1['c'][1])} / {M(t2['c'][1])} | "
              f"{M(f1['b'][1])} / {M(f2['b'][1])} | {M(f1['c'][1])} / {M(f2['c'][1])} |")
    print()
    print("mutator 期间（百万次，C / G）：\n")
    print("| 档 | mutator 周期 | 因 L3 缺失停住 | 搬进 L2 的行 | L3 缺失 | 写前从 DRAM 读 | 读数据从 DRAM 来 | L2 踢出放进 L3 |")
    print("|---|---|---|---|---|---|---|---|")
    for cfg, (c, g) in CF.items():
        s1, s2 = ev("stall", p, c), ev("stall", p, g); l1, l2 = ev("l2", p, c), ev("l2", p, g)
        t1, t2 = ev("l3", p, c), ev("l3", p, g); f1, f2 = ev("fill", p, c), ev("fill", p, g)
        print(f"| {cfg} | {M(s1['a'][2])} / {M(s2['a'][2])} | {M(s1['c'][2])} / {M(s2['c'][2])} | {M(l1['a'][2])} / {M(l2['a'][2])} | "
              f"{M(t1['a'][2])} / {M(t2['a'][2])} | {M(t1['b'][2])} / {M(t2['b'][2])} | {M(t1['c'][2])} / {M(t2['c'][2])} | {M(f1['b'][2])} / {M(f2['b'][2])} |")
    print()
