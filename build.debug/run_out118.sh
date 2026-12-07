#!/usr/bin/env bash
# run_out118.sh — 补测稍小的中型对象（TreeBU 96/112/128，TreeTD / Wide8 112/128），只测 young 放进 L3（预算 9216，young 7428.63 KB）。
#   time：PMU 关 2 次；stall：总周期 / 因 L2 缺失停住 / 因 L3 缺失停住，1 次。一次只跑一个程序，core 2，预取开着。
cd "$(dirname "$0")" || exit 1
OUT=out118
MSR="sudo -n python3 -I out112/msr1a4.py"
echo "prefetch MSR at start: cpu2=$($MSR 2) cpu8=$($MSR 8)"
PROGS=$(cd $OUT/src && ls *.sbc | sed 's/\.sbc$//' | sort -V)
mkdir -p $OUT/time $OUT/stall
for R in 1 2; do for p in $PROGS; do for v in cR9216 gR9216; do
  EJS_DISABLE_GC_PMU=1 EJS_PREFAULT_MB=16000 taskset -c 2 $OUT/vm/$v $OUT/src/$p.sbc > $OUT/time/$p.$v.rep$R.out 2>&1; done; echo "time rep$R $p $(date +%T)"; done; done
for p in $PROGS; do for v in cR9216 gR9216; do
  EJS_GC_PMU_EVENTS="0x3c,0x050005a3,0x060006a3" EJS_PREFAULT_MB=16000 taskset -c 2 $OUT/vm/$v $OUT/src/$p.sbc > $OUT/stall/$p.$v.out 2>&1; done; echo "stall $p $(date +%T)"; done
echo "ALL DONE $(date +%T) MSR cpu2=$($MSR 2) cpu8=$($MSR 8)"
