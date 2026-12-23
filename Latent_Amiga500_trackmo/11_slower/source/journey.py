"""The journey: eye > galaxy in its pupil > floating island > glass, one zoom about one point.
view(z, w, h): the picture at z island pixels per pixel, centred on the zoom's centre"""
import os, cv2, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'art/agy/')
C = np.array([625., 373.])                                 # the centre, in pixels of the island picture
# scale and place of the island picture in each one (tools/align.py); measured, residual .26 to .7 px
L = {'eye': (.3379, 413.2, 287.8), 'galaxy': (.4188, 364.7, 254.5), 'mirror2': (1., 0., 0.), 'facet': (1 / .4808, -325 / .4808, -172.9 / .4808)}
IM = {k: cv2.imread(D + ('../facet.png' if k == 'facet' else k + '.jpg'))[:, :, ::-1].astype(np.float32) for k in L}
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def layer(k, X, Y):                                        # samples of a picture at island coordinates; averaged to the density asked for
    s, tx, ty = L[k]; im = IM[k]; d = (X[0, 1] - X[0, 0]) * s; q = max(1., d)
    if q > 1: im = cv2.GaussianBlur(im, (0, 0), .45 * q)
    return cv2.remap(im, (X * s + tx).astype(np.float32), (Y * s + ty).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def view(z, w, h, ss=2):
    x = ((np.arange(w * ss) + .5) / ss - w / 2) * z + C[0] - .5; y = ((np.arange(h * ss) + .5) / ss - h / 2) * z + C[1] - .5
    X, Y = np.meshgrid(x, y); o = layer('eye', X, Y)
    ex, ey = X * L['eye'][0] + L['eye'][1], Y * L['eye'][0] + L['eye'][2]                                               # in eye pixels: the pupil is a circle
    r = np.hypot(ex - 624, ey - 416); a = 1 - smooth(168, 206, r); o += (layer('galaxy', X, Y) * GAIN - o) * a[..., None]
    r = np.hypot((X - 625) / 640, (Y - 470) / 420); a = 1 - smooth(.86, 1.12, r); o += (layer('mirror2', X, Y) - o) * a[..., None]
    r = np.maximum(abs(X - 625) / 300, abs(Y - 373) / 200); a = 1 - smooth(.62, .97, r); o += (layer('facet', X, Y) - o) * a[..., None]
    return cv2.resize(np.clip(o, 0, 255), (w, h), interpolation=cv2.INTER_AREA)
GAIN = 1.25
for k, g in (('galaxy', .9), ('mirror2', .72), ('facet', .74)):                                                   # shadows lifted: an Amiga on a monitor is dark
    m = 255 * (IM[k] / 255) ** g; l = m.mean(2, keepdims=True); IM[k] = np.clip(l + (m - l) * 1.25, 0, 255)
if __name__ == '__main__':
    from PIL import Image
    W = Image.new('RGB', (4 * 432, 2 * 256)); R = 2 ** (1 / 3)
    for i in range(8): W.paste(Image.fromarray(view(1.355 * R ** (7 - i) * 1.25, 432, 256).astype(np.uint8)), (i % 4 * 432, i // 4 * 256))
    W.save(os.path.join(D, '../../../check/journey.png')); print('outermost', 1.355 * R ** 7 * 1.25 * .3379 * 432, 'eye pixels wide')
