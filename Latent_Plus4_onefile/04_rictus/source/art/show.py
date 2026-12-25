"""RICTUS, bar by bar"""
from rubber import *
P2 = 2 * pi
# sizes: 160 is the picture as drawn, more is smaller; z 0: one line over the whole window
curve('squash', 24, lambda t: 46 * exp(-t * .15) * cos(t * .52)); curve('squash8', 24, lambda t: 24 * exp(-t * .15) * cos(t * .52)); curve('tall', 48, lambda t: -76 * exp(-t * .075) * cos(t * .40))
curve('snap', 96, lambda t: -160 * exp(-t * .11) * cos(t * .30) if t else -160); curve('out', 96, lambda t: -160 * max(0, (t - 20) / 75) ** 2.6 + (26 * sin(t / 20 * pi) if t < 20 else 0))
curve('breath', 96, lambda t: -40 * sin(t * P2 / 96)); curve('pump', 48, lambda t: 34 * sin(t * P2 / 48)); curve('melt', 96, lambda t: -72 * ease(t / 95)); curve('meltO', 96, lambda t: -.36 * 72 * ease(t / 95))
curve('hop', 24, lambda t: 26 * abs(sin(t * pi / 24))); curve('sway', 96, lambda t: 26 * sin(t * P2 / 96)); curve('roll', 96, lambda t: 38 * sin(t * P2 / 96)); curve('sweep', 192, lambda t: -84 + 66 * ease(t / 191)); curve('nod4', 48, lambda t: -4 * sin(t * P2 / 48)); curve('nod', 48, lambda t: 12 * sin(t * P2 / 48))
curve('shake', 6, lambda t: (0, 5, 7, 3, -4, -6)[t]); curve('fall', 96, lambda t: -120 * (t / 95) ** 2); curve('drop', 48, lambda t: -118 * exp(-t * .10) * abs(cos(t * .24)))
for q in 'gw':
    ids(q + 'ha', ['z10', q + '2', q + '4', q + '4', q + '4', q + '3', q + '3', q + '2', q + '2', q + '1', q + '1', 'z10']); ids(q + 'yawn', ['z10'] * 3 + [q + '1'] * 3 + [q + '2'] * 3 + [q + '3'] * 4 + [q + '4'] * 22 + [q + '3'] * 4 + [q + '2'] * 3 + [q + '1'] * 3 + ['z10'] * 3)
# the column: how far it is wound, and how fast it turns
curve('t1', 64, lambda t: t); curve('t2', 32, lambda t: 2 * t); curve('t-', 64, lambda t: -t); curve('wind', 96, lambda t: 128 * ease(t / 95)); curve('wound', 96, lambda t: 128 - 128 * ease(t / 95)); curve('wring', 96, lambda t: 88 * sin(t * P2 / 96)); curve('still', 96, lambda t: 64 * (t / 95) ** 2)
curve('pulse', 24, lambda t: -70 * exp(-t * .13) * (1 - exp(-t * .9))); curve('tight', 96, lambda t: 86 * sin(t * P2 / 192) ** 2 * (1 if t < 96 else 0) if 0 else 80 * sin(t * pi / 96) ** 2)
curve('halt', 96, lambda t: 64 - 64 * (1 - t / 95) ** 2)
def snap(o='zero'): cue('size', 'snap', 160, o, x=('x2', 3))
def out(): cue('size', 'out', 160, x=('x2', 3))
def column(k, nxt=None, shape=False):                                      # from straight bars to a twisted column and back, 6 bars; k: how it moves
    cue('turn', 'wind', 0, 'still')
    if k == 0: cue('turn', 'zero', 128, 't1', x=('x2', 2)); cue('turn', 'wring', 128, 't1', x=('x3', 3)); cue('twist', 'zero', 'z8', 't1', 0, ('l12', 3), ('x3', 5)); cue('twist', 'zero', 'z8', 't1', 0, ('m10', 253), ('x3', 5))
    if k == 1: cue('twist', 'zero', 'z8', 't-', 0, ('l9', 3), ('x3', 4)); cue('turn', 'pulse', 128, 't-', x=('xf', 3)); cue('turn', 'pulse', 128, 't-', x=('xf', 3)); cue('twist', 'zero', 'z8', 't-', 0, ('m10', 4), ('x3', 5))
    if k == 2: cue('turn', 'tight', 128, 't1', x=('x2', 2)); cue('turn', 'tight', 128, 't1', x=('x2', 2)); cue('turn', 'wring', 128, 't-', x=('x3', 3)); cue('turn', 'pulse', 128, 't-', x=('xf', 4))
    if k == 3: cue('twist', 'zero', 'z8', 't2', 0, ('l12', 5), ('xf', 6)); cue('turn', 'pulse', 128, 't2', x=('xf', 5)); cue('twist', 'zero', 'z8', 't2', 0, ('m10', 6), ('x3', 7)); cue('turn', 'tight', 128, 't2', x=('xf', 6))
    cue('turn', 'wound', 0, 'halt')
    if nxt: jobs.append((len(cues), None, nxt))
    if shape:
        for q in range(5): jobs.append((len(cues), f'tw2_{q}', None))
