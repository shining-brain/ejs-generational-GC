#!/usr/bin/env bash
# run_out126.sh — mutator 跳着读一张早就活着的表（T = 1/4/6/8/12 MB）+ 每步留下一个 64 B 小对象（out126/src，gen_src.py 生成）。
# young 0.5 / 3.3 / 7.4 MB（预算 896 / 4096 / 9216）。Cheney、GiY 轮流各跑 3 次时间（PMU 关），再各跑 1 次停顿计数。core 2，预取开着，一次只跑一个程序。
cd "$(dirname "$0")" || exit 1
D=out126
run() { EJS_PREFAULT_MB=16000 taskset -c 2 $D/vm/$1 $D/src/$2.sbc; }
echo "MSR start: $(sudo -n python3 -I out112/msr1a4.py 2)"
mkdir -p $D/time $D/stall
for R in 1 2 3; do
  for T in 1 4 6 8 12; do for B in 896 4096 9216; do for v in cR$B gR$B; do
    EJS_DISABLE_GC_PMU=1 run $v Chase_T$T > $D/time/Chase_T$T.$v.rep$R.out 2>&1
  done; done; done
  echo "rep $R $(date +%T)"
done
for T in 1 4 6 8 12; do for B in 896 4096 9216; do for v in cR$B gR$B; do
  EJS_GC_PMU_EVENTS="0x3c,0x050005a3,0x060006a3" run $v Chase_T$T > $D/stall/Chase_T$T.$v.out 2>&1
done; done; done
echo "ALL DONE $(date +%T) MSR end: $(sudo -n python3 -I out112/msr1a4.py 2)"
