#!/usr/bin/env bash
# run_out120.sh — 小对象 + mutator 常用表（out120/src）。young 0.52 / 3.3 / 7.4 MB 三档，各 Cheney / GiY。
# 时间 1 次（PMU 关），停顿计数 1 次（总周期 / 因 L2 缺失停住 / 因 L3 缺失停住）。core 2，一次只跑一个程序。
cd "$(dirname "$0")" || exit 1
D=out120
echo "MSR start: $(sudo -n python3 -I out112/msr1a4.py 2)"
mkdir -p $D/time $D/stall
for p in $(cd $D/src && ls *.sbc | sed 's/\.sbc$//' | sort -V); do
  for v in cR896 gR896 cR4096 gR4096 cR9216 gR9216; do
    EJS_DISABLE_GC_PMU=1 EJS_PREFAULT_MB=16000 taskset -c 2 $D/vm/$v $D/src/$p.sbc > $D/time/$p.$v.out 2>&1
    EJS_GC_PMU_EVENTS="0x3c,0x050005a3,0x060006a3" EJS_PREFAULT_MB=16000 taskset -c 2 $D/vm/$v $D/src/$p.sbc > $D/stall/$p.$v.out 2>&1
  done
  echo "$p $(date +%T)"
done
echo "ALL DONE $(date +%T) MSR end: $(sudo -n python3 -I out112/msr1a4.py 2)"
