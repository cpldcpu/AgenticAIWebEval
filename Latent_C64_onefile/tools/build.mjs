// Build a C64 one-file demo: assemble with ca65, link with ld65, pack, check the size.
// Usage: node tools/build.mjs <demo-dir> [--fast] [--release] [--raw] [--quiet]
//   sources:  every *.s in <demo-dir>/source/src/ (or <demo-dir>/src/); one of them exports "start"
//   link map: link.cfg next to the sources, else tools/c64.cfg (one image from $0801 up)
//   packer:   Exomizer; our own (tools/pack.mjs, tools/sfx.s) only when its file is smaller. --packer exo|own forces one
// Outputs in <demo-dir>/build/: <name>_raw.prg (unpacked), <name>.prg (packed), <name>.map, <name>.lbl
//   --fast     quick pack for testing, a little larger
//   --raw      <name>.prg is the unpacked file (must load below $D000)
//   --quiet    no stripes in the border while Exomizer unpacks
//   --release  full pack, then copy <name>.prg into <demo-dir>
// Env: CC65_BIN = folder with ca65 and ld65 (default: c64_work/tools/cc65/bin, else the PATH); EXOMIZER = the program
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, rmSync, readdirSync, readFileSync, writeFileSync, copyFileSync } from 'node:fs';
import { join, basename, resolve } from 'node:path';
import { pack, unpack } from './pack.mjs';

const LIMIT = 51201;                       // $0801-$CFFF plus the load address: 202 blocks
const here = import.meta.dirname, args = process.argv.slice(2);
const fast = args.includes('--fast'), release = args.includes('--release'), rawOnly = args.includes('--raw');
if (release && (fast || rawOnly)) throw new Error('--release needs the full pack: drop --fast and --raw');
const pi = args.indexOf('--packer'), which = pi >= 0 ? args[pi + 1] : 'best';
if (!['best', 'exo', 'own'].includes(which)) throw new Error('--packer needs exo or own');
const dir = resolve(args.find((a, i) => !a.startsWith('--') && !(pi >= 0 && i === pi + 1)) ?? '.'), name = basename(dir).replace(/^\d+_/, '');
const src = existsSync(join(dir, 'source', 'src')) ? join(dir, 'source', 'src') : join(dir, 'src');
const out = join(dir, 'build');
mkdirSync(out, { recursive: true });

const local = resolve(here, '../../c64_work/tools/cc65/bin');
const bin = process.env.CC65_BIN ?? (existsSync(local) ? local : '');
const run = (exe, a) => {
  const r = spawnSync(bin ? join(bin, exe) : exe, a, { encoding: 'utf8' });
  if (r.error) throw new Error(`${exe} not found: set CC65_BIN or run tools/setup.sh`);
  process.stderr.write((r.stdout ?? '') + (r.stderr ?? ''));
  if (r.status !== 0) { console.error(`${exe} failed`); process.exit(1); }
};
const assemble = (cfg, files, output, defs = [], extra = []) => {
  const objs = files.map(f => { const o = join(out, basename(f).replace(/\.s$/, '.o')); run('ca65', ['-g', '-I', src, '-I', here, '--bin-include-dir', src, ...defs, '-l', o.replace(/\.o$/, '.lst'), '-o', o, f]); return o; });
  run('ld65', ['-C', cfg, '-o', output, ...extra, ...objs]);
};

const files = readdirSync(src).filter(f => f.endsWith('.s')).map(f => join(src, f));
if (!files.length) throw new Error(`no .s files in ${src}`);
const cfg = existsSync(join(src, 'link.cfg')) ? join(src, 'link.cfg') : join(here, 'c64.cfg');
const img = join(out, `${name}.bin`), map = join(out, `${name}.map`), lbl = join(out, `${name}.lbl`);
assemble(cfg, files, img, [], ['-m', map, '-Ln', lbl]);
const image = readFileSync(img), end = 0x801 + image.length;
const sym = readFileSync(lbl, 'utf8').match(/^al ([0-9A-F]+) \.start$/m);
if (!sym) throw new Error('no label "start": export it from the main source');
const prg = b => Buffer.concat([Buffer.from([0x01, 0x08]), b]);
writeFileSync(join(out, `${name}_raw.prg`), prg(image));
const hex = n => '$' + n.toString(16).toUpperCase().padStart(4, '0');

