"""What happens when. Times are frames; the speed of the record is simulated exactly as on the C64, so that the record is aligned at the drop."""
import song

BAR = 80                                         # steps of music = figures passed = frames at speed 1
RPM = 150.375                                    # speed 1.0 at 50.125 pictures a second


def fx(v):                                       # 8.16 signed, little-endian
    n = round(v * 65536)
    return [n & 255, (n >> 8) & 255, (n >> 16) & 255]


class Story:
    def __init__(self):
        self.ev, self.t = {}, 0
        self.marks = []
        self.speed = []                          # (frame, "s"/"a", value in 1/65536)

    def at(self, t, *b):
        self.ev.setdefault(t, []).append(list(b))

    def set(self, t, v):
        n = round(v * 65536); self.speed.append((t, "s", n)); self.at(t, 1, *fx(v))

    def acc(self, t, a):
        n = round(a * 65536); self.speed.append((t, "a", n)); self.at(t, 2, n & 255, (n >> 8) & 255, (n >> 16) & 255)

    def text(self, t, n): self.at(t, 3, n)
    def paint(self, t, w, m, k): self.at(t, 4, w, m % 60, k % 60)
    def ramp(self, t, n): self.at(t, 5, n)
    def kick(self, t, n): self.at(t, 6, n)
    def side(self, t): self.at(t, 7, 1)
    def radius(self, t, r, ry=None): self.at(t, 8, r, ry or r)
    def view(self, t, v): self.at(t, 14, v)
    def seek(self, t, bar): self.at(t, 9, bar)
    def dim(self, t, v): self.at(t, 10, *v)
    def figs(self, t, on): self.at(t, 11, 255 if on else 0)
    def align(self, t): self.at(t, 12)
    def foley(self, t, v): self.at(t, 15, v)         # 1 hum, 2 crackle, 8 the needle touches down
    def panel(self, t, num, txt, logo): self.at(t, 13, num, txt, logo)

    def simulate(self, end):
        """angle in 1/65536 of a sector after each frame: turn() runs after the script of the same frame"""
        ang, spd, acc, out = 0, 0, 0, []
        ev = {}
        for t, k, v in self.speed:
            ev.setdefault(t, []).append((k, v))
        for t in range(end):
            for k, v in ev.get(t, []):
                if k == "s": spd = v
                else: acc = v
            spd += acc
            ang += spd
            out.append((ang, spd))
        return out


FULL = [2, 2, 2, 3, 3, 3, 3, 3, 3, 0, 0, 0, 4]
DARK = [0] * 13
TEXTS = []


def T(*lines):
    TEXTS.append(lines)
    return len(TEXTS)


