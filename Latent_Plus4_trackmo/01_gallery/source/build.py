"""GALLERY's build: resident part, rooms, packed pieces, the script on the disk, the disk image. build.py [--only ROOM,...] [--fast]
Rooms: rooms/NAME/main.s and link.cfg; each memory area with a file is one piece, packed on its own. show.py says in which order."""
import hashlib, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); T = os.path.abspath(os.environ.get('P4TOOLS', '../../../plus4_work/tools')); EXE = '.exe' if os.name == 'nt' else ''
CA, LD, EXO = T + '/cc65/bin/ca65' + EXE, T + '/cc65/bin/ld65' + EXE, os.environ.get('EXOMIZER', T + '/exomizer/src/exomizer' + EXE); TOOLS = '../../tools/'
sys.path[:0] = [H, os.path.abspath(TOOLS)]
import mkd64, show
STEPS = dict(zip(('IL21', 'IL19', 'IL18', 'IL17'), map(int, os.environ.get('STEPS', '11,11,11,11').split(',')))); os.makedirs('build/pack', exist_ok=True); fast = '--fast' in sys.argv


def run(*a):
    r = subprocess.run([str(x) for x in a], capture_output=True, text=True)
    if r.returncode: sys.exit(f'{" ".join(map(str, a))}\n{r.stdout}{r.stderr}')
    if 'arning' in r.stderr: print(r.stderr)


def link(cfg, objs, name): run(LD, '-C', cfg, '-o', f'build/{name}.out', '-m', f'build/{name}.map', '-Ln', f'build/{name}.lbl', *objs)
def labels(name): return {m[2]: int(m[1], 16) for m in re.finditer(r'^al ([0-9A-F]+) \.(\w+)$', open(f'build/{name}.lbl').read(), re.M)}
def areas(cfg): return {m[1]: (int(m[2], 16), m[3]) for m in re.finditer(r'(\w+):\s*start\s*=\s*\$([0-9A-Fa-f]+).*?file\s*=\s*"([^"]+)"', open(cfg).read())}


def pack(data, addr):
    """a piece as the unpacker wants it: from the last byte to the first, as it comes from the disk"""
    k = hashlib.sha1(data + addr.to_bytes(2, 'little') + (b'f' if fast else b'')).hexdigest(); p = f'build/pack/{k}'
    if not os.path.exists(p):
        open(p + '.bin', 'wb').write(data); run(EXO, 'mem', '-q', '-l', 'none', *(['-C', '-p1'] if fast else []), '-o', p, f'{p}.bin@{addr}'); os.remove(p + '.bin')
    return open(p, 'rb').read()[::-1]


def trim(d, a):
    return d, a                                                            # zeros at the end stay: the memory there holds something else


