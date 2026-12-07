#!/usr/bin/env bash
# run_out127.sh — 二叉树 + 每个节点空转 W 次（W = 0/10/30/100/300，out127/src，gen_src.py 生成），只降低每秒 GC 次数，分配不变。
# young 0.5 / 3.3 / 7.4 MB（预算 896 / 4096 / 9216）。Cheney、GiY 轮流各跑 3 次（PMU 关）。core 2，预取开着，一次只跑一个程序。
cd "$(dirname "$0")" || exit 1
D=out127
echo "MSR start: $(sudo -n python3 -I out112/msr1a4.py 2)"
mkdir -p $D/time
for R in 1 2 3; do
  for W in 0 10 30 100 300; do for B in 896 4096 9216; do for v in cR$B gR$B; do
    EJS_DISABLE_GC_PMU=1 EJS_PREFAULT_MB=16000 taskset -c 2 $D/vm/$v $D/src/Spin_W$W.sbc > $D/time/Spin_W$W.$v.rep$R.out 2>&1
  done; done; done
  echo "rep $R $(date +%T)"
done
echo "ALL DONE $(date +%T) MSR end: $(sudo -n python3 -I out112/msr1a4.py 2)"
