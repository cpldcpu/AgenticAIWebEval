// Run a demo in the headless Atari ST (LatentCapST: Hatari's cycle-exact core, 520ST, 512 KB) and capture it.
// Usage: node tools/capture.mjs <demo-dir> <mode> [options] [--release]
//   sheet  [seconds=60] [cols=4]   contact sheet of 16 evenly spaced frames + WAV
//   shots  f1,f2,...               PNG of these frames (416x276, borders included) + WAV
//   audio  [seconds=60]            WAV, and the YM2149's registers of every frame as CSV
//   dump   f1,f2,...               the 512 KB of RAM at these frames
//   motion [seconds=60]            CSV per frame: changed dots, colours, address of the screen
//   check  [seconds=60]            new pictures per second, and the demo's own meter (DBG!): late pictures, missed music calls
//   marks  label,... [seconds=60]  on which raster lines the CPU passes these labels: first, median, last
//   video  [seconds=60] [from]     MP4 of every frame with sound (needs ffmpeg); from = first frame, default: the start of the program
//   media  name:f,... f1,...,f16   release media: hero_<name>.png (3x), pouet_400x300.jpg, contact_sheet.jpg
// Frames count from the reset, 50.05 per second. The frame in which the program starts is printed (RUN at frame ...).
// Output: <demo-dir>/check/, media: <demo-dir>/media/. --release takes <demo-dir>/<name>.prg instead of the build.
// Env: LATENTCAPST = the program; ST_TOS = another TOS (default EmuTOS); CAP_KEYS = "FRAME:HEX,FRAME:-HEX,..." ST scan codes, - lets go
import { execFileSync, spawnSync } from 'node:child_process';
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { basename, join, resolve } from 'node:path';
import os from 'node:os';

const FPS = 8021247 / 160256, here = import.meta.dirname, raw = process.argv.slice(2), release = raw.includes('--release');
const [dirArg, mode = 'sheet', ...rest] = raw.filter(a => a !== '--release');
if (!dirArg) { console.error('usage: node tools/capture.mjs <demo-dir> sheet|shots|audio|dump|motion|check|marks|video|media ...'); process.exit(2); }
const dir = resolve(dirArg), name = basename(dir).replace(/^\d+_/, ''), work = resolve(here, '../../atarist_work/tools');
const prg = join(dir, release ? '.' : 'build', `${name}.prg`), cap = process.env.LATENTCAPST ?? join(work, 'LatentCapST'), tos = process.env.ST_TOS ?? resolve(here, '../../site/atarist/etos192uk.img');
if (!existsSync(cap) || !existsSync(tos)) throw new Error('LatentCapST not found: run tools/setup.sh');
if (!existsSync(prg)) throw new Error(`missing ${prg}: run tools/build.mjs first`);
const tmp = mkdtempSync(join(os.tmpdir(), 'latentcapst-')); process.on('exit', () => rmSync(tmp, { recursive: true, force: true }));
mkdirSync(join(tmp, 'c')); copyFileSync(tos, join(tmp, 'tos.img')); copyFileSync(prg, join(tmp, 'c/DEMO.PRG'));
const run = (out, ...a) => execFileSync(cap, ['--dir', tmp, '--out', out, ...(process.env.CAP_KEYS ? ['--keys', process.env.CAP_KEYS] : []), ...a.map(String)], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'inherit'], maxBuffer: 1 << 28, env: { ...process.env, HOME: tmp } });
const both = (out, ...a) => { const r = spawnSync(cap, ['--dir', tmp, '--out', out, ...a.map(String)], { encoding: 'utf8', maxBuffer: 1 << 28, env: { ...process.env, HOME: tmp } }); return r.stdout + r.stderr; }; // the debugger writes to stderr
const ff = a => execFileSync('ffmpeg', ['-loglevel', 'error', '-y', ...a]);
const list = s => { if (!/^\d+(,\d+)*$/.test(s ?? '')) throw new Error(`${mode} needs frame numbers, for example 300,301,302`); return s.split(',').map(Number); };
const count = s => Math.round(Number(s ?? 60) * FPS), check = join(dir, 'check'), out = join(check, name + (release ? '_release' : '')), t = join(tmp, 'v');
const start = log => Number(log.match(/RUN at frame (\d+)/)?.[1] ?? NaN), csv = f => readFileSync(f, 'utf8').trim().split('\n').slice(1).map(l => l.split(',').map(Number));
mkdirSync(check, { recursive: true });
console.log('Capturing', prg);

