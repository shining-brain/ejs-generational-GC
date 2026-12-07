#!/usr/bin/env bash
# run_out122.sh — 只有小对象的 Spaced / SpacedMid（out122/src）。young 0.52 / 3.3 / 5.0 / 7.4 MB，各 Cheney / GiY，轮流跑 2 次（PMU 关）。
cd "$(dirname "$0")" || exit 1
D=out122
echo "MSR start: $(sudo -n python3 -I out112/msr1a4.py 2)"
mkdir -p $D/time
for R in 1 2; do
  for p in $(cd $D/src && ls *.sbc | sed 's/\.sbc$//' | sort -V); do
    for v in cR896 gR896 cR4096 gR4096 cR6144 gR6144 cR9216 gR9216; do
      EJS_DISABLE_GC_PMU=1 EJS_PREFAULT_MB=16000 taskset -c 2 $D/vm/$v $D/src/$p.sbc > $D/time/$p.$v.rep$R.out 2>&1
    done
    echo "rep$R $p $(date +%T)"
  done
done
echo "ALL DONE $(date +%T) MSR end: $(sudo -n python3 -I out112/msr1a4.py 2)"
