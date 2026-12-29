#!/usr/bin/env bash
# Builds FLYBACK: song, the parts' tables and pictures, then the disk build/flyback.d64.   bash make.sh [--release]: also copies it to ../flyback.d64
# Needs cc65 and Exomizer (../../../Latent_C64_onefile/tools/setup.sh, or C64TOOLS and EXOMIZER), Python with numpy, Pillow and cairocffi, and the fonts named in parts/title and parts/room.
set -euo pipefail
cd "$(dirname "$0")"; PY=${PYTHON:-python3}; mkdir -p gen build
"$PY" song/song.py                                      # first: the parts use its bars
for p in beam title board filament yoke phosphor lines room; do "$PY" parts/$p/gen.py; done
"$PY" build.py
[ "${1:-}" != --release ] || cp build/flyback.d64 ../flyback.d64
