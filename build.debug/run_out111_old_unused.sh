#!/usr/bin/env bash
# run_out111.sh — 测"从 DRAM 搬了多少"：young 896 档（在 L2）和 4096 档（只能在 L3），预取开着。各 1 次，一次只跑一个程序，core 2。
#   VM：out111/vm/*e*，和 out110 的 VM 一样，只是 VM 自带的 GC PMU 可以用 EJS_GC_PMU_EVENTS 换计数器（patch_pmu_env.py）。
#     cAVXe896 / gSFIAMse896 = cAVXp896 / gSFIAMs896；cAVXe4096 / gSFIAMsqe4096 = cAVXp4096 / gSFIAMsq4096（worklist 14336 项，young 一样大）。
#     Havlak 4096 的 GiY 用 gSFIAMshe4096（= gSFIAMsh4096：worklist 65536 项，GiY cache 预算 +400 KB，young 还是 3732.63 KB）。
#   VM 自带 PMU 的 3 个计数器（分 GC / mutator，只算用户态）在输出里还用旧名字：
#     "L2_LINES_IN.ALL"    行 = LONGEST_LAT_CACHE.MISS（0x412e，L3 缺失）
#     "L2_RFO_MISS(write)" 行 = OCR.ALL_RFO.L3_MISS.ANY_SNOOP（写之前要从 DRAM 读那一行）
#     "L2_DEMAND_RD_MISS"  行 = OCR.ALL_DATA_RD.L3_MISS.ANY_SNOOP（读，包括预取，从 DRAM 来）
#   外面再用 perf stat -a 数内存控制器的读写次数（unc_m_cas_count.rd / .wr，每次 64 B，整个程序；NT 写也算在 wr 里）。
cd "$(dirname "$0")" || exit 1
OUT=out111
MSR="sudo -n python3 -I $OUT/msr1a4.py"
echo "prefetch MSR 0x1A4 at start: cpu2=$($MSR 2) cpu8=$($MSR 8) (0x0 = all prefetchers on)"
export EJS_GC_PMU_EVENTS="0x412e,0x1b7:0x3FBC000122,0x1bb:0x3FBC000491"
declare -A MB=([Storage]=63000 [Havlak]=35400 [CD]=9700 [Mandelbrot]=100 [NBody]=400 [DeltaBlue]=1700 [Sieve]=2500 [Bounce]=200)
AW="Storage Havlak DeltaBlue CD Sieve NBody Mandelbrot Bounce Richards List Towers Permute Queens"
src() { [ $1 = TreeKeep ] && echo out99/src || echo out96/src; }
one() {  # one VM PREFAULT_MB SBC OUTSTEM
  EJS_PREFAULT_MB=$2 perf stat -a -x, -e unc_m_cas_count.rd,unc_m_cas_count.wr -o $4.imc \
    taskset -c 2 $OUT/vm/$1 $3 > $4.out 2>&1
}
for Y in 896 4096; do
  if [ $Y = 896 ]; then VMS="cAVXe896 gSFIAMse896"; else VMS="cAVXe4096 gSFIAMsqe4096"; fi
  for p in KeepRate TreeKeep; do for k in 1 32; do for v in $VMS; do
    one $v 16000 $(src $p)/${p}_k$k.sbc $OUT/pmu/${p}_k$k.$v
  done; done; done; echo "$Y tree/keep done $(date +%T)"
  for b in $AW; do V2=$VMS; [ $Y = 4096 ] && [ $b = Havlak ] && V2="cAVXe4096 gSFIAMshe4096"; for v in $V2; do
    one $v ${MB[$b]:-100} benchmarks/$b.sbc $OUT/pmu/$b.$v
  done; echo "$Y $b done $(date +%T)"; done
done
echo "ALL DONE $(date +%T) prefetch MSR cpu2=$($MSR 2) cpu8=$($MSR 8)"
