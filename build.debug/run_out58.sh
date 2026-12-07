#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1
OUT="${1:-out58}"
mkdir -p "$OUT/sbc"

CYCLES=3c
STALLS_TOTAL=40004a3
STALLS_MEM_ANY=140014a3
STALLS_L1D_MISS=c000ca3
STALLS_L2_MISS=50005a3
STALLS_L3_MISS=60006a3

run() {
    taskset -c 2 env LD_PRELOAD="$PWD/pmu_remap.so" EJS_PMU_REMAP="$2" out50/ejsvm_giysbf "$SBC" > "$OUT/d$D/$1.giysbf.out" 2>&1
    taskset -c 2 env LD_PRELOAD="$PWD/pmu_remap.so" EJS_PMU_REMAP="$2" out50/ejsvm_cheney "$SBC" > "$OUT/d$D/$1.cheney.out" 2>&1
}

for D in $(seq 5 22); do
    echo "depth $D  $(date +%T)"
    mkdir -p "$OUT/d$D"
    sed "s/^var DEPTH = .*/var DEPTH = $D;/" benchmarks/BinaryTree.js > "$OUT/sbc/BinaryTree_d$D.js"
    SBC="$OUT/sbc/BinaryTree_d$D.sbc"
    java -jar ../ejsc/newejsc.jar benchmarks/harness.js "$OUT/sbc/BinaryTree_d$D.js" -O -o "$SBC" || exit 1

    run default ""
    run stallA "$CYCLES,$STALLS_TOTAL,$STALLS_MEM_ANY"
    run stallB "$STALLS_L1D_MISS,$STALLS_L2_MISS,$STALLS_L3_MISS"
done
echo "done  $(date +%T)"
