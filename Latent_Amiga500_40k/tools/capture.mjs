// Run an intro's ADF in the headless vAmiga core (LatentCap) and capture it.
// Usage: node tools/capture.mjs <intro-dir> <mode> [options] [--aros] [--release]
//   sheet  [seconds=60] [cols=4]   contact sheet of evenly spaced frames + WAV
//   shots  f1,f2,...               full-size PNGs of these frames + WAV
//   audio  [seconds=60]            WAV only
//   video  [seconds=60] [from=380] MP4 of every frame from frame <from> with the audio (needs ffmpeg
//                                  on PATH; X264_PRESET sets the encoder's preset, default fast)
//   media  name:f,name:f,... f1,...,f16
//                                  release media into <intro-dir>/media/: hero_<name>.png per named frame
//                                  (full 716x570 capture, doubled with nearest neighbour), pouet_400x300.jpg
//                                  from the first hero (4:3 crop), contact_sheet.jpg (4x4 of the 16 frames)
//   inspect f1,f2,...              PNGs and matching dumps under check/inspect/
//   check  [seconds=180]           register hazards (a blitter register written during a blit, COPJMP during
//                                  a blit, write-only registers read, ECS registers) and repeated frames
//   --slop                         boot with KickSlopStart, the free 1.3 replacement bundled with vAmiga
//   --release                      use the published ADF in the intro directory
//   dump   f1,f2,...               chip/slow RAM + registers at these frames (see tools/dbg.py)
//   --aros                         boot with vAmiga's bundled AROS ROM + ext ROM (writes *_aros.*)
// Frame numbers count from power-on (PAL, 50 frames/s); the boot from floppy
// takes about 420 frames on Kickstart 1.3. Output goes to <intro-dir>/check/.
// Env: AMIGA_ROM (default D:/Emulators/WinUAE/ROMs/KICK13.ROM),
//      AMIGA_EXT (optional extended ROM path),
//      AROS_VER (default aros-20250219; override e.g. aros-20260820),
//      LATENTCAP (default amiga_work/tools/vAmiga/build/LatentCap.exe),
//      CAP_SET="KEY=VAL,KEY=VAL" extra emulator options (applied after the defaults below).
// Audio panning: vAmiga's defaults put channels 0/3 right and 1/2 left, mirrored from the A500
// (0/3 left, 1/2 right). We set hardware sides at 85/15 separation (pan = (1 + sin(v*pi/200))/2);
// use CAP_SET=AUD.PAN0=300,AUD.PAN1=100,AUD.PAN2=100,AUD.PAN3=300 for 100% hardware separation.
import { latentcap, bundledRom } from './toolchain.mjs';
import { machineOf } from './machines.mjs';
import { execFileSync, spawn } from 'node:child_process';
import { mkdtempSync, rmSync, mkdirSync, existsSync, copyFileSync } from 'node:fs';
import { join, basename, resolve } from 'node:path';
import os from 'node:os';

const rawArgs = process.argv.slice(2);
const useAros = rawArgs.includes('--aros');
const useSlop = rawArgs.includes('--slop');
const release = rawArgs.includes('--release');
const cleanArgs = rawArgs.filter(a => a !== '--aros' && a !== '--slop' && a !== '--release');
const [dirArg, mode = 'sheet', ...rest] = cleanArgs;
const dir = resolve(dirArg);
const name = basename(dir).replace(/^\d+_/, '');
const adf = join(dir, release ? '.' : 'build', `${name}.adf`);
const cap = latentcap();
if (!existsSync(adf)) throw new Error(`missing ${adf}: run tools/build.mjs first`);

