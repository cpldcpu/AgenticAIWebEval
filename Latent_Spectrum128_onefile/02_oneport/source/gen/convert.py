"""Writes what the player needs: loading.scr (the dark picture, it stays on the screen), light.scr, and the film of the beam as one byte per line."""
import numpy as np, os
import beam, paint
here = os.path.dirname(os.path.abspath(__file__)) + '/../src/'; TOP, LINES = beam.TOP, beam.LINES
def scr(img):
    b, a, out, lost = paint.cells(img); s = bytearray(6912); p = np.packbits(b, axis=1)
    for y in range(192): q = (y & 0xC0) << 5 | (y & 7) << 8 | (y & 0x38) << 2; s[q:q + 32] = p[y].tobytes()
    s[6144:] = a.tobytes(); return bytes(s), out
def main():
    d, A = scr(paint.dark()); l, L = scr(paint.light()); open(here + 'loading.scr', 'wb').write(d); open(here + 'light.scr', 'wb').write(l); assert (A[:TOP] == A[:TOP]).all()
    kinds = [(0, 0)] + [(i, j) for i in range(15) for j in range(i + 2, 17)]; num = {k: n for n, k in enumerate(kinds)}; F = beam.film()
    code = np.array([[num[tuple(int(q) for q in s)] for s in f[TOP:TOP + LINES]] + [255] for f in F], np.uint8); per = 16384 // (LINES + 1); banks = [0, 1, 3, 4, 6]; w = ['; written by gen/convert.py', f'TOP EQU {TOP}', f'LINES EQU {LINES}', f'FRAMES EQU {len(F)}', f'PER EQU {per}', ' MACRO LINEROUTINES'] + [f' LINEROUTINE {n},{i},{j}' for n, (i, j) in enumerate(kinds)] + [' ENDM', ' MACRO FILM', ' SLOT 3']
    for k in range(0, len(F), per): open(here + f'film{k // per}.bin', 'wb').write(code[k:k + per].tobytes()); w += [f' PAGE {banks[k // per]}', ' ORG $C000', f' INCBIN "film{k // per}.bin"']
    open(here + 'data.inc', 'w').write('\n'.join(w + [' ENDM', '']))
    np.savez_compressed('/tmp/oneport_want.npz', pics=np.stack([beam.show(A, L, f) for f in F])); print(len(kinds), 'line routines,', code.size, 'bytes of film,', len(F), 'frames')
if __name__ == '__main__': main()
