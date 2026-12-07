#!/usr/bin/env python3
"""analyze_out84.py [OUTDIR] — 6 AWFY with old pages prepared: GiY vs Cheney, plus out81 (no prepare) for comparison."""
import glob, re, statistics as st, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "out84"
BENCH = "Storage Havlak CD Mandelbrot NBody DeltaBlue".split()
PAT = {"total": r"^Total execution:\s+([\d.]+)", "mut": r"^\s+Business logic:\s+([\d.]+)", "gc": r"^\s+GC overhead\(full\):\s+([\d.]+)"}
def med(b, v):
    rows = []
    for p in glob.glob(f"{OUT}/{b}.{v}.rep*.out"):
        d = {}
        for line in open(p, errors="replace"):
            for k, r in PAT.items():
                m = re.match(r, line)
                if m and k not in d:
                    d[k] = float(m.group(1))
        if len(d) == 3:
            rows.append(d)
    return ({k: st.median(r[k] for r in rows) for k in PAT}, len(rows)) if rows else (None, 0)
def med2(out, b, v):
    global OUT
    o = OUT; OUT = out; r = med(b, v); OUT = o; return r[0]
print(f"# {OUT}  6 AWFY, young 0.5 MB, old pages prepared, median (G/C below 1.000 = GiY faster)\n")
print("| benchmark | Cheney s | GC share | G/C prepared | G/C not prepared (out81) | GC s Cheney / GiY prepared | GC s Cheney / GiY not prepared | mutator saved |")
print("|---|---|---|---|---|---|---|---|")
for b in BENCH:
    C = med2(OUT, b, "cNp896"); G = med2(OUT, b, "gSFp896"); C0 = med2("out81", b, "cN896"); G0 = med2("out81", b, "gSF896")
    if not (C and G and C0 and G0):
        print(f"| {b} | - |"); continue
    t = C["total"]
    print(f"| {b} | {t:.1f} | {100*C['gc']/t:.1f}% | {G['total']/t:.3f} | {G0['total']/C0['total']:.3f} | {C['gc']:.2f} / {G['gc']:.2f} | {C0['gc']:.2f} / {G0['gc']:.2f} | {100*(C['mut']-G['mut'])/t:+.2f}% |")
