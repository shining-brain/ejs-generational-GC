#!/usr/bin/env bash
# run_out103.sh — 树（TreeKeep 二叉、TreeKeep4 四叉）和 KeepRate，都 100% 存活：Cheney 和 GiY 的 DRAM 不命中各是多少。
#   (1) 核心计数（只算用户态 :u，所以准备页面时内核清零不算进去）：所有 RFO 和所有读数据请求里 L3 不命中（= 去 DRAM）的次数，每次 64 B。
#   (2) 内存控制器（整机）DRAM 读写字节，减去同一个 VM 跑空程序 Empty 的基线。
#   各 3 次，准备页面 16000 MB，一次只跑一个程序，core 2，VM 自带 PMU 关。
cd "$(dirname "$0")" || exit 1
OUT=out103
for R in 1 2 3; do for p in Empty TreeKeep_k1 TreeKeep4_k1 KeepRate_k1; do for v in cNIp896 gSFIAMs896; do
  EJS_PREFAULT_MB=16000 EJS_DISABLE_GC_PMU=1 perf stat -x, -e ocr.all_rfo.l3_miss.any_snoop:u,ocr.all_data_rd.l3_miss.any_snoop:u,cycles:u \
    -o $OUT/$p.$v.rep$R.core taskset -c 2 $OUT/vm/$v $OUT/src/$p.sbc > $OUT/$p.$v.rep$R.out 2>&1
  EJS_PREFAULT_MB=16000 EJS_DISABLE_GC_PMU=1 perf stat -a -x, -e uncore_imc/cas_count_read/,uncore_imc/cas_count_write/ \
    -o $OUT/$p.$v.rep$R.imc taskset -c 2 $OUT/vm/$v $OUT/src/$p.sbc > /dev/null 2>&1
done; done; echo "rep $R done $(date +%T)"; done
