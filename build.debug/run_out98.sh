#!/usr/bin/env bash
# run_out98.sh — AWFY 里 GC 有分量的 7 个程序，Cheney（cNIp896）和守原则的 GiY（gSFIAMs896）在同一轮里交替跑，各 2 次。
#   原因：out96 的 AWFY 表里 Cheney 借用了 out93，但 Storage 的 Cheney GC 在 out93 是 19.24 s、在 out95 是 20.56 s，
#   不同轮之间差 7%，所以要同一轮重跑。准备页面，一次只跑一个程序，core 2，PMU 关。
cd "$(dirname "$0")" || exit 1
OUT=out98
while pgrep -f run_out97.sh > /dev/null; do sleep 20; done     # 等 out97 跑完，绝不同时跑
declare -A MB=([Storage]=63000 [Havlak]=35400 [CD]=9700 [Mandelbrot]=100 [NBody]=400 [DeltaBlue]=1700 [Sieve]=2500)
for R in 1 2; do for b in Storage Havlak DeltaBlue CD Sieve NBody Mandelbrot; do for v in cNIp896 gSFIAMs896; do
  EJS_PREFAULT_MB=${MB[$b]} EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v benchmarks/$b.sbc > $OUT/$b.$v.rep$R.out 2>&1
done; echo "$b rep $R done $(date +%T)"; done; done
