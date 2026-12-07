#!/usr/bin/env python3
# analyze_out114.py — 对象大小 56～256 B（还是小对象，走 staging）和 264 B（大对象）时 GiY 对 Cheney。
import re, glob
C, G = "cR9216", "gR9216"
def rd(f):
    s = open(f).read(); r = {}
    for k, p in (("total", r"Total execution:\s+([\d.]+)"), ("gc", r"GC overhead\(full\):\s+([\d.]+)"), ("n", r"Minor GC count:\s+(\d+)"),
                 ("fwd", r"Forward operations:\s+(\d+)"), ("objs", r"Total allocations:\s+(\d+)")):
        m = re.search(p, s); r[k] = float(m.group(1)) if m else None
    for lab, k in (("L2_LINES_IN.ALL", "a"), (r"L2_RFO_MISS\(write\)", "b"), ("L2_DEMAND_RD_MISS", "c")):
        m = re.search(lab + r"\s+whole=(\d+)\s+gc=(\d+)\s+mutator=(\d+)", s)
        if m: r[k] = tuple(int(x) for x in m.groups())
    return r
def best(p, v): return min((rd(f) for f in glob.glob(f"out114/time/{p}.{v}.rep*.out")), key=lambda r: r["total"])
M = lambda x: f"{x/1e6:.1f}"
print("# out114  对象稍大（还不算大对象）时 GiY 对 Cheney\n")
print("每个对象在 young 里占 16 B 头 + 8 B shape + 8 B ×（字段数 + 1）。≤ 256 B 是小对象（GiY 先进 staging 再 NT 写），264 B 是大对象（对照）。")
print("总分配字节按对象大小缩放（和原版差不多）。预算 9216 KB，young 7428.63 KB，预取开着。比 = GiY ÷ Cheney，小于 1 = GiY 好。")
print("时间：PMU 关 2 次取小的。每对象 GC = GC 时间 ÷ 复制次数（Forward operations）。缓存计数各 1 次。\n")
for prog in ("TreeKeep", "KeepRate"):
    for k in (1, 4):
        sizes = sorted(int(re.search(r"_s(\d+)\.sbc", f).group(1)) for f in glob.glob(f"out114/src/{prog}_k{k}_s*.sbc"))
        print(f"## {prog} k{k}（存活 {100//k}%）\n")
        print("| 对象大小 | GC 次数 | 复制次数 | 总时间 C / G | **总时间比** | GC 时间 C / G | **GC 比** | mutator 比 | 每对象 GC（ns）C / G |")
        print("|---|---|---|---|---|---|---|---|---|")
        for s in sizes:
            p = f"{prog}_k{k}_s{s}"; c, g = best(p, C), best(p, G)
            tag = f"{s} B" + ("（大对象）" if s > 256 else "")
            print(f"| {tag} | {int(c['n'])} | {c['fwd']/1e6:.1f}M | {c['total']:.2f} / {g['total']:.2f} | **{g['total']/c['total']:.3f}** | "
                  f"{c['gc']:.3f} / {g['gc']:.3f} | **{g['gc']/c['gc']:.3f}** | {(g['total']-g['gc'])/(c['total']-c['gc']):.3f} | "
                  f"{c['gc']/c['fwd']*1e9:.1f} / {g['gc']/g['fwd']*1e9:.1f} |")
        print()
        print("缓存计数（GC 期间，百万次，C / G）：\n")
        print("| 对象大小 | 搬进 L2 的行 | L2 读缺失 | L3 缺失 | 写前从 DRAM 读 | 读数据从 DRAM 来 | mutator 期间 L3 缺失 |")
        print("|---|---|---|---|---|---|---|")
        for s in sizes:
            p = f"{prog}_k{k}_s{s}"
            a, b = rd(f"out114/l2/{p}.{C}.out"), rd(f"out114/l2/{p}.{G}.out")
            x, y = rd(f"out114/l3/{p}.{C}.out"), rd(f"out114/l3/{p}.{G}.out")
            print(f"| {s} B | {M(a['a'][1])} / {M(b['a'][1])} | {M(a['c'][1])} / {M(b['c'][1])} | {M(x['a'][1])} / {M(y['a'][1])} | "
                  f"{M(x['b'][1])} / {M(y['b'][1])} | {M(x['c'][1])} / {M(y['c'][1])} | {M(x['a'][2])} / {M(y['a'][2])} |")
        print()
