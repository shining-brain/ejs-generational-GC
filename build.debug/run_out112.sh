#!/usr/bin/env bash
# run_out112.sh — "极限装进 L3"扫描。预取开着，一次只跑一个程序，core 2。
#   VM：out112/vm/cR$B / gR$B = cAVXp / gSFIAMs 加大小规则（out112/tools/gc_aux_rule.h，worklist = 预算/16，remembered set = 预算/16，
#       hash = remembered set 项数/2 取 2 的幂，Cheney 填充 = worklist + 72 KB），CACHE_SIZE_KB = $B，两边 young 一样大。
#   预算 B：4096 5120 6144 7168 8192 9216 10240（KB）。L2 1 MB / 核，L3 8.25 MB（不包含 L2 的内容）。
#   程序：KeepRate/TreeKeep k1 k4 k32，Storage，DeltaBlue，CD。
#   第 1 轮：VM 自带 PMU 开，3 个计数器换成（EJS_GC_PMU_EVENTS，输出里还用旧名字）：
#     "L2_LINES_IN.ALL" 行 = LONGEST_LAT_CACHE.MISS（L3 缺失）；"L2_RFO_MISS(write)" 行 = OCR.ALL_RFO.L3_MISS（写之前从 DRAM 读）；
#     "L2_DEMAND_RD_MISS" 行 = OCR.ALL_DATA_RD.L3_MISS（读，从 DRAM 来，包括预取）。都分 GC / mutator，只算用户态。
#   第 2 轮：PMU 关，只看时间。
cd "$(dirname "$0")" || exit 1
OUT=out112
MSR="sudo -n python3 -I $OUT/msr1a4.py"
echo "prefetch MSR at start: cpu2=$($MSR 2) cpu8=$($MSR 8)"
declare -A MB=([Storage]=63000 [CD]=9700 [DeltaBlue]=1700)
BS="4096 5120 6144 7168 8192 9216 10240"
PROGS="KeepRate_k1 KeepRate_k4 KeepRate_k32 TreeKeep_k1 TreeKeep_k4 TreeKeep_k32 Storage DeltaBlue CD"
sbc() { case $1 in TreeKeep_*) echo out99/src/$1.sbc;; KeepRate_*) echo out96/src/$1.sbc;; *) echo benchmarks/$1.sbc;; esac; }
mb() { echo ${MB[$1]:-16000}; }
mkdir -p $OUT/pmu $OUT/time
for p in $PROGS; do for B in $BS; do for v in cR$B gR$B; do
  EJS_GC_PMU_EVENTS="0x412e,0x1b7:0x3FBC000122,0x1bb:0x3FBC000491" EJS_PREFAULT_MB=$(mb $p) taskset -c 2 $OUT/vm/$v $(sbc $p) > $OUT/pmu/$p.$v.out 2>&1
done; done; echo "round1 $p done $(date +%T)"; done
for p in $PROGS; do for B in $BS; do for v in cR$B gR$B; do
  EJS_DISABLE_GC_PMU=1 EJS_PREFAULT_MB=$(mb $p) taskset -c 2 $OUT/vm/$v $(sbc $p) > $OUT/time/$p.$v.out 2>&1
done; done; echo "round2 $p done $(date +%T)"; done
echo "ALL DONE $(date +%T) MSR cpu2=$($MSR 2) cpu8=$($MSR 8)"
