// Build an Amiga 40k intro: compile/assemble, pack with Shrinkler, write a bootable ADF.
// Usage: node tools/build.mjs <intro-dir> [--fast] [--release] [--flash DFF180] [--kill-os]
//   pure asm:   <intro-dir>/src/main.s, assembled straight to a hunk executable
//   C + asm:    every src/*.c (m68k-amiga-elf-gcc) and src/*.asm (vasm -Felf), linked to ELF,
//               converted with elf2hunk. The asm file holding _start must put it in .text.unlikely.
// Outputs in <intro-dir>/build/: <name>.exe (unpacked), <name>_packed.exe, <name>.adf
// --fast uses Shrinkler -1 for quick iteration; the release uses -9.
// --release (not with --fast) also copies the packed exe and the ADF to <intro-dir>/<name>.exe and
// <intro-dir>/<name>.adf, the files that are committed (build/ is gitignored).
// If <intro-dir>/src/decrunch.txt exists, passes -T <path> to Shrinkler.
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, statSync, readdirSync, readFileSync, copyFileSync } from 'node:fs';
import { join, basename, resolve } from 'node:path';
import os from 'node:os';

const LIMIT = 40960;
const CHIP_WARN = 358400;
const args = process.argv.slice(2);
const fast = args.includes('--fast');
const killOs = args.includes('--kill-os');
const release = args.includes('--release');
if (release && fast) throw new Error('--release needs the full -9 pack: drop --fast');
function flagValue(flag) {
  const i = args.indexOf(flag);
  return i >= 0 && i + 1 < args.length ? args[i + 1] : null;
}
const flashReg = flagValue('--flash');
const skipSet = new Set(['--fast', '--release', '--kill-os', '--flash', '--stats']);
if (flashReg) skipSet.add(flashReg);
const dir = resolve(args.find(a => !a.startsWith('--') && !skipSet.has(a)) ?? '.');
const name = basename(dir).replace(/^\d+_/, '');

function amigaDebugBin() {
  const ext = join(os.homedir(), '.vscode', 'extensions');
  const found = readdirSync(ext).filter(d => d.startsWith('bartmanabyss.amiga-debug-')).sort().pop();
  if (!found) throw new Error('VS Code extension bartmanabyss.amiga-debug is not installed');
  return join(ext, found, 'bin', 'win32');
}
const BIN = process.env.AMIGA_BIN ?? amigaDebugBin();
const run = (exe, a) => {
  const r = spawnSync(join(BIN, exe), a, { encoding: 'utf8' });
  if (r.stderr) process.stderr.write(r.stderr);          // compiler warnings
  if (r.status !== 0) { process.stdout.write(r.stdout ?? ''); throw new Error(`${exe} failed`); }
  return r.stdout;
};

const srcDir = join(dir, 'src');
const out = join(dir, 'build');
mkdirSync(out, { recursive: true });
const exe = join(out, `${name}.exe`), packed = join(out, `${name}_packed.exe`), adf = join(out, `${name}.adf`);

