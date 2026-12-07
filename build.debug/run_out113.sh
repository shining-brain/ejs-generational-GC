#!/usr/bin/env bash
# run_out113.sh B — 在 out112 找到的最好预算 B（KB）上跑全部 AWFY 13 个 + KeepRate/TreeKeep k1 k4 k32。预取开着，一次只跑一个程序，core 2。
#   VM：out112/vm/cR$B / gR$B（大小规则 16 / 16，两边 young 一样大）。
#   A. 时间：PMU 关，各 2 次。
#   B. 搬进 L2 的缓存行：VM 自带 PMU 默认 3 个计数器 L2_LINES_IN.ALL / L2_RQSTS.RFO_MISS / L2_RQSTS.DEMAND_DATA_RD_MISS，分 GC / mutator，各 1 次。
#   C. L3 缺失 / DRAM：EJS_GC_PMU_EVENTS 换成 LONGEST_LAT_CACHE.MISS / OCR.ALL_RFO.L3_MISS / OCR.ALL_DATA_RD.L3_MISS，分 GC / mutator，各 1 次。
cd "$(dirname "$0")" || exit 1
B=$1; [ -n "$B" ] || { echo "usage: $0 BUDGET_KB"; exit 1; }
OUT=out113
MSR="sudo -n python3 -I out112/msr1a4.py"
echo "budget=$B prefetch MSR at start: cpu2=$($MSR 2) cpu8=$($MSR 8)"
declare -A MB=([Storage]=63000 [Havlak]=35400 [CD]=9700 [Mandelbrot]=100 [NBody]=400 [DeltaBlue]=1700 [Sieve]=2500 [Bounce]=200)
PROGS="KeepRate_k1 KeepRate_k4 KeepRate_k32 TreeKeep_k1 TreeKeep_k4 TreeKeep_k32 Storage Havlak DeltaBlue CD Sieve NBody Mandelbrot Bounce Richards List Towers Permute Queens"
sbc() { case $1 in TreeKeep_*) echo out99/src/$1.sbc;; KeepRate_*) echo out96/src/$1.sbc;; *) echo benchmarks/$1.sbc;; esac; }
mb() { case $1 in *_k*) echo 16000;; *) echo ${MB[$1]:-100};; esac; }
mkdir -p $OUT/time $OUT/l2 $OUT/l3
for R in 1 2; do for p in $PROGS; do for v in cR$B gR$B; do
  EJS_DISABLE_GC_PMU=1 EJS_PREFAULT_MB=$(mb $p) taskset -c 2 out112/vm/$v $(sbc $p) > $OUT/time/$p.$v.rep$R.out 2>&1
done; echo "A rep$R $p done $(date +%T)"; done; done
for p in $PROGS; do for v in cR$B gR$B; do
  EJS_PREFAULT_MB=$(mb $p) taskset -c 2 out112/vm/$v $(sbc $p) > $OUT/l2/$p.$v.out 2>&1
done; echo "B $p done $(date +%T)"; done
for p in $PROGS; do for v in cR$B gR$B; do
  EJS_GC_PMU_EVENTS="0x412e,0x1b7:0x3FBC000122,0x1bb:0x3FBC000491" EJS_PREFAULT_MB=$(mb $p) taskset -c 2 out112/vm/$v $(sbc $p) > $OUT/l3/$p.$v.out 2>&1
done; echo "C $p done $(date +%T)"; done
echo "ALL DONE $(date +%T) MSR cpu2=$($MSR 2) cpu8=$($MSR 8)"
