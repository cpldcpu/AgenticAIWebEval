// Build a Plus/4 one-file demo: assemble with ca65, link with ld65, pack with Exomizer, check the size.
// Usage: node tools/build.mjs <demo-dir> [--fast] [--release] [--raw]
//   sources:  every *.s in <demo-dir>/source/src/ (or <demo-dir>/src/); one of them exports "start"
//   link map: link.cfg next to the sources, else tools/plus4.cfg (one image from $1001 up)
// Outputs in <demo-dir>/build/: <name>_raw.prg (unpacked), <name>.prg (packed), <name>.map, <name>.lbl
//   --fast     quick pack for testing, a little larger
//   --raw      <name>.prg is the unpacked file
//   --release  full pack, then copy <name>.prg into <demo-dir>
// Env: CC65_BIN = folder with ca65 and ld65, EXOMIZER = the program (default: both from plus4_work/tools)
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, rmSync, readdirSync, readFileSync, writeFileSync, copyFileSync } from 'node:fs';
import { join, basename, resolve } from 'node:path';

const LOAD = 0x1001, LIMIT = 60673;        // $1001-$FCFF plus the load address: the I/O area starts at $FD00
const here = import.meta.dirname, args = process.argv.slice(2);
const [fast, release, raw] = ['--fast', '--release', '--raw'].map(a => args.includes(a));
if (release && (fast || raw)) throw new Error('--release needs the full pack: drop --fast and --raw');
const dir = resolve(args.find(a => !a.startsWith('--')) ?? '.'), name = basename(dir).replace(/^\d+_/, '');
const src = existsSync(join(dir, 'source', 'src')) ? join(dir, 'source', 'src') : join(dir, 'src'), out = join(dir, 'build');
mkdirSync(out, { recursive: true });

const work = resolve(here, '../../plus4_work/tools'), bin = process.env.CC65_BIN ?? join(work, 'cc65/bin');
const exo = process.env.EXOMIZER ?? join(work, 'exomizer/src/exomizer');
const run = (exe, a) => {
  const r = spawnSync(exe, a, { encoding: 'utf8' });
  if (r.error) throw new Error(`${exe} not found: run tools/setup.sh`);
  process.stderr.write((r.stdout ?? '') + (r.stderr ?? ''));
  if (r.status !== 0) { console.error(`${basename(exe)} failed`); process.exit(1); }
};
const files = readdirSync(src).filter(f => f.endsWith('.s'));
if (!files.length) throw new Error(`no .s files in ${src}`);
const cfg = existsSync(join(src, 'link.cfg')) ? join(src, 'link.cfg') : join(here, 'plus4.cfg');
const [img, map, lbl, rawPrg, prg] = ['.bin', '.map', '.lbl', '_raw.prg', '.prg'].map(e => join(out, name + e));
const objs = files.map(f => {
  const o = join(out, f.replace(/\.s$/, '.o'));
  run(join(bin, 'ca65'), ['-g', '-I', src, '-I', here, '--bin-include-dir', src, '-l', o.replace(/\.o$/, '.lst'), '-o', o, join(src, f)]); return o;
});
run(join(bin, 'ld65'), ['-C', cfg, '-o', img, '-m', map, '-Ln', lbl, ...objs]);
const image = readFileSync(img), end = LOAD + image.length, hex = n => '$' + n.toString(16).toUpperCase().padStart(4, '0');
if (end > 0xFD00) throw new Error(`the image runs to ${hex(end - 1)}: the I/O area starts at $FD00`);
const sym = readFileSync(lbl, 'utf8').match(/^al ([0-9A-F]+) \.start$/m);
if (!sym) throw new Error('no label "start": export it from the main source');
writeFileSync(rawPrg, Buffer.concat([Buffer.from([LOAD & 255, LOAD >> 8]), image]));

// one segment per part and this is the budget per part
const segs = [...readFileSync(map, 'utf8').split('Segment list:')[1].matchAll(/^(\w+)\s+([0-9A-F]{6})\s+([0-9A-F]{6})\s+([0-9A-F]{6})/gm)];
console.log('Segments (unpacked): ' + segs.map(m => `${m[1]} ${hex(parseInt(m[2], 16))} ${parseInt(m[4], 16)}`).join(' | '));

if (raw) copyFileSync(rawPrg, prg);
else {
  rmSync(prg, { force: true });
  // -t4: Plus/4; interrupts stay off when the demo starts. The screen while unpacking belongs to the demo: src/unpack_enter.txt runs once,
  // src/unpack_effect.txt again and again (Exomizer's assembler; keep x, y and carry). Without them the BASIC screen just stays.
  const own = (o, f) => existsSync(join(src, f)) ? [o, readFileSync(join(src, f), 'utf8').replace(/\r/g, '')] : [], effect = own('-X', 'unpack_effect.txt');
  run(exo, ['sfx', String(parseInt(sym[1], 16)), '-t4', ...(effect.length ? effect : ['-n']), ...own('-s', 'unpack_enter.txt'), '-Di_irq_exit=0', '-q', ...(fast ? ['-C', '-p1'] : []), '-o', prg, rawPrg]);
}
const size = readFileSync(prg).length;
console.log(`${name}: image $1001-${hex(end - 1)} (${image.length} bytes), PRG ${size} bytes, ${Math.ceil(size / 254)} blocks, ${LIMIT - size} of ${LIMIT} free`);
if (size > LIMIT) { console.error('OVER THE LIMIT'); process.exit(1); }
if (release) { copyFileSync(prg, join(dir, `${name}.prg`)); console.log(`release: ${join(dir, name)}.prg`); }
