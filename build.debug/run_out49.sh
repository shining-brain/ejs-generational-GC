#!/usr/bin/env bash
# run_out49.sh — repeat the 6-benchmark suite N times (both configs) to get
# median + variance of the whole/gc/mutator L2 metrics.
# Reuses the snapshot-PMU binaries from out48 (no rebuild).
set -u
cd "$(dirname "$0")" || exit 1
OUT="${1:-out49}"
REPS="${2:-5}"
CORE=2
BENCH="Sieve NBody Mandelbrot CD Storage Havlak"
GIY=out48/ejsvm_giysbf
CHE=out48/ejsvm_cheney
for bin in "$GIY" "$CHE"; do [ -x "$bin" ] || { echo "!! missing $bin"; exit 1; }; done
mkdir -p "$OUT/giysbf" "$OUT/cheney"
cat > "$OUT/readme.md" <<EOF
# out49: $REPS reps of 6-benchmark suite, both configs, snapshot PMU (whole/gc/mutator).
# binaries reused from out48. files: <cfg>/<bench>.rep<N>.out
EOF
echo "=== out49 start $(date +%T)  REPS=$REPS ==="
for r in $(seq 1 "$REPS"); do
  for b in $BENCH; do
    echo "  rep$r $b giysbf $(date +%T)"; taskset -c "$CORE" "$GIY" "benchmarks/$b.sbc" > "$OUT/giysbf/$b.rep$r.out" 2>&1
    echo "  rep$r $b cheney $(date +%T)"; taskset -c "$CORE" "$CHE" "benchmarks/$b.sbc" > "$OUT/cheney/$b.rep$r.out" 2>&1
  done
  echo "--- rep$r done $(date +%T) ---"
done
echo "=== ALLDONE $(date +%T) ==="
