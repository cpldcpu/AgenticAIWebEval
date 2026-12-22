#!/bin/sh
# render and analyse (chorus window and whole)
cd "$(dirname "$0")" && node render.mjs | tail -3 && cd ../../.. && for f in preview_chorus preview_chorus2 preview; do echo == $f; python ../Latent_Amiga500_40k/tools/audio_analyze.py --check 03_offset/check/song/$f.wav | sed -n 3,6p; done
