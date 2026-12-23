"""The song: patterns of 16 steps for three voices, the order of the bars, the instruments. One step = a quarter turn of the record."""
import re
NOTES = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}
NOTES.update({"Db": 1, "Eb": 3, "Gb": 6, "Ab": 8, "Bb": 10})


def note(s):
    m = re.match(r"([A-G][#b]?)(\d)$", s)
    return NOTES[m[1]] + 12 * int(m[2])


# ---- instruments: wave table entries (waveform, pitch): int = halftones above the note, "x1234" = absolute, None = the slide decides
ABS = []


def ab(v):
    if v not in ABS:
        ABS.append(v)
    return 0x80 | ABS.index(v)


K = [(0x81, 0x3A00), (0x41, 0x1500), (0x41, 0x0D00), (0x11, 0x0980), (0x11, 0x0700), (0x11, 0x0560), (0x11, 0x0450), (0x11, 0x0390), (0x11, 0x0310), (0x11, 0x02B0), (0x11, 0x0260)]
INS = {  # name: (wave table, loop to entry, AD, SR, pulse width hi, pulse sweep, gate steps)
    "KICK": ([(w, ab(f)) for w, f in K], 10, 0x00, 0xF6, 8, 0, 8),
    "BASS": ([(0x41, 0), (0x41, 0), (0x41, 0)], 1, 0x07, 0x84, 5, 40, 4),
    "ACID": ([(0x21, 0), (0x21, 0xFF)], 1, 0x00, 0xE3, 0, 0, 3),
    "LEAD": ([(0x41, 12), (0x41, 0), (0x21, 0), (0x41, 0xFF)], 3, 0x08, 0xA7, 3, 60, 4),
    "HAT": ([(0x81, ab(0xF000)), (0x81, ab(0xC000)), (0x81, ab(0xE800))], 1, 0x00, 0x62, 0, 0, 1),
    "OPEN": ([(0x81, ab(0xE000)), (0x81, ab(0xF000)), (0x81, ab(0xD000))], 1, 0x00, 0x94, 0, 0, 3),
    "CLAP": ([(0x81, ab(0x5000)), (0x81, ab(0x1800)), (0x81, ab(0x4400)), (0x81, ab(0x2600)), (0x81, ab(0x3000))], 4, 0x00, 0xE7, 0, 0, 3),
    "SNARE": ([(0x81, ab(0x4800)), (0x41, ab(0x1000)), (0x81, ab(0x3000)), (0x81, ab(0x2800))], 3, 0x00, 0xB5, 8, 0, 2),
    "CRASH": ([(0x81, ab(0xFF00)), (0x81, ab(0x7000)), (0x81, ab(0xA000)), (0x81, ab(0x8800))], 3, 0x00, 0xCB, 0, 0, 4),
    "RISE": ([(0x81, ab(v)) for v in range(0x0800, 0x9000, 0x0880)], 15, 0x90, 0xF6, 0, 0, 19),
    "ZIP": ([(0x41, ab(0x4000)), (0x41, ab(0x2400)), (0x41, ab(0x1500)), (0x41, ab(0x0D00))], 3, 0x00, 0x93, 4, 0, 3),
    "MINOR": ([(0x41, 0), (0x41, 3), (0x41, 7), (0x41, 12)], 0, 0x00, 0xA6, 4, 70, 4),
    "MAJOR": ([(0x41, 0), (0x41, 4), (0x41, 7), (0x41, 12)], 0, 0x00, 0xA6, 4, 70, 4),
}
DRUM = {"h": "HAT", "o": "OPEN", "c": "CLAP", "s": "SNARE", "x": "CRASH", "r": "RISE", "z": "ZIP"}

pats = [[0] * 16]


def pat(p):
    p = list(p)
    assert len(p) == 16, len(p)
    if p not in pats:
        pats.append(p)
    return pats.index(p)


def v0(s, bass=None):
    """k = kick, letters of the bass line: . rest, else a note name"""
    return pat([0 if t == "." else 1 if t == "k" else note(t) - 22 for t in s.split()])


def v1(s, up=0):
    """notes; ~ in front: slide, ! behind: accent"""
    out = []
    for t in s.split():
        if t == ".":
            out.append(0)
            continue
        n = note(t.strip("~!")) + up - 23
        assert 0 < n < 64, t
        out.append(n | (0x40 if t[0] == "~" else 0) | (0x80 if t[-1] == "!" else 0))
    return pat(out)


def v2(s, chord=None):
    """drums as letters, * = the chord (root, "m" or "M")"""
    out = []
    for t in s.replace(" ", ""):
        if t == ".":
            out.append(0)
        elif t == "*":
            n = note(chord[0]) - 37
            assert 8 <= n < 128, chord
            out.append(n | (0x80 if chord[1] == "M" else 0))
        else:
            out.append(1 + list(DRUM.values()).index(DRUM[t]))
    return pat(out)


bars = []       # (v0, v1, v2, cutoff, step of the cutoff per row, instrument of voice 1)


def bar(a, b=0, c=0, cut=40, lfo=0, ins="ACID"):
    bars.append((a, b, c, cut, lfo, ins))


def roll(r):    # kick on the beat, the bass answers in between
    return v0(f"k . {r} {r} k . {r} {r} k . {r} {r} k . {r} {r}")


