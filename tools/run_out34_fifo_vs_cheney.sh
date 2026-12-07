#!/bin/bash
# out34: FIFO GiYSBF (direct-NT, no staging buffer) vs CheneyGC, EQUAL young (532.24 KB).
# Reuses the -O2 equal-young binaries built by run_fifo3_validate.sh (out32).
# Captures per-iteration runtime (first "runtime:" line), pinned to one core, serial.
set -u
ROOT=$(cd "$(dirname "$0")/.." && pwd)
BENCH_DIR="$ROOT/build.debug/benchmarks"
VAL="${1:?usage: <out32_validate_dir>}"
OUT="$ROOT/build.debug/out34_fifo_direct_nt_vs_cheney"
mkdir -p "$OUT"
PER_TIMEOUT="${PER_TIMEOUT:-150}"

# config_name -> binary path
declare -A BIN
BIN[cheney_equal]="$VAL/cheney_equal/ejsvm_cheney_equal"
BIN[giysbf_fifo_direct_nt]="$VAL/giysbf_fifo_direct_nt/ejsvm_giysbf_fifo_direct_nt"
CONFIGS=(cheney_equal giysbf_fifo_direct_nt)
BENCHMARKS=(Bounce CD DeltaBlue Havlak List Mandelbrot NBody Permute Queens Richards Sieve Storage Towers)

PIN=""; command -v taskset >/dev/null 2>&1 && PIN="taskset -c 0"

cat > "$OUT/readme.md" <<EOF
# out34: FIFO GiYSBF (direct-NT, no staging buffer) vs CheneyGC

- Equal young region: 532.24 KB for both (verified in out32 validate).
- cheney_equal: OPT_GC=cache_cheney, CHENEY_LOCAL_PADDING_BYTES=122880.
- giysbf_fifo_direct_nt: OPT_GC=giy, GIY_WORKLIST_FIFO=1, GIYSB_TINY_DIRECT_NT=1,
  no tiny table, no staging buffer, GIY_LOCAL_PADDING_BYTES=73728, GIY_FORCE_NT_COPY=1.
- Both -O2 -DNDEBUG, taskset -c 0, tiny_max=256, CACHE_SIZE_KB=896.
- Metric: per-iteration runtime (program-reported "runtime:" first iteration).
EOF

printf "%-12s %16s %22s %10s\n" "benchmark" "cheney(us)" "fifo_direct_nt(us)" "dNT/cheney" | tee "$OUT/table.txt"
for b in "${BENCHMARKS[@]}"; do
  declare -A v
  for c in "${CONFIGS[@]}"; do
    rt=$(timeout "$PER_TIMEOUT" $PIN stdbuf -oL "${BIN[$c]}" "$BENCH_DIR/$b.sbc" 2>&1 \
          | grep -m1 -i "runtime" | grep -oE "[0-9]+us" | grep -oE "[0-9]+" | head -1)
    [ -z "$rt" ] && rt=0
    v[$c]=$rt
  done
  ch=${v[cheney_equal]}; nt=${v[giysbf_fifo_direct_nt]}
  ratio="n/a"; [ "$ch" -gt 0 ] 2>/dev/null && ratio=$(awk "BEGIN{printf \"%.3f\", $nt/$ch}")
  printf "%-12s %16s %22s %10s\n" "$b" "$ch" "$nt" "$ratio" | tee -a "$OUT/table.txt"
done
echo "OUT34_DONE OUT=$OUT"
