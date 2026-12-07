#!/usr/bin/env bash
# run_out67.sh — survival rate of every AWFY benchmark (Cheney, 1 run each).
#   VM: Cheney (OPT_GC=cache_cheney CACHE_SIZE_KB=896), same Makefile as out50 but built with
#   -DSURVIVAL_PROF and without -pg. The binary is copied to $OUT/ejsvm_cheney_survival.
#   Survival is a property of the program and the young size, so one GC is enough.
#   Counts do not depend on timing, so the runs go in parallel.
# Usage: ./run_out67.sh [OUTDIR]
cd "$(dirname "$0")" || exit 1
OUT="${1:-out67}"
VM="$OUT/ejsvm_cheney_survival"
BENCH="Bounce CD DeltaBlue Havlak List Mandelbrot NBody Permute Queens Richards Sieve Storage Towers"

[ -x "$VM" ] || { echo "missing $VM"; exit 1; }
echo "=== start $(date +%T)"
for b in $BENCH; do echo "$b"; done |
    xargs -P 6 -I{} sh -c "$VM benchmarks/{}.sbc > $OUT/{}.out 2>&1; echo '  done {}' \$(date +%T)"
python3 survival.py "$OUT" > "$OUT/survival.md"
echo "=== ALLDONE $(date +%T)"
