# The smoke as 8 x 8 tiles in 16 greys, trained on the simulation. A picture stores only the tiles that differ from
# the picture two before it (the one that is still in the back buffer).
import torch, numpy as np, lzma, sys, numba as nb
from PIL import Image
dev = 'cuda'; torch.manual_seed(2); N, CAP = 2048, 300
a = torch.tensor(np.load('data/lum.npy'), device=dev).clamp(0, 1)**.75
FR = a.shape[0]; f = a.reshape(FR, 32, 8, 28, 8).permute(0, 1, 3, 2, 4).reshape(FR, 896, 64)
W = torch.ones(64, device=dev)
Q = torch.linalg.svd(f.reshape(-1, 64)[torch.randperm(FR * 896, device=dev)[:30000]], full_matrices=False)[2][:24]   # work in 24 numbers
fq = f @ Q.T; x = fq.reshape(-1, 24); live = x[f.reshape(-1, 64).max(1).values > .03]
C = live[torch.randperm(len(live), device=dev)[:N - 1]].clone()
def near(p, C): return torch.cat([torch.cdist(c, C).argmin(1) for c in p.split(20000)])
for it in range(40):
    k = near(live, C); n = torch.bincount(k, minlength=N - 1).float()
    s = torch.zeros_like(C).index_add_(0, k, live); C = torch.where(n[:, None] > 0, s / n.clamp(min=1)[:, None], C)
    dead = torch.nonzero(n < 3)[:, 0]
    if len(dead) and it < 32: e = ((live - C[k])**2).sum(1); C[dead] = live[torch.multinomial(e, len(dead))]
C = torch.cat([torch.zeros(1, 24, device=dev), C]); full = (C @ Q).clamp(0, 1); full[0] = 0
K = np.zeros((FR + 2, 896), np.int64)                     # two empty pictures first
@nb.njit(cache=True)
def choose(f, kd, kb, old, oldd, full, out, thr, seam, cap):
    # row by row: the tile that fits the picture and whose left and top edges go on where the neighbours end
    gain = np.zeros(896, np.float32)
    for y in range(32):
        for x in range(28):
            i = y * 28 + x; best = 1e9; keep = 1e9; bk = 0
            for j in range(-1, kd.shape[1]):
                k = old[i] if j < 0 else kd[i, j]; c = oldd[i] if j < 0 else kb[i, j]; t = full[k]
                if x:
                    l = full[out[i - 1]]; fl = f[i - 1]; m = 0.
                    for r in range(8): m += ((t[r * 8] - l[r * 8 + 7]) - (f[i, r * 8] - fl[r * 8 + 7]))
                    c += seam * m * m / 8
                    for r in range(8): c += seam * .5 * ((t[r * 8] - l[r * 8 + 7]) - (f[i, r * 8] - fl[r * 8 + 7]))**2
                if y:
                    l = full[out[i - 28]]; fl = f[i - 28]; m = 0.
                    for r in range(8): m += ((t[r] - l[56 + r]) - (f[i, r] - fl[56 + r]))
                    c += seam * m * m / 8
                    for r in range(8): c += seam * .5 * ((t[r] - l[56 + r]) - (f[i, r] - fl[56 + r]))**2
                if j < 0: keep = c
                elif c < best: best = c; bk = k
            g = keep - best
            if bk != old[i] and g > thr + best * .3: out[i] = bk; gain[i] = g
            else: out[i] = old[i]
    if (gain > 0).sum() > cap:
        for i in np.argsort(-gain)[cap:]: out[i] = old[i]
F_, full_ = f.cpu().numpy(), full.cpu().numpy()
for t in range(FR):
    d = torch.cdist(fq[t], C)**2; kb, kd = d.topk(48, largest=False); o = d.gather(1, torch.tensor(K[t], device=dev)[:, None])[:, 0]
    choose(F_[t], kd.cpu().numpy(), kb.cpu().numpy(), K[t], o.cpu().numpy(), full_, K[t + 2], .006, 1.0, CAP)
