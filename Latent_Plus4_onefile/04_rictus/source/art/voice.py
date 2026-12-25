"""The samples: drums and a laugh, all computed here, 7.8 kHz, for the TED's volume register (9 levels, not evenly spaced). Each frame of the picture holds 156 values."""
import os
import numpy as np
from math import pi
from scipy.signal import lfilter
SR = 156 * 17734475 / 355680; ORDER = ['kick', 'snare', 'ha', 'ho']
LEV = np.array([0, 6, 16, 26, 36, 46, 56, 66, 75]) / 75
rng = np.random.default_rng(4)
def reson(x, f, bw): r = np.exp(-pi * bw / SR); return lfilter([1 - 2 * r * np.cos(2 * pi * f / SR) + r * r], [1, -2 * r * np.cos(2 * pi * f / SR), r * r], x)
def kick(n): t = np.arange(n) / SR; f = 48 + 190 * np.exp(-t * 34); return np.sin(2 * pi * np.cumsum(f) / SR) * np.exp(-t * 13) * 1.25 + rng.normal(size=n) * np.exp(-t * 500) * .5
def snare(n): t = np.arange(n) / SR; e = rng.normal(size=n); e = np.diff(e, prepend=0); return .5 * e * np.exp(-t * 26) + .75 * np.sin(2 * pi * (185 * t + 9 * (1 - np.exp(-t * 60)) / 6)) * np.exp(-t * 32)
def clap(n): t = np.arange(n) / SR; e = reson(rng.normal(size=n), 1400, 900); g = sum(np.exp(-np.maximum(t - d, 0) * k) * (t >= d) for d, k in ((0, 220), (.011, 220), (.023, 220), (.034, 32))); return e * g * 1.6
def laugh(n, f0, f1, fm):                                                 # a breath, then a hard vowel that falls
    t = np.arange(n) / SR; L = n / SR; f = f0 + (f1 - f0) * (t / L) ** .8 + 5 * np.sin(2 * pi * 27 * t); ph = np.cumsum(f) / SR % 1
    g = np.where(ph < .55, np.sin(pi * ph / .55) ** 2, 0); g = np.diff(g, prepend=0) * 3.2 + (ph < .1) * .25
    v = np.interp(t, [0, .030, .050, L * .62, L * .97], [0, .1, 1, .8, 0]); h = np.interp(t, [0, .008, .035, .06, L], [0, 1, .8, .1, .12])
    x = g * v + rng.normal(size=n) * .16 * h; o = sum(a * reson(x, fq, bw) for fq, bw, a in fm)
    return o
def fit(x, peak=1.0): return x / np.abs(x).max() * peak
def quant(x):                                                             # to the nine levels; the error goes into the next value
    n = len(x); fade = np.minimum(1, np.minimum(np.arange(n) / 40, np.arange(n)[::-1] / 60)); x = .5 * fade + .5 * x; o = np.zeros(n, np.uint8); e = 0
    for i, v in enumerate(x): w = v - .75 * e; k = np.abs(LEV - w).argmin(); e = np.clip(LEV[k] - w, -.12, .12); o[i] = k
    return o
def make(raw=False):
    H = ((760, 90, 1.0), (1180, 110, .75), (2550, 180, .55)); O = ((480, 80, 1.1), (860, 100, .7), (2400, 200, .3))
    s = {'kick': fit(kick(156 * 5)), 'snare': fit(snare(156 * 6)), 'ha': fit(laugh(156 * 9, 178, 118, H)), 'ho': fit(laugh(156 * 9, 128, 84, O))}
    s = {k: np.tanh(v * 1.6) / np.tanh(1.6) for k, v in s.items()}
    if raw: return s
    return {k: (quant(v) | 0xB0).reshape(-1, 156) for k, v in s.items()}
