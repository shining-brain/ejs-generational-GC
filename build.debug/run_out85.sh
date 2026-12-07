#!/usr/bin/env bash
# run_out85.sh REPS — does walking the inline caches only once per GC (GIY_ONE_IC_PASS) remove GiY's extra fixed cost per GC?
#   One program at a time, core 2, PMU off, old pages prepared. Young 0.5 MB, same weak rule.
#   VMs: cNp896 (Cheney), gSFp896 (GiY, as out84), gSFIp896 (GiY + GIY_ONE_IC_PASS).
cd "$(dirname "$0")" || exit 1
OUT=out85; REPS="${1:-2}"
declare -A MB=([CD]=9700 [Mandelbrot]=100 [NBody]=400 [DeltaBlue]=1700)
for R in $(seq 1 "$REPS"); do for b in Mandelbrot NBody DeltaBlue CD; do for v in cNp896 gSFp896 gSFIp896; do
    EJS_PREFAULT_MB=${MB[$b]} EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v benchmarks/$b.sbc > $OUT/$b.$v.rep$R.out 2>&1
done; echo "$b rep $R done $(date +%T)"; done; done
