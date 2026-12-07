#!/usr/bin/env bash
# run_out71.sh REPS — longer HotChase runs (about 10 s) around the L3 size.
cd "$(dirname "$0")" || exit 1
OUT=out71; REPS="${1:-3}"
for H in 3 4 5 6 7 8 10; do for K in 0 5 2; do for S in 4 16; do
    n="h${H}_k${K}_s${S}"; if [ "$S" = 4 ]; then T=33000000; else T=11000000; fi
    sed -e "s/^var HOT_MB = [0-9]*;/var HOT_MB = $H;/" -e "s/^var KEEP_EVERY = [0-9]*;/var KEEP_EVERY = $K;/" \
        -e "s/^var STEPS = [0-9]*;/var STEPS = $S;/" -e "s/^var TOTAL = [0-9]*;/var TOTAL = $T;/" benchmarks/HotChase.js > $OUT/sbc/$n.js
    java -jar ../ejsc/newejsc.jar $OUT/sbc/$n.js -O -o $OUT/sbc/$n.sbc || exit 1
done; done; done
for R in $(seq 1 "$REPS"); do for f in $OUT/sbc/h*.sbc; do n=$(basename "$f" .sbc)
    for v in giy896 che896; do
        EJS_PREFAULT_MB=4096 EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/$v "$f" > "$OUT/$n.$v.rep$R.out" 2>&1
    done
done; echo "rep $R done $(date +%T)"; done
