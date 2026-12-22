"""prfwave.py: the wave tables of the Proof (src/proof.c fills them during the guillotine with the same integer maths; src/proofrows.asm reads them).
  VW[a][i]  vertical displacement in bytes (rows * 44) of a wave of amplitude a (0..15 rows), phase i of 256 (Bhaskara sine, integer)
  HW[a][i]  horizontal fine scroll 0..a of a wave of amplitude a (the raised sine, HW[a][i + 128] = a - HW[a][i]); HWH = HW << 4"""
GRP = 4                          # lines per copper entry
NG = 224 // GRP
STRIDE = 44                      # bytes of a plate row (352 pixels)


def _sq():
    """sin(pi x / 128) for x = 0..127 in Q15 (Bhaskara: 16 u / (5 N^2 - 4 u), u = x (N - x))"""
    out = []
    for x in range(128):
        u = x * (128 - x)
        den = 81920 - 4 * u
        out.append((16 * u * 32768 + den // 2) // den)
    return out


SQ = _sq()


def _mk():
    VW = [[0] * 256 for _ in range(16)]
    HW = [[0] * 256 for _ in range(16)]
    for a in range(16):
        for x in range(128):
            vm = (a * SQ[x] + 16384) >> 15
            VW[a][x] = vm * STRIDE
            VW[a][x + 128] = -vm * STRIDE
            HW[a][x] = (a * (32768 + SQ[x]) + 32768) >> 16
            HW[a][x + 128] = a - HW[a][x]
    return VW, HW


VW, HW = _mk()
