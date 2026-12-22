// OFFSET: converts the song (out/song.json, out/bank.json) to the Amiga's compact format.
//   node pack.mjs   writes ../data/song.bin  (the blob main embeds: tables and event lists)
//                          ../src/song_layout.h (offsets, counts, the file plan; generated)
//                          ../data/song_info.json (for the check scripts)
// All numbers big-endian. The blob, in order (each part word-aligned):
//   smp    NSMP x 12 bytes   u32 offset in its file, u16 length, u16 loopStart, u16 loopLen, u8 file, u8 flags
//                            (flags: kind in bits 0-2, bit 3 = resampled source: bass, or a lead tone for the echo)
//   sv     ROWS bytes        stream volume of each row
//   section BARS bytes       section index of each bar (cue table)
//   kick, snare, aux         4 bytes: u16 row, u8 sample, u8 0                        (end: row 0xffff)
//   pad                      4 bytes: u16 row, u8 sample (0xff = silence), u8 0
//   keys                     4 bytes: u16 row, u8 sample, u8 side (0 L, 1 R, 2 both)
//   lead, top, bass          10 bytes: u16 row, u8 note, u8 sample, u16 period, u8 volume, u8 fx, u8 par, u8 0
//   bassstep 128 x u32       16.16 step of one output pair for each MIDI note (bass only)
//   bprog  FRAMES bytes      the mixer's bass control per frame (runVoice of the bass track, done offline): level 0-15 in bits 0-3, bit 7 = a key
//   eprog  FRAMES bytes      the echo (the lead three rows later): level in bits 0-3, bit 4 = volume and period nonzero, bit 7 = a key
//   eper   FRAMES x u16      the echo voice's period of the frame
//   bkeys  u8 sample, u8 note per bass key, in order;  ekeys  u8 sample per echo key, in order
// A voice event follows render.mjs's runVoice: note 0 = effect only, 0xff = cut.
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import * as S from './synth.mjs';
import { ROWS, BARS, FRAMES, SECTIONS, rowStartFrame } from './song.mjs';
import { bassFor, O, GROUPS, GROUP_ORDER } from './bank.mjs';
import { runVoice } from './render.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const out = join(here, 'out'), dataDir = join(here, '../data'), srcDir = join(here, '../src');
const song = JSON.parse(readFileSync(join(out, 'song.json'), 'utf8'));
const bank = JSON.parse(readFileSync(join(out, 'bank.json'), 'utf8'));
const KIND = { slot: 0, pad: 1, keys: 2, bass: 3, paula: 4 };

// ---- file ids: 0 = embedded in main, then the disk files in load order
const LOAD_ORDER = GROUP_ORDER;
const fileId = n => (n === 'main_embedded' ? 0 : LOAD_ORDER.indexOf(n) + 1);
for (const f of Object.keys(bank.files)) if (fileId(f) < 0 || (f !== 'main_embedded' && !LOAD_ORDER.includes(f))) throw new Error('file ' + f);

const SIL = 240;
const S_ = bank.samples, idx = new Map(S_.map((s, i) => [s.name, i]));
if (S_.length > 255) throw new Error('too many samples');
{ const last = {}; S_.forEach((x, i) => { if (last[x.file] !== undefined && x.offset < last[x.file]) throw new Error('bank order ' + x.name); last[x.file] = x.offset; }); }
const leadIns = new Set(song.tracks.lead.filter(e => e.ins).map(e => 'paula:' + e.ins));

const u8 = v => { if (v < 0 || v > 255 || !Number.isInteger(v)) throw new Error('u8 ' + v); return v; };
const u16 = v => { if (v < 0 || v > 65535 || !Number.isInteger(v)) throw new Error('u16 ' + v); return v; };
const bytes = [];
const b8 = v => bytes.push(u8(v)), b16 = v => { u16(v); bytes.push(v >> 8, v & 255); };
const b32 = v => bytes.push((v >>> 24) & 255, (v >>> 16) & 255, (v >>> 8) & 255, v & 255);
const align = () => { while (bytes.length & 1) bytes.push(0); };
const off = {};
const sampleOf = n => { const i = idx.get(n); if (i === undefined) throw new Error('sample ' + n); return i; };