const machine = machineOf(dir);                 // "machine" in source/disk.json; default: a500
let rom = machine.aga ? machine.rom() : process.env.AMIGA_ROM ?? 'D:/Emulators/WinUAE/ROMs/KICK13.ROM';
let ext = process.env.AMIGA_EXT ?? '';
let outSuffix = '';
if (useAros) {
  const arosVer = process.env.AROS_VER ?? 'aros-20250219';
  rom = bundledRom(`${arosVer}-rom.dataset`);
  ext = bundledRom(`${arosVer}-ext.dataset`);
  outSuffix = '_aros';
} else if (!machine.aga && (useSlop || (!process.env.AMIGA_ROM && !existsSync(rom)))) {
  if (!useSlop) console.warn('No Kickstart 1.3 (AMIGA_ROM): using KickSlopStart, a free replacement. Check the release on 1.3.');
  rom = bundledRom('kickslopstart-00-02-72.dataset');
}

const outDir = join(dir, 'check', mode === 'inspect' ? 'inspect' : '');
if (mode === 'inspect' && useSlop) outSuffix += '_slop';
if (mode === 'inspect' && release) outSuffix += '_release';
console.log('Capturing', adf);
mkdirSync(outDir, { recursive: true });
const args = ['--rom', rom, ...(ext ? ['--ext', ext] : []), '--adf', adf, '--out', join(outDir, `${name}${outSuffix}`)];
const defaults = ['AUD.PAN0=250', 'AUD.PAN1=150', 'AUD.PAN2=150', 'AUD.PAN3=250'];
for (const kv of [...defaults, ...machine.cap, ...(process.env.CAP_SET ?? '').split(',').filter(Boolean)]) args.push('--set', kv);

