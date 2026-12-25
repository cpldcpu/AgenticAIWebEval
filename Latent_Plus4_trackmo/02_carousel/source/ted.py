"""The TED's colours, as our capture tool shows them: number = luminance * 16 + hue"""
import math
import numpy as np
_Y = [2.00, 2.42, 2.60, 2.70, 2.90, 3.35, 3.75, 4.10, 4.80]
_PH = [0, 0, 103, 283, 53, 240, 347, 167, 130, 148, 195, 83, 265, 323, 3, 213]


def rgb(c):
    h, l = c & 15, (c >> 4) & 7
    y = (_Y[l + 1 if h else 0] - 2.0) * (0.956 - 0.033) / 2.8 + 0.033
    u = v = 0.0
    if h > 1:
        u, v = 0.19 * math.cos(math.radians(_PH[h])), 0.19 * math.sin(math.radians(_PH[h]))
    return [min(255, max(0, round(255 * k))) for k in (y + v / 0.877, y - u * 0.114 / (0.492 * 0.587) - v * 0.299 / (0.877 * 0.587), y + u / 0.492)]


PAL = np.array([rgb(i) for i in range(128)], np.uint8)
LUM = np.array([(_Y[l + 1] - 2.0) / 2.8 for l in range(8)])          # brightness of the eight luminances, 0..1
