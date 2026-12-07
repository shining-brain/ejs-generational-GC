#!/usr/bin/env python3
# analyze_out100_simple.py — 简化表：只列 存活率（对象）、存活率（字节）、总时间（Cheney / GiY）。
import re, glob, statistics as st
C, G = "cNIp896", "gSFIAMs896"
def total(pattern):
    ts = [t for t in (open(f).read() for f in sorted(glob.glob(pattern))) if "Total execution" in t]
    if not ts: return None
    return st.median(float(re.search(r"Total execution:\s+([\d.]+)", t).group(1)) for t in ts)
def surv(path):
    t = open(path).read()
    ya = re.search(r"Young allocs \(before last GC\):\s+(\d+) objs, (\d+) bytes", t)
    cp = re.search(r"Copied by minor GC:\s+(\d+) objs, (\d+) bytes", t)
    return int(cp.group(1)) / int(ya.group(1)) * 100, int(cp.group(2)) / int(ya.group(2)) * 100
def table(title, items):
    print(f"## {title}\n\n| 程序 | 存活率（对象） | 存活率（字节） | 总时间 Cheney | 总时间 GiY | 时间比 GiY/Cheney |\n|---|---|---|---|---|---|")
    for item in items:
        name, sp, cp, gp = item[:4]
        c, g = total(cp), total(gp)
        if c is None or g is None:   # 同一轮还没跑完，就用备用（跨轮）数据，并标出来
            if len(item) < 6: continue
            c, g, name = total(item[4]), total(item[5]), name + "（跨轮*）"
        so, sb = surv(sp)
        print(f"| {name} | {so:.2f}% | {sb:.2f}% | {c:.2f} s | {g:.2f} s | {g/c:.3f} |")
    print()
print("# out100 简化表：存活率（对象、字节）和总时间\n")
print("存活率用计数版 Cheney 实测（KeepRate/TreeKeep 在 out100，AWFY 在 out67）。总时间是中位数：KeepRate 来自 out96、TreeKeep 来自 out99（各 3 次），AWFY 来自 out98（两个 VM 同一轮交替跑，各 2 次）。\n")
table("KeepRate（小对象、4 个指针）", [(f"KeepRate k{k}", f"out100/KeepRate_k{k}.out", f"out96/KeepRate_k{k}.{C}.rep*.out", f"out96/KeepRate_k{k}.{G}.rep*.out") for k in (1, 2, 4, 8, 16, 32)])
table("二叉树 TreeKeep", [(f"TreeKeep k{k}", f"out100/TreeKeep_k{k}.out", f"out99/TreeKeep_k{k}.{C}.rep*.out", f"out99/TreeKeep_k{k}.{G}.rep*.out") for k in (1, 2, 4, 8, 16, 32)])
table("AWFY", [(b, f"out67/{b}.out", f"out98/{b}.{C}.rep*.out", f"out98/{b}.{G}.rep*.out") for b in ["Storage", "Havlak", "DeltaBlue", "CD", "Sieve", "NBody", "Mandelbrot"]]
      + [(b, f"out67/{b}.out", f"out101/{b}.{C}.rep*.out", f"out101/{b}.{G}.rep*.out", f"out93/{b}.{C}.rep*.out", f"out96/{b}.{G}.rep*.out")
         for b in ["Bounce", "Richards", "List", "Towers", "Permute", "Queens"]])
print("k 后面的数字是 KEEP_EVERY（每几个留一个）。时间比 = GiY 总时间 ÷ Cheney 总时间，小于 1 = GiY 快。")
print("AWFY 前 7 个来自 out98，后 6 个来自 out101（两个 VM 同一轮交替跑，各 2 次）。")
