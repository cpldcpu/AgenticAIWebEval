// Run a demo's tape in the headless SpectREM core (LatentCapZX) and capture it.
// Usage: node tools/capture.mjs <demo-dir> <mode> [options] [--release]
//   sheet  [seconds=60] [cols=4]   contact sheet of 16 evenly spaced frames + WAV
//   shots  f1,f2,...               PNGs of these frames (352x288) + WAV; the palette index is the colour, 8 = BRIGHT
//   audio  [seconds=60]            WAV only, plus the AY's 14 registers of every frame as CSV
//   dump   f1,f2,...               RAM as the CPU sees it and all eight banks (read the first with dbg.py of the C64 tools)
//   inspect f1,f2,...              PNGs and dumps of the same frames, in check/inspect/
//   trace  f1,f2,...               every write to the paging port, the border, the AY and the attributes in these frames, with line and cycle
//   motion [seconds=60]           CSV per frame: changed dots, colours, idle cycles, writes to bitmap and attributes, screen switches
//   profile f1,f2,...              cycles per address in these frames
//   video  [seconds=60] [from]     MP4 of every frame with sound (needs ffmpeg); from = first frame, default: RUN
//   media  name:f,... f1,...,f16   release media: hero_<name>.png (4x), pouet_400x300.jpg, contact_sheet.jpg
// Frames count from power-on, 50.02 per second. The tape goes in at frame 150; the frame of the start is printed.
// Output: <demo-dir>/check/, media: <demo-dir>/media/. --release takes <demo-dir>/<name>.tap instead of the build.
// Env: LATENTCAPZX = the program; CAP_KEYS = "FRAME:chars,FRAME:-,..." keys held down, _ space, ^ enter, - lets go;
//      CAP_JOY = "FRAME:udlrf,FRAME:0,..." a Kempston joystick, 0 lets go
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, rmSync, copyFileSync } from 'node:fs';
import { join, basename, resolve } from 'node:path';
import os from 'node:os';

const FPS = 3546900 / 70908;
const here = import.meta.dirname, raw = process.argv.slice(2);
const release = raw.includes('--release');
const [dirArg, mode = 'sheet', ...rest] = raw.filter(a => a !== '--release');
if (!dirArg) { console.error('usage: node tools/capture.mjs <demo-dir> sheet|shots|audio|dump|inspect|trace|motion|profile|video|media ...'); process.exit(2); }
const dir = resolve(dirArg), name = basename(dir).replace(/^\d+_/, '');
const tap = join(dir, release ? '.' : 'build', `${name}.tap`);
const built = resolve(here, '../../spectrum_work/tools/capbuild');
const cap = process.env.LATENTCAPZX ?? ['LatentCapZX.exe', 'LatentCapZX'].map(f => join(built, f)).find(existsSync);
if (!cap || !existsSync(cap)) throw new Error('LatentCapZX not found: run tools/setup.sh');
if (!existsSync(tap)) throw new Error(`missing ${tap}: run tools/build.mjs first`);

const common = ['--tap', tap];
if (process.env.CAP_JOY) common.push('--joy', process.env.CAP_JOY);
if (process.env.CAP_KEYS) common.push('--keys', process.env.CAP_KEYS);
const run = (out, a) => execFileSync(cap, [...common, '--out', out, ...a], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'inherit'], maxBuffer: 1 << 26 });
const ff = a => execFileSync('ffmpeg', ['-loglevel', 'error', '-y', ...a]);
const list = s => { if (!/^\d+(,\d+)*$/.test(s ?? '')) throw new Error(`${mode} needs frame numbers, for example 300,301,302`); return s.split(',').map(Number); };
const outDir = join(dir, 'check', mode === 'inspect' ? 'inspect' : ''), out = join(outDir, name + (release ? '_release' : ''));
mkdirSync(outDir, { recursive: true });
const t0 = Date.now(), done = w => console.log(`done in ${((Date.now() - t0) / 1000).toFixed(1)} s -> ${w}`);
console.log('Capturing', tap);

