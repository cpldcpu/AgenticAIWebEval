"""Reads the load-schedule debug block 'LDG!' (src/sched.c ldbg) from a LatentCap dump, with the step names from src/sched.h:
python ldgread.py <prefix> <frame>"""
import re, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent

def steps():
    txt = (HERE.parent / 'src' / 'sched.h').read_text()
    return re.findall(r'^\s*SCH\((\w+),', txt, re.M)

def read(prefix, frame):
    best = None
    for bank in ('slow', 'chip'):
        p = Path(f"{prefix}_d{frame:05d}_{bank}.bin")
        if not p.exists(): continue
        d = p.read_bytes(); i = 0
        while True:
            i = d.find(b'LDG!', i)
            if i < 0: break
            if i + 256 <= len(d):
                w = struct.unpack_from('>128H', d, i)
                if best is None or sum(w[8:]) >= sum(best[8:]): best = w
            i += 4
    if best is None: raise ValueError('no LDG! block')
    return best

if __name__ == '__main__':
    w = read(sys.argv[1], int(sys.argv[2]))
    print(f'steps {w[2]}  slow A size {w[3]*256} B, B size {w[4]*256} B; free after alloc: A {w[5]*256} B, B {w[6]*256} B, chip arena {w[7]*256} B')
    print('step         start  loaded   use  heard  margin(use-loaded)')
    for i, n in enumerate(steps()):
        s, l, u, h = w[8+4*i:12+4*i]
        print(f'{n:12s} {s:6d} {l:7d} {u:5d} {h:6d} {u-l:8d}' + ('   LATE' if l and u - l < 75 else '') + ('' if l else '   (not done)'))
