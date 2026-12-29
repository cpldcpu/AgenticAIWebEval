"""The slow beam. Thick lines (first phase): one brightness per line, the line under the beam in 7 slots of 8 cycles. Thin lines: runs of equal colour.
Every frame also has the line frequency for the sawtooth."""
import numpy as np, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'gen'); H = 276; FPS = 50.1245
AGE = [.03, .11, .30, .62, 1.0]; COL = [0, 6, 14, 3, 1, 1]                           # brightness 5, 4, 3, 2, 1, else 0
lev = lambda a: next((5 - i for i, t in enumerate(AGE) if a < t), 0)
HS = [23, 23, 12, 6, 3, 2, 1]                                                       # height of a line, picture after picture
rate = lambda t: 2.4 * 2 ** (t / .8)
END = 8.0
lines = []; t = .5; k = 0; i = 0
while t < END + .1:
    h = HS[min(k, len(HS) - 1)]; lines.append((t, i * h, h)); t += 1 / min(rate(t), H * 50.12); i += 1
    if i == H // h: i = 0; k += 1
def profile(h):                                                                     # brightness lost in each row of a thick line
    if h == 23: return [9, 9, 3, 2, 1, 1] + [0] * 10 + [1, 1, 2, 3, 9, 9, 9]
    if h == 12: return [9, 2, 1, 0, 0, 0, 0, 0, 1, 2, 9, 9]
    return [9, 1, 0, 0, 1, 9]
START = {23: 0, 12: 23, 6: 35}
def frames():
    last = np.full(H, -9.); p = 0; F = []; glow = 0
    for f in range(int(END * FPS)):
        now = f / FPS; ticks = 0
        while lines[p + 1][0] <= now: s, y, h = lines[p]; last[y:y + h] = lines[p + 1][0]; p += 1; ticks += 1
        s, y, h = lines[p]; dur = lines[p + 1][0] - s; on = now >= s; r = 1 / dur if on else 0; L = [lev(now - a) for a in last]
        d = dict(hz=r, tick=int(ticks > 0 and r < 13), h=h)
        if h >= 6:
            b = [L[i * h] for i in range(H // h)]; x = (now - s) / dur * 50 + 4 if on else -1; a = int(x) // 8 if on else -1
            slots = [b[y // h] if q > a else 5 if q == a else lev((a - q - .5) * 8 / 50 * dur) for q in range(7)]
            d.update(bands=b, head=y // h if on else 99, shift=int(x) % 8 if on else 0, slots=slots)
        else:
            runs = []; c = [COL[v] for v in L]; c[y:y + h] = [1] * h; q = 0
            scans = r * h / H                                                       # pictures per second. More than two or three would only flicker: an even glow instead
            if scans > 2.4 or glow: glow = glow or now; c = [14 if now - glow < .5 else 3 if now - glow < 1.0 else 1] * H
            while q < H:
                m = q
                while m < H and c[m] == c[q] and m - q < 250: m += 1
                runs.append((m - q, c[q])); q = m
            d['runs'] = runs
        F.append(d)
    return F
def write():
    F = frames(); b = []; sh = np.zeros((6, 256), int)
    for h, o in START.items():
        for l in range(6): sh[l, o:o + h] = [COL[max(0, l - p)] for p in profile(h)]
    for f in F:
        v = min(65535, round(f['hz'] * 16777216 / 985248)); b += [v & 255, v >> 8, f['tick']]
        if f['h'] >= 6: b += [START[f['h']], START[f['h']] + f['h'], f['shift'], f['head'], *f['slots'], *f['bands'], 0xff]
        else: b += [0xff] + sum(([n, c] for n, c in f['runs']), []) + [0, 0]
    open(os.path.join(OUT, 'beam.bin'), 'wb').write(bytes(b)); open(os.path.join(OUT, 'shade.bin'), 'wb').write(bytes(sh.reshape(-1).tolist()))
    open(os.path.join(OUT, 'beam_n.inc'), 'w').write(f'BEAMFRAMES = {len(F)}\n')
    first = next(i for i, f in enumerate(F) if f['h'] < 6); print(len(F), 'frames', len(b), 'bytes, thin lines from frame', first, 'most runs', max(len(f.get('runs', [])) for f in F))
if __name__ == '__main__': write()
