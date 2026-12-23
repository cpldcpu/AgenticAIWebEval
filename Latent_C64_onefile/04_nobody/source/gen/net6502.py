"""The network in integers, exactly as the 6502 computes it. Layer 1: 32 -> 96, layer 2: 96 -> 207, layer 3: 207 picture patches."""
import os, numpy as np
W = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'network.npz')); P, Q, W1, W2, b1, b2, G1, G2, bias = (W[k].astype(int) for k in ('P', 'Q', 'W1', 'W2', 'b1', 'b2', 'G1', 'G2', 'bias')); FACES, SMILE, MALE = (W[k].astype(int) for k in ('faces', 'smile', 'male'))
NF4 = np.array([-1.0, -0.6962, -0.5251, -0.3949, -0.2844, -0.1848, -0.0911, 0.0, 0.0796, 0.1609, 0.2461, 0.3379, 0.4407, 0.5626, 0.723, 1.0])   # the 16 weights, from BitNetMCU
LEV = np.concatenate([[0], np.float32(.008) * np.float32(1.35) ** np.arange(15, dtype=np.float32)]).astype(np.float64)                                # the 16 activations: each 35 % above the last
U = 176; LMAX = 10; OFF = 38; STEP = np.log(1.35) / 16       # brightness 1.0; the highest level a patch may have; logarithms in 1/16 level
T = np.round(LEV[:, None] * NF4[None] * 2.65 * U).clip(-127, 127).astype(int)                                                                      # every product there is
SQ = np.floor(np.arange(-256, 256) ** 2 / 32 + .5).astype(int)   # a*b/8 = SQ[a+b] - SQ[a-b]
logs = lambda v: np.log(np.maximum(v, 1e-9)) / STEP
LOG = np.concatenate([[0], np.round(logs(np.arange(1., 256)))]).astype(int); L16 = int(round(logs(16) + logs(1.03)))
LVT = np.searchsorted((LEV[1:] + LEV[:-1]) / 2, LEV[1] * np.exp((np.arange(256) - OFF) * STEP), side='right'); LVT[255] = 15
IDX = np.stack([(np.arange(16)[:, None] + y * 8) * 48 + np.arange(16)[None] + x * 8 for y in range(5) for x in range(5)]).reshape(25, 256)
def level(v, G):
    """number -> activation: the gain is an addition in the logarithm"""
    v = np.asarray(v); L = np.where(v < 256, LOG[np.clip(v, 0, 255)], np.where(v < 4096, LOG[np.clip(v >> 4, 0, 255)] + L16, LOG[np.clip(v >> 8, 0, 255)] + 2 * L16)) + G
    return np.where(v <= 0, 0, LVT[np.clip(L + OFF, 0, 255)])
def forward(z):
    u = (SQ[W1 + z + 256] - SQ[W1 - z + 256]).sum(1) + b1; h = level(u, G1); a2 = np.array([T[h[j]][W2[:, j]] for j in range(96)]).sum(0) + b2; a = np.minimum(level(a2, G2), LMAX)
    im = bias.ravel().copy(); q = np.zeros(144, int)
    for i in np.nonzero(a[:175])[0]: im[IDX[i // 7]] += T[a[i]][P[i // 7, i % 7]]
    for i in np.nonzero(a[175:])[0]: q += T[a[175 + i]][Q[i]]
    return dict(u=u, h=h, a2=a2, a=a, im=im.reshape(48, 48), q=q.reshape(12, 12), out=im.reshape(48, 48) + q.reshape(12, 12).repeat(4, 0).repeat(4, 1))
