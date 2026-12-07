#!/usr/bin/env bash
# run_out114.sh — 对象稍大一点（但不超过 256 B，还算普通小对象、走 staging）时 GiY 对 Cheney。
#   程序：out114/src 里的 TreeKeep / KeepRate，k1（全部存活）和 k4（存活 25%），
#         每个对象在 young 里占 56(只 TreeKeep)/72(只 KeepRate)/80/112/144/192/256 B，外加 264 B（刚超过 256，算大对象）作对照。
#         总分配字节按对象大小缩放，和原来 56 B / 72 B 时差不多，所以 GC 次数也差不多。
#   VM：out112/vm/cR9216 / gR9216（预算 9216 KB，young 7428.63 KB，两边一样）。预取开着，一次只跑一个程序，core 2。
#   A 时间 PMU 关 2 次；B L2 默认 3 个计数器 1 次；C L3/DRAM 计数器 1 次。
cd "$(dirname "$0")" || exit 1
OUT=out114; V="cR9216 gR9216"
MSR="sudo -n python3 -I out112/msr1a4.py"
echo "prefetch MSR at start: cpu2=$($MSR 2) cpu8=$($MSR 8)"
PROGS=$(cd $OUT/src && ls *.sbc | sed 's/\.sbc$//' | sort -V)
mkdir -p $OUT/time $OUT/l2 $OUT/l3
for R in 1 2; do for p in $PROGS; do for v in $V; do
  EJS_DISABLE_GC_PMU=1 EJS_PREFAULT_MB=16000 taskset -c 2 out112/vm/$v $OUT/src/$p.sbc > $OUT/time/$p.$v.rep$R.out 2>&1
done; echo "A rep$R $p done $(date +%T)"; done; done
for p in $PROGS; do for v in $V; do
  EJS_PREFAULT_MB=16000 taskset -c 2 out112/vm/$v $OUT/src/$p.sbc > $OUT/l2/$p.$v.out 2>&1
done; echo "B $p done $(date +%T)"; done
for p in $PROGS; do for v in $V; do
  EJS_GC_PMU_EVENTS="0x412e,0x1b7:0x3FBC000122,0x1bb:0x3FBC000491" EJS_PREFAULT_MB=16000 taskset -c 2 out112/vm/$v $OUT/src/$p.sbc > $OUT/l3/$p.$v.out 2>&1
done; echo "C $p done $(date +%T)"; done
echo "ALL DONE $(date +%T) MSR cpu2=$($MSR 2) cpu8=$($MSR 8)"
