// Build an Amiga intro (40k, or the size in the section's section.json): compile/assemble, pack with Shrinkler, write a bootable ADF.
// Usage: node tools/build.mjs <intro-dir> [--fast] [--release] [--raw-boot] [--flash DFF180] [--kill-os]
//   pure asm:   <intro-dir>/src/main.s, assembled straight to a hunk executable
//   C + asm:    every src/*.c (m68k-amiga-elf-gcc) and src/*.asm (vasm -Felf), linked to ELF,
//               converted with elf2hunk. The asm file holding _start must put it in .text.unlikely.
// Outputs in <intro-dir>/build/: <name>.exe (unpacked), <name>_packed.exe, <name>.adf
// --fast uses Shrinkler -1 for quick iteration; the release uses -9.
// --define K=V (repeatable) passes -DK=V to the C and assembly files, for test builds only (CREASE: START_BAR=20
// starts the show there); refused with --release.
// --release (not with --fast) also copies the packed exe and the ADF to <intro-dir>/<name>.exe and
// <intro-dir>/<name>.adf, the files that are committed (build/ is gitignored).
// If <intro-dir>/src/decrunch.txt exists, passes -T <path> to Shrinkler.
import { rawDisk } from './rawboot.mjs';
import { run, shrinkler, GCC } from './toolchain.mjs';
import { machineOf, sectionOf } from './machines.mjs';
import { writeFileSync, existsSync, mkdirSync, statSync, readdirSync, readFileSync, copyFileSync } from 'node:fs';
import { join, basename, resolve, dirname } from 'node:path';

const CHIP_WARN = 358400;
const args = process.argv.slice(2);
const rawBoot = args.includes('--raw-boot');
const fast = args.includes('--fast');
const killOs = args.includes('--kill-os');
const release = args.includes('--release');
if (release && fast) throw new Error('--release needs the full -9 pack: drop --fast');
function flagValue(flag) {
  const i = args.indexOf(flag);
  return i >= 0 && i + 1 < args.length ? args[i + 1] : null;
}
const flashReg = flagValue('--flash');
const defines = args.flatMap((a, i) => a === '--define' ? [args[i + 1]] : []);
if (defines.length && release) throw new Error('--define is for test builds, not for --release');
const skipSet = new Set([...defines, '--fast', '--release', '--kill-os', '--flash', '--stats']);
if (flashReg) skipSet.add(flashReg);
const dir = resolve(args.find(a => !a.startsWith('--') && !skipSet.has(a)) ?? '.');
const name = basename(dir).replace(/^\d+_/, '');
const machine = machineOf(dir), section = sectionOf(dir), LIMIT = section.limit;      // section.json; default: Amiga 500, 40k
const D = [...(machine.aga ? ['-DAGA=1'] : []), ...defines.map(d => `-D${d}`)];

// sources in <intro-dir>/src, or in <intro-dir>/source/src (intros that keep art, song and notes in source/)
const srcDir = existsSync(join(dir, 'source', 'src')) ? join(dir, 'source', 'src') : join(dir, 'src');
const out = join(dir, 'build');
mkdirSync(out, { recursive: true });
const exe = join(out, `${name}.exe`), packed = join(out, `${name}_packed.exe`), adf = join(out, `${name}.adf`);

