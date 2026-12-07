#!/usr/bin/env python3
# analyze_out113.py — 预算 9216 KB（young 7428.63 KB，在 L3 8.25 MB 以内）跑全部 AWFY + KeepRate/TreeKeep k1/k4/k32。
#   时间：out113/time，PMU 关，各 2 次，取小的那次。L2 缓存行：out113/l2（默认事件），L3/DRAM：out113/l3，各 1 次。
#   对照：896 档 out104/out105（中位数），4096 档 out110/time（中位数）。
import re, glob, os, math, statistics as st
B = 9216; C, G = f"cR{B}", f"gR{B}"
KT = [f"{p}_k{k}" for p in ("KeepRate", "TreeKeep") for k in (1, 4, 32)]
AW = "Storage Havlak DeltaBlue CD Sieve NBody Mandelbrot Bounce Richards List Towers Permute Queens".split()
PAT = {"total": r"Total execution:\s+([\d.]+)", "gc": r"GC overhead\(full\):\s+([\d.]+)", "n": r"Minor GC count:\s+(\d+)",
       "young": r"Young after aux:\s+([\d.]+)", "wl": r"GiY worklist peak:\s+(\d+)", "rs": r"RSet peak entries:\s+(\d+)"}
def rd(f):
    s = open(f).read(); r = {}
    for k, p in PAT.items():
        m = re.search(p, s); r[k] = float(m.group(1)) if m else None
    for lab, k in (("L2_LINES_IN.ALL", "a"), (r"L2_RFO_MISS\(write\)", "b"), ("L2_DEMAND_RD_MISS", "c")):
        m = re.search(lab + r"\s+whole=(\d+)\s+gc=(\d+)\s+mutator=(\d+)", s)
        if m: r[k] = tuple(int(x) for x in m.groups())
    return r
def best(p, v):
    rs = [rd(f) for f in sorted(glob.glob(f"out113/time/{p}.{v}.rep*.out"))]
    return min(rs, key=lambda r: r["total"]), rs
def med(pattern, key):
    ts = [open(f).read() for f in sorted(glob.glob(pattern))]
    ts = [t for t in ts if "Total execution" in t and "overflow" not in t]
    return st.median(float(re.search(PAT[key], t).group(1)) for t in ts) if ts else None
def old(p, tag):
    if tag == "896":
        d = "out104" if p in KT else "out105"; c, g = "cAVXp896", "gSFIAMs896"
    else:
        d = "out110/time"; c = "cAVXp4096"; g = {"DeltaBlue": "gSFIAMsq4096", "Havlak": "gSFIAMsh4096"}.get(p, "gSFIAMs4096")
    ct, gt = med(f"{d}/{p}.{c}.rep*.out", "total"), med(f"{d}/{p}.{g}.rep*.out", "total")
    return f"{gt/ct:.3f}" if ct and gt else "—"
geo = lambda xs: math.exp(sum(map(math.log, xs)) / len(xs))
M = lambda x: f"{x/1e6:.1f}"
def X(c, g): return f"{c/g:.2f}×" if g > 0 else "—"

young = rd(f"out113/time/KeepRate_k1.{C}.rep1.out")["young"]
print(f"# out113  预算 {B} KB（young {young:.2f} KB，比 L3 8.25 MB 小），全部 AWFY + KeepRate/TreeKeep，预取开着\n")
print("大小规则：worklist = 预算/16，remembered set = 预算/16，两边 young 一样大。比 = GiY ÷ Cheney，小于 1 = GiY 好。")
print("时间：PMU 关，各 2 次取小的那次。缓存数据：PMU 开，各 1 次（L2 一轮、L3/DRAM 一轮），都只算用户态。mutator = 总时间 − GC 时间。")
print("开始和结束时预取 MSR 0x1A4 都是 0x0（全开）。没有 worklist 溢出，没有 remembered set 满。\n")

