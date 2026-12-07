#!/bin/bash
# out36: CheneyGC (equal young 532.24KB)
# out37: FIFO GiYSBF, staging buffer, no tiny table (equal young 532.24KB)
# Runs the full benchmark suite (like run_benchmarks.sh) to natural completion.
# Output: build.debug/out36/ and build.debug/out37/
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
BUILD_DIR="$ROOT/build.debug"
BENCH_DIR="$BUILD_DIR/benchmarks"

benchmarks="Bounce List Sieve Queens Permute Storage Towers Mandelbrot Richards CD NBody Havlak"

run_all() {
  local name="$1"; local bin="$2"; local outdir="$3"
  mkdir -p "$outdir"
  echo "[$(date -Is)] start $name -> $outdir"
  for bench in $benchmarks; do
    echo "[$(date -Is)] $name: $bench"
    "$bin" "$BENCH_DIR/$bench.sbc" > "$outdir/$bench.out" 2>&1
    echo "[$(date -Is)] $name: $bench done"
  done
  echo "[$(date -Is)] DONE $name"
}

# --- out36: CheneyGC ---
OUT36="$BUILD_DIR/out36"
mkdir -p "$OUT36"
cat > "$OUT36/readme.md" <<'EOF'
# out36: CheneyGC, equal young 532.24 KB
- OPT_GC=cache_cheney, CACHE_SIZE_KB=896, CHENEY_LOCAL_PADDING_BYTES=122880
- Full benchmark suite run to natural completion (all iterations).
- Equal young comparison partner: out37 (FIFO GiYSBF, staging buffer, no table).
EOF
echo "=== build out36: CheneyGC ==="
( cd "$BUILD_DIR" && rm -f *.o ejsvm && \
  make OPT_GC=cache_cheney CACHE_SIZE_KB=896 CHENEY_LOCAL_PADDING_BYTES=122880 \
  -j"$(nproc)" ) > "$OUT36/build.log" 2>&1
[ -f "$BUILD_DIR/ejsvm" ] || { echo "BUILD FAILED out36"; tail -5 "$OUT36/build.log"; exit 1; }
cp "$BUILD_DIR/ejsvm" "$OUT36/ejsvm_cheney"
echo "=== out36 build OK ==="
"$OUT36/ejsvm_cheney" "$BENCH_DIR/Bounce.sbc" 2>&1 | grep -iE "Young after aux|mode=" | grep -vi "cache space" | head -3
run_all "out36_cheney" "$OUT36/ejsvm_cheney" "$OUT36"

# --- out37: FIFO GiYSBF, staging buffer, no table ---
OUT37="$BUILD_DIR/out37"
mkdir -p "$OUT37"
cat > "$OUT37/readme.md" <<'EOF'
# out37: FIFO GiYSBF, staging buffer (8KB), no tiny table, equal young 532.24 KB
- OPT_GC=giy, GIY_SB=true, GIY_WORKLIST_FIFO=1, GIYSB_TINY_DIRECT_STAGING=1
- GIYSB_TINY_BATCH=1, GIYSB_STAGING_BYTES=8192, GIYSB_TINY_OBJECT_MAX_BYTES=256
- CACHE_SIZE_KB=896, GIY_GC_STACK_BYTES=49152, GIY_LOCAL_PADDING_BYTES=65536
- GIY_FORCE_NT_COPY=1, GIY_RSET_READ_SLOT_AT_GC=true
- No tiny table (GIYSB_TINY_DIRECT_STAGING=1 drops the 64KB tiny table).
- Equal young: 532.24 KB (padding 65536 bytes, same as cheney 532.24 KB).
- Full benchmark suite run to natural completion (all iterations).
EOF
echo "=== build out37: FIFO GiYSBF staging-buffer no-table ==="
( cd "$BUILD_DIR" && rm -f *.o ejsvm && \
  make OPT_GC=giy GIY_SB=true GIYSB_TINY_BATCH=1 \
  GIY_WORKLIST_FIFO=1 GIYSB_TINY_DIRECT_STAGING=1 \
  GIYSB_STAGING_BYTES=8192 GIYSB_TINY_OBJECT_MAX_BYTES=256 \
  CACHE_SIZE_KB=896 GIY_GC_STACK_BYTES=49152 GIY_LOCAL_PADDING_BYTES=65536 \
  GIY_RSET_READ_SLOT_AT_GC=true GIY_FORCE_NT_COPY=1 \
  -j"$(nproc)" ) > "$OUT37/build.log" 2>&1
[ -f "$BUILD_DIR/ejsvm" ] || { echo "BUILD FAILED out37"; tail -5 "$OUT37/build.log"; exit 1; }
cp "$BUILD_DIR/ejsvm" "$OUT37/ejsvm_giysbf_fifo_staging"
echo "=== out37 build OK ==="
"$OUT37/ejsvm_giysbf_fifo_staging" "$BENCH_DIR/Bounce.sbc" 2>&1 | grep -iE "Young after aux|worklist=|tiny_policy" | grep -vi "cache space" | head -3
run_all "out37_giysbf_fifo_staging" "$OUT37/ejsvm_giysbf_fifo_staging" "$OUT37"

echo "=== ALL DONE: out36 (cheney) and out37 (FIFO GiYSBF staging) ==="
