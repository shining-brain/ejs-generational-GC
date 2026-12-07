#!/usr/bin/env bash
# run_out82.sh REPS — HotTable grid (benchmarks/HotTable.js), one program at a time, core 2, PMU off.
#   hot table 128 KB .. 8 MB  x  survive 0 / 12.5 / 25 / 50 %  (KEEP_EVERY 0/8/4/2), 4 reads per new object.
#   VMs (young 0.5 MB): cN896 = Cheney, gSF896 = GiYSBF + GIY_WEAK_AS_STRONG + GIY_GC_FASTPATH (copied from out81).
cd "$(dirname "$0")" || exit 1
OUT=out82; REPS="${1:-2}"; T="${TOTAL:-20000000}"
mkdir -p $OUT/sbc $OUT/vm
cp -n out81/vm/cN896 out81/vm/gSF896 $OUT/vm/
for H in 128 256 512 1024 2048 4096 8192; do for K in 0 8 4 2; do
    n=h${H}_k${K}
    sed -e "s/^var HOT_KB = [0-9]*;/var HOT_KB = $H;/" -e "s/^var KEEP_EVERY = [0-9]*;/var KEEP_EVERY = $K;/" \
        -e "s/^var TOTAL = [0-9]*;/var TOTAL = $T;/" benchmarks/HotTable.js > $OUT/sbc/$n.js
    [ -f $OUT/sbc/$n.sbc ] || java -jar ../ejsc/newejsc.jar $OUT/sbc/$n.js -O -o $OUT/sbc/$n.sbc || exit 1
done; done
for R in $(seq 1 "$REPS"); do for f in $OUT/sbc/h*.sbc; do n=$(basename "$f" .sbc)
    for v in cN896 gSF896; do
        EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v "$f" > $OUT/$n.$v.rep$R.out 2>&1
    done
done; echo "rep $R done $(date +%T)"; done
