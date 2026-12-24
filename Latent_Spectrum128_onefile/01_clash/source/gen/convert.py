"""Renders the dance, solves the colours, and writes what the player needs: src/data.inc.
The player draws a picture by pointing SP at a list and executing RET: routine, address, values; routine, address, values; ...; `shown`. One call
covers up to eight lines of one cell, only what changes is in the list, and pauses fill it up so that every list takes WINDOW cycles.
A packed picture: how many frames it stays (0: go on in the next bank, 255: go on at `again`), the number of calls for the first screen, two
bytes and the values for each, the same for the second screen, the length of the rest and the rest of the list as it is."""
import itertools, numpy as np, os, subprocess, sys, tempfile
from multiprocessing import Pool
from dance import frame, LOOP
START = 165; SWAY = 50; N = START + SWAY; TOP, LINES = 20, 160    # 25 pictures per second, then 12.5 for the swaying
TIMES = [i / 25 for i in range(START)] + [START / 25 + i * LOOP / SWAY for i in range(SWAY)]
WINDOW = 14100
ATTR = np.array([0x42, 0x45, 0x55], np.uint8)                  # black and red, black and cyan, red and cyan
TABLE = 0xB000                                                 # one address per line, see main.asm
PAGE = 0x9C                                                    # the first line routine; one page each
here = os.path.dirname(os.path.abspath(__file__)); BANKS = [0, 1, 3, 4, 6, 7]                                      # bank 7 only behind its screen


def one(i): return frame(TIMES[i])


def solve(F, *mode):
    with tempfile.TemporaryDirectory() as d:
        F.tofile(d + '/in'); subprocess.run(['gcc', '-O3', '-march=native', '-o', d + '/solve', here + '/solve.c'], check=True)
        print((mode or ('two screens',))[0], subprocess.run([d + '/solve', d + '/in', d + '/out', *mode], check=True, capture_output=True, text=True).stdout.split('\n')[-2])
        r = np.fromfile(d + '/out', np.uint8).reshape(len(F), -1)
    return dict(bits=r[:, :12288].reshape(-1, 2, 192, 32), att=ATTR[r[:, 12288:13824].reshape(-1, 2, 24, 32)], seg=r[:, 13824:14400].reshape(-1, 192, 3), seen=r[:, 14400:].reshape(-1, 192, 256))


