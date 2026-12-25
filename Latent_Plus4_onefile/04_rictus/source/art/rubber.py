"""The choreography: curves, and cues that combine them -> gen/show.inc; simulates what the program shows, for the time it needs and for checks (gen/plan.json)"""
import os, json
from math import *
HERE = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(HERE, '..', 'gen')
J = json.load(open(os.path.join(G, 'data.json'))); MEM = open(os.path.join(G, 'data.bin'), 'rb').read(); W = J['where']
CUR = {'zero': [0]}; BAR = 96; cues, worst, LINES, XS, KIND = [], [], [], [], []; ph = {'b': 0, 'x': 0}; LABEL = {}
def curve(name, n, f): CUR[name] = [int(round(f(t))) for t in range(n)]; assert n < 256
def ids(name, l): CUR[name] = [J['A'].index(a) for a in l]
sgn = lambda v: (v + 128) % 256 - 128
def simulate(p):
    """p: the wanted lines -> the lines shown, and the cycles"""
    c = 160; show = []; i = 0
    while i < 160 and p[i] < -8: show.append(0); i += 1
    c += 34 * i; row0 = min((max(p[i], 0) + 8) // 8, 6) if i < 160 else 0; cur, lim = row0 * 2, i + 2; top = i
    for i in range(top, 160):
        w = min(max(p[i], 0), 191) + 8; cell = w // 4; c += 34 + 15 * (i % 2 == 0) + 5 * (i % 4 == 3); row = cur // 2 * 8
        if cell != cur and i < 159:
            c += 18
            if i < lim or cell < cur: c += 20; show.append(row + 7 if cell // 2 != cur // 2 or cell > 49 else w)
            else:
                c += 62
                if cell == cur + 1: cur += 1
                else: cur = (cur // 2 + 1) * 2 + (cell > (cur // 2 + 1) * 2); c += 40
                lim = i + 3; show.append(cur // 2 * 8 + w % 8)
        else: show.append(w if cell == cur else row + 7)
    return show, c
def cue(kind, z='zero', zb=160, o='zero', ob=0, b=('l2', 0), x=('x0', 0), n=BAR):
    """kind: 'size', 'wave' (pictures), 'turn', 'twist' (the column; the same two ways to use the curves)"""
    m = dict(wave=0, size=1, twist=2, turn=3)[kind]; zb = J['A'].index(zb) if isinstance(zb, str) else zb
    cues.append((n, m, z, zb & 255, o, ob & 255, J['B'].index(b[0]), b[1] & 255, J['X'].index(x[0]), x[1] & 255)); cz, co = CUR[z], CUR[o]
    for t in range(n):
        zv = (cz[t % len(cz)] + zb) & 255; off = sgn(co[t % len(co)] + ob); ph['x'] = (ph['x'] + x[1]) & 255; xp = W[x[0]] + (ph['x'] & max(J['per'][x[0]] - 1, 0))
        if m & 1: A, B, mid = J['A'][zv >> 4], W[f'f{zv & 15}'], 8
        else: ph['b'] = (ph['b'] + b[1]) & 255; A, B, mid = J['A'][zv], W[b[0]] + (ph['b'] & max(J['per'][b[0]] - 1, 0)), J['mid'][b[0]]
        KIND.append(m >> 1); XS.append(xp)
        if m > 1: LINES.append([0] * 160); continue
        a = W[A]; l, c = simulate([MEM[a + i] + MEM[B + i] - mid + off - 28 for i in range(160)]); LINES.append(l); worst.append((c, len(cues), t, len(LINES)))
def label(n): LABEL[len(cues)] = n
def bars(): return sum(c[0] for c in cues) / BAR
def write(jobs, loop=None):
    """jobs: (after which cue, what to unpack or None, colours for the next column or None)"""
    used = ['zero'] + sorted({c[i] for c in cues for i in (2, 4)} - {'zero'}); t = ['CUES:']; pool, pos = [], {}
    for k, c in enumerate(cues):
        if k in LABEL: t.append(f'{LABEL[k]}:')
        t.append('        .byte ' + ','.join(str(used.index(v) if isinstance(v, str) else v) for v in c))
    t.append(f'        .byte 0\n        .word {loop}' if loop else '        .byte 0\n        .word CUES')
    for u in used:                                                         # curves share bytes where one lies in another
        q = [v & 255 for v in CUR[u]]; at = next((i for i in range(len(pool) - len(q) + 1) if pool[i:i + len(q)] == q), None)
        if at is None: at = len(pool); pool += q
        pos[u] = at
    t += ['c_lo: .byte ' + ','.join(f'<(CP+{pos[u]})' for u in used), 'c_hi: .byte ' + ','.join(f'>(CP+{pos[u]})' for u in used), 'c_len: .byte ' + ','.join(str(len(CUR[u])) for u in used)]
    t += ['CP:'] + ['        .byte ' + ','.join(map(str, pool[i:i + 32])) for i in range(0, len(pool), 32)]
    t += ['w_cue: .byte ' + ','.join(str(j[0]) for j in jobs) + ',0', 'w_lo: .byte ' + ','.join(f'<X_{j[1]}' if j[1] else '0' for j in jobs) + ',0', 'w_hi: .byte ' + ','.join(f'>X_{j[1]}' if j[1] else '0' for j in jobs) + ',0', 'w_col: .byte ' + ','.join(str(255 if j[2] is None else j[2]) for j in jobs) + ',0']
    json.dump({'lines': LINES, 'x': XS, 'kind': KIND, 'cues': [c[0] for c in cues]}, open(os.path.join(G, 'plan.json'), 'w')); open(os.path.join(G, 'show.inc'), 'w').write('\n'.join(t) + '\n')
    print(f'show: {len(cues)} cues, {bars():.2f} bars, {len(cues) * 10 + len(pool) + len(used) * 3} bytes; dearest:', sorted(worst)[-4:])
def spring(t, f, d): return exp(-t * d) * cos(t * f)
def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
