#!/usr/bin/env bash
# Builds the Spectrum 128 tools into spectrum_work/tools (gitignored): sjasmplus, ZX0 and LatentCapZX on SpectREM's core.
#   bash tools/setup.sh          needs git, make, python and a C++20 gcc
#   bash tools/setup.sh check    builds JSSpeccy's core as well, the second emulator of crosscheck.mjs; needs Node and npm
# The ROMs are part of SpectREM's repository and are compiled into LatentCapZX. Never commit them here.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$HERE/../.."; mkdir -p "$ROOT/spectrum_work/tools/capbuild"; cd "$ROOT/spectrum_work/tools"
SJ=12c8bd573c92e8206c65bd17082d5dfe7af3c439; ZX0=ecde3a2ae05061fe06469ed46df81a33b7de7d86; CORE=3c104760132917c1c08f83c0f83b15f493f85bc2; JS=cf886f39c2a72752a0bd49568fef398b141c11f2
JOBS=4; O=capbuild; PY="$(command -v python3 || command -v python)"
case "$(uname -s)" in MINGW*|MSYS*) STATIC=-static;; *) STATIC=;; esac
fetch() { [ -d "$1" ] && return; git init -q "$1"; git -C "$1" fetch -q --depth 1 "$2" "$3"; git -C "$1" -c advice.detachedHead=false checkout -q FETCH_HEAD; }
have() { [ -e "$1" ] || [ -e "$1.exe" ]; }
fetch sjasmplus https://github.com/z00m128/sjasmplus $SJ; have sjasmplus/sjasmplus || make -C sjasmplus -j $JOBS USE_LUA=0 >/dev/null
fetch ZX0 https://github.com/einar-saukas/ZX0 $ZX0; have ZX0/zx0 || ( cd ZX0/src; gcc -O2 $STATIC -o ../zx0 zx0.c optimize.c compress.c memory.c )
if [ ! -d spectrem ]; then fetch spectrem https://github.com/mikedaley/web-spec $CORE; git -C spectrem apply "$HERE/emu/core.patch"; fi
"$PY" - "$O/roms.cpp" <<'PYEND'
import sys
o = "#include <cstddef>\n#include <cstdint>\nnamespace roms {\n"
for name, file in (("ROM_128K_0", "128-0.rom"), ("ROM_128K_1", "128-1.rom")):
    b = open("spectrem/roms/" + file, "rb").read(); o += f"const uint8_t {name}[] = {{{','.join(map(str, b))}}};\nconst size_t {name}_SIZE = {len(b)};\n"
open(sys.argv[1], "w").write(o + "const uint8_t ROM_SPECTRANET[] = {0};\nconst size_t ROM_SPECTRANET_SIZE = 0;\n}\n")
PYEND
S=spectrem/src; M=$S/machines
FLAGS="-std=c++20 -O2 -w -include cstring -include algorithm -include array -include cstdint -I$S -I$S/core -I$S/core/z80 -I$M -I$M/loaders -I$M/zx128k -I$O"
SRC="$(ls $S/core/z80/*.cpp $S/core/debug/*.cpp $M/*.cpp $M/loaders/*.cpp $M/basic/*.cpp $M/zx128k/*.cpp $M/spectranet/*.cpp $M/opus/*.cpp $M/currah/*.cpp $M/fdc/*.cpp)"
for f in $SRC; do o=$O/$(basename "$f" .cpp).o; [ "$o" -nt "$f" ] || echo "$f $o"; done | xargs -r -P $JOBS -L1 sh -c 'g++ '"$FLAGS"' -c "$0" -o "$1"'
g++ $FLAGS $STATIC "$HERE/emu/LatentCapZX.cpp" $O/*.o -o $O/LatentCapZX
echo "ready: $PWD"
[ "${1:-}" = check ] || exit 0
fetch jsspeccy3 https://github.com/gasman/jsspeccy3 $JS
[ -e jsspeccy3/dist/jsspeccy/jsspeccy-core.wasm ] || ( cd jsspeccy3; mkdir -p build dist/jsspeccy; npm install --no-audit --no-fund --silent; npm run --silent build:core; npx asc build/core.ts --target release )
ls -l jsspeccy3/dist/jsspeccy/jsspeccy-core.wasm
