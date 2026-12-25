#!/usr/bin/env bash
# Builds the Plus/4 tools into plus4_work/tools (gitignored): cc65 (ca65, ld65), Exomizer and LatentCapP4 on plus4emu's TED core.
#   bash tools/setup.sh          needs git, make, python and a C++20 gcc (MSYS2 ucrt64 on Windows)
#   bash tools/setup.sh web      builds the website's player site/plus4/p4emu.js as well; downloads Emscripten (1 to 2 GB)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$HERE/../.."; mkdir -p "$ROOT/plus4_work/tools/capbuild"; cd "$ROOT/plus4_work/tools"
CC=568b49d4794efd9e65b376452a2ea2883dde4363; EXO=ba91318e02bc0f69e437379a84348d416c4a19aa; P4=939e65233b227a47e5523eca149de8247176e28f; EM=7.0.5
JOBS=6; EMU="../../Latent_Plus4_onefile/tools/emu"; SRC=plus4emu/src; O=capbuild; PY="${PYTHON:-$(command -v python3 || command -v python)}"
fetch() { [ -d "$1" ] && return; git init -q "$1"; git -C "$1" fetch -q --depth 1 "$2" "$3"; git -C "$1" -c advice.detachedHead=false checkout -q FETCH_HEAD; }
have() { [ -e "$1" ] || [ -e "$1.exe" ]; }
fetch cc65 https://github.com/cc65/cc65 $CC; have cc65/bin/ld65 || make -C cc65 -j $JOBS bin
fetch exomizer https://bitbucket.org/magli143/exomizer.git $EXO; have exomizer/src/exomizer || make -C exomizer/src
fetch plus4emu https://github.com/istvan-v/plus4emu $P4
cc65/bin/ca65 $EMU/boot.s -o $O/boot.o65; cc65/bin/ld65 -C $EMU/boot.cfg $O/boot.o65 -o $O/boot.rom
"$PY" -c "b=open('$O/boot.rom','rb').read(); open('$O/bootrom.h','w').write('static const unsigned char bootrom[%d]={%s};\n'%(len(b),','.join(map(str,b))))"
CORE="$(for f in cpu cpuoptbl bplist fileio memory render ted_api ted_init ted_main ted_read ted_snd ted_write vc1541 vc1551 d64image via6522; do echo $SRC/$f.cpp; done) $EMU/system_stub.cpp"
FLAGS="-std=c++20 -O2 -D_USE_MATH_DEFINES -w -I$SRC -I$O"
compile() { local cxx=$1 ext=$2; shift 2; printf '%s\n' "$@" | xargs -P $JOBS -I{} sh -c "$cxx $FLAGS -c {} -o $O/\$(basename {} .cpp).$ext"; }
objects() { local ext=$1 f; shift; for f in "$@"; do echo "$O/$(basename "$f" .cpp).$ext"; done; }
compile g++ o $CORE $EMU/LatentCapP4.cpp
case "$(uname -s)" in MINGW*|MSYS*) STATIC=-static;; *) STATIC=;; esac
g++ $STATIC -o $O/LatentCapP4 $(objects o $CORE LatentCapP4.cpp)
echo "ready: $PWD/$O"
[ "${1:-}" = web ] || exit 0
[ -d emsdk ] || { git clone -q --depth 1 https://github.com/emscripten-core/emsdk; ( cd emsdk; "$PY" emsdk.py install $EM; "$PY" emsdk.py activate $EM ); }
export EM_CONFIG="$PWD/emsdk/.emscripten"; printf '#!/bin/sh\nexec "%s" emsdk/upstream/emscripten/em++.py "$@"\n' "$PY" > $O/empp; EMPP="sh $O/empp"; mkdir -p "$ROOT/site/plus4"
compile "$EMPP -fexceptions" eo $CORE $EMU/web.cpp
$EMPP -O2 -fexceptions $(objects eo $CORE web.cpp) -o "$ROOT/site/plus4/p4emu.js" -sSINGLE_FILE=1 -sMODULARIZE=1 -sEXPORT_NAME=P4Emu -sENVIRONMENT=web -sALLOW_MEMORY_GROWTH=1 \
  -sEXPORTED_FUNCTIONS=_p4_new,_p4_start,_p4_frame,_p4_pixels,_p4_audio,_p4_key,_malloc,_free -sEXPORTED_RUNTIME_METHODS=HEAPU8,HEAPF32,UTF8ToString
ls -l "$ROOT/site/plus4"
