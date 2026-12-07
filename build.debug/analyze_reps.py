#!/usr/bin/env python3
# analyze_reps.py <outN> — 每个程序、每档 young：总时间 / GC / mutator 取多次的中位数，算 GiY ÷ Cheney。
# 「最快比」= GiY 各档里最快的中位数 ÷ Cheney 各档里最快的中位数（两边都调到最好再比）。
import re, glob, sys, statistics as st
D = sys.argv[1]
PAIRS = [("0.52 MB", "cR896", "gR896"), ("3.3 MB", "cR4096", "gR4096"), ("5.0 MB", "cR6144", "gR6144"), ("7.4 MB", "cR9216", "gR9216")]
def runs(p, v):
    out = []
    for f in glob.glob(f"{D}/time/{p}.{v}.rep*.out"):
        s = open(f).read()
        tot = float(re.search(r"Total execution:\s+([\d.]+)", s).group(1)); gc = float(re.search(r"GC overhead\(full\):\s+([\d.]+)", s).group(1))
        out.append((tot, gc, tot - gc))
    return out
def med(rs, i): return st.median(r[i] for r in rs)
progs = sorted({re.sub(r"\.[cg]R\d+\.rep\d+\.out$", "", f.split("/")[-1]) for f in glob.glob(f"{D}/time/*.out")},
               key=lambda x: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", x)])
print(f"# {D}\n\n比 = GiY ÷ Cheney（小于 1 = GiY 好），都是多次的中位数。「最快比」= 两边各自最快那档相比。\n"
      "「只算设计」= 把 GiY 的 mutator 换成同一档 Cheney 的 mutator（去掉两个 VM 分配代码布局不同带来的约 2%），再和 Cheney 最快那档比。\n")
print("| 程序 | young | 次数 | 总时间 C / G | 总比 | GC 比 | mutator 比 | GC 占比 C | C 总时间最慢−最快 |")
print("|---|---|---|---|---|---|---|---|---|")
for p in progs:
    bc = bg = bd = 1e9
    for name, c, g in PAIRS:
        a, b = runs(p, c), runs(p, g)
        if not a or not b: continue
        ta, tb = med(a, 0), med(b, 0); bc = min(bc, ta); bg = min(bg, tb); bd = min(bd, med(a, 2) + med(b, 1))
        spread = max(r[0] for r in a) - min(r[0] for r in a)
        print(f"| {p} | {name} | {len(a)} | {ta:.2f} / {tb:.2f} | **{tb/ta:.3f}** | {med(b,1)/med(a,1):.3f} | {med(b,2)/med(a,2):.3f} | {100*med(a,1)/ta:.0f}% | {spread:.2f} |")
    print(f"| {p} | **最快比** | | {bc:.2f} / {bg:.2f} | **{bg/bc:.3f}** | 只算设计 **{bd/bc:.3f}** | | | |")
