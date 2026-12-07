#!/usr/bin/env python3
# analyze_out96.py — survival vs efficiency: Cheney (cNIp896) vs GiY that keeps the staging rule (gSFIAMs896).
# Efficiency = GC time per GB of surviving data (ms/GB, smaller is better).
import re, glob, statistics

C, G = "cNIp896", "gSFIAMs896"

def val(text, pat):
    m = re.search(pat, text)
    return float(m.group(1)) if m else None

def runs(pattern):
    out = []
    for f in sorted(glob.glob(pattern)):
        t = open(f).read()
        out.append(dict(total=val(t, r"Total execution:\s+([\d.]+)"),
                        gc=val(t, r"GC overhead\(full\):\s+([\d.]+)"),
                        n=val(t, r"Minor GC count:\s+(\d+)"),
                        alloc=val(t, r"Total alloc bytes:\s+([\d.]+) MB")))
    return out

def med(rs, key):
    return statistics.median(r[key] for r in rs)

def fit(rows):
    # GC = a * nGC + b * survived_GB, least squares with two unknowns
    sxx = sum(n * n for n, s, g in rows); syy = sum(s * s for n, s, g in rows)
    sxy = sum(n * s for n, s, g in rows)
    sxg = sum(n * g for n, s, g in rows); syg = sum(s * g for n, s, g in rows)
    det = sxx * syy - sxy * sxy
    a = (sxg * syy - syg * sxy) / det
    b = (syg * sxx - sxg * sxy) / det
    return a, b

print("# out96  存活率和效率：Cheney（cNIp896）对守住 staging 原则的 GiY（gSFIAMs896），准备页面\n")
print("效率 = 每复制 1 GB 活数据花的 GC 时间（ms/GB，越小越好）。G/C 小于 1 = GiY 好。\n")

# ---- Part A: KeepRate ----
print("## KeepRate（小对象，4 个指针，不用数组；每格 3 次中位数）\n")
print("| 存活率 | GC 次数 | 活下来的数据 | GC 时间 Cheney / GiY | 每次 GC（µs）Cheney / GiY | 效率（ms/GB）Cheney / GiY | GC G/C | 总时间 Cheney / GiY | 总时间 G/C | GC 占比（Cheney） |")
print("|---|---|---|---|---|---|---|---|---|---|")
fitrows = {C: [], G: []}
for k in (1, 2, 4, 8, 16, 32):
    rc, rg = runs(f"out96/KeepRate_k{k}.{C}.rep*.out"), runs(f"out96/KeepRate_k{k}.{G}.rep*.out")
    if not rc or not rg:
        continue
    n = med(rc, "n"); surv_gb = med(rc, "alloc") / 1024 / k
    cg, gg, ct, gt = med(rc, "gc"), med(rg, "gc"), med(rc, "total"), med(rg, "total")
    fitrows[C].append((n, surv_gb, cg)); fitrows[G].append((med(rg, "n"), surv_gb, gg))
    print(f"| {100/k:.1f}% | {int(n)} | {surv_gb:.2f} GB | {cg:.3f} / {gg:.3f} s | {cg/n*1e6:.1f} / {gg/n*1e6:.1f} | "
          f"{cg/surv_gb*1000:.0f} / {gg/surv_gb*1000:.0f} | {gg/cg:.3f} | {ct:.2f} / {gt:.2f} s | {gt/ct:.3f} | {cg/ct*100:.1f}% |")
if len(fitrows[C]) >= 2:
    ac, bc = fit(fitrows[C]); ag, bg = fit(fitrows[G])
    print(f"\n拟合 GC 时间 = 每次 GC 固定开销 × GC 次数 + 每 GB 复制成本 × 活下来的 GB：")
    print(f"- Cheney：固定开销 {ac*1e6:.1f} µs/次，复制成本 {bc*1000:.0f} ms/GB")
    print(f"- GiY：固定开销 {ag*1e6:.1f} µs/次，复制成本 {bg*1000:.0f} ms/GB")

# ---- Part B: AWFY ----
print("\n## AWFY（13 个；Cheney 来自 out93、GiY 来自 out96；Storage/CD 两边都来自 out95；各 2 次中位数）\n")
print("活下来的数据来自 out67（Cheney 实测 \"Copied by minor GC\"，young 一样大，GC 次数一样）。存活率很低的程序，每 GB 的数字主要是固定开销，意义不大。\n")
print("| 程序 | 存活率（字节） | GC 次数 | 活下来的数据 | GC 时间 Cheney / GiY | 每次 GC（µs）Cheney / GiY | 效率（ms/GB）Cheney / GiY | GC G/C | 总时间 G/C | GC 占比（Cheney） |")
print("|---|---|---|---|---|---|---|---|---|---|")
rows = []
for b in ["Storage", "Havlak", "DeltaBlue", "CD", "Sieve", "Bounce", "Richards", "List", "Towers", "Permute",
          "NBody", "Queens", "Mandelbrot"]:
    t67 = open(f"out67/{b}.out").read()
    m = re.search(r"Young allocs \(before last GC\):\s+\d+ objs, (\d+) bytes", t67)
    mc = re.search(r"Copied by minor GC:\s+\d+ objs, (\d+) bytes", t67)
    surv = int(mc.group(1)) / int(m.group(1)) * 100
    surv_gb = int(mc.group(1)) / 1024 ** 3
    gsrc = "out95" if b in ("Storage", "CD") else "out96"
    rc = runs(f"{'out95' if gsrc == 'out95' else 'out93'}/{b}.{C}.rep*.out")
    rg = runs(f"{gsrc}/{b}.{G}.rep*.out")
    if not rc or not rg:
        continue
    n = med(rc, "n"); cg, gg, ct, gt = med(rc, "gc"), med(rg, "gc"), med(rc, "total"), med(rg, "total")
    eff = f"{cg/surv_gb*1000:.0f} / {gg/surv_gb*1000:.0f}" if surv_gb > 0.05 else "—（活下来不到 0.05 GB）"
    gcr = f"{gg/cg:.3f}" if cg >= 0.05 else f"{gg/cg:.3f}（GC 太少）"
    print(f"| {b} | {surv:.2f}% | {int(n)} | {surv_gb:.2f} GB | {cg:.2f} / {gg:.2f} s | {cg/n*1e6:.1f} / {gg/n*1e6:.1f} | "
          f"{eff} | {gcr} | {gt/ct:.3f} | {cg/ct*100:.1f}% |")
