"""Runs the disk and compares every frame with the model of its world. check.py FRAMES [--keep]"""
import csv, glob, os, pickle, subprocess, sys, numpy as np
from collections import Counter
from multiprocessing import Pool
from PIL import Image
import lights
os.chdir(os.path.dirname(os.path.abspath(__file__))); CAP = os.path.abspath(os.environ.get('P4TOOLS', '../../../plus4_work/tools')) + '/capbuild/LatentCapP4'; D = 'build/run/'; os.makedirs(D, exist_ok=True); N = int(sys.argv[1])
if '--keep' not in sys.argv:
    for f in glob.glob(D + '*'): os.remove(f)
    subprocess.run([CAP, '--d64', 'build/carousel.d64', '--out', D + 'd', '--frames', str(N), '--every', '1', '--watch', '0120:16'], stdout=subprocess.DEVNULL, check=True)
W = {}
for r in csv.reader(open(D + 'd_watch.csv')):
    try: v = [int(x) for x in r]
    except ValueError: continue
    W[v[0]] = v[1:]
z = max(k for k, w in W.items() if k < 200 and w[0] < 3 and w[1] == 0 and w[2] == 0 and w[11] == 0); Mo = [pickle.load(open(f'build/model{w}.pkl', 'rb')) for w in range(8)]
class S: pass
def model(w, view, step, orbit):
    m = Mo[w]; s = S(); s.NOR, s.NC = m['NOR'], m['NC']; T = lights.classcols(s, m['TK'], view, step, orbit, m['rot']); f = view > 24; j = 48 - view if f else view; co = m['code'][j]; P = m['P'][j]; L = np.where(co[:, None] < 0, 0, m['LIB'][np.maximum(co, 0)]); p = np.where(L > 0, T[P[:, 1:]], T[P[:, :1]]).reshape(25, 40, 8, 8).swapaxes(1, 2).reshape(200, 320); return p[:, ::-1] if f else p
IN = []
for m in Mo: a = np.zeros((200, 320), bool); [a.__setitem__((slice(y * 8, y * 8 + 8), slice(r * 8, 320 - r * 8)), True) for y, r in enumerate(m['rowa'])]; IN.append(a)
def one(k):
    w = W.get(k - 1); 
    if not w or k <= z + 1 or not 1 <= w[11] <= 8 or w[2] + 256 * w[3] == 0: return None
    a = np.array(Image.open(D + f'd_f{k:05d}.png')); c = a[44:244, 32:352]; c = np.where(c & 15, c, 0); i = w[11] - 1; frame = a.copy(); frame[44:244, 32:352] = 0
    if W[k][11] != w[11] : return None
    b = model(i, w[8], w[9], w[10]); o = c[~IN[i]]; return k, i, w[8], w[9], w[10], w[13], int(((c != b) & IN[i]).sum()), int((o > 0).sum()), tuple(np.unique(o[o > 0]).tolist()), bool((c > 0).any()), int(((frame & 15) > 0).sum())
if __name__ == '__main__':
    with Pool(2) as p: R = [r for r in p.imap(one, range(z, N), 64) if r]
    pickle.dump(R, open('build/check.pkl', 'wb'))
    for i in range(8):
        q = [r for r in R if r[1] == i]
        if q: bad = [r for r in q if r[6]]; print(f'world {i}: frames {q[0][0]}-{q[-1][0]} ({(q[-1][0] - q[0][0]) / 50:.1f} s), standing from {next((r[0] for r in q if r[5]), None)}, wrong {len(bad)} of {len(q)}, weather dots max {max(r[7] for r in q)}, colours {sorted({c for r in q for c in r[8]})}'); [print('    ', r[:7]) for r in bad[::max(1, len(bad) // 5)]]
    v = {}; last = None; ps = []
    for k in sorted(W):
        if k <= z: continue
        w = W[k]; p = w[2] + 256 * w[3]
        if last and p != last[0] and w[11]: ps.append((k - last[1], k, w[11] - 1)); last = (p, k)
        elif not last: last = (p, k)
    print('frames per picture', Counter(a for a, _, _ in ps), 'long ones', [x for x in ps if x[0] > 4][:40], 'late', W[N - 1][7]); dark = [r[0] for r in R if not r[9]]; runs = []
    for k in dark:
        if runs and k == runs[-1][1] + 1: runs[-1][1] = k
        else: runs.append([k, k])
    print('dark', [(a, b - a + 1) for a, b in runs]); ld = [(k, W[k][11] - 1, W[k][12]) for k in sorted(W) if k > z and W[k][12] != W.get(k - 1, W[k])[12]]; print('loaded', ld)
