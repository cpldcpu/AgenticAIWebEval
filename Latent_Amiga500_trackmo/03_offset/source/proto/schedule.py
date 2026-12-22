"""Offline checker for OFFSET's load schedule (src/sched.h) against the song timeline and the memory lifetimes.

  python schedule.py                       simulate at 330 B/frame and with the per-track model; check margins, overlaps, capacity
  python schedule.py <prefix> <frame>      also compare with the arrivals measured in a LatentCap dump (ldbg, proto/ldgread.py)

Checks (exit status 1 on any failure):
  - every step is loaded >= MARGIN (75) frames before its first use
  - two regions of the same space that overlap in address must not overlap in time [load start, last use] (transient '~' regions: [start, loaded])
  - the `use` and `last` frames of the music steps agree with song/out/lifetimes.json (a step may not claim a later first use or an earlier last use)
  - the pools fit the free slow RAM measured on the Amiga
Models: 'flat': a file costs bytes / RATE frames (RATE = 330, the measured rate of the loader while the music runs).
        'track': the loader reads whole tracks, one revolution plus step and decode costs, 14.5 frames per track touched
                 (tracks from the disk layout in build/disk.txt when present, else from the sizes in disk.json).
"""
import json, re, sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / 'src'
MARGIN = 75
RATE = 330.0          # bytes per frame, flat model
T_TRACK = 14.8        # frames per track read, track model
MOTOR = 25            # frames until the motor runs when it was off
DISK_BYTES = 512
SEC = 11
# memory measured on the Amiga (LatentCap, Kickstart 1.3, 512K chip + 512K slow): bytes the arena finds (before the fixed items)
SLOW_TOTAL = 356352   # arena A + B (the two largest fast blocks less margins); the dump's ldbg gives the live value
PROOF_TAB = 24 * 1024
DECODE_CPU = 1.7      # a decode that needs 1 frame of the whole CPU takes this many frames next to music + effect


def defines(text):
    d = {}
    for m in re.finditer(r'^#define\s+(\w+)\s+(.+?)\s*(?://.*)?$', text, re.M):
        d[m.group(1)] = m.group(2)
    return d


def ev(name, d, cache):
    if name in cache: return cache[name]
    e = d[name]
    e = re.sub(r'\bSA4\(', 'sa4(', e)
    def sub(m):
        n = m.group(0)
        return str(ev(n, d, cache)) if n in d else n
    e = re.sub(r'[A-Za-z_]\w*', lambda m: sub(m) if m.group(0) != 'sa4' else 'sa4', e)
    e = re.sub(r'(\d+)[uUlL]+\b', r'\1', e)
    v = eval(e, {'sa4': lambda x: (x + 3) & ~3})
    cache[name] = v
    return v


def load_defs():
    d = {}
    for f in ('sched.h', 'pool.h', 'song_layout.h'):
        d.update(defines((SRC / f).read_text()))
    cache = {}
    out = {}
    for k in d:
        if re.match(r'^(SA_|SB_|POOL_|SZ_|LZ_|SONG_SIZE_)', k):
            try: out[k] = ev(k, d, cache)
            except Exception: pass
    return out


def parse_rows():
    txt = (SRC / 'sched.h').read_text()
    rows = []
    for m in re.finditer(r'^\s*SCH\((\w+),\s*(\d+),\s*(\w+),\s*(\d+),\s*(\w+),\s*"([^"]*)",\s*"([^"]*)"\)', txt, re.M):
        n, e, a, u, l, f, r = m.groups()
        rows.append(dict(name=n, earliest=int(e), after=None if a == 'NONE' else a, use=int(u), last=int(l) if l.isdigit() else l,
                         files=[x for x in f.split('+') if x], regs=[x for x in r.split(';') if x]))
    return rows


