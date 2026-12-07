#!/usr/bin/env bash
# run_out73.sh REPS — real benchmarks with a bigger young space. No -pg, PMU off, one run at a time on core 2.
# Young: g896/c896 = 532 KB, 2048 = 1540 KB, 4096 = 3332 KB, 8192 = 6916 KB (same for both GCs).
cd "$(dirname "$0")" || exit 1
OUT=out73; REPS="${1:-2}"
for R in $(seq 1 "$REPS"); do
    for b in DeltaBlue Sieve CD Storage Havlak; do for k in 896 2048 4096 8192; do
        for v in g c; do
            EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v$k benchmarks/$b.sbc > "$OUT/$b.$v$k.rep$R.out" 2>&1
        done
        echo "rep $R $b $k done $(date +%T)"
    done; done
done
