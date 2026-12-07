#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1
OUT="${1:-out65}"
mkdir -p "$OUT/sbc"

cp benchmarks/ReadBinaryTree.js "$OUT/sbc/cur.js"
sed 's/^var WALKS = \(.*\);/var WALKS = \1;\nvar pad = {};/' benchmarks/ReadBinaryTree.js > "$OUT/sbc/pad.js"
for F in cur pad; do
    java -jar ../ejsc/newejsc.jar benchmarks/harness.js "$OUT/sbc/$F.js" -O -o "$OUT/sbc/$F.sbc" || exit 1
done

for R in $(seq 1 10); do
    for F in cur pad; do
        echo "rep $R $F  $(date +%T)"
        taskset -c 2 out50/ejsvm_giysbf "$OUT/sbc/$F.sbc" > "$OUT/$F.giysbf.rep$R.out" 2>&1
        taskset -c 2 out50/ejsvm_cheney "$OUT/sbc/$F.sbc" > "$OUT/$F.cheney.rep$R.out" 2>&1
    done
done
echo "done  $(date +%T)"