ACID1 = "F2 F2! F3 . Ab2 F2 ~F3! Eb3 F2 . C3! F2 ~Ab2 Bb2 F3! ~Eb3"
ACID2 = "F2 F2! F3 . Ab2 F2 ~F3! Eb3 F2 C3 ~C4! Bb3 ~Ab3 F3 Eb3! ~C3"
FINE = "h.o.h.ohh.o.h.oh"
HATS = "h.oh h.oh h.oh h.oh"
CLAPS = "h.oh c.oh h.oh c.oh"


def drop_a():
    for i in range(4):                       # bass drum, bass, claps, a first line low in the filter
        bar(roll("F2"), v1(ACID1 if i % 2 == 0 else ACID2), v2(("x.oh c.oh h.oh c.oh" if i == 0 else CLAPS) if i < 3 else "h.oh c.oh h.oh cccc"), 10 + i * 10, 0)
    for i in range(4):
        bar(roll("F2") if i % 4 != 3 else v0("k . Ab2 Ab2 k . Bb2 Bb2 k . C3 C3 k . Eb3 Eb3"), v1(ACID1 if i % 2 == 0 else ACID2, 0 if i < 3 else 0), v2(CLAPS if i < 3 else "h.oh c.oh h.sh cs.s"), 50 + i * 16, 0)
    for i in range(8):                       # stabs on the off beats
        r, k = [("F3", "m"), ("F3", "m"), ("Db3", "M"), ("Eb3", "M")][i // 2]
        root = {"F3": "F2", "Db3": "Db2", "Eb3": "Eb2"}[r]
        bar(roll(root), v1(ACID1 if i % 2 == 0 else ACID2, {"F2": 0, "Db2": -4, "Eb2": -2}[root]) if root == "F2" else v1((ACID1 if i % 2 == 0 else ACID2), {"Db2": 8, "Eb2": 10}[root]),
            v2("h.*h c.*h h.*h c.*." if i < 7 else "h.*h c.*h s.ss ssss", (r.replace("3", "4"), k)), 90 if i < 4 else 120, 0 if i % 2 == 0 else 2)


def pre(n):
    for i in range(n):                       # what the needle finds before the right speed: the same groove, thinner
        left = n - i
        a = roll("F2")
        if left > 7:
            bar(a, 0, v2("h.h.h.h.h.h.h.h."), 30)
        elif left > 4:
            bar(a, v1(ACID1), v2(HATS), 20 + (7 - left) * 10)
        elif left > 1:
            bar(a, v1(ACID1 if i % 2 else ACID2), v2(CLAPS), 60 + (4 - left) * 30, 2)
        else:
            bar(v0("k . . . k . . . k . k . k k k k"), v1("F2 ~F3 F2 ~F3 F2 ~Ab3 F2 ~Ab3 F2 ~C4 F2 ~C4 F3 ~F4 F3 ~F4"), v2("s.s.s.s.ssssssss"), 150, 5)


def breakdown():
    CH = [("F4", "m"), ("Db4", "M"), ("Ab4", "M"), ("Eb4", "M")]
    LINE = ["C4 . . C4 . . Bb3 . Ab3 . . . C4 . ~F4 .", "Db4 . . Db4 . . C4 . Ab3 . . . F3 . ~Ab3 .",
            "C4 . . C4 . . Bb3 . Ab3 . . . C4 . ~Eb4 .", "Bb3 . . Bb3 . . C4 . Db4 . C4 . Bb3 . ~G3 ."]
    for i in range(4):
        bar(v0({0: "F2", 1: "Db2", 2: "Ab2", 3: "Eb2"}[i] + " . . . . . . . . . . . . . . ."), v1(LINE[i]), v2("*..*..*.*..*..*.", CH[i]), 30 + 25 * i, 2, "LEAD")
    bar(v0("k . . . k . . . k . . . k . . ."), v1(ACID1), v2("s...s...s...s..."), 60, 6)
    bar(v0("k . k . k . k . k k k k k k k k"), v1("F3 ~F4 F3 ~F4 F3 ~F4 F3 ~F4 Ab3 ~Ab4 Ab3 ~Ab4 C4 ~C5 C4 ~C5"), v2("s.s.s.s.ssssssss"), 110, 9)
    return LINE, CH


def drop_b(LINE, CH, n):
    ROOT = ["F2", "Db2", "Ab2", "Eb2"]
    for i in range(n):
        c = i % 4
        fill = i % 8 == 7
        d = "x.*h c.*h h.*h c.*h" if i % 8 == 0 else "h.*h c.*h h.*h c.*h" if not fill else "h.*h c.*h s.*s ssss"
        bar(roll(ROOT[c]), v1(LINE[c]), v2(d, (CH[c][0].replace("4", "4"), CH[c][1])), 150 if i < 8 else 185, 0 if i % 2 == 0 else 2, "LEAD")


def finale(n):
    for i in range(n):
        up = [0, 0, 8, 10][i // 2 % 4]
        root = ["F2", "F2", "Db2", "Eb2"][i // 2 % 4]
        bar(roll(root), v1(ACID1 if i % 2 == 0 else ACID2, up), v2(CLAPS if i < n - 1 else "h.oh c.oh s.ss ssss"), 120 + 10 * (i % 8), 3)
