// OFFSET sample bank: renders the song's instruments and quantises them to what the Amiga mixer
// reads. Writes song/out/*.bin and song/out/bank.json (the index).
//
// Stream layers are unsigned bytes: offset O plus the sound scaled to +-(O-1). The offsets of the
// layers that sum on one side total 128, so every lane sum stays inside 1..255 and one eor $80
// makes it signed. Bass and echo go through 16 volume tables (bytes = O + (s8 * k) >> 16).
import { writeFileSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import * as S from './synth.mjs';
import { buildSong, CHORDS, ROWS, SECTIONS, rowStartFrame } from './song.mjs';

export const O = { pad: 22, keys: 20, kick: 28, snare: 18, aux: 10, bass: 22, echo: 8 };   // 128 on both sides
export const PAD_GUARD = 232;                       // bytes of the loop repeated after its end (a tick is 226/228)
export const BASS = [
  { key: 'bass1', rootHz: 55, hmax: 1500, lo: 0, hi: 39 },
  { key: 'bass2', rootHz: 110, hmax: 1500, lo: 40, hi: 127 },
];
export const bassFor = note => BASS.find(b => note >= b.lo && note <= b.hi).key;
// volume table: level l (0..15) x signed sample -> unsigned byte lane value
export function volTable(off) {
  const k1 = Math.round((off - 1) / 15 / 128 * 65536), t = new Uint8Array(16 * 256);
  for (let l = 0; l < 16; l++) for (let x = 0; x < 256; x++) t[l * 256 + x] = off + (((x << 24 >> 24) * (l * k1) + 32768) >> 16);
  return t;
}
const GAIN = { kick1: 1, kick2: 0.95, tomHi: 0.95, tomLo: 1, thud: 1, snare1: 0.95, snare2: 1, clap: 1, rim: 0.8, clank: 0.9, crash: 1, revCrash: 1, hiss: 1, impact: 1 };
const clampb = (v, O) => Math.max(1, Math.min(2 * O - 1, v));
function quant(x, off, gain = 1, dither = 0, seed = 5) {
  const r = S.rng(seed), b = new Uint8Array(x.length), pk = S.peakOf(x) || 1;
  for (let i = 0; i < x.length; i++) b[i] = clampb(Math.round(off + x[i] / pk * gain * (off - 1) + dither * r() * 0.5), off);
  return b;
}
export function padNotes(chord) {
  const out = [];
  for (const pc of [...new Set(CHORDS[chord].pcs)]) {
    let best = null;
    for (let m = 57; m <= 82; m++) if (m % 12 === pc) { const i = S.padNoteInfo(m), e = Math.abs(i.cents); if (!best || e < best.e - 0.01) best = { m, e, cents: i.cents }; }
    out.push(best);
  }
  // one lower voice (a fifth to an octave under the rest) where a pitch class tunes within 4 cents
  let low = null;
  for (const pc of [...new Set(CHORDS[chord].pcs)]) for (let m = 50; m <= 56; m++) if (m % 12 === pc) {
    const i = S.padNoteInfo(m), e = Math.abs(i.cents); if (e <= 4 && (!low || e < low.e)) low = { m, e, cents: i.cents };
  }
  if (low) out.unshift(low);
  return out;
}

// -------------------------------------------------------------- what the song uses
export function usage(song) {
  const used = new Map();                           // name -> first row
  const use = (n, row) => { if (!used.has(n) || used.get(n) > row) used.set(n, row); };
  for (let row = 0; row < ROWS; row++) {
    for (const t of ['kick', 'snare', 'aux']) { const e = song.tr[t][row]; if (e && e.slot) use(`${t}:${e.slot}`, row); }
    const p = song.tr.pad[row]; if (p && p.pad) use(`pad:${p.pad}`, row);
    const k = song.tr.keys[row]; if (k) use(`keys:${k.chord}`, row);
    for (const t of ['lead', 'top']) { const e = song.tr[t][row]; if (e && e.ins) use(`paula:${e.ins}`, row); }
    const b = song.tr.bass[row]; if (b && b.note && b.note < 0xfe) use(`bass:${bassFor(b.note)}`, row);
  }
  return used;
}

export function buildBank(song = buildSong()) {
  const used = usage(song), items = [];
  const add = (it, first) => { it.first = used.get(it.name) ?? first; items.push(it); };
  // drums / aux
  const dr = {
    kick1: () => S.kick({ len: 0.27, f0: 175, f1: 47, tf: 0.032, ta: 0.17, drive: 2.6, click: 0.15 }),
    kick2: () => S.kick({ len: 0.17, f0: 210, f1: 58, tf: 0.022, ta: 0.085, drive: 2.4, click: 0.2 }),
    tomHi: () => S.kick({ len: 0.27, f0: 235, f1: 142, tf: 0.05, ta: 0.15, drive: 1.6, click: 0.06 }),
    tomLo: () => S.kick({ len: 0.32, f0: 160, f1: 92, tf: 0.05, ta: 0.19, drive: 1.6, click: 0.06 }),
    thud: () => S.thud(0.12),
    snare1: () => S.snare({ len: 0.2, seed: 41, nf: 3300, body: 190, tn: 0.065, nmix: 1, room: 0.06, roomMix: 0.35 }),
    snare2: () => S.snare({ len: 0.3, seed: 43, nf: 3500, body: 172, tn: 0.085, nmix: 1.05, room: 0.12, roomMix: 0.55 }),
    clap: () => S.clap(), rim: () => S.rim(), clank: () => S.clank(0.085),
    crash: () => S.crash(0.8), revCrash: () => S.revCrash(8853 / S.RS), hiss: () => S.hiss(0.14), impact: () => S.impact(0.26),
  };
  const slotOf = n => (['kick1', 'kick2', 'tomHi', 'tomLo', 'thud'].includes(n) ? 'kick' : ['snare1', 'snare2', 'clap', 'rim', 'clank'].includes(n) ? 'snare' : 'aux');
  for (const [n, f] of Object.entries(dr)) {
    const slot = slotOf(n), key = `${slot}:${n}`;
    if (!used.has(key)) continue;
    const x = f();
    add({ name: key, kind: 'slot', layer: slot, off: O[slot], data: quant(x, O[slot], GAIN[n] ?? 1), n: x.length }, 0);
  }
  // pads
  const padRep = [];
  for (const key of [...used.keys()].filter(k => k.startsWith('pad:'))) {
    const [chord, kind] = key.slice(4).split(':'), notes = padNotes(chord);
    const o = kind[1] === 'c' ? { fc: 4400, res: 0.9, drive: 2.0, tau: 0.075 } : { fc: 2300, res: 0.5, drive: 1.7, tau: 0.07 };
    if (kind[0] === 'd') o.depth = kind[1] === 'c' ? 0.5 : 0.45;
    o.seed = 100 + Object.keys(CHORDS).indexOf(chord) * 7;
    const x = S.pad(notes.map(q => q.m), o), loop = quant(x, O.pad, 1, 1, o.seed);
    const data = new Uint8Array(S.BEAT + PAD_GUARD); data.set(loop); for (let i = 0; i < PAD_GUARD; i++) data[S.BEAT + i] = loop[i];
    add({ name: key, kind: 'pad', layer: 'pad', off: O.pad, data, n: S.BEAT, loop: S.BEAT, notes: notes.map(q => ({ midi: q.m, cents: +q.cents.toFixed(2) })) }, 0);
    padRep.push(`${key} ${notes.map(q => q.m + ':' + q.cents.toFixed(1)).join(' ')}`);
  }
  // keys
  for (const key of [...used.keys()].filter(k => k.startsWith('keys:'))) {
    const chord = key.slice(5), kn = CHORDS[chord].keys, x = S.keys([kn[0] - 12, ...kn]);
    add({ name: key, kind: 'keys', layer: 'keys', off: O.keys, data: quant(x, O.keys, 0.95, 1, 9), n: x.length }, 0);
  }
  // bass (signed bytes through the volume tables)
  for (const b of BASS) {
    if (!used.has(`bass:${b.key}`)) continue;
    const s = S.bassSample(b.rootHz, b.hmax);
    add({ name: `bass:${b.key}`, kind: 'bass', layer: 'bass', off: O.bass, data: Uint8Array.from(s.data, v => v & 255), n: s.data.length, loopStart: s.loopStart, loopLen: s.loopLen, rootHz: s.root, rate: S.BASS_RATE }, 0);
  }
  // Paula instruments
  const pk = [...used.keys()].filter(k => k.startsWith('paula:')).map(k => k.slice(6));
  const order = S.PAULA_DEFS.map(d => d.name);
  pk.sort((a, b) => order.findIndex(n => a.startsWith(n)) - order.findIndex(n => b.startsWith(n)) || (a < b ? -1 : 1));
  for (const key of pk) {
    const name = order.filter(n => key.startsWith(n)).sort((a, b) => b.length - a.length)[0];
    const p = S.buildPaula(name, key);
    add({ name: `paula:${key}`, kind: 'paula', data: Uint8Array.from(p.data, v => v & 255), n: p.data.length, loopStart: p.loopStart, loopLen: p.loopLen, N: p.N, period: p.period }, 0);
  }
  return { items, used, padRep };
}

// -------------------------------------------------------------- files, as in plan section 5
// The files are cut by first use (frame the sample is first needed, lifetimes.mjs), so the disk, which delivers about 330 bytes a frame while the
// music runs, can bring the intro's sounds first (plan.md "Memory map"). Listed in load order. chip: Paula plays them (DMA reads chip RAM only).
export const GROUPS = [
  { name: 'pads_a', ids: ['pad:Dmaj7:pv', 'pad:C#m7:pv'] },
  { name: 'bass_a', ids: ['bass:bass1', 'bass:bass2'] },
  { name: 'pads_b', ids: ['pad:Bm7:pv', 'pad:E9sus:pv'] },
  { name: 'keys_a', ids: ['keys:Bm7', 'keys:E9sus'] },
  { name: 'drums_a', ids: ['kick:kick1', 'snare:snare1', 'aux:impact'] },
  { name: 'paula_a', ids: ['paula:hat_c', 'paula:hat_o', 'paula:mallet16', 'paula:mallet32'], chip: true },
  { name: 'perc_a', ids: ['snare:rim', 'aux:revCrash', 'aux:crash', 'kick:kick2'] },
  { name: 'pads_duck', ids: ['pad:Dmaj7:dv', 'pad:C#m7:dv', 'pad:Bm7:dv', 'pad:E9sus:dv'] },
  { name: 'keys_b', ids: ['keys:Dmaj7', 'keys:C#m7'] },
  { name: 'paula_b', ids: ['paula:glock16', 'paula:glock32', 'paula:whistle32', 'paula:shaker', 'paula:mallet64'], chip: true },
  { name: 'snares_b', ids: ['kick:tomHi', 'kick:tomLo', 'snare:snare2', 'snare:clap'] },
  { name: 'chorus', ids: ['pad:E:dc', 'pad:F#m7:dc', 'pad:Dmaj7:dc', 'pad:Aadd9:dc', 'keys:E', 'keys:F#m7', 'keys:Aadd9'] },
  { name: 'paula_c', ids: ['paula:riser', 'paula:ride', 'paula:tamb', 'paula:brass16', 'paula:brass32', 'paula:brass64', 'paula:clav16', 'paula:clav32', 'paula:clav64', 'paula:bell32'], chip: true },
  { name: 'bridge', ids: ['pad:Fmaj7:dc', 'pad:G6:dc', 'keys:Fmaj7', 'keys:G6'] },
  { name: 'pads_outro', ids: ['pad:E:pv', 'pad:Aadd9:pv'] },
];
export const GROUP_ORDER = GROUPS.map(g => g.name);
const GROUP_OF = new Map();
GROUPS.forEach((g, i) => g.ids.forEach(n => GROUP_OF.set(n, { id: i + 1, name: g.name })));
export function fileOf(it) {
  if (['kick:thud', 'snare:clank', 'aux:hiss'].includes(it.name)) return { id: 0, name: 'main_embedded' };
  const g = GROUP_OF.get(it.name);
  if (!g) throw new Error('no file for sample ' + it.name);
  return g;
}
export const PLAN = { 2: [24.5, 2.1, 2], 3: [15, 3.0, 3], 5: [16.4, 4.6, 4], 6: [19, 5.7, 5], 7: [41, 8.1, 5], 9: [24.5, 10.7, 8], 10: [36, 12.8, 8], 12: [69.5, 20.5, 24] };

export function writeBank(bank, outDir) {
  mkdirSync(outDir, { recursive: true });
  const files = new Map(), index = [];
  for (const it of bank.items) {
    const f = fileOf(it);
    if (!files.has(f.name)) files.set(f.name, { id: f.id, parts: [], size: 0 });
    const F = files.get(f.name);
    if (F.size & 1) { F.parts.push(new Uint8Array(1)); F.size++; }
    index.push({ name: it.name, file: f.name, offset: F.size, length: it.data.length, kind: it.kind, layer: it.layer, off: it.off, loopStart: it.loopStart, loopLen: it.loopLen, N: it.N, period: it.period, rootHz: it.rootHz, firstRow: it.first, firstBar: +(it.first / 16).toFixed(2), notes: it.notes });
    F.parts.push(it.data); F.size += it.data.length;
  }
  const sizes = {};
  for (const [name, F] of files) { writeFileSync(join(outDir, name + '.bin'), Buffer.concat(F.parts.map(p => Buffer.from(p)))); sizes[name] = { id: F.id, bytes: F.size }; }
  writeFileSync(join(outDir, 'bank.json'), JSON.stringify({ layerOffsets: O, bassTables: BASS, padGuard: PAD_GUARD, files: sizes, samples: index }, null, 1));
  return sizes;
}

if (process.argv[1] && import.meta.url.endsWith(process.argv[1].split(/[\\/]/).pop())) {
  const here = dirname(fileURLToPath(import.meta.url)), out = join(here, 'out');
  const song = buildSong(), bank = buildBank(song), sizes = writeBank(bank, out);
  console.log('pad tuning (midi:cents of the centre voice):'); bank.padRep.forEach(l => console.log('  ' + l));
  let tot = 0;
  console.log('file                      id   bytes     KB   plan KB   first use (bar)');
  for (const [n, f] of Object.entries(sizes).sort((a, b) => a[1].id - b[1].id)) {
    tot += f.bytes;
    const first = Math.min(...bank.items.filter(it => fileOf(it).name === n).map(it => it.first));
    const pl = PLAN[f.id];
    console.log(`${n.padEnd(24)} ${String(f.id).padStart(3)} ${String(f.bytes).padStart(7)} ${(f.bytes / 1024).toFixed(1).padStart(6)} ${pl ? String(pl[0]).padStart(8) : '       -'}   ${(first / 16).toFixed(2)}${pl ? ` (plan bar ${pl[2]}, loaded by ${pl[1]} s, needed at ${(rowStartFrame(first) / 49.92).toFixed(1)} s)` : ''}`);
  }
  console.log('total', (tot / 1024).toFixed(1), 'KB');
}
