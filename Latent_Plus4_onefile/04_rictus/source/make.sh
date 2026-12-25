#!/bin/bash
# Builds RICTUS: pictures, column, samples and curves, choreography, song, packing, program. Usage: bash make.sh [options for tools/build.mjs]; ART=0 skips the pictures
set -e
cd "$(dirname "$0")"; mkdir -p gen
PY=${PYTHON:-python}; W=../../../plus4_work/tools; X=${EXOMIZER:-$W/exomizer/src/exomizer}
if [ "${ART:-1}" = 1 ]; then for n in grin title weep rage latent; do "$PY" art/pics.py $n & done; fi
"$PY" art/twist.py; "$PY" art/data.py; "$PY" art/show.py & "$PY" music/song.py & wait
pack() { "$X" mem -q -l none -o gen/$1.exo gen/$1.bin@$2 & }
for n in title weep rage latent; do pack $n 0x2140; done
k=0; for a in 0x2000 0x6000 0x8000 0xa000 0xc000; do pack tw2_$k $a; k=$((k+1)); done
wait
node ../../tools/build.mjs .. "$@"
