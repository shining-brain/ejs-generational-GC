#!/usr/bin/env bash
#
# run_out46.sh — build GiYSBF and Cheney, run the benchmark suite on both,
#                and collect their output (GC time + L2 PMU stats).
#
# Usage:
#   ./run_out46.sh [OUTDIR]        # OUTDIR defaults to "out46"
#
# Prerequisites (already set up in this tree, listed here for reproducibility):
#   * Run from the build.debug directory (it holds the Makefile + benchmarks/*.sbc).
#   * gsed is missing on this box, so every make gets SED=sed (GNU sed).
#   * For an *equal young region* (532.24 KB) the Cheney build needs
#       build.debug/Makefile:  -DCHENEY_LOCAL_PADDING_BYTES=122880
#     (GiYSBF uses GIY_LOCAL_PADDING_BYTES=65536 below to reach the same size).
#   * PMU (L2 counters) needs  /proc/sys/kernel/perf_event_paranoid <= 1.
#   * taskset -c 2 pins each run to core 2 for stable PMU counts.
#
set -u
cd "$(dirname "$0")" || exit 1              # always run from build.debug

OUT="${1:-out46}"
CORE=2                                       # core to pin runs to
BENCH="Sieve NBody Mandelbrot CD Storage Havlak"

# GiYSBF (OPT_GC=giy) configuration — matches out41 (AS_UPDATE=true, FIFO staging).
GIYFLAGS="OPT_GC=giy GIY_SB=true GIYSB_TINY_BATCH=1 GIY_WORKLIST_FIFO=1 \
GIYSB_TINY_DIRECT_STAGING=1 GIYSB_STAGING_BYTES=8192 GIYSB_TINY_OBJECT_MAX_BYTES=256 \
CACHE_SIZE_KB=896 GIY_GC_STACK_BYTES=49152 GIY_LOCAL_PADDING_BYTES=65536 \
GIY_RSET_READ_SLOT_AT_GC=true GIY_FORCE_NT_COPY=1 GIY_AS_UPDATE=true"

# Cheney (OPT_GC=cache_cheney) configuration — matches out36.
CHEFLAGS="OPT_GC=cache_cheney CACHE_SIZE_KB=896"

mkdir -p "$OUT/giysbf" "$OUT/cheney"

build() {   # $1 = human name, rest = make flags
    local name="$1"; shift
    echo "=== build $name  $(date +%T) ==="
    make clean SED=sed          >/dev/null 2>&1
    make ejsvm SED=sed "$@"     > "/tmp/${OUT##*/}_${name}_build.log" 2>&1
    if [ ! -x ejsvm ]; then
        echo "!! $name BUILD FAILED — see /tmp/${OUT##*/}_${name}_build.log"
        tail -15 "/tmp/${OUT##*/}_${name}_build.log"
        exit 1
    fi
}

run_suite() {   # $1 = subdir under $OUT
    local sub="$1"
    echo "=== run $sub  $(date +%T) ==="
    for b in $BENCH; do
        echo "  $sub $b  $(date +%T)"
        taskset -c "$CORE" ./ejsvm "benchmarks/$b.sbc" > "$OUT/$sub/$b.out" 2>&1
    done
}

# --- GiYSBF ---
build giysbf $GIYFLAGS
cp ejsvm "$OUT/ejsvm_giysbf"
run_suite giysbf

# --- Cheney ---
build cheney $CHEFLAGS
cp ejsvm "$OUT/ejsvm_cheney"
run_suite cheney

echo "=== ALLDONE  $(date +%T) — results in $OUT/{giysbf,cheney}/ ==="
