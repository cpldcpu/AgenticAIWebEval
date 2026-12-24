"""Pictures as lists of changed cells, script, song -> src/gen.inc, src/gen_cells.bin"""
import math, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); src = here + '/../src/'
from art import *; import song
def state(*L):
    s = Pic(); night(s); [f(s) for f in L]; return cells(s.mc())
T = lambda up: lambda s: tree(s, up)
S = lambda n, t=0.: lambda s: santa(s, n, t)
B = lambda t: lambda s: banner(s, t)
D = lambda n=0: lambda s: deer(s, n)
STATES = [state(S(7)), state(S(9)), state(D(), S(9)), state(T(False), D(), S(9)), state(T(True), D(), S(9))] + [state(T(True), D(), S(9), B(t)) for t in ('MERRY CHRIMSTAS', 'MARY CRISPMESS', 'HAPPY SLOPMAS')]
DANCE = state(T(True), D(4), S(9, 1.), B('HAPPY SLOPMAS'))
QUOTA = 24                                                   # cells per frame
def record(p, c): by, sc, co, lamp = c; return [p & 255, p >> 8, sc, co, *by]
def diff(a, b): return [record(p, y) for p, (x, y) in enumerate(zip(a, b)) if x[:3] != y[:3]]
def lamps(st):
    """cells with lamps: neighbours belong to the same lamp"""
    g = {}
    for p in [p for p, c in enumerate(st) if c[3]]:
        q = [g[k] for k in (p - 1, p - 40, p - 41, p - 39) if k in g]; g[p] = q[0] if q else len(set(g.values()))
    return list(g.items())
def script():
    o = []; conv = lambda t: [ord(c) - 64 if 'A' <= c <= 'Z' else ord(c) for c in t]
    for l in open(here + '/script.txt').read().rstrip('\n').split('\n'):
        k, a = l[0], l[2:]; assert len(a) <= (37 if k == 'U' else 40), a
        o += {'W': lambda: [1, int(a)], 'U': lambda: [2, *conv(a), 255], 'A': lambda: [3, *conv(a), 255], 'G': lambda: [4, int(a)], 'M': lambda: [5, int(a)], 'D': lambda: [6, int(a)], 'E': lambda: [0]}[k]()
    return o
def snow():
    r = np.random.default_rng(12); o = []
    for k in range(8):
        a = np.zeros((21, 24), int)
        for _ in range(4):
            x, y = int(r.integers(1, 21)), int(r.integers(2, 18)); big = r.random() < .45
            for dy, dx in (((0, 1), (1, 0), (1, 1), (1, 2), (2, 1)) if big else ((0, 0),)): a[y + dy, x + dx] = 1
        o += [int(''.join(map(str, row[i:i + 8])), 2) for row in a for i in (0, 8, 16)] + [0]
    return o
if __name__ == '__main__':
    out = open(src + 'gen.inc', 'w'); fmt = lambda L: ','.join(str(int(x) & 255) for x in L)
    def by(n, L): L = list(L); out.write(f'{n}:\n' + ''.join(f'        .byte {fmt(L[i:i + 64])}\n' for i in range(0, len(L), 64)))
    def lohi(n, L): by(n + 'L', L); by(n + 'H', [int(x) >> 8 for x in L])
    P = []; prev = [([0] * 8, 0, 99, False)] * 800
    for s in STATES: P.append(diff(prev, s)); prev = s
    P += [diff(STATES[-1], DANCE), diff(DANCE, STATES[-1])]; n = [len(p) for p in P]; print('cells per picture', n, 'bytes', sum(n) * 12)
    open(src + 'gen_cells.bin', 'wb').write(bytes(b for p in P for r in p for b in r)); off = [sum(n[:i]) * 12 for i in range(len(n) + 1)]
    out.write('        .segment "DATA"\n')
    for k, h, L in (('PBL', '<', off[:-1]), ('PBH', '>', off[:-1]), ('PEL', '<', off[1:]), ('PEH', '>', off[1:])): out.write(f'{k}: .byte ' + ','.join(f'{h}(CELLS+{v})' for v in L) + '\n')
    st = []
    for m in n:
        k = int(m * .381) or 1
        while math.gcd(k, m) != 1: k += 1
        st.append(k * 12)
    lohi('PST', st); lohi('PNU', [m * 12 for m in n]); by('PQU', [max(4, min(QUOTA, -(-m * 6 // 66))) for m in n]); lohi('PCN', n)
    L = [lamps(s) for s in (STATES[3], STATES[4])]; print('lamp cells', [len(x) for x in L]); by('LAMPN', [len(x) for x in L]); by('LAMPB', [0, len(L[0])]); a = [q for x in L for q in x]
    by('LPLL', [p for p, _ in a]); by('LPHI', [0xD8 + (p >> 8) for p, _ in a]); by('LID', [i for _, i in a])
    by('SCRIPT', script()); song.data(by); by('SWAY', [round(12 + 11 * math.sin(i * math.pi / 32)) for i in range(64)]); out.write('        .segment "SPRITES"\n'); by('SNOW', snow()); out.close()
