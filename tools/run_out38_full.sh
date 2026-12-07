#!/bin/bash
# out38: LIFO GiYSBF, staging buffer (8KB) + tiny table (64KB), equal young 532.24KB
# 对比对象: out37 (FIFO GiYSBF, staging buffer, 无 table, 同等 young)
# 用与 run_benchmarks.sh 一致的方式跑满所有迭代到自然退出
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
BENCH_DIR="$ROOT/build.debug/benchmarks"
OUT="$ROOT/build.debug/out38"
BIN="$OUT/ejsvm_giysbf_lifo_table"

[ -f "$BIN" ] || { echo "ERROR: $BIN not found. Run build first."; exit 1; }

benchmarks="Bounce List Sieve Queens Permute Storage Towers Mandelbrot Richards CD NBody Havlak"

cat > "$OUT/readme.md" <<'EOF'
# out38: LIFO GiYSBF, staging buffer + tiny table (当前设计)
- OPT_GC=giy, GIY_SB=true, GIY_WORKLIST_FIFO=0, GIYSB_TINY_DIRECT_STAGING=0
- GIYSB_TINY_BATCH=1, GIYSB_STAGING_BYTES=8192, GIYSB_TINY_TABLE_BYTES=65536
- GIYSB_TINY_OBJECT_MAX_BYTES=256, CACHE_SIZE_KB=896, GIY_GC_STACK_BYTES=49152
- GIY_FORCE_NT_COPY=1, GIY_RSET_READ_SLOT_AT_GC=true
- Young after aux: 532.24 KB (aux=152KB: stack48+FT32+staging8+table64)
- 对比: out37 (FIFO GiYSBF, 无table, young 同样 532.24KB)
- 全量迭代跑满，程序自然退出，-O2 -DNDEBUG
EOF

echo "[$(date -Is)] start out38 LIFO+table -> $OUT"
for bench in $benchmarks; do
    echo "[$(date -Is)] $bench"
    "$BIN" "$BENCH_DIR/$bench.sbc" > "$OUT/$bench.out" 2>&1
    echo "[$(date -Is)] $bench done"
done
echo "[$(date -Is)] ALL DONE out38"
