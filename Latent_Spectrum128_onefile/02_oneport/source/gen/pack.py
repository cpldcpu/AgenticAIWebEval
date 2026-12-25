"""The order of the film, which part is unpacked when and where, the texts, and everything the player needs: src/data.inc, src/loading.scr, src/light.bin,
src/*.raw and *.zx0. The player's picture is one byte for each of 150 lines, then 254. Three banks hold unpacked films, 108 pictures each."""
import glob, numpy as np, os, subprocess, tempfile
import film as V, paint
here = os.path.dirname(os.path.abspath(__file__)); SRC = here + '/../src/'; BAR = 72; SIZE = V.LINES + 1; BANKS = [4, 6, 3]; SPACE = [(0, 0xC000, 16384), (1, 0xC000, 16384), (7, 0xDB00, 9472)]; FIRST = ['flood', 'spark', 'begin1']
ZX0 = next(p for p in glob.glob(here + '/../../../../spectrum_work/tools/ZX0/**/zx0*', recursive=True) if os.access(p, os.X_OK) and os.path.isfile(p) and os.path.basename(p) in ('zx0', 'zx0.exe'))


def order():
    """(film, first picture, pictures, step, frames per picture)"""
    o = []; a = lambda *s: o.append(s) if s[2] else None; still = lambda n, i, frames: a(n, i, frames, 0, 1)
    still('flood', 0, 2 * BAR); a('flood', 0, 108, 1, 1); still('flood', 107, BAR); a('flood', 107, 108, -1, 1); still('flood', 0, 2 * BAR); a('spark', 0, 72, 1, 1); a('begin1', 0, 108, 1, 1); a('begin2', 0, 108, 1, 1)
    for _ in range(3): a('turn1', 0, 108, 1, 1); a('turn2', 0, 108, 1, 1)
    a('turn1', 0, 70, 1, 1); a('search', 0, 108, 1, 1); still('search', 107, BAR); a('search', 107, 108, -1, 1); a('turn1', 70, 38, 1, 1); a('turn2', 0, 108, 1, 1)
    for f in (192, 84, 30):                                # the storm: once in each turn lightning takes the place of 24 pictures
        for n, i in (('storm1', 0), ('storm2', 108)):
            if i <= f < i + 108: k = f - i; a(n, 0, k, 1, 1); a('spark', 72, 24, 1, 1); a(n, k + 24, 84 - k, 1, 1)
            else: a(n, 0, 108, 1, 1)
    a('spark', 72, 24, 1, 1); a('glimmer', 36, 36, 1, 2); a('glimmer', 36, 36, 1, 2); a('glimmer', 36, 24, 1, 2)
    for n in ('fog', 'both', 'both'): a(n, 0, 108, 1, 2)
    for _ in range(4): a('glimmer', 0, 36, 1, 2)
    for n in ('dawn1', 'dawn2', 'dawn3'): a(n, 0, 108, 1, 2)
    still('dawn3', 107, 9 * BAR); a('flood', 107, 108, -1, 1); still('flood', 0, 36); a('spark', 0, 72, 1, 1)
    for _ in range(2): a('turn1', 0, 108, 1, 1); a('turn2', 0, 108, 1, 1)
    a('spark', 71, 72, -1, 1); still('spark', 0, 2 * BAR); return o


def texts():
    """(frame, which text, first column, one after the last, what has to be true: 0 nothing, 1 the first sum is right, 2 the second one is the same)"""
    o = []; B = lambda b: round(b * BAR); num = {'upper0': 0, 'upper1': 1, 'lower0': 2, 'lower1': 3}
    def on(b, n, i, j, need=0, start=None):
        for k, e in enumerate(range((start or i) + 2, j + 1)): o.append((B(b) + 3 * k, num[n], i, e, need))
    def off(b, n, i, j):
        for k, e in enumerate(range(i + 2, j - 1, 2)): o.append((B(b) + 4 * k, num[n], e, j, 0))
        o.append((B(b) + 2 * (j - i - 2), num[n], 0, 0, 0))
    on(.5, 'upper0', 1, 15); off(3.5, 'upper0', 1, 15); on(4, 'upper1', 1, 15); off(7, 'upper1', 1, 15); on(7, 'lower0', 1, 8, 1); off(10.5, 'lower0', 1, 8); on(12, 'lower1', 1, 5); off(18, 'lower1', 1, 5)
    on(63, 'upper1', 1, 15); off(70, 'upper1', 1, 15); on(65, 'lower0', 1, 8, 1); on(67, 'lower0', 1, 15, 2, 8); off(70.5, 'lower0', 1, 15); on(74, 'lower1', 1, 5); on(75.5, 'lower1', 1, 15, 0, 5); off(81, 'lower1', 1, 15); return sorted(o, key=lambda q: q[0])


