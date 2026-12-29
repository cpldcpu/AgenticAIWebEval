// Assemble and link an Atari ST one-file demo. Usage: node tools/build.mjs <demo-dir> [--release] [--disk] [-DNAME[=V]]
//   source: <dir>/source/src/main.s, or <dir>/src/main.s. GNU as, 68000, one .text (code and data) and .bss
//   build/<name>.prg   the TOS program, with its relocation table; build/<name>.map.json: label -> offset, for capture.mjs
//   --disk             build/<name>.st as well: a 720 KB floppy with the program in AUTO, for a real machine
//   --release          copies the program to <dir>/<name>.prg
// Env: M68K = prefix of the binutils (default m68k-linux-gnu-)
import { execFileSync } from 'node:child_process';
import { copyFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { basename, join, resolve } from 'node:path';

const LIMIT = 98304, MEMORY = 420 * 1024, args = process.argv.slice(2), dirArg = args.find(a => !a.startsWith('-'));
if (!dirArg) { console.error('usage: node tools/build.mjs <demo-dir> [--release] [--disk] [-DNAME[=V]]'); process.exit(2); }
const dir = resolve(dirArg), name = basename(dir).replace(/^\d+_/, ''), P = process.env.M68K ?? 'm68k-linux-gnu-';
if (!/^[a-z0-9_]{1,8}$/i.test(name)) throw new Error(`"${name}" is no TOS file name: at most 8 letters, digits or _`);
const src = [join(dir, 'source/src'), join(dir, 'src')].find(d => existsSync(join(d, 'main.s'))), out = join(dir, 'build');
if (!src) throw new Error('no source/src/main.s');
mkdirSync(out, { recursive: true });
const o = f => join(out, f), run = (p, ...a) => execFileSync(P + p, a, { cwd: src, encoding: 'utf8', stdio: ['ignore', 'pipe', 'inherit'] });
const defs = args.filter(a => a.startsWith('-D')).flatMap(a => { const [k, v = '1'] = a.slice(2).split('='); return ['--defsym', `${k}=${v}`]; });
run('as', '-mcpu=68000', '--register-prefix-optional', '--fatal-warnings', ...defs, '-o', o('main.o'), 'main.s');

// linked at two addresses; the long words that differ are the ones TOS has to relocate
const link = at => {
  run('ld', '-N', '--no-warn-rwx-segments', '-Ttext', '0x' + at.toString(16), '-e', '0x' + at.toString(16), '-o', o(`at${at}.elf`), o('main.o'));
  run('objcopy', '-O', 'binary', '-j', '.text', '-j', '.data', o(`at${at}.elf`), o(`at${at}.bin`));
  const b = readFileSync(o(`at${at}.bin`)); return b.length & 1 ? Buffer.concat([b, Buffer.alloc(1)]) : b;
};
const FAR = 0x1000000, A = link(0), B = link(FAR), reloc = []; let differ = 0;
for (let i = 0; i < A.length; i++) if (A[i] !== B[i]) { differ++; if (!(i & 1) && i + 4 <= A.length && B.readUInt32BE(i) - A.readUInt32BE(i) === FAR) reloc.push(i); }
if (differ !== reloc.length) throw new Error('an address is not a long word on an even place: TOS cannot relocate it');
const map = Object.fromEntries(run('nm', o('at0.elf')).trim().split('\n').map(l => l.trim().split(/\s+/)).filter(p => p.length === 3).map(([a, , n]) => [n, parseInt(a, 16)]));
const bss = Math.max(0, (map._end ?? A.length) - A.length);
const table = []; let at = reloc[0];
if (reloc.length) { const h = Buffer.alloc(4); h.writeUInt32BE(at); table.push(...h); for (const r of reloc.slice(1)) { let d = r - at; for (; d > 254; d -= 254) table.push(1); table.push(d); at = r; } table.push(0); } else table.push(0, 0, 0, 0);
const head = Buffer.alloc(28); head.writeUInt16BE(0x601A, 0); head.writeUInt32BE(A.length, 2); head.writeUInt32BE(bss, 10);
const prg = Buffer.concat([head, A, Buffer.from(table)]);
writeFileSync(o(`${name}.prg`), prg); writeFileSync(o(`${name}.map.json`), JSON.stringify(map, null, 0));
console.log(`${name}.prg: ${prg.length} of ${LIMIT} bytes, code and data ${A.length}, BSS ${bss}, ${reloc.length} relocations`);
console.log(`memory in use: ${A.length + bss} bytes${A.length + bss > MEMORY ? `, more than the ${MEMORY} that are safely free on a 512 KB machine` : ''}`);
if (prg.length > LIMIT || A.length + bss > MEMORY) process.exitCode = 1;

// a floppy as TOS formats it: 80 tracks, 2 sides, 9 sectors, FAT12, AUTO/<NAME>.PRG
if (args.includes('--disk')) {
  const d = Buffer.alloc(737280), SEC = 512, spc = 2, fat = 3, root = 7, first = 1 + 2 * fat + root, w = (a, v) => d.writeUInt16LE(v, a);
  w(11, SEC); d[13] = spc; w(14, 1); d[16] = 2; w(17, root * 16); w(19, 1440); d[21] = 0xF9; w(22, fat); w(24, 9); w(26, 2); d.set([0x4C, 0x53, 0x54], 8);
  const entry = (a, n, x, attr, cl, size) => { d.write(n.toUpperCase().padEnd(8) + x.padEnd(3), a, 'latin1'); d[a + 11] = attr; w(a + 24, (2026 - 1980) << 9 | 1 << 5 | 1); w(a + 26, cl); d.writeUInt32LE(size, a + 28); };
  const next = Array(720).fill(0), n = Math.ceil(prg.length / (SEC * spc)), cl = c => (first + (c - 2) * spc) * SEC; next[0] = 0xFF9; next[1] = next[2] = 0xFFF;
  for (let i = 0; i < n; i++) next[3 + i] = i === n - 1 ? 0xFFF : 4 + i;
  entry((1 + 2 * fat) * SEC, 'AUTO', '', 0x10, 2, 0); entry(cl(2), '.', '', 0x10, 2, 0); entry(cl(2) + 32, '..', '', 0x10, 0, 0); entry(cl(2) + 64, name, 'PRG', 0, 3, prg.length); prg.copy(d, cl(3));
  for (let c = 0; c < 720; c++) for (const f of [1, 1 + fat]) { const a = f * SEC + (c * 3 >> 1), v = next[c]; if (c & 1) { d[a] |= v << 4 & 0xF0; d[a + 1] = v >> 4; } else { d[a] = v & 255; d[a + 1] = d[a + 1] & 0xF0 | v >> 8; } }
  writeFileSync(o(`${name}.st`), d); console.log(`${name}.st: floppy image with AUTO/${name.toUpperCase()}.PRG`);
}
if (args.includes('--release')) { copyFileSync(o(`${name}.prg`), join(dir, `${name}.prg`)); console.log(`released: ${join(dir, `${name}.prg`)}`); }
