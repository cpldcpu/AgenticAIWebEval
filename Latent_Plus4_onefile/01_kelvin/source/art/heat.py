"""KELVIN's two hot pictures: metal running into the LATENT mould, and the dragon with fire running through its body.
Only cells whose temperature has just changed level are written, so the engine needs the cells sorted by the time the heat
arrives, and a table of what every kind of cell looks like at every level. python heat.py mould|dragon"""
import os
import sys
import warnings
import numpy as np
from scipy import ndimage as nd
from ted import *
from plates import put, write, lit, centre, PRE
import logo

warnings.simplefilter('ignore')
Y = PAL @ np.array([.3, .59, .11])
STEEL = 13


def heat(v):
    return RAMP[np.clip(np.round(np.asarray(v) * 11), 0, 11).astype(int)]


def mean(bt, x):
    return np.where(bt, x, 0).sum(1) / np.maximum(bt.sum(1), 1)


LEVELS_UP = [.12, .4, 1.0]
TAU = 52.0


def levels():
    t = [(i, v) for i, v in enumerate(LEVELS_UP)]
    v = 1.0
    step = 1 / 22
    while v - step > 0.04:
        v -= step
        t.append((int(round(2 + 6 - TAU * math.log(v))), v))
    t.append((t[-1][0] + 16, 0.0))
    return t + [(t[-1][0] + 9 * (i + 1), -1. - i) for i in range(4)]                   # negative: cold metal, gold in four steps


def events(name, order_phase, cellidx, cls, lut_l, lut_c, thr, news=None):
    """cells sorted by phase; start[p] = first list entry of phase p"""
    o = np.argsort(order_phase, kind='stable')
    ph, ce, cl = order_phase[o], cellidx[o], cls[o]
    pmax = int(ph.max())
    start = np.searchsorted(ph, np.arange(pmax + 2))
    a = 0x800 + ce
    assert len(start) <= 256, len(start)
    st = np.pad(start, (0, 256 - len(start)), constant_values=len(ph))
    # starts (2 x 256), luminances and hues (levels x 64 each), cells (low, high, class), times of the levels
    put(name + '_ev', np.concatenate([st & 255, st >> 8, lut_l.ravel(), lut_c.ravel(), a & 255, a >> 8, cl, [t for t, _ in thr]]))
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gen', name + '.inc'), 'w').write(
        f'{name}_n = {len(ph)}\n{name}_levels = {len(thr)}\n{name}_phases = {pmax}\n')
    if news is not None:
        put(name + '_nw', news[o][cl < 20].ravel())
    print(name, 'events', len(ph), 'phases', pmax, 'levels', len(thr), 'most per phase', np.diff(start).max())
    return o


def split(cA, cB):
    """colours of the 0 and the 1 pixels -> luminance byte, hue byte"""
    return (cA & 0x70) | (cB >> 4), ((cB & 15) << 4) | (cA & 15)


