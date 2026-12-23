#!/usr/bin/env bash
# Builds the C64 tools from source into c64_work/tools (gitignored): cc65 (ca65, ld65), Exomizer and LatentCap64 on the VirtualC64 core.
# Needs git, make, a C++20 compiler (gcc; MSYS2 ucrt64 on Windows) and CMake >= 3.20.   Usage: bash tools/setup.sh
# On Windows the cc65 snapshot binaries work as well: set CC65_BIN to their folder.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; WORK="$HERE/../../c64_work/tools"
VC=0e724e1ccf7610ad4bf363d2ea9549f3e9671b02; CC=568b49d4794efd9e65b376452a2ea2883dde4363; EXO=ba91318e02bc0f69e437379a84348d416c4a19aa
JOBS="$(nproc 2>/dev/null || echo 4)"
fetch() { [ -d "$WORK/$1" ] && return; git init -q "$WORK/$1"; git -C "$WORK/$1" fetch -q --depth 1 "$2" "$3"; git -C "$WORK/$1" -c advice.detachedHead=false checkout -q FETCH_HEAD; }
mkdir -p "$WORK"
if [ -z "${CC65_BIN:-}" ]; then fetch cc65 https://github.com/cc65/cc65 "$CC"; make -C "$WORK/cc65" -j "$JOBS" bin; fi
if [ -z "${EXOMIZER:-}" ]; then fetch exomizer https://bitbucket.org/magli143/exomizer.git "$EXO"; make -C "$WORK/exomizer/src"; fi
fetch virtualc64 https://github.com/dirkwhoffmann/virtualc64 "$VC"
cd "$WORK/virtualc64"
grep -q latentStep VCCore/Infrastructure/Emulator.h || git apply "$HERE/latentcap/virtualc64.patch"
cp "$HERE/latentcap/LatentCap64.cpp" VCCore/
GEN=(); case "$(uname -s)" in MINGW*|MSYS*) GEN=(-G "MinGW Makefiles");; esac
cmake -S VCCore -B ../vcbuild "${GEN[@]}" -DCMAKE_BUILD_TYPE=Release
cmake --build ../vcbuild -j "$JOBS" --target LatentCap64
echo "ready: $WORK/vcbuild"
