#!/usr/bin/env bash
# run_out106.sh — 关掉 core 2（和它的超线程兄弟 CPU 8）的 4 个硬件预取器（MSR 0x1A4 = 0xf）后：
#   Cheney -mavx2 版（cAVXp896）对守原则的 GiY（gSFIAMs896），KeepRate 和二叉树 TreeKeep，KEEP_EVERY 1～32，各 3 次。
#   开始前和关掉后各测一次计数器，用来验证预取真的关了；脚本结束（包括出错）时把 MSR 恢复成原来的值。
#   等 out105 跑完再开始。准备页面 16000 MB，一次只跑一个程序，core 2，VM 自带 PMU 关。
cd "$(dirname "$0")" || exit 1
OUT=out106
while pgrep -f run_out105.sh > /dev/null; do sleep 30; done
MSR="sudo -n python3 -I $OUT/msr1a4.py"
O2=$($MSR 2); O8=$($MSR 8); echo "original MSR 0x1A4: cpu2=$O2 cpu8=$O8"
trap '$MSR 2 $O2 >/dev/null; $MSR 8 $O8 >/dev/null; echo "restored: cpu2=$($MSR 2) cpu8=$($MSR 8)"' EXIT
E=l2_rqsts.all_pf:u,l2_lines_out.useless_hwpf,l2_rqsts.all_demand_miss:u,ocr.all_pf_rfo.l3_miss.any_snoop:u,ocr.pf_l1d_and_sw.l3_miss.any_snoop:u,cycles:u,cycle_activity.stalls_l2_miss:u,resource_stalls.sb:u
count() {  # $1 = on/off
  for p in out96/src/KeepRate_k1 out99/src/TreeKeep_k1; do for v in cAVXp896 gSFIAMs896; do
    EJS_PREFAULT_MB=16000 EJS_DISABLE_GC_PMU=1 perf stat -x, -e $E -o $OUT/$(basename $p).$v.pf$1.perf taskset -c 2 $OUT/vm/$v $p.sbc > $OUT/$(basename $p).$v.pf$1.out 2>&1
  done; done
}
count on
$MSR 2 0xf >/dev/null; $MSR 8 0xf >/dev/null; echo "prefetch off: cpu2=$($MSR 2) cpu8=$($MSR 8)"
count off
for R in 1 2 3; do for p in KeepRate TreeKeep; do for k in 1 2 4 8 16 32; do
  src=out96/src; [ $p = TreeKeep ] && src=out99/src
  for v in cAVXp896 gSFIAMs896; do
    EJS_PREFAULT_MB=16000 EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v $src/${p}_k$k.sbc > $OUT/${p}_k$k.$v.rep$R.out 2>&1
  done; done; echo "$p rep $R done $(date +%T) (cpu2 MSR=$($MSR 2))"; done; done
