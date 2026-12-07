#!/usr/bin/env bash
# run_out70.sh REPS — HotChase grid: hot data size x survival x pointer steps per object.
# GiY and Cheney without -pg, old-space pages mapped in advance. One run at a time on core 2.
cd "$(dirname "$0")" || exit 1
OUT=out70; REPS="${1:-3}"
for H in 14 15 16 17 18 19; do for K in 0 20 5 2; do for S in 1 4 16; do
    n="h${H}_k${K}_s${S}"; T=$((16000000 / (S + 2)))
    sed -e "s/^var HOT_BITS = .*/var HOT_BITS = $H;/" -e "s/^var KEEP_EVERY = .*/var KEEP_EVERY = $K;/" \
        -e "s/^var STEPS = .*/var STEPS = $S;/" -e "s/^var TOTAL = .*/var TOTAL = $T;/" benchmarks/HotChase.js > $OUT/sbc/$n.js
    java -jar ../ejsc/newejsc.jar $OUT/sbc/$n.js -O -o $OUT/sbc/$n.sbc || exit 1
done; done; done
for R in $(seq 1 "$REPS"); do for f in $OUT/sbc/h*.sbc; do n=$(basename "$f" .sbc)
    for v in giy896 che896; do
        EJS_PREFAULT_MB=4096 EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/$v "$f" > "$OUT/$n.$v.rep$R.out" 2>&1
    done
done; echo "rep $R done $(date +%T)"; done
