"""dynhires.py: Rainbow picture converter. Turns a wide picture into the data the Rainbow effect consumes
(same format as gen_rainbow.py / rb_model.py):

  data/art_rb_planes.bin  4 planes of 400 lines x 80 bytes (640 px hires, MSB left), plane-major
  data/art_rb_pal.bin     400 x 16 big-endian RGB4 words: colours 0-3 identical on every line, colours 4-13
                          the per-line baked ramp (copper writes all 10 each line), 14 and 15 are animated
                          by the 68000 and written as 0 (the picture never uses them)
  check/offline/art_rb.png          the exact expected 640x400 pixels
  check/offline/art_rb_stats.txt    the numbers below

Per line: 14 usable colours = 4 global + 10 free. The 4 global colours come from a weighted k-means of
all per-line palettes; the 10 free colours are a k-means of the line's pixels in Oklab (started from the
previous line), quantised to RGB4 (nibbles >= 3, as LatentCap shows nibbles 0-2 as black; --minnib 0
turns that off), slots stabilised against the previous line so as few as possible change. Pixels are
dithered in Oklab (serpentine Floyd-Steinberg with clamped error) against the line's palette.
Changes a line = free slots whose RGB4 value differs from the line above (<= 10 by construction).

Usage: python dynhires.py SRC.png [--minnib 3] [--seed 1]
"""
import argparse, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
CHECK = os.path.join(HERE, '..', '..', 'check', 'offline')
W, H = 640, 400
NFREE = 10


def s2l(c):
    c = np.asarray(c, np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def oklab(rgb):
    r = np.asarray(rgb, np.float64)
    l = 0.4122214708 * r[..., 0] + 0.5363325363 * r[..., 1] + 0.0514459929 * r[..., 2]
    m = 0.2119034982 * r[..., 0] + 0.6806995451 * r[..., 1] + 0.1073969566 * r[..., 2]
    s = 0.0883024619 * r[..., 0] + 0.2817188376 * r[..., 1] + 0.6299787005 * r[..., 2]
    l, m, s = np.cbrt(l), np.cbrt(m), np.cbrt(s)
    return np.stack([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
                     1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                     0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s], -1)


def nib_lab(nib):
    return oklab(s2l(np.asarray(nib, np.float64) / 15.0))


def lab_to_nib(lab, minnib):
    """Oklab -> nearest-ish RGB4 nibbles (via linear RGB, then rounded sRGB)."""
    l_, m_, s_ = (lab[..., 0] + 0.3963377774 * lab[..., 1] + 0.2158037573 * lab[..., 2],
                  lab[..., 0] - 0.1055613458 * lab[..., 1] - 0.0638541728 * lab[..., 2],
                  lab[..., 0] - 0.0894841775 * lab[..., 1] - 1.2914855480 * lab[..., 2])
    l_, m_, s_ = l_ ** 3, m_ ** 3, s_ ** 3
    r = 4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_
    g = -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_
    b = -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_
    lin = np.clip(np.stack([r, g, b], -1), 0, 1)
    sr = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
    return np.clip(np.round(sr * 15), minnib, 15).astype(np.int64)


def lab_to_nib_f(lab):
    """Oklab (3,) -> unrounded sRGB nibble position."""
    l_, m_, s_ = (lab[0] + 0.3963377774 * lab[1] + 0.2158037573 * lab[2],
                  lab[0] - 0.1055613458 * lab[1] - 0.0638541728 * lab[2],
                  lab[0] - 0.0894841775 * lab[1] - 1.2914855480 * lab[2])
    l_, m_, s_ = l_ ** 3, m_ ** 3, s_ ** 3
    lin = np.clip(np.array([4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
                            -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
                            -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_]), 0, 1)
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055) * 15


