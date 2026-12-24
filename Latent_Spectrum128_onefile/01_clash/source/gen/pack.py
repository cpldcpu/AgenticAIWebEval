"""Solves the colours of all pictures and packs them for the player: src/data.inc.
A picture is packed as what changes: runs of bytes that lie below each other. The bytes of a moving edge are 16 patterns in a circle (one dot more,
one dot less), so most of them need one or three bits. See `Bits` and unpack.asm."""
import itertools, numpy as np, os, subprocess, sys, tempfile
import film, scenes as Q
from text import caption
here = os.path.dirname(os.path.abspath(__file__)); BEAT = film.BEAT
ATTR = [0x42, 0x45, 0x55, 0x47, 0x01]                          # black and red, black and cyan, red and cyan, black and white, black and blue
CIRCLE = [0, 1, 3, 7, 15, 31, 63, 127, 255, 254, 252, 248, 240, 224, 192, 128]; INDEX = {b: i for i, b in enumerate(CIRCLE)}
TOP, LINES = 8, 153; TABLE = 0xA800; WINDOW = 14100; LIMIT = 13900
SPACE = [(5, 0x6000, 8176), (0, 0xC000, 16384), (1, 0xC000, 16384), (3, 0xC000, 16384), (4, 0xC000, 16384), (6, 0xC000, 16384), (7, 0xDB00, 9472)]             # the first piece becomes a buffer when it has been unpacked


class Bits:
    """single bits, half bytes and bytes in one stream, in the order in which the unpacker takes them"""
    def __init__(self): self.out = bytearray(); self.at = self.half = None; self.free = 0
    def bit(self, b):
        if not self.free: self.at = len(self.out); self.out.append(0); self.free = 8
        self.free -= 1; self.out[self.at] |= b << self.free
    def byte(self, b): self.out.append(int(b))
    def nibble(self, n):
        if self.half is None: self.half = len(self.out); self.out.append(int(n) << 4)
        else: self.out[self.half] |= int(n); self.half = None
    def gamma(self, n):                                        # n >= 1: for each bit after the first a 1 and the bit, then 0
        for c in bin(n)[3:]: self.bit(1); self.bit(int(c))
        self.bit(0)


def solve(F, *mode, wins=None):
    with tempfile.TemporaryDirectory() as d:
        F.tofile(d + '/in'); bytes_ = bytes(wins or [0] * len(F)); open(d + '/wins', 'wb').write(bytes_); mode = [*mode, d + '/wins'] if mode else mode; r = subprocess.run(['/tmp/clash_solve', d + '/in', d + '/out', *mode], check=True, capture_output=True, text=True).stdout.split('\n')[-2]
        o = np.fromfile(d + '/out', np.uint8).reshape(len(F), -1)
    return dict(bits=o[:, :12288].reshape(-1, 2, 192, 32), att=o[:, 12288:13824].reshape(-1, 2, 24, 32), seg=o[:, 13824:14400].reshape(-1, 192, 3), seen=o[:, 14400:].reshape(-1, 192, 256), text=r)


class Target:
    """what a picture needs: bytes and colours of both screens, which of them are seen, the routine of each line, and the frames it stays"""
    def __init__(self, frames, seen, one=True): self.frames, self.seen, self.one = frames, seen, one; self.bits = np.zeros((2, 192, 32), np.uint8); self.att = np.zeros((2, 24, 32), np.uint8); self.need = np.zeros((2, 192, 32), bool); self.seg = None; self.show = 0


def one_target(g, i, screen, frames):
    t = Target(frames, g['seen'][i]); t.show = screen; t.bits[screen] = g['bits'][i, 0]; t.att[screen] = g['att'][i, 0]; t.need[screen] = True; return t
def seen_by(seg):
    """which screen shows a byte: 192 x 32"""
    p = np.arange(32)[None, :] // 2; return seg[:, 0:1] ^ ((p >= seg[:, 1:2]) & (p < seg[:, 2:3]))