def build():
    s = Story()
    # ---- 0: the record lies still
    s.at(0, 12)
    s.dim(0, DARK); s.ramp(0, 0); s.kick(0, 0); s.figs(0, 0)
    s.paint(1, 1, 2, 4)
    s.text(20, T("TWENTY LITTLE", "PEOPLE PAINTED", "ON A RECORD."))
    s.panel(1, 0, 15, 0)
    s.ramp(60, 1); s.dim(60, FULL); s.panel(60, 11, 15, 12)
    s.figs(110, 1); s.foley(60, 1)
    s.text(200, T("NOT ONE OF", "THEM CAN MOVE."))
    # ---- the three speeds of the house
    t33 = 330
    s.foley(t33 - 14, 8); s.foley(t33, 2)
    s.set(t33, 33.3333 / RPM); s.panel(t33, 15, 15, 12); s.text(t33, T("33.")); s.kick(t33, 3)
    t45 = t33 + 300
    s.set(t45, 45 / RPM); s.text(t45, T("45.")); s.ramp(t45, 2); s.panel(t45, 14, 3, 14)
    t78 = t45 + 250
    s.set(t78, 78 / RPM); s.text(t78, T("78.", "THAT IS WHERE", "RECORDS END.")); s.ramp(t78, 3); s.kick(t78, 4); s.panel(t78, 8, 7, 8)
    up = t78 + 260
    s.text(up, T("BUT TURN IT", "FASTER..."))
    best = None
    # ---- faster, until one figure passes per picture: search durations that end on a bar line, record upright
    for n in range(420, 520):
        for hold in range(0, 60):
            pass
        a = (65536 - round(78 / RPM * 65536)) / n
        ai = int(a)
        t = Story(); t.speed = list(s.speed)
        t.speed += [(up, "a", ai), (up + n, "a", 0)]
        sim = t.simulate(up + n)
        ang, spd = sim[-1]
        # creep: a constant speed slightly below 1 that ends exactly aligned
        for creep in range(60, 170):
            need = (-(ang)) % (BAR * 65536)
            v = need / creep
            if .965 * 65536 < v < .985 * 65536 and v == int(v) and v > spd * .97:
                best = best or (n, ai, creep, int(v))
        if best: break
    assert best, "no alignment"
    n, ai, creep, v = best
    s.acc(up, ai / 65536); s.acc(up + n, 0); s.set(up + n, v / 65536)
    s.speed[-3:] = [(up, "a", ai), (up + n, "a", 0), (up + n, "s", v)]
    lock = up + n + creep
    s.text(up + 230, T("FASTER..."))
    s.text(up + n - 20, T("NOW LOOK."))
    s.set(lock, 1.0)
    sim = s.simulate(lock)
    ang = sim[-1][0]
    assert ang % (BAR * 65536) == 0, ang
    pre = ang // (BAR * 65536)
    song.bars.clear()
    song.pre(pre)
    s.marks.append(("lock", lock, pre))
    # ---- 150: they dance
    song.drop_a()
    L = lock
    s.at(L, 12); s.foley(L, 0)
    s.ramp(L, 4); s.kick(L, 6); s.paint(L, 1, 1, 7); s.panel(L, 1, 3, 14); s.text(L, T("150.", "HELLO."))
    s.text(L + 2 * BAR, T("ONE FIGURE", "PER PICTURE,", "50 A SECOND."))
    s.paint(L + 4 * BAR, 4, 20, 20); s.ramp(L + 4 * BAR, 5); s.panel(L + 4 * BAR, 13, 13, 5)
    s.text(L + 5 * BAR, T("THE STROBE IS", "YOUR SCREEN."))
    s.paint(L + 8 * BAR, 2, 2, 11); s.ramp(L + 8 * BAR, 6); s.panel(L + 8 * BAR, 10, 7, 4)
    s.text(L + 8 * BAR, T("NOBODY MOVES.", "THE RECORD", "TURNS."))
    s.text(L + 11 * BAR, T("A LITTLE MORE:"))
    p = L + 12 * BAR                             # 1/40 faster for two bars and a half: they walk around; then as much slower
    s.set(p, 1 + 5 / 200); s.set(p + 200, 1 - 5 / 120); s.set(p + 320, 1.0)
    s.paint(p, 4, 20, 40); s.ramp(p, 4); s.panel(p, 3, 1, 14)
    s.text(p, T("THEY WALK", "AROUND."))
    s.text(p + 200, T("AND BACK."))
    # ---- breakdown, and then the hand on the record
    B = L + 16 * BAR
    LINE, CH = song.breakdown()
    s.ramp(B, 0); s.dim(B, DARK); s.panel(B, 6, 14, 6); s.kick(B, 0)
    s.text(B, T("LIGHTS OUT."))
    s.view(B + 3, 1)
    s.radius(B + 40, 81, 60)
    s.view(B + 61, 2); s.text(B + 60, T("STAND UP!"))
    s.radius(B + 61, 90, 40)
    s.set(B + 80, 1 + 1 / 40); s.set(B + 80 + 200, 1 - 1 / 40); s.set(B + 80 + 400, 1.0)
    s.text(B + 2 * BAR, T("THIS IS THE", "SAME PICTURE", "FROM THE SIDE."))
    s.radius(B + 4 * BAR - 10, 81, 60)
    s.view(B + 4 * BAR + 10, 1); s.radius(B + 4 * BAR + 10, 81)
    s.text(B + 4 * BAR, T("AND LIE DOWN."))
    s.view(B + 4 * BAR + 40, 0); s.kick(B + 4 * BAR + 40, 5); s.dim(B + 4 * BAR + 40, FULL); s.ramp(B + 4 * BAR + 40, 5); s.paint(B + 4 * BAR + 41, 2, 1, 6)
    s.text(B + 5 * BAR, T("WAIT FOR IT."))
    E = B + 6 * BAR
    # the drop does not come: the record is stopped and pulled back
    s.panel(E, 2, 10, 2); s.text(E, T("REWIND!"))
    s.acc(E, -.11); s.acc(E + 30, 0); s.side(E + 34)
    s.set(E + 110, -.9); s.set(E + 130, 0)
    s.kick(E, 0)
    F = E + 170
    first_b = pre + 22
    song.drop_b(LINE, CH, 16)
    s.seek(F, first_b); s.at(F, 12); s.set(F, 1.0)
    s.kick(F, 7); s.ramp(F, 8); s.panel(F, 7, 7, 8); s.paint(F, 3, 20, 7); s.text(F, T("SIDE B: RUN!"))
    s.marks.append(("side B", F, first_b))
    s.set(F + 2 * BAR, 1 + 1 / 16); s.set(F + 4 * BAR, 1.0)
    s.text(F + 4 * BAR, T("THEY RUN AND", "STAY WHERE", "THEY ARE."))
    s.paint(F + 4 * BAR, 1, 1, 8); s.ramp(F + 4 * BAR, 9); s.panel(F + 4 * BAR, 13, 1, 5)
    s.paint(F + 8 * BAR, 4, 20, 19); s.ramp(F + 8 * BAR, 6); s.panel(F + 8 * BAR, 10, 7, 4)
    s.set(F + 8 * BAR, 1 + 1 / 16); s.set(F + 12 * BAR, 1.0)
    s.text(F + 8 * BAR, T("GO!"))
    s.paint(F + 12 * BAR, 2, 3, 9); s.ramp(F + 12 * BAR, 8); s.panel(F + 12 * BAR, 7, 7, 8)
    # ---- 300: two figures per picture
    D = F + 16 * BAR
    song.finale(12)
    s.set(D, 2.0); s.text(D, T("300.", "TWO FIGURES", "PER PICTURE.")); s.ramp(D, 9); s.panel(D, 1, 1, 13); s.paint(D, 4, 20, 20)
    s.set(D + 160, 1.0); s.ramp(D + 160, 4); s.panel(D + 160, 3, 3, 14); s.paint(D + 160, 1, 1, 7)
    s.text(D + 160, T("LAST ONES."))
    # ---- somebody pulls the plug
    X = D + 160 + 8 * BAR
    s.text(X, T(""))
    s.foley(X, 2)
    s.acc(X, -1 / 300); s.acc(X + 300, 0); s.set(X + 300, 0)
    s.kick(X, 3); s.ramp(X + 60, 1); s.panel(X + 60, 15, 15, 12); s.paint(X + 200, 1, 2, 4)
    s.text(X + 330, T("NOBODY MOVED."))
    s.text(X + 520, T("LOCKED GROOVE.", "", "LATENT 2026."))
    s.text(X + 700, T("ALL BY", "CLAUDE OPUS", "IN CLAUDE CODE"))
    s.marks.append(("stop", X + 300, 0))
    s.end = X + 850
    return s, pre


def encode(s):
    out, last = [], None
    times = sorted(s.ev)
    assert times[0] == 0
    for i, t in enumerate(times):
        for c in s.ev[t]:
            out += c
        nxt = times[i + 1] if i + 1 < len(times) else t + 60000
        d = nxt - t
        assert 0 < d < 65536
        out += [0, d & 255, d >> 8]
    out += [0, 255, 255]
    return out


if __name__ == "__main__":
    s, pre = build()
    print(s.marks, "end", s.end, s.end / 50.125)
