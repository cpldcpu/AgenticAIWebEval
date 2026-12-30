#!/usr/bin/env bash
# Builds the Atari ST tools into atarist_work/tools (gitignored): LatentCapST on Hatari's cycle-exact core.
#   bash tools/setup.sh          needs git, cmake, make and gcc; the demos also need binutils for the 68000
#                                (Debian, Ubuntu: apt install binutils-m68k-linux-gnu; another prefix: M68K=m68k-elf-)
#   bash tools/setup.sh web      builds the website's core site/atarist/stemu.js as well; takes emcc from the PATH, else downloads Emscripten
# The TOS is EmuTOS 1.3 (GPL), site/atarist/etos192uk.img. Atari's own TOS is copyrighted: never commit it here.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../.." && pwd)"; mkdir -p "$ROOT/atarist_work/tools"; cd "$ROOT/atarist_work/tools"
HATARI=7deb4ff4c41bfafcf0cd5f0da0281d5e10269ef1; LIBRETRO=0dba3604873f41c37cd166dfb700a335743cc343; EM=3.1.61
JOBS="$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 4)"; EMU="$HERE/emu"; H=hatari/src
fetch() { [ -d "$1" ] && return; git init -q "$1"; git -C "$1" fetch -q --depth 1 "$2" "$3"; git -C "$1" -c advice.detachedHead=false checkout -q FETCH_HEAD; }
if [ ! -d hatari ]; then fetch hatari https://github.com/hatari/hatari $HATARI; sed -i 's/ -s USE_SDL=2 -s USE_ZLIB=1//' hatari/CMakeLists.txt; fi   # the libretro front end needs neither
fetch libretro-common https://github.com/libretro/libretro-common $LIBRETRO
command -v "${M68K:-m68k-linux-gnu-}as" >/dev/null || echo "note: ${M68K:-m68k-linux-gnu-}as is missing, build.mjs needs it"
OPT="-DENABLE_HATARI=OFF -DENABLE_TOOLS=OFF -DENABLE_DSP_EMU=OFF -DENABLE_LIBRETRO=ON -DLIBRETRO_INCLUDE_DIR=$PWD/libretro-common/include -DCMAKE_DISABLE_FIND_PACKAGE_ZLIB=ON -DCMAKE_DISABLE_FIND_PACKAGE_Capstone=ON -DCMAKE_DISABLE_FIND_PACKAGE_Udev=ON -DCMAKE_BUILD_TYPE=Release"
CORE="Core CoreHmsa Falcon UaeCpu Debug DebugUT UiRetro"
inc() { echo "-I$EMU -I$1 -I$1/src/cpu -I$H -I$H/includes -I$H/debug -I$H/cpu -I$H/retro -I$H/falcon -Ilibretro-common/include"; }
objects() { find "$1/src" -name '*.o' | grep -vE 'gencpu\.dir|build68k\.dir'; }
[ -e native/Makefile ] || cmake -S hatari -B native $OPT > native.log 2>&1 || { tail -20 native.log; exit 1; }
make -C native -j "$JOBS" $CORE > native.log 2>&1 || { tail -20 native.log; exit 1; }
gcc -O2 -w $(inc native) "$EMU/LatentCapST.c" "$EMU/machine.c" $(objects native) -o LatentCapST -lm
echo "ready: $PWD/LatentCapST"
[ "${1:-}" = web ] || exit 0
if ! command -v emcc >/dev/null; then
  [ -d emsdk ] || { git clone -q --depth 1 https://github.com/emscripten-core/emsdk; ( cd emsdk; ./emsdk install $EM; ./emsdk activate $EM ); }
  source emsdk/emsdk_env.sh
fi
[ -e web/Makefile ] || emcmake cmake -S hatari -B web $OPT -DENABLE_TRACING=OFF > web.log 2>&1 || { tail -20 web.log; exit 1; }
emmake make -C web -j "$JOBS" $CORE > web.log 2>&1 || { tail -20 web.log; exit 1; }
python3 "$EMU/slim.py" web/src/cpu/cpustbl.c web/slim.c
emcc -Oz -w $(inc web) "$EMU/web.c" "$EMU/machine.c" web/slim.c $(objects web | grep -v 'cpustbl') -o "$ROOT/site/atarist/stemu.js" \
  -s SINGLE_FILE=1 -s MODULARIZE=1 -s EXPORT_NAME=STEmu -s ENVIRONMENT=web,node -s ALLOW_MEMORY_GROWTH=1 -s FILESYSTEM=1 \
  -s EXPORTED_FUNCTIONS=_web_start,_web_frame,_web_running,_web_width,_web_height,_web_pixels,_web_audio,_web_key,_malloc,_free -s EXPORTED_RUNTIME_METHODS=UTF8ToString,HEAPU8,HEAPF32
ls -l "$ROOT/site/atarist/stemu.js"
