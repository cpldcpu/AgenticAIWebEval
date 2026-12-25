"""Are the notes of each world's tune in the sound? After check.py"""
import csv, wave, numpy as np, show
w = wave.open('build/run/d.wav'); r = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float).reshape(-1, w.getnchannels()).mean(1); W = [[int(x) for x in q] for q in csv.reader(open('build/run/d_watch.csv'))]; F = len(W) / (len(a) / r); print('frames per second', round(F, 2), 'peak', abs(a).max())
st = {}
for v in W[60:]: st.setdefault(v[12] - 1, v[0])
for i in range(8):
    if i not in st: continue
    tempo, arp, t, c = show.SONG[i]; t = t.replace('|', ' ').split(); n = ok = 0; end = st.get(i + 1, len(W)) - 90
    for s in range(400):
        f = st[i] + s * tempo; q = t[s % 96]
        if f + 12 > end: break
        if q == '.': continue
        best = 0
        for off in (0, 1, 2, 3):
            x = a[int((f + off) / F * r):int((f + off) / F * r) + int(min(tempo, 9) / F * r)]; X = abs(np.fft.rfft(x * np.hanning(len(x)), 32768)); b = lambda m: X[int(440 * 2 ** ((m - 69) / 12) * 32768 / r) - 5:][:11].max(); m = show.mid(q); best = max(best, b(m) / X.max())
        n += 1; ok += best > .2
    print('world', i, 'starts at', st[i], 'tune notes heard', ok, 'of', n)
