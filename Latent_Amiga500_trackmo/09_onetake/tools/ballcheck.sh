#!/bin/sh
# room.py, build, capture the ball scene and show it with its timings: tools/ballcheck.sh [frames]
cd "$(dirname "$0")/../source" && python room.py | grep steps; python -c "
import sys; sys.path.insert(0, '../../tools'); from lzmain import encode
z = encode(open('data/roomnear.raw', 'rb').read()); open('data/roomnear.bin', 'wb').write(z + bytes(len(z) % 2))"; cd ../..; F=${1:-3560,3600,3720,3900,4300,4720}
node tools/build.mjs 09_onetake 2>&1 | grep "error\|used"; CAP_SET='AGNUS.REVISION=OCS' node ../Latent_Amiga500_40k/tools/capture.mjs 09_onetake inspect $F 2>&1 | tail -1; python 09_onetake/tools/peek.py $F 3 | cut -c1-330
