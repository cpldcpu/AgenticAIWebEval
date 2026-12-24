#!/bin/bash
# Builds KELVIN: pictures (only with --art), song, packed parts, program. Usage: bash make.sh [--art] [options for tools/build.mjs]
set -e
cd "$(dirname "$0")"
PY=${PYTHON:-python}; X=${EXOMIZER:-../../../plus4_work/tools/exomizer/src/exomizer}
if [ "$1" = --art ]; then
  shift; mkdir -p gen; "$PY" -c "import sys; sys.path.insert(0,'art'); import font; open('gen/font.bin','wb').write(bytes(font.data()))"
  pids=(); for a in "plates.py ice" "plates.py shaft" "plates.py sun" "plates.py cast" "heat.py mould" "heat.py dragon" "rod.py"; do "$PY" art/$a & pids+=($!); done
  for p in "${pids[@]}"; do wait $p; done
fi
"$PY" music/song.py
pack() { [ gen/$1.exo -nt gen/$1.bin ] && [ gen/$1.exo -nt make.sh ] || "$X" mem -q -l none -o gen/$1.exo gen/$1.bin@$2; }
pack rod_bm 0x2000; pack shaft_bm 0x2000; pack shaft_da 0x4540
pack dragon_bm 0x5140; pack dragon_da 0x6f40; pack dragon_ev 0x4b40
for n in sun mould cast; do pack ${n}_bm 0x6000; pack ${n}_da 0x7e00; done       # unpacked while the part before is on, see c_script.s
pack pour_ev 0x9000; pack pour_nw $(printf '0x%x' $((0x9000 + $(wc -c < gen/pour_ev.bin))))
node ../../tools/build.mjs .. "$@"
