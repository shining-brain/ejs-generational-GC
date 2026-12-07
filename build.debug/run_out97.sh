#!/usr/bin/env bash
# run_out97.sh — "单纯的树"（TreeKeep 二叉、TreeKeep4 四叉）在不同存活率下：Cheney（cNIp896）对守原则的 GiY（gSFIAMs896）。
#   KEEP_EVERY 1 / 4 / 16，两个 VM，各 3 次；准备页面，一次只跑一个程序，core 2，PMU 关。
cd "$(dirname "$0")" || exit 1
OUT=out97
while pgrep -f run_out96.sh > /dev/null; do sleep 20; done     # 等 out96 跑完，绝不同时跑
for f in $OUT/src/*.js; do java -jar ../ejsc/newejsc.jar "$f" -O -o "${f%.js}.sbc" || exit 1; done
for R in 1 2 3; do for n in TreeKeep TreeKeep4; do for k in 1 4 16; do for v in cNIp896 gSFIAMs896; do
  EJS_PREFAULT_MB=16000 EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v $OUT/src/${n}_k$k.sbc > $OUT/${n}_k$k.$v.rep$R.out 2>&1
done; echo "$n k$k rep $R done $(date +%T)"; done; done; done
