"""The opening: how the stripes leave the border, roll up and become the front of the cube. Writes src/loading.scr and src/film.bin.
A picture is 24 bytes: 16 pieces from top to bottom (lines, + 128 if cyan), one edge to cut (column, mask, first cell row, rows; + 128: only AND),
four lines to clear (255: none). `python3 film.py` also draws a preview."""
import math, os, numpy as np
import cube as Q
here = os.path.dirname(os.path.abspath(__file__)); SRC = here + '/../src/'
BAR = 96; N = 5 * BAR; T = 16; R = 50.
PHASE1 = dict(open=(20, 92), close=(300, 372), end=372)     # border: stripes come in, go away; the same numbers are in main.asm
P0 = Q.picture(0, 0); CUT = [y for y in range(1, 128) if np.bitwise_xor.accumulate(P0[0], 0)[y, 64] != np.bitwise_xor.accumulate(P0[0], 0)[y - 1, 64]]
XL, XR = P0[4] + 64, P0[5] + 64; YT, YB = P0[2][0][8] + 32, P0[3][1][8] + 32; SQ = [YT] + [c + 32 for c in CUT] + [YB]
smooth = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1., max(0., t)))
def roll1(f): return max(0, f - 92) // 2                    # lines, opening
ROLL0 = roll1(PHASE1['end'])


def film():
    out, xl, xr, yt, yb = [], 0, 256, 0, 192; hist = []
    # the way of the roll in lines: ends so that the middle of the square is the middle of a red stripe
    v = [.5 + 1.1 * smooth((f - 60) / 150) - 1.6 * smooth((f - 330) / 90) for f in range(N)]; s = np.cumsum(v)
    want = 2.5 * T; end = ROLL0 + 96 + s[-1]; fix = (want - end + T) % (2 * T) - T; s = s * (1 + fix / s[-1])
    for f in range(N):
        k = smooth((f - 90) / 110) ** 1.5 / R; m = smooth((f - 350) / 80)
        h = min(96, 1 / k if k > 0 else 1e9); h = h * (1 - m) + (YB - YT) / 2 * m; mid = 96 * (1 - m) + (YT + YB) / 2 * m
        line = []
        for y in range(192):
            d = y + .5 - mid
            if abs(d) > h: line.append(0); continue
            a = min(.999, max(-.999, k * d)); u = (ROLL0 + 96 + s[f] + (math.asin(a) / k if k else d)) / T      # number of the stripe
            q = np.interp(y + .5, SQ, range(6)) ; base = 2 * round((u - q) / 2) if abs(d) < 1 else None
            line.append((u, q))
        c = [i for i, l in enumerate(line) if l]; u0 = (ROLL0 + 96 + s[f]) / T; off = 2 * round((u0 - 2.5) / 2)
        col = [0 if not l else 1 + (int(math.floor(l[0] * (1 - m) + (l[1] + off) * m)) & 1) for l in line]
        # cut the edges: the left one in even pictures, the right one in odd ones, at most 8 dots and never across the border of a cell
        w = 128 - 40 * smooth(f / 90) - (88 - (XR - XL) / 2) * smooth((f - 210) / 200); edge = [255, 0, 0, 0]
        r0, r1 = yt // 8, (yb + 7) // 8; part = 128 if (yt, yb) != (0, 192) else 0
        if (f + 1) % 48 < 4: pass                         # the music needs the time for new patterns
        elif f % 2 == 0:
            g = round(128 - w)
            if g > xl: g = min(g, (xl // 8 + 1) * 8); edge = [xl // 8, 255 >> (g - xl // 8 * 8) if g % 8 else 0, r0, r1 - r0 | part]; xl = g
        else:
            g = round(128 + w)
            if g < xr: c8 = (xr - 1) // 8; g = max(g, c8 * 8); edge = [c8, 255 << (8 - (g - c8 * 8)) & 255 if g % 8 else 0, r0, r1 - r0 | part]; xr = g
        clear = []; nt, nb = c[0], c[-1] + 1
        while yt < nt and len(clear) < 2: clear.append(yt); yt += 1
        n = len(clear)
        while yb > nb and len(clear) < n + 2: yb -= 1; clear.append(yb)
        runs = []
        for y in range(192):
            q = max(0, col[y] - 1) if yt <= y < yb else (runs[-1][1] if runs else 0)
            if runs and runs[-1][1] == q: runs[-1][0] += 1
            else: runs.append([1, q])
        i = 0
        while len(runs) > 16:                              # the thinnest stripe at the rim is left out
            j = min(range(1, len(runs) - 1), key=lambda j: runs[j][0]); runs[j - 1][0] += runs[j][0] + runs[j + 1][0]; del runs[j:j + 2]
        while len(runs) < 16:
            j = max(range(len(runs)), key=lambda j: runs[j][0]); a = runs[j][0] // 2; runs[j:j + 1] = [[a, runs[j][1]], [runs[j][0] - a, runs[j][1]]]
        assert sum(r[0] for r in runs) == 192 and all(0 < r[0] < 128 for r in runs)
        out.append(bytes([r[0] | r[1] << 7 for r in runs] + edge + (clear + [255] * 4)[:4])); hist.append((xl, xr, yt, yb, runs))
    assert hist[-1][:4] == (XL, XR, YT, YB), (hist[-1][:4], (XL, XR, YT, YB)); return b''.join(out), hist


def look(h):
    xl, xr, yt, yb, runs = h; im = np.zeros((192, 256), int); y = 0
    for n, c in runs: im[y:y + n] = 5 if c else 2; y += n
    im[:yt] = 0; im[yb:] = 0; im[:, :xl] = 0; im[:, xr:] = 0; return im


if __name__ == '__main__':
    b, h = film(); open(SRC + 'film.bin', 'wb').write(b)
    open(SRC + 'loading.scr', 'wb').write(b'\xFF' * 6144 + b''.join(bytes([5 if (r * 8 // T) & 1 else 2]) * 32 for r in range(24)))
    print(len(h), 'pictures,', len(b), 'bytes; square', XL, XR, SQ, 'roll at the start', ROLL0)
    if os.path.isdir('/tmp/zx/p'):
        from PIL import Image
        pal = np.zeros((8, 3), np.uint8); pal[2] = (215, 0, 0); pal[5] = (0, 215, 215); p = [pal[look(h[i])] for i in range(0, N, 20)]
        while len(p) % 6: p.append(p[-1] * 0)
        Image.fromarray(np.vstack([np.hstack([np.pad(q, ((2, 2), (2, 2), (0, 0)), constant_values=60) for q in p[i:i + 6]]) for i in range(0, len(p), 6)])).save('/tmp/zx/p/film.png')
