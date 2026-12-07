#!/usr/bin/env bash
# run_out54.sh — stall-cycle (Top-Down) + L3 metrics, whole/gc/mutator, on the
#   FORMAL out50 binaries (unmodified). pmu_remap.so swaps the 3 raw events the
#   VM opens, so the VM's own whole/gc/mutator split is reused as-is.
#
# Usage:  ./run_out54.sh [OUTDIR] [REPS]      # OUTDIR=out54, REPS=1 by default
#
# Passes (VM label slot0 / slot1 / slot2 -> real event):
#   stallA: cpu_clk_unhalted.thread / cycle_activity.stalls_total / cycle_activity.stalls_mem_any
#   stallB: cycle_activity.stalls_l1d_miss / .stalls_l2_miss / .stalls_l3_miss
#   l3A:    ocr.all_data_rd.l3_miss.any_snoop / ocr.all_data_rd.l3_hit.any_snoop / longest_lat_cache.miss
#   l3B:    l2_lines_out.non_silent (≈L3 lines in) / longest_lat_cache.reference / mem_load_retired.l3_miss
# All events :u (the VM sets exclude_kernel). ~3.5 h per pass for both configs.
set -u
cd "$(dirname "$0")" || exit 1
OUT="${1:-out54}"
REPS="${2:-1}"
CORE=2
BENCH="Bounce CD DeltaBlue Havlak List Mandelbrot NBody Permute Queens Richards Sieve Storage Towers"
GIY=out50/ejsvm_giysbf
CHE=out50/ejsvm_cheney
SHIM="$PWD/pmu_remap.so"

declare -A MAP=(
    # [stallA]="3c,40004a3,140014a3"
    # [stallB]="c000ca3,50005a3,60006a3"
    [l3A]="1b7:3fbc000491,1bb:3f803c0491,412e"
    [l3B]="2f2,4f2e,20d1"
)
PASSES="stallA stallB l3A l3B"

for f in "$GIY" "$CHE" "$SHIM"; do
    [ -e "$f" ] || { echo "!! missing: $f"; exit 1; }
done
for p in $PASSES; do mkdir -p "$OUT/$p/giysbf" "$OUT/$p/cheney"; done
cat > "$OUT/readme.md" <<EOF
# $OUT: Top-Down stall cycles + L3 metrics, whole/gc/mutator, all 13 benchmarks, $REPS rep(s).
# Formal out50 binaries (born-big off), unmodified; LD_PRELOAD=pmu_remap.so remaps the VM's 3 raw
# events. In each .out the VM still prints the OLD labels — map by slot:
#   label L2_LINES_IN.ALL = slot0, L2_RFO_MISS(write) = slot1, L2_DEMAND_RD_MISS = slot2
#   stallA: slot0 cycles(cpu_clk_unhalted.thread) | slot1 cycle_activity.stalls_total | slot2 cycle_activity.stalls_mem_any
#   stallB: slot0 cycle_activity.stalls_l1d_miss | slot1 cycle_activity.stalls_l2_miss | slot2 cycle_activity.stalls_l3_miss
#   l3A:    slot0 ocr.all_data_rd.l3_miss.any_snoop | slot1 ocr.all_data_rd.l3_hit.any_snoop | slot2 longest_lat_cache.miss
#   l3B:    slot0 l2_lines_out.non_silent (~L3 lines in) | slot1 longest_lat_cache.reference | slot2 mem_load_retired.l3_miss
# taskset -c $CORE ; user-mode only ; pass is the outermost loop.
EOF

echo "=== run_out54 start $(date +%T)  OUT=$OUT REPS=$REPS ==="
for r in $(seq 1 "$REPS"); do
    for p in $PASSES; do
        for b in $BENCH; do
            echo "  rep$r $p $b  $(date +%T)"
            taskset -c "$CORE" env LD_PRELOAD="$SHIM" EJS_PMU_REMAP="${MAP[$p]}" \
                "$GIY" "benchmarks/$b.sbc" > "$OUT/$p/giysbf/$b.rep$r.out" 2>&1
            taskset -c "$CORE" env LD_PRELOAD="$SHIM" EJS_PMU_REMAP="${MAP[$p]}" \
                "$CHE" "benchmarks/$b.sbc" > "$OUT/$p/cheney/$b.rep$r.out" 2>&1
        done
        echo "--- rep$r $p done $(date +%T) ---"
    done
done
echo "=== ALLDONE $(date +%T) ==="
