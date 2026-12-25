"""The disk: packs the worlds, assembles the player, writes build/carousel.d64. First: convert.py 0 1 2 3 4 5 6 7"""
import os, pickle, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); T = os.path.abspath(os.environ.get('P4TOOLS', '../../../plus4_work/tools')); TOOLS = '../../tools'; EXE = '.exe' if os.name == 'nt' else ''; sys.path.insert(0, os.path.abspath(TOOLS)); import mkd64
CA, LD, EXO = T + '/cc65/bin/ca65' + EXE, T + '/cc65/bin/ld65' + EXE, os.environ.get('EXOMIZER', T + '/exomizer/src/exomizer' + EXE)
STEPS = list(map(int, os.environ.get('STEPS', '13,12,11,11').split(','))); WORLDS = 8
def run(*a):
    r = subprocess.run(list(map(str, a)), capture_output=True, text=True)
    if r.returncode or 'arning' in r.stderr: print(r.stdout[-1500:], r.stderr[-3000:])
    if r.returncode: sys.exit(1)
rd = lambda p: open(p, 'rb').read(); S = b''; info = []
for w in range(WORLDS):                                        # pictures and tables: packed as one piece
    if '--keep' not in sys.argv or not os.path.exists(f'build/w{w}.exo'):
        d = bytearray(0xF400 - 0x7100)
        for a, x in pickle.load(open(f'build/world{w}.pkl', 'rb')): d[a - 0x7100:a - 0x7100 + len(x)] = x
        open(f'build/world{w}.bin', 'wb').write(d); run(EXO, 'mem', '-q', '-l', 'none', '-o', f'build/w{w}.exo', f'build/world{w}.bin@{0x7100}')
    p = rd(f'build/w{w}.exo')[::-1]; S += p; info.append(len(p))
S = S.ljust((len(S) + 255) // 256 * 256, b'\0'); il = dict(zip((21, 19, 18, 17), STEPS)); open('build/disk.inc', 'w').write(f'TOTAL = {len(S) // 256}\n' + ''.join(f'IL{k} = {v}\n' for k, v in il.items()))
for n, d in (('drive', []), ('drive51', ['-D', 'D1551'])): run(CA, *d, '-I', 'build', TOOLS + '/drive.s', '-o', f'build/{n}.o'); run(LD, '-C', TOOLS + '/drive.cfg', f'build/{n}.o', '-o', f'build/{n}.bin')
run(CA, '-g', '-D', f'WORLDS={WORLDS}', '-I', 'build', '-I', TOOLS, '--bin-include-dir', 'build', '-l', 'build/main.lst', 'main.s', '-o', 'build/main.o'); run(CA, 'exodecrunch.s', '-o', 'build/exo.o')
run(LD, '-C', 'link.cfg', '-m', 'build/map.txt', '-Ln', 'build/lbl.txt', '-o', 'build/out', 'build/main.o', 'build/exo.o'); L = {m[2]: int(m[1], 16) for m in re.finditer(r'^al ([0-9A-F]+) \.(\w+)$', rd('build/lbl.txt').decode(), re.M)}
seg = {m[1]: int(m[4], 16) for m in re.finditer(r'^(\w+)\s+(\w{6})\s+(\w{6})\s+(\w{6})\s+\w{5}$', rd('build/map.txt').decode(), re.M)}; print({k: v for k, v in seg.items()})
raw = rd('build/raw.bin'); open('build/raw.prg', 'wb').write(bytes([0, 0x20]) + raw); run(EXO, 'sfx', L['start'], '-t4', '-n', '-Di_irq_exit=0', '-q', '-o', 'build/boot.prg', 'build/raw.prg'); b = rd('build/boot.prg')
d, m = mkd64.build('CAROUSEL', '26', b, 'CAROUSEL', S, il); open('build/carousel.d64', 'wb').write(d); print('starter', len(b), 'worlds packed', info, 'sectors', m, 'of 643')
