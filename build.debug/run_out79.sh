#!/usr/bin/env bash
# run_out79.sh REPS — GiY vs Cheney after HC_TRANSIENT_FIX (both GCs put the transient flag on the moved map).
#   *_nogc = young 2 GB (almost no GC), *2048 = young 1.5 MB, *896 = young 0.5 MB (same setup as out50).
#   CD and ReadBinaryTree (out65/sbc/cur.sbc). PMU off, core 2, one run at a time.
cd "$(dirname "$0")" || exit 1
OUT=out79; REPS="${1:-2}"
for R in $(seq 1 "$REPS"); do
  for v in gF_nogc cF_nogc gF2048 cF2048 gF896 cF896; do
    EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v out65/sbc/cur.sbc > $OUT/RBT.$v.rep$R.out 2>&1
  done
  for v in gF_nogc cF_nogc gF2048 cF2048 gF896 cF896; do
    EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v benchmarks/CD.sbc > $OUT/CD.$v.rep$R.out 2>&1
    echo "rep $R CD $v $(date +%T)"
  done
done