def split_target(bits, att, seg, seen, frames):
    t = Target(frames, seen, False); t.bits, t.att, t.seg = bits.copy(), att.copy(), seg.copy(); on = seen_by(seg); t.need = np.stack([on == 0, on == 1]); return t


def targets():
    r = film.render(); subprocess.run(['gcc', '-O3', '-march=native', '-o', '/tmp/clash_solve', here + '/solve.c'], check=True); out = {}
    side = 0
    for s, p in zip(film.SHOTS, r):
        if s.cut: side ^= 1
        if s.show == 'two': out[s.name] = None; continue
        g = solve(np.stack([q[2] for q in p]), *(['naive'] if s.show == 'one' else []), wins=[q[3] for q in p]); print(f'{s.name:8} {len(p):3} pictures, {g["text"].split(", ")[1]}')
        out[s.name] = [one_target(g, i, side, q[1]) for i, q in enumerate(p)] if s.show == 'one' else [split_target(g['bits'][i], g['att'][i], g['seg'][i], g['seen'][i], q[1]) for i, q in enumerate(p)]
        s.side = side
    out['two'] = two(side ^ 1, out['embrace'][0]); return out


def two(side, first):
    """there are two screens: she on the first, he on the second"""
    she, he = Q.embrace(0, 'red'), Q.embrace(0, 'cyan'); a, b = (solve(x[None], 'naive') for x in (she, he)); out = []
    plan = [(0, 4, 'THERE ARE TWO SCREENS.', None), (4, 8, 'SHE IS ON THE FIRST.', 0), (8, 12, 'HE IS ON THE SECOND.', 1), (12, 13, 'NEVER AT THE SAME TIME.', 0), (13, 14, 'NEVER AT THE SAME TIME.', 1), (14, 15, 'NEVER AT THE SAME TIME.', 0), (15, 16, 'NEVER AT THE SAME TIME.', 1)]
    plan += [(16 + i, 17 + i + (i == 6) * 2, 'SWITCH BETWEEN TWO LINES.', n) for i, n in enumerate((-2, -4, -8, -14, -28, -56, -168))] + [(25 + i / 6, 25 + (i + 1) / 6 + (i == 23) * 3, 'SWITCH INSIDE A LINE.', 100 + i) for i in range(24)]
    for t0, t1, s, n in plan:
        seg = np.zeros((192, 3), np.uint8); seg[:, 1:] = 16; y = np.arange(TOP, TOP + LINES)
        if n is not None and n >= 100: seg[y, 0] = (y - TOP) % 2
        elif n == 1: seg[y, 0] = 1
        elif n is not None and n < 0: seg[y, 0] = (y - TOP) * -n // LINES % 2
        bits = np.stack([a['bits'][0, 0], b['bits'][0, 0]]); att = np.stack([a['att'][0, 0], b['att'][0, 0]]); on = np.repeat(seen_by(seg), 8, 1); seen = np.where(on == 0, she, he)
        if n is None: bits[:] = 0; seen = np.zeros_like(she)
        elif n >= 100:
            for r_ in range(1, 22):
                if (n - 100) >= abs(r_ - 9) * 1.7: q = slice(r_ * 8, r_ * 8 + 8); bits[:, q], att[:, r_], seg[q], seen[q] = first.bits[:, q], first.att[:, r_], first.seg[q], first.seen[q]
        c = np.zeros((192, 256), np.uint8); caption(c, s); c = solve(c[None], 'naive'); bits[0, 176:] = c['bits'][0, 0, 176:]; att[0, 22:] = c['att'][0, 0, 22:]; seen[176:] = c['seen'][0, 176:]
        out.append(split_target(bits, att, seg, seen, round((t1 - t0) * BEAT)))
    return out


