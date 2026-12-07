#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1
OUT="${1:-out66}"

for R in 1 2 3 4 5; do
    for F in node2_cur node2_pad node3_cur node3_pad mixed_cur mixed_pad; do
        echo "rep $R $F  $(date +%T)"
        taskset -c 2 out50/ejsvm_giysbf "$OUT/sbc/$F.sbc" > "$OUT/$F.giysbf.rep$R.out" 2>&1
        taskset -c 2 out50/ejsvm_cheney "$OUT/sbc/$F.sbc" > "$OUT/$F.cheney.rep$R.out" 2>&1
    done
done
echo "done  $(date +%T)"
