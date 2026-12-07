#!/usr/bin/env bash
# run_out75.sh REPS — CD with young 1.5 MB: is the GiY win from NT stores or from the object layout?
#   gbase2048 = GiY; gtemp2048 = GiY with normal copies instead of NT; gfast2048 = GiY with GIY_GC_FASTPATH; c2048 = Cheney.
cd "$(dirname "$0")" || exit 1
OUT=out75; REPS="${1:-3}"
for R in $(seq 1 "$REPS"); do for v in gbase2048 gtemp2048 gfast2048 c2048; do
    EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v benchmarks/CD.sbc > $OUT/CD.$v.rep$R.out 2>&1
    echo "rep $R $v $(date +%T)"
done; done