def mould():
    z, g, let, xs = logo.build()
    occ = np.clip(1 + (z - nd.gaussian_filter(z, 6)) * 0.07, 0.3, 1.1)
    n = normals(z, .6)
    bits, pairs, li, _ = write('mould', lit(z, occ), lambda m, hi, mn, pl: np.full(960, STEEL), centre(12, 5, .6))
    A0, FADE = 22, 1                                                      # the light that stays on during the pour
    cold = np.maximum(li[A0].astype(int) - FADE, 0)
    arr = logo.arrival(g)
    d, idx = nd.distance_transform_edt(~g, return_indices=True)
    yy, xx = np.mgrid[:H, :W]
    dy, dx = idx[0] - yy, idx[1] - xx
    m = np.maximum(np.hypot(dx, dy), 1e-6)
    near = arr[idx[0], idx[1]]
    face = np.clip((n[..., 0] * dx / m + n[..., 1] * dy / m) * 1.2 + n[..., 2] * .5, 0, 1.4)
    glow = cells(face * np.exp(-d / 11.) * 1.1 * np.clip(occ, .3, 1))
    cg, inside = cells(g), cells(nd.distance_transform_edt(g))
    ncg = cg.sum(1)
    ar = np.nanmean(np.where(cg, cells(arr), np.nan), 1)
    P = np.where(ncg > 0, ar, cells(near + d * 2.2).mean(1)) * 0.56
    P = np.round(P).astype(int)
    full = ncg == 64
    prof = np.clip(inside / 7., 0, 1) * .8 + .1
    hot = np.where(full[:, None], prof > cells(bn(H, W)), cg)
    bt = np.where((ncg > 0)[:, None], hot, bits)
    ca = np.where(ncg > 0, lq(mean(~bt, np.where(bits, cold[pairs[:, 1]][:, None] / 7., cold[pairs[:, 0]][:, None] / 7.))), cold[pairs[:, 0]])
    ca = np.where(ncg > 0, np.round(mean(~bt, np.where(bits, cold[pairs[:, 1]][:, None], cold[pairs[:, 0]][:, None]))).astype(int), cold[pairs[:, 0]])
    cb = cold[pairs[:, 1]]
    ga, gb = mean(~bt, glow), mean(bt, glow)
    kind = np.where(full, 0, np.where(ncg > 0, 1, 2))
    use = (kind < 2) | (np.maximum(ga, gb) > 0.12) & (cells(d).mean(1) < 15)
    feat = np.stack([ca / 7., np.where(kind == 1, 0, cb / 7.), ga, np.where(kind == 1, 0, gb)], 1)
    cls = np.zeros(960, int)
    cen = [np.zeros(4)]
    for kd, cnt in ((1, 19), (2, 44)):
        sel = use & (kind == kd)
        c = kmeans(feat[sel] * [1.6, 1.6, 1, 1], cnt) / [1.6, 1.6, 1, 1]
        cls[sel] = len(cen) + ((feat[sel][:, None] - c[None]) ** 2 * [2.5, 2.5, 1, 1]).sum(2).argmin(1)
        cen += list(c)
    cen = np.array(cen)
    thr = levels()
    L, C = np.zeros((len(thr), 64), int), np.zeros((len(thr), 64), int)

    def steel(v):
        return int(round(v * 7)) * 16 + STEEL
    for k, (_, T) in enumerate(thr):
        gold = [0x09, 0x19, 0x29, 0x39][int(-T) - 1] if T < 0 else 0
        T = max(T, 0.)
        for i, (a, b, x, y) in enumerate(cen):
            if gold and i < 20:
                A_, B_ = (gold - 16 if gold > 15 else gold) if i == 0 else steel(a), gold
            elif i == 0:
                A_, B_ = heat(T - .10), heat(T)
            else:
                A_, B_ = steel(a), steel(b)
                h = heat(min(x * T, .72))
                if Y[h] > Y[A_]:
                    A_ = h
                h = heat(min(y * T, .72)) if i >= 20 else heat(T)
                if i < 20 or Y[h] > Y[B_]:
                    B_ = h
            L[k, i], C[k, i] = split(int(A_), int(B_))
    ce = np.arange(960)[use]
    o = events('pour', P[use], ce, cls[use], L, C, thr, news=np.packbits(bt.reshape(-1, 8, 8), axis=2).reshape(960, 8)[use])
    demo('pour', bt, P, use, cls, L, C, thr, np.where(ncg > 0, bits.any(1) * 0 + cold[pairs[:, 0]], cold[pairs[:, 0]]) * 16 + STEEL, cb * 16 + STEEL, bits)


def demo(name, bt, P, use, cls, L, C, thr, a0, b0, bits0):
    """preview of the heat at six moments"""
    ims = []
    for t in np.linspace(.12, 1.05, 6) * (P[use].max() + 100):
        lv = np.full(960, -1)
        for i, (d, _) in enumerate(thr):
            lv[use & (t - P >= d)] = i
        q = lv >= 0
        l, c = L[np.maximum(lv, 0), cls], C[np.maximum(lv, 0), cls]
        A, B = np.where(q, l & 0x70 | c & 15, a0), np.where(q, (l & 7) << 4 | c >> 4, b0)
        ims.append(show(np.where(q[:, None], bt, bits0), B, A))
    save(np.vstack([np.hstack(ims[i:i + 2]) for i in (0, 2, 4)]), os.path.join(PRE, name + '.png'), 2)