def kmeans_line(pix, w, init, fixed, iters, rng):
    """pix (n,3) Oklab, w (n,), init (k,3) free centres, fixed (f,3). Returns free centres."""
    c = init.copy()
    k = len(c)
    for _ in range(iters):
        allc = np.concatenate([fixed, c]) if len(fixed) else c
        d = ((pix[:, None, :] - allc[None]) ** 2).sum(-1)
        a = d.argmin(1)
        err = d[np.arange(len(pix)), a]
        for j in range(k):
            sel = a == len(fixed) + j
            if sel.any():
                c[j] = (pix[sel] * w[sel, None]).sum(0) / w[sel].sum()
            else:  # reseed at the worst-fit pixel
                i = int((err * w).argmax())
                c[j] = pix[i]; err[i] = 0
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('--minnib', type=int, default=3)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--clamp', type=float, default=0.06, help='FS error clamp (Oklab)')
    ap.add_argument('--strength', type=float, default=0.85, help='FS error feedback')
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    im = Image.open(a.src).convert('RGB').resize((W, H), Image.LANCZOS)
    lab = oklab(s2l(np.asarray(im, np.float64) / 255))          # (H, W, 3)

    # pass 1: per-line free k-means (k=14), to find the global colours
    cands, cw = [], []
    c = None
    for y in range(H):
        pix = lab[y]
        w = np.ones(W)
        if c is None:
            c = pix[rng.choice(W, 14, replace=False)].copy()
        c = kmeans_line(pix, w, c, np.zeros((0, 3)), 5, rng)
        d = ((pix[:, None, :] - c[None]) ** 2).sum(-1).argmin(1)
        cnt = np.bincount(d, minlength=14)
        cands.append(c.copy()); cw.append(cnt)
    cands = np.concatenate(cands); cw = np.concatenate(cw).astype(np.float64)
    keep = cw > 0
    cands, cw = cands[keep], cw[keep]
    # weighted k-means k=4, k-means++-like init by farthest weighted point
    g = [cands[int(cw.argmax())]]
    for _ in range(3):
        d = np.min([((cands - x) ** 2).sum(-1) for x in g], 0) * cw
        g.append(cands[int(d.argmax())])
    g = np.array(g)
    for _ in range(25):
        d = ((cands[:, None, :] - g[None]) ** 2).sum(-1).argmin(1)
        for j in range(4):
            if (d == j).any():
                g[j] = (cands[d == j] * cw[d == j, None]).sum(0) / cw[d == j].sum()
    gnib = lab_to_nib(g, a.minnib)
    order = np.argsort(gnib.sum(1))
    gnib = gnib[order]
    glab = nib_lab(gnib)

    # pass 2: per line, 10 free colours, quantise, stabilise slots, dither
    pal = np.zeros((H, 16, 3), np.int64)
    pal[:, 0:4] = gnib
    out = np.zeros((H, W), np.uint8)
    free = None
    prev_slots = None
    changes = []
    err = np.zeros((W + 2, 3))
    for y in range(H):
        pix = lab[y]
        w = np.ones(W)
        if free is None:
            free = pix[rng.choice(W, NFREE, replace=False)].copy()
        free = kmeans_line(pix + 0, w, free, glab, 6, rng)
        nib = lab_to_nib(free, a.minnib)
        # allocate the 10 slots to clusters by pixel count; a cluster with n slots gets its n nearest
        # RGB4 lattice corners, so the dither can mix to the exact in-between colour
        allc = np.concatenate([glab, free])
        asg = ((pix[:, None, :] - allc[None]) ** 2).sum(-1).argmin(1)
        cnt = np.bincount(asg, minlength=len(allc))[4:].astype(np.float64)
        share = cnt / cnt.sum() * NFREE
        alloc = np.floor(share).astype(int)
        alloc[(cnt >= 6) & (alloc == 0)] = 1
        while alloc.sum() > NFREE:
            alloc[int(np.argmax(np.where(alloc > 1, alloc - share, -9)))] -= 1
        while alloc.sum() < NFREE:
            alloc[int(np.argmax(share - alloc))] += 1
        chosen = []
        gset = {tuple(g_) for g_ in gnib}
        for j in np.argsort(-cnt):
            if alloc[j] == 0:
                continue
            f = free[j]
            fl = lab_to_nib(f[None], 0)[0]
            cand = []
            # float nibble position of the centroid
            nf = lab_to_nib_f(f)
            for r in (np.floor(nf[0]), np.ceil(nf[0])):
                for g_ in (np.floor(nf[1]), np.ceil(nf[1])):
                    for b_ in (np.floor(nf[2]), np.ceil(nf[2])):
                        t = tuple(int(np.clip(v, a.minnib, 15)) for v in (r, g_, b_))
                        if t not in cand:
                            cand.append(t)
            cand.sort(key=lambda t: float(((nib_lab(np.array(t)) - f) ** 2).sum()))
            n = 0
            for t in cand:
                if n >= alloc[j]:
                    break
                if t in chosen or t in gset:
                    continue
                chosen.append(t); n += 1
        for j in np.argsort(-cnt):          # top up if corners collided
            if len(chosen) >= NFREE:
                break
            t = tuple(int(v) for v in lab_to_nib(free[j][None], a.minnib)[0])
            if t not in chosen and t not in gset:
                chosen.append(t)
        while len(chosen) < NFREE:
            chosen.append(chosen[-1] if chosen else (3, 3, 3))
        nib = np.array(chosen[:NFREE])
        # dedupe by value; unique colours then fill duplicates with the worst-fit pixel colour
        slots = [tuple(n) for n in nib]
        if prev_slots is not None:
            # slot stabilisation: reorder so equal values stay in place
            newset = list(dict.fromkeys(slots))
            res = [None] * NFREE
            for i, p in enumerate(prev_slots):
                if p in newset:
                    res[i] = p; newset.remove(p)
            rest = iter(newset + [s for s in slots if s not in newset][:0])
            for i in range(NFREE):
                if res[i] is None:
                    try:
                        res[i] = next(rest)
                    except StopIteration:
                        res[i] = prev_slots[i]
            slots = res
        else:
            slots = list(dict.fromkeys(slots)) + [slots[0]] * (NFREE - len(set(slots)))
        slots = slots[:NFREE]
        if prev_slots is not None:
            changes.append(sum(1 for i in range(NFREE) if slots[i] != prev_slots[i]))
        prev_slots = slots
        pal[y, 4:14] = np.array(slots)
        lp = nib_lab(pal[y, :14])                              # (14,3)
        # serpentine Floyd-Steinberg against the line palette; error pushed to the next line
        row = np.zeros(W, np.uint8)
        e_cur = err.copy()
        e_next = np.zeros_like(err)
        xs = range(W) if y % 2 == 0 else range(W - 1, -1, -1)
        dx = 1 if y % 2 == 0 else -1
        for x in xs:
            t = pix[x] + np.clip(e_cur[x + 1] * a.strength, -a.clamp, a.clamp)
            j = int(((lp - t) ** 2).sum(-1).argmin())
            row[x] = j
            e = t - lp[j]
            e_cur[x + 1 + dx] += e * (7 / 16)
            e_next[x + 1 - dx] += e * (3 / 16)
            e_next[x + 1] += e * (5 / 16)
            e_next[x + 1 + dx] += e * (1 / 16)
        err = e_next
        out[y] = row

    # outputs
    planes = b''.join(np.packbits((out >> p) & 1, axis=1).tobytes() for p in range(4))
    open(os.path.join(DATA, 'art_rb_planes.bin'), 'wb').write(planes)
    pw = bytearray()
    for y in range(H):
        for k in range(16):
            n = pal[y, k]
            pw += ((int(n[0]) << 8) | (int(n[1]) << 4) | int(n[2])).to_bytes(2, 'big')
    open(os.path.join(DATA, 'art_rb_pal.bin'), 'wb').write(bytes(pw))
    rgb = np.zeros((H, W, 3), np.uint8)
    for y in range(H):
        rgb[y] = pal[y][out[y]] * 17
    os.makedirs(CHECK, exist_ok=True)
    Image.fromarray(rgb).save(os.path.join(CHECK, 'art_rb.png'))
    used = {tuple(t) for t in rgb.reshape(-1, 3)}
    perline = [len({tuple(t) for t in rgb[y]}) for y in range(H)]
    # distinct colours appearing in the per-line palettes (free slots only, and all 14)
    palset = {tuple(p) for y in range(H) for p in pal[y, :14]}
    ch = np.array(changes)
    txt = (f'planes {len(planes)} bytes, pal {len(pw)} bytes\n'
           f'changes a line (of 10 free slots): max {ch.max()}, mean {ch.mean():.2f}\n'
           f'distinct colours shown: {len(used)}; distinct in line palettes: {len(palset)}\n'
           f'colours used per line: min {min(perline)}, max {max(perline)}\n'
           f'global colours: {[f"${n[0]:X}{n[1]:X}{n[2]:X}" for n in gnib]}\n')
    open(os.path.join(CHECK, 'art_rb_stats.txt'), 'w').write(txt)
    print(txt)


if __name__ == '__main__':
    main()
