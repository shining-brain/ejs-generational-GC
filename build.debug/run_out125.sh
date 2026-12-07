#!/usr/bin/env bash
# run_out125.sh — out119 的二叉树程序（TreeB.js），改 young 大小来改 GC 频率。程序不变，GC 频率 ≈ 分配速度 ÷ young 大小。
# 预算 896 2048 4096 9216 16384 32768 65536 KB（young 0.5 ~ 54 MB），Cheney / GiY 轮流各跑 3 次，PMU 关。core 2，预取开着，一次只跑一个程序。
cd "$(dirname "$0")" || exit 1
D=out125
echo "MSR start: $(sudo -n python3 -I out112/msr1a4.py 2)"
mkdir -p $D/time
for R in 1 2 3; do
  for B in 896 2048 4096 9216 16384 32768 65536; do
    for v in cR$B gR$B; do
      EJS_DISABLE_GC_PMU=1 EJS_PREFAULT_MB=16000 taskset -c 2 $D/vm/$v $D/TreeB.sbc > $D/time/$v.rep$R.out 2>&1
    done
  done
  echo "rep $R $(date +%T)"
done
echo "ALL DONE $(date +%T) MSR end: $(sudo -n python3 -I out112/msr1a4.py 2)"
