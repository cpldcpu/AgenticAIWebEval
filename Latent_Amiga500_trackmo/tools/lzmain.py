"""LZ4-style packer for the main program of a trackmo (disk.json "main_pack": "lz"): tools/boot/stage2_lz.asm expands it
at about 14 cycles a byte where Shrinkler needs ~19 frames per packed KB. The stream format is that of 03_offset/source/proto/lzpack.py
(token, literals, u16 offset, extensions); the decoder stops when it has read the packed length.
  python lzmain.py <in> <out>
"""
import struct, sys

MINM = 4


def _ext(n):
    out = bytearray()
    while n >= 255:
        out.append(255); n -= 255
    out.append(n)
    return out


def encode(d: bytes) -> bytes:
    n = len(d)
    out = bytearray()
    head = {}
    prev = [-1] * n
    pos = anchor = 0

    def insert(i):
        if i + 3 < n:
            k = d[i:i + 4]
            prev[i] = head.get(k, -1)
            head[k] = i

    def find(i):
        best, boff = 0, 0
        if i + MINM > n:
            return 0, 0
        j = head.get(d[i:i + 4], -1)
        tries = 0
        while j >= 0 and i - j < 65536 and tries < 96:
            m = 0
            while i + m < n and d[j + m] == d[i + m]:
                m += 1
            if m > best:
                best, boff = m, i - j
                if m > 600:
                    break
            j = prev[j]
            tries += 1
        return (best, boff) if best >= MINM else (0, 0)

    def emit(lit_start, lit_end, mlen, moff):
        ll = lit_end - lit_start
        tok = (min(ll, 15) << 4) | (min(mlen - MINM, 15) if mlen else 0)
        out.append(tok)
        if ll >= 15:
            out.extend(_ext(ll - 15))
        out.extend(d[lit_start:lit_end])
        if mlen:
            out.extend(struct.pack('>H', moff))
            if mlen - MINM >= 15:
                out.extend(_ext(mlen - MINM - 15))

    while pos < n:
        m, o = find(pos)
        if m:
            # lazy: is the next position clearly better?
            insert(pos)
            m2, o2 = find(pos + 1) if pos + 1 < n else (0, 0)
            if m2 > m + 1:
                pos += 1
                continue
            emit(anchor, pos, m, o)
            for k in range(1, m):
                insert(pos + k)
            pos += m
            anchor = pos
        else:
            insert(pos)
            pos += 1
    if anchor < n or n == 0:
        emit(anchor, n, 0, 0)
    return bytes(out)




if __name__ == '__main__':
    d = open(sys.argv[1], 'rb').read()
    open(sys.argv[2], 'wb').write(encode(d))
