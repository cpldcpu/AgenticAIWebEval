"""Writes src/gfx.h: the text font, the climbers' sprite frames and their precomputed paths.

Font: ASCII 32-95, 10 rows, 2-pixel stems, proportional (2 pixels between glyphs).

Climbers: 16x16 hardware sprites, 3 colours (1 outline, 2 coat, 3 face), four walking frames
facing right and the same mirrored. They climb the endless staircase of scenes.py: one step a
beat (24 frames), hopping in the first HOP frames of the beat. path[k][p]: where a climber that
starts the beat on step k is at frame p of the beat: sprite top-left on the screen (display
pixels) and its frame. Step 16 is step 0: the view along (1,1,1) cannot tell them apart.
Usage: python gen_gfx.py  (also checks how many climbers the 8-channel multiplexer would drop)
"""
import os, math
import numpy as np
import scene as S
import scenes as SC

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'src', 'gfx.h')

# 10 rows, 2-pixel stems, proportional: each glyph is as wide as its rows; 2 pixels between glyphs
F = {}
def g(ch, rows): F[ch] = rows.split()
g('A', '.XXXXX. XX...XX XX...XX XX...XX XXXXXXX XX...XX XX...XX XX...XX XX...XX XX...XX')
g('B', 'XXXXXX. XX...XX XX...XX XX...XX XXXXXX. XX...XX XX...XX XX...XX XX...XX XXXXXX.')
g('C', '.XXXXX. XX...XX XX..... XX..... XX..... XX..... XX..... XX..... XX...XX .XXXXX.')
g('D', 'XXXXXX. XX...XX XX...XX XX...XX XX...XX XX...XX XX...XX XX...XX XX...XX XXXXXX.')
g('E', 'XXXXXX XX.... XX.... XX.... XXXXX. XX.... XX.... XX.... XX.... XXXXXX')
g('F', 'XXXXXX XX.... XX.... XX.... XXXXX. XX.... XX.... XX.... XX.... XX....')
g('G', '.XXXXX. XX...XX XX..... XX..... XX..XXX XX...XX XX...XX XX...XX XX...XX .XXXXX.')
g('H', 'XX...XX XX...XX XX...XX XX...XX XXXXXXX XX...XX XX...XX XX...XX XX...XX XX...XX')
g('I', 'XX XX XX XX XX XX XX XX XX XX')
g('J', '.....XX .....XX .....XX .....XX .....XX .....XX .....XX .....XX XX...XX .XXXXX.')
g('K', 'XX...XX XX..XX. XX.XX.. XXXX... XXX.... XXXX... XX.XX.. XX..XX. XX...XX XX...XX')
g('L', 'XX.... XX.... XX.... XX.... XX.... XX.... XX.... XX.... XX.... XXXXXX')
g('M', 'XX.....XX XXX...XXX XXXX.XXXX XX.XXX.XX XX..X..XX XX.....XX XX.....XX XX.....XX XX.....XX XX.....XX')
g('N', 'XX....XX XXX...XX XXXX..XX XX.XX.XX XX..XXXX XX...XXX XX....XX XX....XX XX....XX XX....XX')
g('O', '.XXXXX. XX...XX XX...XX XX...XX XX...XX XX...XX XX...XX XX...XX XX...XX .XXXXX.')
g('P', 'XXXXXX. XX...XX XX...XX XX...XX XXXXXX. XX..... XX..... XX..... XX..... XX.....')
g('Q', '.XXXXX. XX...XX XX...XX XX...XX XX...XX XX...XX XX...XX XX.X.XX XX..XX. .XXX.XX')
g('R', 'XXXXXX. XX...XX XX...XX XX...XX XXXXXX. XX.XX.. XX..XX. XX...XX XX...XX XX...XX')
g('S', '.XXXXX. XX...XX XX..... XX..... .XXXXX. .....XX .....XX .....XX XX...XX .XXXXX.')
g('T', 'XXXXXX ..XX.. ..XX.. ..XX.. ..XX.. ..XX.. ..XX.. ..XX.. ..XX.. ..XX..')
g('U', 'XX...XX XX...XX XX...XX XX...XX XX...XX XX...XX XX...XX XX...XX XX...XX .XXXXX.')
g('V', 'XX...XX XX...XX XX...XX XX...XX XX...XX XX...XX .XX.XX. .XX.XX. ..XXX.. ..XXX..')
g('W', 'XX.....XX XX.....XX XX.....XX XX.....XX XX.....XX XX..X..XX XX.XXX.XX XXXX.XXXX XXX...XXX XX.....XX')
g('X', 'XX...XX XX...XX .XX.XX. .XX.XX. ..XXX.. ..XXX.. .XX.XX. .XX.XX. XX...XX XX...XX')
g('Y', 'XX...XX XX...XX XX...XX .XX.XX. ..XXX.. ..XXX.. ..XXX.. ..XXX.. ..XXX.. ..XXX..')
g('Z', 'XXXXXXX .....XX ....XX. ....XX. ...XX.. ..XX... .XX.... .XX.... XX..... XXXXXXX')
g('0', '.XXXXX. XX...XX XX...XX XX..XXX XX.X.XX XX.X.XX XXX..XX XX...XX XX...XX .XXXXX.')
g('1', '..XX .XXX XXXX ..XX ..XX ..XX ..XX ..XX ..XX ..XX')
g('2', '.XXXXX. XX...XX .....XX .....XX ....XX. ...XX.. ..XX... .XX.... XX..... XXXXXXX')
g('3', 'XXXXXX. .....XX .....XX .....XX .XXXXX. .....XX .....XX .....XX .....XX XXXXXX.')
g('4', 'XX...XX XX...XX XX...XX XX...XX XXXXXXX .....XX .....XX .....XX .....XX .....XX')
g('5', 'XXXXXXX XX..... XX..... XX..... XXXXXX. .....XX .....XX .....XX XX...XX .XXXXX.')
g('6', '.XXXXX. XX...XX XX..... XX..... XXXXXX. XX...XX XX...XX XX...XX XX...XX .XXXXX.')
g('7', 'XXXXXXX .....XX .....XX ....XX. ...XX.. ..XX... ..XX... ..XX... ..XX... ..XX...')
g('8', '.XXXXX. XX...XX XX...XX XX...XX .XXXXX. XX...XX XX...XX XX...XX XX...XX .XXXXX.')
g('9', '.XXXXX. XX...XX XX...XX XX...XX XX...XX .XXXXXX .....XX .....XX XX...XX .XXXXX.')
g('.', '.. .. .. .. .. .. .. .. XX XX')
g(',', '.. .. .. .. .. .. .. XX XX .X')
g(':', '.. .. XX XX .. .. .. .. XX XX')
g('!', 'XX XX XX XX XX XX XX .. XX XX')
g('?', '.XXXXX. XX...XX .....XX .....XX ....XX. ...XX.. ..XX... ....... ..XX... ..XX...')
g('-', '..... ..... ..... ..... XXXXX XXXXX ..... ..... ..... .....')
g("'", 'XX XX .X .. .. .. .. .. .. ..')
g('/', '....XX ....XX ...XX. ...XX. ..XX.. ..XX.. .XX... .XX... XX.... XX....')
g('(', '..XX .XX. XX.. XX.. XX.. XX.. XX.. XX.. .XX. ..XX')
g(')', 'XX.. .XX. ..XX ..XX ..XX ..XX ..XX ..XX .XX. XX..')
g('&', '.XXXX... XX..XX.. XX..XX.. .XXXX... .XXX.... XX.XX.XX XX..XXX. XX...XX. XX..XXX. .XXXX.XX')
g('+', '...... ...... ..XX.. ..XX.. XXXXXX XXXXXX ..XX.. ..XX.. ...... ......')
g('=', '...... ...... ...... XXXXXX ...... ...... XXXXXX ...... ...... ......')
g('"', 'XX.XX XX.XX .X..X ..... ..... ..... ..... ..... ..... .....')
g(' ', '.... .... .... .... .... .... .... .... .... ....')

