#!/usr/bin/env python3
# analyze_out100.py — 用实测存活率（out67 / out100 的 SURVIVAL_PROF 计数）重新整理 KeepRate、TreeKeep、AWFY 三张表。
# 存活率（对象）= 被 minor GC 复制的对象个数 / 最后一次 GC 之前在 young 分配的对象个数；字节同理（含对象头和对齐）。
import re, glob, statistics as st
C, G = "cNIp896", "gSFIAMs896"
P = dict(total=r"Total execution:\s+([\d.]+)", gc=r"GC overhead\(full\):\s+([\d.]+)", n=r"Minor GC count:\s+(\d+)")
def med(pattern):
    ts = [t for t in (open(f).read() for f in sorted(glob.glob(pattern))) if "Total execution" in t]
    return {k: st.median(float(re.search(p, t).group(1)) for t in ts) for k, p in P.items()}
def surv(path):
    t = open(path).read()
    ya = re.search(r"Young allocs \(before last GC\):\s+(\d+) objs, (\d+) bytes", t)
    cp = re.search(r"Copied by minor GC:\s+(\d+) objs, (\d+) bytes", t)
    return int(cp.group(1)) / int(ya.group(1)) * 100, int(cp.group(2)) / int(ya.group(2)) * 100, int(cp.group(2)) / 1024**3
def fit(rows):
    sxx = sum(n*n for n, s, g in rows); syy = sum(s*s for n, s, g in rows); sxy = sum(n*s for n, s, g in rows)
    sxg = sum(n*g for n, s, g in rows); syg = sum(s*g for n, s, g in rows); d = sxx*syy - sxy*sxy
    return (sxg*syy - syg*sxy) / d, (syg*sxx - sxg*sxy) / d
HDR = ("| {0} | 存活率（对象） | 存活率（字节） | 复制的数据 | GC 时间 Cheney / GiY | GC G/C | 效率 ms/GB Cheney / GiY | 总时间 Cheney / GiY | 总时间 G/C |\n"
       "|---|---|---|---|---|---|---|---|---|")
def row(name, s, c, g):
    so, sb, gb = s
    eff = f"{c['gc']/gb*1000:.0f} / {g['gc']/gb*1000:.0f}" if gb > 0.05 else "—"
    return (f"| {name} | {so:.2f}% | {sb:.2f}% | {gb:.2f} GB | {c['gc']:.3f} / {g['gc']:.3f} s | {g['gc']/c['gc']:.3f} | {eff} | "
            f"{c['total']:.2f} / {g['total']:.2f} s | {g['total']/c['total']:.3f} |")

print("# out100  实测存活率（对象和字节）重新整理的三张表\n")
print("存活率用 out67 的计数版 Cheney（-DSURVIVAL_PROF）实测，young 532.63 KB，和正式实验一样。GC 时间、总时间来自 out96（KeepRate）、out99（TreeKeep）、out98（AWFY）。\n")
for title, prog, src, ks in (("KeepRate（小对象、4 个指针，out96，各 3 次）", "KeepRate", "out96", (1, 2, 4, 8, 16, 32)),
                             ("二叉树 TreeKeep（out99，各 3 次）", "TreeKeep", "out99", (1, 2, 4, 8, 16, 32))):
    print(f"## {title}\n"); print(HDR.format("KEEP_EVERY"))
    fr = {C: [], G: []}
    for k in ks:
        s = surv(f"out100/{prog}_k{k}.out"); c, g = med(f"{src}/{prog}_k{k}.{C}.rep*.out"), med(f"{src}/{prog}_k{k}.{G}.rep*.out")
        fr[C].append((c["n"], s[2], c["gc"])); fr[G].append((g["n"], s[2], g["gc"]))
        print(row(str(k), s, c, g))
    (ac, bc), (ag, bg) = fit(fr[C]), fit(fr[G])
    print(f"\n拟合 GC 时间 = 固定开销 × GC 次数 + 每 GB 成本 × 复制的 GB：Cheney {ac*1e6:.1f} µs/次 + {bc*1000:.0f} ms/GB；GiY {ag*1e6:.1f} µs/次 + {bg*1000:.0f} ms/GB\n")
print("## AWFY（out98，两个 VM 同一轮交替跑，各 2 次）\n"); print(HDR.format("程序"))
for b in ["Storage", "Havlak", "DeltaBlue", "CD", "Sieve", "NBody", "Mandelbrot"]:
    print(row(b, surv(f"out67/{b}.out"), med(f"out98/{b}.{C}.rep*.out"), med(f"out98/{b}.{G}.rep*.out")))
print("\n其余 6 个（GC 几乎为 0）的存活率（对象 / 字节）：" + "，".join(
    f"{b} {surv(f'out67/{b}.out')[0]:.2f}% / {surv(f'out67/{b}.out')[1]:.2f}%" for b in ["Bounce", "Richards", "List", "Towers", "Permute", "Queens"]))
