// Run a demo's PRG in the headless VirtualC64 core (LatentCap64) and capture it.
// Usage: node tools/capture.mjs <demo-dir> <mode> [options] [--release] [--sid 6581|8580]
//   sheet  [seconds=60] [cols=4]   contact sheet of 16 evenly spaced frames + WAV
//   shots  f1,f2,...               PNGs of these frames (384x272) + WAV
//   audio  [seconds=60]            WAV only, plus the SID registers of every frame as CSV
//   dump   f1,f2,...               64 KB RAM, colour RAM and chip registers at these frames (see tools/dbg.py)
//   inspect f1,f2,...              PNGs and dumps of the same frames, in check/inspect/
//   video  [seconds=60] [from]     MP4 of every frame with sound (needs ffmpeg); from = first frame, default: RUN
//   media  name:f,... f1,...,f16   release media: hero_<name>.png (4x), pouet_400x300.jpg, contact_sheet.jpg
// Frames count from power-on, 50.12 per second. RUN is typed at about frame 61 (printed); the packer needs some more.
// Output: <demo-dir>/check/, media: <demo-dir>/media/. --release takes <demo-dir>/<name>.prg instead of the build.
// Env: LATENTCAP64 = the program; C64_ROMS = folder with basic*.bin, kernal*.bin, chargen*.bin (default: open ROMs);
//      CAP_JOY = "FRAME:udlrf,FRAME:0,..." joystick in port 2: directions and fire, 0 lets go
//      CAP_SET = "KEY=VAL,..." VirtualC64 options, for example VICII.REVISION=PAL_6569_R3
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readdirSync, rmSync, copyFileSync } from 'node:fs';
import { join, basename, resolve } from 'node:path';
import os from 'node:os';

const FPS = 985248 / 19656;
const here = import.meta.dirname, raw = process.argv.slice(2);
const release = raw.includes('--release'), si = raw.indexOf('--sid'), sid = si >= 0 ? raw[si + 1] : '';
const [dirArg, mode = 'sheet', ...rest] = raw.filter((a, i) => a !== '--release' && a !== '--sid' && !(si >= 0 && i === si + 1));
if (!dirArg) { console.error('usage: node tools/capture.mjs <demo-dir> sheet|shots|audio|dump|inspect|video|media ...'); process.exit(2); }
const dir = resolve(dirArg), name = basename(dir).replace(/^\d+_/, '');
const prg = join(dir, release ? '.' : 'build', `${name}.prg`);
const built = resolve(here, '../../c64_work/tools/vcbuild');
const cap = process.env.LATENTCAP64 ?? ['LatentCap64.exe', 'LatentCap64'].map(f => join(built, f)).find(existsSync);
if (!cap || !existsSync(cap)) throw new Error('LatentCap64 not found: run tools/setup.sh');
if (!existsSync(prg)) throw new Error(`missing ${prg}: run tools/build.mjs first`);

const common = ['--prg', prg, ...(sid ? ['--sid', sid] : [])];
for (const kv of (process.env.CAP_SET ?? '').split(',').filter(Boolean)) common.push('--set', kv);
if (process.env.CAP_JOY) common.push('--joy', process.env.CAP_JOY);
if (process.env.C64_ROMS) for (const r of ['basic', 'kernal', 'chargen']) {
  const f = readdirSync(process.env.C64_ROMS).find(f => f.startsWith(r)); if (!f) throw new Error(`no ${r}* in C64_ROMS`);
  common.push(`--${r}`, join(process.env.C64_ROMS, f));
}
const run = (out, a) => execFileSync(cap, [...common, '--out', out, ...a], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'inherit'], maxBuffer: 1 << 26 });
const ff = a => execFileSync('ffmpeg', ['-loglevel', 'error', '-y', ...a]);
const list = s => { if (!/^\d+(,\d+)*$/.test(s ?? '')) throw new Error(`${mode} needs frame numbers, for example 300,301,302`); return s.split(',').map(Number); };
const outDir = join(dir, 'check', mode === 'inspect' ? 'inspect' : ''), out = join(outDir, name + (sid ? `_${sid}` : '') + (release ? '_release' : ''));
mkdirSync(outDir, { recursive: true });
const t0 = Date.now(), done = w => console.log(`done in ${((Date.now() - t0) / 1000).toFixed(1)} s -> ${w}`);
console.log('Capturing', prg);