K = torch.tensor(K, device=dev)
def steps(k):                                             # how much the tile borders jump more than the picture does
    p = full[k].reshape(-1, 32, 28, 8, 8).permute(0, 1, 3, 2, 4).reshape(-1, 256, 224); q_ = f.reshape(-1, 32, 28, 8, 8).permute(0, 1, 3, 2, 4).reshape(-1, 256, 224); e = p - q_
    return float(((e[:, :, 8::8] - e[:, :, 7:-1:8])**2).mean()**.5), float(((e[:, 8::8] - e[:, 7:-1:8])**2).mean()**.5)
print('border steps', steps(K[2:]), 'without the edge rule', steps(torch.stack([torch.cdist(fq[t], C).argmin(1) for t in range(FR)])))
r = full[K[2:]]; print('rms', float(((r - f)**2).mean()**.5))
bay = np.array([[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38], [60, 28, 52, 20, 62, 30, 54, 22],
                [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25], [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]]) / 64 + 1 / 128
v = np.clip(np.floor(full.cpu().numpy().reshape(N, 8, 8) * 15 + bay), 0, 15).astype(np.uint8)
tile = np.zeros((N, 8, 4), np.uint8)              # tile, row, plane
for p in range(4): tile[:, :, p] = np.packbits((v >> p) & 1, axis=2)[:, :, 0]
tile.tofile('data/tiles.bin.raw')
K = K.cpu().numpy(); out = bytearray(); size = []; cnt = []
for t in range(FR):                               # u16 rows drawn in the first field, then bits, filled up to a word at the half and at the end. A row:
    ch = (K[t + 2] != K[t]).reshape(32, 28); k = K[t + 2].reshape(32, 28); c = np.cumsum(ch.sum(1)); sp = int(np.argmin(np.abs(c - c[-1] / 2)) + 1)   # 7 flags for the
    n0 = len(out); out += sp.to_bytes(2, 'big')                                 # groups of four, the groups' masks, 11 bits for each new tile
    for r in (range(sp), range(sp, 32)):
        s = ''
        for y in r:
            g = ch[y].reshape(7, 4); s += ''.join('01'[int(v.any())] for v in g) + ''.join(''.join('01'[int(u)] for u in v) for v in g if v.any()) + ''.join(format(int(q_), '011b') for q_ in k[y][ch[y]])
        s += '0' * (-len(s) % 16); out += int('1' + s, 2).to_bytes(len(s) // 8 + 1, 'big')[1:]
    size.append(len(out) - n0); cnt.append(ch.sum())
open('data/stream.raw', 'wb').write(out)
print('changed mean/max', np.mean(cnt), max(cnt), 'bytes a picture', np.mean(size), max(size), 'total', len(out), 'KB/s at 25', np.mean(size) * 25 / 1024, 'xz', len(lzma.compress(out)))
np.savez_compressed('data/shown.npz', v=v, K=K[2:].astype(np.uint16))
P = v[K[2:]].reshape(FR, 32, 28, 8, 8).transpose(0, 1, 3, 2, 4).reshape(FR, 256, 224)
n = [40, 160, 370, 410, 470]
s_ = np.concatenate([np.concatenate([P[i] / 15 for i in n], 1), np.concatenate([a[i].cpu().numpy() for i in n], 1)], 0)
Image.fromarray((s_ * 255).astype(np.uint8)).save('data/tiles.png')
# the light: amber below, blue above
T = [(0, (6.0, 8.0, 13.5)), (.45, (9.5, 9.5, 13)), (.75, (15.5, 11.5, 9)), (1, (16.5, 11, 4.5))]; col = []
for y in range(256):                                      # every line has its own 16 colours: half steps by rounding up on every other
    c = np.array([np.interp(y / 255, [a for a, _ in T], [c[j] for _, c in T]) for j in range(3)])
    for i in range(16):                                   # line, in turn for neighbouring greys, and green against red and blue
        w = np.clip(c * (i / 15)**.85 + (0, 0, 1), 0, 15) if i else np.array([0, 0, 1.])
        s = .25 if (y + i) & 1 else -.25
        g = np.clip(np.rint(w + (np.array([s, -s, s]) if i > 3 else 0)), 0, 15); col.append(int(g[0]) << 8 | int(g[1]) << 4 | int(g[2]))
open('src/light.h', 'w').write('// made by source/smoke_tiles.py\n#define PICTURES %d\nstatic const u16 light[] = {' % FR + ','.join(map(str, col)) + '};\n')
