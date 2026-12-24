"""The two figures of CLASH: skeletons with inverse kinematics, drawn as silhouettes. Everything is in dots of the stage; a camera (centre x, centre y,
zoom) maps the stage to the screen, so that close-ups and wide shots use the same figures."""
import numpy as np

W, H, S = 256, 192, 3                                   # drawn S times larger, then reduced by majority
YY, XX = np.mgrid[0:H * S, 0:W * S].astype(np.float32)
XX, YY = (XX + .5) / S, (YY + .5) / S
GROUND = 160.0


def v(x, y): return np.array([x, y], float)
def rot(a): return np.array([np.sin(a), -np.cos(a)])    # 0 points up, positive leans to the right
def mix(a, b, t): return a + (b - a) * t


class Camera:
    x, y, zoom = 128., 96., 1.
def camera(x=128., y=96., zoom=1.): Camera.x, Camera.y, Camera.zoom = x, y, zoom
def screen(p): return (np.asarray(p, float) - (Camera.x, Camera.y)) * Camera.zoom + (128., 96.)


class Shape:
    """A union of soft bones: distance field with a smooth minimum, so that joints do not look like sausages."""
    def __init__(self): self.d = np.full(XX.shape, 99., np.float32)

    def bone(self, a, b, ra, rb, k=3.0):
        z = Camera.zoom; a, b, ra, rb, k = screen(a), screen(b), max(ra * z, .55), max(rb * z, .55), max(k * z, .3)
        m = max(ra, rb) + k + 2; lo = np.minimum(a, b) - m; hi = np.maximum(a, b) + m
        x0, x1 = (int(np.clip(c * S, 0, W * S)) for c in (lo[0], hi[0])); y0, y1 = (int(np.clip(c * S, 0, H * S)) for c in (lo[1], hi[1]))
        if x0 >= x1 or y0 >= y1: return self
        s = np.s_[y0:y1, x0:x1]; px, py = XX[s] - a[0], YY[s] - a[1]; bx, by = b - a; l = max(bx * bx + by * by, 1e-6)
        t = np.clip((px * bx + py * by) / l, 0, 1); d = np.hypot(px - t * bx, py - t * by) - (ra + (rb - ra) * t)
        e = self.d[s]; h = np.clip(k - np.abs(d - e), 0, None) / k
        self.d[s] = np.minimum(d, e) - h * h * k * .25
        return self

    def poly(self, pts):
        """a filled polygon, without softening"""
        pts = screen(pts); n = len(pts); lo, hi = pts.min(0), pts.max(0)
        x0, x1 = (int(np.clip(c * S, 0, W * S)) for c in (lo[0] - 1, hi[0] + 1)); y0, y1 = (int(np.clip(c * S, 0, H * S)) for c in (lo[1] - 1, hi[1] + 1))
        if x0 >= x1 or y0 >= y1: return self
        s = np.s_[y0:y1, x0:x1]; px, py = XX[s], YY[s]; ins = np.zeros(px.shape, int)
        for i in range(n):                               # winding number: a polygon that crosses itself has no holes
            (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
            if ya == yb: continue
            c = (py >= min(ya, yb)) & (py < max(ya, yb)) & (px < xa + (py - ya) * (xb - xa) / (yb - ya)); ins += np.where(c, 1 if yb > ya else -1, 0)
        self.d[s][ins != 0] = np.minimum(self.d[s][ins != 0], -1); return self

    @property
    def mask(self): return self.d < 0


def ik(a, target, l1, l2, bend):
    """two bones from a towards target; the sign of bend chooses the side of the elbow or knee, a value between -1 and 1 foreshortens it"""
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
    """The pose p: x, dip (hip lower), lean, nod, curl, k (the side it faces: +1 right, -1 left, 0 the viewer), f1 and f2 (x, height of a foot),
    swing, hair, hem, flare."""
    def __init__(self, tall, dress): self.h, self.dress = tall, dress

    def pose(self, p):
        h = self.h; self.p = p; self.k = k = p['k']; self.wide = np.sqrt(max(0, 1 - k * k)); self.sign = 1 if k >= 0 else -1
        hip = v(p['x'], GROUND - h * (.50 if self.dress else .525) + p.get('dip', 0)); lean = p['lean'] * k + p.get('tilt', 0); self.lean = lean
        self.hip = hip; self.waist = hip + rot(lean * .7) * h * .10; self.chest = self.waist + rot(lean) * h * .13; self.neck = self.chest + rot(lean + p.get('curl', 0) * k) * h * .10
        self.shoulder = self.chest + rot(lean) * h * .055
        self.head = self.neck + rot(lean + p['nod'] * k) * h * .085 + v(k * h * .012, 0)
        l = h * .245; self.leg = []
        for i, foot in enumerate((p['f1'], p['f2'])):
            ankle = v(foot[0], GROUND - h * .028 - foot[1]); top = self.hip + v(h * (.012 if i else -.012) * k + (.045 if i else -.045) * h * self.wide, h * .02)
            knee, ankle = ik(top, ankle, l, l, -k); self.leg.append((top, knee, ankle, foot[1]))
        return self

    def back(self, t, inside=0.):
        """a point on the outline of the back: t = 0 hip, 1 shoulder"""
        c = mix(self.hip, self.shoulder, t); n = rot(self.lean + np.pi / 2); return c - n * self.sign * (self.h * .075 - inside)

    def at(self, x, y):
        """a point relative to the shoulder, in heights: x to the front, y up"""
        return self.shoulder + v(self.k * x, -y) * self.h

    def body(self):
        s, h, k, p, w = Shape(), self.h, self.k, self.p, self.wide; side = v(1, 0) * h * w
        if self.dress:
            s.bone(self.hip, self.waist, h * (.066 + .012 * w), h * .046).bone(self.waist, self.chest, h * .046, h * (.060 + .008 * w)).bone(self.chest, self.shoulder, h * (.060 + .008 * w), h * .045)
            s.bone(self.shoulder - side * .062, self.shoulder + side * .062, h * .036, h * .036, 4)
        else:
            s.bone(self.hip, self.waist, h * (.068 + .01 * w), h * (.064 + .012 * w)).bone(self.waist, self.chest, h * (.064 + .012 * w), h * (.076 + .02 * w)).bone(self.chest, self.shoulder, h * (.076 + .02 * w), h * .058)
            s.bone(self.shoulder - side * .088, self.shoulder + side * .088, h * .046, h * .046, 4)
        s.bone(self.shoulder, self.neck, h * .040, h * .024, 5).bone(self.neck, self.head, h * .025, h * .028, 2)
        # the head: skull, face, a little nose; u is up along the head, f to the front of the face, shorter when it turns to the viewer
        n = p['lean'] * k + p.get('tilt', 0) + p['nod'] * k; u = rot(n); f = v(-u[1], u[0]) * k
        s.bone(self.head + u * h * .012 - f * h * .010, self.head + u * h * .020 + f * h * .008, h * .053, h * .050, 3)
        s.bone(self.head - u * h * .018 + f * h * .012, self.head - u * h * .034 + f * h * .026, h * .034, h * .019, 3)
        s.bone(self.head - u * h * .004 + f * h * .050, self.head - u * h * .010 + f * h * .064, h * .012, h * .006, 2)
        if self.dress:                                  # hair: a knot at the back and a strand that follows late
            b = self.head - f * h * .052 + u * h * (.020 + .035 * w); g = v(0, 1)
            s.bone(b, b - f * h * .012, h * .030, h * .028, 3)
            hang = p.get('hair', 0); back = -f; q = [self.head - f * h * .040, self.head - f * h * .066 - u * h * .06 + g * h * .02 - v(hang * 3, 0), self.head - f * h * .08 - u * h * .10 + g * h * .09 - v(hang * 9, 0)]
            c = spline(q, 6)
            for i in range(len(c) - 1): r = h * mix(.026, .006, i / (len(c) - 1)); s.bone(c[i], c[i + 1], r, r * .9, 2)
        else:                                           # short hair, a collar
            s.bone(self.head - f * h * .034 + u * h * .036, self.head + f * h * .030 + u * h * .056, h * .034, h * .022, 3)
            s.bone(self.neck - f * h * .034, self.neck + f * h * .026, h * .020, h * .018, 3)
        self.legs(s); return s.mask

    def legs(self, s):
        h, k, p, w = self.h, self.k, self.p, self.wide
        for i, (top, knee, ankle, up) in enumerate(self.leg):
            d = ankle - knee; d = d / max(np.hypot(*d), 1e-6); front = v(k + (.35 if i else -.35) * w, 0); point = np.clip(up / 14, 0, 1)
            flat = front * h * .066 + v(0, h * .022); toe = ankle + mix(flat, d * h * .062 + front * h * .030, point); t = (.034, .024, .017) if self.dress else (.052, .038, .028)
            s.bone(top, knee, h * t[0] * 1.15, h * t[1], 4).bone(knee, ankle, h * t[1], h * t[2], 2)
            heel = ankle - mix(front * h * .014 - v(0, h * .012), v(0, 0), point)
            s.bone(heel, toe, h * .017, h * .010, 3)
            if self.dress and up < 6: s.bone(heel - front * h * .010, heel - front * h * .012 + v(0, h * .012), h * .007, h * .006, 1)
        sw = p.get('swing', 0) * h; across = rot(self.lean * .7 + np.pi / 2)
        if self.dress:                                  # the skirt reaches from the hip to the middle of the lower leg and swings behind the movement
            hem = [mix(kn, an, .42) for _, kn, an, _ in self.leg]; left, right = sorted(hem, key=lambda q: q[0]); fl = h * (.078 + p.get('flare', 0)); up_ = p.get('flare', 0) * h * .35
            a, b = self.hip - across * h * .062 + rot(self.lean * .7) * h * .03, self.hip + across * h * .062 + rot(self.lean * .7) * h * .03
            l0, r0 = left + v(-fl + sw * .10, -up_), right + v(fl + sw * .10, -up_)
            wl = v(mix(a[0], l0[0], .42) - h * .015 + sw * .03, mix(a[1], l0[1], .40)); wr = v(mix(b[0], r0[0], .42) + h * .015 + sw * .03, mix(b[1], r0[1], .40))
            ls, rs = spline([a, wl, l0], 8), spline([r0, wr, b], 8)
            low = [mix(l0, r0, t) + v(0, h * (.020 * np.sin(np.pi * t) + .008 * np.sin(t * 9 + p.get('hem', 0)))) for t in np.linspace(.1, .9, 9)]
            s.poly([*ls, *low, *rs])
            for top, kn, an, up in self.leg: s.bone(top, kn, h * .062, h * .050, 4).bone(kn, mix(kn, an, .36), h * .050, h * .045, 3)
        else:                                           # the coat ends above the knee
            c = self.hip; dn = -rot(self.lean * .5); sx = v(sw * .05, 0); r = .012 * w
            s.poly([c - across * h * (.070 + r) - dn * h * .06, c - across * h * (.080 + r) + dn * h * .03, c - across * h * (.092 + r) + dn * h * .20 + sx, c + across * h * (.088 + r) + dn * h * .205 + sx,
                    c + across * h * (.078 + r) + dn * h * .03, c + across * h * (.070 + r) - dn * h * .06])

    def arm(self, hand, bend, far=False):
        h, k, w = self.h, self.k, self.wide; s = Shape(); a = self.shoulder + v(k * h * (.010 if far else -.004) + (-.075 if far else .075) * h * w * self.sign, h * .012); l = h * .155
        e, q = ik(a, hand, l, l * .95, bend); t = (.030, .023, .017) if self.dress else (.038, .031, .022)
        d = (q - e) / max(np.hypot(*(q - e)), 1e-6)
        s.bone(a, e, h * t[0], h * t[1], 3).bone(e, q, h * t[1], h * t[2], 3)
        s.bone(q, q + d * h * .030, h * .018, h * .014, 2)
        return s.mask


def reduce(layers, colours=4):
    """layers from back to front, (mask, colour) -> 192 x 256 with 0 black, 1 red, 2 cyan, 3 white by majority"""
    c = np.zeros(XX.shape, np.uint8)
    for m, col in layers: c[m] = col
    n = np.stack([(c == i).reshape(H, S, W, S).sum((1, 3)) for i in range(colours)]).astype(np.uint8); reduce.count = n
    n = n * 10; n[1:] += n[1:] > 0
    return n.argmax(0).astype(np.uint8)
