#!/usr/bin/env python3
# analyze_out111.py — GiY worklist（待处理队列）和 remembered set 的实际最大项数，用来定大小规则。
import re, os
def get(path, pat):
    if not os.path.exists(path): return None
    m = re.search(pat, open(path).read())
    return float(m.group(1)) if m else None
P = {"wl": r"GiY worklist peak:\s+(\d+)", "rs": r"RSet peak entries:\s+(\d+)", "young": r"Young after aux:\s+([\d.]+)",
     "total": r"Total execution:\s+([\d.]+)", "gc": r"GC overhead\(full\):\s+([\d.]+)"}
progs = [f"{p}_k{k}" for p in ("KeepRate", "TreeKeep") for k in (1, 4, 32)] + \
        ["Storage", "Havlak", "DeltaBlue", "CD", "Sieve", "NBody", "Mandelbrot", "Bounce", "Richards", "List", "Towers", "Permute", "Queens"]
print("# out111  GiY worklist 和 remembered set 实际用到的最大项数（各 1 次，PMU 关，预取开着）\n")
print("VM：大小规则打开，worklist 和 remembered set 都给到预算的 1/8（不会满）。预算 8192 KB 时 young = 5508.63 KB，4096 KB 时 young = 2692.63 KB，两边一样。")
print("每项 8 B。remembered set 两边差不多（同一个 mutator）。\n")
print("| 程序 | worklist 峰值 young 2.7 MB | worklist 峰值 young 5.5 MB | RSet 峰值 2.7 MB（Cheney / GiY） | RSet 峰值 5.5 MB（Cheney / GiY） |")
print("|---|---|---|---|---|")
mx = {}
for p in progs:
    row = [p]
    for B in (4096, 8192):
        w = get(f"out111/run/{p}.gM{B}.out", P["wl"])
        row.append("—" if w is None else f"{int(w)}")
        if w and w > mx.get(("wl", B), (0, ""))[0]: mx[("wl", B)] = (w, p)
    for B in (4096, 8192):
        c, g = get(f"out111/run/{p}.cM{B}.out", P["rs"]), get(f"out111/run/{p}.gM{B}.out", P["rs"])
        row.append("—" if c is None else f"{int(c)} / {int(g)}")
        if g and g > mx.get(("rs", B), (0, ""))[0]: mx[("rs", B)] = (g, p)
    print("| " + " | ".join(row) + " |")
print()
for (k, B), (v, p) in sorted(mx.items()):
    young = 2692.63 if B == 4096 else 5508.63
    print(f"- {'worklist' if k == 'wl' else 'remembered set'} 最大（预算 {B} KB，young {young} KB）：{int(v)} 项 = {v*8/1024:.0f} KB（{p}），"
          f"= 预算的 1/{B*1024/(v*8):.0f}；规则给 预算/16 = {B//16} KB，余量 {B//16*1024/(v*8):.1f} 倍")
print("\n## 同时得到的时间（各 1 次，只作参考；aux 给得很宽，和 out112 的规则不一样）\n")
print("| 程序 | young 2.7 MB 总时间 Cheney / GiY | 比 | young 5.5 MB 总时间 Cheney / GiY | 比 | young 5.5 MB GC Cheney / GiY |")
print("|---|---|---|---|---|---|")
for p in progs:
    r = [p]
    for B in (4096, 8192):
        c, g = get(f"out111/run/{p}.cM{B}.out", P["total"]), get(f"out111/run/{p}.gM{B}.out", P["total"])
        r += ["—", "—"] if c is None else [f"{c:.2f} / {g:.2f}", f"{g/c:.3f}"]
    c, g = get(f"out111/run/{p}.cM8192.out", P["gc"]), get(f"out111/run/{p}.gM8192.out", P["gc"])
    r.append(f"{c:.3f} / {g:.3f}")
    print("| " + " | ".join(r) + " |")
