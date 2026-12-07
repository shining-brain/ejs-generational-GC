#!/usr/bin/env python3
# awfy_linein_out113.py — out113 AWFY：只留"搬进来的缓存行"。L2 = L2_LINES_IN.ALL；L3 一层用 LONGEST_LAT_CACHE.MISS（L3 没有，要从 DRAM 搬进来的行）。
import importlib.util, io, contextlib
spec = importlib.util.spec_from_file_location("a", "analyze_out113.py"); a = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(a)
M = lambda x: f"{x/1e6:.1f}"
for title, src in (("L2：搬进 L2 的缓存行（L2_LINES_IN.ALL，百万行）", a.l2), ("L3：L3 没有、从 DRAM 搬进来的缓存行（LONGEST_LAT_CACHE.MISS，百万行）", a.l3)):
    print(f"## {title}\n\n| 程序 | 整体 C / G | GC 期间 C / G | mutator 期间 C / G |\n|---|---|---|---|")
    T = [[0, 0] for _ in range(3)]
    for p in a.AW:
        c, g = src(p, a.C)["a"], src(p, a.G)["a"]
        print(f"| {p} | " + " | ".join(f"{M(c[i])} / {M(g[i])}" for i in range(3)) + " |")
        for i in range(3): T[i][0] += c[i]; T[i][1] += g[i]
    print("| **合计** | " + " | ".join(f"**{M(x)} / {M(y)}**" for x, y in T) + " |")
    print("| 倍数 C ÷ G | " + " | ".join(f"{x/y:.2f}×" for x, y in T) + " |\n")
