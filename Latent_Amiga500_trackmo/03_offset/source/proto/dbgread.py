"""Reads OFFSET's debug block (main.c) from a LatentCap dump: python dbgread.py <prefix> f1 f2 ...
The live copy is the last 'DBG!' marker in the chip or slow dump (the first can be a stale copy)."""
import struct, sys
from pathlib import Path

NAMES = ['part', 'frame', 'ticks', 'late', 'eff', 'max0', 'max1', 'max2', 'effmax0', 'effmax1', 'effmax2',
         'top', 'phase', 'clock', 'entry_line', 'end_line', 'unused0', 'unused1', 'unused2', 'files',
         'chip_big_hi', 'chip_big_lo', 'fast_big_hi', 'fast_big_lo', 'chip_kb', 'fast_kb', 'any_big_kb',
         'arena_chip_kb', 'arena_slow_kb', 'retries', 'loopA0', 'loopA1', 'loopA2', 'loopB0', 'loopB1', 'loopB2',
         'prof_vp7', 'prof_anim', 'prof_hdr', 'prof_now_cost', 'first0', 'first1', 'first2']


def read(prefix, frame):
    best = None
    for bank in ('slow', 'chip'):
        p = Path(f"{prefix}_d{frame:05d}_{bank}.bin")
        if not p.exists():
            continue
        d = p.read_bytes()
        i = 0
        while True:
            i = d.find(b'DBG!', i)
            if i < 0:
                break
            w = struct.unpack_from('>44H', d, i + 4)
            if best is None or w[1] >= best[1][1]:
                best = (bank, w)
            i += 4
    if best is None:
        raise ValueError(f'no DBG! block for frame {frame}')
    bank, w = best
    r = dict(zip(NAMES, w))
    r['bank'] = bank
    r['chip_big'] = (r['chip_big_hi'] << 16) | r['chip_big_lo']
    r['fast_big'] = (r['fast_big_hi'] << 16) | r['fast_big_lo']
    return r


if __name__ == '__main__':
    for f in map(int, sys.argv[2:]):
        r = read(sys.argv[1], f)
        print(f'--- dump {f}')
        print(' '.join(f'{k}={v}' for k, v in r.items()))
