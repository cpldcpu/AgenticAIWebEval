"""Tables and line fragments for the live cube: writes src/tables.inc"""
import os, cube as Q
here = os.path.dirname(os.path.abspath(__file__)); w = ['; written by gen/tables.py']
def page(name, v): w.append(f'{name} EQU high $'); w.extend(' DB ' + ','.join(str(int(x) & 255) for x in v[i:i + 32]) for i in range(0, len(v), 32))
sq = [n * n // 4 for n in range(512)]
w.append(' ORG $B000')
page('SQL', [x & 255 for x in sq]); page('SQH', [x >> 8 for x in sq]); page('SIN', Q.SIN); page('REC', Q.REC)
page('INVL', [(Q.INV[i] & 255) if i < 129 else 0 for i in range(256)]); page('INVH', [(Q.INV[i] >> 8) if i < 129 else 0 for i in range(256)])
page('POP2', [2 * x for x in Q.POP]); page('POP1', Q.POP)
w.append(' ORG $BC00\nFRAG EQU high $')
name = lambda n: f'frag{"m" if n < 0 else ""}{abs(n)}' if abs(n) <= Q.MAXN else 'steep'
S = [name(n if n < 128 else n - 256) for n in range(256)]
w += [' DB ' + ','.join('low ' + s for s in S[i:i + 16]) for i in range(0, 256, 16)] + [' DB ' + ','.join('high ' + s for s in S[i:i + 16]) for i in range(0, 256, 16)]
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
