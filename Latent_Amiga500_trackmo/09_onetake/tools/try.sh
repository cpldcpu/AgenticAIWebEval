#!/bin/sh
# build, capture the given frames and show them: tools/try.sh 700,900,... [columns]
cd "$(dirname "$0")/../.."; node tools/build.mjs 09_onetake 2>&1 | grep "error:\|used\|undefined" ; CAP_SET='AGNUS.REVISION=OCS' node ../Latent_Amiga500_40k/tools/capture.mjs 09_onetake inspect $1 >/dev/null && python 09_onetake/tools/peek.py $1 $2
