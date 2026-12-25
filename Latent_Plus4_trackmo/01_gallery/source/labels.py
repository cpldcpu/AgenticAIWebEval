"""The wall labels -> gen/label_NAME.bin, an image of $0400-$0DDF: characters, colours, text. A title and one line (credits: two), nothing else."""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/art')
CARD, ROWS = 4, 8                                                         # first row, rows: as in res.s
T, S = (ImageFont.truetype(os.environ.get('FONT', 'C:/Windows/Fonts/georgia.ttf'), n) for n in (int(os.environ.get('TS', 36)), 15))
LABELS = {
 'ENT': ('Gallery', 'A museum at night'),
 'DRUM': ('Frieze', 'Marble, without an end'),
 'FLIP': ('Portrait', 'Two sitters, one canvas'),
 'MIRR': ('Bust', 'Bronze on black water'),
 'DOTS': ('Points', '764 of them'),
 'WIRE': ('Wire', 'Twenty triangles'),
 'FILL': ('Planes', 'A twisted bar'),
 'TEX': ('Pattern', 'Only the paint moves'),
 'TWIST': ('Column', 'Ivory and lapis'),
 'PAINT': ('Chameleon', 'The model does not keep still'),
 'FLOOR': ('Mosaic', 'Seen from above'),
 'EXIT': ('Exit', 'One of the frames is empty'),
 'CODE': ('Claude Opus 5.6', 'Code and music'),
 'ART': ('GPT Image', 'Paintings'),
 'THANKS': ('Thanks', 'cc65, Exomizer, plus4emu, yapeSDL, VICE'),
 'CLOSED': ('Closed', 'Latent, 2026'),
}
TITLE = [0x71, 0x71, 0x71, 0x61, 0x51]; SUB = 0x58                        # luminance and hue: the light comes from above


def draw(t, s, dt, ds, dy):
    im = Image.new('1', (320, ROWS * 8), 0); d = ImageDraw.Draw(im); d.fontmode = '1'
    for x, y, f, k in ((t, 32 - dy, T, dt), (s, 58, S, ds)): w = d.textlength(x, font=f); assert w < 312, x; d.text((int(160 - w / 2) + k, y), x, font=f, fill=1, anchor='ls')
    return im


def count(im):                                                             # different characters, one that is another's negative not counted
    a = np.packbits(np.array(im).reshape(ROWS, 8, 40, 8), axis=3)[..., 0].transpose(0, 2, 1).reshape(-1, 8); a = np.where(a[:, :1] > 127, 255 - a, a); return len(np.unique(a, axis=0))


def make(name):                                                            # shifted by up to four pixels so that few characters are needed
    t, s = LABELS[name]; q = [min(range(-4, 5), key=lambda k: (max(count(draw(*((t, '') if i == 0 else ('', s)), k, k, 0)), 60), abs(k))) for i in (0, 1)]; im = draw(t, s, *q, 0)
    a = np.array(im).astype(np.uint8); chars = {bytes(8): 0}; M = np.zeros(0xDE0 - 0x400, np.uint8)
    for r in range(ROWS):
        for c in range(40):
            b = bytes(np.packbits(a[r * 8:r * 8 + 8, c * 8:c * 8 + 8], axis=1).ravel()); inv = bytes(255 - x for x in b); o = (CARD + r) * 40 + c
            if b in chars: k = chars[b]
            elif inv in chars: k = chars[inv] + 128
            else: k = chars[b] = len(chars)
            M[0x800 + o] = k; M[0x400 + o] = TITLE[r] if r < 5 else SUB
    assert len(chars) <= 128, (name, len(chars))
    for b, k in chars.items(): M[k * 8:k * 8 + 8] = list(b)
    M.tofile(f'{G}/label_{name}.bin'); return a, len(chars)


if __name__ == '__main__':
    v = [make(n) for n in LABELS]; print('labels:', ' '.join(f'{n} {k}' for n, (_, k) in zip(LABELS, v)))
    if len(sys.argv) > 1: a = np.vstack([a for a, _ in v]) * 255; h = len(a) // 2; Image.fromarray(np.hstack([a[:h], a[h:]])).resize((1920, h * 3), 0).save(sys.argv[1])
