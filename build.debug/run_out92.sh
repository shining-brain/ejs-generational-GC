#!/usr/bin/env bash
# run_out92.sh REPS — 6 GC-heavy AWFY WITHOUT prepared pages; both GCs prepare old pages ahead themselves, inside GC time.
#   cPA896 = Cheney + CHENEY_INLINE_EDGE + CHENEY_POPULATE_AHEAD; gPA896 = newest GiY + GIY_POPULATE_AHEAD.
#   One program at a time, core 2, PMU off. Young 0.5 MB, same weak rule.
cd "$(dirname "$0")" || exit 1
OUT=out92; REPS="${1:-2}"
for R in $(seq 1 "$REPS"); do for b in Storage Havlak CD Mandelbrot NBody DeltaBlue; do for v in cPA896 gPA896; do
    EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v benchmarks/$b.sbc > $OUT/$b.$v.rep$R.out 2>&1
done; echo "$b rep $R done $(date +%T)"; done; done