const mainS = join(srcDir, 'main.s');
if (existsSync(mainS)) {
  run('vasmm68k_mot', [machine.cpu, ...D, '-Fhunkexe', ...(machine.aga ? [] : ['-kick1hunks']), '-nosym', '-quiet',
    '-I', srcDir, '-o', exe, mainS]);
} else {
  const files = readdirSync(srcDir).sort();          // the link order must not depend on the file system
  const cs = files.filter(f => f.endsWith('.c')), asms = files.filter(f => f.endsWith('.asm'));
  if (!cs.length && !asms.length) throw new Error(`no sources in ${srcDir}`);
  const obj = join(out, 'obj');
  mkdirSync(obj, { recursive: true });
  // source/build.json { "opt": "-O2" }: the compiler level this intro needs (default -Os; OPT=... goes first)
  const cfgFile = join(dirname(srcDir), 'build.json');
  const opt = process.env.OPT || (existsSync(cfgFile) ? JSON.parse(readFileSync(cfgFile, 'utf8')).opt : '') || '-Os';
  const cflags = [machine.cpu, opt, '-nostdlib', '-ffreestanding', '-fomit-frame-pointer',
    '-fno-tree-loop-distribute-patterns', '-ffunction-sections', '-fdata-sections',
    '-Wall', '-Wno-unused-function', '-Wno-misleading-indentation', '-flto', ...D];
  const objs = [];
  for (const f of asms) {
    const o = join(obj, f.replace(/\.asm$/, '.o'));
    run('vasmm68k_mot', [machine.cpu, ...D, '-Felf', '-quiet', '-I', srcDir, '-o', o, join(srcDir, f)]);
    objs.push(o);
  }
  for (const f of cs) {
    const o = join(obj, f.replace(/\.c$/, '.o'));
    const w = run(GCC, [...cflags, '-c', '-o', o, join(srcDir, f)]);
    if (w) process.stdout.write(w);
    objs.push(o);
  }
  const elf = join(out, `${name}.elf`);
  run(GCC, [...cflags, '-Wl,--emit-relocs,--gc-sections,-Ttext=0,-Map=' + join(out, `${name}.map`),
    ...objs, '-o', elf]);
  run('elf2hunk', [elf, exe, '-s']);
}
if (rawBoot && (killOs || flashReg)) throw new Error('--raw-boot uses a fixed loader and decrunch stub');
const shrArgs = ['-p', ...(rawBoot ? ['-h'] : []), ...section.pack, fast ? '-1' : '-9'];
const decrunchTxt = join(srcDir, 'decrunch.txt');
if (!rawBoot && existsSync(decrunchTxt)) shrArgs.push('-T', decrunchTxt);
if (flashReg) shrArgs.push('-f', flashReg);
shrinkler(out, shrArgs, exe, packed);
if (rawBoot) {
  const boot = join(out, 'boot.bin');
  run('vasmm68k_mot', ['-quiet', '-m68000', '-Fbin', '-I', srcDir, '-o', boot, join(srcDir, 'boot.s')]);
  writeFileSync(adf, rawDisk(readFileSync(boot), readFileSync(packed)));
} else {
  const adfArgs = ['-i', packed, '-a', adf, '-l', name];
  if (killOs) adfArgs.push('-k');
  run('exe2adf', adfArgs);
  // exe2adf stamps the current time into the disk; a fixed date (1 January 2026) makes the same program
  // give the same disk, so that a rebuild can be compared with a release
  const disk = readFileSync(adf), DAY = 17532;
  for (let b = 0; b < disk.length; b += 512) {
    const kind = disk.readInt32BE(b + 508);
    if (disk.readUInt32BE(b) !== 2 || ![1, 2, -3].includes(kind)) continue;      // root, directory, file header
    for (const at of kind === 1 ? [420, 472, 484] : [420]) { disk.writeUInt32BE(DAY, b + at); disk.writeUInt32BE(0, b + at + 4); disk.writeUInt32BE(0, b + at + 8); }
    disk.writeUInt32BE(0, b + 20);
    let sum = 0;
    for (let i = 0; i < 512; i += 4) sum = (sum + disk.readUInt32BE(b + i)) >>> 0;
    disk.writeUInt32BE((-sum) >>> 0, b + 20);
  }
  disk.fill(0, disk.length - 512);      // unused, but exe2adf leaves some of its own memory in it
  writeFileSync(adf, disk);
}

const raw = statSync(exe).size, size = statSync(packed).size;
console.log(`${name}: ${raw} bytes unpacked, ${size} bytes packed${fast ? ' (fast pack)' : ''}, ` +
  `${LIMIT - size} of ${LIMIT} free`);
if (size > LIMIT) { console.error(`OVER THE LIMIT OF ${LIMIT} BYTES`); process.exitCode = 1; }

// Hunk & chip-RAM budget report from Shrinkler stats
const statsPath = `${packed}.shrinklerstats`;
if (existsSync(statsPath)) {
  try {
    const stats = JSON.parse(readFileSync(statsPath, 'utf8'));
    let chipTotal = 0;
    let totalRam = 0;
    console.log('Hunk breakdown:');
    for (const h of stats.hunks ?? []) {
      const hname = (h.name ?? '').trim();
      const orig = h.origSize ?? 0;
      totalRam += orig;
      if (hname.includes('CHIP')) chipTotal += orig;
      console.log(`  [${h.index}] ${hname.padEnd(10)} raw ${String(orig).padStart(7)} B -> packed ${String(h.compressedSize).padStart(6)} B`);
    }
    if (!machine.aga) {
    const arosLeft = Math.max(0, 178000 - totalRam);
    console.log(`AROS 512k+512k static load: ${totalRam} B of ~178 KB free Chip (~${arosLeft} B left for runtime Chip)`);
    if (chipTotal > CHIP_WARN) {
      console.warn(`WARNING: static CHIP hunks = ${chipTotal} B (> ${CHIP_WARN} B); risk of KS 1.3 error 103 on 512k chip!`);
    }
    if (totalRam > 115000) {
      console.warn(`WARNING: AROS static load ${totalRam} B (> 115000 B) leaves < ~63 KB for runtime Chip allocs!`);
    }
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
    // Budget by part: group code and data by the name's prefix up to the first '_'
    // (.text.land_frame -> land). Name each part's functions and tables <part>_... to use it.
    const groups = new Map();
    for (const e of entries) {
      if (/^\.bss/.test(e.name)) continue;                       // not stored in the file
      const sym = e.name.replace(/^\.(text|rodata|data)(\.unlikely|\.startup)?\.?/, '');
      const key = (sym.split('_')[0] || '(other)').replace(/^\./, '') || '(other)';
      groups.set(key, (groups.get(key) ?? 0) + e.size);
    }
    const parts = [...groups].sort((a, b) => b[1] - a[1]);
    if (parts.length) {
      console.log('Unpacked bytes by name prefix (part budget):');
      console.log('  ' + parts.slice(0, 16).map(([k, v]) => `${k} ${v}`).join(' | '));
    }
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