def jobs(o, packed):
    """which film goes into which bank and when: the bank whose film is needed latest is free as soon as its film has been shown"""
    uses, t = [], 0; work = {n: 45 + len(p) // 70 for n, p in packed.items()}   # frames to unpack it, measured: 36 to 133
    for n, i, c, s, h in o:
        if uses and uses[-1][0] == n: uses[-1][2] = t + c * h
        else: uses.append([n, t, t + c * h])
        t += c * h
    def go(u, slot, busy, free_):                          # tries all banks: the first plan in which every film is there in time
        if u == len(uses): return [], []
        n, a, b = uses[u]
        if n in slot: ks = [(slot.index(n), None)]
        else: later = [next((v[1] for v in uses[u:] if v[0] == s), 1 << 20) for s in slot]; ks = [(k, max(busy[k], free_)) for k in sorted(range(3), key=lambda k: -later[k]) if max(busy[k], free_) + work[n] <= a]
        for k, start in ks:
            s2, b2 = list(slot), list(busy); s2[k] = n; b2[k] = b; r = go(u + 1, s2, b2, free_ if start is None else start + work[n])
            if r: return ([] if start is None else [(start + 2, n, k)]) + r[0], [(a, b, n, k)] + r[1]
    r = go(0, list(FIRST), [0, 0, 0], 0); assert r, 'the films do not come in time'; return r[0], r[1], t


def main():
    F = V.films(); (dark, A), (light, L) = paint.screens(); o = order(); T = texts(); raw = {n: np.hstack([c, np.full((len(c), 1), 254, np.uint8)]).tobytes() for n, c in F.items()}; packed = {}
    with tempfile.TemporaryDirectory() as d:
        for n in F: open(d + '/a', 'wb').write(raw[n]); subprocess.run([ZX0, '-f', d + '/a', d + '/b'], check=True, capture_output=True); packed[n] = open(d + '/b', 'rb').read()
    J, where, total = jobs(o, packed); packed = {n: p for n, p in packed.items() if n in {j[1] for j in J}}
    open(SRC + 'loading.scr', 'wb').write(dark); open(SRC + 'light.bin', 'wb').write(light); w = ['; written by gen/pack.py', f'TOP EQU {V.TOP}', f'SIZE EQU {SIZE}', f'SUM EQU ${paint.SUM:04X}', f'LONGEST EQU {max(map(len, packed.values()))}', ' MACRO LINEROUTINES'] + [f' LINEROUTINE {n},{k},{i},{j}' for n, (k, i, j) in enumerate(V.KINDS)] + [' ENDM', ' MACRO FILMS', ' SLOT 3']
    for n, b in zip(FIRST, BANKS): open(SRC + f'{n}.raw', 'wb').write(raw[n]); w += [f' PAGE {b}', ' ORG $C000', f' INCBIN "{n}.raw"']
    room = [s[2] for s in SPACE]; put = {k: [] for k in range(3)}
    for n in sorted(packed, key=lambda n: -len(packed[n])): k = next(k for k in range(3) if room[k] >= len(packed[n])); room[k] -= len(packed[n]); put[k].append(n)
    for k, ns in put.items():
        w += [f' PAGE {SPACE[k][0]}', f' ORG ${SPACE[k][1]:04X}']
        for n in ns: open(SRC + f'{n}.zx0', 'wb').write(packed[n]); w += [f'z_{n}: INCBIN "{n}.zx0"', f'z_{n}_len EQU $ - z_{n}', f'z_{n}_bank EQU {SPACE[k][0]}']
    w += [' ENDM', ' MACRO ORDER']; t = 0
    for n, i, c, s, h in o: k = next(q[3] for q in where if q[0] <= t < q[1]); w.append(f' DB {BANKS[k]},{h}\n DW {c},${0xC000 + i * SIZE:04X},{s * SIZE}'); t += c * h
    w += [' DB 0,0', ' ENDM', ' MACRO JOBS']; sums = [(3 * BAR, 1), (63 * BAR + 10, 2)]
    for f, n, k in sorted([(f, n, k) for f, n, k in J] + [(f, None, k) for f, k in sums], key=lambda q: q[0]): w.append(f' DW {f}\n DB 0,{BANKS[k]},z_{n}_bank\n DW z_{n},z_{n}_len' if n else f' DW {f}\n DB {k}')
    kind = {k: n for n, k in enumerate(V.KINDS)}
    w += [' DW $FFFF', ' ENDM', ' MACRO TEXTS'] + [f' DW {f}\n DB {n},{kind[(1, i, j)] if j else 0},{need}' for f, n, i, j, need in T] + [' DW $FFFF', ' ENDM']; open(SRC + 'data.inc', 'w').write('\n'.join(w) + '\n')
    print(f'{total} frames, {total / BAR} bars; packed films {sum(map(len, packed.values()))} bytes, free {room}; {len(V.KINDS)} line routines, {len(T)} text steps'); print('unpacking', [(round(f / BAR, 1), n, BANKS[k]) for f, n, k in J])
    # what the machine has to show in each frame
    want_code, band = [], np.zeros((192, 16), bool); rows = {0: 162, 1: 163, 2: 177, 3: 178}; masks = {0: band.copy()}; now = np.zeros((4, 2), int); bands = []; q = 0; f = 0
    for n, i, c, s, h in o:
        for k in range(c):
            for _ in range(h):
                while q < len(T) and T[q][0] == f: now[T[q][1]] = T[q][2:4]; q += 1
                want_code.append((n, i + k * s)); bands.append(now.copy()); f += 1
    np.savez_compressed('/tmp/oneport_want.npz', names=np.array([n for n, _ in want_code]), pic=np.array([i for _, i in want_code]), band=np.array(bands), A=A, L=L, **{'F_' + n: c for n, c in F.items()})


if __name__ == '__main__': main()
