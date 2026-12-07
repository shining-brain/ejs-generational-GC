#!/usr/bin/env bash
# run_out68.sh — same test as out65 (cur vs pad, 5 runs) but with VMs built without -pg.
cd "$(dirname "$0")" || exit 1
OUT=out68
for R in $(seq 1 5); do
    for F in cur pad; do
        taskset -c 2 $OUT/vm/giy896 out65/sbc/$F.sbc > "$OUT/$F.giysbf.rep$R.out" 2>&1
        taskset -c 2 $OUT/vm/che896 out65/sbc/$F.sbc > "$OUT/$F.cheney.rep$R.out" 2>&1
    done
done
echo done $(date +%T)
