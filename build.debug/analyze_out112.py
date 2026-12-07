#!/usr/bin/env python3
# analyze_out112.py — "极限装进 L3"扫描：预算 4096～10240 KB（大小规则 16 / 16），时间 + L3 缺失 / DRAM（分 GC / mutator）。
import re, math
BS = (4096, 5120, 6144, 7168, 8192, 9216, 10240)
P = "KeepRate_k1 KeepRate_k4 KeepRate_k32 TreeKeep_k1 TreeKeep_k4 TreeKeep_k32 Storage DeltaBlue CD".split()
def rd(f):
    s = open(f).read()
    g = lambda pat: float(re.search(pat, s).group(1))
    r = dict(total=g(r"Total execution:\s+([\d.]+)"), gc=g(r"GC overhead\(full\):\s+([\d.]+)"),
             young=g(r"Young after aux:\s+([\d.]+)"), n=g(r"Minor GC count:\s+(\d+)"))
    for lab, k in (("L2_LINES_IN.ALL", "l3"), (r"L2_RFO_MISS\(write\)", "rfo"), ("L2_DEMAND_RD_MISS", "drd")):
        m = re.search(lab + r"\s+whole=(\d+)\s+gc=(\d+)\s+mutator=(\d+)", s)
        if m: r[k] = tuple(int(x) for x in m.groups())
    return r
def best(p, v):  # 两轮里总时间小的那次（波动主要是变慢）
    a, b = rd(f"out112/pmu/{p}.{v}.out"), rd(f"out112/time/{p}.{v}.out")
    return a if a["total"] <= b["total"] else b
young = {B: rd(f"out112/time/KeepRate_k1.cR{B}.out")["young"] for B in BS}
print("# out112  极限装进 L3：cache 预算 4～10 MB（大小规则 worklist = 预算/16，remembered set = 预算/16），预取开着\n")
print("L2 1 MB / 核，L3 8.25 MB（不包含 L2 的内容）。两边 young 一样大。每格跑 2 次（1 次 PMU 开、1 次 PMU 关），时间取两次里小的那次。")
print("比 = GiY ÷ Cheney，小于 1 = GiY 好。mutator = 总时间 − GC 时间。\n")
print("| 预算 | " + " | ".join(f"{B} KB" for B in BS) + " |")
print("|---|" + "---|" * len(BS))
print("| young | " + " | ".join(f"{young[B]:.0f} KB" for B in BS) + " |\n")
print("## 总时间比\n")
print("| 程序 | " + " | ".join(str(B) for B in BS) + " |")
print("|---|" + "---|" * len(BS))
geo = {B: [] for B in BS}; sums = {B: [0, 0] for B in BS}
for p in P:
    row = []
    for B in BS:
        c, g = best(p, f"cR{B}"), best(p, f"gR{B}")
        row.append(f"{g['total']/c['total']:.3f}"); geo[B].append(g["total"] / c["total"])
        sums[B][0] += c["total"]; sums[B][1] += g["total"]
    print(f"| {p} | " + " | ".join(row) + " |")
print("| **几何平均** | " + " | ".join(f"**{math.exp(sum(map(math.log, geo[B]))/len(geo[B])):.4f}**" for B in BS) + " |")
print("| 合计时间比 | " + " | ".join(f"{sums[B][1]/sums[B][0]:.4f}" for B in BS) + " |\n")
for title, key in (("GC 时间比", "gc"), ("mutator 时间比", "mut")):
    print(f"## {title}\n")
    print("| 程序 | " + " | ".join(str(B) for B in BS) + " |")
    print("|---|" + "---|" * len(BS))
    for p in P:
        row = []
        for B in BS:
            c, g = best(p, f"cR{B}"), best(p, f"gR{B}")
            cv = c["gc"] if key == "gc" else c["total"] - c["gc"]; gv = g["gc"] if key == "gc" else g["total"] - g["gc"]
            row.append(f"{gv/cv:.3f}" if cv > 0.01 else "—")
        print(f"| {p} | " + " | ".join(row) + " |")
    print()
print("## Cheney 自己随预算的变化（秒，GC / mutator）\n")
print("| 程序 | " + " | ".join(str(B) for B in BS) + " |")
print("|---|" + "---|" * len(BS))
for v, name in (("cR", "Cheney"), ("gR", "GiY")):
    for p in ("Storage", "CD", "DeltaBlue", "KeepRate_k1", "TreeKeep_k1"):
        row = []
        for B in BS:
            r = best(p, f"{v}{B}"); row.append(f"{r['gc']:.2f} / {r['total']-r['gc']:.2f}")
        print(f"| {p}（{name}） | " + " | ".join(row) + " |")
print()
M = lambda x: f"{x/1e6:.1f}"
for title, k in (("L3 缺失（LONGEST_LAT_CACHE.MISS，百万次）", "l3"), ("写之前从 DRAM 读（OCR.ALL_RFO.L3_MISS，百万次）", "rfo"),
                 ("读数据从 DRAM 来（OCR.ALL_DATA_RD.L3_MISS，包括预取，百万次）", "drd")):
    for part, idx in (("GC 期间", 1), ("mutator 期间", 2)):
        print(f"## {title}：{part}，Cheney / GiY（PMU 开那一次）\n")
        print("| 程序 | " + " | ".join(str(B) for B in BS) + " |")
        print("|---|" + "---|" * len(BS))
        for p in P:
            row = []
            for B in BS:
                c, g = rd(f"out112/pmu/{p}.cR{B}.out"), rd(f"out112/pmu/{p}.gR{B}.out")
                row.append(f"{M(c[k][idx])} / {M(g[k][idx])}")
            print(f"| {p} | " + " | ".join(row) + " |")
        print()
