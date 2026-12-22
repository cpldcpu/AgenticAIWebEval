"""Fast packer for the flat image data (plate art, tables, fonts): an LZ4-style byte format that the 68000 decodes in a few
cycles a byte (src/lzdec.asm), so a file loaded in the background costs the CPU only a frame or two to expand. Not for the music
samples (raw) and not Shrinkler (too slow here).

Stream: sequences of  token, [literal length extension], literals, offset (u16 big-endian), [match length extension].
  token = literal count (high nibble, 15 = more) | (match length - 4) (low nibble, 15 = more); an extension is bytes of 255 until a byte < 255.
  The last sequence has only literals; the decoder stops when it has read the whole packed length.
Container of one disk file (what lz_load in sched.c reads): u16 n, then n x (u32 packed, u32 raw), then the n streams.

  python lzpack.py            builds every pack listed in PACKS below into ../data/pk_*.bin and prints the sizes
  python lzpack.py check      also unpacks them again and compares
"""
import struct, sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / 'data'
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


def decode(s: bytes, rawsize: int) -> bytes:
    out = bytearray()
    i = 0
    while i < len(s):
        tok = s[i]; i += 1
        ll = tok >> 4
        if ll == 15:
            while True:
                b = s[i]; i += 1; ll += b
                if b != 255: break
        out += s[i:i + ll]; i += ll
        if i >= len(s):
            break
        off = (s[i] << 8) | s[i + 1]; i += 2
        ml = (tok & 15) + MINM
        if (tok & 15) == 15:
            while True:
                b = s[i]; i += 1; ml += b
                if b != 255: break
        for _ in range(ml):
            out.append(out[-off])
    assert len(out) == rawsize, (len(out), rawsize)
    return bytes(out)


def container(parts):
    streams = [encode(p) for p in parts]
    hdr = struct.pack('>H', len(parts)) + b''.join(struct.pack('>II', len(s), len(p)) for s, p in zip(streams, parts))
    return hdr + b''.join(streams), streams


def unpack_container(c):
    n = struct.unpack_from('>H', c, 0)[0]
    pos = 2 + 8 * n
    res = []
    for k in range(n):
        pl, rl = struct.unpack_from('>II', c, 2 + 8 * k)
        res.append(decode(c[pos:pos + pl], rl)); pos += pl
    return res


# pack name -> the raw files (data/<name>.bin) it holds, in order
PACKS = {
    'pk_font_text': ['font_text'],
    'pk_logo': ['plt_logo_yt', 'plt_logo_pk'],
    'pk_cyl_tab': ['cyl_tab'],
    'pk_strip': ['cyl_strip_y', 'cyl_strip_t', 'cyl_strip_p', 'cyl_strip_k'],
    'pk_hero': ['plt_hero_y', 'plt_hero_t', 'plt_hero_p', 'plt_hero_k'],
}

if __name__ == '__main__':
    chk = len(sys.argv) > 1 and sys.argv[1] == 'check'
    for name, srcs in PACKS.items():
        parts = [(DATA / (s + '.bin')).read_bytes() for s in srcs]
        c, st = container(parts)
        (DATA / (name + '.bin')).write_bytes(c)
        raw = sum(map(len, parts))
        print(f'{name:14s} {raw:7d} -> {len(c):6d}  ({100 * len(c) / raw:4.1f}%)  streams ' + ' '.join(str(len(s)) for s in st))
        if chk:
            assert unpack_container(c) == parts, name
    if chk:
        print('all unpack equal')
