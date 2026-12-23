// Finds and runs the Amiga toolchain on Windows, Linux and macOS. Used by both build.mjs scripts.
// Search order: AMIGA_BIN, amiga_work/tools/amiga-debug/bin/<system> (setup.sh puts it there),
// then the VS Code extension bartmanabyss.amiga-debug (newest version).
import { spawnSync } from 'node:child_process';
import { existsSync, readdirSync, mkdirSync, readFileSync, writeFileSync, copyFileSync, renameSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join, resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import os from 'node:os';

const here = dirname(fileURLToPath(import.meta.url));
export const WORK = resolve(here, '../../amiga_work/tools');
const system = process.platform === 'win32' ? 'win32' : process.platform === 'darwin' ? 'darwin' : 'linux';

function findBin() {
  if (process.env.AMIGA_BIN) return process.env.AMIGA_BIN;
  const local = join(WORK, 'amiga-debug', 'bin', system);
  if (existsSync(local)) return local;
  const ext = join(os.homedir(), '.vscode', 'extensions');
  const version = d => d.match(/(\d+)\.(\d+)\.(\d+)/)?.slice(1).map(Number) ?? [0, 0, 0];
  const found = (existsSync(ext) ? readdirSync(ext) : []).filter(d => d.startsWith('bartmanabyss.amiga-debug-'))
    .sort((a, b) => { const x = version(a), y = version(b); return x[0] - y[0] || x[1] - y[1] || x[2] - y[2]; }).pop();
  if (!found) throw new Error('amiga-debug not found: run tools/setup.sh, install the VS Code extension bartmanabyss.amiga-debug, or set AMIGA_BIN');
  return join(ext, found, 'bin', system);
}
let bin;
// a tool by its plain name; with or without .exe, whichever is there
export function tool(name) {
  bin ??= findBin();
  const p = [join(bin, name), join(bin, `${name}.exe`)].find(existsSync);
  if (!p) throw new Error(`${name} not found in ${bin}`);
  return p;
}
export const GCC = join('opt', 'bin', 'm68k-amiga-elf-gcc');

export function run(name, args) {
  const r = spawnSync(tool(name), args, { encoding: 'utf8', maxBuffer: 1 << 26 });
  if (r.stderr) process.stderr.write(r.stderr);          // compiler warnings
  if (r.status !== 0) { process.stdout.write(r.stdout ?? ''); throw new Error(`${name} failed${r.error ? `: ${r.error.message}` : ''}`); }
  return r.stdout;
}

// PYTHON, else python3, else python: whichever starts (Windows has python, Debian only python3)
let py;
export function python() {
  py ??= [process.env.PYTHON, 'python3', 'python'].filter(Boolean)
    .find(p => { const r = spawnSync(p, ['-c', 'print(1)'], { encoding: 'utf8' }); return r.status === 0 && r.stdout.trim() === '1'; });
  if (!py) throw new Error('Python 3 not found (set PYTHON)');
  return py;
}

// Shrinkler with a cache: the same input, options and text give the same pack, so a rebuild that
// changed nothing takes no time. Entries are in <out>/packed/.
export function shrinkler(out, options, input, output) {
  const h = createHash('sha1').update(options.join(' ')).update(readFileSync(input));
  const text = options.indexOf('-T');
  if (text >= 0) h.update(readFileSync(options[text + 1]));
  const base = join(out, 'packed', h.digest('hex').slice(0, 16));
  if (!existsSync(base)) {
    mkdirSync(join(out, 'packed'), { recursive: true });
    run('Shrinkler', [...options, input, `${base}.tmp`]);
    if (existsSync(`${base}.tmp.shrinklerstats`)) renameSync(`${base}.tmp.shrinklerstats`, `${base}.shrinklerstats`);
    renameSync(`${base}.tmp`, base);
  }
  copyFileSync(base, output);
  if (existsSync(`${base}.shrinklerstats`)) copyFileSync(`${base}.shrinklerstats`, `${output}.shrinklerstats`);
}

// the emulator, its ROMs and the Kickstart
export const vamiga = join(WORK, 'vAmiga');
export function latentcap() {
  const p = [process.env.LATENTCAP, join(vamiga, 'build', 'LatentCap'), join(vamiga, 'build', 'LatentCap.exe')].find(f => f && existsSync(f));
  if (!p) throw new Error('LatentCap not found: run tools/latentcap/setup.sh');
  return p;
}
export function bundledRom(dataset) {
  const dir = join(vamiga, 'Resources', 'Assets.xcassets', 'Binary', dataset);
  const f = existsSync(dir) && readdirSync(dir).find(x => /\.(bin|rom)$/i.test(x));
  if (!f) throw new Error(`ROM not found: ${dir}`);
  return join(dir, f);
}