def dragon():
    import dragon as pic
    z, mask, t, a = pic.build()
    n = normals(z, .55)
    occ = np.clip(.25 + a * 1.1, .1, 1.2) * mask
    q = 9 * 2 * math.pi / 16
    l = np.array([math.cos(q), math.sin(q), .45])
    cold = np.clip(np.clip(n @ (l / np.linalg.norm(l)), 0, 1) * occ, 0, 1) ** 1.7 * .85 + .10 * mask
    own = np.clip(n[..., 2] ** 1.5 * occ * 1.1, 0, 1) * mask                  # how it glows by itself
    # one bitmap for both: pixels are grouped by glow and by light together
    f = np.dstack([cold * .55, own, own])
    m = cells(mask)
    cnt = m.sum(1)
    use = cnt >= 2
    bt = np.zeros((960, 64), bool)
    nz = cells(bn(H, W))
    x = cells(f)
    for i in np.nonzero(use)[0]:
        if cnt[i] <= 62:                                                   # edge: black and one colour, dark places dotted
            v = x[i, :, 1] / max(np.percentile(x[i][m[i], 1], 75), .05)
            bt[i] = m[i] & (np.clip(v, .35, 1) > nz[i] * .9 + .05)
        else:
            c = kmeans(x[i], 2, rounds=12)
            c = c[np.argsort(c[:, 1])]
            d = c[1] - c[0]
            bt[i] = np.clip((x[i] - c[0]) @ d / max(1e-6, d @ d), 0, 1) > nz[i] * .6 + .2
    edge = use & (cnt <= 62)
    ca, cb = np.where(edge, 0, mean(~bt, cells(cold))), mean(bt, cells(cold))
    ga, gb = np.where(edge, 0, mean(~bt, cells(own))), mean(bt, cells(own))
    P = np.nanmean(np.where(m, cells(t), np.nan), 1)
    P = np.where(use, P / np.nanmax(P[use]) * 200, 0).astype(int)
    la, lb = lq(ca), lq(cb)
    feat = np.stack([la / 7., lb / 7., ga, gb], 1)
    cls, cen = np.zeros(960, int), []
    for sel, k in ((edge, 24), (use & ~edge, 40)):
        c = kmeans(feat[sel], k)
        cls[sel] = len(cen) + ((feat[sel][:, None] - c[None]) ** 2).sum(2).argmin(1)
        cen += list(c)
    cen = np.array(cen)
    thr = [(0, .22), (3, .5), (6, .85), (9, 1.12)]
    v = 1.12
    while v > .13:
        v -= .055
        thr.append((int(round(12 - 34 * math.log(v / 1.12))), v))
    thr.append((thr[-1][0] + 14, 0.))
    L, C = np.zeros((len(thr), 64), int), np.zeros((len(thr), 64), int)

    def col(cold_, own_, T):
        h = heat(min(1., T * (own_ * 1.15 + .12)))
        s = int(round(cold_ * 7)) * 16 + STEEL
        return int(h) if Y[h] > Y[s] * .9 and h else s
    for k, (_, T) in enumerate(thr):
        for i, (a_, b_, x_, y_) in enumerate(cen):
            L[k, i], C[k, i] = split(0 if i < 24 else col(a_, x_, T), col(b_, y_, T))
    ce = np.arange(960)[use]
    events('dragon', P[use], ce, cls[use], L, C, thr)
    a0, b0 = np.where(use & ~edge, la * 16 + STEEL, 0), np.where(use, lb * 16 + STEEL, 0)
    put('dragon_bm', np.packbits(bt.reshape(-1, 8, 8), axis=2))
    lu, hu = split(a0, b0)
    put('dragon_da', np.concatenate([lu, hu, np.where(use, P + 1, 201)]))
    demo('dragon', bt, P, use, cls, L, C, thr, a0, b0, bt)


if __name__ == '__main__':
    globals()[sys.argv[1]]()
