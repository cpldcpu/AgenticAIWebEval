// Release check for a Plus/4 one-file demo. Usage: node tools/preflight.mjs <demo-dir>
// Env: PYTHON = a Python with numpy, for the audio check
import { spawnSync } from 'node:child_process';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join, basename, resolve } from 'node:path';
const LIMIT = 60673, here = import.meta.dirname, dir = resolve(process.argv[2] ?? '.'), name = basename(dir).replace(/^\d+_/, '');
let fails = 0; const pass = m => console.log(`[PASS] ${m}`), warn = m => console.log(`[WARN] ${m}`), fail = m => { fails++; console.log(`[FAIL] ${m}`); };
const f = n => join(dir, n), prg = f(`${name}.prg`);
if (!existsSync(prg)) fail(`missing ${name}.prg (build.mjs --release)`);
else {
  const b = readFileSync(prg);
  b.length <= LIMIT ? pass(`${name}.prg: ${b.length} of ${LIMIT} bytes, ${Math.ceil(b.length / 254)} blocks`) : fail(`${name}.prg is ${b.length} bytes, over ${LIMIT}`);
  b[0] === 1 && b[1] === 0x10 ? pass('loads at $1001') : fail('does not load at $1001');
  b[6] === 0x9e ? pass('starts with a BASIC SYS line') : fail('no BASIC SYS line at the start: RUN will not work');
  const built = f(`build/${name}.prg`);
  if (existsSync(built) && !readFileSync(built).equals(b)) warn('build and release differ: capture with --release');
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
