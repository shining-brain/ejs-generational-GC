#!/usr/bin/env python3
# analyze_out98_99.py — out98（AWFY，两边同一轮）和 out99（二叉树 TreeKeep 不同存活率）的汇总。
import re, glob, statistics as st
C, G = "cNIp896", "gSFIAMs896"
P = dict(total=r"Total execution:\s+([\d.]+)", gc=r"GC overhead\(full\):\s+([\d.]+)",
         n=r"Minor GC count:\s+(\d+)", alloc=r"Total alloc bytes:\s+([\d.]+) MB")
def med(pattern):
    ts = [t for t in (open(f).read() for f in sorted(glob.glob(pattern))) if "Total execution" in t]
    if not ts: return None
    return {k: st.median(float(re.search(p, t).group(1)) for t in ts) for k, p in P.items()} | {"reps": len(ts)}

print("# out98 AWFY：Cheney（cNIp896）对守原则的 GiY（gSFIAMs896），同一轮交替跑，各 2 次中位数\n")
print("存活率和活下来的数据来自 out67（Cheney 实测 \"Copied by minor GC\"）。G/C 小于 1 = GiY 好。mutator = 总时间 − GC 时间。\n")
print("| 程序 | 存活率（字节） | 活下来的数据 | GC 次数 | GC 时间 Cheney / GiY | GC G/C | 效率 ms/GB Cheney / GiY | mutator Cheney / GiY | 总时间 Cheney / GiY | 总时间 G/C | GC 占比（Cheney） |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for b in ["Storage", "Havlak", "DeltaBlue", "CD", "Sieve", "NBody", "Mandelbrot"]:
    t67 = open(f"out67/{b}.out").read()
    ya = int(re.search(r"Young allocs \(before last GC\):\s+\d+ objs, (\d+) bytes", t67).group(1))
    cp = int(re.search(r"Copied by minor GC:\s+\d+ objs, (\d+) bytes", t67).group(1))
    c, g = med(f"out98/{b}.{C}.rep*.out"), med(f"out98/{b}.{G}.rep*.out")
    if not c or not g: continue
    gb = cp / 1024**3
    eff = f"{c['gc']/gb*1000:.0f} / {g['gc']/gb*1000:.0f}" if gb > 0.05 else "—"
    print(f"| {b} | {cp/ya*100:.2f}% | {gb:.2f} GB | {int(c['n'])} | {c['gc']:.2f} / {g['gc']:.2f} s | {g['gc']/c['gc']:.3f} | {eff} | "
          f"{c['total']-c['gc']:.2f} / {g['total']-g['gc']:.2f} s | {c['total']:.2f} / {g['total']:.2f} s | {g['total']/c['total']:.3f} | {c['gc']/c['total']*100:.1f}% |")

print("\n# out99 二叉树 TreeKeep：不同存活率，各 3 次中位数\n")
print("活下来的数据 ≈ Cheney 的总分配 / KEEP_EVERY。\n")
print("| 存活率 | GC 次数 | 活下来的数据 | GC 时间 Cheney / GiY | GC G/C | 效率 ms/GB Cheney / GiY | mutator Cheney / GiY | 总时间 Cheney / GiY | 总时间 G/C | GiY 少花的 GC |")
print("|---|---|---|---|---|---|---|---|---|---|")
for k in (1, 2, 4, 8, 16, 32):
    c, g = med(f"out99/TreeKeep_k{k}.{C}.rep*.out"), med(f"out99/TreeKeep_k{k}.{G}.rep*.out")
    if not c or not g: continue
    gb = c["alloc"] / 1024 / k
    print(f"| {100/k:.1f}% | {int(c['n'])} | {gb:.2f} GB | {c['gc']:.3f} / {g['gc']:.3f} s | {g['gc']/c['gc']:.3f} | "
          f"{c['gc']/gb*1000:.0f} / {g['gc']/gb*1000:.0f} | {c['total']-c['gc']:.2f} / {g['total']-g['gc']:.2f} s | "
          f"{c['total']:.2f} / {g['total']:.2f} s | {g['total']/c['total']:.3f} | {(c['gc']-g['gc'])*1000:+.0f} ms |")