jobs = []; at = lambda: len(cues) + 1
def main():
    # 0-15: the mask
    cue('size', 'zero', 0, 'zero', -90, n=48); cue('size', 'zero', 0, 'sweep', 0, n=144)
    snap(); cue('wave', 'gha', 0, 'zero', 0, ('s2', 1), ('xf', 3))
    cue('size', 'squash', 160, x=('x2', 3)); cue('size', 'squash', 160, 'nod', x=('x2', 4)); cue('wave', 'zero', 'z10', 'hop', 0, ('l4', 4), ('x3', 5)); cue('wave', 'gyawn', 0, 'zero', 0, ('l2', 3), n=48); cue('wave', 'gha', 0, 'zero', 0, ('s2', 1), ('xf', 3), n=48)
    cue('wave', 'zero', 'z10', 'zero', 0, ('l9', 3), ('x3', 5)); cue('wave', 'zero', 'z10', 'sway', 0, ('l12', 4), ('x3', 251)); cue('wave', 'zero', 'z10', 'zero', 0, ('s4', 2), ('xf', 4)); cue('size', 'pump', 160, 'nod', x=('x3', 4))
    cue('wave', 'zero', 'drum', 'roll', 0, ('l2', 3), ('x2', 3)); cue('wave', 'zero', 'drum', 'roll', 0, ('l2', 5), ('x3', 5)); cue('wave', 'gha', 0, 'hop', 0, ('l2', 2), ('xf', 5)); out(); jobs.append((len(cues), 'title', None))
    column(0, 1, True)
    # 22-29: the name
    snap(); cue('size', 'squash8', 160, x=('x2', 3)); cue('wave', 'zero', 'z10', 'zero', 0, ('l9', 3), ('x3', 4)); cue('wave', 'zero', 'z10', 'zero', 0, ('s4', 3), ('xf', 5)); cue('size', 'tall', 160, x=('x2', 3)); cue('wave', 'zero', 'drum', 'roll', 0, ('l2', 3), ('x3', 4)); cue('size', 'squash', 160, 'hop'); out(); jobs.append((len(cues), 'weep', None))
    column(1, 2)
    # 36-47: the weeping one
    snap(); cue('wave', 'wyawn', 0, 'zero', 0, ('l2', 2), ('x2', 2)); cue('wave', 'zero', 'z10', 'zero', 0, ('l6', 2), ('x2', 2)); cue('wave', 'zero', 'z10', 'sway', 0, ('l9', 2), ('x3', 3))
    cue('size', 'melt', 160, 'meltO', x=('x2', 2)); cue('size', 'breath', 88, 'zero', -26, x=('x2', 2)); cue('size', 'snap', 160, x=('x2', 2)); cue('wave', 'wha', 0, 'zero', 0, ('s2', 1), ('xf', 2), n=48); cue('wave', 'wyawn', 0, 'zero', 0, ('s2', 1), ('xf', 2), n=48)
    cue('wave', 'zero', 'drum', 'roll', 0, ('l2', 2), ('x3', 3)); cue('wave', 'zero', 'z10', 'zero', 0, ('s4', 1), ('xf', 2)); cue('wave', 'zero', 'z10', 'zero', 0, ('m10', 2), ('x3', 3)); out(); jobs.append((len(cues), 'rage', None))
    column(2, 3)
    # 54-67: the roaring one
    snap(); cue('wave', 'wyawn', 0, 'shake', 0, ('s2', 3), ('xf', 9)); cue('size', 'squash', 160, x=('x2', 4)); cue('size', 'squash', 160, 'hop', x=('x3', 6)); cue('wave', 'wha', 0, 'zero', 0, ('l4', 5), ('x3', 6)); cue('wave', 'zero', 'z10', 'hop', 0, ('l9', 5), ('x3', 7))
    cue('size', 'pump', 160, 'zero', 0, x=('xf', 5)); cue('wave', 'zero', 'drum', 'roll', 0, ('l2', 6), ('x3', 6)); cue('wave', 'zero', 'z10', 'zero', 0, ('l12', 6), ('x3', 7)); cue('wave', 'wha', 0, 'hop', 0, ('s2', 3), ('xf', 6)); cue('size', 'squash', 160, 'nod', x=('x3', 6)); cue('wave', 'zero', 'z10', 'zero', 0, ('s4', 4), ('x3', 7))
    cue('wave', 'wyawn', 0, 'shake', 0, ('s4', 3), ('xf', 9)); out(); jobs.append((len(cues), 'latent', None))
    column(3)
    # 74-89: the group; it stays
    snap(); cue('size', 'squash8', 160, x=('x2', 2)); label('LAST')
    # only sideways and as a whole, or lines of the small letters get lost
    for k in range(4): cue('size', 'zero', 160, x=(('x2', 2), ('x3', 3), ('x3', 4), ('x3', 3))[k]); cue('size', 'zero' if k % 2 == 0 else 'squash8', 160, 'nod4' if k % 2 == 0 else 'zero', x=(('x3', 3), ('xf', 2), ('x3', 5), ('x2', 2))[k])
main(); write(jobs, 'LAST')
