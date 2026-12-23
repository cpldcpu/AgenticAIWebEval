"""What happens when: the figure's way (simulated here exactly as the 6502 does it) and the script. 1 row = 6 frames, 1 bar = 96."""
import figure, song
from land import LAMPS, HOME
FIRST = 15
BAR, BEAT, ROW = 96, 24, 6
CMD = dict(end=0, poke=1, floor=2, top=3, door=4, switch=5, recede=6, pal=7, lamps=8, clear=9, knock=10)
FLOOR, SHOREY = 229, 254                                     # sprite Y with the feet on line 250 and on line 275


LET = ''.join(sorted(set('THANKSFORCOMINGOUTSIDE')))
assert len(LET) == 16, LET


class Actor:
    def __init__(s, x, y): s.x, s.y, s.t, s.seg, s.an = x * 256, y * 256, 0, [], None
    def add(s, n, vx=0, vy=0, ay=0, anim=None):
        anim = anim or s.an; s.an = anim; vx, vy, ay = int(round(vx * 256)), int(round(vy * 256)), int(round(ay * 64)) * 4
        while n > 0:
            k = min(n, 250); s.seg.append((k, vx & 255, (vx >> 8) & 255, vy & 255, (vy >> 8) & 255, ay // 4, anim))
            for _ in range(k): s.x += vx; s.y += vy; vy += ay
            s.t += k; n -= k
    def wait(s, n, anim='stand'): s.add(int(n), anim=anim)
    def until(s, t, anim='stand'): t = int(round(t)); assert t >= s.t, ('late', s.t, t); s.wait(t - s.t, anim) if t > s.t else None
    def walk(s, x, n=None, speed=1.0):
        d = x - s.x / 256; n = int(round(abs(d) / speed)) if n is None else int(n); s.add(n, vx=d / n, anim='walkr' if d > 0 else 'walkl'); s.fix(x=x)
    def jump(s, x, y, n, h=None, anim='jump', land=True):    # n frames, over the higher of the two ends by h pixels
        n = int(n); x0, y0 = s.x / 256, s.y / 256
        if h is None: g = .25
        else:
            top = min(y0, y) - h; a, b = (y0 - top) ** .5, (y - top) ** .5; g = 2 * ((a + b) / n) ** 2
        g = max(1 / 64, round(g * 64) / 64); vy = (y - y0) / n - g * (n - 1) / 2; up = max(1, min(n - 1, int(-vy / g))) if vy < 0 else 0
        vx = (x - x0) / n; VY = round(vy * 256) / 256
        if up: s.add(up, vx, VY, g, anim)
        s.add(n - up, vx, VY + up * g, g, 'fall'); s.fix(x, y)
        if land: s.wait(4, 'squash')
    def fix(s, x=None, y=None):                              # an exact position: takes no time
        x = round(s.x / 256) if x is None else x; y = round(s.y / 256) if y is None else y
        s.x, s.y = x * 256, y * 256; s.seg.append((255, x & 255, x >> 8, y, 0, 0, s.an))

def build(G):
    an = list(figure.ANIM); ev = []
    def at(t, c, *p):
        if c == 'knock': song.knock(int(round(t / ROW)), *p)   # sounds belong to the score
        else: ev.append((int(round(t)), len(ev), c, p))
    B = lambda bar, row=0: bar * BAR + row * ROW
    def code(ch): o = ord(ch); return (o - 64 if 64 <= o < 96 else o) | 64
    def put(t, r, c, ch): a = 0x4000 + r * 40 + c; at(t, 'poke', a & 255, a >> 8, code(ch))
    def door(t, lo, down=0): at(t, 'door', lo - FIRST, down)
    # ---- the screen the viewer knows. The first two segments are relative: main.s puts the figure where the real cursor is
    a = Actor(16, 41 + 8 * 12)
    a.wait(B(1, 8), 'blink'); a.wait(B(0, 12), 'wake'); a.until(B(2, 12), 'open')
    a.wait(4, 'shut'); a.wait(20, 'wide')
    FALLAT = a.t
    s0 = a.t; a.wait(26, 'fallw'); a.fix(16, FLOOR); a.wait(4, 'squash')                      # main.s: the real start height; it lands on the floor all the same
    a.until(B(3, 8), 'lookl'); a.until(B(4), 'lookr')
    # ---- right, typing
    t0 = a.t; txt = 'OUTSIDE - A DEMO BY CLAUDE OPUS 5.6'; a.walk(328, 3 * BAR)
    for i, ch in enumerate(txt):
        x = 24 + 8 * (i + 1); put(t0 + (x + 12 - 16) / (312 / (3 * BAR)), 24, i + 1, ch) if ch != ' ' else None
    a.wait(3, 'squash'); at(a.t - 3, 'knock', 2); a.jump(318, FLOOR, 12, 5); a.until(B(7, 4), 'looku'); a.walk(328, 8); at(a.t, 'knock', 2); a.wait(6, 'squash')
    a.until(B(7, 10), 'lookr'); a.jump(304, FLOOR - 8, 18, 8); a.until(B(8), 'lookl')
    # ---- left, over its own letters
    t0 = a.t; txt = 'IS ANYBODY OUT THERE?'; a.walk(16, 3 * BAR)
    n = len(txt)
    for i, ch in enumerate(txt):
        c = 8 + i; x = 24 + 8 * c
        if ch != ' ': put(t0 + (304 - (x - 8 - 14)) / (288 / (3 * BAR)), 23, c, ch)
    a.wait(3, 'squash'); at(a.t - 3, 'knock', 1); a.until(B(11, 4), 'looku'); a.wait(B(0, 4), 'lookl'); a.until(B(12), 'lookd')
    # ---- the floor
    a.jump(60, FLOOR - 16, B(0, 6), 14); a.until(B(12, 10), 'lookd')
    xs = 60
    for k, (r0, d) in enumerate(((10, 8), (18, 8), (26, 8), (34, 6), (40, 6))):
        a.until(B(12, r0)); a.jump(xs + 20, FLOOR - 16, d * ROW - 6, 20 + 6 * k); xs += 20; at(a.t - 4, 'knock', 3 + k)
    a.until(B(15, 4), 'lookd'); a.wait(B(0, 6), 'shut'); a.jump(xs, FLOOR - 16, B(0, 6) - 4, 40, land=False); a.until(B(16), 'fall')
    at(B(16), 'floor'); at(B(16), 'clear', 23); at(B(16) + 1, 'clear', 24)
    a.jump(xs + 6, SHOREY, 34, 0.5, anim='fallw'); a.wait(8, 'squash')
    for i, (n_, p) in enumerate(G['TUFT'].items()): at(B(17, 4) + i, 'poke', f'<win_tuft{n_}', f'>win_tuft{n_}', p)
    a.until(B(18), 'wide'); a.until(B(19), 'lookr'); a.walk(300, 2 * BAR - 12); a.until(B(21, 8), 'lookr'); a.wait(B(0, 8), 'lookd'); a.walk(44, 2 * BAR + 24, None)
    a.until(B(25), 'looku')
    # ---- back in, up the column of its own letters
    a.jump(40, FLOOR, 26, 20); a.until(B(26), 'looku')
    col = (40 - 16) // 8; word = 'UP'
    for k in range(23):
        r = 24 - k; y = 41 + 8 * r + 8 - 12 - 8 + 0
        a.jump(40, FLOOR - 8 * (k + 1), 8, 7, land=False); put(a.t, r, col, word[k % 2]); a.wait(4, 'squash')
    a.until(B(29, 4), 'looku')
    for k, r in enumerate((4, 10)):
        a.until(B(29, r + 4), 'looku'); a.jump(40, FLOOR - 184, 14, 6); at(a.t - 11, 'knock', 9)
    a.until(B(30, 8), 'looku'); a.wait(B(0, 4), 'shut'); a.until(B(31, 6), 'looku'); a.wait(B(0, 4), 'squash')
    a.jump(40, FLOOR - 184, B(0, 6) - 4, 6); a.until(B(32), 'jump')
    at(B(32), 'top'); a.jump(48, 29, 40, 3)
    for i, (l, p) in enumerate((('p_moon', G['MOONP']), ('p_st2', G['ST'][0]), ('p_st1', G['ST'][2]))): at(B(33, 4 + 3 * i), 'poke', f'<{l}', f'>{l}', p)
    a.until(B(35), 'wide'); a.until(B(36), 'looku'); a.walk(200, 2 * BAR); a.until(B(40), 'looku')
    # ---- the door
    a.walk(290, BAR); a.jump(312, FLOOR, 40, 8); a.until(B(42), 'lookr'); a.walk(328, 12)
    for k in range(4):
        a.until(B(42, 8 + 8 * k), 'push'); at(a.t, 'knock', 2)
        door(a.t, 243 - 8 * k)
        a.wait(24, 'push')
    a.until(B(45), 'wide'); a.until(B(45, 8), 'lookr'); a.walk(344, B(0, 6)); a.until(B(46), 'lookr')
    # ---- outside
    a.jump(352, SHOREY, 26, 10); door(B(46), FIRST, 255); at(B(46) + 33, 'poke', '<win_d20', '>win_d20', 0); a.until(B(48), 'wide')
    a.walk(190, 3 * BAR - 24); a.until(B(51), 'looku'); a.walk(120, B(0, 14)); a.until(B(52), 'looku')
    for r in range(25): at(B(50) + 6 * r, 'clear', r)
    at(B(53), 'switch'); at(B(53) + 4, 'recede')
    a.until(B(56), 'looku'); a.until(B(57), 'wave'); a.until(B(58), 'wide')
    # ---- the others
    for i, (r, c, k) in enumerate(LAMPS):
        t = B(58) + i * 12 * ROW - (i > 6) * (i - 6) * 4 * ROW
        song.bell(int(round(t / ROW)), i)
        for rr in (r, 15 + (14 - r)): q = 0xD800 + rr * 40 + c; at(t + (rr > 14) * 2, 'poke', q & 255, q >> 8, k | 8)
    a.until(B(59), 'lookl'); a.until(B(60), 'lookr'); a.walk(150, 40); a.until(B(63), 'looku'); a.walk(216, B(0, 14)); a.until(B(66), 'lookr'); a.until(B(68), 'wave')
    at(B(56, 8), 'pal', 3, 2); at(B(62), 'pal', 1, 2); at(B(67), 'pal', 2, 2)
    out = [r * 40 + c for r in range(6) for c in range(40) if G['ram'][r, c] and G['stars'][r * 40 + c]]
    for i, q in enumerate(out): at(B(65) + i * 9, 'poke', (0x4400 + q) & 255, (0x4400 + q) >> 8, G['BLANK'])
    for i, l in enumerate(('p_st1', 'p_st2')): at(B(66) + 60 * i, 'poke', f'<{l}', f'>{l}', G['EMPTY'])
    for k in range(4): at(B(68, 8 * k), 'lamps', 0); at(B(68, 8 * k + 4), 'lamps', 1)
    a.until(B(70), 'looku')
    for k in range(12): at(B(70, 8 * k) + 2, 'lamps', 1); at(B(70, 8 * k + 4), 'lamps', 0) if k < 11 else None
    for k in range(4): a.until(B(70, 4 * k + 2), 'eyes'); a.until(B(70, 4 * k + 4), 'shut')
    a.walk(76, B(1) - 12); a.until(B(72), 'lookr'); t0 = a.t; last = 'THANKS FOR COMING OUTSIDE'; n_ = 4 * BAR - 12; a.walk(320, n_)
    for i, ch in enumerate(last):                            # the last line, written on the water
        c = 12 + i; q = 0x4400 + 22 * 40 + c; tt = t0 + (24 + 8 * c + 14 - 76) / (244 / n_)
        if ch != ' ': at(tt, 'poke', (q + 0x9400) & 255, (q + 0x9400) >> 8, 1); at(tt + 1, 'poke', q & 255, q >> 8, 240 + LET.index(ch))
    a.until(B(76), 'lookl'); a.until(B(78), 'wave'); a.wait(200, 'stand'); print('figure ends at bar', a.t / BAR, 'x', a.x / 256, 'y', a.y / 256, len(a.seg), 'segments')
    # ---------------- output
    ev2 = []; left = sorted(ev, key=lambda e: e[:2]); f = 0
    while left:                                              # at most 2 commands per frame
        f = max(f, left[0][0]); now = [e for e in left if e[0] <= f][:2]
        for e in now: ev2.append((f, e[2], e[3])); left.remove(e)
        f += 1
    o = ['; generated by gen/build.py from gen/story.py', '        .export script, way, animlo, animhi, anims, FALLSEG', '        .importzp p_moon, p_st1, p_st2', '        .import win_d20, ' + ', '.join(f'win_tuft{n}' for n in G['TUFT']), '        .segment "STORY"', 'script:']
    t = 0
    for f, c, p in ev2:
        d = f - t
        while d > 250: o.append('        .byte 250, 255'); d -= 250
        o.append(f'        .byte {d}, ' + ', '.join(str(v) for v in (CMD[c], *p))); t = f
    o.append('        .byte 250, 0'); o.append('way:'); tt = 0; fs = None
    for k in a.seg:
        if tt == FALLAT and fs is None: o.append('fallseg:'); fs = 1
        o.append('        .byte ' + ', '.join(str(v) for v in (*k[:6], an.index(k[6])))); tt += k[0] if k[0] != 255 else 0
    o.append('        .byte 0'); o.append('FALLSEG = fallseg')
    for n_ in an: v = figure.ANIM[n_]; o.append(f'a_{n_}: .byte {v[0]}, ' + ', '.join(str(G["FIG"][x]) for x in v[1:]) + ', 0')
    o.append('anims:'); o.append('animlo: .byte ' + ', '.join(f'<a_{n_}' for n_ in an)); o.append('animhi: .byte ' + ', '.join(f'>a_{n_}' for n_ in an))
    # the way back: cells in the order in which the shrinking window uncovers them
    import numpy as np
    r1, c1 = HOME; cells = []
    for r in range(25):
        for c in range(40):
            if (r, c) == HOME: continue
            q = max((r1 - r) / (r1 + .5) if r < r1 else (r - r1) / (24.5 - r1), (c1 - c) / (c1 + .5) if c < c1 else (c - c1) / (39.5 - c1)); cells.append((-q if c < 39 else -9, r * 40 + c))
    cells = [c for _, c in sorted(cells)]; cnt = []; left = len(cells)
    size = lambda i: max(0., 1 - i / 230.) ** 1.6
    prev = 0
    for i in range(1, 231): k = round(len(cells) * (1 - size(i) ** 1.3)); cnt.append(k - prev); prev = k
    while max(cnt) > 5:
        i = cnt.index(max(cnt)); cnt[i] -= 1; cnt[min(len(cnt) - 1, i + 7) if cnt[min(len(cnt) - 1, i + 7)] < 5 else cnt.index(min(cnt))] += 1
    assert sum(cnt) == len(cells); print('window moves away in', len(cnt), 'frames, at most', max(cnt), 'cells per frame')
    o.append('        .export cellorder, cellcount'); o.append('cellorder:')
    for i in range(0, len(cells), 16): o.append('        .word ' + ', '.join(str(v) for v in cells[i:i + 16]))
    o.append('cellcount: .byte ' + ', '.join(str(v + 1) for v in cnt) + ', 0')
    o.append('        .export lampl, lamph, lampc'); L = [(rr * 40 + c, k) for r, c, k in LAMPS for rr in (r, 29 - r)] + [(HOME[0] * 40 + HOME[1], 6)]
    o.append('        .export letters'); o.append('letters: .byte ' + ', '.join(str(ord(x) - 64) for x in LET))
    o.append('lampl: .byte ' + ', '.join(str(q & 255) for q, _ in L)); o.append('lamph: .byte ' + ', '.join(str((0xD800 + q) >> 8) for q, _ in L)); o.append('lampc: .byte ' + ', '.join(str(k | 8) for _, k in L))
    return '\n'.join(o) + '\n'
