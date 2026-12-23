"""notes.py sound.wav: plays the score by itself (four Paula channels, no Amiga) and compares every note with the recording. Lists the notes that do not match."""
import re, sys, wave, numpy as np
from pathlib import Path
from scipy.signal import butter, sosfiltfilt, fftconvolve
WAV = Path(sys.argv[1]).resolve()
H = Path(__file__).resolve().parents[1] / 'source'; sys.path.insert(0, str(H)); import times
T = times.T; s = (H / 'src/song.h').read_text(); arr = lambda n: [int(x) for x in re.search(n + r'\[\]=\{([\d,]*)\}', s)[1].split(',')]
sink, pers, song = arr('sink'), arr('pers'), arr('song'); ins = [tuple(map(int, x.split(','))) for x in re.findall(r'\{(\d+(?:,\d+){5})\}', s)]
pcm = np.frombuffer((H / 'data/snd.bin').read_bytes(), np.int8).astype(float); R = 24000; F = 313 * 227; CLK = 3546895; FS = F / CLK * R    # samples in a field
N = int(T['END'] * FS) + R; out = np.zeros((4, N)); vol = [0] * 4; per = [0] * 4; cur = [None] * 4; pos = [0.] * 4; kick = 200; p = 0; notes = []
for t in range(T['END']):
    deep = sink[(t - T['FLASH']) >> 2] if T['FLASH'] <= t < T['GLASSEND'] else 256; kick = min(kick + 1, 200)
    if t % 6 == 0:
        k = song[p]; p += 1
        for c in range(4):
            if k >> 2 * c & 1: vol[c] = song[p]; p += 1
            if k >> 2 * c & 2:
                old = per[c]; cur[c] = ins[song[p] - 1]; vol[c] = song[p + 1]; per[c] = pers[song[p + 2]]; p += 3; pos[c] = 0.; notes.append((t, c, old, per[c], vol[c], cur[c][0]))
                if cur[c][4]: kick = 0
    a, b = int(round(t * FS)), int(round((t + 1) * FS)); i = np.arange(b - a)
    for c in range(4):
        if not cur[c] or not per[c]: continue
        off, loop, ln, ll, *_ = cur[c]; step = CLK / (per[c] * deep >> 8) / R; q = (pos[c] + i * step).astype(int); L = ln * 2; w = ll * 2
        v = vol[c] * (5 + kick) >> 4 if c == 2 and kick < 12 else vol[c]
        out[c, a:b] = pcm[np.where(q < L, off + q, loop + (q - L) % w).clip(0, len(pcm) - 1)] * v; pos[c] += (b - a) * step
w = wave.open(str(WAV)); X = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels()).astype(float); assert w.getframerate() == 48000
lp = butter(4, 1500, 'low', fs=48000, output='sos'); X = sosfiltfilt(lp, X, axis=0)[::2]; lp = butter(4, 1500, 'low', fs=R, output='sos')
# sides: 0 and 3 left, 1 and 2 right; the start by the whole sound
M = np.stack([sosfiltfilt(lp, out[0] + out[3]), sosfiltfilt(lp, out[1] + out[2])], 1); solo = sosfiltfilt(lp, out, axis=1)
Lo = fftconvolve(X.sum(1), M.sum(1)[::-1]); d = int(Lo.argmax()) - len(M) + 1; print('recording starts', -d / FS, 'fields into the show;', len(notes), 'notes')
bad = []; rs = []
for t, c, old, new, v, o in notes:
    if v < 8: continue
    a = int(round(t * FS)); n = int(3 * FS); side = 0 if c in (0, 3) else 1
    if a + d < 90: continue
    Q, _ = np.linalg.qr(M[a:a + n] + 1e-9); r = 0       # the recorder mixes the sides a little: both may take part
    for z in range(a + d - 80, a + d + 80, 4):
        x = X[z:z + n, side]
        if len(x) == n: r = max(r, ((Q.T @ x) ** 2).sum() / ((x ** 2).sum() + 1))
    share = (solo[c, a:a + n] ** 2).sum() / ((M[a:a + n, side] ** 2).sum() + 1); rs.append(r)
    if r < .85 and share > .15: bad.append((round(t / 50, 2), t, 'channel', c, 'period', old, '->', new, 'volume', v, 'match', round(r, 2), 'share', round(share, 2)))
print('compared', len(rs), 'median match', round(float(np.median(rs)), 3), 'suspicious', len(bad)); [print(*b) for b in bad]
