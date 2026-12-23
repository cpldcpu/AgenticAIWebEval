"""Generates everything that is not code: python3 source/gen/build.py"""
import math
import os
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import figures, song, story          # noqa: E402
from font import FONT, LOGO, DIGITS          # noqa: E402
SRC = Path(__file__).parent.parent / "src"
CX, CY, RADIUS = 100, 104, 81
TEXTROW, TEXTCOL, DIGROW = 14 - 13, 26, 2


def bits(cell):
    return bytes(int("".join("1" if b else "0" for b in row), 2) for row in cell)


def words(name, v): return f"{name}:\n" + "".join("        .word " + ", ".join(map(str, v[i:i + 12])) + "\n" for i in range(0, len(v), 12))
def bytes_(name, v): return f"{name}:\n" + "".join("        .byte " + ", ".join(str(x & 255) for x in v[i:i + 24]) + "\n" for i in range(0, len(v), 24))


# ---- the disc -----------------------------------------------------------------------------------------------
yy, xx = np.mgrid[0:200, 0:320]
r = np.hypot(xx - (CX - .5), yy - (CY - .5))
disc = (r < 25) & (r > 3.2) | (r >= 28) & (r < 66) & (r % 3 < 1.55) | (r >= 68) & (r < 92) & ((r - 68) % 6 < 1.0) | (r >= 92.5) & (r < 96)
sets, screen = [[bytes(8)] for _ in range(4)], np.zeros((25, 40), int)
SETOF = lambda row: 0 if row < 7 else 1 if row < 13 else 2 if row < 19 else 3


def put(row, col, cell):
    s = sets[SETOF(row)]
    b = bits(cell)
    if b not in s:
        s.append(b)
    screen[row, col] = s.index(b)
    return screen[row, col]