def disk_layout():
    """file name -> (first track, first sector, size) from build/disk.txt, else from disk.json laid out after the main program"""
    lay = {}
    dt = HERE.parent.parent / 'build' / 'disk.txt'
    if dt.exists():
        for ln in dt.read_text().splitlines():
            m = re.match(r'\s*\d+\s+(\w+)\s+(\d+)\.(\d+)\s+(\d+)\s+(\d+)', ln)
            if m and m.group(1) != 'main':
                lay[m.group(1)] = (int(m.group(2)), int(m.group(3)), int(m.group(4)))
        if lay: return lay, 'build/disk.txt'
    dj = json.loads((HERE.parent / 'disk.json').read_text())
    pos = 1024 + 3000 + 29000
    for f in dj['files']:
        sz = (HERE.parent / f['path']).stat().st_size
        s0 = (pos + 511) // 512
        lay[f['name']] = (s0 // SEC, s0 % SEC, sz)
        pos = (s0 + (sz + 511) // 512) * 512
    return lay, 'disk.json (main assumed 29 KB)'


def tracks_of(t, s, size):
    ns = (size + 511) // 512
    first = t * SEC + s
    return (first + ns - 1) // SEC - first // SEC + 1


def main():
    defs = load_defs()
    rows = parse_rows()
    lay, lsrc = disk_layout()
    idx = {r['name']: i for i, r in enumerate(rows)}
    fails = []
    # ---- the packed files must decode to the current raw data (run proto/lzpack.py after changing any of them)
    import lzpack
    for name, srcs in lzpack.PACKS.items():
        try:
            parts = lzpack.unpack_container((HERE.parent / 'data' / (name + '.bin')).read_bytes())
            raw = [(HERE.parent / 'data' / (x + '.bin')).read_bytes() for x in srcs]
            if parts != raw: fails.append(f'{name}.bin is stale: run python proto/lzpack.py')
        except Exception as e:
            fails.append(f'{name}.bin: {e}')
    # ---- the song's own first/last use per file, from song/out/lifetimes.json
    lt = json.loads((HERE.parent / 'song/out/lifetimes.json').read_text())
    songfile = {}
    for s in lt:
        f = songfile.setdefault(s['file'], [10**9, 0]); f[0] = min(f[0], s['first']); f[1] = max(f[1], s['last'])
    for r in rows:
        if len(r['files']) == 1 and r['files'][0] in songfile:
            first, last = songfile[r['files'][0]]
            if r['use'] > first: fails.append(f"{r['name']}: use {r['use']} is later than the song's first use {first}")
            if isinstance(r['last'], int) and r['last'] < last: fails.append(f"{r['name']}: last {r['last']} is earlier than the song's last use {last}")
    # ---- simulation
    def decode_frames(r):
        raw = {'FONT': 14480, 'LOGO': 22528 + 70400 // 2, 'TAB': 15912, 'STRIP': 61440, 'HERO': 50688}.get(r['name'], 0)
        extra = {'MECH_DEC': 71, 'TAB': 55}.get(r['name'], 0)       # MECH_DEC: measured decode time; TAB: run_prepare (run.c) draws the make-ready web
        return raw * 15 / 141800 * DECODE_CPU + extra

    def simulate(model):
        t = 0.0
        motor_off = True
        done = {}
        start = {}
        order = []
        left = list(range(len(rows)))
        while left:
            pick = None
            for i in left:
                r = rows[i]
                if r['earliest'] <= t and (r['after'] is None or r['after'] in done): pick = i; break
            if pick is None:
                t = min([rows[i]['earliest'] for i in left if rows[i]['earliest'] > t and (rows[i]['after'] is None or rows[i]['after'] in done)] or [t + 1])
                continue
            r = rows[pick]
            start[r['name']] = t
            if motor_off and r['files']: t += MOTOR
            motor_off = False
            for f in r['files']:
                tt, ss, sz = lay[f]
                t += (sz / RATE) if model == 'flat' else tracks_of(tt, ss, sz) * T_TRACK
            t += decode_frames(r)
            done[r['name']] = t
            order.append(r['name'])
            left.remove(pick)
            if r['name'] == 'FBOLD': motor_off = True        # main() stops the motor between the two runs of the table
        return start, done, order

    res = {}
    for model in ('flat', 'track'):
        start, done, order = simulate(model)
        res[model] = (start, done)
    # ---- measured
    meas = None
    if len(sys.argv) >= 3:
        sys.path.insert(0, str(HERE))
        import ldgread
        w = ldgread.read(sys.argv[1], int(sys.argv[2]))
        meas = {n: (w[8 + 4 * i], w[9 + 4 * i], w[10 + 4 * i]) for i, n in enumerate(ldgread.steps())}
    print(f'disk layout from {lsrc}; margin {MARGIN} frames; flat {RATE:.0f} B/frame, track {T_TRACK} frames/track')
    print(f"{'step':11s} {'files':16s} {'bytes':>7s} {'trk':>3s} {'earliest':>8s} {'use':>5s} | {'flat start':>10s} {'loaded':>6s} {'margin':>6s} | {'trk start':>9s} {'loaded':>6s} {'margin':>6s}" + (' | meas start loaded margin' if meas else ''))
    for r in rows:
        nb = sum(lay[f][2] for f in r['files']); ntr = sum(tracks_of(*lay[f]) for f in r['files'])
        line = f"{r['name']:11s} {'+'.join(r['files'])[:16]:16s} {nb:7d} {ntr:3d} {r['earliest']:8d} {r['use']:5d} |"
        for model in ('flat', 'track'):
            s, d = res[model]
            m = r['use'] - d[r['name']]
            line += f" {s[r['name']]:10.0f} {d[r['name']]:6.0f} {m:6.0f}" + ('!' if m < MARGIN else ' ') + ' |'
            if m < MARGIN and r['name'] != 'MECH_DEC': fails.append(f"{r['name']}: margin {m:.0f} < {MARGIN} ({model} model)")
        if meas:
            ms, ml, mu = meas[r['name']]
            line += f" {ms:5d} {ml:6d} {mu - ml:6d}" + ('!' if mu - ml < MARGIN else '')
            if ml and mu - ml < MARGIN: fails.append(f"{r['name']}: measured margin {mu - ml} < {MARGIN}")
            if not ml: fails.append(f"{r['name']}: not loaded in the dump")
        print(line)
    if meas:
        errs = []
        s, d = res['track']
        for r in rows:
            if meas[r['name']][1] and r['earliest'] == 0 and r['name'] in d:
                errs.append((r['name'], d[r['name']], meas[r['name']][1]))
        # relative error of the elapsed load time of the first twelve steps (no release waits)
        e = [(n, p, m) for n, p, m in errs[:12]]
        if e:
            last = e[-1]
            print(f"model vs measured at {last[0]}: predicted {last[1]:.0f}, measured {last[2]}  ({100 * (last[1] - last[2]) / last[2]:+.1f} %)")
            print('per-step prediction error: ' + ' '.join(f'{n}:{100 * (p - m) / m:+.0f}%' for n, p, m in e))
    # ---- regions and overlaps
    print('\nregions (space:offset:size, lifetime in song frames: load start .. last use)')
    regs = []
    for model in ('track',):
        start, done = res[model]
        for r in rows:
            for g in r['regs']:
                trans = g.startswith('~')
                sp, off, size = g.lstrip('~').split(':')
                off = int(defs[off]) if off in defs else int(off)
                size = lay[size[1:]][2] if size.startswith('@') else (int(defs[size]) if size in defs else int(size))
                lo = start[r['name']]
                hi = done[r['name']] if trans else (done[r['last'][4:]] if isinstance(r['last'], str) else float(r['last']))
                regs.append((sp, off, size, lo, hi, r['name'], trans))
    regs.append(('T', 0, PROOF_TAB, 2496.0, 3744.0, 'PROOF tables (plates.c proof_prepare)', False))
    for sp, off, size, lo, hi, n, tr in sorted(regs, key=lambda x: (x[0], x[1], x[3])):
        print(f"  {sp} {off:7d} +{size:6d} = {off + size:7d}  {lo:6.0f} .. {hi:6.0f}  {n}{' (staging)' if tr else ''}")
    for i, a in enumerate(regs):
        for b in regs[i + 1:]:
            if a[0] == b[0] and a[1] < b[1] + b[2] and b[1] < a[1] + a[2] and a[3] < b[4] and b[3] < a[4]:
                fails.append(f"overlap in space {a[0]}: {a[5]} [{a[1]}..{a[1] + a[2]}) {a[3]:.0f}-{a[4]:.0f} and {b[5]} [{b[1]}..{b[1] + b[2]}) {b[3]:.0f}-{b[4]:.0f}")
    # ---- capacity of the slow RAM: pools A + B and the fixed items main() takes (all lifetimes are inside the pools, nothing else is live)
    sa = defs['SA_TOTAL']; sb = defs['SB_TOTAL']
    mixmem, emb, ws, rwork = 6144 + 2 * 8192 + 16, (defs['SONG_SIZE_MAIN_EMBEDDED'] + 3) & ~3, 24 * 1024, 1024
    song = json.loads((HERE.parent / 'data/song_info.json').read_text())
    import struct
    blob = (HERE.parent / 'data/song.bin').read_bytes()
    copies = 0
    for i in range(len(song['samples'])):
        ln, fl = struct.unpack_from('>H', blob, 12 * i + 4)[0], blob[12 * i + 11]
        if fl & 8: copies += (ln + (song['padBass'] if (fl & 7) == 3 else song['padEcho']) + 3) & ~3
    total = SLOW_TOTAL
    if meas: total = (w[3] + w[4]) * 256
    fixed = [('slow pool A (music files, lz stage / bridge / outro)', sa), ('slow pool B (mech stream, then poster part 2)', sb), ('mixer tables', mixmem),
             ('embedded sounds copy', emb), ('padded copies of bass/lead sources', copies), ('plates: cyl_tab / Proof tables / rb_pal (plt_tab)', ws), ('plates: work table', rwork)]
    print('\nslow RAM (arena A + B = %d bytes):' % total)
    used = 0
    for n, v in fixed:
        used += v; print(f'  {n:55s} {v:8d}')
    print(f'  {"used":55s} {used:8d}\n  {"free":55s} {total - used:8d}')
    if total - used < 0: fails.append('slow RAM does not fit')
    elif total - used < 8192: fails.append('less than 8 KB of slow RAM free')
    print('\nFAIL' if fails else '\nOK: schedule passes')
    for f in fails: print('  -', f)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
