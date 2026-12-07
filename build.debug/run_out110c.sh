#!/usr/bin/env bash
# run_out110c.sh — Havlak 用 gSFIAMsq4096 还是 worklist 满（14336 项）。gSFIAMsh4096：GIY_GC_STACK_BYTES=524288（65536 项）、
#   GIY_LOCAL_PADDING_BYTES=0、GiY 的 CACHE_SIZE_KB=4496（多 400 KB 正好给 worklist），所以 young 还是 3732.63 KB。
#   rep1 = out110/check/Havlak.h.out（试跑，同样条件）。这里补 rep2 和 PMU 1 次。
cd "$(dirname "$0")" || exit 1
OUT=out110
EJS_PREFAULT_MB=35400 EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/gSFIAMsh4096 benchmarks/Havlak.sbc > $OUT/time/Havlak.gSFIAMsh4096.rep2.out 2>&1
EJS_PREFAULT_MB=35400 taskset -c 2 $OUT/vm/gSFIAMsh4096 benchmarks/Havlak.sbc > $OUT/pmu/Havlak.gSFIAMsh4096.out 2>&1
echo "DONE $(date +%T) MSR cpu2=$(sudo -n python3 -I $OUT/msr1a4.py 2)"
