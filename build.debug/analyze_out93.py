#!/usr/bin/env python3
"""analyze_out93.py [OUTDIR] — all 13 AWFY, fair Cheney (cNIp896) vs newest GiY (gSFIAMp896), pages prepared before the timer. Medians."""
import glob, re, statistics as st, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "out93"
PAT = {"total": r"^Total execution:\s+([\d.]+)", "mut": r"^\s+Business logic:\s+([\d.]+)", "gc": r"^\s+GC overhead\(full\):\s+([\d.]+)",
       "n": r"^Minor GC count:\s+(\d+)", "pf": r"^Page faults in run:\s+(\d+)"}
def med(b, v):
    rows = []
    for p in sorted(glob.glob(f"{OUT}/{b}.{v}.rep*.out")):
        d, it = {}, 0
        for line in open(p, errors="replace"):
            if "iterations" in line or "average" in line: it += 1
            for k, r in PAT.items():
                m = re.match(r, line)
                if m and k not in d: d[k] = float(m.group(1))
        d["it"] = it
        if len(d) == len(PAT) + 1: rows.append(d)
    if not rows: return None
    out = {k: st.median(r[k] for r in rows) for k in rows[0]}
    out["reps"] = [r["total"] for r in rows]; out["pfmax"] = max(r["pf"] for r in rows)
    return out
print(f"# {OUT}  all AWFY, old pages prepared before the timer (zeroing not timed), median (G/C below 1.000 = GiY faster)\n")
print("| benchmark | Cheney total s (each run) | GiY total s (each run) | G/C total | GC s Cheney / GiY | G/C GC | GC share (Cheney) | mutator saved | page faults in run C / G (max) | same GC count + output |")
print("|---|---|---|---|---|---|---|---|---|---|")
for b in "Sieve Bounce List Queens Permute Towers Richards Storage Havlak CD Mandelbrot NBody DeltaBlue".split():
    C, G = med(b, "cNIp896"), med(b, "gSFIAMp896")
    if not (C and G): print(f"| {b} | - |"); continue
    t = C["total"]
    print(f"| {b} | {t:.1f} ({', '.join(f'{x:.1f}' for x in C['reps'])}) | {G['total']:.1f} ({', '.join(f'{x:.1f}' for x in G['reps'])}) | "
          f"{G['total']/t:.3f} | {C['gc']:.2f} / {G['gc']:.2f} | {G['gc']/C['gc']:.3f} | {100*C['gc']/t:.1f}% | {100*(C['mut']-G['mut'])/t:+.2f}% | "
          f"{C['pfmax']:.0f} / {G['pfmax']:.0f} | {'yes' if C['n'] == G['n'] and C['it'] == G['it'] else 'NO'} |")
