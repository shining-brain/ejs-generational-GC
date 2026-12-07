#!/usr/bin/env bash
# run_out90.sh REPS — BigKeep grid with the newest GiY (one-pass copy for large AND small objects).
#   N = 4 / 16 / 64 / 256 / 1024 / 4096 elements, survive 100/50/25/12.5/6.25/3.1 % (KEEP_EVERY 1/2/4/8/16/32).
#   About 16 GB allocated per run (TOTAL = 16e9 / (8N + 64)).
#   VMs (young 0.5 MB, same weak rule): cNIp896 = Cheney + CHENEY_INLINE_EDGE,
#   gSFIAMp896 = GiYSBF + FASTPATH + ONE_IC_PASS + FUSED_ARRAY_COPY + FUSED_SMALL + FUSED_SMALL_NT + FUSED_SMALL_MORE.
#   Each runs with old pages prepared (EJS_PREFAULT_MB=17000) and without (env not set).
#   One program at a time, core 2, PMU off.
cd "$(dirname "$0")" || exit 1
OUT=out90; REPS="${1:-2}"
CELLS=""
for N in 4 16 64 256 1024 4096; do for K in 1 2 4 8 16 32; do
    n=n${N}_k${K}; CELLS="$CELLS $n"; T=$((16000000000 / (8 * N + 64)))
    sed -e "s/^var N = [0-9]*;/var N = $N;/" -e "s/^var KEEP_EVERY = [0-9]*;/var KEEP_EVERY = $K;/" \
        -e "s/^var TOTAL = [0-9]*;/var TOTAL = $T;/" benchmarks/BigKeep.js > $OUT/sbc/$n.js
    [ -f $OUT/sbc/$n.sbc ] || java -jar ../ejsc/newejsc.jar $OUT/sbc/$n.js -O -o $OUT/sbc/$n.sbc || exit 1
done; done
for R in $(seq 1 "$REPS"); do for n in $CELLS; do for v in cNIp896 gSFIAMp896; do
    EJS_PREFAULT_MB=17000 EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v $OUT/sbc/$n.sbc > $OUT/$n.$v.prep.rep$R.out 2>&1
    EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v $OUT/sbc/$n.sbc > $OUT/$n.$v.noprep.rep$R.out 2>&1
done; done; echo "rep $R done $(date +%T)"; done
