#!/usr/bin/env bash
# Builds LatentCap (headless frame-exact capture on the vAmiga core).
# Needs git, a C++20 gcc (MSYS2 ucrt64 on Windows) and CMake >= 3.20.
# Usage: bash setup.sh [cmake-binary]
# Output: ../../../amiga_work/tools/vAmiga/build/LatentCap.exe
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="$HERE/../../../amiga_work/tools"
COMMIT=6691bdd8687f3762bad7cab25feca662964dfb01
CMAKE="${1:-cmake}"
export PATH="/d/msys64/ucrt64/bin:$PATH"

mkdir -p "$WORK"
if [ ! -d "$WORK/vAmiga" ]; then
  git clone https://github.com/dirkwhoffmann/vAmiga.git "$WORK/vAmiga"
fi
cd "$WORK/vAmiga"
if ! grep -q latentStep Core/Infrastructure/Emulator.h; then
  git checkout -q "$COMMIT"
  git apply "$HERE/vamiga.patch"
fi
cp "$HERE/LatentCap.cpp" Core/LatentCap.cpp
"$CMAKE" -S Core -B build -G "MinGW Makefiles" -DCMAKE_BUILD_TYPE=Release
"$CMAKE" --build build -j 16 --target LatentCap
echo "built $WORK/vAmiga/build/LatentCap.exe"
