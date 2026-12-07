#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1
OUT="${1:-out63}"
mkdir -p "$OUT"

CYCLES=3c
STALLS_TOTAL=40004a3
STALLS_MEM_ANY=140014a3
STALLS_L1D_MISS=c000ca3
STALLS_L2_MISS=50005a3
STALLS_L3_MISS=60006a3

java -jar ../ejsc/newejsc.jar benchmarks/harness.js benchmarks/ReadBinaryTree.js -O -o benchmarks/ReadBinaryTree.sbc || exit 1

taskset -c 2 out50/ejsvm_giysbf benchmarks/ReadBinaryTree.sbc > "$OUT/giysbf.out" 2>&1
taskset -c 2 out50/ejsvm_cheney benchmarks/ReadBinaryTree.sbc > "$OUT/cheney.out" 2>&1

run() {
    taskset -c 2 env LD_PRELOAD="$PWD/pmu_remap.so" EJS_PMU_REMAP="$2" out50/ejsvm_giysbf benchmarks/ReadBinaryTree.sbc > "$OUT/$1.giysbf.out" 2>&1
    taskset -c 2 env LD_PRELOAD="$PWD/pmu_remap.so" EJS_PMU_REMAP="$2" out50/ejsvm_cheney benchmarks/ReadBinaryTree.sbc > "$OUT/$1.cheney.out" 2>&1
}
run stallA "$CYCLES,$STALLS_TOTAL,$STALLS_MEM_ANY"
run stallB "$STALLS_L1D_MISS,$STALLS_L2_MISS,$STALLS_L3_MISS"

python3 summarize.py "$OUT" > "$OUT/tables.md"
