"""A lit scene: python lit.py wall|cred|desk. Renders the light on a carved height field for every 8th field, cuts every band of 8 lines
into 28 patches with a common reaction, dithers, and writes data/<name>.pic (six planes) and data/<name>.npz (reactions)."""
import torch, numpy as np, math, sys, time, torch.nn.functional as F
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import show
from show import *
name = sys.argv[1]; dev = 'cuda'; S = 2; W = 320; D = 28; t00 = time.time()
A = 'art/codex/'
def load(f, w, h): return torch.tensor(np.array(Image.open(A + f).convert('L').resize((w * S, h * S), Image.LANCZOS)), device=dev, dtype=torch.float32) / 255
def blur(x, s):
    r = max(1, int(s * 3)); k = torch.exp(-torch.arange(-r, r + 1, device=dev)**2 / (2 * s * s)); k = k / k.sum(); x = x[None, None]
    x = F.conv2d(F.pad(x, (r, r, 0, 0), 'replicate'), k.view(1, 1, 1, -1)); return F.conv2d(F.pad(x, (0, 0, r, r), 'replicate'), k.view(1, 1, -1, 1))[0, 0]
def letters(lines, w, h, r):
    """carved text: rounded letters. lines: (text, centre y, size)"""
    im = Image.new('L', (w * 4, h * 4)); d = ImageDraw.Draw(im)
    for s, y, z in lines: d.text((w * 2, y * 4), s, 255, font=ImageFont.truetype('georgiab.ttf', z * 4), anchor='mm')
    m = torch.tensor(np.array(im.resize((w * S, h * S), Image.LANCZOS)), device=dev, dtype=torch.float32) / 255
    return m, blur(m, r * S)
Y0, X0 = torch.meshgrid((torch.arange(256 * S, device=dev) + .5) / S, (torch.arange(W * S, device=dev) + .5) / S, indexing='ij')
gen = torch.Generator(device=dev); gen.manual_seed(3)
def stone(H, a=.28): n = torch.randn((H * S, W * S), generator=gen, device=dev); return (blur(n, 2) + blur(n, 6) * 6) * a
if name == 'wall':
    H, T0, LEN = WALLH, T_WALL, T_SMOKE - T_WALL; cam = cam_wall
    lo, f0, f1 = load('logo.png', W, 256), load('face.png', W, 256), load('blow.png', W, 256)
    m, b = letters([('ONE TAKE', 40, 46)], W, 80, 1.6); rough = stone(H)
    fade = torch.linspace(0, 1, 24 * S, device=dev)[:, None]
    def heights(t):
        u = float(E(1440, 1545, t)) * (1 - .8 * float(E(BLOW, BLOW + 14, t)))
        f = f0 + (f1 - f0) * u; f = torch.cat([f[:24 * S] * fade.sqrt(), f[24 * S:]])
        return torch.cat([blur(lo, 1.6) * 44, b * 26, blur(f, 1.5) * 62]) + rough
    def gain(t):
        g = .05 + .95 * float(E(96, 126, t)) if t > 20 else .05 * max(0, t) / 20
        if t >= BLOW - 24: g *= .75 + .25 * math.cos((t - BLOW) * .9)
        return g * (1 - float(E(BLOW, BLOW + 12, t)))
    def amb(t): return .035 * float(E(100, 140, t)) * (1 - float(E(BLOW + 10, BLOW + 90, t)))
elif name == 'cred':
    H, T0, LEN = CREDH, T_CRED, T_DESK - T_CRED; cam = cam_cred
    bo = load('border.png', W, H); inner = torch.zeros_like(bo); inner[58 * S:454 * S, 44 * S:276 * S] = 1; inner = blur(inner, 4 * S); bo = bo * (1 - inner) + float(bo[256 * S, 160 * S]) * inner
    L = [('ONE TAKE', 84, 38), ('code and music', 124, 20), ('CLAUDE OPUS 5.6', 147, 24), ('pictures', 184, 20), ('GPT IMAGE', 207, 25), ('made in', 244, 20), ('CLAUDE CODE', 267, 25),
         ('thanks to', 306, 20), ('BARTMAN / ABYSS', 329, 22), ('DIRK W. HOFFMANN', 353, 21), ('YANN COLLET', 377, 22), ('greetings to all who', 414, 20), ('leave a light on', 436, 20)]
    m, b = letters(L, W, H, 1.0); rough = stone(H, .16); base = blur(bo, 1.4) * 40 + b * 6.5 + rough
    def heights(t): return base
    def gain(t): return (.05 + .95 * float(E(40, 84, t))) * (1 - float(E(LEN - 60, LEN - 16, t)))
    def amb(t): return .035 * float(E(40, 90, t)) * (1 - float(E(LEN - 60, LEN - 10, t)))
