#!/usr/bin/env bash
# run_out104.sh — Cheney 也用 -mavx2 编译（cAVXp896，和 GiY 一样给 .cc 文件加 -mavx2，其他不变）对守原则的 GiY（gSFIAMs896）。
#   KeepRate 和二叉树 TreeKeep，KEEP_EVERY 1～32，两个 VM 同一轮交替跑，各 3 次。准备页面 16000 MB，一次只跑一个程序，core 2，PMU 关。
cd "$(dirname "$0")" || exit 1
OUT=out104
for R in 1 2 3; do for p in KeepRate TreeKeep; do for k in 1 2 4 8 16 32; do
  src=out96/src; [ $p = TreeKeep ] && src=out99/src
  for v in cAVXp896 gSFIAMs896; do
    EJS_PREFAULT_MB=16000 EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v $src/${p}_k$k.sbc > $OUT/${p}_k$k.$v.rep$R.out 2>&1
  done; done; echo "$p rep $R done $(date +%T)"; done; done
