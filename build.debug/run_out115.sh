#!/usr/bin/env bash
# run_out115.sh — 中型对象上的"Cheney killer"候选程序，young 放进 L2（预算 896 KB，young 524.63 KB）和放进 L3（预算 9216 KB，young 7428.63 KB）对照。
#   程序：out115/src（gen_src.py 生成）：TreeBU / TreeTD / Wide8 / RandGraph，对照 KeepRate；对象 56～256 B。
#   VM：out115/vm/cR896 gR896（L2），cR9216 gR9216（L3）。大小规则 16 / 16，两边 young 一样。预取开着，一次只跑一个程序，core 2。
#   time：PMU 关 2 次。l2：L2_LINES_IN.ALL / L2_RQSTS.RFO_MISS / L2_RQSTS.DEMAND_DATA_RD_MISS。
#   l3：LONGEST_LAT_CACHE.MISS / OCR.ALL_RFO.L3_MISS / OCR.ALL_DATA_RD.L3_MISS。
#   stall：CPU_CLK_UNHALTED.THREAD_P 0x3c / CYCLE_ACTIVITY.STALLS_L2_MISS 0x050005a3 / CYCLE_ACTIVITY.STALLS_L3_MISS 0x060006a3（CPU 因为缺失停住的周期）。
#   fill：L2_LINES_OUT.NON_SILENT 0x02f2 / IDI_MISC.WB_UPGRADE 0x02fe（L2 踢出、放进 L3）/ IDI_MISC.WB_DOWNGRADE 0x04fe（L2 踢出、不放进 L3）。
cd "$(dirname "$0")" || exit 1
OUT=out115
MSR="sudo -n python3 -I out112/msr1a4.py"
echo "prefetch MSR at start: cpu2=$($MSR 2) cpu8=$($MSR 8)"
PROGS=$(cd $OUT/src && ls *.sbc | sed 's/\.sbc$//' | sort -V)
VMS="cR896 gR896 cR9216 gR9216"
declare -A EV=([l2]="" [l3]="0x412e,0x1b7:0x3FBC000122,0x1bb:0x3FBC000491" [stall]="0x3c,0x050005a3,0x060006a3" [fill]="0x02f2,0x02fe,0x04fe")
run() { # dir file vm prog [events]
  if [ "$1" = time ]; then EJS_DISABLE_GC_PMU=1 EJS_PREFAULT_MB=16000 taskset -c 2 $OUT/vm/$3 $OUT/src/$4.sbc > $2 2>&1
  elif [ -z "$5" ]; then EJS_PREFAULT_MB=16000 taskset -c 2 $OUT/vm/$3 $OUT/src/$4.sbc > $2 2>&1
  else EJS_GC_PMU_EVENTS="$5" EJS_PREFAULT_MB=16000 taskset -c 2 $OUT/vm/$3 $OUT/src/$4.sbc > $2 2>&1; fi
}
mkdir -p $OUT/time $OUT/l2 $OUT/l3 $OUT/stall $OUT/fill
for R in 1 2; do for p in $PROGS; do for v in $VMS; do run time $OUT/time/$p.$v.rep$R.out $v $p; done; echo "time rep$R $p $(date +%T)"; done; done
for g in l2 l3 stall fill; do for p in $PROGS; do for v in $VMS; do run $g $OUT/$g/$p.$v.out $v $p "${EV[$g]}"; done; echo "$g $p $(date +%T)"; done; done
echo "ALL DONE $(date +%T) MSR cpu2=$($MSR 2) cpu8=$($MSR 8)"