if (mode === 'sheet') {
  const secs = Number(rest[0] ?? 60), cols = Number(rest[1] ?? 4);
  const frames = Math.round(secs * 50);
  const n = cols * Math.max(2, Math.round(16 / cols));
  const shots = Array.from({ length: n }, (_, i) => Math.round(((i + 0.5) / n) * frames));
  args.push('--frames', String(frames), '--shots', shots.join(','), '--sheet', String(cols));
} else if (mode === 'shots') {
  const shots = (rest[0] ?? '').split(',').map(Number);
  args.push('--frames', String(Math.max(...shots) + 1), '--shots', shots.join(','));
} else if (mode === 'inspect') {
  if (!/^\d+(,\d+)*$/.test(rest[0] ?? '')) throw new Error('inspect needs frame numbers, e.g. 2019,2020,2021');
  const frames = rest[0].split(',').map(Number);
  if (!frames.every(Number.isSafeInteger)) throw new Error('Invalid frame number');
  args.push('--frames', String(Math.max(...frames) + 1), '--shots', rest[0], '--dump', rest[0]);
} else if (mode === 'dump') {
  // RAM and registers at these frames (<name>_dNNNNN_chip.bin / _slow.bin / _regs.txt); read a
  // production's debug block with tools/dbg.py
  const fr = (rest[0] ?? '').split(',').map(Number);
  args.push('--frames', String(Math.max(...fr) + 1), '--dump', fr.join(','));
} else if (mode === 'audio') {
  args.push('--frames', String(Math.round(Number(rest[0] ?? 60) * 50)));
} else if (mode === 'video') {
  const secs = Number(rest[0] ?? 60), from = Number(rest[1] ?? 380);
  const tmp = mkdtempSync(join(os.tmpdir(), 'latentcap-'));
  args[args.indexOf('--out') + 1] = join(tmp, 'v');
  args.push('--frames', String(Math.round(secs * 50)), '--raw', String(from), '--check');
  const t0 = Date.now();
  const mp4 = join(outDir, `${name}${outSuffix}.mp4`), silent = join(tmp, 'v.mkv');
  // LatentCap pipes every frame straight into ffmpeg: nothing but the encoded video touches the disk
  const enc = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '716x285', '-framerate', '49.92',
    '-i', '-', '-vf', 'scale=1024:816:flags=neighbor,format=yuv420p',
    '-c:v', 'libx264', '-crf', '18', '-preset', process.env.X264_PRESET ?? 'fast', silent], { stdio: ['pipe', 'inherit', 'inherit'] });
  const emu = spawn(cap, args, { stdio: ['ignore', 'pipe', 'inherit'] });
  emu.stdout.pipe(enc.stdin);
  const done = (p, n) => new Promise((ok, no) => { p.on('error', no); p.on('close', c => c === 0 ? ok() : no(new Error(`${n} failed (${c})`))); });
  await Promise.all([done(emu, 'LatentCap'), done(enc, 'ffmpeg')]);
  // PAL frame rate 49.92 Hz; Paula output is quiet in vAmiga, so +10 dB with a limiter
  execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-i', silent, '-ss', String(from / 49.92), '-i', join(tmp, 'v.wav'),
    '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
    '-af', 'volume=10dB,alimiter=limit=0.95', '-c:a', 'aac', '-b:a', '256k', '-shortest', mp4]);
  rmSync(tmp, { recursive: true, force: true });
  console.log(`done in ${((Date.now() - t0) / 1000).toFixed(1)} s -> ${mp4}`);
  process.exit(0);
} else if (mode === 'media') {
  const heroes = (rest[0] ?? '').split(',').filter(Boolean).map(h => { const [n, f] = h.split(':'); return { n, f: Number(f) }; });
  const sheet = (rest[1] ?? '').split(',').filter(Boolean).map(Number);
  if (!heroes.length || heroes.some(h => !h.n || !(h.f >= 0)) || sheet.length !== 16)
    throw new Error('media needs name:frame,... and 16 sheet frames');
  const all = [...new Set([...heroes.map(h => h.f), ...sheet])].sort((a, b) => a - b);
  const tmp = mkdtempSync(join(os.tmpdir(), 'latentcap-'));
  args[args.indexOf('--out') + 1] = join(tmp, 'm');
  args.push('--frames', String(all[all.length - 1] + 1), '--shots', all.join(','));
  const t0 = Date.now();
  execFileSync(cap, args, { encoding: 'utf8', maxBuffer: 1 << 26 });
  const media = join(dir, 'media');
  mkdirSync(media, { recursive: true });
  const shot = f => join(tmp, `m_f${String(f).padStart(5, '0')}.png`);
  const ff = a => execFileSync('ffmpeg', ['-loglevel', 'error', '-y', ...a]);
  for (const h of heroes)
    ff(['-i', shot(h.f), '-vf', 'scale=iw*2:ih*2:flags=neighbor', join(media, `hero_${h.n}.png`)]);
  // 716x570 is 1.256:1; crop the sides' share of a 4:3 frame from top and bottom instead
  ff(['-i', shot(heroes[0].f), '-vf', 'crop=716:537,scale=400:300:flags=lanczos', '-q:v', '1',
    join(media, 'pouet_400x300.jpg')]);
  sheet.forEach((f, i) => copyFileSync(shot(f), join(tmp, `s_${String(i).padStart(2, '0')}.png`)));
  ff(['-i', join(tmp, 's_%02d.png'), '-vf', 'scale=480:382:flags=area,tile=4x4:padding=4:color=black',
    '-frames:v', '1', '-q:v', '2', join(media, 'contact_sheet.jpg')]);
  rmSync(tmp, { recursive: true, force: true });
  console.log(`done in ${((Date.now() - t0) / 1000).toFixed(1)} s -> ${media}`);
  process.exit(0);
} else if (mode === 'check') {
  args.push('--frames', String(Math.round(Number(rest[0] ?? 180) * 50)), '--check');
} else throw new Error(`unknown mode ${mode}`);

const t0 = Date.now();
let report = execFileSync(cap, args, { encoding: 'utf8' });
// on an A1200 those registers are there: not a hazard
if (machine.aga) report = report.split('\n').filter(l => !/^HAZARD .* writes an ECS or AGA register|^\d+ register hazards/.test(l)).join('\n');
process.stdout.write(report);
console.log(`done in ${((Date.now() - t0) / 1000).toFixed(1)} s -> ${outDir}`);
