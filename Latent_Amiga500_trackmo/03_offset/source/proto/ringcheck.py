"""Compares the Amiga's stream rings in a RAM dump with song/render.mjs's stream bytes (M2).
Usage: python ringcheck.py <dump prefix> f1 f2 ...      (frames from `capture.mjs 03_offset dump`)
Needs 03_offset/check/song/stream_L.bin and stream_R.bin from `node song/render.mjs --raw`.
The ring address and the number of stream bytes mixed come from the debug block ([59..62] of main.c). The ring holds the
last 16384 bytes per side; the check covers them (minus 1000 bytes at the old end, which the mixer may have overwritten
between the debug block's snapshot and the dump). Equal means every byte equal, left and right."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import music_dbg

RING = 16384
here = Path(__file__).resolve().parent
song = here.parent.parent / 'check' / 'song'
SL = np.fromfile(song / 'stream_L.bin', dtype=np.uint8)
SR = np.fromfile(song / 'stream_R.bin', dtype=np.uint8)


def check(prefix, frame):
    r = music_dbg.read(prefix, frame)
    chip = np.fromfile(f'{prefix}_d{frame:05d}_chip.bin', dtype=np.uint8)
    addr, w = r['ring'], r['mix_w']
    lo = max(0, w - RING + 1000)
    idx = np.arange(lo, w)
    L = chip[addr + (idx & (RING - 1))]
    R = chip[addr + RING + (idx & (RING - 1))]
    badL = np.nonzero(L != SL[lo:w])[0]
    badR = np.nonzero(R != SR[lo:w])[0]
    print(f'dump {frame}: song frame {r["song_frame"]}, mixed to byte {w}, compared {w - lo} bytes per side [{lo}, {w}): '
          f'L differs {len(badL)}, R differs {len(badR)}')
    for name, bad, A, B in (('L', badL, L, SL), ('R', badR, R, SR)):
        if len(bad):
            j = bad[:5]
            print(f'   first {name} mismatches at stream byte {[int(lo + k) for k in j]} (frame ~{(lo + j[0]) / 227:.0f}): amiga {[int(A[k]) for k in j]} model {[int(B[lo + k]) for k in j]}')
    return len(badL) + len(badR), w - lo


if __name__ == '__main__':
    tot = cmp = 0
    for f in map(int, sys.argv[2:]):
        b, n = check(sys.argv[1], f)
        tot += b; cmp += 2 * n
    print(f'TOTAL: {tot} differing bytes of {cmp} compared')
