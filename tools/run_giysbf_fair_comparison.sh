#!/usr/bin/env bash
set -u
set -o pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BUILD_DIR="$ROOT/build.debug"
BENCH_DIR="$BUILD_DIR/benchmarks"
OUT_BASE="${1:-$ROOT/out30_giysbf_fair_comparison}"

CACHE_SIZE_KB_VALUE=896

CONFIGS=(
  cheney_fair
  giysbf_staging_fair
  giysbf_nostaging_fair
)

BENCHMARKS=(
  Bounce
  CD
  DeltaBlue
  Havlak
  List
  Mandelbrot
  NBody
  Permute
  Queens
  Richards
  Sieve
  Storage
  Towers
)

mkdir -p "$OUT_BASE"

build_config() {
  local config="$1"
  local config_dir="$OUT_BASE/$config"
  mkdir -p "$config_dir"

  echo "[$(date -Is)] build $config"
  (
    cd "$BUILD_DIR" || exit 1
    make clean
    
    BASE_FLAGS="-O2 -DNDEBUG -UDEBUG -DJS_SPACE_BYTES=10485760*10 -Dinline="
    
    if [[ "$config" == "cheney_fair" ]]; then
      make OPT_GC=cache_cheney \
        CACHE_SIZE_KB="$CACHE_SIZE_KB_VALUE" \
        CPPFLAGS="$BASE_FLAGS -DCHENEY_LOCAL_PADDING_BYTES=143606" \
        -j4
    elif [[ "$config" == "giysbf_staging_fair" ]]; then
      make OPT_GC=giy \
        CACHE_SIZE_KB="$CACHE_SIZE_KB_VALUE" \
        CPPFLAGS="$BASE_FLAGS -DGIYSBF_STAGING -DGIY_LOCAL_PADDING_BYTES=86262" \
        -j4
    elif [[ "$config" == "giysbf_nostaging_fair" ]]; then
      make OPT_GC=giy \
        CACHE_SIZE_KB="$CACHE_SIZE_KB_VALUE" \
        CPPFLAGS="$BASE_FLAGS -DGIYSBF_NO_STAGING -DGIY_LOCAL_PADDING_BYTES=94454" \
        -j4
    fi
  ) > "$config_dir/build.log" 2>&1

  local build_status=$?
  if [[ "$build_status" != "0" ]]; then
    echo "[$(date -Is)] build failed config=$config status=$build_status"
    return "$build_status"
  fi
  cp "$BUILD_DIR/ejsvm" "$config_dir/ejsvm_$config"
}

run_benchmark() {
  local config="$1"
  local bench="$2"
  local config_dir="$OUT_BASE/$config"
  local out_file="$config_dir/${bench}.out"
  local time_file="$config_dir/${bench}.time"
  local status_file="$config_dir/${bench}.status"

  echo "[$(date -Is)] run config=$config bench=$bench"
  (
    cd "$BENCH_DIR" || exit 1
    # Run once to warm up? No, usually eJS benchmarks are run once with profiling or multiple times for average.
    # We'll run once and capture the output which includes GC logs.
    if command -v taskset >/dev/null 2>&1; then
      /usr/bin/time -p taskset -c 0 "$config_dir/ejsvm_$config" --gc-prof "${bench}.sbc" > "$out_file" 2> "$time_file"
    else
      /usr/bin/time -p "$config_dir/ejsvm_$config" --gc-prof "${bench}.sbc" > "$out_file" 2> "$time_file"
    fi
  )
  local status=$?
  echo "$status" > "$status_file"
  echo "[$(date -Is)] done config=$config bench=$bench status=$status"
}

for config in "${CONFIGS[@]}"; do
  build_config "$config" || exit $?
  for bench in "${BENCHMARKS[@]}"; do
    run_benchmark "$config" "$bench"
  done
done

echo "[$(date -Is)] all done OUT_BASE=$OUT_BASE"
