#!/bin/bash
# From Latent_1k, in Git Bash:  bash tools/build.sh 01_twelve [seconds for names] [seconds for packing]
# src/<title>.html -> build/ (names, Brotli stream). Copies nothing: compare with the release first, the search is random.
P=${1%/}; T=$(ls $P/src/*.html | head -1); B=$P/build; mkdir -p $B; [ -f $B/intro.html.json ] || cp $P/src/names.json $B/intro.html.json 2>/dev/null; X=tools/brmax/brmax.exe; W=${WORKERS:-10}
if [ ! -f $X ]; then ( cd tools/brmax && export PATH=/d/msys64/ucrt64/bin:$PATH && for f in dictionary transform platform constants; do gcc -O2 -Iinclude -c common/$f.c -o $f.o || exit 1; done
  g++ -O3 -march=native -static -I. -Iinclude -o brmax.exe brmax.cpp *.o && rm -f *.o ) || exit 1; fi
python tools/mark.py $T $B/marked.txt && node tools/names.mjs $B/marked.txt $B/intro.html ${2:-40} $W && $X $B/intro.html $B/max.br ${3:-15} $W $B/intro.html.br ; [ $(stat -c %s $B/max.br) -lt $(stat -c %s $B/intro.html.br) ] && cp $B/max.br $B/intro.html.br
node tools/check.mjs $B/intro.html $B/intro.html.br
