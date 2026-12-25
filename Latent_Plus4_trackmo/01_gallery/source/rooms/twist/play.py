"""The plan: which angle, texture row, place and colour each line has in frame t. The 6502 does the same with the same tables."""
import numpy as np
N = 152; NA, NV = 50, 16; i = np.arange
T1 = np.round(200 * np.sin(2 * np.pi * i(256) / 256)).astype(int); T1 = np.concatenate([T1, T1])   # twist: two of these against each other, 256 = a quarter turn
n = i(2048); sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
env = sm((n - 300) / 500)
SX = np.round(60 + env * 56 * np.sin(2 * np.pi * (n / 190 + .55 * np.sin(2 * np.pi * n / 1024)))).astype(int)      # place of the bar's left edge, one value per line
VT = np.round(i(256) + 9 * np.sin(2 * np.pi * i(256) / 128)).astype(int)
HUES = [2, 13, 5, 4]; LUMS = np.round(2.9 + 1.1 * np.cos((i(256) / 256 - .33) * 2 * np.pi)).astype(int)
C0 = 7 * 16 + 8; C1 = 4 * 16 + 8
def fold(v): f = v & 31; return np.where(f > 15, 31 - f, f)
def plan(t):
    y = i(N); a = (T1[y + (t * 2 & 255)] + T1[y + (t * 3 + 128 & 255)] + t * 2) & 255
    m = 2 * t + y - (N - 2); x = np.where(m < 0, SX[0], SX[m & 2047]); v = VT[(y + t) & 127]
    return a * NA >> 8, fold(v), x, LUMS[a] * 16 + np.array(HUES)[(v >> 5) & 3]
def codes(L, t):
    a, f, x, c = plan(t); im = np.zeros((N, 320), np.uint8)
    for y in range(N): im[y, x[y]:x[y] + 192] = np.repeat(np.array([0, C0, C1, c[y]], np.uint8)[L[a[y], f[y]]], 2)
    return im
