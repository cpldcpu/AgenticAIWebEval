#!/bin/bash
# Builds RIPTIDE: pictures, maps, song, the parts with their own code, packing, program. Usage: bash make.sh [options for tools/build.mjs]; ART=0 skips the pictures
set -e
cd "$(dirname "$0")"; mkdir -p gen
PY=${PYTHON:-python}; W=../../../plus4_work/tools; X=${EXOMIZER:-$W/exomizer/src/exomizer}; CC=${CC65_BIN:-$W/cc65/bin}
if [ "${ART:-1}" = 1 ]; then "$PY" art/pics.py & fi
"$PY" art/maps.py & "$PY" art/waves.py & "$PY" art/roto.py & "$PY" art/twist.py & [ -f music/song.py ] && "$PY" music/song.py; wait
for o in src/ov/*.s; do n=$(basename $o .s); "$CC/ca65" -g -I src/ov --bin-include-dir src/ov -o gen/$n.o $o; "$CC/ld65" -C src/ov/$n.cfg -Ln gen/$n.lbl -o gen/$n.bin gen/$n.o; done
pack() { "$X" mem -q -l none -o gen/$1.exo gen/$1.bin@$2 & }
pack wa 0x7000; pack wb 0x9c00; pack pic 0x8000; pack water 0x7a00; pack roto 0x6a00; pack twist 0x6a00; pack tower 0x8000
for f in tunnel planes pearl whirl mirror; do pack $f 0x5000; done
{ cat gen/logo.bin; head -c 2048 /dev/zero; cat gen/logo_c.bin; } > gen/last.bin; pack last 0x2000
wait
node ../../tools/build.mjs .. "$@"
