#!/usr/bin/env bash
# run_out76.sh REPS — CD, all GiY with normal copies. Which objects go to the small region changes (young 1.5 MB):
#   gt_64, gt_256 (same rule as GiYSBF), gt_1024, gt_nosplit (all objects in one region). gt896 = young 0.5 MB with the 256 rule.
cd "$(dirname "$0")" || exit 1
OUT=out76; REPS="${1:-3}"
for R in $(seq 1 "$REPS"); do for v in gt_nosplit gt_256 gt_64 gt_1024 gt896; do
    EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v benchmarks/CD.sbc > $OUT/CD.$v.rep$R.out 2>&1
    echo "rep $R $v $(date +%T)"
done; done
