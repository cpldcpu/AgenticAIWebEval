# 3D smoke: density and heat carried by an incompressible flow, lit by a lamp from the lower left.
# Writes build-side frames data/lum.npy: (frames, 128 rows, 224 columns), 0..1. Rows are two raster lines high.
import torch, numpy as np, math, sys, torch.nn.functional as F
FR = int(sys.argv[1]) if len(sys.argv) > 1 else 480
dev = 'cuda'; torch.manual_seed(7)
NZ, NY, NX = 96, 240, 168                       # one cell = 1.333 pixels
SUB = 2
kz, ky, kx = [torch.fft.fftfreq(n, device=dev) * 2 * math.pi for n in (NZ, NY)] + [torch.fft.rfftfreq(NX, device=dev) * 2 * math.pi]
KZ, KY, KX = torch.meshgrid(kz, ky, kx, indexing='ij'); K2 = KX**2 + KY**2 + KZ**2; K2[0, 0, 0] = 1
gz, gy, gx = torch.meshgrid(*[torch.arange(n, device=dev, dtype=torch.float32) for n in (NZ, NY, NX)], indexing='ij')
def samp(f, z, y, x):
    g = torch.stack([(x + .5) / NX * 2 - 1, (y + .5) / NY * 2 - 1, (z + .5) / NZ * 2 - 1], -1)[None]
    return F.grid_sample(f[None], g, align_corners=False, padding_mode='border')[0]
def adv(f, v, dt):
    mz, my, mx = gz - dt * v[2] / 2, gy - dt * v[1] / 2, gx - dt * v[0] / 2
    m = samp(v, mz, my, mx)
    bz, by, bx = gz - dt * m[2], gy - dt * m[1], gx - dt * m[0]
    a = samp(f, bz, by, bx)
    b = samp(a, gz + dt * m[2], gy + dt * m[1], gx + dt * m[0])          # MacCormack, limited
    c = a + (f - b) / 2
    lo = -F.max_pool3d(-f[None], 3, 1, 1)[0]; hi = F.max_pool3d(f[None], 3, 1, 1)[0]
    return torch.minimum(torch.maximum(c, samp(lo, bz, by, bx)), samp(hi, bz, by, bx))
def project(v):
    U, V, W = [torch.fft.rfftn(c) for c in v]
    d = (KX * U + KY * V + KZ * W) / K2
    return torch.stack([torch.fft.irfftn(c, s=(NZ, NY, NX)) for c in (U - KX * d, V - KY * d, W - KZ * d)])
def curl(v):
    d = lambda f, a: (torch.roll(f, -1, a) - torch.roll(f, 1, a)) / 2
    return torch.stack([d(v[2], 1) - d(v[1], 0), d(v[0], 0) - d(v[2], 2), d(v[1], 2) - d(v[0], 1)])