// smp
off.smp = bytes.length;
for (const s of S_) {
  const kind = KIND[s.kind], resamp = s.kind === 'bass' || leadIns.has(s.name) ? 8 : 0;
  if (s.kind === 'pad' && s.length !== 6134) throw new Error('pad length');
  const fill = s.kind === 'slot' || s.kind === 'keys';          // these get SIL bytes of their layer offset behind them at load
  if (fill && (s.length & 1)) throw new Error('odd slot ' + s.name);
  b32(s.offset); b16(s.length); b16(fill ? s.off : (s.loopStart ?? 0)); b16(s.loopLen ?? 0); b8(fileId(s.file)); b8(kind | resamp);
  if ((s.kind === 'bass' || leadIns.has(s.name)) && !(s.loopLen > 4)) throw new Error('resampled source without a loop: ' + s.name);
  if (s.offset & 1 || (s.kind === 'paula' && s.length & 1)) throw new Error('odd sample ' + s.name);
}
off.sv = bytes.length;
for (let r = 0; r < ROWS; r++) b8(song.streamVolume[r]);
align();
off.section = bytes.length;
const secIdx = bar => SECTIONS.findIndex(s => bar >= s[1] && bar < s[2]);
for (let b = 0; b < BARS; b++) b8(secIdx(b));
align();

const slotTrack = (name, key) => {
  off[name] = bytes.length;
  for (const e of song.tracks[name]) { b16(e.row); b8(sampleOf(`${name}:${e.slot}`)); b8(0); }
  b16(0xffff); b8(0); b8(0);
};
slotTrack('kick'); slotTrack('snare'); slotTrack('aux');
off.pad = bytes.length;
for (const e of song.tracks.pad) { b16(e.row); b8(e.pad ? sampleOf('pad:' + e.pad) : 0xff); b8(0); }
b16(0xffff); b8(0); b8(0);
off.keys = bytes.length;
for (const e of song.tracks.keys) { b16(e.row); b8(sampleOf('keys:' + e.chord)); b8(e.side === 'L' ? 0 : e.side === 'R' ? 1 : 2); }
b16(0xffff); b8(0); b8(0);

const evTrack = (name, prefix) => {
  off[name] = bytes.length;
  for (const e of song.tracks[name]) {
    const note = e.note ?? 0;
    let ins = 0;
    if (note > 0 && note < 0xfe) ins = name === 'bass' ? sampleOf('bass:' + bassFor(note)) : sampleOf('paula:' + e.ins);
    if (note > 0 && note < 0xfe && name !== 'bass' && !(e.per >= 124)) throw new Error('period ' + JSON.stringify(e));
    b16(e.row); b8(note); b8(ins); b16(name === 'bass' ? 0 : (e.per ?? 0)); b8(e.vol ?? 0); b8(e.fx ?? 0); b8(e.par ?? 0); b8(0);
  }
  b16(0xffff); for (let i = 0; i < 8; i++) b8(0);
};
evTrack('lead'); evTrack('top'); evTrack('bass');
off.bassstep = bytes.length;
const by = new Map(S_.map(s => [s.name, s]));
const bstep = [];
for (let n = 0; n < 128; n++) {
  const bs = by.get('bass:' + bassFor(n));
  const st = bs ? Math.round(65536 * S.hz(n) / bs.rootHz) : 0;
  bstep.push(st); b32(st);
}
const maxBass = Math.max(...song.tracks.bass.filter(e => e.note > 0 && e.note < 0xfe).map(e => bstep[e.note]));
align();
{
  const sparse = name => { const a = []; for (const e of song.tracks[name]) a[e.row] = e; return a; };
  const bass = runVoice(sparse('bass')), echo = runVoice(sparse('lead'), 3);
  off.bprog = bytes.length;
  const bk = [], ek = [];
  for (let f = 0; f < FRAMES; f++) {
    const lvl = bass.vol[f] ? Math.min(15, bass.vol[f] >> 2) : 0;
    b8(lvl | (bass.key[f] ? 0x80 : 0));
    if (bass.key[f]) bk.push([sampleOf('bass:' + bassFor(bass.note[f])), bass.note[f]]);
  }
  align();
  off.eprog = bytes.length;
  for (let f = 0; f < FRAMES; f++) {
    const cand = echo.vol[f] && echo.per[f] ? 1 : 0;
    b8(Math.min(15, echo.vol[f] >> 2) | (cand << 4) | (echo.key[f] ? 0x80 : 0));
    if (echo.key[f]) ek.push(sampleOf('paula:' + echo.key[f]));
  }
  align();
  off.eper = bytes.length;
  for (let f = 0; f < FRAMES; f++) b16(echo.per[f]);
  off.bkeys = bytes.length;
  for (const k of bk) { b8(k[0]); b8(k[1]); }
  align();
  off.ekeys = bytes.length;
  for (const k of ek) b8(k);
  align();
  console.log(`mixer program: ${bk.length} bass keys, ${ek.length} echo keys`);
}
fileBlob();

