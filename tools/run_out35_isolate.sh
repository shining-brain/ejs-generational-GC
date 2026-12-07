#!/bin/bash
# out35: isolate the cause of FIFO-direct-NT's slowdown on tiny-heavy benchmarks.
# Build FIFO + staging-buffer (no table) at EQUAL young, run tiny-heavy + control benchmarks.
# Compare to out34 cheney / fifo_direct_nt numbers.
#   - direct_nt   = FIFO, per-object NT, no buffer
#   - direct_stg  = FIFO, batched NT via 8KB staging buffer, no table  (SAME BFS layout)
# If direct_stg recovers most of the loss -> cause = lost NT write-combining (GC tiny path).
# If direct_stg still slow -> cause = BFS mutator locality.
set -u
ROOT=$(cd "$(dirname "$0")/.." && pwd)
BUILD_DIR="$ROOT/build.debug"
BENCH_DIR="$BUILD_DIR/benchmarks"
OUT="$BUILD_DIR/out35_fifo_staging_isolation"
mkdir -p "$OUT"
PER_TIMEOUT="${PER_TIMEOUT:-150}"
PIN=""; command -v taskset >/dev/null 2>&1 && PIN="taskset -c 0"

echo "=== build giysbf_fifo_direct_staging (FIFO + 8KB staging buffer, no table, equal young) ==="
( cd "$BUILD_DIR" && rm -f *.o ejsvm && make OPT_GC=giy GIY_SB=true GIYSB_TINY_BATCH=1 \
    GIY_WORKLIST_FIFO=1 GIYSB_TINY_DIRECT_STAGING=1 GIYSB_STAGING_BYTES=8192 \
    GIYSB_TINY_OBJECT_MAX_BYTES=256 CACHE_SIZE_KB=896 GIY_GC_STACK_BYTES=49152 \
    GIY_LOCAL_PADDING_BYTES=65536 GIY_FORCE_NT_COPY=1 -j"$(nproc)" ) > "$OUT/build.log" 2>&1
[ -f "$BUILD_DIR/ejsvm" ] || { echo "BUILD FAILED"; tail -4 "$OUT/build.log"; exit 1; }
cp "$BUILD_DIR/ejsvm" "$OUT/ejsvm_giysbf_fifo_direct_staging"

echo "--- young check (direct_staging) ---"
"$OUT/ejsvm_giysbf_fifo_direct_staging" "$BENCH_DIR/Bounce.sbc" 2>&1 | grep -iE "Young after aux|worklist=|tiny_policy" | grep -vi "cache space full" | head -3

echo "--- runtimes (direct_staging) ---"
for b in Storage List Havlak CD NBody Richards; do
  rt=$(timeout "$PER_TIMEOUT" $PIN stdbuf -oL "$OUT/ejsvm_giysbf_fifo_direct_staging" "$BENCH_DIR/$b.sbc" 2>&1 \
        | grep -m1 -i runtime | grep -oE "[0-9]+us")
  echo "$b direct_staging -> ${rt:-none}"
done | tee "$OUT/table.txt"
echo "OUT35_DONE"
