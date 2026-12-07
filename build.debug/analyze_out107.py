#!/usr/bin/env python3
# analyze_out107.py — AWFY prefetch off (out107) vs prefetch on (out105), cAVXp896 vs gSFIAMs896.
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
print("# out107  AWFY 关掉预取：Cheney（cAVXp896）对 GiY（gSFIAMs896）\n")
print("预取开着的数字来自 out105（同样两个 VM）。各 2 次中位数。时间比 = GiY ÷ Cheney，小于 1 = GiY 快。\n")
print("| 程序 | 存活率（字节） | GC Cheney 开 → 关 | GC GiY 开 → 关 | GC 时间比 开 → 关 | 总时间 Cheney 开 → 关 | 总时间 GiY 开 → 关 | 总时间比 开 → 关 |")
print("|---|---|---|---|---|---|---|---|")
for b in ["Storage", "Havlak", "DeltaBlue", "CD", "Sieve", "NBody", "Mandelbrot", "Bounce", "Richards", "List", "Towers", "Permute", "Queens"]:
    t67 = open(f"out67/{b}.out").read()
    a = re.search(r"Young allocs \(before last GC\):\s+\d+ objs, (\d+) bytes", t67); c = re.search(r"Copied by minor GC:\s+\d+ objs, (\d+) bytes", t67)
    s = int(c.group(1)) / int(a.group(1)) * 100
    r = {(d, vm, k): med(f"{d}/{b}.{vm}.rep*.out", k) for d in ("out105", "out107") for vm in (C, G) for k in ("g", "t")}
    gc = lambda vm: f"{r['out105', vm, 'g']:.3f} → {r['out107', vm, 'g']:.3f} s"
    tt = lambda vm: f"{r['out105', vm, 't']:.2f} → {r['out107', vm, 't']:.2f} s"
    ra = lambda k: f"{r['out105', G, k]/r['out105', C, k]:.3f} → {r['out107', G, k]/r['out107', C, k]:.3f}"
    print(f"| {b} | {s:.2f}% | {gc(C)} | {gc(G)} | {ra('g')} | {tt(C)} | {tt(G)} | {ra('t')} |")
