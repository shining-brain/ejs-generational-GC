#!/usr/bin/env bash
# run_out89.sh REPS — 6 GC-heavy AWFY, fair Cheney vs GiY with one-pass copy for small objects too (GIY_FUSED_SMALL + GIY_FUSED_SMALL_NT), old pages prepared.
#   One program at a time, core 2, PMU off. Young 0.5 MB, same weak rule.
#   VMs: cNIp896, gSFIANp896 = gSFIAp896 + GIY_FUSED_SMALL + GIY_FUSED_SMALL_NT (both OLD_PREFAULT, same weak rule).
#   EJS_PREFAULT_MB per benchmark = peak memory measured under Cheney (out83/rss) + 5%, at most 63000
#   (GiY prepares this much in each of its two old-space halves, each half is 64 GB).
cd "$(dirname "$0")" || exit 1
OUT=out89; REPS="${1:-2}"
mkdir -p $OUT/vm; true
declare -A MB=([Storage]=63000 [Havlak]=35400 [CD]=9700 [Mandelbrot]=100 [NBody]=400 [DeltaBlue]=1700)
for R in $(seq 1 "$REPS"); do for b in Storage Havlak CD Mandelbrot NBody DeltaBlue; do for v in cNIp896 gSFIANp896; do
    EJS_PREFAULT_MB=${MB[$b]} EJS_DISABLE_GC_PMU=1 taskset -c 2 $OUT/vm/$v benchmarks/$b.sbc > $OUT/$b.$v.rep$R.out 2>&1
done; echo "$b rep $R done $(date +%T)"; done; done
