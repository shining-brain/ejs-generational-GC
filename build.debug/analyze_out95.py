import re, statistics, glob
O='out95'
def g(f, pat):
    m = re.search(pat, open(f).read()); return float(m.group(1)) if m else None
print("# out95  守住 staging 原则的 GiY（gSFIAMs896）对 Cheney，准备页面，中位数（G/C 小于 1.000 = GiY 快）\n")
print("| 程序 | 指针数 | Cheney 总时间 s（每次） | GiY 总时间 s（每次） | G/C 总时间 | GC s Cheney / GiY | G/C GC | GC 占比（Cheney） | mutator 差 | 缺页 C / G（最大） | GC 次数和输出一样 |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for n, p in [("SmallKeep",4),("SmallKeep_p1",1),("SmallKeep_p2",2),("SmallKeep_p8",8),("Storage","-"),("CD","-")]:
    r = {}
    for v in ("cNIp896","gSFIAMs896"):
        fs = sorted(glob.glob(f"{O}/{n}.{v}.rep*.out"))
        r[v] = dict(t=[g(f,r"Total execution:\s+([\d.]+)") for f in fs], gc=[g(f,r"GC overhead\(full\):\s+([\d.]+)") for f in fs],
                    pf=[g(f,r"Page faults in run:\s+(\d+)") for f in fs], cnt={g(f,r"Minor GC count:\s+(\d+)") for f in fs},
                    out={tuple(re.findall(r"^\d+$", open(f).read(), re.M)[-1:]) for f in fs})
    c, q = r["cNIp896"], r["gSFIAMs896"]
    ct, qt, cg, qg = map(statistics.median, (c["t"], q["t"], c["gc"], q["gc"]))
    mut = ((ct-cg)-(qt-qg))/(ct-cg)*100
    same = "是" if c["cnt"]==q["cnt"] and len(c["cnt"])==1 and c["out"]==q["out"] else "否"
    print(f"| {n} | {p} | {ct:.2f} ({', '.join('%.2f'%x for x in c['t'])}) | {qt:.2f} ({', '.join('%.2f'%x for x in q['t'])}) | {qt/ct:.3f} | {cg:.2f} / {qg:.2f} | {qg/cg:.3f} | {cg/ct*100:.1f}% | {mut:+.2f}% | {int(max(c['pf']))} / {int(max(q['pf']))} | {same} |")
