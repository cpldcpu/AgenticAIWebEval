#!/bin/bash
# bash mk.sh 420: solution sol420.bin(.gz) -> routines, frame lists, assets -> source/src -> build/s420.prg
# Needs g++, Python with NumPy and Pillow, the DejaVu fonts, binutils for the 68000. A new solution: see readme.md
set -e; cd "$(dirname "$0")"; N=$1; D="$(cd ../.. && pwd)"; R="$(dirname "$D")"; mkdir -p o "$D/source/src"
[ -f sol$N.bin ] || gunzip -k sol$N.bin.gz
[ -x emit ] || g++ -O2 -std=c++17 -pthread emit.cpp -o emit
python3 song.py
./emit $N sol$N.bin; python3 assets.py $N; cp body.s loader.s song.inc cols.bin o/; cd o; A=m68k-linux-gnu-
v(){ sed -n "s/.*\.equ $1,//p" gen.inc; }; M=$(v MSIZE); O=$(v OSIZE); T=$(v TABLEN)
MV=$((0x800)); SCR0=$(( (MV+M+255)&~255 )); MH=$((SCR0+32000)); M0=$((MH+M)); MP=$((M0+M)); O0=$((MP+M)); OP=$((O0+O)); OV=$((OP+O)); OH=$((OV+O)); TAB0=$((OH+O)); TAB1=$((TAB0+T/2)); BODY=$(((TAB0+T+3)&~3)); SCR1=$((0x78200))
[ $SCR0 -le $((0x7ff0)) ] || { echo "MOVE bank too big"; exit 1; }
for x in MV SCR0 MH M0 MP O0 OP OV OH TAB0 TAB1 BODY SCR1; do printf '\t.equ %s,%d\n' $x ${!x}; done > map.inc
${A}as -mcpu=68000 --register-prefix-optional $DEFS -o body.o body.s
${A}ld -N --no-warn-rwx-segments -Ttext $(printf 0x%x $BODY) -e $(printf 0x%x $BODY) -o body.elf body.o; ${A}objcopy -O binary -j .text body.elf body.bin
FR=$(( 0x$(${A}nm body.elf | awk '$3=="frames"{print $1}') )); FL=$(v FRLEN); BL=$(stat -c%s body.bin); [ $((BL&1)) = 0 ] || { printf '\0' >> body.bin; BL=$((BL+1)); }
cat logo.bin start.bin ball.bin strip.bin > once.bin; [ $(stat -c%s once.bin) -le $M ] || { echo once; exit 1; }; printf '\t.equ BODYLEN,%d\n\t.equ FRAMES,%d\n\t.equ ONCELEN,%d\n' $BL $FR $(stat -c%s once.bin) > body.inc
printf 'M %d O %d body %x+%d frames %x..%x of 78200: %d bytes free\n' $M $O $BODY $BL $FR $((FR+FL)) $((SCR1-FR-FL)); [ $((FR+FL)) -le $SCR1 ] || { echo TOO BIG; exit 1; }
cp loader.s "$D"/source/src/main.s; cp gen.inc map.inc body.inc *.bin "$D"/source/src/; rm -f "$D"/source/src/ref.bin
cd "$R"; node tools/build.mjs "$(basename "$D")" --disk || true