for title, items in (("KeepRate / TreeKeep", KT), ("AWFY 13 个", AW)):
    print(f"## 时间：{title}\n")
    print("| 程序 | GC 次数 | 总时间 Cheney / GiY | **总时间比** | GC 时间 Cheney / GiY | GC 比 | mutator Cheney / GiY | mutator 比 | 两次差（C / G） | 总时间比 896 档 | 4096 档 |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    S = [0.0] * 4; rt = []
    for p in items:
        (c, cs), (g, gs) = best(p, C), best(p, G)
        cm, gm = c["total"] - c["gc"], g["total"] - g["gc"]
        sp = lambda rs: 100 * (max(r["total"] for r in rs) / min(r["total"] for r in rs) - 1)
        gcr = f"{g['gc']/c['gc']:.3f}" if c["gc"] > 0.01 else "—"
        print(f"| {p} | {int(c['n'])} | {c['total']:.2f} / {g['total']:.2f} | **{g['total']/c['total']:.3f}** | {c['gc']:.3f} / {g['gc']:.3f} | {gcr} | "
              f"{cm:.2f} / {gm:.2f} | {gm/cm:.3f} | {sp(cs):.1f}% / {sp(gs):.1f}% | {old(p,'896')} | {old(p,'4096')} |")
        S[0] += c["total"]; S[1] += g["total"]; S[2] += c["gc"]; S[3] += g["gc"]; rt.append(g["total"] / c["total"])
    print(f"| **合计** | | {S[0]:.2f} / {S[1]:.2f} | **{S[1]/S[0]:.4f}** | {S[2]:.2f} / {S[3]:.2f} | {S[3]/S[2]:.3f} | "
          f"{S[0]-S[2]:.2f} / {S[1]-S[3]:.2f} | {(S[1]-S[3])/(S[0]-S[2]):.4f} | | | |")
    print(f"| **几何平均** | | | **{geo(rt):.4f}** | | | | | | | |\n")

ALL = KT + AW
def l2(p, v): return rd(f"out113/l2/{p}.{v}.out")
def l3(p, v): return rd(f"out113/l3/{p}.{v}.out")
print("## L2：搬进 L2 的缓存行（L2_LINES_IN.ALL，百万行，各 1 次）\n")
print("倍数 = Cheney ÷ GiY，大于 1 = GiY 搬得少。\n")
print("| 程序 | 整体 Cheney / GiY | 倍数 | GC 期间 Cheney / GiY | 倍数 | mutator 期间 Cheney / GiY | 倍数 |")
print("|---|---|---|---|---|---|---|")
for grp, items in (("KeepRate/TreeKeep 合计", KT), ("AWFY 合计", AW)):
    S = [[0, 0] for _ in range(3)]
    for p in items:
        c, g = l2(p, C)["a"], l2(p, G)["a"]
        print(f"| {p} | {M(c[0])} / {M(g[0])} | {X(c[0],g[0])} | {M(c[1])} / {M(g[1])} | {X(c[1],g[1])} | {M(c[2])} / {M(g[2])} | {X(c[2],g[2])} |")
        for i in range(3): S[i][0] += c[i]; S[i][1] += g[i]
    print(f"| **{grp}** | {M(S[0][0])} / {M(S[0][1])} | **{X(*S[0])}** | {M(S[1][0])} / {M(S[1][1])} | **{X(*S[1])}** | {M(S[2][0])} / {M(S[2][1])} | **{X(*S[2])}** |")
print()
print("## L2 缺失（百万次，各 1 次）\n")
print("写缺失 = L2_RQSTS.RFO_MISS（写之前 L2 里没有这一行），读缺失 = L2_RQSTS.DEMAND_DATA_RD_MISS（程序自己读、L2 没有，不含预取）。\n")
print("| 程序 | 写缺失 GC Cheney / GiY | 写缺失 mutator Cheney / GiY | 读缺失 GC Cheney / GiY | 读缺失 mutator Cheney / GiY |")
print("|---|---|---|---|---|")
for p in ALL:
    c, g = l2(p, C), l2(p, G)
    print(f"| {p} | {M(c['b'][1])} / {M(g['b'][1])} | {M(c['b'][2])} / {M(g['b'][2])} | {M(c['c'][1])} / {M(g['c'][1])} | {M(c['c'][2])} / {M(g['c'][2])} |")
print()
print("## L3 / DRAM（百万次，各 1 次）\n")
print("L3 缺失 = LONGEST_LAT_CACHE.MISS；写前 DRAM 读 = OCR.ALL_RFO.L3_MISS（为了写，从 DRAM 把这一行读上来）；读 DRAM = OCR.ALL_DATA_RD.L3_MISS（读数据从 DRAM 来，包括预取）。\n")
print("| 程序 | L3 缺失 GC C / G | L3 缺失 mutator C / G | 写前 DRAM 读 GC C / G | 写前 DRAM 读 mutator C / G | 读 DRAM GC C / G | 读 DRAM mutator C / G |")
print("|---|---|---|---|---|---|---|")
T = {k: [0, 0] for k in range(6)}
for p in ALL:
    c, g = l3(p, C), l3(p, G); cells = []
    for i, (k, idx) in enumerate((("a", 1), ("a", 2), ("b", 1), ("b", 2), ("c", 1), ("c", 2))):
        cells.append(f"{M(c[k][idx])} / {M(g[k][idx])}"); T[i][0] += c[k][idx]; T[i][1] += g[k][idx]
    print(f"| {p} | " + " | ".join(cells) + " |")
print("| **合计** | " + " | ".join(f"**{M(T[i][0])} / {M(T[i][1])}**" for i in range(6)) + " |\n")
print("## GiY worklist 和 remembered set 实际最大项数（计时第 1 次）\n")
print("| 程序 | worklist 峰值 / 容量 | RSet 峰值 Cheney / GiY |")
print("|---|---|---|")
for p in ALL:
    c, g = rd(f"out113/time/{p}.{C}.rep1.out"), rd(f"out113/time/{p}.{G}.rep1.out")
    f = lambda x: "—" if x is None else str(int(x))
    print(f"| {p} | {f(g['wl'])} / 73728 | {f(c['rs'])} / {f(g['rs'])} |")
