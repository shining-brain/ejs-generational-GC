#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1
OUT="${1:-out62}"
mkdir -p "$OUT/sbc"

CYCLES=3c
STALLS_TOTAL=40004a3
STALLS_MEM_ANY=140014a3
STALLS_L1D_MISS=c000ca3
STALLS_L2_MISS=50005a3
STALLS_L3_MISS=60006a3

run() {
    taskset -c 2 env LD_PRELOAD="$PWD/pmu_remap.so" EJS_PMU_REMAP="$2" out50/ejsvm_giysbf "$SBC" > "$OUT/$NAME/$1.giysbf.rep$R.out" 2>&1
    taskset -c 2 env LD_PRELOAD="$PWD/pmu_remap.so" EJS_PMU_REMAP="$2" out50/ejsvm_cheney "$SBC" > "$OUT/$NAME/$1.cheney.rep$R.out" 2>&1
}

for NAME in o14_n13_w250 o15_n13_w250; do
    O=$(echo "$NAME" | sed -E 's/o([0-9]+)_n([0-9]+)_w([0-9]+)/\1/')
    N=$(echo "$NAME" | sed -E 's/o([0-9]+)_n([0-9]+)_w([0-9]+)/\2/')
    W=$(echo "$NAME" | sed -E 's/o([0-9]+)_n([0-9]+)_w([0-9]+)/\3/')
    mkdir -p "$OUT/$NAME"
    sed -e "s/^var OLD_DEPTH = .*/var OLD_DEPTH = $O;/" \
        -e "s/^var NEW_DEPTH = .*/var NEW_DEPTH = $N;/" \
        -e "s/^var WALKS = .*/var WALKS = $W;/" \
        benchmarks/ReadBinaryTree.js > "$OUT/sbc/$NAME.js"
    SBC="$OUT/sbc/$NAME.sbc"
    java -jar ../ejsc/newejsc.jar benchmarks/harness.js "$OUT/sbc/$NAME.js" -O -o "$SBC" || exit 1

    for R in 1 2 3; do
        echo "$NAME rep $R  $(date +%T)"
        run default ""
        run stallA "$CYCLES,$STALLS_TOTAL,$STALLS_MEM_ANY"
        run stallB "$STALLS_L1D_MISS,$STALLS_L2_MISS,$STALLS_L3_MISS"
    done
done
echo "done  $(date +%T)"
