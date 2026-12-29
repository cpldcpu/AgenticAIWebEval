#!/bin/bash
# Builds the loader test: drive program, stream of TOTAL sectors, starter, disk image. TOTAL, LOAD (work in the interrupt) and the steps A B C D can be set from outside.
set -e
cd "$(dirname "$0")"; mkdir -p build; TOTAL=${TOTAL:-200}; T=../../c64_work/tools/cc65/bin; PY=${PYTHON:-python3}
printf 'TOTAL = %s\nLOAD = %s\nIL21 = %s\nIL19 = %s\nIL18 = %s\nIL17 = %s\n' $TOTAL ${LOAD:-40} ${A:-8} ${B:-7} ${C:-7} ${D:-7} > src/disk.inc
$T/ca65 -I src ../tools/drive.s -o build/drive.o; $T/ld65 -C ../tools/drive.cfg build/drive.o -o build/drive.bin
$T/ca65 -I src -I ../tools --bin-include-dir src -o build/main.o src/main.s; $T/ld65 -C ../../Latent_C64_onefile/tools/c64.cfg build/main.o -o build/main.bin -Ln build/main.lbl
"$PY" - $TOTAL <<'P'
import sys
open('build/stream.bin','wb').write(bytes((i&255)^(i>>8&255) for i in range(int(sys.argv[1])*256)))
open('build/loadtest.prg','wb').write(b'\x01\x08'+open('build/main.bin','rb').read())
P
"$PY" ../tools/mkd64.py build/loadtest.d64 "LATENT LOADTEST" "26" build/loadtest.prg "LOADTEST" build/stream.bin src/disk.inc
