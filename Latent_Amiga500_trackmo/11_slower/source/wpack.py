"""Packer for stored pictures (432 x 256 x 5, interleaved), read and written down the columns of words, plane by plane.
Every column of a plane: control words, then 0. n = 1..120: n words follow; -n: copy n words from the address (next word, signed bytes) away."""
import struct, sys, numpy as np
W, H, P, STEP = 27, 256, 5, 270; MOST = 120; LEAST = 3
def encode(d):
    w = np.frombuffer(d, '>u2').reshape(H, P, W).transpose(1, 2, 0).reshape(-1).tolist(); n = len(w); head = {}; prev = [-1] * n; m = [None] * n
    addr = lambda i: (i >> 8) // W * W * 2 + (i >> 8) % W * 2 + (i & 255) * STEP
    for i in range(n):
        end = H - (i & 255)
        if end < 2: continue
        k = (w[i], w[i + 1]); j = head.get(k, -1); best = 0; tries = 0
        while j >= 0 and tries < 500:
            o = addr(j) - addr(i)
            if -32768 <= o <= 32767:
                l = 2; most = min(end, H - (j & 255), MOST)
                while l < most and w[j + l] == w[i + l]: l += 1
                if l > best: best, off = l, o
            j = prev[j]; tries += 1
        prev[i] = head.get(k, -1); head[k] = i
        if best >= LEAST: m[i] = (best, off)
    out = []
    for c in range(0, n, H):
        INF = 1e9; lit = [INF] * (H + 1); free = [INF] * (H + 1); lit[H] = free[H] = 0; use = [0] * H; at = c
        for i in range(H - 1, -1, -1):
            lit[i] = 1 + min(lit[i + 1], free[i + 1]); a = lit[i] + 1.; u = 0
            if m[c + i]:
                for l in range(LEAST, m[c + i][0] + 1):
                    if 2.4 + free[i + l] < a: a = 2.4 + free[i + l]; u = l
            free[i] = a; use[i] = u
        run = []; i = 0
        def flush():
            if run: out.append(len(run)); out.extend(run); run.clear()
        while i < H:
            if use[i] and (not run or free[i] <= lit[i]): flush(); out += [65536 - use[i], m[c + i][1] & 65535]; i += use[i]
            else:
                run.append(w[c + i]); i += 1
                if len(run) == MOST: flush()
        flush(); out.append(0)
    b = struct.pack('>%dH' % len(out), *out); assert decode(b) == d; return b
def decode(b):
    w = struct.unpack('>%dH' % (len(b) // 2), b); o = [0] * (W * H * P); i = 0
    for c in range(W * P):
        a = c
        while w[i]:
            if w[i] <= MOST:
                for v in w[i + 1:i + 1 + w[i]]: o[a] = v; a += STEP // 2
                i += 1 + w[i]
            else:
                e = (w[i + 1] ^ 32768) - 32768
                for _ in range(65536 - w[i]): o[a] = o[a + e // 2]; a += STEP // 2
                i += 2
        i += 1; assert a == c + W * P * H
    return struct.pack('>%dH' % len(o), *o)
