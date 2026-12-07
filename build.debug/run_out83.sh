#!/usr/bin/env bash
# run_out83.sh REPS — HotTable, one program at a time on core 2, PMU off, with perf stat counters.
#   Question: does preparing old-space pages ahead of time (OLD_PREFAULT, EJS_PREFAULT_MB=1024) let GiY's NT copy help the mutator?
#   VMs (young 0.5 MB, same weak rule): cN896 / gSF896 (no prefault), cNp896 / gSFp896 (prefault).
cd "$(dirname "$0")" || exit 1
OUT=out83; REPS="${1:-3}"
mkdir -p $OUT/sbc $OUT/vm
cp -n out82/vm/* $OUT/vm/
CELLS="h512_k2 h1024_k2 h2048_k2 h4096_k2 h1024_k1 h2048_k1 h4096_k1"
for n in $CELLS; do H=${n%_*}; H=${H#h}; K=${n#*_k}
    sed -e "s/^var HOT_KB = [0-9]*;/var HOT_KB = $H;/" -e "s/^var KEEP_EVERY = [0-9]*;/var KEEP_EVERY = $K;/" benchmarks/HotTable.js > $OUT/sbc/$n.js
    [ -f $OUT/sbc/$n.sbc ] || java -jar ../ejsc/newejsc.jar $OUT/sbc/$n.js -O -o $OUT/sbc/$n.sbc || exit 1
done
EV=cycles,instructions,mem_load_retired.l2_miss,mem_load_retired.l3_miss,l2_rqsts.demand_data_rd_miss
for R in $(seq 1 "$REPS"); do for n in $CELLS; do for v in cN896 gSF896 cNp896 gSFp896; do
    perf stat -x, -e $EV -o $OUT/$n.$v.rep$R.perf env EJS_PREFAULT_MB=1024 EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v $OUT/sbc/$n.sbc > $OUT/$n.$v.rep$R.out 2>&1
done; done; echo "rep $R done $(date +%T)"; done