if (mode === 'sheet') {
  const n = count(rest[0]); process.stdout.write(run(out, '--frames', n, '--shots', Array.from({ length: 16 }, (_, i) => Math.round((i + 0.5) / 16 * n)).join(','), '--sheet', rest[1] ?? 4));
} else if (mode === 'shots' || mode === 'dump') { const f = list(rest[0]); process.stdout.write(run(out, '--frames', Math.max(...f), mode === 'dump' ? '--dump' : '--shots', f.join(','))); }
else if (mode === 'audio') process.stdout.write(run(out, '--frames', count(rest[0]), '--ymlog'));
else if (mode === 'motion') process.stdout.write(run(out, '--frames', count(rest[0]), '--motion'));
else if (mode === 'check') {
  const n = count(rest[0]), mid = Math.max(400, n >> 1), log = run(t, '--frames', n, '--motion', '--dump', `${mid},${n}`), from = start(log), rows = csv(`${t}_motion.csv`).filter(r => r[0] > from);
  process.stdout.write(log);
  const per = []; for (let i = 0; i + 50 <= rows.length; i += 50) per.push(rows.slice(i, i + 50).filter(r => r[1]).length);
  console.log(`new pictures in each block of 50 frames after the start:\n  ${per.join(' ')}`);
  const meter = f => { const d = readFileSync(`${t}_d${String(f).padStart(5, '0')}_ram.bin`), p = d.indexOf('DBG!'); return p < 0 ? null : [0, 1, 2, 3].map(i => d.readUInt16BE(p + 4 + 2 * i)); };
  const a = meter(mid), b = meter(n);
  if (!a || !b) console.log('no DBG! meter in memory');
  else {
    const d = b.map((x, i) => x - a[i] & 65535), missed = n - mid - d[2];
    console.log(`meter, frames ${mid} to ${n}: ${d[0]} pictures drawn, ${missed} music calls missed; since the start ${b[1]} pictures late, ${b[3]} waits for a part`);
    if (b[1] || Math.abs(missed) > 1) process.exitCode = 1;
  }
} else if (mode === 'marks') {
  const labels = (rest[0] ?? '').split(','), map = JSON.parse(readFileSync(join(dir, 'build', `${name}.map.json`), 'utf8'));
  for (const l of labels) if (!(l in map)) throw new Error(`no label "${l}" in the program`);
  const log = both(t, '--frames', count(rest[1]), '--mark', labels.map(l => map[l].toString(16)).join(',')), at = Object.fromEntries([...log.matchAll(/MARK ([0-9A-F]+) is \$([0-9A-F]+)/g)].map(m => [parseInt(m[2], 16), parseInt(m[1], 16)]));
  const seen = {}; let value = null;
  for (const l of log.split('\n')) { const v = l.match(/^\s+\$([0-9a-f]+)$/i), c = l.match(/pc = \$([0-9a-f]+)/i); if (v) value = parseInt(v[1], 16); else if (c && value !== null) { (seen[at[parseInt(c[1], 16)]] ??= []).push(value); value = null; } }
  for (const l of labels) { const v = (seen[map[l]] ?? []).sort((x, y) => x - y); console.log(v.length ? `${l}: raster line ${v[0]} to ${v.at(-1)} of 313, median of the changes ${v[v.length >> 1]}, ${v.length} changes` : `${l}: never reached`); }
} else if (mode === 'video') {
  const n = count(rest[0]), log = run(t, '--frames', n, '--every', 1), from = Number(rest[1] ?? start(log)); process.stdout.write(log);
  ff(['-framerate', String(FPS), '-start_number', String(from), '-i', `${t}_f%05d.png`, '-ss', String(from / FPS), '-i', `${t}.wav`, '-map', '0:v', '-map', '1:a', '-vf', 'scale=iw*3:ih*3:flags=neighbor,format=yuv420p',
    '-c:v', 'libx264', '-crf', '20', '-preset', 'fast', '-c:a', 'aac', '-b:a', '192k', '-shortest', `${out}.mp4`]);
  copyFileSync(`${t}.wav`, `${out}.wav`);
} else if (mode === 'media') {
  const heroes = (rest[0] ?? '').split(',').map(h => h.split(':')), sheet = list(rest[1]), media = join(dir, 'media'), shot = f => `${t}_f${String(f).padStart(5, '0')}.png`;
  if (heroes.some(h => !h[0] || !/^\d+$/.test(h[1] ?? '')) || sheet.length !== 16) throw new Error('media needs name:frame,... and 16 sheet frames');
  const all = [...new Set([...heroes.map(h => +h[1]), ...sheet])]; run(t, '--frames', Math.max(...all), '--shots', all.join(',')); mkdirSync(media, { recursive: true });
  for (const [n, f] of heroes) ff(['-i', shot(f), '-vf', 'crop=384:252,scale=iw*3:ih*3:flags=neighbor', join(media, `hero_${n}.png`)]);
  ff(['-i', shot(heroes[0][1]), '-vf', 'crop=336:252,scale=1344:1008:flags=neighbor,scale=400:300:flags=area', '-q:v', '1', join(media, 'pouet_400x300.jpg')]);
  sheet.forEach((f, i) => copyFileSync(shot(f), join(tmp, `s_${String(i).padStart(2, '0')}.png`)));
  ff(['-i', join(tmp, 's_%02d.png'), '-vf', 'tile=4x4:padding=4:color=black', '-frames:v', '1', '-q:v', '6', join(media, 'contact_sheet.jpg')]);
  console.log('->', media);
} else throw new Error(`unknown mode ${mode}`);
if (!['check', 'marks', 'media'].includes(mode)) console.log('->', check);
