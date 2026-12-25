"""Writes the films and the records of the line engine: src/films.bin, src/films2.bin, src/records.bin, src/records2.bin, src/strips.bin. What they are: film.py"""
import os, sys, numpy as np, cairocffi as cairo
import film as F, player
here = os.path.dirname(os.path.abspath(__file__)); SRC = here + '/../src/'; BAR = 96
# letters of the title: strokes on a grid of 4 x 6, own design
G = {'P': [(0, 6, 0, 0, 3, 0, 4, 1, 4, 2, 3, 3, 0, 3)], 'I': [(2, 0, 2, 6)], 'L': [(0, 0, 0, 6, 4, 6)], 'O': [(1, 0, 3, 0, 4, 1, 4, 5, 3, 6, 1, 6, 0, 5, 0, 1, 1, 0, 2, 0)], 'T': [(0, 0, 4, 0), (2, 0, 2, 6)], 'N': [(0, 6, 0, 0, 4, 6, 4, 0)], 'E': [(4, 0, 0, 0, 0, 6, 4, 6), (0, 3, 3, 3)],
     'C': [(4, 1, 3, 0, 1, 0, 0, 1, 0, 5, 1, 6, 3, 6, 4, 5)], 'A': [(0, 6, 0, 2, 2, 0, 4, 2, 4, 6), (0, 4, 4, 4)], 'U': [(0, 0, 0, 5, 1, 6, 3, 6, 4, 5, 4, 0)], 'D': [(0, 0, 0, 6, 2, 6, 4, 4, 4, 2, 2, 0, 0, 0, 0, 2)], 'S': [(4, 1, 3, 0, 1, 0, 0, 1, 0, 2, 1, 3, 3, 3, 4, 4, 4, 5, 3, 6, 1, 6, 0, 5)], '5': [(4, 0, 0, 0, 0, 3, 3, 3, 4, 4, 4, 5, 3, 6, 0, 6)], '6': [(3, 0, 1, 0, 0, 1, 0, 5, 1, 6, 3, 6, 4, 5, 4, 4, 3, 3, 0, 3)], '.': [(1.8, 6, 2.2, 6)], ' ': []}
def strips(text, w, h, stroke):
    """columns of 8 x 32 dots: a letter is black, everything else is set"""
    s = cairo.ImageSurface(cairo.FORMAT_A8, len(text) * w, 32); c = cairo.Context(s); c.set_line_width(stroke); c.set_line_cap(cairo.LINE_CAP_SQUARE); c.set_line_join(cairo.LINE_JOIN_BEVEL)
    for i, ch in enumerate(text):
        for q in G[ch]:
            for k in range(0, len(q), 2): (c.move_to if k == 0 else c.line_to)(i * w + stroke / 2 + 1.5 + q[k] * (w - stroke - 4) / 4, (32 - h) / 2 + stroke / 2 + q[k + 1] * (h - stroke) / 6)
            c.stroke()
    a = np.frombuffer(bytes(s.get_data()), np.uint8).reshape(32, s.get_stride())[:, :len(text) * w] < 128
    return [bytes(np.packbits(a[:, x:x + 8], axis=1)[:, 0]) for x in range(0, a.shape[1], 8)]
TITLE = strips('PILOT TONE', 24, 30, 6); CREDIT = strips('CLAUDE OPUS 5.6', 16, 22, 3.4); GROUP = strips('LATENT', 24, 24, 5); BLANK = [b'\xFF' * 32]
SETS = [TITLE + BLANK, CREDIT + GROUP]
NONE = (255, 0, 0)
def rec(ay, roll, veil=127, strip=NONE): return ay + bytes([roll - 48 & 255, veil, *strip])
def veils(t, a, value): return (t - a) | value << 7 if a <= t < a + 72 else None
def write(t, a, first, cols, col0, row):
    k = t - a
    if 0 <= k < 2 * cols: return (col0 + k // 2 | (k & 1) << 7, first + k // 2 if first < len(SETS[0]) - 1 or first != 30 else 30, row)


def opening(n=384):
    ay = player.record(0, n); out = []
    for t in range(n):
        roll = max(0, t - 92) // 2; v = next((q for q in (veils(t, 20, 1), veils(t, 308, 0)) if q is not None), 127); s = NONE
        if 108 <= t < 168: k = t - 108; s = (1 + k // 2 | (k & 1) << 7, k // 2, 10)
        if 240 <= t < 300: k = t - 240; s = (1 + k // 2 | (k & 1) << 7, 30, 10)
        out.append(rec(ay[t], roll, v, s))
    return out
DROLL = lambda t: t // 3
def data(n=278):
    ay = player.record(0, 50 * F.BAR + 10 + n, 50 * F.BAR + 10); out = []
    for t in range(n):
        v = next((q for q in (veils(t, 6, 1), veils(t, 204, 0)) if q is not None), 127); s = NONE
        if 60 <= t < 84: s = (254, 83 - t if 0 else t - 60, 0)
        out.append(rec(ay[t], DROLL(t), v, s))
    return out
def finale(n=480):
    ay = player.record(78, n); out = []; pos = 0.
    for t in range(n):
        v = next((q for q in (veils(t, 8, 1), veils(t, 372, 0)) if q is not None), 127); s = NONE; pos += .5 * (1 - F.smooth((t - 230) / 110)) if t else 0
        if 96 <= t < 156: k = t - 96; s = (1 + k // 2 | (k & 1) << 7, k // 2, 8)
        if 168 <= t < 204: k = t - 168; s = (7 + k // 2 | (k & 1) << 7, 30 + k // 2, 13)
        out.append(rec(ay[t], int(pos), v, s))
    return out


FILMS = [F.film1(), F.film2()]; F4 = F.film4(DROLL(278)); FILMS2 = [F.film3(), F4]; R1 = opening() + data(); R2 = finale()
if __name__ == '__main__':
    w = lambda n, b: (open(SRC + n, 'wb').write(b), print(n, len(b)))
    w('films.bin', b''.join(b''.join(f.out) for f in FILMS)); w('films2.bin', b''.join(b''.join(f.out) for f in FILMS2)); w('records.bin', b''.join(R1)); w('records2.bin', b''.join(R2)); w('strips.bin', b''.join(b''.join(s) for s in SETS))
    open(SRC + 'loading.scr', 'wb').write(b'\xFF' * 6144 + b''.join(bytes([5 if r * 8 // F.STRIPE & 1 else 2]) * 32 for r in range(24)))
    runs = []; [runs.__setitem__(-1, (runs[-1][0] + 1, q)) if runs and runs[-1][1] == q else runs.append((1, q)) for q in F.DATA]
    lens = [len(f.out) for f in FILMS + FILMS2]
    open(SRC + 'films.inc', 'w').write('; written by gen/records.py\n' + ''.join(f'FILM{i} EQU {n}\n' for i, n in zip((1, 2, 3, 4), lens)) + 'bits: DB ' + ','.join(str(n | q << 7) for n, q in runs) + ',0\n' + f'STRIPS1 EQU {32 * len(SETS[0])}\nSTRIPS2 EQU {32 * len(SETS[1])}\n')
    print([f.r for f in FILMS + FILMS2], len(runs))
