#!/usr/bin/env bash
# Sets up everything on a machine without VS Code (a Linux server, a cloud agent, CI): the compiler and
# packer from the amiga-debug repository into amiga_work/tools/amiga-debug, then LatentCap.
# On Windows the VS Code extension works as before and only latentcap/setup.sh is needed.
# Usage: bash tools/setup.sh [--no-latentcap]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="$HERE/../../amiga_work/tools"
COMMIT=055097bba74dd1b2f764dcb90781d2017bd1d499
case "$(uname -s)" in Darwin) SYS=darwin ;; Linux) SYS=linux ;; *) SYS=win32 ;; esac
mkdir -p "$WORK"
if [ ! -d "$WORK/amiga-debug/bin/$SYS" ]; then
  # only this system's binaries are fetched (about 125 MB)
  if [ ! -d "$WORK/amiga-debug/.git" ]; then
    git init -q "$WORK/amiga-debug"
    git -C "$WORK/amiga-debug" remote add origin https://github.com/BartmanAbyss/vscode-amiga-debug
  fi
  git -C "$WORK/amiga-debug" fetch -q --depth 1 --filter=blob:none origin "$COMMIT"
  git -C "$WORK/amiga-debug" checkout "$COMMIT" -- "bin/$SYS"
fi
[ "${1:-}" = --no-latentcap ] || bash "$HERE/latentcap/setup.sh"
echo "ready: node tools/build.mjs <dir>, node tools/capture.mjs <dir> sheet"
