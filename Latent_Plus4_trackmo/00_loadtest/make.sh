#!/bin/bash
# Builds the loader test: drive program, stream of TOTAL sectors, starter, disk image. TOTAL and the steps A B C D can be set from outside.
set -e
cd "$(dirname "$0")"; mkdir -p build; TOTAL=${TOTAL:-200}; T=../../plus4_work/tools/cc65/bin; PY=${PYTHON:-python}
printf 'TOTAL = %s\nIL21 = %s\nIL19 = %s\nIL18 = %s\nIL17 = %s\n' $TOTAL ${A:-5} ${B:-5} ${C:-5} ${D:-5} > src/disk.inc
$T/ca65 -I src ../tools/drive.s -l build/drive.lst -o build/drive.o; $T/ld65 -C ../tools/drive.cfg build/drive.o -o build/drive.bin
$T/ca65 -D D1551 -I src ../tools/drive.s -l build/drive51.lst -o build/drive51.o; $T/ld65 -C ../tools/drive.cfg build/drive51.o -o build/drive51.bin; wc -c build/drive*.bin | head -2
node ../../Latent_Plus4_onefile/tools/build.mjs . --raw
"$PY" - $TOTAL <<'P'
import sys
b=bytes((i&255)^(i>>8&255) for i in range(int(sys.argv[1])*256))
open('build/stream.bin','wb').write(b)
P
"$PY" ../tools/mkd64.py build/loadtest.d64 "LATENT LOADTEST" "26" build/loadtest.prg "LOADTEST" build/stream.bin src/disk.inc
