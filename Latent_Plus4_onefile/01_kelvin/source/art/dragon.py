"""The dragon: a picture by GPT Image (dragon.png, prompt in dragon_prompt.md), taken as a height map."""
import heapq
import os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from ted import W, H


def build():
    im = Image.open(os.path.join(os.path.dirname(__file__), 'dragon.png')).convert('L')
    w = 286                                                            # 3:2 -> 286 x 190, a dark strip left and right
    a = np.zeros((H, W))
    a[1:191, 17:17 + w] = np.asarray(im.resize((w, 190), Image.LANCZOS)).astype(float) / 255
    mask = nd.binary_opening(a > 0.16, iterations=1) | (a > 0.3)
    d = nd.distance_transform_edt(mask)
    z = np.where(mask, 3 + 9 * np.sqrt(np.clip(d, 0, 16) / 16) + 14 * (a - nd.gaussian_filter(a, 9) * 0.7), 0)
    z = nd.gaussian_filter(z, 0.45)
    # the way of the heat: from the tip of the tail through the body to the mouth
    t = np.full(mask.shape, np.inf)
    ys, xs = np.nonzero(mask)
    s = np.argmin((xs - 21) ** 2 + (ys - 186) ** 2)
    cost = 1 + 5 / (1 + d)                                             # through the middle of the body rather than along the spikes
    q = [(0.0, ys[s], xs[s])]
    t[ys[s], xs[s]] = 0
    while q:
        c, y, x = heapq.heappop(q)
        if c > t[y, x]:
            continue
        for dy, dx, k in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.41), (1, -1, 1.41), (-1, 1, 1.41), (-1, -1, 1.41)):
            v, u = y + dy, x + dx
            if 0 <= v < H and 0 <= u < W and mask[v, u] and c + k * cost[v, u] < t[v, u]:
                t[v, u] = c + k * cost[v, u]
                heapq.heappush(q, (t[v, u], v, u))
    t = nd.gaussian_filter(np.where(np.isfinite(t), t, 0), 1.0) / np.maximum(nd.gaussian_filter(np.isfinite(t).astype(float), 1.0), 1e-3)
    return z, mask, t, a
