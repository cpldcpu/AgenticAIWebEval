"""The script of BETWEEN US on the bar grid of song.py: 1 bar = 60 frames, 1 beat = 20, 1 row = 5."""
import song
from dsl import Script


def bands(*b):                                               # (groups of 4 lines, middle, light)... -> 42 groups
    r = []
    for n, m, l in b: r += [(m, l)] * n
    r = (r + [r[-1]] * 42)[:42]
    return [v for p in r for v in p]


def flat(c): return bands((42, c, c))


GLAZES = dict(
    clay=bands((42, 8, 10)), wet=bands((42, 9, 8)),
    greek=bands((3, 11, 12), (2, 8, 7), (5, 11, 12), (1, 1, 1), (4, 8, 7), (1, 1, 1), (3, 11, 12), (1, 8, 7), (3, 11, 12), (6, 8, 7), (1, 1, 1), (12, 11, 12)),
    blue=bands((42, 14, 3)),
    delft=bands((3, 14, 3), (1, 1, 1), (4, 15, 1), (1, 14, 14), (2, 15, 1), (2, 14, 3), (6, 15, 1), (1, 14, 3), (1, 15, 1), (3, 14, 3), (1, 15, 1), (1, 14, 3), (6, 15, 1), (12, 14, 3)),
    jade=bands((6, 5, 13), (1, 7, 1), (7, 5, 13), (2, 8, 7), (8, 5, 13), (1, 7, 1), (17, 5, 13)),
    candy=bands(*[(3, 4, 10), (3, 14, 3)] * 7),
    fire=bands((6, 8, 7), (6, 8, 10), (6, 2, 8), (6, 2, 10), (6, 4, 10), (12, 4, 14)),
    rainbow=bands((6, 2, 10), (6, 8, 7), (6, 5, 13), (6, 14, 3), (6, 6, 14), (6, 4, 10), (6, 11, 15)),
    bars=bands(*[(3, 15, 1), (3, 6, 14)] * 7),
    small=bands((29, 4, 10), (2, 7, 1), (2, 4, 10), (1, 7, 1), (2, 4, 10), (1, 7, 1), (5, 4, 10)),
    f0=flat(0), f6=flat(6), f4=flat(4), f3=flat(3), f1=flat(1))


