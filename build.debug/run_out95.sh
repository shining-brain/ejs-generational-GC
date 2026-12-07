#!/usr/bin/env bash
# run_out95.sh — GiY that keeps the staging rule (objects <= 256 B go into the staging buffer, then one NT write).
#   gSFIAMs896 = GiY read-once, patched words written into the 8 KB staging buffer, staging NT-flushed when full
#               (GIY_FUSED_SMALL + GIY_FUSED_SMALL_MORE, without GIY_FUSED_SMALL_NT). cNIp896 = Cheney (same as out93/94).
#   Old pages prepared before the timer, one program at a time, core 2, PMU off.
cd "$(dirname "$0")" || exit 1
OUT=out95
run() { # name sbc MB rep
  for v in cNIp896 gSFIAMs896; do
    EJS_PREFAULT_MB=$3 EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v $2 > $OUT/$1.$v.rep$4.out 2>&1
  done; echo "$1 rep $4 done $(date +%T)"; }
for R in 1 2 3; do
  run SmallKeep benchmarks/SmallKeep.sbc 16000 $R
  for p in 1 2 8; do run SmallKeep_p$p out94/src/SmallKeep_p$p.sbc 16000 $R; done
done
for R in 1 2; do run Storage benchmarks/Storage.sbc 63000 $R; run CD benchmarks/CD.sbc 9700 $R; done
