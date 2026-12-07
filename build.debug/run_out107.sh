#!/usr/bin/env bash
# run_out107.sh — AWFY 13 个，关掉 core 2 和 CPU 8 的 4 个硬件预取器（MSR 0x1A4 = 0xf）：
#   Cheney -mavx2 版（cAVXp896）对守原则的 GiY（gSFIAMs896），同一轮交替跑，各 2 次。
#   等 out106 跑完再开始；结束（包括出错）时把 MSR 恢复成原来的值。准备页面和 out105 一样，一次只跑一个程序，core 2，PMU 关。
cd "$(dirname "$0")" || exit 1
OUT=out107
while pgrep -f run_out105.sh > /dev/null || pgrep -f run_out106.sh > /dev/null; do sleep 30; done
MSR="sudo -n python3 -I $OUT/msr1a4.py"
O2=$($MSR 2); O8=$($MSR 8); echo "original MSR 0x1A4: cpu2=$O2 cpu8=$O8"
trap '$MSR 2 $O2 >/dev/null; $MSR 8 $O8 >/dev/null; echo "restored: cpu2=$($MSR 2) cpu8=$($MSR 8)"' EXIT
$MSR 2 0xf >/dev/null; $MSR 8 0xf >/dev/null; echo "prefetch off: cpu2=$($MSR 2) cpu8=$($MSR 8)"
declare -A MB=([Storage]=63000 [Havlak]=35400 [CD]=9700 [Mandelbrot]=100 [NBody]=400 [DeltaBlue]=1700 [Sieve]=2500 [Bounce]=200)
for R in 1 2; do for b in Storage Havlak DeltaBlue CD Sieve NBody Mandelbrot Bounce Richards List Towers Permute Queens; do for v in cAVXp896 gSFIAMs896; do
  EJS_PREFAULT_MB=${MB[$b]:-100} EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v benchmarks/$b.sbc > $OUT/$b.$v.rep$R.out 2>&1
done; echo "$b rep $R done $(date +%T) (cpu2 MSR=$($MSR 2))"; done; done