cells = []
for cy in range(25):
    for cx in range(26):
        c = disc[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8]
        if not c.any():
            continue
        put(cy, cx, c)
        dx, dy = cx * 8 + 3.5 - (CX - .5), cy * 8 + 3.5 - (CY - .5)
        rr, a = math.hypot(dx, dy), math.degrees(math.atan2(dx, -dy)) % 360
        q = r[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8][c]
        z = 12 if (q > 92).mean() > .4 else min(11, int(rr // 8)) if (q >= 26).mean() > .5 else min(2, int(rr // 8))
        if z < 3 and (q >= 26).mean() > .5: z = 3
        cells.append((cy, cx, z, round(a / 6) % 60))
# digits: 4 x 7 cells, in the sets of rows 2-6 and 7-8
dig = []
for d in range(11):
    for y in range(7):
        for x in range(4):
            keep = screen[DIGROW + y, 26 + x]
            dig.append(put(DIGROW + y, 26 + x, DIGITS[d][y * 8:y * 8 + 8, x * 8:x * 8 + 8]))
            screen[DIGROW + y, 26 + x] = 0
# letters: set 2 (text) and "RPM" in set 1
code = {" ": 0}
for ch, g in FONT.items():
    if bits(g) not in sets[2]: sets[2].append(bits(g))
    code[ch] = sets[2].index(bits(g))
for i, ch in enumerate("RPM"):
    put(DIGROW + 8, 37 + i, FONT[ch])
for y in range(3):
    for x in range(14):
        put(21 + y, 26 + x, LOGO[y * 8:y * 8 + 8, x * 8:x * 8 + 8])
print("characters per set:", [len(s) for s in sets], "cells painted:", len(cells))
assert all(len(s) <= 256 for s in sets)
for i, n in enumerate("AB"):
    (SRC / f"gen_sets{n}.bin").write_bytes(b"".join(b"".join(s).ljust(2048, b"\0") for s in sets[2 * i:2 * i + 2]))
    sc = np.zeros(1024, np.uint8)
    rows = range(0, 13) if i == 0 else range(13, 25)
    for y in rows:
        sc[y * 40:y * 40 + 40] = screen[y]
    (SRC / f"gen_scr{n}.bin").write_bytes(sc.tobytes())

# ---- figures: 11 poses x 11 angles per bank; angle 0 = up, clockwise
def sprite(m): return bytes(int("".join("1" if b else "0" for b in list(row) + [0] * 3)[k:k + 8], 2) for row in m for k in (0, 8, 16)) + b"\0"


jump = {o: [sprite(figures.raster(figures.jump(p), o * 18)) for p in range(11)] for o in range(20)}
UPPER, LOWER = [15, 16, 17, 18, 19, 0, 1, 2, 3, 4, 5], list(range(5, 16))
(SRC / "gen_sprA.bin").write_bytes(b"".join(b"".join(jump[o]) for o in UPPER))
(SRC / "gen_stand.bin").write_bytes(b"".join(jump[0]))
(SRC / "gen_sprB.bin").write_bytes(b"".join(b"".join(jump[o]) for o in LOWER))
runs = {o: [sprite(figures.raster(figures.run(p), o * 18)) for p in range(10)] for o in range(20)}
(SRC / "gen_sideb.bin").write_bytes(b"".join(b"".join(x[:63] for x in runs[o]) for o in range(10)))

# ---- tables
f = lambda n: n * n // 4
sq = [f(n) for n in range(512)]
sn = [f(abs(n - 255)) for n in range(512)]
(SRC / "gen_squares.bin").write_bytes(bytes(v & 255 for v in sq) + bytes(v >> 8 for v in sq) + bytes(v & 255 for v in sn) + bytes(v >> 8 for v in sn))
sinu = [round(128 + 127 * math.sin(math.radians(i * 1.5))) for i in range(240)]
orient = [round(i / 12) % 20 for i in range(240)]
ptrU = [128 + 11 * UPPER.index(o) if o in UPPER else 128 for o in range(20)]
ptrL = [128 + 11 * LOWER.index(o) if o in LOWER else 128 for o in range(20)]
ordA = [0, 19, 1, 18, 2, 17, 3, 16, 4, 15, 5, 14, 6, 13, 7, 12, 8, 11, 9, 10]
ordB = [19, 0, 18, 1, 17, 2, 16, 3, 15, 4, 14, 5, 13, 6, 12, 7, 11, 8, 10, 9]
rpm = [int(i / 256 * story.RPM + .5) for i in range(256)]
w = lambda fn: [max(0, min(7, round(fn(i / 60)))) for i in range(60)] + [0] * 4
WAVES = [w(lambda x: 0), w(lambda x: 7 * (.5 + .5 * math.cos(2 * math.pi * x)) ** 1.6), w(lambda x: 7 * (1 - x) ** 1.8), w(lambda x: 6 if x < .5 else 1), w(lambda x: 7 if x < .3 else 1)]
RAMPS = [                                         # dark to bright, 16 steps; the rings add 0-4 and the light wave up to 7
    [0] * 16,
    [0, 0, 0, 0, 11, 11, 11, 11, 12, 12, 12, 15, 15, 15, 1, 1],            # grey: at rest
    [0, 0, 6, 6, 6, 6, 6, 11, 11, 4, 4, 14, 14, 3, 3, 1],                  # blue: 45
    [0, 0, 9, 9, 9, 2, 2, 2, 8, 8, 8, 10, 10, 7, 7, 1],                    # red: 78
    [0, 0, 6, 6, 6, 6, 4, 4, 14, 14, 14, 3, 3, 13, 13, 1],                 # 150: blue to cyan
    [0, 0, 9, 9, 9, 11, 11, 8, 8, 5, 5, 5, 13, 13, 7, 1],                  # green
    [0, 0, 6, 6, 6, 4, 4, 4, 4, 10, 10, 10, 15, 7, 7, 1],                  # violet to rose
    [0, 0, 6, 6, 6, 6, 6, 6, 11, 11, 11, 14, 14, 14, 3, 3],                # night
    [0, 0, 2, 2, 2, 2, 2, 8, 8, 8, 8, 10, 7, 7, 7, 1],                     # fire
    [0, 0, 11, 11, 11, 5, 5, 5, 3, 3, 3, 13, 13, 7, 1, 1],                 # acid
]
P = np.zeros((16, 128), int)
for z in range(3):
    for i in range(120): P[z, i] = 7 if i % 60 < 30 else 3                   # the label: two halves
    for i in range(120):
        if i % 60 < 4: P[z, i] = 0
for i in range(120): P[12, i] = 7 if i % 3 == 0 else 0                       # the rim: 20 dots
(SRC / "gen_P.bin").write_bytes(bytes(P.astype(np.uint8).flatten()))
paint = ['; written by gen/build.py: the light of every cell, row by row', '        .export paint, P, R', '        .segment "PAINT"', 'P:      .incbin "gen_P.bin"', 'R:      .res 128', 'paint:']
for cy, cx, z, s in sorted(cells):
    paint.append(f"        ldy P+{z * 128 + s},x\n        lda R+{z * 8},y\n        sta $D800+{cy * 40 + cx}")
paint.append("        rts")
(SRC / "gen_paint.s").write_text("\n".join(paint) + "\n")

# ---- song and story
s, pre = story.build()
o = ['; written by gen/build.py', '        .include "gen_const.inc"', "        .export order0, order1, order2, patlo, pathi, notelo, notehi, abslo, abshi, wtw, wtn, insw, insad, inssr, inspw, inspd, insgate, cutbase, cutlfo, leadins",
     "        .export sinu, cosu, orient, ptrU, ptrL, ordA, ordB, posetab, posecol, rpmH, rpmL, digitmap, ramps, waves, script, texts, sideb, runpose, sidedst", '        .segment "SONG"']
B = song.bars + [(0, 0, 0, 0, 0, "ACID")] * 2
names = list(song.INS)
o += [bytes_(f"order{v}", [b[v] for b in B]) for v in range(3)]
o += [bytes_("cutbase", [min(255, b[3]) for b in B]), bytes_("cutlfo", [b[4] for b in B]), bytes_("leadins", [names.index(b[5]) for b in B])]
o += ["patlo:  .byte " + ", ".join(f"<pt{i}" for i in range(len(song.pats))), "pathi:  .byte " + ", ".join(f">pt{i}" for i in range(len(song.pats)))]
o += [bytes_(f"pt{i}", p) for i, p in enumerate(song.pats)]
fr = [min(65535, round(440 * 2 ** ((n - 57) / 12) * 2 ** 24 / 985248)) for n in range(108)]
o += [bytes_("notelo", [v & 255 for v in fr]), bytes_("notehi", [v >> 8 for v in fr]), bytes_("abslo", [v & 255 for v in song.ABS]), bytes_("abshi", [v >> 8 for v in song.ABS])]
ww, wn, st = [], [], []
for t, loop, *_ in song.INS.values():
    st.append(len(ww))
    for a, b in t: ww.append(a); wn.append(b)
    ww.append(255); wn.append(st[-1] + loop)
assert len(ww) < 256
I = list(song.INS.values())
o += [bytes_("wtw", ww), bytes_("wtn", wn), bytes_("insw", st), bytes_("insad", [i[2] for i in I]), bytes_("inssr", [i[3] for i in I]), bytes_("inspw", [i[4] for i in I]), bytes_("inspd", [i[5] for i in I]), bytes_("insgate", [i[6] for i in I])]
o += ['        .segment "STORY"', bytes_("script", story.encode(s))]
o += ["texts:  .word " + ", ".join(f"tx{i}" for i in range(len(story.TEXTS)))]
for i, L in enumerate(story.TEXTS):
    assert all(len(l) <= 14 for l in L) and len(L) <= 3, L
    b = []
    for l in L: b += [code[c] for c in l] + [254]
    o.append(bytes_(f"tx{i}", b[:-1] + [255]))
tri = lambda j: min(j, 20 - j)
o += [bytes_("sinu", sinu), bytes_("cosu", [sinu[(i - 60) % 240] for i in range(240)]), bytes_("orient", orient), bytes_("ptrU", ptrU), bytes_("ptrL", ptrL), bytes_("ordA", ordA), bytes_("ordB", ordB), bytes_("rpmH", [v // 100 for v in rpm]), bytes_("rpmL", [v % 100 for v in rpm]),
      bytes_("digitmap", dig), bytes_("ramps", sum(RAMPS, [])), bytes_("waves", sum(WAVES, []))]
o += ['        .segment "SIDEB"', 'sideb:  .incbin "gen_sideb.bin"', bytes_("runpose", [j % 10 for j in range(20)])]
# where the stored angles 0-9 go: (upper slot, lower slot) and, turned by 180 degrees, for angle + 10
slot = lambda lst, a: lst.index(a) if a in lst else 255
o += [bytes_("sidedst", sum([[slot(UPPER, a), slot(LOWER, a), slot(UPPER, a + 10), slot(LOWER, a + 10)] for a in range(10)], []))]
o += ['        .data', bytes_("posetab", [tri(j) for j in range(20)]), bytes_("posecol", [14, 14, 3, 3, 13, 13, 1, 1, 1, 1, 1])]
o += ['        .segment "SCRA"', '        .incbin "gen_scrA.bin"', '        .segment "SETS_A"', '        .incbin "gen_setsA.bin"', '        .segment "SPR_A"', '        .incbin "gen_sprA.bin"',
      '        .segment "SCRB"', '        .incbin "gen_scrB.bin"', '        .incbin "gen_stand.bin"', '        .segment "SETS_B"', '        .incbin "gen_setsB.bin"', '        .segment "SPR_B"', '        .incbin "gen_sprB.bin"']
(SRC / "gen_data.s").write_text("\n".join(o) + "\n")
c = dict(CX=CX, CY=CY, RADIUS=RADIUS, TEXTROW=TEXTROW + 13, TEXTCOL=TEXTCOL, DIGROW=DIGROW, BARS=len(B), I_KICK=names.index("KICK"), I_BASS=names.index("BASS"), I_DRUMS=names.index("HAT"), I_MINOR=names.index("MINOR"), I_MAJOR=names.index("MAJOR"), FIRST_NMI=10515, SOLO=int(os.environ.get('SOLO', 3)))
(SRC / "gen_const.inc").write_text("".join(f"{k:9} = {v}\n" for k, v in c.items()))
print("bars", len(B), "patterns", len(song.pats), "| marks", s.marks, "| end", s.end, f"{s.end / 50.125:.1f} s")