else:
    H, T0, LEN = 256, T_DESK, T_END - T_DESK; cam = lambda t: 0 * t
    d = load('desk.png', W, H); GL = torch.sigmoid((47 - (X0 - 160).abs()) * 2) * torch.sigmoid((33 - (Y0 - 125).abs()) * 2); base = blur(d, 1.0) * 70 + stone(H, .05) * (1 - GL); alb = (.62 + .55 * (d > .02).float().clamp(max=1)) * (1 - .72 * GL)
    def heights(t): return base
NS = LEN // 8 + 1; Y, X = torch.meshgrid((torch.arange(H * S, device=dev) + .5) / S, (torch.arange(W * S, device=dev) + .5) / S, indexing='ij')
def surface(z):
    gx, gy = torch.zeros_like(z), torch.zeros_like(z); gx[:, 1:-1] = (z[:, 2:] - z[:, :-2]) * S / 2; gy[1:-1] = (z[2:] - z[:-2]) * S / 2
    n = torch.stack([-gx, -gy, torch.ones_like(z)]); return n / n.norm(dim=0), torch.exp(-(blur(z, 12 * S) - z).clamp(min=0) / 9)
def march(z, x, y, zz, dx, dy, dz, M, reach=1., soft=5.):
    occ = torch.full_like(x, 9.)
    for j in range(1, M):
        u = (j / M)**1.5 * reach
        g = torch.stack([(x + dx * u) / W * 2 - 1, (y + dy * u) / H * 2 - 1], -1)[None]
        occ = torch.minimum(occ, (zz + dz * u - F.grid_sample(z[None, None], g, align_corners=False, padding_mode='border')[0, 0] + .9) / (.5 + u * soft))
    return occ.clamp(0, 1)
def lamplight(z, n, ao, r0, r1, lx, ly, lz):
    x, y, zz, nn, a = X[r0:r1], Y[r0:r1], z[r0:r1], n[:, r0:r1], ao[r0:r1]; acc = 0
    for ox, oy in ((-6, -3), (5, -6), (6, 4), (-4, 6)):
        dx, dy, dz = lx + ox - x, ly + oy - y, lz - zz; r = torch.sqrt(dx**2 + dy**2 + dz**2)
        l = torch.stack([dx, dy, dz]) / r; d = (nn * l).sum(0).clamp(min=0); h = l + torch.tensor([0, 0, 1.], device=dev)[:, None, None]; h = h / h.norm(dim=0)
        acc = acc + march(z, x, y, zz, dx, dy, dz, 40) * (d + .4 * (nn * h).sum(0).clamp(min=0)**26) * (108. / r)**2 / 4
    return acc * (.35 + .65 * a)
