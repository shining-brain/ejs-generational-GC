#!/usr/bin/env bash
# run_out108.sh — 打开 VM 自带的 GC PMU（L2_LINES_IN.ALL / L2_RQSTS.RFO_MISS / L2_RQSTS.DEMAND_DATA_RD_MISS，
#   分成 GC 期间和 mutator 期间），看 GiY 的 mutator L2 miss 是否比 Cheney 少。预取开着，一次只跑一个程序，core 2，各 1 次。
cd "$(dirname "$0")" || exit 1
OUT=out108
run() { for v in cAVXp896 gSFIAMs896; do EJS_PREFAULT_MB=$2 taskset -c 2 $OUT/vm/$v $3 > $OUT/$1.$v.out 2>&1; done; echo "$1 done $(date +%T)"; }
run KeepRate_k1 16000 out96/src/KeepRate_k1.sbc
run KeepRate_k32 16000 out96/src/KeepRate_k32.sbc
run TreeKeep_k1 16000 out99/src/TreeKeep_k1.sbc
run TreeKeep_k32 16000 out99/src/TreeKeep_k32.sbc
run NBody 400 benchmarks/NBody.sbc
run Storage 63000 benchmarks/Storage.sbc
