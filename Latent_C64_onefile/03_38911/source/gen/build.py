"""All data of 38911: the town as tiles and map, the people, the text, the song. The things that can be forgotten lie in the
38911 bytes that BASIC would have ($0801-$9FFF); program, player and font lie above."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); OUT = os.path.join(HERE, '../src')
import town, tiles, people, song
def put(n, d): open(os.path.join(OUT, n), 'wb').write(bytes(int(v) & 255 for v in d))
def by(name, v, per=32): v = [str(x) for x in v]; return f'{name}:\n' + '\n'.join('        .byte ' + ','.join(v[i:i + per]) for i in range(0, len(v), per)) + '\n'
def lohi(name, v): return by(name + 'lo', [x & 255 for x in v]) + by(name + 'hi', [x >> 8 for x in v])
NAMES = [n for n in people.P if n in ('walk0', 'walk1', 'dog0', 'dog1', 'anna0', 'anna1', 'weiss0', 'weiss1', 'lina0', 'lina1', 'linaup', 'balloon', 'mum0', 'mum1', 'pram', 'guest0', 'guest1', 'cat0', 'cat1', 'otto0', 'rod0', 'duck0', 'fid0', 'fid1', 'acc0', 'acc1', 'tuba0', 'tuba1')]
# ---- memory: [start, end) of the two free stretches
LOW = [0x0810, 0x4000]; HIGH = [0x8000, 0xA000]; mem = np.zeros(0x10000, np.uint8); kind = np.zeros(0x10000, int)
MAPS = LOW[0]; mapsize = 3360 * 3; SONG = MAPS + mapsize; TILE0 = SONG + len(song.compile_(0)[1]) + 7 & ~7; PEOPLE = HIGH[1] - 64 * len(NAMES); PEOPLE &= ~63
room = (LOW[1] - TILE0) // 8 + (PEOPLE - HIGH[0]) // 8
c = town.build(); _, bits, cols, _ = town.cells(c.a); T, I, F, got, n0, bad = tiles.reduce(bits, cols, room - 1); ROWS, COLS = I.shape
adr = {}; free = iter([*range(TILE0, LOW[1] - 7, 8), *range(HIGH[0], PEOPLE - 7, 8)]); empty = next(free); order = [-1]   # the first one is empty
for q in range(COLS):                                        # tiles lie in memory in the order in which the camera meets them
    for r in range(ROWS):
        k = I[r, q]
        if k in adr: continue
        adr[k] = empty if not T[k].any() else next(free)
        if T[k].any(): order.append(k)
        b = (T[k].reshape(8, 4) * [64, 16, 4, 1]).sum(1); mem[adr[k]:adr[k] + 8] = b
A = np.vectorize(adr.get)(I)
# colours: a colour that a cell does not use may be anything
sets = [[0, 0, 0]]; mask = [[1, 1, 1]]; CI = np.zeros((ROWS, COLS), int)
cells = sorted(((r, q) for r in range(ROWS) for q in range(COLS)), key=lambda t: -len(set(T[I[t]]) - {0}))
for r, q in cells:
    use = [int((T[I[r, q]] == k).any()) for k in (1, 2, 3)]; f = F[r, q]
    for i, (s, m) in enumerate(zip(sets, mask)):
        if all(not u or (m[j] and s[j] == f[j]) for j, u in enumerate(use)): break
    else:
        for i, (s, m) in enumerate(zip(sets, mask)):
            if i and all(not u or not m[j] or s[j] == f[j] for j, u in enumerate(use)): break
        else: i = len(sets); sets.append([0, 0, 0]); mask.append([0, 0, 0])
        for j, u in enumerate(use):
            if u: sets[i][j] = int(f[j]); mask[i][j] = 1
    CI[r, q] = i
assert len(sets) <= 256, len(sets)
S = sets + [[0, 0, 0]] * (256 - len(sets)); put('gen_sets.bin', [a << 4 | b for a, b, _ in S] + [d for _, _, d in S])
mem[MAPS:MAPS + 3360] = (A & 255).ravel(); mem[MAPS + 3360:MAPS + 6720] = (A >> 8).ravel(); mem[MAPS + 6720:MAPS + 10080] = CI.ravel()
sg, sdata, sat, snotes = song.compile_(SONG); mem[SONG:SONG + len(sdata)] = sdata
PA = {n: PEOPLE + 64 * i for i, n in enumerate(NAMES)}
for n in NAMES: mem[PA[n]:PA[n] + 64] = people.data(n)
np.save(os.path.join(HERE, '../../build/want.npy'), got.transpose(0, 2, 1, 3).reshape(168, 640)) if '-t' in sys.argv else None
put('gen_low.bin', mem[LOW[0]:LOW[1]]); put('gen_high.bin', mem[HIGH[0]:HIGH[1]])
print(f'shapes {n0} -> {len(order)}, {bad} dots changed, colour sets {len(sets)}, people {len(NAMES)} at {PEOPLE:04x}, song {SONG:04x} {len(sdata)} bytes, tiles from {TILE0:04x}')
# ---- the camera: (frame, direction), half a pixel per frame
END = 960; BACK = 3170; CAM = [(230, 1), (2150, 0), (BACK, -1), (3560, 0), (3680, -1), (4330, 0), (4450, -1), (4890, 0)]
cv = [0]; d = 0; ct = dict(CAM)                              # cam() is the position in the picture that frame f prepares
for f in range(1, 6200): d = ct.get(f, d); cv.append(cv[-1] + (d if f & 1 else 0))
cam = lambda f: cv[f]
tab = sorted([(f, d, d) for f, d in CAM] + [(f - 36, 0, d) for f, d in CAM if d])
# ---- who stands where: name, hardware sprite, x in the town (double pixels) and frame at which that is so, feet, speed, colour, pictures, 8-frame steps per picture
ACT = [('walk', 0, 22, 0, 142, .15, 6, ('walk0', 'walk1'), 1), ('dog', 1, 38, 0, 142, .15, 9, ('dog0', 'dog1'), 1),
       ('anna', 2, 184, 0, 141, 0, 2, ('anna0', 'anna0', 'anna1', 'anna0', 'anna1', 'anna0', 'anna1', 'anna0', 'anna0', 'anna0'), 2),
       ('weiss', 3, 240, 0, 143, 0, 11, ('weiss0',) * 5 + ('weiss1',), 4),
       ('lina', 4, 292, 0, 144, 0, 3, ('linaup', 'linaup', 'lina1', 'linaup', 'linaup', 'lina0'), 3), ('balloon', 5, 305, 0, 119, 0, 7, ('balloon',), 1),
       ('mum', 6, 338, 1050, 145, -.12, 4, ('mum0', 'mum1'), 1), ('pram', 7, 327, 1050, 145, -.12, 14, ('pram',), 1),
       ('guest', 0, 350, 0, 142, 0, 5, ('guest0', 'guest0', 'guest0', 'guest1'), 6), ('cat', 1, 402, 0, 47, 0, 0, ('cat0', 'cat0', 'cat1', 'cat0', 'cat1'), 3),
       ('otto', 2, 457, 0, 115, 0, 7, ('otto0',), 1), ('rod', 3, 467, 0, 121, 0, 9, ('rod0',), 1), ('duck', 4, 500, 1700, 160, -.06, 1, ('duck0',), 1),
       ('fid', 5, 556, 0, 129, 0, 2, ('fid0', 'fid1'), 1), ('acc', 6, 578, 0, 129, 0, 5, ('acc0', 'acc1'), 2), ('tuba', 7, 603, 0, 129, 0, 6, ('tuba0', 'tuba1'), 3),
       ('walk2', 0, 540, 0, 146, 0, 6, ('walk1',), 1, 1700), ('dog2', 1, 524, 0, 146, 0, 9, ('dog0', 'dog0', 'dog0', 'dog1'), 2, 1900)]
screen = lambda a, f: 31 + 2 * (a[2] + a[5] * (f - a[3])) - cam(f)
LAST = BACK; on = {}
for a in ACT:
    t = a[9] if len(a) > 9 else 0; v = [f for f in range(t, LAST) if 7 < screen(a, f) < 335]; e = next((f for f in range(v[0], LAST) if f not in set(v)), LAST); on[a[0]] = t or v[0], a[10] if len(a) > 10 else e - 1
sw = []
for s in range(8):
    L = sorted((a for a in ACT if a[1] == s), key=lambda a: on[a[0]][0]); t = 0
    for i, a in enumerate(L):
        nxt = on[L[i + 1][0]][0] if i + 1 < len(L) else 0xFFFF
        if nxt < on[a[0]][1] + 2: print('SPRITE CLASH', s, a[0], on[a[0]], L[i + 1][0], on[L[i + 1][0]])
        sw.append((t, a)); t = max(on[a[0]][1] + 1, L[i + 1][9] if i + 1 < len(L) and len(L[i + 1]) > 9 else 0)
# the way back: whoever stands in the way of a sprite has to have left first
last = {a[1]: a for t, a in sorted(sw, key=lambda t: t[0])}
for a in [('guest', 0, 350, 0, 142, 0, 5, ('guest0', 'guest0', 'guest0', 'guest1'), 6), ('cat', 4, 402, 0, 47, 0, 0, ('cat0', 'cat0', 'cat1'), 3), ('lina', 6, 292, 0, 144, 0, 3, ('linaup', 'lina1', 'linaup', 'lina0'), 3),
          ('balloon', 7, 305, 0, 119, 0, 7, ('balloon',), 1), ('weiss', 3, 240, 0, 143, 0, 11, ('weiss0',) * 5 + ('weiss1',), 4), ('anna', 2, 184, 0, 141, 0, 2, ('anna0', 'anna1', 'anna0', 'anna1', 'anna0', 'anna1', 'anna0', 'anna0', 'anna0'), 2)]:
    vis = lambda x, f: 7 < screen(x, f) < 335
    t = 3240 if a[0] == 'cat' else next(f for f in range(BACK, 6000) if not any(vis(last[a[1]], g) for g in range(f, 6000)))   # (the duck is forgotten by then)
    if vis(a, t): print('SPRITE CLASH on the way back', a[0], last[a[1]][0], t)
    sw.append((t, a)); on['back ' + a[0]] = next(f for f in range(t, 6000) if vis(a, f)), t
used = {t for t, _ in sw if t}; assert len({(t) for t, _ in sw if t}) >= 1
sw.sort(key=lambda t: t[0])
TOP = 51; o = ['; generated by gen/build.py']
o.append(lohi('swt', [t for t, _ in sw] + [0xFFFF])); o.append(by('sws', [a[1] for _, a in sw]))
X = [round((31 + 2 * (a[2] + a[5] * (t - a[3]))) * 256) for t, a in sw]; V = [round(2 * a[5] * 256) & 0xFFFF for _, a in sw]
o.append(by('swx0', [x & 255 for x in X]) + by('swx1', [x >> 8 & 255 for x in X]) + by('swx2', [x >> 16 & 255 for x in X]) + by('swv0', [v & 255 for v in V]) + by('swv1', [v >> 8 for v in V]) + by('swv2', [255 if v >> 15 else 0 for v in V]))
o.append(by('swy', [TOP + a[4] - 21 for _, a in sw])); o.append(by('swc', [a[6] for _, a in sw])); o.append(by('swd', [a[8] for _, a in sw]))
fl = []; st = []
for _, a in sw: st.append(len(fl)); fl += [PA[n] >> 6 for n in a[7]] + [0]   # 0: back to the start
o.append(by('swf', st)); o.append(lohi('fr', [x << 6 for x in fl]))
# ---- what the machine says
SAY = [(20, 'I KNOW A TOWN.'), (200, 'IT IS 160 STEPS LONG.'), (540, 'ANNA BAKES THE BREAD. SHE WAVES FIRST.'), (790, 'MR. WEISS READS EVERY BOOK HE SELLS.'), (1010, 'LINA. HER BALLOON IS CALLED GEORGE.'), (1220, 'ON SUNDAYS THERE IS PLUM CAKE.'),
       (1430, 'NOBODY OWNS THE CAT.'), (1610, 'OTTO HAS NEVER CAUGHT A FISH.'), (1810, 'HE SAYS THE FISH KNOW HIM BY NOW.'), (2060, 'AND EVERY EVENING THEY PLAY.'), (2320, 'I KNOW ALL OF THEM BY HEART.'),
       (2520, 'I NEED A LITTLE ROOM TONIGHT.'), (2690, 'NOBODY WILL MISS THE CLOUDS.'), (2860, 'OR THE TUBA.'), (3030, 'SEE? IT IS STILL A TOWN.'), (3200, 'NOW, WHERE WAS I?'),
       (3390, 'HE FISHES. HIS NAME WAS SHORT.'), (3580, 'HE STANDS THERE. I FORGOT WHY.'), (3780, 'SOMETHING SAT IN THIS WINDOW.'), (3970, 'ON SUNDAYS THERE WAS'), (4130, 'THAT IS GEORGE.'), (4320, 'SOMEBODY HELD HIM.'),
       (4500, 'THE BOOKS ARE EMPTY. HE READS THEM.'), (4720, 'SHE WAVES.'), (4890, 'I DO NOT KNOW HER NAME.'), (5090, 'BUT SHE WAVES FIRST.'), (5400, 'ANNA.'), (5710, '')]
def sc(ch): v = ord(ch); return v - 64 if 64 <= v < 96 else v
tx = []; ts = []
for f, s in SAY: assert len(s) <= 38, (s, len(s)); ts.append(len(tx)); tx += [sc(x) for x in s] + [255]
o.append(lohi('sayt', [f for f, _ in SAY] + [0xFFFF])); o.append('        ' + '\n'.join(f'sayl{i} = saytext+{t}' for i, t in enumerate(ts)))
o.append(by('sayalo', [f'<sayl{i}' for i in range(len(ts))]) + by('sayahi', [f'>sayl{i}' for i in range(len(ts))])); o.append(by('saytext', tx))
# ---- forgetting
rnd = np.random.default_rng(38911); ev = {}                  # frame -> items
def at(t, *items): ev.setdefault(int(t), []).extend(items)
Z = lambda a, n: (1, a & 255, a >> 8, n)
def zero(t, a, n): at(t, *[Z(a + i, min(255, n - i)) for i in range(0, n, 255)])
def place(t, r, q): a = MAPS + int(r) * 160 + int(q); at(t, (9, a & 255, a >> 8))
def person(t, *names):
    for n in names: zero(t, PA[n], 64)
def fade(t, step, *names):                                   # from the feet up, one line after the other
    for i in range(21): at(t + i * step, *[Z(PA[n] + 60 - 3 * i, 3) for n in names])
rate = lambda op, x: (op, int(x * 256) & 255, int(x * 256) >> 8)
img = got.transpose(0, 2, 1, 3).reshape(168, 640); isc = [(r, q) for r in range(6) for q in range(COLS) if np.isin(z := img[r * 8:r * 8 + 8, q * 4:q * 4 + 4], (6, 14, 4, 3, 1, 15, 12)).all() and np.isin(z, (1, 15, 12)).sum() > 1 and not (48 <= q <= 66 and r > 2)]; rnd.shuffle(isc)
for i, (r_, q_) in enumerate(isc): place(2740 + i * 90 // len(isc), r_, q_)
person(2912, 'tuba0', 'tuba1'); zero(2912, sat[2], sat[3] - sat[2])
person(3205, 'lina0', 'lina1', 'linaup', 'cat0', 'cat1', 'duck0', 'mum0', 'mum1', 'pram')
fade(3475, 3, 'rod0'); person(3640, 'fid0', 'fid1'); person(3770, 'walk0', 'walk1', 'dog0', 'dog1')
zero(3890, sat[1], sat[2] - sat[1]); person(3890, 'acc0', 'acc1'); person(4060, 'otto0')
for i, (r, q) in enumerate(rnd.permutation([(r, q) for r in (16, 17) for q in range(51, 58)])): place(4452 + i * 4, r, q)
for i, (r, q) in enumerate(rnd.permutation([(r, q) for r in (15, 16, 17) for q in range(32, 42)])): place(4560 + i * 4, r, q)
person(4440, 'guest0', 'guest1')
for t, ch in ((4440, 'K'), (4860, 'M')): at(t, Z(0xE000 + 8 * (ord(ch) - 64), 8))
nl = [a for r, a in snotes[0]]; rnd.shuffle(nl)
for i, a in enumerate(nl): at(4150 + i * 1080 // len(nl), Z(a, 1))
at(3110, rate(2, .35)); at(3680, rate(2, .9)); at(4450, rate(2, .75)); at(4905, rate(2, 3), rate(3, 11)); at(5310, rate(2, 0), rate(3, 0))
at(5325, Z(sat[0], 255)); at(5326, Z(sat[0] + 255, sat[1] - sat[0] - 255) if sat[1] - sat[0] > 255 else Z(sat[0], 1)); at(5330, (4, 0, 3))
person(5000, 'weiss0', 'weiss1', 'balloon'); fade(5562, 6, 'anna0', 'anna1'); at(5712, (6,), (7,)); at(6120, (8,)); at(5180, (10, 0x25, 0xD0, 9))
es = []
for t in sorted(ev): es += [0, t & 255, t >> 8] + [x for it in ev[t] for x in it]
o.append(by('forgets', es)); print('forgetting:', len(es), 'bytes, clouds', len(isc), 'cells')
# the random order: a starting point at which the tiles that are used most are lost last; and the places next to Anna
def cycle(mask):
    v = [1]
    while True:
        x = v[-1]; x = (x >> 1) ^ (mask if x & 1 else 0)
        if x == 1: return np.array(v)
        v.append(x)
back = I[:, 20:]; cnt = np.array([(back == k).sum() for k in order]); w = np.zeros(2048); w[1:len(cnt)] = cnt[1:] ** 1.5; cy = cycle(0x500); W = w[cy]; n = len(cy); t = np.arange(n)
sc_ = [(np.roll(W, -i) * np.minimum(t, 1100)).sum() for i in range(n)]; b = int(np.argmax(sc_)); TSEED = int(cy[b - 1]); T_order = np.roll(cy, -b)
cm = cycle(0xE08); w = np.zeros(4096); w[:3360] = [np.exp(-((r - 16) ** 2 / 60 + (q - 47) ** 2 / 90)) for r in range(ROWS) for q in range(COLS)]; W = w[cm]; t = np.arange(len(cm)); b = int(np.argmax([(np.roll(W, -i) * t).sum() for i in range(len(cm))])); MSEED = int(cm[b - 1])
TLOW = (LOW[1] - TILE0) // 8 * 8; TALL = len(order) * 8
idx = {k: i for i, k in enumerate(order)}; idx.update({k: 0 for k in adr if adr[k] == empty}); assert all(adr[k] == (TILE0 + 8 * i if 8 * i < TLOW else 0x8000 + 8 * i - TLOW) for k, i in idx.items() if k >= 0)
if '-v' in sys.argv:
    gone = np.zeros(len(order), bool); x = 0.; p = 0; rt = 0; R2 = {t: it[1] / 256 + it[2] for t in ev for it in ev[t] if it[0] == 2}
    for f in range(3100, 5320):
        rt = R2.get(f, rt); x += rt
        while x >= 1:
            x -= 1; k = T_order[p % n]; p += 1
            if k < len(order): gone[k] = True
        if f in (3560, 3900, 4330, 4600, 4890, 5000, 5300): q = cam(f) // 8; v = I[:, q:q + 38]; print('frame', f, 'camera', cam(f), 'holes %.0f %%' % (100 * np.mean([gone[idx[k]] for k in v.ravel()])))
# ---- the memory strip: 38 characters of 4 pages, coloured by what lies there
def colour(p):
    a = p << 8
    if 0x4000 <= a < 0x8000: return 14
    if a >= PEOPLE: return 10
    return 13 if a < SONG else 3 if a < TILE0 else 7
o.append(by('stripcol', [colour(8 + 4 * i + 2) for i in range(38)]))
o.append(lohi('camt', [t for t, *_ in tab] + [0xFFFF]) + by('camd', [d & 255 for _, d, _ in tab]) + by('caml', [d & 255 for *_, d in tab]))
o.append(f'MUSGO = 150\nCAMEND = {END}\nMAPS = {MAPS}\nTILE0 = {TILE0}\nTLOW = {TLOW}\nTALL = {TALL}\nTSEED = {TSEED}\nMSEED = {MSEED}\n')
open(os.path.join(OUT, 'gen_data.inc'), 'w').write('\n'.join(o)); open(os.path.join(OUT, 'gen_song.inc'), 'w').write(sg)
if '-v' in sys.argv:
    for n, v in on.items(): print(n, v)
