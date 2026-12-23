"""The cursor: 8 x 8 pixels, two eyes, two legs, in a 24 x 21 sprite. Rows 9-16 body, 17-20 legs, columns 8-15."""
import numpy as np
F = {}


def draw(name, eyes='c', legs='s', lean=0, sq=0, body=True):
    b = np.zeros((21, 24), bool)
    if body:
        h = 8 - sq + (2 if sq < 0 else 0) * 0; w = 8 + (2 if sq > 0 else -2 if sq < 0 else 0); x0 = 12 - w // 2; y1 = 17 + (max(0, sq)) * 1
        if legs is None: y1 = 17
        y0 = y1 - h
        for y in range(y0, y1):
            dx = int(round(lean * (y1 - 1 - y) / 7)); b[y, x0 + dx:x0 + w + dx] = True
        if eyes:
            ey = y0 + 2; ex = 10; dx = int(round(lean * 5 / 7))
            ox, oy, hh = dict(c=(0, 0, 3), l=(-1, 0, 3), r=(1, 0, 3), u=(0, -1, 3), d=(0, 1, 3), b=(0, 2, 1), w=(0, 0, 4), rr=(2, 0, 3), ll=(-2, 0, 3))[eyes]
            for e in (0, 3): b[ey + oy:ey + oy + hh, ex + e + ox + dx] = False
    L = dict(s=((9, 9, 9, 8), (14, 14, 14, 15)), a=((9, 8, 7, 7), (14, 14, 15, 15)), b=((10, 10, 10, 10), (13, 13, 13, 13)), c=((10, 11, 11, 12), (13, 12, 12, 11)),
             j=((8, 7, 7, None), (15, 16, 16, None)), f=((9, 9, 9, 9), (14, 14, 14, 14)), q=((8, 7, None, None), (15, 16, None, None)), p=((8, 7, 6, 5), (12, 11, 10, 10)), pl=((15, 16, 17, 18), (11, 12, 13, 13)))
    if legs:
        for leg in L[legs]:
            for k, x in enumerate(leg):
                y = 17 + k + (max(0, sq) if legs == 'q' else 0)
                if x is not None and y < 21: b[y, x] = True
    F[name] = b


draw('block', None, None); draw('none', body=False, legs=None)
draw('open', 'c', None); draw('shut', 'b', None); draw('openl', 'l', None); draw('openr', 'r', None)
for n, e in dict(c='c', l='l', r='r', u='u', d='d', b='b', w='w').items(): draw('s' + n, e)
for i, l in enumerate('abcb'): draw(f'r{i}', 'r', l); draw(f'l{i}', 'l', l)
draw('jump', 'u', 'j'); draw('fall', 'd', 'f'); draw('squash', 'b', 'q', sq=2); draw('push0', 'r', 'p', lean=2); draw('push1', 'b', 'p', lean=3); draw('fallw', 'w', 'f')
draw('wave0', 'u', 's'); F['wave0'][8:11, 17] = True; draw('wave1', 'u', 's'); F['wave1'][7:10, 18] = True; F['wave1'][10, 17] = True
NAMES = list(F)
ANIM = dict(blink=(8, 'block', 'none'), block=(8, 'block'), wake=(6, 'shut', 'open', 'open', 'shut', 'open', 'openl', 'openl', 'openr', 'openr', 'open'), open=(8, 'open'),
            stand=(9, 'sc', 'sc', 'sc', 'sc', 'sc', 'sc', 'sb', 'sc', 'sc', 'sc', 'sc', 'sc'), lookl=(9, 'sl', 'sl', 'sl', 'sb', 'sl'), lookr=(9, 'sr', 'sr', 'sr', 'sr', 'sb'), lookd=(9, 'sd', 'sd', 'sd', 'sb'),
            looku=(9, 'su', 'su', 'su', 'su', 'su', 'su', 'sb'), wide=(9, 'sw'), walkr=(4, 'r0', 'r1', 'r2', 'r3'), walkl=(4, 'l0', 'l1', 'l2', 'l3'), jump=(9, 'jump'), fall=(9, 'fall'), fallw=(9, 'fallw'),
            squash=(9, 'squash'), push=(6, 'push0', 'push1'), wave=(7, 'wave0', 'wave1'), shut=(9, 'sb'), eyes=(9, 'sc'))
if __name__ == '__main__':
    from PIL import Image
    im = np.zeros((23 * 3, 25 * 12), np.uint8)
    for i, n in enumerate(NAMES): im[i // 12 * 23:i // 12 * 23 + 21, i % 12 * 25:i % 12 * 25 + 24] = F[n] * 200 + 40
    Image.fromarray(im).resize((1200, 276), 0).save('figure_preview.png')