const mainS = join(srcDir, 'main.s');
if (existsSync(mainS)) {
  run('vasmm68k_mot.exe', ['-m68000', '-Fhunkexe', '-kick1hunks', '-nosym', '-quiet',
    '-I', srcDir, '-o', exe, mainS]);
} else {
  const files = readdirSync(srcDir);
  const cs = files.filter(f => f.endsWith('.c')), asms = files.filter(f => f.endsWith('.asm'));
  if (!cs.length && !asms.length) throw new Error(`no sources in ${srcDir}`);
  const obj = join(out, 'obj');
  mkdirSync(obj, { recursive: true });
  const gcc = join('opt', 'bin', 'm68k-amiga-elf-gcc.exe');
  const cflags = ['-m68000', '-Os', '-nostdlib', '-ffreestanding', '-fomit-frame-pointer',
    '-fno-tree-loop-distribute-patterns', '-ffunction-sections', '-fdata-sections',
    '-Wall', '-Wno-unused-function', '-Wno-misleading-indentation', '-flto'];
  const objs = [];
  for (const f of asms) {
    const o = join(obj, f.replace(/\.asm$/, '.o'));
    run('vasmm68k_mot.exe', ['-m68000', '-Felf', '-quiet', '-I', srcDir, '-o', o, join(srcDir, f)]);
    objs.push(o);
  }
  for (const f of cs) {
    const o = join(obj, f.replace(/\.c$/, '.o'));
    const w = run(gcc, [...cflags, '-c', '-o', o, join(srcDir, f)]);
    if (w) process.stdout.write(w);
    objs.push(o);
  }
  const elf = join(out, `${name}.elf`);
  run(gcc, [...cflags, '-Wl,--emit-relocs,--gc-sections,-Ttext=0,-Map=' + join(out, `${name}.map`),
    ...objs, '-o', elf]);
  run('elf2hunk.exe', [elf, exe, '-s']);
}
const shrArgs = ['-p', fast ? '-1' : '-9'];
const decrunchTxt = join(srcDir, 'decrunch.txt');
if (existsSync(decrunchTxt)) shrArgs.push('-T', decrunchTxt);
if (flashReg) shrArgs.push('-f', flashReg);
run('Shrinkler.exe', [...shrArgs, exe, packed]);
const adfArgs = ['-i', packed, '-a', adf, '-l', name];
if (killOs) adfArgs.push('-k');
run('exe2adf.exe', adfArgs);

const raw = statSync(exe).size, size = statSync(packed).size;
console.log(`${name}: ${raw} bytes unpacked, ${size} bytes packed${fast ? ' (fast pack)' : ''}, ` +
  `${LIMIT - size} of ${LIMIT} free`);
if (size > LIMIT) { console.error('OVER THE 40k LIMIT'); process.exitCode = 1; }

// Hunk & chip-RAM budget report from Shrinkler stats
const statsPath = `${packed}.shrinklerstats`;
if (existsSync(statsPath)) {
  try {
    const stats = JSON.parse(readFileSync(statsPath, 'utf8'));
    let chipTotal = 0;
    console.log('Hunk breakdown:');
    for (const h of stats.hunks ?? []) {
      const hname = (h.name ?? '').trim();
      if (hname.includes('CHIP')) chipTotal += h.origSize ?? 0;
      console.log(`  [${h.index}] ${hname.padEnd(10)} raw ${String(h.origSize).padStart(7)} B -> packed ${String(h.compressedSize).padStart(6)} B`);
    }
    if (chipTotal > CHIP_WARN) {
      console.warn(`WARNING: static CHIP hunks = ${chipTotal} B (> ${CHIP_WARN} B); risk of KS 1.3 error 103 on 512k chip!`);
    }
  } catch {}
}

// Top-10 largest unpacked sections from ELF link map
const mapPath = join(out, `${name}.map`);
if (existsSync(mapPath)) {
  try {
    const txt = readFileSync(mapPath, 'utf8').split(/\r?\n/);
    const entries = [];
    for (let i = 0; i < txt.length; i++) {
      const line = txt[i];
      let m = line.match(/^\s(\.[A-Za-z0-9_.$-]+)\s+0x[0-9a-f]+\s+0x([0-9a-f]+)\s+/i);
      if (m) {
        const sz = parseInt(m[2], 16);
        if (sz > 0) entries.push({ name: m[1], size: sz });
      } else {
        m = line.match(/^\s(\.[A-Za-z0-9_.$-]+)\s*$/);
        if (m && i + 1 < txt.length) {
          const m2 = txt[i + 1].match(/^\s+0x[0-9a-f]+\s+0x([0-9a-f]+)\s+\S/i);
          if (m2) {
            const sz = parseInt(m2[1], 16);
            if (sz > 0) entries.push({ name: m[1], size: sz });
          }
        }
      }
    }
    entries.sort((a, b) => b.size - a.size);
    if (entries.length) {
      console.log('Top unpacked sections:');
      for (const e of entries.slice(0, 10)) {
        console.log(`  ${String(e.size).padStart(7)} B  ${e.name}`);
      }
    }
  } catch {}
}
console.log(`adf: ${adf}`);
if (release && size <= LIMIT) {
  copyFileSync(packed, join(dir, `${name}.exe`));
  copyFileSync(adf, join(dir, `${name}.adf`));
  console.log(`release: ${join(dir, name)}.exe and .adf`);
}
