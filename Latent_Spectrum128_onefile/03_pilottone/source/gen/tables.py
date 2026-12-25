"""Tables from the models: src/tables.inc (bank 2, and pieces of lines) and src/live.inc (bank 4)"""
import os, engine as Q, scenes as S, cube
here = os.path.dirname(os.path.abspath(__file__)); w = ['; written by gen/tables.py']
def db(v): return [' DB ' + ','.join(str(int(x) & 255) for x in v[i:i + 32]) for i in range(0, len(v), 32)]
def page(name, v): assert len(v) % 256 == 0; w.append(f'{name} EQU high $'); w.extend(db(v))
sq = [n * n // 4 for n in range(512)]
w.append(' ORG $B000')
page('SQL', [x & 255 for x in sq]); page('SQH', [x >> 8 for x in sq]); page('SIN', Q.SIN); page('INVL', [x & 255 for x in Q.INV]); page('INVH', [x >> 8 for x in Q.INV])
page('POP2', [2 * x for x in Q.POP]); page('POP1', Q.POP); w.append('FRAG EQU high $')
name = lambda n: f'frag{"m" if n < 0 else ""}{abs(n)}' if abs(n) <= Q.MAXN else 'steep'
T = [name(n if n < 128 else n - 256) for n in range(256)]
w += [' DB ' + ','.join('low ' + s for s in T[i:i + 16]) for i in range(0, 256, 16)] + [' DB ' + ','.join('high ' + s for s in T[i:i + 16]) for i in range(0, 256, 16)]
w.append(' MACRO FRAGMENTS')
for n in range(-Q.MAXN, Q.MAXN + 1):
    g = {}
    for k, o in enumerate(Q.offs(n)): g[o] = g.get(o, 0) | 128 >> k
    w += [name(n) + ':', ' exx']; at = 0
    for o in sorted(g, key=abs):
        d = o - at; at = o
        if d: w += ([' inc l'] * d if 0 < d < 4 else [' dec l'] * -d if -4 < d < 0 else [' ld a,l', f' add a,{d & 255}', ' ld l,a'])
        w += [' ld a,(hl)', f' xor {g[o]}', ' ld (hl),a']
    w.append(' ret')
w.append(' ENDM'); open(os.path.join(here, '../src/tables.inc'), 'w').write('\n'.join(w) + '\n')

w = ['; written by gen/tables.py', ' ALIGN 256']; mr = Q.mr; SIN = Q.SIN
page('RECCUBE', cube.REC); page('RECCYL', S.RCYL); page('RECRING', S.RRING); page('RECTAPE', S.RTAPE)
rs = lambda R: [(abs(v) * R * 2 + 64) >> 7 for v in SIN]
page('RSCYL', rs(54)); page('RSRING', rs(92))
page('WAVE1', [mr(v, 43) for v in SIN]); page('WAVE2', [mr(v, 14) for v in SIN]); page('K154', [mr(Q.s8(i), 154) for i in range(256)]); page('K51', [mr(Q.s8(i), 51) for i in range(256)])
page('PATHX', [S.PX(t) for t in range(256)]); page('PATHY', [S.PY(t) for t in range(256)]); page('RADIUS', S.RT); page('RADIUSA', [r * 181 >> 8 for r in range(256)])
page('ZRADIUS', S.ZR); page('HEIGHTS', S.HL); page('EXP', S.EXP); page('LOG', Q.LG); page('EXPH', Q.EXPH)
page('SIN22', [mr(v, 22) for v in SIN])
bits = [int(''.join(map(str, b[i:i + 8])), 2) for b in S.TB for i in range(0, 128, 8)]; page('TBITS', bits)
page('TEDGES', [t[0] for t in S.TR] + [t[2] for t in S.TR] + [0] * 128)
w += [f'SEECYL EQU {-(54 * 256 * 126 // 128) * 54 // Q.D}', f'CAPZ EQU {S.CAP * 256}', f'ROWS EQU {S.ROWS}', f'GROUND EQU {S.GROUND}', f'LIMIT EQU {cube.LIM}']
open(os.path.join(here, '../src/live.inc'), 'w').write('\n'.join(w) + '\n')

# the cassette: which parts of the axes its corners need, and its polygons
w = []; UV = [(v, 'vu') for v in (96, 80, 46, 28)] + [(v, 'vv') for v in (60, 48, 34, 26, 14)]
w.append('sizes:'); w += [f' DB {v},low {a}' for v, a in UV] + [' DB 0']
part = lambda v, a: 12 * UV.index((abs(v), a)) + (6 if v < 0 else 0)
X, Y = 96, 60; box = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]
P = box(-X, -Y, X, Y) + box(-80, -48, 80, 26) + box(-80, -34, 80, -26) + box(-46, -14, 46, 14) + [(-46, Y), (-46, 34), (46, 34), (46, Y)]
dbp = lambda l: ' DB ' + ','.join(f'{part(x, "vu")},{part(y, "vv")}' for x, y in l)
w += ['CORNERS EQU %d' % len(P), 'corners:', dbp(P), f'PART28 EQU {part(28, "vu")}', 'back_u:', dbp([(X, Y), (X, -Y)]), dbp([(-X, Y), (-X, -Y)]), 'back_v:', dbp([(X, Y), (-X, Y)]), dbp([(X, -Y), (-X, -Y)])]
pl = lambda *l: ' DB ' + ','.join(str(2 * i) for i in l) + ',255'
w += ['poly_body:', pl(0, 1, 2, 3), 'poly_u:', pl(1, 2, 32, 33), pl(0, 3, 32, 33), 'poly_v:', pl(3, 2, 34, 35), pl(0, 1, 34, 35)]
w += ['poly_c:'] + [pl(*q) for q in ([4, 5, 6, 7], [8, 9, 10, 11], [12, 13, 14, 15], [16, 17, 18, 19], [20, 21, 22, 23], [24, 25, 26, 27])] + [' DB 255']
open(os.path.join(here, '../src/tape.inc'), 'w').write('; written by gen/tables.py\n' + '\n'.join(w) + '\n')
