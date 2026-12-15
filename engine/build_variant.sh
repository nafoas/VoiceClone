#!/usr/bin/env bash
# [bun] Build an engine VARIANT for the resolution test (ONE_MOUTH_WORKPLAN Step 2): a different internal sample
# rate and/or a finer tube. The default engine (engine/build.sh) is untouched.
#   bash engine/build_variant.sh SR PHARYNX MOUTH  ->  engine/build/libVocalTractLabApi_bun_sr{SR}_s{PHARYNX+MOUTH}.so
set -euo pipefail
SR=${1:-44100}; PH=${2:-16}; MO=${3:-24}
cd "$(dirname "$0")/VocalTractLabBackend"
mkdir -p ../build
OUT=../build/libVocalTractLabApi_bun_sr${SR}_s$((PH+MO)).so
g++ -std=c++17 -O3 -fPIC -shared -D_USE_MATH_DEFINES -D_CRT_SECURE_NO_WARNINGS \
    -DBUN_SAMPLING_RATE=$SR -DBUN_PHARYNX_SECTIONS=$PH -DBUN_MOUTH_SECTIONS=$MO \
    -I include -I include/VocalTractLabApi \
    src/VocalTractLabBackend/*.cpp src/VocalTractLabApi/VocalTractLabApi.cpp -o $OUT
echo "built $OUT"
