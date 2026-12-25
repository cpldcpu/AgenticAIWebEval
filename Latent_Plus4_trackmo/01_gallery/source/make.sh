#!/usr/bin/env bash
# Builds GALLERY: song, labels, paintings, the rooms' tables, then the disk build/gallery.d64.   bash make.sh [--release]: also copies it to ../gallery.d64
# Needs the tools of ../../../Latent_Plus4_onefile/tools/setup.sh, Python with numpy, scipy and Pillow, and the font Georgia (FONT=file.ttf for another one).
set -euo pipefail
cd "$(dirname "$0")"; PY=${PYTHON:-python}; mkdir -p gen build
"$PY" music/song.py                                     # first: the others use its bars
pids=(); for g in labels.py art/paintings.py rooms/roll_gen.py rooms/{points,wire,planes,torus,twist,floor}/gen.py; do "$PY" $g > "build/$(echo $g | tr / _).log" 2>&1 & pids+=($!); done
for p in "${pids[@]}"; do wait "$p" || { cat build/*.log; echo "a generator failed"; exit 1; }; done
"$PY" build.py | tail -1
[ "${1:-}" != --release ] || cp build/gallery.d64 ../gallery.d64