def font_rows():
    """-> per ASCII 32-95: width in pixels, 10 rows of 16 bits (left aligned)"""
    out = []
    for c in range(32, 96):
        rows = F.get(chr(c), F['?'])
        assert len(rows) == 10 and len(set(map(len, rows))) == 1, chr(c)
        bits = [sum(0x8000 >> i for i, ch in enumerate(r) if ch == 'X') for r in rows]
        out.append((len(rows[0]), bits))
    return out

# ---- climbers: 16x16, facing right. Upper body and four leg poses
UPPER = [
    '......111.......',
    '.....13331......',
    '.....13331......',
    '......131.......',
    '.....12221......',
    '....1222221.....',
    '....1222221.....',
    '....1322221.....',
    '.....12221......',
    '.....11111......',
]
LEGS = [
    ['.....1..1.......', '....11...1......', '....1....1......', '...11.....1.....', '...1......11....', '..111.....111...'],
    ['.....1.1........', '.....1..1.......', '.....1...1......', '....11...1......', '....1....11.....', '...111...111....'],
    ['......11........', '......11........', '......11........', '.....1.1........', '.....1.1........', '....111111......'],
    ['......1.1.......', '.....1..1.......', '....1...1.......', '....1....1......', '...11....1......', '..111...111.....'],
]

