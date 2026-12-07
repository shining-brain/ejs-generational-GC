#!/usr/bin/env bash
# run_out93.sh REPS — all 13 AWFY, old pages prepared before the timer starts (zeroing not timed).
#   Fair Cheney (OLD_PREFAULT + CHENEY_INLINE_EDGE)  vs  newest GiY (OLD_PREFAULT + WEAK_AS_STRONG + FASTPATH +
#   ONE_IC_PASS + FUSED_ARRAY_COPY + FUSED_SMALL + FUSED_SMALL_NT + FUSED_SMALL_MORE). Both print
#   "Page faults in run" (minor faults after the timer started) to check that the prepared pages were enough.
#   One program at a time, core 2, PMU off. Young 0.5 MB, same weak rule.
#   EJS_PREFAULT_MB: the 6 big ones = Cheney peak memory + 5% (out83/rss); the small ones = generous fixed values
#   (old space they use, from out67: Bounce 37 MB, Sieve 1.9 GB, the rest < 20 MB).
cd "$(dirname "$0")" || exit 1
OUT=out93; REPS="${1:-2}"
declare -A MB=([Storage]=63000 [Havlak]=35400 [CD]=9700 [Mandelbrot]=100 [NBody]=400 [DeltaBlue]=1700
               [Sieve]=2500 [Bounce]=200 [List]=100 [Queens]=100 [Permute]=100 [Towers]=100 [Richards]=100)
BENCH="Sieve Bounce List Queens Permute Towers Richards Storage Havlak CD Mandelbrot NBody DeltaBlue"
for R in $(seq 1 "$REPS"); do for b in $BENCH; do for v in cNIp896 gSFIAMp896; do
    EJS_PREFAULT_MB=${MB[$b]} EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v benchmarks/$b.sbc > $OUT/$b.$v.rep$R.out 2>&1
done; echo "$b rep $R done $(date +%T)"; done; done
