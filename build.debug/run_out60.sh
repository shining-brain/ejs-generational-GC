#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1
OUT="${1:-out60}"
mkdir -p "$OUT/sbc"

for O in 13 14 15; do
for N in 12 13 14; do
for W in 500 2000 8000; do
    NAME="o${O}_n${N}_w${W}"
    sed -e "s/^var OLD_DEPTH = .*/var OLD_DEPTH = $O;/" \
        -e "s/^var NEW_DEPTH = .*/var NEW_DEPTH = $N;/" \
        -e "s/^var WALKS = .*/var WALKS = $W;/" \
        -e 's/"ReadBinaryTree", 11, 200/"ReadBinaryTree", 3, 100/' \
        benchmarks/ReadBinaryTree.js > "$OUT/sbc/$NAME.js"
    java -jar ../ejsc/newejsc.jar benchmarks/harness.js "$OUT/sbc/$NAME.js" -O -o "$OUT/sbc/$NAME.sbc" || exit 1
done
done
done

for R in 1 2 3; do
    for f in "$OUT"/sbc/*.sbc; do
        NAME=$(basename "$f" .sbc)
        echo "rep $R $NAME  $(date +%T)"
        taskset -c 2 out50/ejsvm_giysbf "$f" > "$OUT/$NAME.giysbf.rep$R.out" 2>&1
        taskset -c 2 out50/ejsvm_cheney "$f" > "$OUT/$NAME.cheney.rep$R.out" 2>&1
    done
done
echo "done  $(date +%T)"
