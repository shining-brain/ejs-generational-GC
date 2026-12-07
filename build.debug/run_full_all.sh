#!/usr/bin/env bash
# run_full_all.sh — ALL benchmarks, both configs (born-big off, reuse out50 binaries).
#   Pass 1 (out51): PMU ON  -> whole/gc/mutator cache misses
#   Pass 2 (out52): PMU OFF (EJS_DISABLE_GC_PMU=1) -> clean GC/mutator/end-to-end time
set -u
cd "$(dirname "$0")" || exit 1
CORE=2
BENCH="Bounce CD DeltaBlue Havlak List Mandelbrot NBody Permute Queens Richards Sieve Storage Towers"
GIY=out50/ejsvm_giysbf; CHE=out50/ejsvm_cheney
for b in "$GIY" "$CHE"; do [ -x "$b" ] || { echo "!! missing $b"; exit 1; }; done
mkdir -p out51/giysbf out51/cheney out52/giysbf out52/cheney
echo "# out51: all benchmarks, born-big off, PMU ON (cache whole/gc/mutator)" > out51/readme.md
echo "# out52: all benchmarks, born-big off, PMU OFF (clean GC/mutator/end-to-end time)" > out52/readme.md

echo "===== PASS 1: cache (PMU on) -> out51  $(date +%T) ====="
for b in $BENCH; do
  echo "  [c] $b giysbf $(date +%T)"; taskset -c $CORE $GIY benchmarks/$b.sbc > out51/giysbf/$b.out 2>&1
  echo "  [c] $b cheney $(date +%T)"; taskset -c $CORE $CHE benchmarks/$b.sbc > out51/cheney/$b.out 2>&1
done
echo "===== PASS 2: clean time (PMU off) -> out52  $(date +%T) ====="
for b in $BENCH; do
  echo "  [t] $b giysbf $(date +%T)"; taskset -c $CORE env EJS_DISABLE_GC_PMU=1 $GIY benchmarks/$b.sbc > out52/giysbf/$b.out 2>&1
  echo "  [t] $b cheney $(date +%T)"; taskset -c $CORE env EJS_DISABLE_GC_PMU=1 $CHE benchmarks/$b.sbc > out52/cheney/$b.out 2>&1
done
echo "===== ALLDONE $(date +%T) ====="
