"""The beam of the lamp as a mask: for every frame, 16 columns of 16 dots and 192 lines, how much light is there. Then for every line the best stretch of
columns that shows the lit picture. The lamp turns; the viewer stands on the shore, so once in a turn the beam comes straight at him."""
import numpy as np
from paint import LAMP, HORIZON
TOP, LINES, COLS = 8, 184, 16
FIELD = 210.; DIST = 1.0                                 # focal length in dots; distance of the lamp from the viewer
RISE = (HORIZON - LAMP[1]) / FIELD                       # the lamp hangs higher than the eye
ORDER = np.array([.12, .62, .37, .87])                   # thresholds of four lines in turn: a soft edge becomes lines that reach less far


def brightness(phi, t):
    """phi: 0 to the right, pi/2 towards the viewer, pi to the left. Returns 192 x 16"""
    x = (np.arange(COLS) * 16 + 8 - LAMP[0])[None, :] / FIELD; y = (HORIZON - np.arange(192) - .5)[:, None] / FIELD
    d = np.array([np.cos(phi), 0, -np.sin(phi)])          # right, up, away from the viewer
    lamp = np.array([0, RISE, DIST]); ray = np.stack(np.broadcast_arrays(x, y, np.ones((1, 1))), -1); ray = ray / np.linalg.norm(ray, axis=-1, keepdims=True)
    best = np.zeros((192, COLS)); s = np.linspace(.02, 6, 220)
    for q in s:                                           # along the beam: how close does it come to the line of sight?
        p = lamp + d * q
        if p[2] < .03: break
        away = np.linalg.norm(np.cross(ray, p), axis=-1); w = .012 + q * .115
        best = np.maximum(best, np.clip(1.6 - 1.25 * (away / w) ** 2, 0, 1.4) / (1 + q * .22))
    glare = max(0, np.sin(phi)) ** 14                      # it looks at us
    r = np.hypot(x * FIELD, (y - RISE) * FIELD * .9); best = np.maximum(best, np.clip(1.5 - r / (8 + 460 * glare), 0, 1.4) if glare > .002 else 0)
    # the light on the water: which part of the sea lies in the direction of the beam?
    sea = np.arange(192)[:, None] > HORIZON + 1; depth = np.where(sea, .30 / np.maximum(-y, .004), 1); px = x * depth; pz = depth - DIST; a = np.arctan2(-pz, px); da = np.abs((a - phi + np.pi) % (2 * np.pi) - np.pi)
    far = np.hypot(px, pz); wob = .06 * np.sin(np.arange(192) * 1.9 + t * .33) + .05 * np.sin(np.arange(192) * .83 - t * .21); patch = np.clip(1.25 - ((da + wob[:, None]) / .30) ** 2, 0, 1.2) / (1 + far * .25)
    return np.where(sea, np.maximum(best, patch), best)


def spans(b):
    """for each line the stretch (first column, one after the last) that comes closest: at least two columns, or none"""
    on = b > ORDER[np.arange(192) % 4][:, None]; c = np.where(on, 1, -1) * (np.abs(b - ORDER[np.arange(192) % 4][:, None]) + .05); s = np.hstack([np.zeros((192, 1)), c.cumsum(1)]); out = np.zeros((192, 2), int); best = np.zeros(192)
    for i in range(COLS - 1):
        for j in range(i + 2, COLS + 1): v = s[:, j] - s[:, i]; m = v > best + 1e-9; best[m] = v[m]; out[m] = i, j
    out[:TOP] = 0; return out


TURN = 224                                               # frames for one turn, 4.5 s
def film(): return np.stack([spans(brightness(2 * np.pi * f / TURN + 2.2 * np.pi / 2, f * 2 * np.pi * 7 / TURN / .33 * .33)) for f in range(TURN)])
def show(a, b, span):
    c = np.arange(256)[None, :] // 16; return np.where((c >= span[:, :1]) & (c < span[:, 1:]), b, a)


if __name__ == '__main__':
    from PIL import Image; from paint import cells, dark, light
    A, L = cells(dark())[2], cells(light())[2]; F = film(); np.save('/tmp/zx/film.npy', F)
    pal = np.array([[(i >> 1 & 1), (i >> 2 & 1), i & 1] for i in range(8)]); pal = np.vstack([pal * 215, pal * 255]).astype(np.uint8)
    p = [pal[show(A, L, F[f])] for f in range(0, TURN, TURN // 16)][:16]; s = np.vstack([np.hstack(p[i:i + 4]) for i in range(0, 16, 4)]); Image.fromarray(s).resize((s.shape[1] * 3 // 2, s.shape[0] * 3 // 2), 0).save('/tmp/zx/beam.png'); Image.fromarray(np.hstack([pal[A], pal[L]])).resize((1536, 576), 0).save('/tmp/zx/two.png')
