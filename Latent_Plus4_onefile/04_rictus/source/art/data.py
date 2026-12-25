"""Curves for the rubber and the samples -> gen/data.bin (at DATA), gen/data.inc (addresses for the program), gen/data.json (for the choreography).
A tables, 160 bytes: which line of the picture + 28 a line of the window shows. B tables: page aligned, added to it. X tables: page aligned, for $FF07."""
import os, sys, json
import numpy as np
from math import *
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'gen'); DATA = 0xA200
import voice
N = 160; y = np.arange(N); y4 = np.arange(416); c = 79.5; STEP = .1; NZ = 14
u8 = lambda v: np.clip(np.round(v), 0, 255).astype(np.uint8).tobytes()
place = lambda p: u8(np.clip(np.round(p) + 28, 0, 230))
A, B, X = [], [], []                                                       # (name, bytes, middle)
for l in range(NZ): A.append((f'z{l}', place((y - c) * l * STEP + c)))
for l in (1.55, 1.85, 2.2, 2.6): A.append((f'q{l}', place((y - c) * l + c)))   # for quick moves only
def jaw(s, m=113, w=7):                                                   # the mouth opens by s lines around line m of the picture
    p = np.linspace(-40, 220, 5201); t = np.clip((p - m + w) / (2 * w), 0, 1); return np.interp(y, p + s * (t * t * (3 - 2 * t)) - s * .42, p)
for q, m in (('g', 128), ('w', 111)):                                       # the grin's mouth and the weeping one's
    for k, v in enumerate((6, 13, 21, 30)): A.append((f'{q}{k + 1}', place(jaw(v, m, 4 + v * .1))))
R = 108; A.append(('drum', place(R * np.arcsin(np.clip((y - c) / R, -.9999, .9999)) + c)))
S = lambda per: np.sin(y4 * 2 * pi / per)
for l in range(16): B.append((f'f{l}', u8((y - c) * l / 16 * STEP + 8), 8))  # 16 steps between two sizes
for a in (2, 4, 6, 9, 12): B.append((f'l{a}', u8(a + a * S(256)), a))
for a in (2, 4): B.append((f's{a}', u8(a + a * S(64))[:224], a))
for a, b in ((10, 4),): B.append((f'm{a}', u8(a + b + a * S(256) + b * S(64)), a + b))
X.append(('x0', u8(np.full(160, 3 + 0x18))))
for n, a, per in (('x2', 2.5, 128), ('x3', 3.49, 128), ('xf', 3.49, 64)): X.append((n, u8(0x18 + 3.5 + a * S(per))[:416 if per > 64 else 224]))
mem = bytearray(); where = {}; holes = []
TW = 0xC000 - DATA                                                         # 320 bytes there belong to the twisting column
def skip(n):                                                              # n bytes must fit before it or come after it
    if len(mem) < TW + 320 and len(mem) + n > TW: holes.append((len(mem), 0)); mem.extend(bytes(TW - len(mem))); mem.extend(open(os.path.join(OUT, 'tw.bin'), 'rb').read()[1280:])
def page(b):
    for _ in (0, 1):
        if len(mem) & 255: holes.append((len(mem), 256 - (len(mem) & 255))); mem.extend(bytes(-len(mem) & 255))
        skip(len(b))
    o = len(mem); mem.extend(b); return o
for n, b, *r in B + X: where[n] = page(b)
for n, b in A: where[n] = page(b)                                          # never across a page: a cycle saved per line
# samples: a frame has 156 values. The kernel reads 80 (never across a page), the rest is read by raster line / 2: 90-127, 0-27, then 0-9
smp = voice.make(); frames = np.concatenate([smp[n] for n in voice.ORDER]); nf = len(frames); fk, fr = [], []; first = {}; k = 0
for n in voice.ORDER: first[n] = (k, len(smp[n])); k += len(smp[n])
kfree = [[o, l] for o, l in holes if l >= 81]
def kspot():
    for h in kfree:
        h[0], h[1] = (h[0], h[1])
        if h[1] >= 81: o = h[0]; h[0] += 81; h[1] -= 81; return o
    if (len(mem) & 255) > 175: mem.extend(bytes(-len(mem) & 255))
    o = len(mem); mem.extend(bytes(81)); return o
for f in frames: o = kspot(); mem[o:o + 80] = bytes(f[:80]); mem[o + 80] = f[79]; fk.append(o)
for k in range(0, nf, 2):
    skip(166); b = len(mem); mem.extend(bytes(166))
    for q, f in enumerate(frames[k:k + 2]): e = b + 38 * q; mem[e + 90:e + 128] = bytes(f[80:118]); mem[e:e + 28] = bytes(f[118:146]); mem[e + 28:e + 38] = bytes(f[146:156]); fr.append(e)
open(os.path.join(OUT, 'data.bin'), 'wb').write(mem)
w = lambda n, v: f'{n}: .byte ' + ','.join(str(x) for x in v)
t = [f'DATA = ${DATA:04x}', f'DATALEN = {len(mem)}', w('a_lo', [(DATA + where[a[0]]) & 255 for a in A]), w('a_hi', [(DATA + where[a[0]]) >> 8 for a in A]),
     w('b_hi', [(DATA + where[b[0]]) >> 8 for b in B]), w('b_mid', [b[2] for b in B]), w('b_msk', [max(len(b[1]) - 161, 0) for b in B]), w('x_hi', [(DATA + where[b[0]]) >> 8 for b in X]), w('x_msk', [max(len(b[1]) - 161, 0) for b in X]),
     w('sk_lo', [(DATA + v) & 255 for v in fk]), w('sk_hi', [(DATA + v) >> 8 for v in fk]), w('sr_lo', [(DATA + v) & 255 for v in fr]), w('sr_hi', [(DATA + v) >> 8 for v in fr]),
     w('s_from', [0] + [first[n][0] for n in voice.ORDER]), w('s_end', [0] + [sum(first[n]) for n in voice.ORDER])]
open(os.path.join(OUT, 'data.inc'), 'w').write('\n'.join(t) + '\n')
json.dump({'DATA': DATA, 'where': where, 'A': [a[0] for a in A], 'B': [b[0] for b in B], 'X': [b[0] for b in X], 'mid': {b[0]: b[2] for b in B}, 'per': {b[0]: len(b[1]) - 160 for b in B + X}, 'smp': first}, open(os.path.join(OUT, 'data.json'), 'w'))
print(f'data: {len(mem)} bytes, ${DATA:04x}-${DATA + len(mem) - 1:04x}, {len(A)} + {len(B)} + {len(X)} curves, {nf} frames of samples')