v = torch.zeros(3, NZ, NY, NX, device=dev); q = torch.zeros(2, NZ, NY, NX, device=dev)
edge = (torch.clamp(torch.minimum(gx, NX - 1 - gx) / 12, 0, 1) * torch.clamp(torch.minimum(gz, NZ - 1 - gz) / 10, 0, 1) * torch.clamp(gy / 14, 0, 1))
wind = torch.zeros(3, 1, 1, 1, device=dev); wind[1] = -.55        # a slow draught upwards
out = []
for fr in range(FR):
    for s in range(SUB):
        t = (fr + s / SUB) / 25.
        sx = NX * .5 + 9 * math.sin(t * 1.1) ; sz = NZ / 2 + 5 * math.cos(t * 1.7)
        r = torch.sqrt((gx - sx)**2 + (gz - sz)**2 + ((gy - (NY - 9)) * 1.4)**2)
        src = torch.clamp((5.5 - r) / 2, 0, 1)
        beat = (fr % 24) / 24; on = 1 if fr < 336 else 0; puff = on * (.35 + .65 * math.exp(-beat * 5)); src = src * on
        q[0] = torch.maximum(q[0], src * puff); q[1] = torch.maximum(q[1], src * puff)
        v[1] = v[1] * (1 - src * .5) - src * (.55 + .7 * math.exp(-beat * 5)) - .085 * q[1]
        v[0] = v[0] + src * .12 * math.sin(t * 3.7); v[2] = v[2] + src * .12 * math.sin(t * 4.9 + 1)
        G = max(0., min(1., (fr - 345) / 60)) if fr > 345 else 0.         # the smoke gathers into a ball of 48 cells
        if G > 0:
            bx, by, bz = gx - 84, gy - 144, gz - NZ / 2; br = torch.sqrt(bx**2 + by**2 + bz**2) + 1e-3
            pull = G * .22 * torch.clamp((br - 17) / 16, 0, 1.6) / br
            v[0] = (v[0] - bx * pull - bz * .0035 * G) * (1 - .06 * G); v[1] = (v[1] - by * pull) * (1 - .06 * G); v[2] = (v[2] - bz * pull + bx * .0035 * G) * (1 - .06 * G)
            far = torch.clamp((br - 24) / 6, 0, 1); q[1] *= 1 - .5 * G; q[0] *= 1 - .035 * G * far; q[0] += (1 - far) * .02 * G * (fr > 400)
        w = curl(v); m = w.norm(dim=0)
        g = torch.stack([torch.roll(m, -1, 2) - torch.roll(m, 1, 2), torch.roll(m, -1, 1) - torch.roll(m, 1, 1), torch.roll(m, -1, 0) - torch.roll(m, 1, 0)]) / 2
        g = g / (g.norm(dim=0) + 1e-3)
        v = v + .02 * torch.stack([g[1] * w[2] - g[2] * w[1], g[2] * w[0] - g[0] * w[2], g[0] * w[1] - g[1] * w[0]])
        v = project(v) * edge
        v, q = adv(v, v, 1.0), adv(q, v + wind, 1.0)
        q[0] *= .9955 * (.6 + .4 * edge); q[1] *= .991
        v *= .998
    rho = q[0].clamp(0, 1)
    # light from the lower left front: optical depth along (1,-1.2,0.6), marched in steps of 3 cells
    od = torch.zeros_like(rho)
    for k in range(1, 15): od += samp(rho[None], gz - k * 1.5, gy + k * 2.6, gx - k * 2.2)[0]
    lit = torch.exp(-od * .42) * .95 + torch.exp(-od * .08) * .22
    step = rho * .2; tr = torch.exp(-(torch.cumsum(step, 0) - step))
    img = (tr * (1 - torch.exp(-step)) * lit).sum(0)
    img = img[-192:]                              # the top of the box stays out of sight
    img = F.interpolate(img[None, None], (256, 224), mode='bicubic', align_corners=False)[0, 0]
    if fr >= 436:                                 # and the ball turns to glass
        yy, xx = torch.meshgrid(torch.arange(256, device=dev) + .5, torch.arange(224, device=dev) + .5, indexing='ij'); rr = torch.sqrt((xx - 112)**2 + (yy - 128)**2) / 32
        gl = (.16 + .5 * rr**5 + 1.1 * torch.exp(-((xx - 101)**2 + (yy - 115)**2) / 22) + .35 * torch.exp(-((xx - 124)**2 + (yy - 143)**2) / 60)) * torch.sigmoid((1 - rr) * 32)
        u = min(1, (fr - 436) / 36); img = img * (1 - u) + gl * u
    out.append(img.clamp(min=0).cpu().numpy())
a = np.stack(out); print(a.max(), np.percentile(a, [50, 90, 99, 99.9]), float(v.abs().max()))
np.save('data/lum.npy', a.astype(np.float32))
from PIL import Image
n = [int(FR * k) for k in (.1, .25, .4, .55, .7, .85, .99)]
s = np.concatenate([a[i] for i in n], 1) / np.percentile(a, 99.9)
Image.fromarray((np.clip(s, 0, 1)**.7 * 255).astype(np.uint8)).save('data/prev.png')
