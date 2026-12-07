#!/usr/bin/env bash
# run_out74.sh REPS — GIY_GC_FASTPATH on ReadBinaryTree (out65/sbc/cur.sbc). 896 KB, PMU off, core 2, one at a time.
cd "$(dirname "$0")" || exit 1
OUT=out74; REPS="${1:-5}"
for R in $(seq 1 "$REPS"); do for v in gbase gfast c896; do
    EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v out65/sbc/cur.sbc > $OUT/cur.$v.rep$R.out 2>&1
    EJS_PREFAULT_MB=4096 EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v out65/sbc/cur.sbc > $OUT/curpf.$v.rep$R.out 2>&1
done; done
