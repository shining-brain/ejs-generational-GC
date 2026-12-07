#!/usr/bin/env bash
# run_out84.sh REPS — 6 GC-heavy AWFY with old-space pages prepared before the program starts (OLD_PREFAULT).
#   One program at a time, core 2, PMU off. Young 0.5 MB, same weak rule.
#   VMs: cNp896 = Cheney + OLD_PREFAULT, gSFp896 = GiYSBF + GIY_WEAK_AS_STRONG + GIY_GC_FASTPATH + OLD_PREFAULT.
#   EJS_PREFAULT_MB per benchmark = peak memory measured under Cheney (out83/rss) + 5%, at most 63000
#   (GiY prepares this much in each of its two old-space halves, each half is 64 GB).
cd "$(dirname "$0")" || exit 1
OUT=out84; REPS="${1:-2}"
mkdir -p $OUT/vm; cp -n out83/vm/cNp896 out83/vm/gSFp896 $OUT/vm/
declare -A MB=([Storage]=63000 [Havlak]=35400 [CD]=9700 [Mandelbrot]=100 [NBody]=400 [DeltaBlue]=1700)
for R in $(seq 1 "$REPS"); do for b in Storage Havlak CD Mandelbrot NBody DeltaBlue; do for v in cNp896 gSFp896; do
    EJS_PREFAULT_MB=${MB[$b]} EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v benchmarks/$b.sbc > $OUT/$b.$v.rep$R.out 2>&1
done; echo "$b rep $R done $(date +%T)"; done; done
