// Release check for an Atari ST one-file demo. Usage: node tools/preflight.mjs <demo-dir>
// Env: PYTHON = a Python with numpy, for the audio check
import { spawnSync } from 'node:child_process';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join, basename, resolve } from 'node:path';
const LIMIT = 98304, MEMORY = 420 * 1024, here = import.meta.dirname, dir = resolve(process.argv[2] ?? '.'), name = basename(dir).replace(/^\d+_/, '');
let fails = 0; const pass = m => console.log(`[PASS] ${m}`), warn = m => console.log(`[WARN] ${m}`), fail = m => { fails++; console.log(`[FAIL] ${m}`); };
const f = n => join(dir, n), prg = f(`${name}.prg`);
/^[a-z0-9_]{1,8}$/.test(name) ? pass(`${name}: a name that TOS can store`) : fail(`${name}: TOS names have at most 8 letters, digits or _`);
if (!existsSync(prg)) fail(`missing ${name}.prg (build.mjs --release)`);
else {
  const b = readFileSync(prg), text = b.readUInt32BE(2), data = b.readUInt32BE(6), bss = b.readUInt32BE(10), sym = b.readUInt32BE(14), size = text + data;
  b.length <= LIMIT ? pass(`${name}.prg: ${b.length} of ${LIMIT} bytes`) : fail(`${name}.prg is ${b.length} bytes, over ${LIMIT}`);
  size + bss <= MEMORY ? pass(`memory: ${size + bss} of ${MEMORY} bytes`) : fail(`needs ${size + bss} bytes of memory, more than ${MEMORY}`);
  let p = 28 + size + sym, at = b.length >= p + 4 ? b.readUInt32BE(p) : NaN, n = 0, ok = b.readUInt16BE(0) === 0x601A && !(at & 1) && at + 4 <= size || at === 0;
  if (at) { n = 1; p += 4; for (; p < b.length && b[p]; p++) if (b[p] === 1) at += 254; else { at += b[p]; n++; if (b[p] & 1 || at + 4 > size) ok = false; } ok &&= p === b.length - 1; }
  ok ? pass(`a TOS program with ${n} relocations`) : fail('not a valid TOS program: header or relocation table');
  const built = f(`build/${name}.prg`); if (existsSync(built) && !readFileSync(built).equals(b)) warn('build and release differ: capture with --release');
}
existsSync(f('readme.md')) ? pass('readme.md') : fail('missing readme.md');
if (!existsSync(f(`${name}.nfo`))) fail(`missing ${name}.nfo`);
else /^\s*harness\s*[.:]+\s*\S/im.test(readFileSync(f(`${name}.nfo`), 'utf8')) ? pass(`${name}.nfo with harness line`) : fail(`${name}.nfo has no line "harness ..... <name>"`);
const media = existsSync(f('media')) ? readdirSync(f('media')) : [];
for (const m of ['contact_sheet.jpg', 'pouet_400x300.jpg']) media.includes(m) ? pass(`media/${m}`) : fail(`missing media/${m}`);
media.some(m => /^hero_.*\.png$/.test(m)) ? pass('media/hero_*.png') : fail('missing media/hero_*.png');
const wav = [f(`check/${name}_release.wav`), f(`check/${name}.wav`)].find(existsSync);
if (!wav) warn('no capture in check/: run capture.mjs <dir> sheet <seconds> --release');
else {
  const r = spawnSync(process.env.PYTHON ?? (process.platform === 'win32' ? 'python' : 'python3'), [join(here, '../../Latent_Amiga500_40k/tools/audio_analyze.py'), wav, '--check'], { encoding: 'utf8' });
  for (const l of (r.stdout ?? '').split(/\r?\n/).filter(l => /^(Active audio|Peak|Tuning|\[FAIL)/.test(l))) console.log('  ' + l);
  r.status === 0 ? pass('audio check') : fail('audio check');
}
console.log(fails ? `\n${fails} failed` : '\nall passed'); process.exitCode = fails ? 1 : 0;
