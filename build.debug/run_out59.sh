#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1
OUT="${1:-out59}"
mkdir -p "$OUT/sbc"

CYCLES=3c
STALLS_TOTAL=40004a3
STALLS_MEM_ANY=140014a3
STALLS_L1D_MISS=c000ca3
STALLS_L2_MISS=50005a3
STALLS_L3_MISS=60006a3

run() {
    taskset -c 2 env LD_PRELOAD="$PWD/pmu_remap.so" EJS_PMU_REMAP="$2" out50/ejsvm_giysbf "$SBC" > "$OUT/o$D/$1.giysbf.rep$R.out" 2>&1
    taskset -c 2 env LD_PRELOAD="$PWD/pmu_remap.so" EJS_PMU_REMAP="$2" out50/ejsvm_cheney "$SBC" > "$OUT/o$D/$1.cheney.rep$R.out" 2>&1
}

for D in 14 15; do
    mkdir -p "$OUT/o$D"
    sed "s/^var OLD_DEPTH = .*/var OLD_DEPTH = $D;/" benchmarks/ReadBinaryTree.js > "$OUT/sbc/ReadBinaryTree_o$D.js"
    SBC="$OUT/sbc/ReadBinaryTree_o$D.sbc"
    java -jar ../ejsc/newejsc.jar benchmarks/harness.js "$OUT/sbc/ReadBinaryTree_o$D.js" -O -o "$SBC" || exit 1

    for R in 1 2 3; do
        echo "old depth $D rep $R  $(date +%T)"
        run default ""
        run stallA "$CYCLES,$STALLS_TOTAL,$STALLS_MEM_ANY"
        run stallB "$STALLS_L1D_MISS,$STALLS_L2_MISS,$STALLS_L3_MISS"
    done
done
echo "done  $(date +%T)"
