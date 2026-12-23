// Release & QA preflight check for a Latent Amiga intro (size limit and machine from section.json; default: 40k, Amiga 500).
// Usage: node tools/preflight.mjs <intro-dir> [--aros] [--raw-boot]
import { verifyRawDisk } from './rawboot.mjs';
import { python } from './toolchain.mjs';
import { machineOf, sectionOf } from './machines.mjs';
import { spawnSync } from 'node:child_process';
import { existsSync, statSync, readFileSync, readdirSync } from 'node:fs';
import { join, basename, resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ADF_SIZE = 901120;
const CHIP_WARN = 358400;
const AROS_STATIC_WARN = 115000;

const here = dirname(fileURLToPath(import.meta.url));
const rawArgs = process.argv.slice(2);
const rawBoot = rawArgs.includes('--raw-boot');
const requireAros = rawArgs.includes('--aros');
const dirArg = rawArgs.find(a => !a.startsWith('--'));
if (!dirArg) {
  console.error('Usage: node tools/preflight.mjs <intro-dir> [--aros] [--raw-boot]');
  process.exit(2);
}

const dir = resolve(dirArg);
const name = basename(dir).replace(/^\d+_/, '');
const LIMIT = sectionOf(dir).limit, aga = machineOf(dir).aga;
let passes = 0, warns = 0, fails = 0;
const pass = m => { passes++; console.log(`[PASS] ${m}`); };
const warn = m => { warns++;  console.warn(`[WARN] ${m}`); };
const fail = m => { fails++;  console.error(`[FAIL] ${m}`); };

console.log(`Preflight check: ${basename(dir)} (${name})`);

// 1. Release executable & ADF
const relExe = join(dir, `${name}.exe`);
const relAdf = join(dir, `${name}.adf`);
const bldExe = join(dir, 'build', `${name}_packed.exe`);

if (!existsSync(relExe)) {
  fail(`missing release executable ${name}.exe (run build.mjs ${rawBoot ? "--raw-boot " : ""}--release)`);
} else {
  const sz = statSync(relExe).size;
  if (!sz) fail(name + ".exe is empty");
  else if (sz > LIMIT) fail(`${name}.exe is ${sz} B > ${LIMIT} B limit`);
  else pass(`${name}.exe is ${sz} / ${LIMIT} B (${LIMIT - sz} B free)`);
  if (existsSync(bldExe) && !readFileSync(bldExe).equals(readFileSync(relExe))) {
    warn(`build/${name}_packed.exe (${statSync(bldExe).size} B) differs from ${name}.exe (${sz} B); check which build you captured`);
  }
}

if (!existsSync(relAdf)) {
  fail(`missing release floppy ${name}.adf (run build.mjs ${rawBoot ? "--raw-boot " : ""}--release)`);
} else {
  const asz = statSync(relAdf).size;
  if (asz !== ADF_SIZE) fail(`${name}.adf is ${asz} B (expected ${ADF_SIZE} B)`);
  else pass(`${name}.adf present (${asz} B)`);
}

if (rawBoot && existsSync(relAdf) && existsSync(relExe)) {
  try {
    verifyRawDisk(readFileSync(relAdf), readFileSync(relExe));
    pass('Raw boot checksum, two-hunk stub, exact executable and zero padding');
  } catch (e) {
    fail(e.message);
  }
}
const bldAdf = join(dir, 'build', name + '.adf');
if (existsSync(bldAdf) && existsSync(relAdf) && !readFileSync(bldAdf).equals(readFileSync(relAdf)))
  warn('Build disk differs from release. Use capture.mjs --release for release QA.');

// 2. Hunk & AROS 512K+512K memory budget
const statsPath = `${bldExe}.shrinklerstats`;
if (aga) {
  // the memory limits below are those of an Amiga 500
} else if (existsSync(statsPath)) {
  try {
    const stats = JSON.parse(readFileSync(statsPath, 'utf8'));
    let chipTotal = 0, totalRam = 0;
    for (const h of stats.hunks ?? []) {
      const orig = h.origSize ?? 0;
      totalRam += orig;
      if ((h.name ?? '').includes('CHIP')) chipTotal += orig;
    }
    if (chipTotal > CHIP_WARN) fail(`static CHIP hunks = ${chipTotal} B (> ${CHIP_WARN} B)`);
    else if (chipTotal > 0) warn(`static CHIP hunks = ${chipTotal} B (prefer 0 B for AROS compatibility)`);
    else pass('0 B static CHIP hunks');

    if (totalRam > AROS_STATIC_WARN) warn(`AROS 512K+512K static load = ${totalRam} B (> ${AROS_STATIC_WARN} B); verify runtime Chip fits`);
    else pass(`AROS 512K+512K static load = ${totalRam} B (~${Math.max(0, 178000 - totalRam)} B left for runtime Chip)`);
  } catch (e) {
    warn(`could not parse shrinklerstats: ${e.message}`);
  }
} else {
  warn(`no ${name}_packed.exe.shrinklerstats found in build/`);
}

// 3. Release docs & media
const readmePath = join(dir, 'readme.md');
if (existsSync(readmePath)) pass('readme.md present');
else fail('missing readme.md');

const nfoPath = join(dir, `${name}.nfo`);
if (!existsSync(nfoPath)) {
  fail(`missing ${name}.nfo`);
} else {
  const nfoTxt = readFileSync(nfoPath, 'utf8');
  if (!/harness/i.test(nfoTxt)) fail(`${name}.nfo missing 'harness' credit line`);
  else pass(`${name}.nfo present with harness credit`);
}

const mediaDir = join(dir, 'media');
const sheetJpg = join(mediaDir, 'contact_sheet.jpg');
const pouetJpg = join(mediaDir, 'pouet_400x300.jpg');
const heroes = existsSync(mediaDir) ? readdirSync(mediaDir).filter(f => /^hero_.*\.png$/i.test(f)) : [];
if (existsSync(sheetJpg)) pass('media/contact_sheet.jpg present');
else fail('missing media/contact_sheet.jpg');
if (existsSync(pouetJpg)) pass('media/pouet_400x300.jpg present');
else fail('missing media/pouet_400x300.jpg');
if (heroes.length) pass(`media heroes: ${heroes.join(', ')}`);
else fail('missing media/hero_*.png');

// 4. Audio QA gate (tuning, balance, clipping, DC offset)
const wavPath = join(dir, 'check', `${name}.wav`);
if (existsSync(wavPath)) {
  const r = spawnSync(python(), [join(here, 'audio_analyze.py'), wavPath, '--check'], { encoding: 'utf8' });
  const lines = (r.stdout ?? '').split(/\r?\n/).filter(Boolean);
  const summary = lines.filter(l => /^(Active audio|Peak:|Tuning:|\[PASS\]|\[FAIL\])/.test(l));
  for (const l of summary) console.log('  ' + l);
  if (r.status === 0) pass('audio QA checks passed');
  else fail('audio QA checks failed');
} else {
  warn(`no check/${name}.wav found; run capture.mjs sheet first`);
}

// 5. AROS verification capture
const arosSheet = join(dir, 'check', `${name}_aros_sheet.png`);
if (existsSync(arosSheet)) {
  pass(`check/${name}_aros_sheet.png present`);
} else if (requireAros) {
  fail(`missing check/${name}_aros_sheet.png (run capture.mjs ... --aros)`);
} else if (!aga) {
  warn(`no check/${name}_aros_sheet.png found (pass --aros to require AROS capture)`);
}

console.log(`\npreflight: ${passes} passed, ${warns} warnings, ${fails} failed`);
if (fails > 0) process.exitCode = 1;
