#!/usr/bin/env bash
# Builds LatentCap (headless frame-exact capture on the vAmiga core) on Windows, Linux or macOS.
# Needs git, a C++20 compiler (MSYS2 ucrt64 on Windows) and CMake >= 3.20.
# Usage: bash setup.sh [cmake-binary]
# Output: ../../../amiga_work/tools/vAmiga/build/LatentCap (.exe on Windows)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="$HERE/../../../amiga_work/tools"
COMMIT=6691bdd8687f3762bad7cab25feca662964dfb01
CMAKE="${1:-cmake}"
GEN=()
case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*) export PATH="/d/msys64/ucrt64/bin:$PATH"; GEN=(-G "MinGW Makefiles") ;;
esac

mkdir -p "$WORK"
if [ ! -d "$WORK/vAmiga" ]; then
  git clone --filter=blob:none --no-checkout https://github.com/dirkwhoffmann/vAmiga.git "$WORK/vAmiga"
  git -C "$WORK/vAmiga" checkout -q "$COMMIT"
fi
cd "$WORK/vAmiga"
# an older patch may be applied: start from the clean files whenever the patch has changed
STAMP="$(git hash-object "$HERE/vamiga.patch")"
if [ "$(cat .latent-patch 2>/dev/null || true)" != "$STAMP" ]; then
  git checkout -q -f "$COMMIT"
  git apply --ignore-whitespace "$HERE/vamiga.patch"
  echo "$STAMP" > .latent-patch
fi
cp "$HERE/LatentCap.cpp" Core/LatentCap.cpp
"$CMAKE" -S Core -B build ${GEN[@]+"${GEN[@]}"} -DCMAKE_BUILD_TYPE=Release
"$CMAKE" --build build -j "$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 8)" --target LatentCap
echo "built LatentCap in $WORK/vAmiga/build"
