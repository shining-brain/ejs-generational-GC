#!/usr/bin/env bash
# run_final.sh — FINAL run: all benchmarks, N reps, both configs.
#   Reuses the born-big-off binaries built into out50 (GC counts already equal).
#   cache pass (PMU ON):  <OUT>/cache/{giysbf,cheney}/<b>.rep<N>.out  -> whole/gc/mutator L2 misses
#   time  pass (PMU OFF): <OUT>/time/{giysbf,cheney}/<b>.rep<N>.out   -> clean GC/mutator/end-to-end time
#
# Usage:  ./run_final.sh [OUTDIR] [REPS]      # OUTDIR=out_final, REPS=5 by default
#
# WARNING: all 13 benchmarks x 2 configs x 2 passes x REPS runs. With REPS=5 this is
# ~36 hours (Richards ~29 min and Permute ~13 min per run dominate). Rep is the
# OUTERMOST loop, so after rep 1 you already have one full set of everything.
set -u
cd "$(dirname "$0")" || exit 1
OUT="${1:-out_final}"
REPS="${2:-5}"
CORE=2
BENCH="Bounce CD DeltaBlue Havlak List Mandelbrot NBody Permute Queens Richards Sieve Storage Towers"
GIY=out50/ejsvm_giysbf
CHE=out50/ejsvm_cheney

for b in "$GIY" "$CHE"; do
    [ -x "$b" ] || { echo "!! missing binary: $b  (run run_out46.sh out50 first)"; exit 1; }
done
mkdir -p "$OUT/cache/giysbf" "$OUT/cache/cheney" "$OUT/time/giysbf" "$OUT/time/cheney"
cat > "$OUT/readme.md" <<EOF
# $OUT: all 13 benchmarks, $REPS reps, born-big off (ALLOC_SITE_CACHE disabled), reuse out50 binaries.
#   cache/ = PMU ON  -> L2 whole/gc/mutator misses (L2_DEMAND_RD_MISS, L2_LINES_IN.ALL)
#   time/  = PMU OFF (EJS_DISABLE_GC_PMU=1) -> clean Total / Business(mutator) / GC time
#   taskset -c $CORE ; GC counts are identical between the two configs.
EOF

echo "=== run_final start $(date +%T)  OUT=$OUT REPS=$REPS ==="
for r in $(seq 1 "$REPS"); do
    for b in $BENCH; do
        echo "  rep$r $b  cache  $(date +%T)"
        taskset -c "$CORE"                        "$GIY" "benchmarks/$b.sbc" > "$OUT/cache/giysbf/$b.rep$r.out" 2>&1
        taskset -c "$CORE"                        "$CHE" "benchmarks/$b.sbc" > "$OUT/cache/cheney/$b.rep$r.out" 2>&1
        echo "  rep$r $b  time   $(date +%T)"
        taskset -c "$CORE" env EJS_DISABLE_GC_PMU=1 "$GIY" "benchmarks/$b.sbc" > "$OUT/time/giysbf/$b.rep$r.out" 2>&1
        taskset -c "$CORE" env EJS_DISABLE_GC_PMU=1 "$CHE" "benchmarks/$b.sbc" > "$OUT/time/cheney/$b.rep$r.out" 2>&1
    done
    echo "--- rep$r done $(date +%T) ---"
done
echo "=== ALLDONE $(date +%T) ==="
