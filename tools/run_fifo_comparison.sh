#!/bin/bash

ROOT=$(pwd)
BUILD_DIR="$ROOT/build.debug"
BENCH_DIR="$ROOT/build.debug/benchmarks"
OUT_BASE="$ROOT/out31_fifo_direct_nt_comparison_$(date +%Y%m%d_%H%M%S)"

# Common settings
CACHE_SIZE_KB=896
GIY_GC_STACK_BYTES=49152
GIY_FT_SLOT_SET_BYTES=32768
GIY_NT_COPY_BITS=256
TINY_MAX=256

# Aux sizes
# Staging version: 48 (stack) + 32 (FT) + 64 (table) + 8 (staging) = 152 KB
# Direct NT version: 48 (stack) + 32 (FT) = 80 KB. Need 72 KB padding.
# Cheney version: 32 (FT) = 32 KB. Need 120 KB padding.

mkdir -p "$OUT_BASE"

BENCHMARKS=(
  Richards
  CD
)

run_config() {
  local name="$1"
  local make_args="$2"
  local out_dir="$OUT_BASE/$name"
  mkdir -p "$out_dir"

  echo "=== Building $name ==="
  (cd "$BUILD_DIR" && rm -f *.o ejsvm && make $make_args -j$(nproc)) > "$out_dir/build.log" 2>&1
  if [ ! -f "$BUILD_DIR/ejsvm" ]; then
    echo "Build failed for $name (no ejsvm produced)"
    return
  fi

  for bench in "${BENCHMARKS[@]}"; do
    echo "--- Running $bench ($name) ---"
    ./build.debug/ejsvm "$BENCH_DIR/$bench.sbc" > "$out_dir/$bench.out" 2>&1
  done
}

# 1. CheneyGC (Equal Young)
run_config "cheney_equal" "OPT_GC=cache_cheney CACHE_SIZE_KB=$CACHE_SIZE_KB CHENEY_LOCAL_PADDING_BYTES=122880"

# 2. GiYSBF Staging (LIFO, Table)
# Note: GIYSBF_STAGING sets GIYSB_TINY_BATCH=1, GIY_WORKLIST_FIFO=1, GIYSB_TINY_DIRECT_STAGING=1
# Wait, I want the TABLE version (LIFO) for the current "GiYSBF".
# Looking at GiY.cc: GIYSBF_STAGING is FIFO Direct Staging.
# The "Table" version is LIFO.
run_config "giysbf_staging_table" "OPT_GC=giy GIY_SB=true GIYSB_TINY_BATCH=1 GIY_WORKLIST_FIFO=0 GIYSB_TINY_DIRECT_STAGING=0 GIYSB_TINY_TABLE_BYTES=65536 GIYSB_STAGING_BYTES=8192 GIYSB_TINY_OBJECT_MAX_BYTES=$TINY_MAX CACHE_SIZE_KB=$CACHE_SIZE_KB GIY_GC_STACK_BYTES=$GIY_GC_STACK_BYTES GIY_FT_SLOT_SET_BYTES=$GIY_FT_SLOT_SET_BYTES GIY_FORCE_NT_COPY=1"

# 3. GiYSBF FIFO Direct NT (New)
run_config "giysbf_fifo_direct_nt" "OPT_GC=giy GIY_SB=true GIYSB_TINY_BATCH=1 GIY_WORKLIST_FIFO=1 GIYSB_TINY_DIRECT_NT=1 GIYSB_TINY_OBJECT_MAX_BYTES=$TINY_MAX CACHE_SIZE_KB=$CACHE_SIZE_KB GIY_GC_STACK_BYTES=$GIY_GC_STACK_BYTES GIY_FT_SLOT_SET_BYTES=$GIY_FT_SLOT_SET_BYTES GIY_LOCAL_PADDING_BYTES=73728 GIY_FORCE_NT_COPY=1"

# Summarize results
python3 tools/summarize_benchmarks.py "$OUT_BASE" > "$OUT_BASE/summary.txt"
cat "$OUT_BASE/summary.txt"
