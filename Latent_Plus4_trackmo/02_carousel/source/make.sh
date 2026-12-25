#!/usr/bin/env bash
# Builds CAROUSEL: the eight worlds, the player, the disk build/carousel.d64.   bash make.sh [--release]: also copies it to ../carousel.d64
# Needs the tools of ../../../Latent_Plus4_onefile/tools/setup.sh and Python with numpy, scipy and Pillow. P4TOOLS names another tools folder, PYTHON another Python.
set -euo pipefail
cd "$(dirname "$0")"; PY=${PYTHON:-$(command -v python3 || command -v python)}; mkdir -p build
"$PY" convert.py 0 1 2 3 & a=$!; "$PY" convert.py 4 5 6 7; wait $a
"$PY" build.py
[ "${1:-}" != --release ] || cp build/carousel.d64 ../carousel.d64