def sky(*stops):                                             # colours from top to bottom with dithered borders, 252 steps (84 double lines), repeated
    n = len(stops); out = []
    for i in range(84):
        p = i / 84 * n - .5; k = int(p // 1); f = p - k; k0, k1 = max(0, k), min(n - 1, k + 1)
        t = (0.5, 0.0, .75, .25)[i % 4] + .125
        out.append(stops[k1] if f > t else stops[k0])
    r = []
    for c in out:
        if r and r[-1][0] == c: r[-1][1] += 3
        else: r.append([c, 3])
    r[-1][1] += 4
    return [v for p in r for v in p]


def ring(*c):                                                # for scrolling: the colours close to a circle
    n = 256 // len(c); r = []
    for i, x in enumerate(c): r += [x, n if i < len(c) - 1 else 256 - n * (len(c) - 1)]
    return r


SKIES = dict(night=sky(0, 0, 6, 11, 12), dusk=sky(0, 6, 4, 2, 8, 10), dawn=sky(6, 14, 14, 3, 3, 13, 7),
             cycle=ring(0, 6, 11, 4, 14, 4, 11, 6), warm=sky(0, 0, 9, 2))


def script(shapes, glazes, skies):
    s = Script(shapes, glazes, skies)
    bg = lambda f, c: (s.add(f, 'bg', c), s.add(f, 'wcol', c, c, c if c < 8 else 128))   # the wheel disappears in the background
    B = lambda bar, beat=0, row=0: bar * 60 + beat * 20 + row * 5
    # ---- the workshop, dark; the wheel starts to turn
    s.add(0, 'wcol', 0, 0, 0); s.add(0, 'dark', 0); s.paint(0, 'f0', 0); s.wheel(0, .02)
    s.text(12, 'BETWEEN US', col=1, pace=9); s.add(B(1, 1), 'wcol', 0, 11, 0)
    s.add(B(2, 1), 'wcol', 11, 12, 0); s.add(B(3), 'wcol', 11, 12, 6); s.wheel(B(3), .06)
    s.fade(B(3))
    s.text(B(3, 2), 'A ONE-FILE DEMO FOR THE C64', col=3, pace=3); s.wheel(B(4), .1); s.fade(B(5, 1))
    s.add(B(5, 2), 'dark', 2); s.paint(B(5, 1), 'wet', 0)
    s.text(B(6), 'TAKE SOME CLAY.', pace=3)
    s.wheel(B(6), .14); s.morph(B(6), 'lump', 6); s.wob(B(6), 55, 4)
    # ---- theme A: the potter works
    s.wheel(B(8), .25); s.wob(B(8), 63, 5)
    s.text(B(9), 'CENTRE IT.', pace=3); s.morph(B(9), 'dome', 80); s.wob(B(10), 30, 5); s.wob(B(11), 0, 5)
    s.text(B(12), 'OPEN IT.', pace=3); s.morph(B(12), 'cyl', 100); s.wave(B(12), 25, 1, -2)
    s.text(B(14), 'PULL IT UP.', pace=3); s.morph(B(14), 'cone', 110); s.wave(B(14), 40, 1, -3)
    s.text(B(16), 'SLOWLY.', pace=5); s.morph(B(16), 'vase', 160); s.wave(B(16), 18, 1, -2)
    s.text(B(19), 'SLOWLY!', pace=2, col=7); s.morph(B(19), 'amphora', 60); s.wave(B(19), 45, 0, 4); s.wob(B(19), 35, 5); s.wheel(B(19), .35)
    s.morph(B(21), 'spin', 40); s.wave(B(21), 63, 2, 6); s.wob(B(21), 63, 7); s.wheel(B(21), .5)
    s.morph(B(22, 1), 'gourd', 26); s.morph(B(23), 'spin', 26)
    s.fade(B(22))
    s.morph(B(24), 'splat', 22); s.wave(B(24), 0, 2, 0); s.wob(B(24), 0, 0); s.wheel(B(24, 1), .1); s.wheel(B(24, 2), 0)
    s.text(B(25), 'HM.', pace=6)
    s.text(B(26, 1), 'AGAIN.', pace=3); s.morph(B(26, 1), 'lump', 20); s.wheel(B(26, 1), .15); s.wheel(B(27), .3)
    # ---- theme B: everything
    SN = 9
    s.wheel(B(28), .5); s.paint(B(28), 'clay', 0)
    s.morph(B(28), 'vase', SN); s.text(B(28), '168 LINES.', pace=2)
    s.morph(B(29), 'bowl', SN); s.morph(B(30), 'bottle', SN); s.text(B(30), '168 WIDTHS.', pace=2); s.morph(B(31), 'goblet', SN)
    s.morph(B(32), 'amphora', SN); s.text(B(32), 'EVERY LINE IS ONE TURN OF THE WHEEL.', pace=2); s.wave(B(32), 32, 0, 3); s.wob(B(32) + 3, 45, 3)
    s.morph(B(33), 'gourd', SN); s.morph(B(34), 'lathe', SN); s.morph(B(35), 'bell', SN); s.fade(B(35, 1))
    s.wave(B(35, 1), 0, 0, 3); s.wob(B(35, 1), 0, 3)
    s.text(B(36), 'NOW SOME GLAZE.', pace=2)
    s.morph(B(36), 'vase', SN); s.paint(B(36, 1), 'greek', 1); s.morph(B(37), 'amphora', SN)
    s.add(B(38), 'dark', 6); s.paint(B(38), 'delft', 1); s.morph(B(38), 'bottle', SN); s.morph(B(39), 'bowl', SN)
    s.add(B(40), 'dark', 5); s.paint(B(40), 'jade', 1); s.morph(B(40), 'goblet', SN); s.morph(B(41), 'gourd', SN)
    s.text(B(40), 'MORE.', pace=3)
    s.add(B(42), 'dark', 6); s.paint(B(42), 'candy', 1); s.morph(B(42), 'lathe', SN); s.morph(B(43), 'spin', SN); s.fade(B(42, 1))
    s.sky(B(43, 1), 'night')
    s.text(B(44), 'MORE!', pace=2, col=7); s.sky(B(44), 'dusk'); s.flow(B(44), 'fire', .4)
    s.add(B(44), 'dark', 0)
    s.wave(B(44), 40, 0, 3); s.morph(B(44), 'vase', SN); s.morph(B(46), 'amphora', SN); s.wheel(B(44), .7); s.fade(B(45, 1))
    s.flow(B(48), 'rainbow', -.5); s.wave(B(48), 40, 0, 4); s.morph(B(48), 'bell', SN); s.morph(B(49), 'lathe', SN); s.morph(B(50), 'spin', SN); s.morph(B(51), 'goblet', SN)
    s.text(B(50), 'TOO MUCH?', pace=2); s.fade(B(51, 1))
    s.sky(B(52), 'cycle', 3); s.flow(B(52), 'bars', .75); s.wave(B(52), 63, 1, -5); s.wheel(B(52), .9)
    for b, n in zip(range(52, 58), ('cyl', 'gourd', 'bottle', 'spin', 'bowl', 'lathe')): s.morph(B(b), n, SN)
    s.wave(B(56), 30, 1, -4)
    s.morph(B(58), 'amphora', 30)
    s.wave(B(58), 0, 1, -3); s.wheel(B(58), .4)
    # ---- the finished vase
    s.flow(B(60), None); s.sky(B(60), 'warm'); s.add(B(60), 'dark', 6); s.paint(B(60) + 2, 'blue', 2); s.morph(B(60), 'calm', 150); s.wheel(B(60), .2)
    s.text(B(61), 'THERE.', pace=5); s.text(B(63), 'A VASE.', pace=5); s.fade(B(65, 1)); s.wheel(B(64), .1)
    s.text(B(66), 'GOOD NIGHT.', pace=4); s.wheel(B(66), .04)
    # ---- the light goes out
    s.fade(B(67, 2)); s.sky(B(68), None); s.add(B(68), 'bg', 0); s.paint(B(68), 'f0', 0); s.add(B(68), 'dark', 0); s.add(B(68), 'wcol', 0, 0, 0); s.wheel(B(68), 0); s.morph(B(69), 'mute', 20)
    for i, c in enumerate((6, 4, 3, 1)): s.paint(B(70) + i * 24, f'f{c}', 0); s.add(B(70) + i * 24 + 1, 'dark', c)
    # ---- two people. (mouth, note, rows)
    U = 'voiceup'
    def say(bar, text, syl, beat=0, pace=2, dual=2, col=1, hold=2):
        f = B(bar, beat); s.text(f, text, pace=pace, dual=dual, col=col); row = bar * 12 + beat * 4; song.speak(row, [(n, r, (o or ['voice'])[0]) for _, n, r, *o in syl])
        g = f
        for m, n, r, *o in syl: s.morph(g, m, 3); g += r * 5
        s.morph(g, 'mute', 4); s.fade(max(g, f + pace * len(text)) + hold * 10)
    say(72, 'HELLO?', [('open', 'F4', 3), ('round', 'A4', 4, U)])
    say(74, 'HELLO?', [('open', 'F4', 3), ('round', 'Bb4', 4, U)])
    say(76, 'WHO SAID THAT?', [('round', 'C#4', 3), ('open', 'E4', 3), ('small_mouth', 'A4', 4, U)])
    say(78, 'I DID.', [('open', 'F4', 4), ('small_mouth', 'D4', 4)])
    say(80, 'NO, I DID.', [('round', 'A4', 5), ('open', 'F4', 3), ('small_mouth', 'D4', 4)])
    say(82, 'STOP THAT.', [('open', 'G4', 3), ('small_mouth', 'D4', 3)])
    say(83, 'STOP THAT!', [('open', 'Bb4', 3), ('small_mouth', 'D4', 3)], beat=1)
    say(85, 'NOW SAY A WORD.', [('open', 'E4', 4), ('small_mouth', 'G4', 3), ('open', 'A4', 3), ('round', 'C#4', 4)])
    say(88, 'PINEAPPLE.', [('mmm', 'A4', 3), ('open', 'F4', 3), ('small_mouth', 'D4', 4)], pace=3, hold=5)
    say(90, 'OH.', [('round', 'D5', 7)], pace=4)
    say(92, 'THERE IS A VASE BETWEEN US.', [('small_mouth', 'C#4', 3), ('open', 'E4', 3), ('open', 'A4', 5), ('mmm', 'G4', 3), ('small_mouth', 'E4', 3), ('open', 'C#4', 4)], dual=None, hold=5)
    say(95, 'IT IS MADE OF NOTHING.', [('small_mouth', 'D4', 3), ('open', 'F4', 4), ('round', 'A4', 3), ('open', 'F4', 3), ('small_mouth', 'D4', 4)], dual=None, hold=5)
    # the light comes back for one line: vase, faces, vase
    s.paint(B(92), 'blue', 0); s.add(B(92), 'dark', 6); s.paint(B(96) + 5, 'f1', 0); s.add(B(96) + 5, 'dark', 1)
    s.page = 6; bg(B(98) - 15, 6)
    say(98, 'COME HERE.', [('mmm', 'D4', 4), ('small_mouth', 'Bb4', 5, U)])
    say(100, 'YOU FIRST.', [('round', 'E4', 4), ('small_mouth', 'C#4', 4)])
    say(102, 'BOTH.', [('mmm', 'A4', 3), ('round', 'D4', 5)], pace=4)
    # ---- closer, the kiss
    bg(B(104), 4); s.add(B(88) + 2, 'flash', 5); s.morph(B(104), 'near', 230); bg(B(108), 2)
    s.morph(B(108), 'kiss', 238)
    s.add(B(112), 'flash', 7); bg(B(112), 2); bg(B(112, 1), 10); bg(B(114), 2); bg(B(114, 2), 4); bg(B(115), 6); bg(B(115, 1), 11); bg(B(115, 2), 0)
    # ---- what they made
    s.page = 0
    s.morph(B(115), 'small', 55); s.add(B(116), 'dark', 6); s.paint(B(116), 'small', 1, 20, 22); s.add(B(116), 'wcol', 11, 12, 6); s.wheel(B(116), .15)
    s.sky(B(116) + 6, 'night')
    s.text(B(117), 'WE MADE THIS.', pace=5)
    s.wave(B(118), 14, 0, 3); s.fade(B(119))
    s.text(B(120), 'CODE, MUSIC, PICTURES: CLAUDE OPUS 5.6', pace=1, col=3); s.fade(B(121, 2))
    s.text(B(122), 'LATENT 2026', pace=3, col=3); s.wave(B(122), 0, 0, 3); s.fade(B(123, 2))
    s.text(B(124), 'THANK YOU FOR LOOKING AT NOTHING.', pace=2)
    s.sky(B(126), 'dusk')
    return s.asm()
