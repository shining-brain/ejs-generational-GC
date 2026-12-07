#!/usr/bin/env python3
# analyze_out110.py — young 896 档（532.63 KB，在 L2 里）对 4096 档（3732.63 KB，只能在 L3 里），预取开着。
#   时间：896 来自 out104（KeepRate/TreeKeep，3 次）和 out105（AWFY，2 次）；4096 来自 out110/time（3 次 / 2 次）。
#   缓存行：L2_LINES_IN.ALL（搬进 L2 的缓存行），896 来自 out108（KeepRate/TreeKeep）和 out110/pmu896（AWFY），4096 来自 out110/pmu。各 1 次。
#   GiY 4096：DeltaBlue 用 gSFIAMsq4096（worklist 14336 项），Havlak 用 gSFIAMsh4096（worklist 65536 项，cache 预算 +400 KB），young 都是 3732.63 KB，见 run_out110b.sh / run_out110c.sh。
import re, glob, os, statistics as st

C8, G8 = "cAVXp896", "gSFIAMs896"
C4 = "cAVXp4096"
def G4(stem):
    return {"DeltaBlue": "gSFIAMsq4096", "Havlak": "gSFIAMsh4096"}.get(stem, "gSFIAMs4096")

PAT = {"total": r"Total execution:\s+([\d.]+)", "gc": r"GC overhead\(full\):\s+([\d.]+)", "n": r"Minor GC count:\s+(\d+)"}
def med(pattern, key):
    ts = [t for t in (open(f).read() for f in sorted(glob.glob(pattern))) if "Total execution" in t and "overflow" not in t]
    return st.median(float(re.search(PAT[key], t).group(1)) for t in ts) if ts else None
def pmu(path):
    if not os.path.exists(path): return None
    t = open(path).read()
    if "overflow" in t: return None
    r = {}
    for name, key in (("L2_LINES_IN.ALL", "in"), ("L2_RFO_MISS(write)", "rfo"), ("L2_DEMAND_RD_MISS", "rd")):
        m = re.search(re.escape(name) + r"\s+whole=(\d+)\s+gc=(\d+)\s+mutator=(\d+)", t)
        if not m: return None
        r[key] = tuple(int(x) for x in m.groups())
    return r

KT = [(f"{p} k{k}", f"{p}_k{k}") for p in ("KeepRate", "TreeKeep") for k in (1, 2, 4, 8, 16, 32)]
AW = ["Storage", "Havlak", "DeltaBlue", "CD", "Sieve", "NBody", "Mandelbrot", "Bounce", "Richards", "List", "Towers", "Permute", "Queens"]

print("# out110  young 放进 L3：young 532.63 KB（896 档，L2 装得下）对 3732.63 KB（4096 档，L2 装不下、L3 装得下），预取开着\n")
print("比 = GiY ÷ Cheney，小于 1 = GiY 好。mutator 时间 = 总时间 − GC 时间。896 档的时间来自 out104/out105（以前另一轮跑的），4096 档来自 out110。\n")

def ttable(title, items, d896, reps):
    print(f"## 时间：{title}（{reps}）\n")
    print("| 程序 | GC 次数 896 → 4096 | 总时间比 896 | 总时间比 4096 | GC 时间 Cheney / GiY（4096） | GC 时间比 896 → 4096 | mutator 比 896 → 4096 | 总时间 Cheney / GiY（4096） |")
    print("|---|---|---|---|---|---|---|---|")
    sums = [0.0] * 8
    for name, stem in items:
        v = {}
        for tag, d, c, g in (("8", d896, C8, G8), ("4", "out110/time", C4, G4(stem))):
            for who, vm in (("c", c), ("g", g)):
                for key in ("total", "gc", "n"):
                    v[tag + who + key] = med(f"{d}/{stem}.{vm}.rep*.out", key)
        if None in v.values():
            print(f"| {name} | 缺数据 |||||||"); continue
        mu = lambda tag, who: v[tag + who + "total"] - v[tag + who + "gc"]
        gcr = lambda tag: v[tag + "ggc"] / v[tag + "cgc"] if v[tag + "cgc"] > 0.01 else float("nan")
        print(f"| {name} | {int(v['8cn'])} → {int(v['4cn'])} | {v['8gtotal']/v['8ctotal']:.3f} | **{v['4gtotal']/v['4ctotal']:.3f}** | "
              f"{v['4cgc']:.3f} / {v['4ggc']:.3f} s | {gcr('8'):.3f} → {gcr('4'):.3f} | {mu('8','g')/mu('8','c'):.3f} → {mu('4','g')/mu('4','c'):.3f} | "
              f"{v['4ctotal']:.2f} / {v['4gtotal']:.2f} s |")
        for i, x in enumerate((v["8ctotal"], v["8gtotal"], v["4ctotal"], v["4gtotal"], v["8cgc"], v["8ggc"], v["4cgc"], v["4ggc"])):
            sums[i] += x
    print(f"| **合计** | | {sums[1]/sums[0]:.4f} | **{sums[3]/sums[2]:.4f}** | {sums[6]:.2f} / {sums[7]:.2f} s | {sums[5]/sums[4]:.3f} → {sums[7]/sums[6]:.3f} | "
          f"{(sums[1]-sums[5])/(sums[0]-sums[4]):.3f} → {(sums[3]-sums[7])/(sums[2]-sums[6]):.3f} | {sums[2]:.1f} / {sums[3]:.1f} s |")
    print(f"\n合计里：896 档 Cheney {sums[0]:.1f} s / GiY {sums[1]:.1f} s；4096 档 Cheney {sums[2]:.1f} s / GiY {sums[3]:.1f} s。"
          f"young 变大后自身变化：Cheney {100*(sums[2]/sums[0]-1):+.1f}%，GiY {100*(sums[3]/sums[1]-1):+.1f}%。\n")

