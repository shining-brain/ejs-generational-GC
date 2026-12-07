#!/usr/bin/env python3
# analyze_out120.py — 每个程序、每档 young：总时间 / GC / mutator 的 GiY ÷ Cheney，以及 mutator 期间因 L3 缺失停住的比例。
import re, glob, sys
D = sys.argv[1] if len(sys.argv) > 1 else "out120"
PAIRS = [("0.52 MB", "cR896", "gR896"), ("3.3 MB", "cR4096", "gR4096"), ("7.4 MB", "cR9216", "gR9216")]
def t(p, v):
    s = open(f"{D}/time/{p}.{v}.out").read()
    tot = float(re.search(r"Total execution:\s+([\d.]+)", s).group(1)); gc = float(re.search(r"GC overhead\(full\):\s+([\d.]+)", s).group(1))
    return tot, gc, tot - gc
def stall(p, v):
    # 计数顺序：事件1 = 周期，事件2 = 因 L2 缺失停住，事件3 = 因 L3 缺失停住；取 mutator 那一项
    s = open(f"{D}/stall/{p}.{v}.out").read()
    m = [int(re.search(lab + r"\s+whole=\d+\s+gc=\d+\s+mutator=(\d+)", s).group(1)) for lab in ("L2_LINES_IN.ALL", "L2_DEMAND_RD_MISS")]
    return 100 * m[1] / m[0]
progs = sorted({f.split("/")[-1].split(".sbc")[0] for f in glob.glob(f"{D}/src/*.sbc")}, key=lambda x: [float(t) if t.replace('.', '').isdigit() else t for t in re.split(r"_T|_k|_r", x)])
print(f"# {D}  小对象 + mutator 常用表\n\n比 = GiY ÷ Cheney（小于 1 = GiY 好）。「最快比」= GiY 三档最快 ÷ Cheney 三档最快。\n")
print("| 程序 | young | 总时间 C / G | 总比 | GC 比 | mutator 比 | GC 占比 C | mutator 等 DRAM C / G |")
print("|---|---|---|---|---|---|---|---|")
for p in progs:
    bc = bg = 1e9
    for name, c, g in PAIRS:
        a, b = t(p, c), t(p, g); bc = min(bc, a[0]); bg = min(bg, b[0])
        print(f"| {p} | {name} | {a[0]:.2f} / {b[0]:.2f} | **{b[0]/a[0]:.3f}** | {b[1]/a[1]:.3f} | {b[2]/a[2]:.3f} | {100*a[1]/a[0]:.0f}% | {stall(p, c):.0f}% / {stall(p, g):.0f}% |")
    print(f"| {p} | **最快比** | {bc:.2f} / {bg:.2f} | **{bg/bc:.3f}** | | | | |")
