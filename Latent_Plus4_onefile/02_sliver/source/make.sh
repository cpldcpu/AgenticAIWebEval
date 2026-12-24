#!/bin/bash
# Builds SLIVER: shapes, pictures, song, packed parts, program. Usage: bash make.sh [options for tools/build.mjs]
set -e
cd "$(dirname "$0")"; mkdir -p gen
PY=${PYTHON:-python}; X=${EXOMIZER:-../../../plus4_work/tools/exomizer/src/exomizer}
"$PY" art/shapes.py & "$PY" art/pics.py & "$PY" music/song.py & "$PY" art/tiger.py & for j in 1 2 3 4; do wait -n; done
"$PY" -c "import sys; sys.path.insert(0,'art'); import font; open('gen/font.bin','wb').write(bytes(font.data()))"
pack() { "$X" mem -q -l none -o gen/$1.exo gen/$1.bin@$2 & }
a=0x5a00; b=0x6b00
for f in sheet cube morph board gem glass ribbon star let0 let1 let2 let3 let4 let5 last; do pack $f $a; t=$a; a=$b; b=$t; done      # two buffers in turn
for f in title rings logo; do pack $f 0x2000; done
wait
node ../../tools/build.mjs .. "$@"
