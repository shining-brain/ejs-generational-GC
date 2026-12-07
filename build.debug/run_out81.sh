#!/usr/bin/env bash
# run_out81.sh REPS — the 6 AWFY benchmarks with GC share >= 2.7%, young 0.5 MB (CACHE_SIZE_KB=896, same as out50), no -pg, PMU off, core 2.
#   cN896  = Cheney (unchanged).
#   gS896  = GiYSBF with GIY_WEAK_AS_STRONG (weak edges handled the same way as Cheney).
#   gSF896 = gS896 + GIY_GC_FASTPATH (less extra work in the GiY GC; same design).
cd "$(dirname "$0")" || exit 1
OUT=out81; REPS="${1:-2}"
BENCH="Storage Havlak CD Mandelbrot NBody DeltaBlue"  # GC share >= 2.7%; the other 7 have < 1%
for R in $(seq 1 "$REPS"); do for b in $BENCH; do for v in cN896 gS896 gSF896; do
    EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v benchmarks/$b.sbc > $OUT/$b.$v.rep$R.out 2>&1
done; echo "rep $R $b done $(date +%T)"; done; done
