#!/usr/bin/env bash
# build_giy_from_ejsvm.sh — 把 ejsvm/GiY.cc 用正式版的编译命令编成 VM。
#   用法（在哪个目录跑都行）：bash build.debug/build_giy_from_ejsvm.sh
#   编好的 VM：build.debug/giy_ejsvm/ejsvm
#
# 做了什么：
#   1. 第一次运行时，把正式版的编译目录 out135/vmsrc/gR9216 复制成 build.debug/giy_ejsvm/。
#   2. 每次运行：把 ejsvm/GiY.cc 复制进去，用正式版的编译命令（GiY.cmd）编，再链接。
#   3. ejsvm/GiY.cc 和正式版那份差两处，用 -include giy_compat.h 补上，不用改你的源码：
#      - 正式版第 1 行有 #include "gc_aux_rule.h"（按 cache 预算算辅助结构大小）；
#      - 正式版没开 ALLOC_SITE_CACHE，types.h 里就没有 AllocSite 这个类型，要补一个声明。
#   4. 编完跑一次 Smoke，打印结果，和正式版对比。
# 只换 GiY.cc。giy_dram_manager.cc、giy_rset.cc 用的还是正式版那两份。
set -e
B=$(cd "$(dirname "$0")" && pwd)          # build.debug
W=$B/giy_ejsvm
if [ ! -d "$W" ]; then
  cp -a "$B/out135/vmsrc/gR9216" "$W"
  printf '#include "gc_aux_rule.h"\ntypedef struct alloc_site AllocSite;\n' > "$W/giy_compat.h"
  echo "第一次运行：已复制正式版编译目录到 $W"
fi
cd "$W"
cp "$B/../ejsvm/GiY.cc" GiY.cc
rm -f GiY.o ejsvm                          # 编不过时，不会拿旧的 GiY.o 去链接
CMD=$(sed 's/ -o GiY.o GiY.cc/ -include giy_compat.h -o GiY.o GiY.cc/' GiY.cmd)
if ! eval "$CMD" > GiY.build.log 2>&1; then
  echo "编译失败，前几个错误："
  grep -m10 'error' GiY.build.log
  exit 1
fi
eval "$(grep '^gcc  -o ejsvm' build.log | tail -1)"
echo "编好：$W/ejsvm"
echo "--- Smoke 测试（正式版应输出 299999，Minor GC count: 2）---"
cd "$B"
EJS_DISABLE_GC_PMU=1 "$W/ejsvm" out137/smoke/Smoke.sbc 2>&1 | grep -E '^-?[0-9.]+$|Minor GC count'
