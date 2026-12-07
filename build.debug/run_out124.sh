#!/usr/bin/env bash
# run_out124.sh — 小对象 + 垫子 + 深栈（out124/src）。young 0.52 / 3.3 / 5.0 / 7.4 MB，各 Cheney / GiY，轮流跑 5 次（PMU 关），
# 再各跑 1 次停顿计数（总周期 / 因 L2 缺失停住 / 因 L3 缺失停住）。core 2，一次只跑一个程序。
cd "$(dirname "$0")" || exit 1
D=out124
VMS="cR896 gR896 cR4096 gR4096 cR6144 gR6144 cR9216 gR9216"
echo "MSR start: $(sudo -n python3 -I out112/msr1a4.py 2)"
mkdir -p $D/time $D/stall
PROGS=$(cd $D/src && ls *.sbc | sed 's/\.sbc$//' | sort -V)
for R in 1 2 3 4 5; do
  for p in $PROGS; do
    for v in $VMS; do EJS_DISABLE_GC_PMU=1 EJS_PREFAULT_MB=16000 taskset -c 2 $D/vm/$v $D/src/$p.sbc > $D/time/$p.$v.rep$R.out 2>&1; done
    echo "rep$R $p $(date +%T)"
  done
done
for p in $PROGS; do for v in $VMS; do
  EJS_GC_PMU_EVENTS="0x3c,0x050005a3,0x060006a3" EJS_PREFAULT_MB=16000 taskset -c 2 $D/vm/$v $D/src/$p.sbc > $D/stall/$p.$v.out 2>&1
done; echo "stall $p $(date +%T)"; done
echo "ALL DONE $(date +%T) MSR end: $(sudo -n python3 -I out112/msr1a4.py 2)"
