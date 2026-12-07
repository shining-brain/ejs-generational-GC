#!/usr/bin/env python3
# analyze_out103.py — DRAM 不命中：Cheney 对 GiY（树和 KeepRate，100% 存活），各 3 次中位数
import glob, statistics as st, re
C, G = "cNIp896", "gSFIAMs896"
def rd(f):
    d = {}
    for line in open(f):
        p = line.strip().split(",")
        if len(p) > 3 and not line.startswith("#"):
            try: d[p[2]] = float(p[0])
            except ValueError: pass
    return d
def med(prog, vm, ext, ev):
    return st.median(rd(f)[ev] for f in sorted(glob.glob(f"out103/{prog}.{vm}.rep*.{ext}")))
def copied_gb(prog):
    t = open(f"out100/{ {'TreeKeep_k1':'TreeKeep_k1','KeepRate_k1':'KeepRate_k1'}.get(prog, prog) }.out").read() if prog != "TreeKeep4_k1" else None
    if t is None: return None
    return int(re.search(r"Copied by minor GC:\s+\d+ objs, (\d+) bytes", t).group(1)) / 1024**3
L = 64 / 1024**3
print("# out103  DRAM 不命中：Cheney（cNIp896）对守原则的 GiY（gSFIAMs896），100% 存活，各 3 次中位数\n")
print("核心计数只算用户态（准备页面时内核清零不算）；每次不命中 = 从 DRAM 读进 64 B。内存控制器的数字减去了同一个 VM 跑空程序的基线。\n")
print("| 程序 | 复制的数据 | 写之前读（RFO）不命中 Cheney / GiY | 读数据不命中 Cheney / GiY | DRAM 读（控制器，减基线）Cheney / GiY | DRAM 写（控制器，减基线）Cheney / GiY |")
print("|---|---|---|---|---|---|")
rfo, drd = "ocr.all_rfo.l3_miss.any_snoop:u", "ocr.all_data_rd.l3_miss.any_snoop:u"
rdv, wrv = "uncore_imc/cas_count_read/", "uncore_imc/cas_count_write/"
for p, name in (("TreeKeep_k1", "二叉树 TreeKeep"), ("TreeKeep4_k1", "四叉树 TreeKeep4"), ("KeepRate_k1", "KeepRate")):
    gb = copied_gb(p); gbs = f"{gb:.2f} GB" if gb else "约 4.9 GB（和 KeepRate 一样多的对象）"
    cells = []
    for ev in (rfo, drd):
        c, g = med(p, C, "core", ev), med(p, G, "core", ev)
        cells.append(f"{c/1e6:.1f} M（{c*L:.2f} GB）/ {g/1e6:.1f} M（{g*L:.2f} GB）")
    for ev in (rdv, wrv):
        c = med(p, C, "imc", ev) - med("Empty", C, "imc", ev); g = med(p, G, "imc", ev) - med("Empty", G, "imc", ev)
        cells.append(f"{c/1024:.2f} / {g/1024:.2f} GB")
    print(f"| {name} | {gbs} | " + " | ".join(cells) + " |")
print("\n空程序基线（控制器，主要是准备页面的清零；GiY 的 old 分两块、各准备 16000 MB）：")
for v in (C, G):
    print(f"- {v}：读 {med('Empty', v, 'imc', rdv)/1024:.2f} GB，写 {med('Empty', v, 'imc', wrv)/1024:.2f} GB；"
          f"用户态 RFO 不命中 {med('Empty', v, 'core', rfo)/1e6:.2f} M，读不命中 {med('Empty', v, 'core', drd)/1e6:.2f} M")
print("\n每次的原始值（RFO 不命中，M）：")
for p in ("TreeKeep_k1", "TreeKeep4_k1", "KeepRate_k1"):
    for v in (C, G):
        print(f"- {p} {v}: " + " ".join(f"{rd(f)[rfo]/1e6:.1f}" for f in sorted(glob.glob(f'out103/{p}.{v}.rep*.core'))))
