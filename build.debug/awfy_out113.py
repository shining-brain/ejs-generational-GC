#!/usr/bin/env python3
# awfy_out113.py — out113 里 AWFY 13 个的数据汇总（时间 + L2 + L3/DRAM），每个程序一行，Cheney / GiY。
import importlib.util, sys, io, contextlib
spec = importlib.util.spec_from_file_location("a", "analyze_out113.py"); a = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(a)
AW, C, G, M = a.AW, a.C, a.G, (lambda x: f"{x/1e6:.1f}")
print("# out113 AWFY 汇总（预算 9216 KB，young 7428.63 KB）\n")
print("## 时间（秒，PMU 关，2 次取小的）\n")
print("| 程序 | GC 次数 | 总时间 C / G | 比 | GC C / G | 比 | mutator C / G | 比 | GC 占比（C） |")
print("|---|---|---|---|---|---|---|---|---|")
S = [0] * 4
for p in AW:
    c, g = a.best(p, C)[0], a.best(p, G)[0]; cm, gm = c["total"] - c["gc"], g["total"] - g["gc"]
    gr = f"{g['gc']/c['gc']:.3f}" if c["gc"] > 0.01 else "—"
    print(f"| {p} | {int(c['n'])} | {c['total']:.2f} / {g['total']:.2f} | {g['total']/c['total']:.3f} | {c['gc']:.3f} / {g['gc']:.3f} | {gr} | {cm:.2f} / {gm:.2f} | {gm/cm:.3f} | {100*c['gc']/c['total']:.2f}% |")
    for i, x in enumerate((c["total"], g["total"], c["gc"], g["gc"])): S[i] += x
print(f"| **合计** | | {S[0]:.2f} / {S[1]:.2f} | {S[1]/S[0]:.4f} | {S[2]:.2f} / {S[3]:.2f} | {S[3]/S[2]:.3f} | {S[0]-S[2]:.2f} / {S[1]-S[3]:.2f} | {(S[1]-S[3])/(S[0]-S[2]):.4f} | {100*S[2]/S[0]:.2f}% |\n")
for title, src, labs in (("L2（百万次，PMU 开 1 次）", a.l2, ("搬进 L2 的行 L2_LINES_IN.ALL", "写缺失 L2_RQSTS.RFO_MISS", "读缺失 L2_RQSTS.DEMAND_DATA_RD_MISS")),
                         ("L3 / DRAM（百万次，PMU 开 1 次）", a.l3, ("L3 缺失 LONGEST_LAT_CACHE.MISS", "写前从 DRAM 读 OCR.ALL_RFO.L3_MISS", "读数据从 DRAM 来 OCR.ALL_DATA_RD.L3_MISS"))):
    print(f"## {title}\n")
    print("| 程序 | " + " | ".join(f"{l}：GC C / G | mutator C / G" for l in labs) + " |")
    print("|---|" + "---|---|" * 3)
    T = [[0, 0] for _ in range(6)]
    for p in AW:
        c, g = src(p, C), src(p, G); cells = []
        for j, k in enumerate("abc"):
            for i, idx in enumerate((1, 2)):
                cells.append(f"{M(c[k][idx])} / {M(g[k][idx])}"); T[2*j+i][0] += c[k][idx]; T[2*j+i][1] += g[k][idx]
        print(f"| {p} | " + " | ".join(cells) + " |")
    print("| **合计** | " + " | ".join(f"**{M(x)} / {M(y)}**" for x, y in T) + " |")
    print("| 倍数 C ÷ G | " + " | ".join(f"{x/y:.2f}×" for x, y in T) + " |\n")
