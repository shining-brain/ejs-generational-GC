#!/usr/bin/env bash
# run_out77.sh REPS — CD with almost no GC (young 2 GB) and with young 1.5 MB, with whole-program counters from perf stat.
#   instructions, cycles, branch misses, L2 demand misses (load), data TLB load walks.
cd "$(dirname "$0")" || exit 1
OUT=out77; REPS="${1:-2}"
E="instructions:u,cycles:u,branch-misses:u,r10d1:u,r0e08:u,r0e49:u"
for R in $(seq 1 "$REPS"); do for v in gnogc cnogc gbase2048 gt_nosplit c2048; do
    perf stat -x, -e $E -o $OUT/CD.$v.rep$R.stat -- env EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v benchmarks/CD.sbc > $OUT/CD.$v.rep$R.out 2>&1
    echo "rep $R $v $(date +%T)"
done; done
