#!/bin/bash
# 3-way per-iteration runtime sweep using pre-built equal-young binaries.
# Captures the FIRST "runtime:" line per benchmark (per-iteration mutator+GC time),
# pinned to one core, serial, to avoid the 100-iteration full profiling cost.
set -u
ROOT=$(cd "$(dirname "$0")/.." && pwd)
BENCH_DIR="$ROOT/build.debug/benchmarks"
VAL="${1:?usage: run_fifo3_sweep.sh <out32_validate_dir>}"
OUT="$ROOT/out33_fifo3_sweep_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$OUT"
PER_TIMEOUT="${PER_TIMEOUT:-150}"

CONFIGS=(cheney_equal giysbf_lifo_table giysbf_fifo_direct_nt)
BENCHMARKS=(Bounce CD DeltaBlue Havlak List Mandelbrot NBody Permute Queens Richards Sieve Storage Towers)

PIN=""; command -v taskset >/dev/null 2>&1 && PIN="taskset -c 0"

printf "%-12s" "benchmark" > "$OUT/table.txt"
for c in "${CONFIGS[@]}"; do printf " %22s" "$c" >> "$OUT/table.txt"; done
echo >> "$OUT/table.txt"

for b in "${BENCHMARKS[@]}"; do
  printf "%-12s" "$b" >> "$OUT/table.txt"
  for c in "${CONFIGS[@]}"; do
    bin="$VAL/$c/ejsvm_$c"
    rt=$(timeout "$PER_TIMEOUT" $PIN stdbuf -oL "$bin" "$BENCH_DIR/$b.sbc" 2>&1 \
          | grep -m1 -i "runtime" | grep -oE "[0-9]+us" | head -1)
    [ -z "$rt" ] && rt="TIMEOUT/none"
    printf " %22s" "$rt" >> "$OUT/table.txt"
    echo "[$(date +%H:%M:%S)] $b $c -> $rt"
  done
  echo >> "$OUT/table.txt"
done
echo "SWEEP_DONE OUT=$OUT"
cat "$OUT/table.txt"
