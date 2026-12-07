#!/usr/bin/env bash
# run_out96.sh — survival vs efficiency, GiY that keeps the staging rule (gSFIAMs896) vs Cheney (cNIp896).
#   Part A: KeepRate (small objects, 4 pointers, no arrays), KEEP_EVERY 1..32, both VMs, 3 runs each.
#   Part B: all 13 AWFY with gSFIAMs896, 2 runs each (Storage/CD reuse out95; Cheney reuses out93, same binary and setup).
#   Old pages prepared before the timer, one program at a time, core 2, PMU off.
cd "$(dirname "$0")" || exit 1
OUT=out96
for R in 1 2 3; do for k in 1 2 4 8 16 32; do for v in cNIp896 gSFIAMs896; do
  EJS_PREFAULT_MB=16000 EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v $OUT/src/KeepRate_k$k.sbc > $OUT/KeepRate_k$k.$v.rep$R.out 2>&1
done; echo "KeepRate k$k rep $R done $(date +%T)"; done; done
declare -A MB=([Storage]=63000 [Havlak]=35400 [CD]=9700 [Mandelbrot]=100 [NBody]=400 [DeltaBlue]=1700 [Sieve]=2500 [Bounce]=200)
for R in 1 2; do for b in Sieve Bounce List Queens Permute Towers Richards Havlak Mandelbrot NBody DeltaBlue; do
  EJS_PREFAULT_MB=${MB[$b]:-100} EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/gSFIAMs896 benchmarks/$b.sbc > $OUT/$b.gSFIAMs896.rep$R.out 2>&1
  echo "$b rep $R done $(date +%T)"
done; done
