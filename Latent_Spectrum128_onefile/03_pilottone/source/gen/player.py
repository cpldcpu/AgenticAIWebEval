"""The music player in Python, frame by frame like src/music.asm: for the parts in which the lines leave no time for the player"""
import os, re
here = os.path.dirname(os.path.abspath(__file__))
def load():
    mem, lab, words = [], {}, []
    for l in open(here + '/../src/song.inc'):
        m = re.match(r'(\w+):(.*)', l); body = l
        if m: lab[m[1]] = len(mem); body = m[2]
        for d in re.findall(r'D([BW]) ([^\n]*)', body):
            for v in d[1].split(','):
                if d[0] == 'B': mem.append(int(v) & 255)
                else:
                    if v.isdigit(): mem += [int(v) & 255, int(v) >> 8]
                    else: words.append((len(mem), v)); mem += [0, 0]
    for at, v in words: a = lab[v] + 0x100; mem[at], mem[at + 1] = a & 255, a >> 8
    return mem, lab
MEM, LAB = load(); W = lambda a: MEM[a] | MEM[a + 1] << 8
class Voice:
    def __init__(v, order, bar): v.order = LAB[order] + 3 * bar; v.ptr = None; v.wait = 1; v.len = 0; v.inst = v.step = v.note = v.trans = v.quiet = v.age = v.on = 0
    def play(v, regs, i):
        v.wait = (v.wait - 1) & 255
        if v.wait == 0:
            while 1:
                if v.ptr is None: b = 255
                else: b = MEM[v.ptr]; v.ptr += 1
                if b < 0x60: v.note = (b + v.trans) & 255; v.on = 1; v.age = 0; v.step = v.inst + 2; break
                if b < 0x80: v.inst = W(LAB['instruments'] + 2 * (b - 0x60)) - 0x100
                elif b < 0xC0: v.len = 2 * (b - 0x7F)
                elif b == 0xC0: v.on = 0; break
                elif b < 0xFF: v.quiet = b & 15
                else:
                    a = W(v.order)
                    if a >> 8 == 0: v.on = 0; v.wait = 0; return
                    v.trans = MEM[v.order + 2]; v.order += 3; v.ptr = a - 0x100
            v.wait = v.len
        if not v.on: regs[8 + i] = 0; return
        while MEM[v.step] == 255: v.step += 1; v.step += MEM[v.step] - 256
        b, c, n = MEM[v.step:v.step + 3]; v.step += 3
        if b & 32: regs[6] = n
        if b & 16: regs[7] &= ~(1 << i)
        if b & 32: regs[7] &= ~(8 << i)
        per = W(LAB['periods'] + 2 * ((v.note + c) & 127)); v.age = min(255, v.age + 1)
        if v.age >= MEM[v.inst]: per += [0, 1, 2, 1, 0, -1, -2, -1][(v.age - MEM[v.inst]) & 7] * MEM[v.inst + 1]
        regs[2 * i], regs[2 * i + 1] = per & 255, per >> 8 & 255; regs[8 + i] = max(0, (b & 15) - v.quiet)
def record(bar, frames, skip=0):
    V = [Voice(f'order_{c}', bar) for c in 'abc']; regs = [0] * 11; out = []
    for f in range(frames):
        regs[7] = 0x3F
        for i, v in enumerate(V): v.play(regs, i)
        if f >= skip: out.append(bytes(regs))
    return out