# ---- drive programs, resident part, starter
only = next((a.split('=')[1].split(',') for a in sys.argv if a.startswith('--only=')), None); marks = re.findall(r'V_(\w+) = (\d+)', open('gen/bars.inc').read()); first = [m[0] for m in marks].index(only[0]) if only else 0
def disk_inc(total): open('gen/disk.inc', 'w').write(f'TOTAL = {total}\nSSECT = {first}\nSBAR = {marks[first][1]}\n' + ''.join(f'{k} = {v}\n' for k, v in STEPS.items()))
disk_inc(643)                                                             # the drive stops asking after the last sector; more than there is does no harm
EXPORT = 'stop main mt play fh b12 black label_on label_off label_dim waitgo mbar mrow mc sect go wait fr ld_init irqout untilbar'.split()
if not os.path.exists('gen/res.inc'): open('gen/res.inc', 'w').write('')
def res_inc(l): open('gen/res.inc', 'w').write(''.join(f'{k} = ${l[k]:04X}\n' for k in EXPORT))
# the starter uses the resident part's addresses: first link without it
for n, d in (('drive', []), ('drive51', ['-D', 'D1551'])): run(CA, *d, '-I', 'gen', TOOLS + 'drive.s', '-o', f'build/{n}.o'); run(LD, '-C', TOOLS + 'drive.cfg', f'build/{n}.o', '-o', f'build/{n}.bin')
for n in ('res', 'exodecrunch'): run(CA, '-g', '-I', 'gen', '-I', 'res', '-I', '.', '-l', f'build/{n}.lst', '-o', f'build/{n}.o', f'res/{n}.s')
link('res/res.cfg', ['build/res.o', 'build/exodecrunch.o'], 'res'); res_inc(labels('res'))
run(CA, '-g', '-I', 'gen', '-l', 'build/boot.lst', '-o', 'build/boot.o', 'res/boot.s'); link('res/res.cfg', ['build/res.o', 'build/exodecrunch.o', 'build/boot.o'], 'res'); L = labels('res'); res_inc(L)
rd = lambda p: open(p, 'rb').read(); used = max(int(m[1], 16) for m in re.finditer(r'^(?:RES|CODE)\s+\w+\s+(\w+)', open('build/res.map').read(), re.M)) - 0xFFF; print(f'resident part {used} of 2048, song {len(rd("build/song.bin").rstrip(bytes(1)))} of 3328 bytes')
# ---- rooms
script = show.script(only); rooms = {}
def room(n):
    if n in rooms: return rooms[n]
    cfg = f'rooms/{n}/link.cfg'; src = [f for f in sorted(os.listdir(f'rooms/{n}')) if f.endswith('.s')]; objs = []
    for s in src: o = f'build/{n}_{s[:-2]}.o'; run(CA, '-g', '-I', 'gen', '-I', 'rooms', '-I', f'rooms/{n}', '--bin-include-dir', 'gen', '-l', o[:-2] + '.lst', '-o', o, f'rooms/{n}/{s}'); objs.append(o)
    link(cfg, objs, n); rooms[n] = (labels(n), areas(cfg)); return rooms[n]


# ---- the script
bars = {m[1]: int(m[2]) for m in re.finditer(r'(\w+) = (\d+)', open('gen/bars.inc').read())}
S = bytearray(); mark = []
def call(a): S.extend([1, a & 255, a >> 8])
def piece(d, a, what):
    d, a = trim(d, a)
    if d: p = pack(d, a); S.append(0); S.extend(p); mark.append((what, a, len(d), len(p)))
for c in script:
    if c[0] == 'label': piece(rd(f'gen/label_{c[1]}.bin'), 0x400, 'label ' + c[1]); call(L['label_on'])
    elif c[0] == 'off': call(L['label_off'])
    elif c[0] == 'dim': call(L['label_dim'])
    elif c[0] == 'piece': a, f = room(c[1])[1][c[2]]; piece(rd(f), a, c[1] + ' ' + c[2])
    elif c[0] == 'until': call(L['untilbar']); S.append(eval(c[1], bars) - 1)
    elif c[0] == 'raw': piece(rd(c[1]), c[2], c[1])
    elif c[0] == 'call': call(room(c[1])[0][c[2]] if c[1] else L[c[2]])
call(L['stop'])
while len(S) % 256: S.append(0)
for m in mark: print(f'  {m[0]:18s} ${m[1]:04X}-${m[1] + m[2] - 1:04X} {m[2]:6d} -> {m[3]:6d}')
open('build/stream.bin', 'wb').write(S)
# ---- the starter: one packed file
ini = rd('build/ini.bin'); raw = ini + rd('build/res.bin') + rd('build/song.bin'); open('build/boot.raw', 'wb').write(bytes([0, 0x20]) + raw)
run(EXO, 'sfx', L['start'], '-t4', '-n', '-Di_irq_exit=0', '-q', '-o', 'build/boot.prg', 'build/boot.raw')
il = {int(k[2:]): v for k, v in STEPS.items()}; d, m = mkd64.build('GALLERY', '26', rd('build/boot.prg'), 'GALLERY', bytes(S), il); open(os.environ.get('D64', 'build/gallery.d64'), 'wb').write(d)
print(f'starter {len(rd("build/boot.prg"))} bytes; stream {len(S)} bytes, {m} of 643 sectors')
