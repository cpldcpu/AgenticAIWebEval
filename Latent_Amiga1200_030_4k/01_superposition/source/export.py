"""The trained numbers -> src/net.i and src/data.i. export.py folder picture:seed ...   Everything is stored as steps, 8 bits each"""
import pickle, sys, os, numpy as np
D = sys.argv[1]; L = [a.split(':') for a in sys.argv[2:]]; out = []
def runs(a): a = np.asarray(a).reshape(-1, a.shape[-1]); return np.diff(np.concatenate([np.zeros((len(a), 1), int), a], 1), axis=1)
for n, sd in L:
    db, p = pickle.load(open(f'{D}/w_{n}_{sd}.pkl', 'rb')); fx, fy, o, pal = (p[k][0].astype(int) for k in ('fx', 'fy', 'o', 'pal'))
    fx = fx - 256 * np.round(fx[:, :1] / 256).astype(int); fy = fy - 256 * np.round(fy[:, :1] / 256).astype(int)
    j = np.argsort(np.abs(np.diff(fx)).sum(1)); fx, fy, o = fx[j], fy[j], o[:, j]          # the order of the five is free
    o = np.concatenate([o, o[..., :1]], 2); pal = pal.clip(0, 255) // 2                     # chroma row, 4 steps, rgb
    fy = fy[:, :25]                                                                         # 96 lines
    s = [runs(fx), runs(fy), runs(o), runs(pal.transpose(1, 2, 0) if pal.shape[0] == 4 else pal)]; v = np.concatenate([x.ravel() for x in s])
    v[np.concatenate([(np.arange(x.size) % x.shape[1] == 0) for x in s[:2]] + [np.zeros(s[2].size + s[3].size, bool)])] = [((int(q) + 128) & 255) - 128 for q in np.concatenate([s[0][:, 0], s[1][:, 0]])]
    print(n, round(db, 1), 'dB', len(v), 'numbers, largest step', abs(v).max()); assert v.min() >= -128 and v.max() < 128; out.append(v)
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src/')
open(W + 'net.i', 'w', newline='\n').write(f'PICS	= {len(out)}\n')   # NOISE is added below
f = open(W + 'data.i', 'w', newline='\n'); f.write('; by export.py: %s\nweights:\n' % ', '.join(n for n, _ in L))
for v in out:
    for i in range(0, len(v), 24): f.write('	dc.b	' + ','.join(map(str, v[i:i + 24])) + '\n')
D16 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]); f.write('runs:	dc.b	5,NX,5,NY,10,KO+1,6,4,0\n	even\ndither:	dc.w	' + ','.join(str(int(a) * 6 // 16 * 256 + 15 - int(a)) for a in D16.ravel()) + '\n')
chords = [(38, 50, 57, 62, 65, 69), (34, 53, 58, 62, 65, 69), (43, 55, 58, 62, 67, 70), (33, 52, 57, 61, 64, 67), (41, 53, 57, 62, 65, 69), (36, 52, 55, 60, 64, 67), (34, 55, 58, 62, 65, 70), (33, 57, 61, 64, 67, 69)]
f.write('chords:	dc.b	' + ','.join(str(n - 28) for c in chords for n in c) + '	; bass and five notes of the harp\npattern: dc.b	1,3,2,4,3,5,4,2,3,2\n')
mel = [69, 0, 0, 67, 65, 74, 0, 0, 72, 70, 70, 0, 69, 67, 0, 69, 0, 0, 64, 0, 65, 69, 74, 0, 0, 76, 0, 0, 74, 72, 74, 0, 70, 67, 0, 69, 0, 0, 73, 0]
f.write('melody:	dc.b	' + ','.join(str(n - 40 if n else 0) for n in mel) + '\n'); f.close()

# the noise is the stream read from the wrong place: the place whose picture is lively, not too dark, and has a dark frame
import check
w = np.concatenate(out); n = len(out[0]); best = []
for k in range(1, len(w) - n):
    v = w[k:k + n]; a = check.picture(v).astype(float); y = a.mean(2); c = check.colour0(v)
    if 70 < y.mean() < 130 and max(c) < 60: best.append((y.std() + np.abs(a.max(2) - a.min(2)).mean() * .7, k))
s, k = max(best); print('noise at', k, round(s, 1), 'of', len(best)); open(W + 'net.i', 'a', newline='\n').write(f'NOISE	= {k}\n')
from PIL import Image; os.makedirs(W + '../../check', exist_ok=True)
Image.fromarray(np.concatenate([check.picture(w[k:k + n])] + [check.picture(w[i:i + n]) for i in range(0, len(w), n)], 0).repeat(2, 0)).save(W + '../../check/python.png')
