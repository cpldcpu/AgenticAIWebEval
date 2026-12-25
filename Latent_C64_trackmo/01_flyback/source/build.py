"""FLYBACK's build: resident part, parts, packed pieces, the script on the disk, the disk image. python3 build.py [--fast] [--stop PART]
Parts: parts/NAME/main.s and link.cfg; each memory area with a file is one piece, packed on its own. show.py says in which order. After the build of Gallery (Plus/4 trackmo 01)."""
import hashlib, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); T = os.path.abspath(os.environ.get('C64TOOLS', '../../../c64_work/tools')); EXE = '.exe' if os.name == 'nt' else ''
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
rd = lambda p: open(p, 'rb').read()
# ---- drive program, resident part, starter
only = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else None; bars = {m[1]: int(m[2]) for m in re.finditer(r'(\w+) = (\d+)', open('gen/bars.inc').read())}
FIRST = {'yoke': 'R_rays'}; seek = bars[FIRST.get(only[0], 'R_' + only[0])] or 8 if only else 0                 # --only PART,...: for tests, the music starts there
open('gen/disk.inc', 'w').write(f'TOTAL = 643\nSEEK = {seek}\n' + ''.join(f'{k} = {v}\n' for k, v in STEPS.items()))          # more than there is does no harm: the last sector is never asked for
EXPORT = 'ld_init mplay irqout nmi waitrow sleep fr mon bcol black blackc mstart row tick rnd ld_bank vols seek start'.split()
def res_inc(l): open('gen/res.inc', 'w').write(''.join(f'{k} = ${l[k]:04X}\n' for k in EXPORT if k in l and k not in ('start', 'seek')) + f'resmain = ${l["main"]:04X}\nra = ${l["ra"]:04X}\n')
run(CA, '-I', 'gen', TOOLS + 'drive.s', '-o', 'build/drive.o'); run(LD, '-C', TOOLS + 'drive.cfg', 'build/drive.o', '-o', 'build/drive.bin')
for n in ('res', 'exodecrunch'): run(CA, '-g', '-I', 'gen', '-I', 'res', '-l', f'build/{n}.lst', '-o', f'build/{n}.o', f'res/{n}.s')
link('res/res.cfg', ['build/res.o', 'build/exodecrunch.o'], 'res'); res_inc(labels('res'))
run(CA, '-g', '-I', 'gen', '-l', 'build/boot.lst', '-o', 'build/boot.o', 'res/boot.s'); link('res/res.cfg', ['build/res.o', 'build/exodecrunch.o', 'build/boot.o'], 'res'); L = labels('res'); res_inc(L)
used = max(int(m[1], 16) for m in re.finditer(r'^(?:RES|CODE)\s+\w+\s+(\w+)', open('build/res.map').read(), re.M)) - 0x7FF; print(f'resident part {used} of 6144 bytes')
rooms = {}
def room(n):
    if n in rooms: return rooms[n]
    cfg = f'parts/{n}/link.cfg'; o = f'build/{n}.o'; run(CA, '-g', '-I', 'gen', '-I', 'parts', '-I', f'parts/{n}', '--bin-include-dir', 'gen', '-l', o[:-2] + '.lst', '-o', o, f'parts/{n}/main.s')
    link(cfg, [o], n); rooms[n] = (labels(n), areas(cfg)); return rooms[n]
# ---- the script
S = bytearray(); mark = []
stop = sys.argv[sys.argv.index('--stop') + 1] if '--stop' in sys.argv else None
for c in show.script(only):
    if stop and c[0] != 'until' and c[1] == stop: break
    if c[0] == 'piece':
        a, f = room(c[1])[1][c[2]]; d = rd(f)
        if d: p = pack(d, a); S.append(0); mark.append((c[1] + ' ' + c[2], a, len(d), len(p), len(S))); S.extend(p)
    elif c[0] == 'until': v = eval(c[1], dict(bars)); S.extend([2, v & 255, v >> 8])
    else: a = room(c[1])[0][c[2]] if c[1] else L[c[2]]; S.extend([1, a & 255, a >> 8])
if stop: S.extend([2, 255, 255])
S.extend(bytes(512)); S.extend(bytes(-len(S) % 256))
for m in mark: print(f'  {m[0]:12s} ${m[1]:04X}-${m[1] + m[2] - 1:04X} {m[2]:6d} -> {m[3]:6d}   at {m[4]}')
open('build/stream.bin', 'wb').write(S)
run(EXO, 'sfx', L['start'], '-t64', '-n', '-q', '-o', 'build/boot.prg', f'build/res.bin@{0x800}', f'build/ini.bin@{0xC000}')
il = {int(k[2:]): v for k, v in STEPS.items()}; d, m = mkd64.build('FLYBACK', '26', rd('build/boot.prg'), 'FLYBACK', bytes(S), il); open('build/flyback.d64', 'wb').write(d)
print(f'starter {len(rd("build/boot.prg"))} bytes; stream {len(S)} bytes, {m} of 643 sectors')