if name == 'desk':
    N_, AO = surface(base); SUN = [0, 0]
    mini = np.load('data/wallmini.npy'); SX, SY, SW, SH = 113, 92, 94, 66           # the monitor's picture: the first room
    ON, OFF = 940, LEN - 118
    yy, xx = Y / 1, X / 1; scr = torch.sigmoid((SW / 2 - (X - SX - SW / 2).abs()) * 2) * torch.sigmoid((SH / 2 - (Y - SY - SH / 2).abs()) * 2)
    def frame(t):
        u = np.clip(t / 900, 0, 1); a = -1.05 + 2.0 * u; el = .55 + .75 * math.sin(math.pi * min(1, u * .9 + .08))
        dx, dy, dz = 1.25 * math.sin(a) * -1, -el, 1.0                                 # to the sun, which crosses the window
        k = (150 - base); px, py = X + dx * k, Y + dy * k
        cx = 160 + dx * 150 - 175 + 350 * u; cy = 128 + dy * 150 + 34 - 60 * math.sin(math.pi * u)                              # the window stands where the light can enter
        wx, wy = (px - cx) / 118, (py - cy) / 104; sm = lambda v, w: torch.sigmoid(v * w)
        go = sm(1 - wx.abs(), 22) * sm(1 - wy.abs(), 22) * sm(wx.abs() - .045, 60) * sm((wy + .3).abs() - .05, 60)
        l = torch.tensor([dx, dy, dz], device=dev); l = l / l.norm(); df = (N_ * l[:, None, None]).sum(0).clamp(min=0)
        sun = max(0., math.sin(math.pi * np.clip(u * 1.04, 0, 1)))**.6 * (1 - float(E(780, 900, t))) * float(E(10, 70, t))
        sky = (.07 + .07 * sun) * float(E(0, 60, t)) * (1 - .82 * float(E(700, 930, t)))
        e = sun * 1.9 * df * go * march(base, X, Y, base, dx * 130, dy * 130, dz * 130, 40, soft=6.) + sky * AO * (.55 + .45 * N_[2]) * (.8 + .2 * -N_[1])
        g = float(E(ON, ON + 24, t)) * (1 - float(E(OFF, OFF + 8, t)))
        e = e * alb
        if g > 0:
            f = torch.tensor(mini[int(t - ON) // 8 % len(mini)], device=dev).float(); f = F.interpolate(f[None, None], (SH * S, SW * S), mode='bilinear', align_corners=False)[0, 0]
            im = torch.zeros_like(e); im[SY * S:(SY + SH) * S, SX * S:(SX + SW) * S] = f; m = float(f.mean())
            glow = 0
            for sx, sy in ((-26, -14), (26, -14), (-26, 16), (26, 16)):
                lx, ly, lz = SX + SW / 2 + sx - X, SY + SH / 2 + sy - Y, 118 - base; r = torch.sqrt(lx**2 + ly**2 + lz**2); glow = glow + ((N_[0] * lx + N_[1] * ly + N_[2] * lz) / r).clamp(min=0) * (74 / r)**2 / 4
            e = e + g * (im * 1.5 + glow * AO * (.18 + .9 * m) * (1 - scr))
        q = t - OFF
        if 0 <= q < 40: e = e + torch.exp(-((Y - SY - SH / 2) / 1.2)**2 - ((X - SX - SW / 2) / max(2., 46 - q * 1.6))**2) * 2 * (1 - q / 40)
        return e * (1 - float(E(LEN - 50, LEN - 10, t)))
R = np.zeros((NS, H, W), np.float32); last = None
for s in range(NS):
    t = s * 8; r0, r1 = 0, H * S
    if name == 'desk': e = frame(t)
    else:
        z = heights(t); key = t if name == 'wall' and 1440 <= t <= BLOW + 16 else 0
        if last != key: n, ao = surface(z); last = key
        c = [float(cam(max(0, t + d))) for d in (-8, 0, 8)]; r0, r1 = max(0, int(min(c)) - 2) * S, min(H, int(max(c)) + 260) * S
        x, y = spark(T0 + t); g = gain(t); e = torch.zeros_like(z)
        if g > .001: e[r0:r1] = g * lamplight(z, n, ao, r0, r1, x, y + c[1], 96. if g > .5 else 74. + 22 * g)
        e = e + amb(t) * ao * (.6 - .4 * n[1])
        k = torch.zeros(H * S, 1, device=dev); k[r0:r1] = 1; e = e * k
    e = F.avg_pool2d(e[None, None], S)[0, 0]; R[s] = ((1 - torch.exp(-e * 1.55))**.6).cpu().numpy()
print(name, R.shape, 'rendered %.0f s' % (time.time() - t00), 'mean', R.mean())
seen = np.zeros((NS, H), bool)
for s in range(NS):
    c = [float(cam(max(0, s * 8 + d))) for d in (-8, 0, 8)]; seen[s, max(0, int(min(c)) - 8):int(max(c)) + 264] = 1
if name == 'wall':                                 # the first room as the monitor at the end will show it
    a = [s for s in range(1190 // 8, 1400 // 8)]; np.save('data/wallmini.npy', np.stack([np.array(Image.fromarray(R[s, 336:592]).resize((94, 66), Image.LANCZOS)) for s in a + a[::-1]]).astype(np.float32))
i = np.linspace(8, NS - 2, 24).astype(int)
def crop(s): y = int(cam(s * 8)); return R[s, y:y + 256]
Image.fromarray((np.concatenate([np.concatenate([crop(s) for s in i[k:k + 6]], 1) for k in (0, 6, 12, 18)], 0).clip(0, 1) * 255).astype(np.uint8)).resize((1440, 768)).save(f'data/{name}_ideal.png')
# ------------------------------------------------------------------ patches
IDX = [i for i in range(1, 32) if i not in (17, 18, 19)]; T = NS
q0 = torch.tensor(R * seen[:, :, None], device=dev).reshape(T, -1).T; torch.manual_seed(1)
P = torch.linalg.svd(q0[torch.randperm(len(q0), device=dev)[:24000]], full_matrices=False)[2][:D]; q = (q0 @ P.T).reshape(H, W, D); KEPT = float(((q0 - q.reshape(-1, D) @ P)**2).sum() / (q0**2).sum()); del q0
NB = H // 8 + 1; B = torch.tensor([[(y - k // 4) // 8 + 1 for k in range(28)] for y in range(H)], device=dev); ar = torch.arange(28, device=dev)
from scipy.optimize import linear_sum_assignment
C = torch.zeros(NB, 28, D, device=dev)
for b in range(NB):
    y0 = max(0, (b - 1) * 8); p = q[y0:min(H, y0 + 12)].reshape(-1, D); c = p[torch.randint(len(p), (1,), device=dev)]
    while len(c) < 28:
        d = torch.minimum(torch.cdist(p, c), torch.cdist(p, c / 2)).min(1).values**2; c = torch.cat([c, p[torch.multinomial(d + 1e-9, 1)]])
    for _ in range(14):
        d = torch.cat([torch.cdist(p, c), torch.cdist(p, c / 2)], 1).argmin(1); s = 1 - .5 * (d >= 28); d = d % 28
        u = torch.zeros_like(c).index_add_(0, d, p * s[:, None]); w = torch.zeros(28, device=dev).index_add_(0, d, s * s); c = torch.where(w[:, None] > 0, u / w.clamp(min=.01)[:, None], c)
    if b: _, j = linear_sum_assignment(torch.cdist(C[b - 1], c).cpu().numpy()); c = c[torch.tensor(j, device=dev)]
    C[b] = c
def cand(C): c = C[B, ar]; return torch.cat([c, c / 2, torch.zeros(H, 1, D, device=dev)], 1)
# what the eye sees: change pixels and patches until the slightly blurred picture is right
MU = .055; far = lambda a: a + a * a * (32 / T)
k1 = torch.tensor([1., 4, 6, 4, 1], device=dev) / 16; k2 = F.conv1d(k1.view(1, 1, 5), k1.view(1, 1, 5), padding=4)[0, 0]; K0 = float(k2[4]**2)
def cv(e, k):
    n = len(k) // 2; e = F.pad(e.permute(2, 0, 1)[:, None], (n, n, n, n), 'replicate'); return F.conv2d(F.conv2d(e, k.view(1, 1, 1, -1)), k.view(1, 1, -1, 1))[:, 0].permute(1, 2, 0)
sel = torch.cat([torch.cdist(q[y:y + 32], cand(C)[y:y + 32]) for y in range(0, H, 32)]).argmin(-1); rg = np.random.default_rng(5)
for sweep in range(7):
    c = cand(C); d = torch.gather(c, 1, sel[..., None].expand(-1, -1, D)); r = cv(d - q, k2)
    for ph in rg.permutation(64):
        ys, xs = torch.arange(int(ph) // 8, H, 8, device=dev), torch.arange(int(ph) % 8, W, 8, device=dev); r = cv(d - q, k2)
        rr = r[ys][:, xs]; d0 = d[ys][:, xs]; qq = q[ys][:, xs]; cc = c[ys]; g = cc[:, None] - d0[:, :, None]
        i = (2 * (g * rr[:, :, None]).sum(-1) + K0 * (g * g).sum(-1) + MU * far((cc[:, None] - qq[:, :, None]).square().sum(-1))).argmin(-1)
        sel[ys[:, None], xs[None]] = i; d[ys[:, None], xs[None]] = torch.gather(cc, 1, i[..., None].expand(-1, -1, D))
    if sweep < 6:
        Z = C.clone().requires_grad_(); opt = torch.optim.Adam([Z], lr=.02)
        for s in range(30): e = torch.gather(cand(Z), 1, sel[..., None].expand(-1, -1, D)) - q; L = (cv(e, k1)**2).sum() + MU * (e**2).sum(); opt.zero_grad(); L.div(100).backward(); opt.step()
        C = Z.detach()
lev = (C @ P).clamp(0, 1).mul(63).cpu().numpy(); sel = sel.cpu().numpy()
o = np.where(sel == 56, 56, np.where(sel < 28, sel * 2, (sel - 28) * 2 + 1)); val = np.array(IDX + [0])[o // 2] + 32 * (o % 2)
np.concatenate([np.packbits((val >> p) & 1, axis=1) for p in range(6)]).astype(np.uint8).tofile(f'data/{name}.pic')
np.savez(f'data/{name}.npz', lev=lev.astype(np.float32), o=o.astype(np.uint8), cam=np.array([float(cam(t)) for t in range(LEN + 9)]))
BB = B.cpu().numpy(); LV = np.concatenate([np.rint(lev) / 63, np.zeros((NB, 1, T))], 1)
def shot(s): k = o // 2; b = np.take_along_axis(np.concatenate([BB, np.zeros((H, 1), int)], 1), k, 1); y = int(cam(s * 8)); return (LV[b, k, s] * (1 - .5 * (o % 2)))[y:y + 256]
Image.fromarray((np.concatenate([np.concatenate([shot(s) for s in i[k:k + 6]], 1) for k in (0, 6, 12, 18)], 0) * 255).astype(np.uint8) if False else (np.concatenate([np.concatenate([shot(s) for s in np.linspace(8, NS - 2, 6).astype(int)[k:k + 3]], 1) for k in (0, 3)], 0) * 255).astype(np.uint8)).save(f'data/{name}_fit.png')
print('pca lost', KEPT, 'all %.0f s' % (time.time() - t00))