def on_edge(line, c, old):
    """may byte c of this line stay as it was? Only if the wrong dots continue what is beside them: no loose dots"""
    new = int(line[c]); left = line[c - 1] & 1 if c else 0; right = line[c + 1] >> 7 if c < 31 else 0; n, o = int(left) << 9 | new << 1 | int(right), int(left) << 9 | old << 1 | int(right); d = n ^ o
    if not d: return True
    low = d & -d; high = 1 << d.bit_length() - 1; solid = d == (high << 1) - low; value = bool(o & low)
    return solid and (bool(n & (low >> 1)) == value or bool(n & (high << 1)) == value)


class Packer:
    def __init__(self, routines):
        self.bits = np.zeros((2, 192, 32), np.uint8); self.att = np.zeros((2, 24, 32), np.uint8); self.ras = np.full(192, routines[(0, 16, 16)]); self.routines = routines; self.names = list(routines); self.late = self.skipped = 0
        fill = {}
        for n in range(5):
            for t in itertools.combinations_with_replacement((10, 14, 16, 17), n): fill.setdefault(sum(t), t)
        self.fill = [fill[q] for q in range(40, 66)]            # 26 numbers of cycles in a row
        self.count = dict.fromkeys(('head', 'values', 'colours', 'lines', 'fixed'), 0)

    def wanted(self, t):
        """the state after picture t: what is not seen stays as it is, and so does the colour of an empty cell"""
        bits = np.where(t.need, t.bits, self.bits); nc = t.need.reshape(2, 24, 8, 32); some = (bits.reshape(2, 24, 8, 32) != 0) & nc
        care = nc.any(2) & (some.any(2) | (t.att == 2) | (self.att == 2)); att = np.where(care, t.att, self.att)
        # an empty cell that was red and cyan has to get black paper
        bad = nc.any(2) & (att == 2) & (t.att != 2); att[bad] = 0
        ras = self.ras if t.seg is None else np.array([self.routines[tuple(int(q) for q in s)] for s in t.seg]); ras = ras.copy(); ras[:TOP] = self.ras[:TOP]; ras[TOP + LINES:] = self.ras[TOP + LINES:]
        return bits, att, ras

    def picture(self, raster, show):
        """what this state looks like"""
        seg = np.array([self.names[i] for i in self.ras]) if raster else np.tile([show, 16, 16], (192, 1)); on = seen_by(seg); on[TOP + LINES:] = 0 if raster else show; on[:TOP] = 0 if raster else show
        bits = np.where(on == 0, self.bits[0], self.bits[1]); att = np.where(on == 0, self.att[0].repeat(8, 0), self.att[1].repeat(8, 0)); dots = np.unpackbits(bits, axis=1)
        return np.array([[0, 1], [0, 2], [1, 2], [0, 3], [0, 4]], np.uint8)[att.repeat(8, 1), dots]

    def rows(self, new, end):
        """the new state down to a row of cells, the old one below"""
        bits, att, ras = (q.copy() for q in (self.bits, self.att, self.ras)); bits[:, :end * 8], att[:, :end], ras[:end * 8] = new[0][:, :end * 8], new[1][:, :end], new[2][:end * 8]; return bits, att, ras

    def writes(self, bits, att, ras):
        """the changes as a list of pieces: (cycles, kind, screen, ...)"""
        out = []
        for s in range(2):
            ch = self.bits[s] != bits[s]
            for c in np.where(ch.any(0))[0]:
                y = np.where(ch[:, c])[0]
                for q in np.split(y, np.where(np.diff(y) > 3)[0] + 1):
                    y0, n = int(q[0]), int(q[-1] - q[0] + 1); cost, y1, m = 0, y0, n
                    while m: k = min(m, 8 - y1 % 8); cost += 20 + (16 * k + 1 if k % 2 else 16 * k - 4); y1 += k; m -= k
                    out.append((cost, 'run', s, int(c), y0, bits[s, y0:y0 + n, c].tolist()))
            for r, c in zip(*np.where(self.att[s] != att[s])): out.append((37, 'att', s, int(r), int(c), int(att[s, r, c])))
        y = TOP
        while y < TOP + LINES:
            n = 0
            while y + n < TOP + LINES and ras[y + n] != self.ras[y + n] and ras[y + n] == ras[y]: n += 1
            if n: out.append((n // 2 * 76 + n % 2 * 50, 'line', y, n, int(ras[y])))
            y += max(n, 1)
        return out

    def encode(self, pieces, hold, raster, show):
        b = Bits(); z = self.count; cost = sum(p[0] for p in pieces); runs = [[p for p in pieces if p[1] == 'run' and p[2] == s] for s in (0, 1)]; att = sorted([p for p in pieces if p[1] == 'att'], key=lambda p: p[2:5]); lines = [p for p in pieces if p[1] == 'line']
        b.byte(hold); b.byte(raster | show << 1 | bool(runs[0]) << 2 | bool(runs[1]) << 3 | bool(att) << 4 | bool(lines) << 5); size = 0
        for s in (0, 1):
            if not runs[s]: continue
            b.byte(len(runs[s])); assert len(runs[s]) < 256; col = -9; cur = 0
            for _, _, _, c, y, v in runs[s]:
                m = len(b.out)
                if c == col: b.bit(0)
                elif c == col + 1: b.bit(1); b.bit(0)
                else: b.bit(1); b.bit(1); b.byte(c)
                col = c; b.byte(y); b.gamma(len(v)); z['head'] += len(b.out) - m; m = len(b.out)
                for x in v:
                    i = INDEX.get(x)
                    if i == cur: b.bit(0)
                    elif i == (cur + 1) % 16: b.bit(1); b.bit(0); cur = i
                    elif i == (cur - 1) % 16: b.bit(1); b.bit(1); b.bit(0); cur = i
                    elif i is None: b.bit(1); b.bit(1); b.bit(1); b.nibble(cur); b.byte(x)
                    else: b.bit(1); b.bit(1); b.bit(1); b.nibble(i); cur = i
                z['values'] += len(b.out) - m; n, y1 = len(v), y
                while n: k = min(n, 8 - y1 % 8); size += 4 + k + k % 2; y1 += k; n -= k
        m = len(b.out)
        if att:
            groups = []
            for _, _, s, r, c, a in att:
                p = s << 10 | r << 5 | c
                if groups and p == groups[-1][0] + groups[-1][1] and a == groups[-1][2] and p % 32: groups[-1][1] += 1
                else: groups.append([p, 1, a])
            b.byte(len(groups)); assert len(groups) < 256
            for p, n, a in groups: b.byte(p & 255); b.byte((p >> 10) << 7 | (p >> 8 & 3) << 3 | a); b.gamma(n); size += n * 6
        z['colours'] += len(b.out) - m; m = len(b.out)
        if lines:
            b.byte(len(lines))
            for _, _, y, n, i in lines: b.byte(y - TOP); b.byte(i); b.gamma(n); size += (n + 1) // 2 * 6
        z['lines'] += len(b.out) - m; z['fixed'] += 2 + 2 * raster
        if raster:
            t = WINDOW - cost - 15; k = (t - 40) // 26; assert k > 0, cost; w = k | (t - 26 * k - 40) << 10; b.byte(w & 255); b.byte(w >> 8); size += 14
        return b.out, size + 2, cost


def pack():
    T = targets(); segs = sorted({tuple(int(q) for q in s) for ts in T.values() for t in ts if t.seg is not None for s in t.seg}); routines = {s: i for i, s in enumerate(segs)}; P = Packer(routines)
    tape = []                                                  # entries: ['pic', bytes, unpacked size, cycles, frames, raster, show, pieces, seen] or ['call', label] / ['label', x] / ['return']
    def emit(t, frames=None, limit=LIMIT, full=None):
        new = P.wanted(t) if full is None else full; pieces = P.writes(*new); frames = frames or t.frames; raster = int(not t.one); show = t.show
        if full is None and frames <= 6:                       # while everything moves, up to four bytes with one wrong dot each, or one byte with two, may wait
            for p in pieces:
                if p[1] == 'run' and len(p[5]) <= 4:
                    _, _, s_, c, y, v = p; q = slice(y, y + len(v)); old = P.bits[s_, q, c]
                    if all(bin(int(a) ^ b).count('1') <= 1 + (len(v) == 1) for a, b in zip(old, v)) and all(on_edge(new[0][s_, k], c, int(old[k - y])) for k in range(y, y + len(v))) and all(P.att[s_, k // 8, c] == new[1][s_, k // 8, c] for k in range(y, y + len(v))): new[0][s_, q, c] = old; P.skipped += 1
            pieces = P.writes(*new)
        parts = [pieces]
        if sum(p[0] for p in pieces) > limit:                  # too much for one frame: the upper part of the picture comes 1/50 s earlier than the lower one
            parts, top, shown = [], 0, []
            while top < 24:
                end = 24
                while True:
                    mid = P.rows(new, end); q = P.writes(*mid)
                    if sum(p[0] for p in q) <= limit: break
                    end -= 1
                parts.append(q); P.bits, P.att, P.ras = mid; shown.append(P.picture(raster, show)); top = end
            P.late += len(parts) - 1
        P.bits, P.att, P.ras = new; shown = shown if len(parts) > 1 else [P.picture(raster, show)]
        for i, part in enumerate(parts): f = 1 if i < len(parts) - 1 else frames - len(parts) + 1; assert f > 0; tape.append(['pic', part, f, raster, show, shown[i], now_[0]])
    def prepare(t):
        """a cut: the first picture of the next scene is drawn on the screen that nobody sees, during the last still pictures"""
        new = P.wanted(t); pieces = P.writes(*new); i = len(tape) - 1; load = {}
        while pieces:
            assert tape[i][0] == 'pic', 'no room for a cut'
            e = tape[i]; assert not e[3]
            if e[2] > 1: tape.insert(i + 1, ['pic', [], 1, e[3], e[4], e[5], e[6]]); e[2] -= 1; e = tape[i + 1]; i += 1     # split a still picture
            c = sum(p[0] for p in e[1])
            while pieces and c + pieces[-1][0] <= LIMIT: p = pieces.pop(); e[1].append(p); c += p[0]
            i -= 1
        P.bits, P.att, P.ras = new
    snap = lambda: (P.bits.copy(), P.att.copy(), P.ras.copy())
    for s in film.SHOTS:
        ts = T[s.name]; now_[0] = s.name
        if s.cut or s.name == 'two': prepare(ts[0])
        if s.loop:
            total, part = s.beats * BEAT, s.loop * BEAT; emit(ts[0]); start = snap(); rest_ = total - part; used, k = ts[0].frames, len(ts)
            if rest_ < part:                                   # the second time only the first pictures
                f = 0; k = 0
                while f < rest_: f += ts[k].frames; k += 1
                assert f == rest_
            tape.append(['call', s.name + 'A'])
            if k < len(ts): tape.append(['call', s.name + 'B'])
            blocks = [('A', ts[1:k])] + ([('B', ts[k:])] if k < len(ts) else [])
            body = []
            for n, q in blocks:
                keep = len(tape); [emit(t) for t in q]; body.append((s.name + n, tape[keep:])); del tape[keep:]
                if n == 'A': middle = snap()
            emit(ts[0], full=start); tape.append(['call', s.name + 'A']); subs.extend(body)
            P.bits, P.att, P.ras = middle
        else:
            for t in ts: emit(t)
    tape.append(['end']); entry = []
    for n, q in subs: tape += [['label', n], *q, ['return']]
    return tape, P, segs
subs = []; now_ = ['']


def main():
    tape, P, segs = pack(); size = [0]; big = 0; most = 0; lines = ['; written by gen/pack.py', f'TOP EQU {TOP}', f'LINES EQU {LINES}', f'TABLE EQU ${TABLE:04X}', f'WINDOW EQU {WINDOW}', f'PLAIN EQU {segs.index((0, 16, 16))}', ' MACRO ROUTINES'] + [f' ROUTINE {i},{s},{a},{b}' for i, (s, a, b) in enumerate(segs)] + [' ENDM']
    t = WINDOW - 15; k = (t - 40) // 26; idle = ' DW ' + ','.join(['pause', str(k)] + [f'pause{q}' for q in P.fill[t - 26 * k - 40]] + ['shown'])
    lines += [' MACRO PAUSES'] + [' DW ' + ','.join([f'pause{q}' for q in t] + ['shown'] * (5 - len(t))) for t in P.fill] + [' ENDM', ' MACRO IDLE', idle, ' ENDM', ' MACRO PICTURES', ' SLOT 3', f' ORG ${SPACE[0][1]:04X}', 'FIRSTPIC:']
    k = 0; free = SPACE[0][2]; per = {}
    def put(text, n):
        nonlocal k, free
        if n + 2 > free: lines.append(' DB 0,0'); k += 1; full = k >= len(SPACE); free = SPACE[min(k, 6)][2]; lines.extend([*([f' PAGE {SPACE[min(k, 6)][0]}'] if SPACE[min(k, 6)][0] != 5 else []), f' ORG ${SPACE[min(k, 6)][1]:04X}'])
        lines.extend(text); free -= n; size[0] += n
    for e in tape:
        if e[0] == 'pic':
            where = e[6]
            data, u, c = P.encode(e[1], e[2], e[3], e[4]); per[where] = per.get(where, 0) + len(data); big = max(big, u); most = max(most, c); assert e[2] < 256
            put([' DB ' + ','.join(str(x) for x in data[j:j + 40]) for j in range(0, len(data), 40)], len(data))
        elif e[0] == 'call': put([f' DB 0,1,{e[1]}_BANK', f' DW {e[1]}'], 5)
        elif e[0] == 'label': put([], 400); size[0] -= 400; free += 400; lines += [f'{e[1]}:', f'{e[1]}_BANK EQU {k}']
        elif e[0] == 'return': put([' DB 0,2'], 2)
        else: put([' DB 0,3'], 2)
    lines += [' ENDM', f'BIGGEST EQU {big}', ' MACRO PIECES'] + [f' DB {b if b != 5 else 0}' + chr(10) + f' DW {a}' for b, a, _ in SPACE] + [' ENDM']; open(here + '/../src/data.inc', 'w').write('\n'.join(lines) + '\n')
    print(P.count, f'{size[0]} bytes in {k + 1} banks, {free} free in the last; largest unpacked {big}; longest {most} cycles; {len(segs)} line routines; {P.late} pictures in parts, {P.skipped} small changes left out')
    print(per); assert k < len(SPACE), 'the memory is full'
    # the film as the machine has to show it, frame by frame
    order, sub = [], {}
    cur = None
    for e in tape:
        if e[0] == 'label': cur = sub.setdefault(e[1], [])
        elif e[0] == 'return': cur = None
        elif cur is not None: cur.append(e)
        else: order.append(e)
    flat = []
    for e in order: flat += sub[e[1]] if e[0] == 'call' else [e] if e[0] == 'pic' else []
    pics, index, last = [], [], {}
    for e in flat:
        key = id(e[5])
        if key not in last: last[key] = len(pics); pics.append(e[5])
        index += [last[key]] * e[2]
    np.savez_compressed('/tmp/clash_want.npz', pics=np.stack(pics), index=np.array(index)); print('frames', len(index), 'bars', len(index) / 96)


if __name__ == '__main__': main()