function fileBlob() {
  mkdirSync(dataDir, { recursive: true });
  writeFileSync(join(dataDir, 'song.bin'), Buffer.from(bytes));
}

// ---- the file plan and the resampled-source padding (how far past its end a source may be read in one tick)
const maxEcho = 2 * Math.floor(313 * 65536 / 124);              // step of one output pair at the shortest period (124)
const padBass = Math.ceil(maxBass / 65536 * 114) + 8, padEcho = Math.ceil(maxEcho / 65536 * 114) + 8;

const files = [];
for (const name of ['main_embedded', ...LOAD_ORDER]) {
  const f = bank.files[name], mine = S_.filter(s => s.file === name);
  const firstRow = Math.min(...mine.map(s => s.firstRow));
  const padded = mine.filter(s => s.kind === 'slot' || s.kind === 'keys').length;
  files.push({ name, id: fileId(name), bytes: f.bytes + padded * SIL, firstRow, firstFrame: rowStartFrame(firstRow), chip: !!(GROUPS.find(g => g.name === name) || {}).chip });
}
const rowTable = `(rows: ${ROWS}, bars: ${BARS}, frames: ${FRAMES})`;
let h = `// generated by song/pack.mjs ${rowTable}: do not edit\n#pragma once\n`;
h += `#define SONG_ROWS ${ROWS}\n#define SONG_BARS ${BARS}\n#define SONG_FRAMES ${FRAMES}\n#define SONG_NSMP ${S_.length}\n#define SONG_BLOB_SIZE ${bytes.length}\n`;
for (const k of Object.keys(off)) h += `#define SONG_OFF_${k.toUpperCase()} ${off[k]}\n`;
h += `#define SONG_SIL ${SIL}\n#define SONG_EMB_RAW ${bank.files.main_embedded.bytes}\n`;
h += `#define SONG_PAD_BASS ${padBass}\n#define SONG_PAD_ECHO ${padEcho}\n#define SONG_NFILES ${LOAD_ORDER.length + 1}\n`;
h += `#define SONG_NSECTIONS ${SECTIONS.length}\n`;
h += `// per file id (0 = embedded in main): size in bytes, song frame its first sample is needed, 1 = chip RAM\n`;
h += `#define SONG_FILE_TABLE \\\n` + files.map(f => `  { ${f.bytes}, ${f.firstFrame}, ${f.chip ? 1 : 0} }`).join(', \\\n') + '\n';
h += files.map(f => `#define SONG_SIZE_${f.name.toUpperCase()} ${f.bytes}\n`).join('');
h += `#define SONG_FILE_NAMES \\\n` + files.map(f => `  "${f.name}"`).join(', \\\n') + '\n';
h += `// sample indices by name\n`;
S_.forEach((s, i) => { h += `#define SMP_${s.name.replace(/[^A-Za-z0-9]/g, '_').toUpperCase()} ${i}\n`; });
h += `// section starts (bar), index = cue_section\n#define SONG_SECTION_BARS ${SECTIONS.map(s => s[1]).join(', ')}\n`;
writeFileSync(join(srcDir, 'song_layout.h'), h);

writeFileSync(join(dataDir, 'song_info.json'), JSON.stringify({
  blobBytes: bytes.length, off, files, padBass, padEcho, maxBassStep: maxBass / 65536, maxEchoStep: maxEcho / 65536,
  samples: S_.map((s, i) => ({ i, name: s.name, file: s.file, id: fileId(s.file), off: s.offset, len: s.length, firstRow: s.firstRow, firstFrame: rowStartFrame(s.firstRow) })),
}, null, 1));
console.log(`song.bin ${bytes.length} bytes; ${S_.length} samples; events kick ${song.tracks.kick.length} snare ${song.tracks.snare.length} aux ${song.tracks.aux.length} pad ${song.tracks.pad.length} keys ${song.tracks.keys.length} lead ${song.tracks.lead.length} top ${song.tracks.top.length} bass ${song.tracks.bass.length}`);
console.log(`resampled-source padding: bass ${padBass} bytes (max step ${(maxBass / 65536).toFixed(2)}), echo ${padEcho} bytes (max step ${(maxEcho / 65536).toFixed(2)})`);
for (const f of files) console.log(`  file ${f.id} ${f.name.padEnd(18)} ${String(f.bytes).padStart(6)} B  first needed frame ${f.firstFrame} (bar ${(f.firstRow / 16).toFixed(2)})${f.chip ? ' chip' : ''}`);
