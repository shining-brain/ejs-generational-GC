#!/usr/bin/env bash
# run_out119.sh — 128 B 对象的大规模测试（out119/TreeBU_128.js），young 放进 L3（预算 9216 KB，young 7428.63 KB）。
# 时间：Cheney、GiY 轮流各跑 10 次（PMU 关）。再各跑 1 次停顿计数、1 次 L3/DRAM 计数。core 2，预取开着，一次只跑一个程序。
cd "$(dirname "$0")" || exit 1
D=out119
run() { EJS_PREFAULT_MB=16000 taskset -c 2 $D/vm/$1 $D/TreeBU_128.sbc; }
echo "MSR start: $(sudo -n python3 -I out112/msr1a4.py 2)"
mkdir -p $D/time $D/pmu
for R in $(seq 1 10); do
  for v in cR9216 gR9216; do EJS_DISABLE_GC_PMU=1 run $v > $D/time/$v.rep$R.out 2>&1; done
  echo "rep $R $(date +%T)"
done
for v in cR9216 gR9216; do
  EJS_GC_PMU_EVENTS="0x3c,0x050005a3,0x060006a3" run $v > $D/pmu/$v.stall.out 2>&1
  EJS_GC_PMU_EVENTS="0x412e,0x1b7:0x3FBC000122,0x1bb:0x3FBC000491" run $v > $D/pmu/$v.l3.out 2>&1
done
echo "ALL DONE $(date +%T) MSR end: $(sudo -n python3 -I out112/msr1a4.py 2)"
