"""The two figures of CLASH: skeletons with inverse kinematics, drawn as silhouettes in three colours (0 black, 1 red, 2 cyan)."""
import numpy as np

W, H, S = 256, 192, 3                                   # drawn S times larger, then reduced by majority
YY, XX = np.mgrid[0:H * S, 0:W * S].astype(np.float32)
XX, YY = (XX + .5) / S, (YY + .5) / S
GROUND = 178.0


def v(x, y): return np.array([x, y], float)
def rot(a): return np.array([np.sin(a), -np.cos(a)])    # 0 points up, positive leans to the right
def mix(a, b, t): return a + (b - a) * t


class Shape:
    """A union of soft bones: distance field with a smooth minimum, so that joints do not look like sausages."""
    def __init__(self): self.d = np.full(XX.shape, 99., np.float32)

    def bone(self, a, b, ra, rb, k=3.0):
        lo = np.minimum(a - ra, b - rb) - 8; hi = np.maximum(a + ra, b + rb) + 8
        x0, x1 = (int(np.clip(c * S, 0, W * S)) for c in (lo[0], hi[0])); y0, y1 = (int(np.clip(c * S, 0, H * S)) for c in (lo[1], hi[1]))
        if x0 >= x1 or y0 >= y1: return self
        s = np.s_[y0:y1, x0:x1]; px, py = XX[s] - a[0], YY[s] - a[1]; bx, by = b - a; l = max(bx * bx + by * by, 1e-6)
        t = np.clip((px * bx + py * by) / l, 0, 1); d = np.hypot(px - t * bx, py - t * by) - (ra + (rb - ra) * t)
        e = self.d[s]; h = np.clip(k - np.abs(d - e), 0, None) / k
        self.d[s] = np.minimum(d, e) - h * h * k * .25
        return self

    def poly(self, pts):
        """a filled polygon, without softening"""
        pts = np.asarray(pts, float); ins = np.zeros(XX.shape, bool); n = len(pts)
        for i in range(n):
            (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
            if y1 == y2: continue
            c = (YY >= min(y1, y2)) & (YY < max(y1, y2)); ins ^= c & (XX < x1 + (YY - y1) * (x2 - x1) / (y2 - y1))
        self.d[ins] = np.minimum(self.d[ins], -1); return self

    @property
    def mask(self): return self.d < 0


def ik(a, target, l1, l2, bend):
    """two bones from a towards target; bend = +1 or -1 chooses the side of the elbow or knee"""
    d = target - a; r = np.clip(np.hypot(*d), abs(l1 - l2) + .5, l1 + l2 - .3); u = d / max(np.hypot(*d), 1e-6)
    c = (l1 * l1 + r * r - l2 * l2) / (2 * l1 * r); s = np.sqrt(max(0, 1 - c * c)) * bend
    e = a + l1 * v(u[0] * c - u[1] * s, u[0] * s + u[1] * c)
    return e, a + u * r


def spline(pts, n=10):
    p = np.asarray(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = p[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [p[-2]])


class Figure:
    """k: side it faces, +1 right. All lengths in dots."""
    def __init__(self, k, tall, dress): self.k, self.h, self.dress = k, tall, dress

    def pose(self, p):
        h, k = self.h, self.k; self.p = p; hip = v(p['x'], GROUND - h * (.50 if self.dress else .525) + p.get('dip', 0)); lean = p['lean'] * k
        self.hip = hip; self.waist = hip + rot(lean * .6) * h * .10; self.chest = self.waist + rot(lean) * h * .13; self.neck = self.chest + rot(lean + p.get('curl', 0) * k) * h * .10
        self.shoulder = self.chest + rot(lean) * h * .055
        self.head = self.neck + rot(lean + p['nod'] * k) * h * .085 + v(k * h * .012, 0)
        return self

    def back(self, t, inside=0.):
        """a point on the outline of the back: t = 0 hip, 1 shoulder"""
        c = mix(self.hip, self.shoulder, t); return c - v(self.k * (self.h * .075 - inside), 0)

    def body(self):
        s, h, k, p = Shape(), self.h, self.k, self.p
        if self.dress:
            s.bone(self.hip, self.waist, h * .066, h * .046).bone(self.waist, self.chest, h * .046, h * .060).bone(self.chest, self.shoulder, h * .060, h * .045)
        else:
            s.bone(self.hip, self.waist, h * .068, h * .064).bone(self.waist, self.chest, h * .064, h * .076).bone(self.chest, self.shoulder, h * .076, h * .058)
        s.bone(self.shoulder, self.neck, h * .040, h * .024, 5).bone(self.neck, self.head, h * .025, h * .028, 2)
        # the head: skull, face, a little nose
        n = lean = p['lean'] * k + p['nod'] * k; f = v(np.cos(n), np.sin(n)) * k; u = rot(n)
        s.bone(self.head + u * h * .012 - f * h * .010, self.head + u * h * .020 + f * h * .008, h * .053, h * .050, 3)
        s.bone(self.head - u * h * .018 + f * h * .012, self.head - u * h * .034 + f * h * .026, h * .034, h * .019, 3)
        s.bone(self.head - u * h * .004 + f * h * .050, self.head - u * h * .010 + f * h * .064, h * .012, h * .006, 2)
        if self.dress:                                  # hair: a knot at the back and a strand that follows late
            b = self.head - f * h * .052 + u * h * .020
            s.bone(b, b - f * h * .012, h * .030, h * .028, 3)
            q = [self.head - f * h * .040, self.neck - f * h * .036 + v(-p.get('hair', 0) * 2, 0), self.chest - f * h * .060 + v(-p.get('hair', 0) * 6, 4)]
            c = spline(q, 6)
            for i in range(len(c) - 1): r = h * mix(.026, .006, i / (len(c) - 1)); s.bone(c[i], c[i + 1], r, r * .9, 2)
        else:                                           # short hair, a collar
            s.bone(self.head - f * h * .034 + u * h * .036, self.head + f * h * .030 + u * h * .056, h * .034, h * .022, 3)
            s.bone(self.neck - f * h * .034, self.neck + f * h * .026, h * .020, h * .018, 3)
        self.legs(s); return s.mask

    def legs(self, s):
        h, k, p = self.h, self.k, self.p; l = h * .245
        for i, foot in enumerate((p['f1'], p['f2'])):
            up = foot[1]; ankle = v(foot[0], GROUND - h * .028 - up); hip = self.hip + v(k * h * (.012 if i else -.012), h * .02)
            knee, ankle = ik(hip, ankle, l, l, -k); toe = ankle + v(k * h * .066, h * .022 + min(up, 6) * .6)
            t = (.034, .024, .017) if self.dress else (.052, .038, .028)
            s.bone(hip, knee, h * t[0] * 1.15, h * t[1], 4).bone(knee, ankle, h * t[1], h * t[2], 2)
            s.bone(ankle - v(k * h * .014, -h * .012), toe, h * .017, h * .010, 3)
        if self.dress:                                  # the skirt hangs from the hip and swings behind the movement
            sw = p.get('swing', 0) * h * .10; low = GROUND - h * .17; a, b = self.hip - v(h * .062, h * .03), self.hip + v(h * .062, -h * .03)
            xs = [p['f1'][0], p['f2'][0]]; l0, r0 = min(xs) - h * .085, max(xs) + h * .085
            left = spline([a, v(mix(a[0], l0, .42) - h * .015 + sw * .3, mix(a[1], low, .40)), v(l0 + sw, low)], 8); right = spline([v(r0 + sw, low + h * .012), v(mix(b[0], r0, .42) + h * .015 + sw * .3, mix(b[1], low, .40)), b], 8)
            hem = [v(mix(l0, r0, t) + sw, low + h * (.012 * t + .016 * np.sin(np.pi * t) + .008 * np.sin(t * 9 + p.get('hem', 0)))) for t in np.linspace(.1, .9, 9)]
            s.poly([*left, *hem, *right])
        else:                                           # the coat ends above the knee
            sw = p.get('swing', 0) * h * .05; low = GROUND - h * .33; a, b = self.hip - v(h * .070, h * .06), self.hip + v(h * .070, -h * .06)
            s.poly([a, self.hip + v(-h * .080, h * .03), v(self.hip[0] - h * .092 + sw, low), v(self.hip[0] + h * .088 + sw, low + h * .008), self.hip + v(h * .078, h * .03), b])

    def arm(self, hand, bend, far=False):
        h, k = self.h, self.k; s = Shape(); a = self.shoulder + v(k * h * (.010 if far else -.004), h * .012); l = h * .155
        e, w = ik(a, hand, l, l * .95, bend); t = (.030, .023, .017) if self.dress else (.038, .031, .022)
        d = (w - e) / max(np.hypot(*(w - e)), 1e-6)
        s.bone(a, e, h * t[0], h * t[1], 3).bone(e, w, h * t[1], h * t[2], 3)
        s.bone(w, w + d * h * .030, h * .018, h * .014, 2)
        return s.mask


def reduce(layers):
    """layers from back to front, (mask, colour) -> 192 x 256 with 0, 1, 2 by majority"""
    c = np.zeros(XX.shape, np.uint8)
    for m, col in layers: c[m] = col
    n = np.stack([(c == i).reshape(H, S, W, S).sum((1, 3)) for i in range(3)]).astype(float); n[1:] += (n[1:] > 0) * .1
    return n.argmax(0).astype(np.uint8)
