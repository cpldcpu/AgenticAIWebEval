"""order.py [seconds]: numbers the 32 colours so that the bitplanes repeat more often from line to line; nothing on the screen changes.
Kept: 0 and 29 (black), 17 (hides the slit of the closed eye), and the title's three shades, which may only trade places among the sprites"""
import sys, os, time, zlib, lzma, numpy as np; from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../source'); import zoom, wpack
SETS = [[21, 25], [19, 23, 27], [18, 22, 26], [i for i in range(1, 32) if i not in (17, 21, 25, 19, 23, 27, 18, 22, 26, 29)]]
O = np.load(H + '/../source/data/zoom.npz')['o']; w = np.array([0, 1, 2, 3])
def score(c, S):                                           # words like the one above, or two above
    p = c[S]; n = 0
    for b in range(5): q = np.packbits((p >> b & 1).astype(np.uint8), axis=2).view('>u2'); n += (q[:, 1:] == q[:, :-1]).sum() + .5 * ((q[:, 2:] == q[:, :-2]) & (q[:, 2:] != q[:, 1:-1])).sum()
    return float(n)
def run(a):
    seed, sec = a; r = np.random.default_rng(seed); S = O[::2].copy(); c = np.arange(32, dtype=np.uint8); s = score(c, S); best = (s, c.copy()); t0 = time.time()
    while (u := (time.time() - t0) / sec) < 1:
        g = SETS[r.choice(4, p=[.05, .05, .05, .85])]; i, j = r.choice(g, 2, False); d = c.copy(); d[[i, j]] = d[[j, i]]; k = score(d, S)
        if k >= s or r.random() < np.exp((k - s) / (900 * (1 - u) ** 2 + 1e-3)): s, c = k, d
        if s > best[0]: best = (s, c.copy())
    return best
def size(o): return len(wpack.encode(zoom.planar(o)))
if __name__ == '__main__':
    with Pool(8) as p:
        a = p.map(size, O); s, c = max(p.map(run, [(i, float(sys.argv[1]) if len(sys.argv) > 1 else 40) for i in range(8)]), key=lambda x: x[0]); b = p.map(size, c[O])
    print('old', a, sum(a)); print('new', b, sum(b)); print('order', c.tolist()); np.save(H + '/../check/m/order.npy', c)
    for n, o in (('old', O), ('new', c[O])): x = [np.frombuffer(zoom.planar(k), np.uint8).reshape(256, 5, 27, 2).transpose(1, 2, 0, 3).tobytes() for k in o]; print(n, 'zlib', sum(len(zlib.compress(k, 9)) for k in x), 'lzma', sum(len(lzma.compress(k)) for k in x))
    d = open(H + '/../source/data/show.bin', 'rb').read(); print('show', len(d), 'zlib', len(zlib.compress(d, 9)), 'lzma', len(lzma.compress(d)))
