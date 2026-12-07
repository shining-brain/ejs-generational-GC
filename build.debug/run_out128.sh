#!/usr/bin/env bash
# run_out128.sh — 示范"取内存到底花了多少时间"：out126 的 Chase_T1（对照）和 Chase_T8，young 0.5 MB。
# 两轮计数（VM 一次只能数 3 个事件，分 GC / mutator）：
#   A：周期 0x3c、STALLS_MEM_ANY（有读缺失且停住）0x140014a3、BOUND_ON_STORES（因写停住）0x40a6
#   B：STALLS_L1D_MISS 0x0c000ca3、STALLS_L2_MISS 0x050005a3、STALLS_L3_MISS 0x060006a3
cd "$(dirname "$0")" || exit 1
D=out128
echo "MSR start: $(sudo -n python3 -I out112/msr1a4.py 2)"
for T in 1 8; do for v in cR896 gR896; do
  EJS_GC_PMU_EVENTS="0x3c,0x140014a3,0x40a6" EJS_PREFAULT_MB=16000 taskset -c 2 $D/vm/$v $D/Chase_T$T.sbc > $D/pmu/T$T.$v.A.out 2>&1
  EJS_GC_PMU_EVENTS="0x0c000ca3,0x050005a3,0x060006a3" EJS_PREFAULT_MB=16000 taskset -c 2 $D/vm/$v $D/Chase_T$T.sbc > $D/pmu/T$T.$v.B.out 2>&1
done; done
echo "ALL DONE $(date +%T) MSR end: $(sudo -n python3 -I out112/msr1a4.py 2)"