if (mode === 'sheet') {
  const frames = Math.round(Number(rest[0] ?? 60) * FPS), cols = Number(rest[1] ?? 4);
  const shots = Array.from({ length: 16 }, (_, i) => Math.round((i + 0.5) / 16 * frames));
  process.stdout.write(run(out, ['--frames', frames, '--shots', shots.join(','), '--sheet', cols].map(String)));
} else if (['shots', 'dump', 'inspect', 'trace', 'profile'].includes(mode)) {
  const f = list(rest[0]), a = ['--frames', String(Math.max(...f) + 1)];
  if (['shots', 'inspect'].includes(mode)) a.push('--shots', f.join(',')); if (['dump', 'inspect'].includes(mode)) a.push('--dump', f.join(','));
  if (['trace', 'profile'].includes(mode)) a.push('--' + mode, f.join(','));
  process.stdout.write(run(out, a));
} else if (mode === 'audio' || mode === 'motion') process.stdout.write(run(out, ['--frames', String(Math.round(Number(rest[0] ?? 60) * FPS)), mode === 'audio' ? '--aylog' : '--motion']));
else if (mode === 'video' || mode === 'media') {
  const tmp = mkdtempSync(join(os.tmpdir(), 'latentcapzx-')), t = join(tmp, 'v');
  try {
    if (mode === 'video') {
      const frames = Math.round(Number(rest[0] ?? 60) * FPS), log = run(t, ['--frames', String(frames), '--every', '1']);
      const from = Number(rest[1] ?? log.match(/RUN at frame (\d+)/)[1]), mp4 = `${out}.mp4`;
      ff(['-framerate', String(FPS), '-start_number', String(from), '-i', `${t}_f%05d.png`, '-ss', String(from / FPS), '-i', `${t}.wav`, '-map', '0:v', '-map', '1:a',
        '-vf', 'scale=1408:1152:flags=neighbor,format=yuv420p', '-c:v', 'libx264', '-crf', '18', '-preset', 'fast', '-af', 'alimiter=limit=0.95', '-c:a', 'aac', '-b:a', '192k', '-shortest', mp4]);
      copyFileSync(`${t}.wav`, `${out}.wav`); done(mp4);
    } else {
      const heroes = (rest[0] ?? '').split(',').map(h => h.split(':')), sheet = list(rest[1]);
      if (heroes.some(h => !h[0] || !/^\d+$/.test(h[1] ?? '')) || sheet.length !== 16) throw new Error('media needs name:frame,... and 16 sheet frames');
      const all = [...new Set([...heroes.map(h => +h[1]), ...sheet])].sort((a, b) => a - b), shot = f => `${t}_f${String(f).padStart(5, '0')}.png`, media = join(dir, 'media');
      run(t, ['--frames', String(all.at(-1) + 1), '--shots', all.join(',')]);
      mkdirSync(media, { recursive: true });
      for (const [n, f] of heroes) ff(['-i', shot(f), '-vf', 'scale=iw*4:ih*4:flags=neighbor', join(media, `hero_${n}.png`)]);
      ff(['-i', shot(heroes[0][1]), '-vf', 'crop=320:240,scale=1280:960:flags=neighbor,scale=400:300:flags=area', '-q:v', '1', join(media, 'pouet_400x300.jpg')]);
      sheet.forEach((f, i) => copyFileSync(shot(f), join(tmp, `s_${String(i).padStart(2, '0')}.png`)));
      ff(['-i', join(tmp, 's_%02d.png'), '-vf', 'tile=4x4:padding=4:color=black', '-frames:v', '1', '-q:v', '2', join(media, 'contact_sheet.jpg')]);
      done(media);
    }
  } finally { rmSync(tmp, { recursive: true, force: true }); }
  process.exit(0);
} else throw new Error(`unknown mode ${mode}`);
done(outDir);
