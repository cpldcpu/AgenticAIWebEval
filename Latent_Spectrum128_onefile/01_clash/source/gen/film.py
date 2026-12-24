"""The film: which scene at which beat, with which picture rate, and how it is shown. render() gives a list of pictures."""
import numpy as np, os, sys, hashlib, pickle
from multiprocessing import Pool
import scenes as Q
from figures import reduce, camera
BEAT = 24


class Shot:
    """scene: function of the beat; bar, beats: where and how long; hold: frames per picture; show: 'one' screen as it comes or 'split' (two screens per line);
    wins: who gets the cells that both touch, 1 red or 2 cyan, as a function of the beat; without it the one with more dots
    cut: the picture is prepared on the other screen; loop: after so many beats the same pictures come again"""
    def __init__(self, name, scene, bar, beats, hold=4, show='one', cut=False, loop=None, wins=None): self.__dict__.update(locals()); del self.self


SHOTS = [
    Shot('title', Q.title, 0, 16, 6),
    Shot('red', Q.red_alone, 4, 16, 4, loop=8),
    Shot('cyan', Q.cyan_answers, 8, 16, 4, loop=8),
    Shot('touch', Q.touch, 12, 16, 4),
    Shot('closeup', Q.closeup, 16, 24, 6, cut=True),
    Shot('dance', Q.dance, 22, 32, 4, cut=True, loop=16, wins=lambda t: 1 + int(t) % 2),
    Shot('part', Q.part, 30, 8, 4),
    Shot('apart', lambda t: Q.part(t + 8), 32, 8, 4, cut=True),
    Shot('two', None, 34, 32, 4, 'two'),                       # made by hand in pack.py
    Shot('embrace', lambda t: Q.embrace(t, 'both', 1.), 42, 14, 6, 'split', loop=8),
    Shot('open', lambda t: Q.embrace(t + 6, 'both', 1. - float(Q.smooth(t / 1.5)), 6.2), 45.5, 2, 4, 'split'),
    Shot('spin', Q.moved(Q.spin, 18), 46, 16, 4, 'split'),
    Shot('kicks', Q.moved(Q.kicks, 18), 50, 16, 4, 'split', loop=8),
    Shot('dip', Q.moved(Q.dip, 18), 54, 16, 4, 'split'),
    Shot('end', Q.end, 58, 40, 4, 'split'),
]


def one(a):
    s, t = a; camera(); reduce.count = None; img = SHOTS[s].scene(t); return img, reduce.count
def render():
    """for each shot the pictures of its beats, still ones only once: [(start frame, frames, image, who wins)]"""
    jobs = [(i, f / BEAT) for i, s in enumerate(SHOTS) if s.scene for f in range(0, (s.loop or s.beats) * BEAT, s.hold)]
    src = b''.join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), n), 'rb').read() for n in ('figures.py', 'stage.py', 'scenes.py', 'text.py')); key = hashlib.sha1(src + repr([(s.name, s.beats, s.loop, s.hold) for s in SHOTS]).encode()).hexdigest()
    cache = '/tmp/clash_' + key
    if os.path.exists(cache): got = pickle.load(open(cache, 'rb'))
    else:
        with Pool() as p: got = p.map(one, jobs, 8)
        pickle.dump(got, open(cache, 'wb'))
    out, n = [], 0
    for i, s in enumerate(SHOTS):
        if not s.scene: out.append([]); continue
        pics, old = [], None
        for f in range(0, (s.loop or s.beats) * BEAT, s.hold):
            img, count = got[n]; n += 1; img = img.copy()
            if count is not None and old is not None:         # a dot changes only if its old colour covers less than a third of it: quieter edges, less data
                m = (np.take_along_axis(count, np.minimum(old, 3)[None], 0)[0] >= 3) & (img < 3) & (old < 3) & (count.argmax(0) == img); img[m] = old[m]
            w = s.wins(f / BEAT) if s.wins else 0
            if old is not None and (img == old).all() and pics[-1][3] == w: pics[-1][1] += s.hold
            else: pics.append([f, s.hold, img, w])
            old = img
        out.append(pics)
    return out


if __name__ == '__main__':
    r = render(); print([(s.name, len(p)) for s, p in zip(SHOTS, r)], sum(len(p) for p in r))
