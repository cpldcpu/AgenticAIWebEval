"""ONE TAKE: the timetable and the path of the light through the whole show. Everything else reads it from here.
Times are fields (50 a second); a bar is 96."""
import numpy as np
from scipy.interpolate import PchipInterpolator
BAR = 96
T_WALL, T_SMOKE, T_ROOM, T_CRED, T_DESK, T_END = [b * BAR for b in (0, 18, 28, 41, 55, 69)]
WALLH, CREDH = 592, 512
BLOW = 1584                                     # the breath that puts the lamp out
E = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(np.clip((t - a) / (b - a), 0, 1))
def cam_wall(t): return 150 * E(640, 830, t) + 186 * E(960, 1190, t)
def cam_cred(t): return 256 * np.clip((t - 150) / 900, 0, 1)**1.0 * 1.0 if np.isscalar(t) else 256 * np.clip((t - 150) / 900, 0, 1)
MOUTH = (160, 166)                              # on the screen
# (field in the show, x, y) on the screen
KEYS = [(-8, 14, 214), (60, 60, 186), (110, 92, 150), (200, 160, 60), (300, 262, 82), (390, 232, 190), (500, 96, 176), (590, 60, 84), (690, 170, 66), (790, 250, 122), (880, 160, 176),
        (980, 74, 118), (1080, 160, 70), (1170, 262, 120), (1270, 216, 214), (1370, 96, 196), (1450, 92, 110), (1520, 160, 150), (1550, 160, 166), (1590, 160, 170),
        (1640, 163, 196), (1690, 160, 243), (1728, 160, 244)]
KEYS += [(T_ROOM - 60, 160, 244), (T_ROOM + 40, 214, 200), (T_ROOM + 130, 262, 90), (T_ROOM + 250, 160, 40), (T_ROOM + 370, 54, 84), (T_ROOM + 520, 120, 176), (T_ROOM + 660, 250, 150),
         (T_ROOM + 800, 190, 60), (T_ROOM + 930, 70, 60), (T_ROOM + 1060, 60, 150), (T_ROOM + 1170, 160, 128), (T_ROOM + 1248, 160, 128)]
KEYS += [(T_CRED + 90, 160, 60), (T_CRED + 210, 250, 120), (T_CRED + 340, 170, 190), (T_CRED + 470, 70, 130), (T_CRED + 600, 160, 70), (T_CRED + 730, 252, 130), (T_CRED + 860, 160, 188),
         (T_CRED + 990, 66, 120), (T_CRED + 1110, 160, 90), (T_CRED + 1230, 200, 206), (T_CRED + 1344, 160, 200)]
LED = (247, 219)
KEYS += [(T_DESK + 100, 60, 120), (T_DESK + 260, 90, 40), (T_DESK + 420, 240, 60), (T_DESK + 560, 276, 150), (T_DESK + 680, LED[0], LED[1] - 20), (T_DESK + 720, *LED), (T_DESK + 850, *LED), (T_DESK + 900, 200, 150),
         (T_DESK + 930, 160, 122), (T_DESK + 960, 160, 122), (T_END - 120, 160, 122), (T_END - 60, *LED), (T_END + 100, *LED)]
_k = np.array(KEYS, float); _px, _py = PchipInterpolator(_k[:, 0], _k[:, 1]), PchipInterpolator(_k[:, 0], _k[:, 2])
from scipy.ndimage import gaussian_filter1d
_t = np.arange(-8, T_END + 100); _x, _y = _px(_t), _py(_t)
def _soft(v):                                   # rounder corners, but the resting places stay
    s = gaussian_filter1d(v, 14, mode='nearest'); m = gaussian_filter1d((np.abs(np.gradient(_x)) + np.abs(np.gradient(_y)) < .02).astype(float), 10) ; m = np.clip(m * 2, 0, 1); return v * m + s * (1 - m)
_x, _y = _soft(_x), _soft(_y)
_f = np.clip(_t - T_SMOKE, 0, None); _x = _x + 12 * np.sin(_f * .022) * (1 - E(672, 760, _f))      # the smoke's source sways, and the ember with it
def spark(t): return float(np.interp(t, _t, _x)), float(np.interp(t, _t, _y))
