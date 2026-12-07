#!/usr/bin/env bash
# run_out111.sh — 量 GiY worklist（待处理队列）和 remembered set 实际用到的最大项数，用来定大小规则。预取开着，PMU 关，各 1 次。
#   VM：out111/vm/{c,g}M{8192,4096}：大小规则（out111/tools/gc_aux_rule.h），CACHE_SIZE_KB = 8192 / 4096，
#       worklist 和 remembered set 都给得很宽（预算的 1/8），保证不会满；两边 young 一样大。
#   8192：KeepRate/TreeKeep k1、k4、k32 + AWFY 13 个；4096：KeepRate/TreeKeep k1、k32 + Storage Havlak DeltaBlue CD（看峰值是不是跟 young 成比例）。
cd "$(dirname "$0")" || exit 1
OUT=out111
echo "prefetch MSR at start: cpu2=$(sudo -n python3 -I out110/msr1a4.py 2) cpu8=$(sudo -n python3 -I out110/msr1a4.py 8)"
declare -A MB=([Storage]=63000 [Havlak]=35400 [CD]=9700 [Mandelbrot]=100 [NBody]=400 [DeltaBlue]=1700 [Sieve]=2500 [Bounce]=200)
src() { [ $1 = TreeKeep ] && echo out99/src || echo out96/src; }
one() { EJS_PREFAULT_MB=$2 EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$1 $3 > $OUT/run/$4.$1.out 2>&1; }
for B in 8192 4096; do
  if [ $B = 8192 ]; then KS="1 4 32"; AW="Storage Havlak DeltaBlue CD Sieve NBody Mandelbrot Bounce Richards List Towers Permute Queens"
  else KS="1 32"; AW="Storage Havlak DeltaBlue CD"; fi
  for p in KeepRate TreeKeep; do for k in $KS; do for v in cM$B gM$B; do one $v 16000 $(src $p)/${p}_k$k.sbc ${p}_k$k; done; done; done
  for b in $AW; do for v in cM$B gM$B; do one $v ${MB[$b]:-100} benchmarks/$b.sbc $b; done; echo "$B $b done $(date +%T)"; done
done
echo "ALL DONE $(date +%T) MSR cpu2=$(sudo -n python3 -I out110/msr1a4.py 2)"