def walker_frames():
    frames = []
    for legs in LEGS:
        rows = UPPER + legs
        frames.append(rows)
    frames += [[r[::-1] for r in f] for f in frames]          # facing left
    words = []
    for f in frames:
        w = []
        for r in f:
            a = b = 0
            for i, ch in enumerate(r):
                v = int(ch) if ch != '.' else 0
                if v & 1: a |= 0x8000 >> i
                if v & 2: b |= 0x8000 >> i
            w.append((a, b))
        words.append(w)
    return words

BEAT, HOP = 24, 12

def step_tops():
    """screen position (display pixels) of the middle of each step's top face"""
    cam = S.Cam(S.view(0, 0, 0), SC.STAIR_SCALE, 160, SC.STAIR_CY, SC.stairs(SC.BAR * 2) and SC.STAIR_CENTRE)
    tops = []
    for (lo, ext) in SC.stair_boxes():
        P = [(lo[0] + ext[0] / 2, lo[1] + ext[1] / 2, lo[2] + ext[2])]
        p, _ = cam.project(P)
        tops.append((p[0][0], p[0][1] - S.MARG))
    return tops

def paths(tops):
    n = len(tops)
    out = []
    for k in range(n):
        (x0, y0), (x1, y1) = tops[k], tops[(k + 1) % n]
        if k == n - 1:                          # step 16 is step 0 seen along (1,1,1)
            pass
        face = 0 if x1 >= x0 else 4
        for p in range(BEAT):
            h = min(1.0, p / HOP)
            e = h * h * (3 - 2 * h)
            x = x0 + (x1 - x0) * e
            y = y0 + (y1 - y0) * e - 7 * math.sin(math.pi * h)
            img = face + ((p // 3) % 4 if p < HOP else 2)
            out.append((int(round(x)) - 8, int(round(y)) - 15, img))
    return out

def multiplex_drops(path, walkers=16, channels=8):
    worst = 0
    for b in range(16):
        for p in range(BEAT):
            ys = sorted(path[((b + i) % 16) * BEAT + p][1] for i in range(walkers))
            ends = [-100] * channels
            drop = 0
            for y in ys:
                for c in range(channels):
                    if y >= ends[c]:
                        ends[c] = y + 17; break
                else: drop += 1
            worst = max(worst, drop)
    return worst

def main():
    f = font_rows()
    w = walker_frames()
    tops = step_tops()
    path = paths(tops)
    print('step tops:', [(round(x), round(y)) for x, y in tops])
    print('worst climbers dropped by the multiplexer:', multiplex_drops(path))
    h = '// generated by proto/gen_gfx.py\n#pragma once\n'
    h += 'static const u8 font_w[64] = {' + ','.join(str(w) for w, _ in f) + '};\n'
    h += 'static const u16 font[64][10] = {\n' + ',\n'.join('  {' + ','.join(f'0x{v:04x}' for v in b) + '}' for _, b in f) + '\n};\n'
    h += f'#define CLIMB_FRAMES {len(w)}\nstatic const u16 climber[{len(w)}][16][2] = {{\n'
    h += ',\n'.join('  {' + ','.join(f'{{0x{a:04x},0x{b:04x}}}' for a, b in fr) + '}' for fr in w) + '\n};\n'
    h += f'#define CLIMB_STEPS {len(tops)}\n#define CLIMB_BEAT {BEAT}\n'
    h += f'static const s16 climb_path[{len(path)}][3] = {{\n'
    h += ',\n'.join('  ' + ','.join(f'{{{x},{y},{i}}}' for x, y, i in path[k:k + 8]) for k in range(0, len(path), 8)) + '\n};\n'
    open(OUT, 'w').write(h)
    print('wrote', OUT)

if __name__ == '__main__':
    main()