def main():
    with Pool() as p: F = np.stack(p.map(one, range(N), 8))
    good, plain = solve(F), solve(F, 'naive')
    routines = sorted({tuple(int(q) for q in s) for g in (good, plain) for s in g['seg'][:, TOP:TOP + LINES].reshape(-1, 3)}); index = {s: i for i, s in enumerate(routines)}
    out = {}
    order = [('clash', i, 0) for i in range(START + SWAY // 2)] + [('open', i, i - START - SWAY // 2) for i in range(START + SWAY // 2, N)] + [('loop', i, 999) for i in range(START, N)]

    state = [np.zeros((2, 192, 32), np.uint8), np.stack([np.full((24, 32), ATTR[0]), np.full((24, 32), ATTR[1])]), np.full(192, index[(0, 16, 16)])]
    def picture(kind, i, k):
        bits, att, ras = [s.copy() for s in state]
        for r in range(24):
            y = slice(r * 8, r * 8 + 8); new = kind == 'loop' or (kind == 'open' and k >= abs(r - 9) * 1.6); g = good if new else plain
            for s in range(2):
                if s and not new: continue
                bits[s, y] = g['bits'][i, s, y]; att[s, r] = g['att'][i, s, r]
            ras[y] = [index.get(tuple(int(q) for q in t), 0) for t in g['seg'][i, y]]
        return [bits, att, ras]

    def encode(a, b, hold, rows=range(24)):                    # the packed picture that turns state a into state b, as text
        down, rest, cost, ras, size = [[], []], [], 0, a[2].copy(), 0
        for r in rows:
            for s in range(2):
                base = 0xC000 if s else 0x4000
                for c in range(32):
                    d = np.where(a[0][s, r * 8:r * 8 + 8, c] != b[0][s, r * 8:r * 8 + 8, c])[0]
                    if len(d):
                        y = d[0]; n = d[-1] - d[0] + 1; down[s] += [(n - 1) << 5 | (r >> 3) << 3 | y, (r & 7) << 5 | c] + [int(q) for q in b[0][s, r * 8 + y:r * 8 + y + n, c]]
                        cost += 20 + (16 * n + 1 if n % 2 else 16 * n - 4); calls[s] += 1; size += 4 + n + n % 2
                c = 0
                while c < 32:
                    if a[1][s, r, c] != b[1][s, r, c]:
                        two = c < 31 and a[1][s, r, c + 1] != b[1][s, r, c + 1]
                        rest += [f'side{1 + two}', base + 0x1800 + r * 32 + c, int(b[1][s, r, c]) | (int(b[1][s, r, c + 1]) << 8 if two else 0)]; cost += 48 if two else 37; c += two
                    c += 1
            for y in range(r * 8, r * 8 + 8):
                if ras[y] != b[2][y] and TOP <= y < TOP + LINES:
                    two = y < TOP + LINES - 1; rest += [f'line{1 + two}', TABLE + 1 + (y - TOP) * 2, PAGE + int(b[2][y]) | ((PAGE + int(b[2][y + 1])) << 8 if two else 0)]; cost += 56 if two else 37
                    ras[y:y + 1 + two] = b[2][y:y + 1 + two]
        rest += pause(WINDOW - cost) + ['shown']; assert max(calls) < 256
        one = [hold, calls[0]] + down[0] + [calls[1]] + down[1]; two = [len(rest) * 2] + rest
        text = [f' {op} ' + ','.join(str(q) for q in l[j:j + 32]) for op, l in (('DB', one), ('DW', two)) for j in range(0, len(l), 32)]
        packed = 5 + len(down[0]) + len(down[1]) + len(rest) * 2; calls[:] = [0, 0]
        return text, packed, size + len(rest) * 2, cost
    calls = [0, 0]

    fill = {}                                                  # the shortest pauses that add up to a number of cycles
    for n in range(5):
        for t in itertools.combinations_with_replacement((10, 14, 16, 17), n): fill.setdefault(sum(t), t)
    def pause(t):
        for k in range((t - 15) // 26, 0, -1):
            if t - 15 - 26 * k in fill: return ['pause', k] + [f'pause{q}' for q in fill[t - 15 - 26 * k]]
        raise ValueError(f'the picture is {-t} cycles too long')

    packets, mark, prev = [], 0, None
    for kind, i, k in order:
        new = picture(kind, i, k); hold = 2 if i < START else 4
        if kind == 'loop' and i == START: mark = len(packets)
        if not packets:
            for q in range(4): packets.append(encode(state, new, 2, range(q * 6, q * 6 + 6)))
        else: packets.append(encode(state, new, hold))
        state = new
    size = [p[1] for p in packets]; big = max(p[2] for p in packets); cost = [p[3] for p in packets]
    print(f'{len(packets)} pictures, {sum(size)} bytes: before the loop {sum(size[:mark])}, loop {sum(size[mark:])}; largest {max(size)}, unpacked {big}; longest {max(cost)} cycles; {len(routines)} line routines')
    lines = [f'; written by gen/convert.py', f'TOP EQU {TOP}', f'LINES EQU {LINES}', f'TABLE EQU ${TABLE:04X}', f'PAGE0 EQU ${PAGE:02X}', f'BIGGEST EQU {big}', f'WINDOW EQU {WINDOW}', f'PLAIN EQU {index[(0, 16, 16)]}', ' MACRO ROUTINES']
    lines += [f' ROUTINE {i},{s},{a},{b}' for i, (s, a, b) in enumerate(routines)] + [' ENDM', ' MACRO PICTURES', ' SLOT 3', ' PAGE 0', ' ORG $C000']
    bank, room = 0, 16384
    for n, p in enumerate(packets):
        if p[1] + 1 > room: lines.append(' DB 0'); bank += 1; last = BANKS[bank] == 7; room = 16384 - 0x1B00 * last; lines += [f' PAGE {BANKS[bank]}', ' ORG $DB00' if last else ' ORG $C000']
        if n == mark: lines += ['again:', f'AGAINBANK EQU {bank}']
        lines += p[0]; room -= p[1]
    lines += [' DB 255', ' ENDM', ' MACRO IDLE', ' DW ' + ','.join(str(q) for q in pause(WINDOW) + ['shown']), ' ENDM']; print('banks used', bank + 1, 'free in the last', room)
    os.makedirs(here + '/../src', exist_ok=True); open(here + '/../src/data.inc', 'w').write('\n'.join(lines) + '\n')
    # what the machine has to show, to compare with the emulator
    want = [plain['seen'][i] if k == 'clash' else good['seen'][i] if k == 'loop' else np.concatenate([(good if d >= abs(r - 9) * 1.6 else plain)['seen'][i, r * 8:r * 8 + 8] for r in range(24)]) for k, i, d in order]
    np.savez_compressed('/tmp/zx/want.npz', want=np.stack(want), true=F)


if __name__ == '__main__': main()