ttable("KeepRate / TreeKeep", KT, "out104", "各 3 次中位数")
ttable("AWFY 13 个", [(b, b) for b in AW], "out105", "各 2 次中位数")

def M(x): return f"{x/1e6:.1f}M"
def ratio(c, g): return f"{c/g:.1f}×" if g > 0 else "—"
def ltable(title, items, d896):
    print(f"## 缓存行：{title}（搬进 L2 的缓存行 L2_LINES_IN.ALL，各 1 次）\n")
    print("「倍数」= Cheney ÷ GiY，越大 = GiY 搬得越少。\n")
    print("| 程序 | 整体 Cheney / GiY（896） | 倍数 | 整体 Cheney / GiY（4096） | 倍数 | GC 期间（4096） | 倍数 896 → 4096 | mutator 期间（4096） | 倍数 896 → 4096 |")
    print("|---|---|---|---|---|---|---|---|---|")
    S = {k: [0, 0] for k in ("8w", "4w", "8g", "4g", "8m", "4m")}
    for name, stem in items:
        a = pmu(f"{d896}/{stem}.{C8}.out"); b = pmu(f"{d896}/{stem}.{G8}.out")
        c = pmu(f"out110/pmu/{stem}.{C4}.out"); d = pmu(f"out110/pmu/{stem}.{G4(stem)}.out")
        if None in (a, b, c, d):
            print(f"| {name} | 缺数据 ||||||||"); continue
        (aw, ag, am), (bw, bg, bm), (cw, cg, cm), (dw, dg, dm) = a["in"], b["in"], c["in"], d["in"]
        print(f"| {name} | {M(aw)} / {M(bw)} | {ratio(aw,bw)} | {M(cw)} / {M(dw)} | **{ratio(cw,dw)}** | {M(cg)} / {M(dg)} | {ratio(ag,bg)} → {ratio(cg,dg)} | "
              f"{M(cm)} / {M(dm)} | {ratio(am,bm)} → {ratio(cm,dm)} |")
        for k, (x, y) in (("8w", (aw, bw)), ("4w", (cw, dw)), ("8g", (ag, bg)), ("4g", (cg, dg)), ("8m", (am, bm)), ("4m", (cm, dm))):
            S[k][0] += x; S[k][1] += y
    print(f"| **合计** | {M(S['8w'][0])} / {M(S['8w'][1])} | {ratio(*S['8w'])} | {M(S['4w'][0])} / {M(S['4w'][1])} | **{ratio(*S['4w'])}** | "
          f"{M(S['4g'][0])} / {M(S['4g'][1])} | {ratio(*S['8g'])} → {ratio(*S['4g'])} | {M(S['4m'][0])} / {M(S['4m'][1])} | {ratio(*S['8m'])} → {ratio(*S['4m'])} |\n")

ltable("KeepRate / TreeKeep k1、k32", [(f"{p} k{k}", f"{p}_k{k}") for p in ("KeepRate", "TreeKeep") for k in (1, 32)], "out108")
ltable("AWFY 13 个", [(b, b) for b in AW], "out110/pmu896")

print("## mutator 期间的 L2 缺失（4096 档，各 1 次）\n")
print("读缺失 = L2_RQSTS.DEMAND_DATA_RD_MISS，写缺失 = L2_RQSTS.RFO_MISS，都只算 mutator 期间。\n")
print("| 程序 | 读缺失 Cheney / GiY | 写缺失 Cheney / GiY |")
print("|---|---|---|")
for name, stem in [(f"{p} k{k}", f"{p}_k{k}") for p in ("KeepRate", "TreeKeep") for k in (1, 32)] + [(b, b) for b in AW]:
    c = pmu(f"out110/pmu/{stem}.{C4}.out"); d = pmu(f"out110/pmu/{stem}.{G4(stem)}.out")
    if None in (c, d): continue
    print(f"| {name} | {M(c['rd'][2])} / {M(d['rd'][2])} | {M(c['rfo'][2])} / {M(d['rfo'][2])} |")
