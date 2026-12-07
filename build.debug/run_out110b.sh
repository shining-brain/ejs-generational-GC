#!/usr/bin/env bash
# run_out110b.sh — 补跑：gSFIAMs4096 在 DeltaBlue/Havlak 上 worklist 满了（6144 项）退出。
#   gSFIAMsq4096 = 同一个 VM，只把 GIY_GC_STACK_BYTES 49152->114688、GIY_LOCAL_PADDING_BYTES 65536->0，
#   所以 young 大小不变（3732.63 KB），只是 worklist 变成 14336 项。
cd "$(dirname "$0")" || exit 1
OUT=out110
MSR="sudo -n python3 -I $OUT/msr1a4.py"
echo "prefetch MSR at start: cpu2=$($MSR 2) cpu8=$($MSR 8)"
declare -A MB=([Havlak]=35400 [DeltaBlue]=1700)
for R in 1 2; do for b in DeltaBlue Havlak; do
  EJS_PREFAULT_MB=${MB[$b]} EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/gSFIAMsq4096 benchmarks/$b.sbc > $OUT/time/$b.gSFIAMsq4096.rep$R.out 2>&1
  echo "time $b rep $R done $(date +%T)"; done; done
for b in DeltaBlue Havlak; do
  EJS_PREFAULT_MB=${MB[$b]} taskset -c 2 $OUT/vm/gSFIAMsq4096 benchmarks/$b.sbc > $OUT/pmu/$b.gSFIAMsq4096.out 2>&1
  echo "pmu $b done $(date +%T)"; done
echo "ALL DONE $(date +%T) MSR cpu2=$($MSR 2) cpu8=$($MSR 8)"