// bytes per segment: give each part its own segment and this is the budget per part
const segs = [...readFileSync(map, 'utf8').split('Segment list:')[1].matchAll(/^(\w+)\s+([0-9A-F]{6})\s+([0-9A-F]{6})\s+([0-9A-F]{6})/gm)];
console.log('Segments (unpacked): ' + segs.map(m => `${m[1]} ${hex(parseInt(m[2], 16))} ${parseInt(m[4], 16)}`).join(' | '));

const entry = parseInt(sym[1], 16);
function packOwn() {
  const p = pack(image, fast ? 24 : 400);
  if (Buffer.compare(Buffer.from(unpack(p.data)), image)) throw new Error('packer self-check failed');
  // the packed data is moved to the top of RAM and unpacked upwards from $0801: the write position must never pass the read position
  const base = 0x10000 - p.data.length;
  if (p.trace.some(([read, written]) => 0x801 + written > base + read)) { console.log('own packer: the image is too long to unpack in place'); return null; }
  const stub = join(out, 'sfx.bin');
  writeFileSync(join(out, 'packed.dat'), p.data);
  assemble(join(here, 'sfx.cfg'), [join(here, 'sfx.s')], stub, ['--bin-include-dir', out, '-D', `ENTRY=${entry}`]);
  return prg(readFileSync(stub));
}
const exoDir = resolve(here, '../../c64_work/tools/exomizer/src');
const exo = process.env.EXOMIZER ?? ['exomizer', 'exomizer.exe'].map(f => join(exoDir, f)).find(existsSync) ?? 'exomizer';
function packExo() {
  const f = join(out, 'exo.prg'); rmSync(f, { force: true });
  // -x1: stripes in the border (--quiet: none); -Di_irq_exit=0: interrupts stay off, as with our own packer
  const r = spawnSync(exo, ['sfx', String(entry), '-t64', args.includes('--quiet') ? '-n' : '-x1', '-Di_irq_exit=0', '-q', ...(fast ? ['-C', '-p1'] : []), '-o', f, join(out, `${name}_raw.prg`)], { encoding: 'utf8' });
  if (r.error || r.status !== 0 || !existsSync(f)) { console.log(r.error ? 'Exomizer not found (tools/setup.sh)' : `Exomizer failed: ${(r.stderr || r.stdout).trim().split('\n').pop()}`); return null; }
  return readFileSync(f);
}
let result = prg(image);
if (!rawOnly) {
  const t0 = Date.now(), tried = [];
  if (which !== 'own') tried.push(['Exomizer', packExo()]);
  if (which === 'own' || (which === 'best' && !(fast && tried[0][1]))) tried.push(['own packer', packOwn()]);
  const good = tried.filter(t => t[1]).sort((a, b) => a[1].length - b[1].length);
  if (!good.length) throw new Error('no packer produced a file');
  result = good[0][1];
  console.log(`packed with ${good.map(([n, b]) => `${n}: ${b.length}`).join(', ')} bytes -> ${good[0][0]}, ${((Date.now() - t0) / 1000).toFixed(1)} s${fast ? ' (fast)' : ''}`);
}
writeFileSync(join(out, `${name}.prg`), result);
const blocks = Math.ceil(result.length / 254);
console.log(`${name}: image $0801-${hex(end - 1)} (${image.length} bytes), PRG ${result.length} bytes, ${blocks} blocks, ${LIMIT - result.length} of ${LIMIT} free`);
if (result.length > LIMIT) { console.error('OVER THE LIMIT OF 202 BLOCKS'); process.exit(1); }
if (release) { copyFileSync(join(out, `${name}.prg`), join(dir, `${name}.prg`)); console.log(`release: ${join(dir, name)}.prg`); }
