#!/usr/bin/env bash
# run_out94.sh REPS — SmallKeep (small objects, no arrays): main program (4 pointers) + 1/2/8-pointer variants.
#   Old pages prepared before the timer (EJS_PREFAULT_MB), one program at a time, core 2, PMU off.
#   VMs: the same two as out93 (cNIp896 = Cheney, gSFIAMp896 = newest GiY).
cd "$(dirname "$0")" || exit 1
OUT=out94; REPS="${1:-3}"
for R in $(seq 1 "$REPS"); do
  for b in benchmarks/SmallKeep.sbc $OUT/src/SmallKeep_p1.sbc $OUT/src/SmallKeep_p2.sbc $OUT/src/SmallKeep_p8.sbc; do
    n=$(basename $b .sbc)
    for v in cNIp896 gSFIAMp896; do
      EJS_PREFAULT_MB=16000 EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v $b > $OUT/$n.$v.rep$R.out 2>&1
    done
    echo "$n rep $R done $(date +%T)"
  done
done
