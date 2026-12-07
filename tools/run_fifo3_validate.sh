#!/bin/bash
# Quick validation: build the 3 configs with -O2, print young-after-aux + worklist/tiny policy,
# and smoke-run Bounce (fast) to confirm correctness. Does NOT run the full suite.
set -u
ROOT=$(cd "$(dirname "$0")/.." && pwd)
BUILD_DIR="$ROOT/build.debug"
BENCH_DIR="$BUILD_DIR/benchmarks"
OUT="$ROOT/out32_fifo3_validate_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$OUT"

CACHE_SIZE_KB=896
GIY_GC_STACK_BYTES=49152
GIY_FT_SLOT_SET_BYTES=32768
TINY_MAX=256
# NOTE: do NOT pass CPPFLAGS= on the make line. build.debug/Makefile already sets
# CPPFLAGS = -O2 -DNDEBUG ...; overriding it wipes -O2 and the include paths and
# breaks codegen (types-handcraft.h not found). Config flows through make variables,
# which common.mk turns into CPPFLAGS += -D... (appended to the -O2 base).

declare -A CFG
CFG[cheney_equal]="OPT_GC=cache_cheney CACHE_SIZE_KB=$CACHE_SIZE_KB CHENEY_LOCAL_PADDING_BYTES=122880"
CFG[giysbf_lifo_table]="OPT_GC=giy GIY_SB=true GIYSB_TINY_BATCH=1 GIY_WORKLIST_FIFO=0 GIYSB_TINY_DIRECT_STAGING=0 GIYSB_TINY_TABLE_BYTES=65536 GIYSB_STAGING_BYTES=8192 GIYSB_TINY_OBJECT_MAX_BYTES=$TINY_MAX CACHE_SIZE_KB=$CACHE_SIZE_KB GIY_GC_STACK_BYTES=$GIY_GC_STACK_BYTES GIY_FT_SLOT_SET_BYTES=$GIY_FT_SLOT_SET_BYTES GIY_FORCE_NT_COPY=1"
CFG[giysbf_fifo_direct_nt]="OPT_GC=giy GIY_SB=true GIYSB_TINY_BATCH=1 GIY_WORKLIST_FIFO=1 GIYSB_TINY_DIRECT_NT=1 GIYSB_TINY_OBJECT_MAX_BYTES=$TINY_MAX CACHE_SIZE_KB=$CACHE_SIZE_KB GIY_GC_STACK_BYTES=$GIY_GC_STACK_BYTES GIY_FT_SLOT_SET_BYTES=$GIY_FT_SLOT_SET_BYTES GIY_LOCAL_PADDING_BYTES=73728 GIY_FORCE_NT_COPY=1"

for name in cheney_equal giysbf_lifo_table giysbf_fifo_direct_nt; do
  d="$OUT/$name"; mkdir -p "$d"
  echo "=== build $name ==="
  ( cd "$BUILD_DIR" && rm -f *.o ejsvm && make ${CFG[$name]} -j"$(nproc)" ) > "$d/build.log" 2>&1
  if [ ! -f "$BUILD_DIR/ejsvm" ]; then echo "  BUILD FAILED ($name) -> see $d/build.log"; tail -3 "$d/build.log"; continue; fi
  cp "$BUILD_DIR/ejsvm" "$d/ejsvm_$name"
  echo "--- init_info / young ($name) ---"
  "$d/ejsvm_$name" "$BENCH_DIR/Bounce.sbc" > "$d/Bounce.out" 2>&1
  echo "  smoke Bounce exit=$?"
  grep -iE "work area|young|Young|usable|total_size|worklist=|tiny_policy|cache_space.end" "$d/Bounce.out" | grep -vi "Cache space full" | head -8
  grep -iE "Bounce: .*runtime" "$d/Bounce.out" | head -1
done
echo "VALIDATE_DONE OUT=$OUT"
