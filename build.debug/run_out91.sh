#!/usr/bin/env bash
# run_out91.sh REPS — BigKeep grid WITHOUT prepared pages; both GCs prepare old pages ahead themselves, inside GC time.
#   cPA896 = Cheney + CHENEY_INLINE_EDGE + CHENEY_POPULATE_AHEAD (32 MB chunks, >= 32 MB ahead of the copy pointer)
#   gPA896 = newest GiY (gSFIAMp896) + GIY_POPULATE_AHEAD (same rule, for both old regions)
#   N = 4..4096 elements, survive 100..3.1 %. Same programs as out90. One program at a time, core 2, PMU off.
cd "$(dirname "$0")" || exit 1
OUT=out91; REPS="${1:-2}"
CELLS=""; for N in 4 16 64 256 1024 4096; do for K in 1 2 4 8 16 32; do CELLS="$CELLS n${N}_k${K}"; done; done
for R in $(seq 1 "$REPS"); do for n in $CELLS; do for v in cPA896 gPA896; do
    EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v out90/sbc/$n.sbc > $OUT/$n.$v.noprep.rep$R.out 2>&1
done; done; echo "rep $R done $(date +%T)"; done
