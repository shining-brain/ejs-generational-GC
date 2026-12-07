#!/usr/bin/env bash
# run_out110.sh — young 调大到约 3.6 MB（CACHE_SIZE_KB=4096：超过 L2 1 MB、装得进 L3 8.25 MB），预取开着。
#   VM：cAVXp4096 / gSFIAMs4096（和 cAVXp896 / gSFIAMs896 只差 CACHE_SIZE_KB）。一次只跑一个程序，core 2。
#   A. 时间（PMU 关）：KeepRate/TreeKeep k1..k32 各 3 次；AWFY 13 个各 2 次。
#   B. 缓存行（PMU 开，L2_LINES_IN 分 GC/mutator）：KeepRate/TreeKeep k1、k32，AWFY 13 个，各 1 次。
#   C. 对照：同样的 PMU 测量，用 896 的两个 VM 跑 AWFY 13 个，各 1 次。
cd "$(dirname "$0")" || exit 1
OUT=out110
MSR="sudo -n python3 -I $OUT/msr1a4.py"
echo "prefetch MSR 0x1A4 at start: cpu2=$($MSR 2) cpu8=$($MSR 8) (0x0 = all prefetchers on)"
declare -A MB=([Storage]=63000 [Havlak]=35400 [CD]=9700 [Mandelbrot]=100 [NBody]=400 [DeltaBlue]=1700 [Sieve]=2500 [Bounce]=200)
AW="Storage Havlak DeltaBlue CD Sieve NBody Mandelbrot Bounce Richards List Towers Permute Queens"
src() { [ $1 = TreeKeep ] && echo out99/src || echo out96/src; }
mkdir -p $OUT/time $OUT/pmu $OUT/pmu896
for R in 1 2 3; do for p in KeepRate TreeKeep; do for k in 1 2 4 8 16 32; do for v in cAVXp4096 gSFIAMs4096; do
  EJS_PREFAULT_MB=16000 EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v $(src $p)/${p}_k$k.sbc > $OUT/time/${p}_k$k.$v.rep$R.out 2>&1
done; done; done; echo "A tree/keep rep $R done $(date +%T)"; done
for R in 1 2; do for b in $AW; do for v in cAVXp4096 gSFIAMs4096; do
  EJS_PREFAULT_MB=${MB[$b]:-100} EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v benchmarks/$b.sbc > $OUT/time/$b.$v.rep$R.out 2>&1
done; echo "A $b rep $R done $(date +%T) (cpu2 MSR=$($MSR 2))"; done; done
for p in KeepRate TreeKeep; do for k in 1 32; do for v in cAVXp4096 gSFIAMs4096; do
  EJS_PREFAULT_MB=16000 taskset -c 2 $OUT/vm/$v $(src $p)/${p}_k$k.sbc > $OUT/pmu/${p}_k$k.$v.out 2>&1
done; done; done
for b in $AW; do for v in cAVXp4096 gSFIAMs4096; do
  EJS_PREFAULT_MB=${MB[$b]:-100} taskset -c 2 $OUT/vm/$v benchmarks/$b.sbc > $OUT/pmu/$b.$v.out 2>&1
done; echo "B $b done $(date +%T)"; done
for b in $AW; do for v in cAVXp896 gSFIAMs896; do
  EJS_PREFAULT_MB=${MB[$b]:-100} taskset -c 2 $OUT/vm/$v benchmarks/$b.sbc > $OUT/pmu896/$b.$v.out 2>&1
done; echo "C $b done $(date +%T)"; done
echo "ALL DONE $(date +%T) prefetch MSR cpu2=$($MSR 2) cpu8=$($MSR 8)"
