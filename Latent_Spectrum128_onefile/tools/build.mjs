// Build a Spectrum 128 one-file demo: assemble with sjasmplus, pack each bank with ZX0, write one .tap with a loader, check the size.
// Usage: node tools/build.mjs <demo-dir> [--fast] [--release] [-DNAME[=VALUE] ...]
//   source:   <demo-dir>/source/src/main.asm (or src/main.asm). It has the label "start" and no DEVICE line; choose banks with SLOT and PAGE
//   picture:  loading.scr (6,912 bytes) next to it is shown while the rest loads
//   memory:   $6000-$7FEF, $8000-$BFFF and the banks 0, 1, 3, 4, 6 and 7. A bank without any code or data is not loaded and holds rubbish
// Outputs in <demo-dir>/build/: <name>.tap, <name>.sym, <name>.lst, memory.bin (all banks)
//   --fast     quick pack for testing, a little larger
//   --release  full pack, then copy <name>.tap into <demo-dir>
// Env: SPECTRUM_TOOLS = folder with sjasmplus/ and ZX0/ (default: spectrum_work/tools)
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, rmSync, readFileSync, writeFileSync, copyFileSync } from 'node:fs';
import { join, basename, resolve } from 'node:path';

const LIMIT = 131072, MARGIN = 16;                       // 128 KB; bank 2 is unpacked in place, from the top down, with 16 bytes to spare below
const here = import.meta.dirname, args = process.argv.slice(2);
const fast = args.includes('--fast'), release = args.includes('--release'), defs = args.filter(a => a.startsWith('-D'));
if (release && (fast || defs.length)) throw new Error('--release takes neither --fast nor -D');
const dir = resolve(args.find(a => !a.startsWith('-')) ?? '.'), name = basename(dir).replace(/^\d+_/, '');
const src = existsSync(join(dir, 'source', 'src')) ? join(dir, 'source', 'src') : join(dir, 'src'), out = join(dir, 'build');
if (!existsSync(join(src, 'main.asm'))) throw new Error(`no main.asm in ${src}`);
mkdirSync(out, { recursive: true });
const work = process.env.SPECTRUM_TOOLS ?? resolve(here, '../../spectrum_work/tools');
const run = (exe, a, cwd = out) => {
  const r = spawnSync(join(work, exe), a, { encoding: 'utf8', cwd, maxBuffer: 1 << 26 });
  if (r.error) throw r.error.code === 'ENOENT' ? new Error(`${exe} not found: run tools/setup.sh`) : r.error;
  return r;
};
const slash = p => p.replace(/\\/g, '/');
const assemble = (file, extra = []) => {
  const r = run('sjasmplus/sjasmplus', ['--nologo', '--msg=war', `--inc=${slash(src)}`, `--inc=${slash(here)}`, ...extra, file]);
  process.stderr.write((r.stdout ?? '') + (r.stderr ?? ''));
  if (r.status !== 0) { console.error('sjasmplus failed'); process.exit(1); }
};
const hex = n => '$' + n.toString(16).toUpperCase().padStart(4, '0');

// the demo: all banks in one file. sjasmplus puts the ROM's graphic characters at the top of bank 0; they do not belong to the demo
writeFileSync(join(out, 'demo.asm'), ` DEVICE ZXSPECTRUM128\n ORG $FF58\n BLOCK 168,0\n ORG $8000\n INCLUDE "main.asm"\n SAVEDEV "memory.bin",0,0,$20000\n`);
rmSync(join(out, 'memory.bin'), { force: true });
assemble('demo.asm', [...defs, `--sym=${name}.sym`, `--lst=${name}.lst`]);
const mem = readFileSync(join(out, 'memory.bin')), start = readFileSync(join(out, `${name}.sym`), 'utf8').match(/^start: EQU 0x([0-9A-F]+)/m);
if (!start) throw new Error('no label "start" in main.asm');
if (parseInt(start[1], 16) % 65536 < 0x6000) throw new Error('"start" has to be at $6000 or above');
const bank = b => mem.subarray(b * 16384, (b + 1) * 16384), used = b => b.some(x => x);
if (used(bank(5).subarray(0x3FF0))) throw new Error('$7FF0-$7FFF belongs to the loader');

