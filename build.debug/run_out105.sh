#!/usr/bin/env bash
# run_out105.sh — AWFY 13 个：Cheney -mavx2 版（cAVXp896）对守原则的 GiY（gSFIAMs896），同一轮交替跑，各 2 次。等 out104 跑完再开始。
cd "$(dirname "$0")" || exit 1
OUT=out105
while pgrep -f run_out104.sh > /dev/null; do sleep 20; done
declare -A MB=([Storage]=63000 [Havlak]=35400 [CD]=9700 [Mandelbrot]=100 [NBody]=400 [DeltaBlue]=1700 [Sieve]=2500 [Bounce]=200)
for R in 1 2; do for b in Storage Havlak DeltaBlue CD Sieve NBody Mandelbrot Bounce Richards List Towers Permute Queens; do for v in cAVXp896 gSFIAMs896; do
  EJS_PREFAULT_MB=${MB[$b]:-100} EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v benchmarks/$b.sbc > $OUT/$b.$v.rep$R.out 2>&1
done; echo "$b rep $R done $(date +%T)"; done; done
