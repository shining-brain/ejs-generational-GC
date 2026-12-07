#!/usr/bin/env bash
# run_out101.sh — AWFY 剩下 6 个（GC 几乎为 0）：Cheney（cNIp896）和守原则的 GiY（gSFIAMs896）同一轮交替跑，各 2 次。
#   用来替换"Cheney 来自 out93、GiY 来自 out96"的跨轮比较。准备页面，一次只跑一个程序，core 2，PMU 关。
cd "$(dirname "$0")" || exit 1
OUT=out101
declare -A MB=([Bounce]=200)
for R in 1 2; do for b in List Queens Towers Bounce Permute Richards; do for v in cNIp896 gSFIAMs896; do
  EJS_PREFAULT_MB=${MB[$b]:-100} EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v benchmarks/$b.sbc > $OUT/$b.$v.rep$R.out 2>&1
done; echo "$b rep $R done $(date +%T)"; done; done
