"""The paintings -> gen/paint_NAME.bin: $8000-$C8C7 (bitmap, four colour maps, an empty one, the shared colours)"""
import os, sys, numpy as np
from PIL import Image, ImageEnhance
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import fli
from scipy import ndimage as ndi
G = os.path.join(H, '..', 'gen')


def skin(im):
    """where the chameleon is: the largest patch from yellow over green to cyan"""
    h, s, v = np.asarray(im.convert('HSV')).astype(int).transpose(2, 0, 1); m = (h > 26) & (h < 138) & (s > 60) & (v > 28); m[:, :2] = 0; m[:26, :50] = 0; foot = m.copy(); foot[:100] = foot[134:] = False; foot[:, :104] = foot[:, 146:] = False; m = ndi.binary_opening(m, np.ones((3, 3))); l, k = ndi.label(m)
    m = l == 1 + np.argmax(ndi.sum(m, l, range(1, k + 1))); m = ndi.binary_closing(np.pad(m, 6), np.ones((5, 3)))[6:-6, 6:-6] | foot; Image.fromarray(np.where(m[..., None], np.asarray(im), np.asarray(im) // 5).astype(np.uint8)).resize((640, 400), 0).save(f'{G}/skin.png'); return m


def make(n):
    im = Image.open(f'{H}/{n}_gpt.webp').convert('RGB'); w, h = im.size; t = 320 / 200
    if w / h > t: k = int(h * t); im = im.crop(((w - k) // 2, 0, (w + k) // 2, h))                          # the screen's shape
    else: k = int(w / t); im = im.crop((0, (h - k) // 2, w, (h + k) // 2))
    im = ImageEnhance.Color(im).enhance(1.2).resize((160, 200), Image.LANCZOS); sk = skin(im) if n == 'chameleon' else None; fli.convert(np.asarray(im).astype(float), n, 5., skin=sk)
    b = open(f'{G}/{n}.bin', 'rb').read(); c = open(f'{G}/{n}_c.bin', 'rb').read(); assert len(b) == 16384; open(f'{G}/paint_{n}.bin', 'wb').write(b + bytes(2048) + c)


if __name__ == '__main__':
    for n in sys.argv[1:] or ['entrance', 'chameleon', 'exit']: make(n)
