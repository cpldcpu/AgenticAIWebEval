"""Generate the three pairs of scanline atlases, signature and PSG score."""
from pathlib import Path
import math
import struct
import numpy as np

out = Path(__file__).resolve().parents[1] / 'src'
x = np.arange(320)
u = (x - 159.5) / 160
pi = math.pi
sin, cos = np.sin, np.cos

def pack(score, dye, n):
    ink = np.zeros(320, dtype=np.uint8)
    lit = np.argsort(score, kind='stable')[-n:]
    ink[lit] = 1 + (dye[lit] > 0).astype(np.uint8)
    assert np.count_nonzero(ink) == n
    return np.packbits(np.array([ink == 1, ink == 2]).reshape(2,20,16).transpose(1,0,2)).tobytes()

def weave(kind, i, n):
    p = (i%64)*pi/32
    if kind == 0:
        q = 6*pi*u + 2.7*sin(p + 3*u)
        a = q + 1.8*cos(2*p - 4*u)
        dye = sin(a) + .47*cos(3*q - p)
        light = cos(a) + .4*cos(2*q + p)
    elif kind == 1:
        a = 4*pi*u + p
        b = 4*pi*u - p
        dye = cos(a) * cos(b) + .28*sin(3*a + b)
        light = sin(2*a) + cos(2*b) + .5*sin(a+b)
    else:
        a = 7*pi*u*u + p + 2*sin(p + 4*u)
        dye = cos(a) + .38*sin(2*p - 8*u)
        light = cos(2*a - p) + .45*sin(4*a)
    # Dither across the warp. A fixed rank cut guarantees occupancy even
    # at the extrema of the waves. No two colour masks can overlap.
    grain = cos(pi*(x+i//64)) * (1.22 + .24*cos(p+u*5)) + .43*sin(2.4*x + 2*p)
    return pack(light + grain, dye, n)

font = dict(S='0f10100e01011e', E='1f10101e10101f', L='1010101010101f',
            V='11111111110a04', A='0e11111f111111', G='0f10101711110f')
def title(y):
    bits = ''.join(f'{bytes.fromhex(font[c])[y//8]:05b}0' for c in 'SELVAGE')
    mask = np.array(list(bits[:-1])) == '1'
    glyph = np.pad(np.repeat(mask, 7), (16,17))
    rank = 4*glyph + cos(pi*(x+y)) + .3*sin(1.7*x+y)
    return pack(rank, np.where(glyph, -1, 1), 170 if (y+68)%3 == 2 else 171)

with (out/'cloth.bin').open('wb') as f:
    for kind in range(3):
        for n in (171,170):
            for i in range(128):
                f.write(weave(kind,i,n))
    for y in range(56):
        f.write(title(y))

def period(note):
    return round(2005312.5 / (16*440*2**((note-69)/12)))

# One step = 5 frames. A short motif changes register, ending and rhythm.
roots = [38,38,34,36,31,34,41,36]
mel = [12,19,14,15,22,19,10,14,12,7,10,14,15,19,17,14]
with (out/'score.bin').open('wb') as f:
    for bar in range(64):
        part = bar//8
        root = roots[bar%8]
        third = 3 if bar%8 in [0,1,4] else 4
        for s in range(16):
            degree = mel[(s//2+8*(bar%2)+part*2)%16]
            lead = root+12+degree+(12 if part in (3,6) and s>=8 else 0)
            bass = root + (12 if s in (3,7,10,14) else 0)
            arp = root+12+[0,7,third,12,7,third][(s+bar)%6]
            # Three voice gates and short noise accents on the middle voice.
            gate = int(s%4 in (0,1,3) and part not in (0,4))
            gate |= 2*int(part in (2,3,5,6) or s%4==2)
            gate |= 4*int(s%2==0 or (s in (5,13) and part in (3,6)))
            if part in (1,2,3,5,6) and s in (4,12,15):
                gate |= 8
            f.write(struct.pack('>HHHBB',period(bass),period(arp),period(lead),gate,5 if s==15 else 19))

with (out/'waves.bin').open('wb') as f:
    for amp in (24,9):
        for i in range(256+192*5):
            f.write(struct.pack('>h',round(amp*sin(i*pi/128))*4))

with (out/'tension.bin').open('wb') as f:
    for i in range(512):
        f.write(struct.pack('>h',round(156*sin(i*pi/256)+46*sin(3*i*pi/256))))