if (mode === 'sheet') {
  const frames = Math.round(Number(rest[0] ?? 60) * FPS), cols = Number(rest[1] ?? 4);
  const shots = Array.from({ length: 16 }, (_, i) => Math.round((i + 0.5) / 16 * frames));
  process.stdout.write(run(out, ['--frames', frames, '--shots', shots.join(','), '--sheet', cols].map(String)));
} else if (['shots', 'dump', 'inspect'].includes(mode)) {
  const f = list(rest[0]), a = ['--frames', String(Math.max(...f) + 1)];
  if (mode !== 'dump') a.push('--shots', f.join(',')); if (mode !== 'shots') a.push('--dump', f.join(','));
  process.stdout.write(run(out, a));
} else if (mode === 'audio') process.stdout.write(run(out, ['--frames', String(Math.round(Number(rest[0] ?? 60) * FPS)), '--sidlog']));
else if (mode === 'video' || mode === 'media') {
  const tmp = mkdtempSync(join(os.tmpdir(), 'latentcap64-')), t = join(tmp, 'v');
  try {
    if (mode === 'video') {
      const frames = Math.round(Number(rest[0] ?? 60) * FPS), log = run(t, ['--frames', String(frames), '--every', '1']);
      const from = Number(rest[1] ?? log.match(/RUN at frame (\d+)/)[1]), mp4 = `${out}.mp4`;
      ff(['-framerate', String(FPS), '-start_number', String(from), '-i', `${t}_f%05d.png`, '-ss', String(from / FPS), '-i', `${t}.wav`, '-map', '0:v', '-map', '1:a',
        '-vf', 'scale=1536:1088:flags=neighbor,format=yuv420p', '-c:v', 'libx264', '-crf', '18', '-preset', 'fast', '-af', 'volume=9dB,alimiter=limit=0.95', '-c:a', 'aac', '-b:a', '192k', '-shortest', mp4]);
      copyFileSync(`${t}.wav`, `${out}.wav`); done(mp4);
    } else {
      const heroes = (rest[0] ?? '').split(',').map(h => h.split(':')), sheet = list(rest[1]);
      if (heroes.some(h => !h[0] || !/^\d+$/.test(h[1] ?? '')) || sheet.length !== 16) throw new Error('media needs name:frame,... and 16 sheet frames');
      const all = [...new Set([...heroes.map(h => +h[1]), ...sheet])].sort((a, b) => a - b), shot = f => `${t}_f${String(f).padStart(5, '0')}.png`, media = join(dir, 'media');
      run(t, ['--frames', String(all.at(-1) + 1), '--shots', all.join(',')]);
      mkdirSync(media, { recursive: true });
      for (const [n, f] of heroes) ff(['-i', shot(f), '-vf', 'scale=iw*4:ih*4:flags=neighbor', join(media, `hero_${n}.png`)]);
      ff(['-i', shot(heroes[0][1]), '-vf', 'crop=362:272,scale=1448:1088:flags=neighbor,scale=400:300:flags=area', '-q:v', '1', join(media, 'pouet_400x300.jpg')]);
      sheet.forEach((f, i) => copyFileSync(shot(f), join(tmp, `s_${String(i).padStart(2, '0')}.png`)));
      ff(['-i', join(tmp, 's_%02d.png'), '-vf', 'tile=4x4:padding=4:color=black', '-frames:v', '1', '-q:v', '2', join(media, 'contact_sheet.jpg')]);
      done(media);
    }
  } finally { rmSync(tmp, { recursive: true, force: true }); }
  process.exit(0);
} else throw new Error(`unknown mode ${mode}`);
done(outDir);
