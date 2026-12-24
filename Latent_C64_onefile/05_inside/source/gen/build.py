"""Everything that is computed beforehand -> src/gen_*.bin, src/gen.inc"""
import math, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); src = here + '/../src/'
import world, story, song
from world import *; import tex
PICS = [p() for p in tex.PICS]; EXIT = len(PICS) - 1
FOG = [(1., 0), (.8, 2.6), (.55, 5.9), (.3, 9.1)]
def shade(d, f): a, b = FOG[f]; return np.clip(np.round(np.asarray(d) * a * 13 / 15 + b), 0, 13).astype(int)     # 0 light ... 13 black
def bg(r): k = 24 - r if r < 25 else r - 25; return 0xE0 + int(np.clip((k - 1.2) * 1.9, 0, 16))                    # how much of the raster colour: 0 black ... 16 all
v_of = lambda r, H: int((r - (ROWS - H) // 2 + .5) * 32 / H)
def fogged(i, f): f = 0 if i == EXIT else f; T = PICS[i]; return np.array([[shade(T[v, u >> 1], f) * 16 + shade(T[v, (u + 1 >> 1) & 31], f) for u in range(64)] for v in range(32)])
TX = [[fogged(i, f) for f in range(4)] for i in range(len(PICS))]
def screen(px, py, pa, pics=(0, 1, 2)):
    """what the 6502 has to draw: 50 x 34 character codes, left shade * 16 + right shade"""
    C, _ = cast(px, py, pa); S = np.zeros((ROWS, COLS), int)
    for c, (h, u, f, t) in enumerate(C):
        H = HS[h]; top = (ROWS - H) // 2
        for r in range(ROWS): S[r, c] = TX[min(pics[t - 1], EXIT)][f][v_of(r, H), u] if top <= r < top + H else bg(r)
    return S
# ---- yourself from behind: three sizes, four phases of a step; $FE = nothing
FIGS = [(5, 22, 2), (3, 11, 1), (1, 7, 0)]                   # columns, rows, columns left of the middle
def person(cols, rows, ph):
    import cv2
    k = 24; W, H = cols * 2 * k, rows * k; a = np.full((H, W), -1, np.float32); q = lambda x, y: (int(W / 2 + x * H), int(y * H)); sw = [1, 0, -1, 0][ph] * .035; up = .008 * (ph & 1)
    def limb(p, r, w, d): cv2.line(a, q(*p), q(*r), d, max(1, int(w * H)), cv2.LINE_8)
    limb((-.045, .55), (-.05 - .2 * abs(min(sw, 0)), .95 - max(0, sw)), .075, 10.5); limb((.045, .55), (.05 + .2 * max(sw, 0), .95 - max(0, -sw)), .075, 10.5)
    limb((-.05, .96 - max(0, sw)), (-.075, .97 - max(0, sw)), .05, 13); limb((.05, .96 - max(0, -sw)), (.075, .97 - max(0, -sw)), .05, 13)
    limb((-.13, .27 - up), (-.155 + sw * .3, .53), .06, 5.5); limb((.13, .27 - up), (.155 + sw * .3, .53), .06, 7.5)
    cv2.fillPoly(a, [np.array([q(-.14, .2 - up), q(.14, .2 - up), q(.125, .45), q(.15, .72), q(-.15, .72), q(-.125, .45)])], 4); cv2.fillPoly(a, [np.array([q(.02, .2 - up), q(.14, .2 - up), q(.125, .45), q(.15, .72), q(.06, .72)])], 6.5)
    limb((0, .46), (0, .72), .012, 9); limb((-.12, .44), (.12, .44), .018, 9)
    cv2.ellipse(a, q(0, .1 - up), (int(.07 * H), int(.088 * H)), 0, 0, 360, 11, -1); limb((-.03, .185 - up), (.03, .185 - up), .03, 3)
    a = a.reshape(rows, k, cols * 2, k).transpose(0, 2, 1, 3).reshape(rows, cols * 2, -1); on = (a >= 0).mean(2) > .42; d = np.where(on, np.where(a >= 0, a, 0).sum(2) / np.maximum(1, (a >= 0).sum(2)), 13).round().astype(int)
    return [0xFE if not on[r, 2 * c:2 * c + 2].any() else int(d[r, 2 * c] * 16 + d[r, 2 * c + 1]) for r in range(rows) for c in range(cols)]
def charset():
    """codes $00-$DD: two shades 0-13 of black (01), middle (10), light (11). $E0-$F0: the raster colour (00) thinned out with black. $FF: black"""
    B4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16; Y = [0, .5, 1.]; o = bytearray()
    for c in range(256):
        for y in range(8):
            b = 0
            for x in range(4):
                if c < 0xE0: s = min(13, c >> 4 if x < 2 else c & 15); k = 1 + int(np.clip(np.floor(np.interp((1 - s / 13.) ** .9, Y, [0, 1, 2]) + B4[y & 3][x]), 0, 2))
                else: k = 0 if c != 0xFF and (c - 0xE0) / 16. > B4[y & 3][x] else 1
                b = b << 2 | k
            o.append(b)
    return bytes(o)
def w(n, b): open(src + n, 'wb').write(bytes(b))
if __name__ == '__main__':
    w('gen_chars.bin', charset())
    # ---- one piece of code per wall height and buffer: X = column, (tp) = the 32 shades of this column of the texture
    TP = int(sys.argv[1]) if len(sys.argv) > 1 else 0x02; BASE = 0x7000; code = bytearray(); ent = [[], []]; NEXT = 0
    row = lambda b, r: 0xC000 + b * 0x800 + (r & 1) * 0x400 + (r >> 1) * 40 + OX
    for b in range(2):
        for H in HS:
            ent[b].append(BASE + len(code)); last = -1; top = max(0, (ROWS - H) // 2)
            for r in range(top, ROWS - top):
                v = v_of(r, H)
                if v != last: code += bytes([0xA0, v, 0xB1, TP]); last = v
                a = row(b, r); code += bytes([0x9D, a & 255, a >> 8])
            code += bytes([0x60])
    # ---- ceiling and floor: pairs of rows from outside to the middle; y = pairs to draw
    bgent = [[], []]
    for b in range(2):
        for k in reversed(range(25)):                        # k pairs above the middle: rows 24-k and 25+k; entered at the old height, runs towards the new one
            bgent[b].append(BASE + len(code))
            for r in (24 - k, 25 + k): a = row(b, r); code += bytes([0xA9, bg(r), 0x9D, a & 255, a >> 8])
            code += bytes([0x88, 0xD0, 1, 0x60])             # dey, bne, rts
        bgent[b].reverse()
    w('gen_scale.bin', code); print('scalers: %d bytes, end $%04X' % (len(code), BASE + len(code))); assert BASE + len(code) <= 0xB000
    f = lambda x: x * x // 4; q1 = [f(i) for i in range(512)]; q2 = [f(i - 255) for i in range(512)]
    w('gen_sq.bin', [x & 255 for x in q1] + [x >> 8 for x in q1] + [x & 255 for x in q2] + [x >> 8 for x in q2])
    walk = story.tell(); print('story: %d steps = %d:%02d, %d bytes' % (walk.steps, walk.steps // 1500, walk.steps // 25 % 60, len(walk.b)))
    for k, t in walk.log: print('   %d:%04.1f %s' % (k // 1500, k / 25 % 60, t))
    pic = lambda T: bytes(int(T[v, u] * 16 + T[v + 1, u]) for u in range(32) for v in range(0, 32, 2)); w('gen_pics.bin', b''.join(map(pic, PICS)))
    out = open(src + 'gen.inc', 'w'); fmt = lambda L: ','.join(str(int(x) & 255) for x in L)
    def by(n, L): L = list(L); out.write(f'{n}:\n' + ''.join(f'        .byte {fmt(L[i:i + 64])}\n' for i in range(0, len(L), 64)))
    def lohi(n, L): by(n + 'L', L); by(n + 'H', [int(x) >> 8 for x in L])
    seg = lambda n, a='': out.write(f'        .segment "{n}"\n{a}')
    seg('TABLES'); by('MAPS', np.concatenate(MAPS)); lohi('TAN', TAN); by('LCA', LCA); by('LOGS', LOGS); by('LOGB', LOGB); by('HT', HT); by('FT', FT); by('MAP', MAPS[0])
    by('FOGH', [shade(d, f) * 16 for f in range(4) for d in range(16)]); by('FOGL', [shade(d, f) for f in range(4) for d in range(16)])
    by('ROOMT0', ROOMT); out.write('ROOMT = ROOMT0+16\n'); by('LCO', LCO); lohi('OFF', OFF); by('JUMP', JUMP); by('JUMP0', JUMP)
    by('FORCE', [0 if x else 32 for x in FINE]); by('HALF', [min(25, h // 2) for h in HS]); by('SINE', [round(27 * math.sin((i + .5) * math.pi / 128)) for i in range(320)])
    for b in range(2): lohi(f'S{b}', ent[b]); lohi(f'B{b}', [0] + bgent[b])
    by('TB', [0x10 + 8 * ((max(t, 1) - 1) * 4 + min(f, 3)) for t in range(4) for f in range(8)]); lohi('ROW', [row(0, r) - OX + OX for r in range(50)])
    seg('SCRIPT'); by('STORY', walk.b); by('CORAL', story.CAL); by('CORAC', story.CAC); by('CORAA', story.CAA); by('TURNA', story.TA); out.write(f'FAR = {FAR}\nFAR2 = {FAR2}\nREACH = {REACH}\nCORN = {story.CN}\nTURNN = {story.TN}\nEXITPIC = {EXIT}\n')
    by('SCENES', [b for m, t, q, x, y, d in story.SCENES for b in (m, *t, *q, int(x * 256) & 255, int(x), int(y * 256) & 255, int(y) | d << 4, 0, 0, 0, 0)])
    out.write('PALL: .byte ' + ','.join(f'<PAL{i}' for i in range(len(story.PALS))) + '\nPALH: .byte ' + ','.join(f'>PAL{i}' for i in range(len(story.PALS))) + '\n')
    for i, p in enumerate(story.PALS): by(f'PAL{i}', p)
    conv = lambda t: [ord(c) - 64 if 'A' <= c <= 'Z' else ord(c) for c in t]; by('TEXTS', [c for t in story.TEXTS for c in conv(t)])
    F = [person(c, r, ph) for ph in range(4) for c, r, _ in FIGS]; n = 0; adr = []
    for ph in range(4):
        for k in range(4): adr.append(f'FIGD+{n}' if k < 3 else '0'); n += len(F[ph * 3 + k]) if k < 3 else 0
    seg('MUSDATA'); song.data(by, out); seg('TABLES2'); by('DIMT', story.DIM); out.write('.assert <DIMT = 0, error\nFIGL: .byte ' + ','.join(f'<({a})' for a in adr) + '\nFIGH: .byte ' + ','.join(f'>({a})' for a in adr) + '\n'); by('FIGD', [b for f in F for b in f])
    feet = [25 + round(WALL / d / 2 - .4) for d in (LOOP, 2 * LOOP, 3 * LOOP)]; top = [f - r for f, (_, r, _) in zip(feet, FIGS)]
    by('FIGR', top); by('FIGN', [r for _, r, _ in FIGS]); by('FIGW', [c for c, _, _ in FIGS]); by('FIGW2', [o for _, _, o in FIGS]); out.write(f'FIGK0 = {max(max(f - 25, 25 - t) for f, t in zip(feet, top))}\n')
    A = 90; out.write(f'FIGA = {A}\n'); by('FIGCOL', [int(np.clip(round(16.5 + FOC * math.tan(i * math.pi / 512)), -9, 43)) for i in range(-A, A)]); out.close()
