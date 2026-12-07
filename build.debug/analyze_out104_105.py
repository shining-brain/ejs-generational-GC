#!/usr/bin/env python3
# analyze_out104_105.py — Cheney -mavx2 版（cAVXp896）对守原则的 GiY（gSFIAMs896）：KeepRate、TreeKeep（out104），AWFY（out105）。
import re, glob, statistics as st
C, G = "cAVXp896", "gSFIAMs896"
def med(pattern, key):
    pat = {"total": r"Total execution:\s+([\d.]+)", "gc": r"GC overhead\(full\):\s+([\d.]+)"}[key]
    ts = [t for t in (open(f).read() for f in sorted(glob.glob(pattern))) if "Total execution" in t]
    return st.median(float(re.search(pat, t).group(1)) for t in ts) if ts else None
def surv(path):
    t = open(path).read()
    ya = re.search(r"Young allocs \(before last GC\):\s+(\d+) objs, (\d+) bytes", t)
    cp = re.search(r"Copied by minor GC:\s+(\d+) objs, (\d+) bytes", t)
    return int(cp.group(1)) / int(ya.group(1)) * 100, int(cp.group(2)) / int(ya.group(2)) * 100
def table(title, items):
    print(f"## {title}\n\n| 程序 | 存活率（对象） | 存活率（字节） | 总时间 Cheney | 总时间 GiY | 时间比 GiY/Cheney | GC 时间 Cheney / GiY | GC 时间比 |")
    print("|---|---|---|---|---|---|---|---|")
    for name, sp, d, stem in items:
        ct, gt = med(f"{d}/{stem}.{C}.rep*.out", "total"), med(f"{d}/{stem}.{G}.rep*.out", "total")
        if ct is None or gt is None: continue
        cg, gg = med(f"{d}/{stem}.{C}.rep*.out", "gc"), med(f"{d}/{stem}.{G}.rep*.out", "gc")
        so, sb = surv(sp)
        print(f"| {name} | {so:.2f}% | {sb:.2f}% | {ct:.2f} s | {gt:.2f} s | {gt/ct:.3f} | {cg:.3f} / {gg:.3f} s | {gg/cg:.3f} |")
    print()
print("# out104 / out105  Cheney 也加 -mavx2（cAVXp896）对守原则的 GiY（gSFIAMs896），两个 VM 同一轮交替跑\n")
print("时间比 = GiY ÷ Cheney，小于 1 = GiY 快。KeepRate/TreeKeep 各 3 次中位数（out104），AWFY 各 2 次中位数（out105）。存活率来自 out100 / out67 的实测。\n")
table("KeepRate（小对象、4 个指针）", [(f"KeepRate k{k}", f"out100/KeepRate_k{k}.out", "out104", f"KeepRate_k{k}") for k in (1, 2, 4, 8, 16, 32)])
table("二叉树 TreeKeep", [(f"TreeKeep k{k}", f"out100/TreeKeep_k{k}.out", "out104", f"TreeKeep_k{k}") for k in (1, 2, 4, 8, 16, 32)])
table("AWFY", [(b, f"out67/{b}.out", "out105", b) for b in ["Storage", "Havlak", "DeltaBlue", "CD", "Sieve", "NBody", "Mandelbrot", "Bounce", "Richards", "List", "Towers", "Permute", "Queens"]])