const pack = (data, back) => {
  const a = join(out, 'pack.in'), b = join(out, 'pack.zx0'); writeFileSync(a, data);
  const r = run('ZX0/zx0', ['-f', ...(back ? ['-b'] : []), ...(fast ? ['-q'] : []), a, b]);
  if (r.status !== 0) throw new Error(`zx0: ${r.stdout}${r.stderr}`);
  return { data: readFileSync(b), delta: Number(r.stdout.match(/\(delta (\d+)\)/)?.[1] ?? 0) };
};
const parts = [], list = [];
// one block of tape: into the buffer in bank 2 and from there to its place, or straight to its place if it does not get smaller
const add = (what, page, dest, data) => {
  const p = pack(data), raw = p.data.length >= data.length;
  parts.push(raw ? { page, at: dest, data, from: 0, to: 0, call: 'raw' } : { page, at: 0x8000, data: p.data, from: 0x8000, to: dest, call: 'dzx0_turbo' });
  list.push(`${what} ${raw ? data.length + ' raw' : p.data.length}`);
};
if (existsSync(join(src, 'loading.scr'))) {
  const scr = readFileSync(join(src, 'loading.scr')); if (scr.length !== 6912) throw new Error('loading.scr has to have 6,912 bytes');
  add('picture', 0, 0x4000, scr);
}
for (const b of [0, 1, 3, 4, 6, 7]) if (used(bank(b))) add(`bank ${b}`, b, 0xC000, bank(b));
if (used(bank(5).subarray(0x2000))) add('bank 5', 0, 0x6000, bank(5).subarray(0x2000, 0x3FF0));
if (used(bank(2))) {                                     // last: the buffer is not needed any more
  const p = pack(bank(2), true), raw = p.data.length >= 16384;
  if (!raw && p.delta > MARGIN) throw new Error(`bank 2 needs ${p.delta} bytes below it, ${MARGIN} are free`);
  const at = 0x8000 - MARGIN;
  parts.push(raw ? { page: 0, at: 0x8000, data: bank(2), from: 0, to: 0, call: 'raw' } : { page: 0, at, data: p.data, from: at + p.data.length - 1, to: 0xBFFF, call: 'dzx0_turbo_back' });
  list.push(`bank 2 ${raw ? '16384 raw' : p.data.length}`);
}
for (const f of ['pack.in', 'pack.zx0']) rmSync(join(out, f), { force: true });

writeFileSync(join(out, 'load.asm'), ` DEVICE ZXSPECTRUM48\nstart EQU ${parseInt(start[1], 16) % 65536}\n INCLUDE "loader.asm"\n INCLUDE "${slash(join(work, 'ZX0/z80/dzx0_turbo.asm'))}"
 INCLUDE "${slash(join(work, 'ZX0/z80/dzx0_turbo_back.asm'))}"\ntable:\n${parts.map(p => ` DB ${p.page}\n DW ${p.at},${p.data.length},${p.from},${p.to},${p.call}`).join('\n')}\n DB $FF\n ASSERT $ <= $6000\n SAVEBIN "load.bin",$5E00,$-$5E00\n`);
assemble('load.asm');

const block = (flag, d) => { const b = Buffer.from([flag, ...d, 0]); for (let i = 0; i < b.length - 1; i++) b[b.length - 1] ^= b[i]; return Buffer.concat([Buffer.from([b.length & 255, b.length >> 8]), b]); };
const w = n => [n & 255, n >> 8], header = (type, n, a, b) => block(0, [type, ...Buffer.from(name.slice(0, 10).padEnd(10)), ...w(n), ...w(a), ...w(b)]);
const str = s => [...Buffer.from(s)], zero = [0xC3, 0xA7], val = n => [0xB0, ...str(`"${n}"`)];
// 10 BORDER NOT PI: PAPER NOT PI: INK NOT PI: CLEAR VAL "24063": LOAD ""CODE : RANDOMIZE USR VAL "24064"
const line = [0xE7, ...zero, 58, 0xDA, ...zero, 58, 0xD9, ...zero, 58, 0xFD, ...val(0x5DFF), 58, 0xEF, 34, 34, 0xAF, 58, 0xF9, 0xC0, ...val(0x5E00), 13];
const basic = [0, 10, ...w(line.length), ...line], code = readFileSync(join(out, 'load.bin'));
const tap = Buffer.concat([header(0, basic.length, 10, basic.length), block(255, basic), header(3, code.length, 0x5E00, 32768), block(255, code), ...parts.map(p => block(255, p.data))]);
writeFileSync(join(out, `${name}.tap`), tap);

console.log(`Packed: ${list.join(' | ')}`);
const seconds = tap.length * 8 * 2 * 1282 / 3546900 + (parts.length + 4) * 3;
console.log(`${name}: starts at ${hex(parseInt(start[1], 16) % 65536)}, TAP ${tap.length} bytes, ${LIMIT - tap.length} of ${LIMIT} free, about ${Math.floor(seconds / 60)}:${String(Math.round(seconds % 60)).padStart(2, '0')} from a real tape`);
if (tap.length > LIMIT) { console.error('OVER THE LIMIT'); process.exit(1); }
if (release) { copyFileSync(join(out, `${name}.tap`), join(dir, `${name}.tap`)); console.log(`release: ${join(dir, name)}.tap`); }
