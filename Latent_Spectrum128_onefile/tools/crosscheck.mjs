// Compare LatentCapZX with a second emulator, the core of JSSpeccy 3 by Matt Westcott: both compute the same frames from the same state.
// Usage: node tools/crosscheck.mjs <demo-dir> f1,f2,... [frames=4] [--release] [--edges]
//   --edges   also prints where the colours change in each line that differs
// Needs: tools/setup.sh check. The state comes from LatentCapZX one frame before; JSSpeccy never sees the tape.
// Compared are 320 x 240 dots: the picture and 32 dots (24 lines) of border around it. FLASH cells count as equal in either phase.
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync } from 'node:fs';
import { join, basename, resolve } from 'node:path';
const here = import.meta.dirname, raw = process.argv.slice(2), [dirArg, list, count = '4'] = raw.filter(a => !a.startsWith('--'));
if (!dirArg || !/^\d+(,\d+)*$/.test(list ?? '')) { console.error('usage: node tools/crosscheck.mjs <demo-dir> f1,f2,... [frames] [--release] [--edges]'); process.exit(2); }
const dir = resolve(dirArg), name = basename(dir).replace(/^\d+_/, ''), tools = resolve(here, '../../spectrum_work/tools'), js = join(tools, 'jsspeccy3');
const wasm = join(js, 'dist/jsspeccy/jsspeccy-core.wasm'); if (!existsSync(wasm)) throw new Error('JSSpeccy is missing: run tools/setup.sh check');
const cap = process.env.LATENTCAPZX ?? ['LatentCapZX.exe', 'LatentCapZX'].map(f => join(tools, 'capbuild', f)).find(existsSync);
const starts = list.split(',').map(Number), n = Number(count), out = join(dir, 'check', 'cross'); mkdirSync(out, { recursive: true });
const shots = [...new Set(starts.flatMap(f => Array.from({ length: n }, (_, i) => f + i)))], pad = f => String(f).padStart(5, '0'), W = 352;
const extra = process.env.CAP_KEYS ? ['--keys', process.env.CAP_KEYS] : [];
execFileSync(cap, ['--tap', join(dir, raw.includes('--release') ? '.' : 'build', `${name}.tap`), '--out', join(out, 'x'), '--frames', String(Math.max(...shots) + 1), '--shots', shots.join(','), '--state', starts.map(f => f - 1).join(','), ...extra], { stdio: ['ignore', 'ignore', 'inherit'] });

// our PNGs are stored without compression: 64 KB pieces behind a zlib header
const picture = f => {
  const b = readFileSync(join(out, `x_f${pad(f)}.png`)); let p = 8; while (b.toString('latin1', p + 4, p + 8) !== 'IDAT') p += b.readUInt32BE(p) + 12;
  p += 10; const parts = []; for (let last = 0; !last;) { last = b[p]; const l = b.readUInt16LE(p + 1); parts.push(b.subarray(p + 5, p + 5 + l)); p += 5 + l; }
  const d = Buffer.concat(parts); return (x, y) => d[(y + 24) * (W + 1) + 1 + x + 16];
};
let differ = 0;
for (const f of starts) {
  const { instance } = await WebAssembly.instantiate(readFileSync(wasm), { env: { abort() { throw new Error('JSSpeccy stopped'); }, seed: () => 1 } });
  const c = instance.exports, M = new Uint8Array(c.memory.buffer), s = readFileSync(join(out, `x_s${pad(f - 1)}.state`)), r = i => s.readUInt16LE(i * 2);
  [[8, '128-0.rom'], [9, '128-1.rom'], [10, '48.rom']].forEach(([p, file]) => M.set(readFileSync(join(js, 'static/roms', file)), c.MACHINE_MEMORY + p * 0x4000));
  c.setMachineType(128); M.set(s.subarray(40, 40 + 0x20000), c.MACHINE_MEMORY);
  const reg = new Uint16Array(c.memory.buffer, c.REGISTERS, 12); for (let i = 0; i < 12; i++) reg[i] = r(i);
  c.setPC(r(12)); c.setIFF1(r(13)); c.setIFF2(r(14)); c.setIM(r(15)); c.setHalted(!!r(16)); c.writePort(0xfe, r(17)); c.writePort(0x7ffd, r(18)); c.setTStates(r(19)); c.setAudioSamplesPerFrame(0); c.setTapeTraps(false);
  const result = [];
  for (let q = -1; q < n; q++) {
    if (c.runFrame()) throw new Error('JSSpeccy did not finish the frame');
    if (q < 0) continue;                                     // the interrupt that ends a HALT comes a few cycles apart in the first frame after the change
    const ours = picture(f + q), bad = []; let p = c.FRAME_BUFFER, picBad = 0, borderBad = 0;
    for (let y = 0; y < 240; y++) {
      const mine = [], theirs = []; let line = 0;
      for (let x = 0; x < 320;) if (y >= 24 && y < 216 && x >= 32 && x < 288) {
        const px = M[p++], at = M[p++], pal = k => k ? k | at >> 3 & 8 : 0;
        for (let i = 7; i >= 0; i--, x++) {
          const on = px >> i & 1, a = pal(on ? at & 7 : at >> 3 & 7), b = pal(on ? at >> 3 & 7 : at & 7), v = ours(x, y) === 8 ? 0 : ours(x, y);
          mine.push(v); theirs.push(a); if (v !== a && !(at & 128 && v === b)) line++;
        }
      } else { const v = M[p++] & 7; for (let i = 0; i < 2; i++, x++) { mine.push(ours(x, y) & 7); theirs.push(v); if (v !== (ours(x, y) & 7)) borderBad++; } }
      picBad += line; if (line && raw.includes('--edges')) { const e = a => a.map((v, i) => i && v !== a[i - 1] && i > 32 && i < 288 ? i - 32 : -1).filter(i => i >= 0).join(' '); bad.push(`   frame ${f + q}, line ${y - 24}: ours at ${e(mine)}, JSSpeccy at ${e(theirs)}`); }
    }
    result.push(`${picBad}+${borderBad}`); if (picBad + borderBad) differ++; bad.forEach(l => console.log(l));
  }
  console.log(`frame ${f}: dots that differ, picture + border: ${result.join('  ')}`);
}
console.log(differ ? `${differ} frames differ` : 'all frames are the same'); process.exitCode = differ ? 1 : 0;
