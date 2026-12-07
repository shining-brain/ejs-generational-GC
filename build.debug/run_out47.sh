#!/usr/bin/env bash
#
# run_out47.sh — WHOLE-PROGRAM L2 measurement via external `perf stat`,
#                to derive the MUTATOR-side effect:
#                    mutator = whole-program (here) - GC-window (out46 .out)
#
# Mirrors run_out46.sh in form, but instead of building + running it:
#   * REUSES the L2 binaries produced by run_out46 (no build step), and
#   * wraps each run in external `perf stat` with the in-process GC-window PMU
#     DISABLED (EJS_DISABLE_GC_PMU=1), so the external counters do not multiplex
#     against the 3 in-process ones (only 4 general-purpose PMCs exist).
#   * ":u" (user-only) matches the built-in exclude_kernel=1, so that
#       mutator = whole (this run) - GC-window (out46)  is a valid subtraction.
#
# Usage:  ./run_out47.sh [OUTDIR]        # OUTDIR defaults to "out47"; single pass
#
set -u
cd "$(dirname "$0")" || exit 1              # always run from build.debug

OUT="${1:-out47}"
CORE=2
BENCH="Sieve NBody Mandelbrot CD Storage Havlak"
EVENTS="L2_LINES_IN.ALL:u,l2_rqsts.demand_data_rd_miss:u,instructions:u,cycles:u"

GIY=out46/ejsvm_giysbf                       # reuse out46's L2 binaries (no rebuild)
CHE=out46/ejsvm_cheney

# ---- sanity checks (fail early) ----
command -v perf >/dev/null 2>&1 || { echo "!! perf not found"; exit 1; }
for bin in "$GIY" "$CHE"; do
    [ -x "$bin" ] || { echo "!! missing binary: $bin  (run run_out46.sh first)"; exit 1; }
done
perf stat -x, -e L2_LINES_IN.ALL:u true >/dev/null 2>&1 \
    || { echo "!! external perf cannot open L2 event (perf_event_paranoid <= 1 ?)"; exit 1; }

mkdir -p "$OUT/giysbf" "$OUT/cheney"
cat > "$OUT/readme.md" <<EOF
# out47: whole-program L2 via external perf stat (single pass) — for mutator effect
- events: $EVENTS   (:u = user-only, matches built-in exclude_kernel=1)
- in-process GC-window PMU DISABLED (EJS_DISABLE_GC_PMU=1) to avoid PMU multiplexing
- binaries reused from out46 (ejsvm_giysbf / ejsvm_cheney), NOT rebuilt
- mutator = whole (this dir *.perf) - GC-window (out46 .out: L2_LINES_IN / L2_DEMAND_RD_MISS)
- taskset -c $CORE
EOF

run_suite() {   # $1 = subdir under \$OUT, $2 = binary
    local sub="$1" bin="$2"
    echo "=== run $sub  $(date +%T) ==="
    for b in $BENCH; do
        echo "  $sub $b  $(date +%T)"
        perf stat -x, -e "$EVENTS" -o "$OUT/$sub/$b.perf" \
            taskset -c "$CORE" env EJS_DISABLE_GC_PMU=1 "$bin" "benchmarks/$b.sbc" \
            > "$OUT/$sub/$b.out" 2>&1
    done
}

run_suite giysbf "$GIY"
run_suite cheney "$CHE"

echo "=== ALLDONE  $(date +%T) — perf CSVs in $OUT/{giysbf,cheney}/*.perf ==="
