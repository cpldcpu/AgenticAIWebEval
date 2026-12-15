// Scanline song: D minor, 125 BPM (6 frames per row), 80 bars, written as one-bar patterns per
// channel. Channels: 0 drums (premixed hits), 1 bass, 2 arps / chords / echo, 3 lead.
// Writes ../src/song.h.
import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const I = { KICK: 1, HAT: 2, KH: 3, BASS: 4, SNARE: 5, SH: 6, SQUARE: 7, OHAT: 8, LEAD: 9, CHM: 10, CHMAJ: 11, CRASH: 12, TOM: 13, NOISE: 14 };
const FX = { NONE: 0, ARP: 1, UP: 2, DN: 3, PORTA: 4, VIB: 5, RETRIG: 6, OFFSET: 7, VOLDN: 8, DROP: 9 };
const ev = (note = 0, ins = 0, vol = 0, fx = 0, par = 0) => [note, (ins << 4) | vol, (fx << 4) | par];
const EMPTY = () => Array.from({ length: 16 }, () => ev());

const NOTE = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
function midi(s) {
  const m = s.match(/^([A-G])(#|b)?(\d)$/);
  if (!m) throw new Error('bad note ' + s);
  return NOTE[m[1]] + (m[2] === '#' ? 1 : m[2] === 'b' ? -1 : 0) + 12 * (Number(m[3]) + 1);
}

// chords: bass root (octave 1-2), arp root (around D5), chord-sample root (around D4), quality
const CH = {
  Dm: { b: 38, a: 74, c: 62, q: 'm' }, Bb: { b: 34, a: 70, c: 58, q: 'M' }, C: { b: 36, a: 72, c: 60, q: 'M' },
  A: { b: 33, a: 69, c: 57, q: 'M' }, Gm: { b: 31, a: 67, c: 55, q: 'm' }, F: { b: 41, a: 65, c: 53, q: 'M' },
  Em: { b: 40, a: 76, c: 64, q: 'm' }, D: { b: 38, a: 74, c: 62, q: 'M' }, B: { b: 35, a: 71, c: 59, q: 'M' },
};

// ---- drums: K kick+hat, k kick, S snare+hat, s ghost snare, h hat, o open hat, C crash+kick,
//      r snare roll (retrig every 2 frames), R roll every 3 frames, t tom, T high tom
function drums(str, accent = 0) {
  const p = EMPTY();
  [...str].forEach((c, i) => {
    switch (c) {
      case 'K': p[i] = ev(60, I.KH, 15); break;
      case 'k': p[i] = ev(60, I.KICK, 15); break;
      case 'S': p[i] = ev(60, I.SH, 15); break;
      case 's': p[i] = ev(60, I.SNARE, 7); break;
      case 'h': p[i] = ev(60, I.HAT, (i & 3) === 2 ? 14 : Math.min(15, 11 + accent)); break;
      case 'o': p[i] = ev(60, I.OHAT, 13); break;
      case 'C': p[i] = ev(60, I.CRASH, 15); break;
      case 'r': p[i] = ev(60, I.SNARE, 8 + (i >> 1), FX.RETRIG, 2); break;
      case 'R': p[i] = ev(60, I.SNARE, 9 + (i >> 2), FX.RETRIG, 3); break;
      case 't': p[i] = ev(55, I.TOM, 14); break;
      case 'T': p[i] = ev(62, I.TOM, 14); break;
    }
  });
  return p;
}
const D = {
  four: 'k...k...k...k...',
  fourh: 'K.h.K.h.K.h.K.h.',
  beat: 'K.h.S.h.K.hhS.h.',
  beat2: 'K.hkS.h.K.hkS.ho',
  busy: 'KhhhShhsKhhkShhh',
  fill: 'K.h.S.h.S.sSrrrr',
  fill2: 'K.hkS.h.tTt.TtRR',
  roll: 'rrrrrrrrrrrrrrrr',
};

// ---- bass
function bass(chord, style) {
  const r = CH[chord].b, p = EMPTY();
  const n = (i, d, v = 13, fx = FX.VOLDN, par = 1) => { p[i] = ev(r + d, I.BASS, v, fx, par); };
  if (style === 'oct') for (let i = 0; i < 16; i += 2) n(i, (i & 2) ? 12 : 0);
  if (style === 'drive') for (let i = 0; i < 16; i += 2) n(i, (i % 8 === 6) ? 12 : 0, 13, FX.VOLDN, 2);
  if (style === 'sync') [0, 3, 6, 8, 10, 11, 14].forEach(i => n(i, (i === 6 || i === 14) ? 12 : 0, 13, FX.VOLDN, 2));
  if (style === 'long') { n(0, 0, 12, FX.NONE, 0); n(8, 12, 9, FX.VOLDN, 0); }
  if (style === 'pulse') for (let i = 0; i < 16; i += 4) n(i, 0, 13, FX.VOLDN, 1);
  return p;
}

// ---- channel 2
function arp(chord, vol = 8) {
  const c = CH[chord], p = EMPTY(), par = c.q === 'm' ? 0 : 1;
  for (let i = 0; i < 16; i++) p[i] = ev(0, 0, 0, FX.ARP, par);
  p[0] = ev(c.a, I.SQUARE, vol, FX.ARP, par);
  p[8] = ev(c.a, I.SQUARE, vol - 2, FX.ARP, par);
  return p;
}
function stabs(chord, steps = [2, 6, 10, 14], vol = 11) {
  const c = CH[chord], p = EMPTY();
  for (const i of steps) p[i] = ev(c.c, c.q === 'm' ? I.CHM : I.CHMAJ, vol, FX.VOLDN, 3);
  return p;
}
function pad(chord, vol = 9) {
  const c = CH[chord], p = EMPTY();
  p[0] = ev(c.c, c.q === 'm' ? I.CHM : I.CHMAJ, vol);
  return p;
}
function riser() {
  const p = EMPTY();
  for (let i = 0; i < 16; i++) p[i] = ev(0, 0, 0, FX.UP, 3);
  p[0] = ev(48, I.NOISE, 6, FX.UP, 3);
  p[8] = ev(0xfe, I.NOISE, 9, FX.UP, 4);
  p[12] = ev(0xfe, I.NOISE, 12, FX.UP, 5);
  return p;
}

// ---- lead: 16 tokens: note, '-' hold (vibrato after the first row), '^X' portamento to X, 'x' cut
function lead(str, shift = 0, vol = 12) {
  const t = str.trim().split(/\s+/);
  if (t.length !== 16) throw new Error('lead bar needs 16 tokens: ' + str);
  const p = EMPTY();
  let age = 0;
  t.forEach((s, i) => {
    if (s === '-') { age++; p[i] = ev(0, 0, 0, age >= 2 ? FX.VIB : FX.NONE, 3); return; }
    if (s === 'x') { p[i] = ev(0xff); age = 0; return; }
    if (s === '.') { p[i] = ev(); return; }
    if (s[0] === '^') { p[i] = ev(midi(s.slice(1)) + shift, I.LEAD, vol, FX.PORTA, 6); age = 1; return; }
    p[i] = ev(midi(s) + shift, I.LEAD, vol); age = 0;
  });
  return p;
}
// echo: the lead pattern delayed by `d` rows at lower volume (needs the previous bar too)
function echo(prev, cur, d = 3, drop = 5) {
  const src = [...prev.slice(16 - d), ...cur.slice(0, 16 - d)];
  return src.map(e => {
    if (e[0] && e[0] < 0x80) return [e[0], (e[1] & 0xf0) | Math.max(1, (e[1] & 15) - drop), e[2]];
    return e;
  });
}
const REST = () => EMPTY();

// ---- melodies (one bar = 16 rows = 16th notes)
const HOOK_A = [
  'A5 - - F5 - A5 - D6 - - C6 - A5 - G5 F5',
  'F5 - - D5 - F5 - Bb5 - - A5 - F5 - - -',
  'G5 - - E5 - G5 - C6 - - Bb5 - A5 - G5 -',
  'E5 - - C#5 - E5 - A5 - - G5 - E5 - C#5 -',
];
const HOOK_B = [
  'D6 - - - C6 - A5 - - - F5 - G5 - A5 -',
  'Bb5 - - - A5 - F5 - - - D5 - F5 - G5 -',
  'A5 - - - G5 - E5 - C6 - - - Bb5 - A5 -',
  'A5 - - - - - - - C#6 - - - E6 - - -',
];
const MEL_B = [
  'G5 - Bb5 - D6 - - Bb5 - - G5 - A5 - Bb5 -',
  'C6 - - - Bb5 - A5 - G5 - - - E5 - - -',
  'F5 - A5 - C6 - - A5 - - F5 - G5 - A5 -',
  'A5 - - - G5 - F5 - E5 - - - C#5 - E5 -',
];
const MEL_B2 = [MEL_B[0], MEL_B[1], MEL_B[2], 'A5 - - - - - - - E6 - D6 - C#6 - A5 -'];
const RUN = [
  'G5 - D6 - Bb5 - G5 - D6 - Bb5 - C6 - D6 -',
  'E6 - C6 - G5 - C6 - E6 - D6 - C6 - Bb5 -',
  'A5 - F5 - C6 - A5 - F5 - A5 - C6 - D6 -',
  'E6 - C#6 - A5 - E5 - A5 - C#6 - E6 - - -',
];
const SLOW = [
  'F5 - - - - - - - D6 - - - - - - -',
  'E5 - - - - - - - C6 - - - - - - -',
  'D5 - - - - - - - A5 - - - F5 - - -',
  'A5 - - - - - - - - - - - - - - -',
  'F5 - - - - - - - D6 - - - - - - -',
  'G5 - - - - - - - E6 - - - - - - -',
  'C#6 - - - - - - - E6 - - - - - - -',
  'A5 - - - - - - - x . . . . . . .',
];

// ---- arrangement
const bars = [];   // each: [drums, bass, ch2, lead]
const PA = ['Dm', 'Bb', 'C', 'A'], PB = ['Gm', 'C', 'F', 'A'], PF = ['Em', 'C', 'D', 'B'];
const add = (d, b, c, l) => bars.push([d, b, c, l]);

// 0-7 intro (part 1): two bars of kick alone (the music starts as soon as the kick is rendered),
// the bass enters with the logo drop at bar 2, the rest joins as the synth finishes rendering
for (let i = 0; i < 8; i++) {
  const c = PA[i & 3];
  const d = i < 2 ? drums(D.four) : i < 4 ? drums(D.fourh) : i === 7 ? drums(D.fill) : drums(D.beat);
  add(d, i < 2 ? REST() : bass(c, 'oct'), i >= 4 ? arp(c) : REST(), REST());
}
// 8-19 hook (part 2)
for (let i = 0; i < 12; i++) {
  const c = PA[i & 3], ph = i < 4 ? HOOK_A : i < 8 ? HOOK_B : HOOK_A;
  const d = i === 0 ? drums('C.h.S.h.K.hhS.h.') : i === 11 ? drums(D.fill2) : drums((i & 3) === 3 ? D.beat2 : D.beat);
  add(d, bass(c, 'oct'), arp(c), lead(ph[i & 3]));
}
// 20-35 B section (part 3): syncopated bass, melody B, then stabs
for (let i = 0; i < 16; i++) {
  const c = PB[i & 3], mel = (i >> 2) & 1 ? MEL_B2 : MEL_B;
  const d = i === 0 ? drums('C.hkS.h.K.hkS.ho') : (i === 7 || i === 15) ? drums(D.fill) : drums(D.beat2);
  add(d, bass(c, 'sync'), i < 8 ? arp(c) : stabs(c), lead(mel[i & 3]));
}
// 36-47 hook with stabs and 16th hats (part 4)
for (let i = 0; i < 12; i++) {
  const c = PA[i & 3], ph = i < 4 ? HOOK_A : i < 8 ? HOOK_B : HOOK_A;
  const d = i === 0 ? drums('ChhhShhsKhhkShhh') : i === 11 ? drums(D.fill2) : drums(D.busy);
  add(d, bass(c, 'drive'), stabs(c, [2, 6, 10, 14], 10), lead(ph[i & 3]));
}
// 48-59 runs (part 5): arps, then echo of the lead on channel 2
for (let i = 0; i < 12; i++) {
  const c = PB[i & 3];
  const d = i === 0 ? drums('C.hkS.h.K.hkS.ho') : i === 11 ? drums(D.fill) : drums(i & 1 ? D.busy : D.beat2);
  add(d, bass(c, i < 8 ? 'sync' : 'drive'), REST(), lead(RUN[i & 3]));
}
for (let i = 48; i < 60; i++) {
  const k = i - 48, c = PB[k & 3];
  bars[i][2] = k < 8 ? arp(c, 7) : echo(bars[i - 1][3], bars[i][3], 3, 5);
}
// 60-67 breakdown (part 6): pads and a slow lead, then the drums build back
const PBRK = ['Bb', 'C', 'Dm', 'Dm', 'Bb', 'C', 'A', 'A'];
for (let i = 0; i < 8; i++) {
  const c = PBRK[i];
  const d = i < 4 ? REST() : i < 6 ? drums('k...k...k...k...') : i === 6 ? drums('k.k.S.k.k.k.S.kk') : drums('S.S.SsSsrrrrrrrr');
  add(d, bass(c, i < 6 ? 'long' : 'pulse'), i === 7 ? riser() : pad(c, i < 4 ? 8 : 10), lead(SLOW[i], 0, 11));
}
// 68-79 finale (part 7): the hook a whole tone up
for (let i = 0; i < 10; i++) {
  const c = PF[i & 3], ph = i < 4 ? HOOK_A : i < 8 ? HOOK_B : HOOK_A;
  const d = i === 0 ? drums('C.hkS.h.K.hkS.ho') : i === 4 ? drums('C.h.S.h.K.hhS.h.') : i === 9 ? drums(D.fill2) : drums(D.busy);
  add(d, bass(c, 'oct'), (i & 4) ? stabs(c) : arp(c), lead(ph[i & 3], 2));
}
add(drums('C...............'), bass('Em', 'long'), pad('Em', 12), lead('E6 - - - - - - - - - - - - - - -', 0, 12));
add(REST(), REST(), REST(), REST());

// ---- dedupe and write
const pats = [], index = new Map();
const order = [[], [], [], []];
for (const b of bars) b.forEach((p, c) => {
  const k = JSON.stringify(p);
  if (!index.has(k)) { index.set(k, pats.length); pats.push(p); }
  order[c].push(index.get(k));
});
if (pats.length > 255) throw new Error('too many patterns');
let h = `// generated by song/song.mjs: ${bars.length} bars, ${pats.length} patterns\n#pragma once\n`;
h += `#define SONG_BARS ${bars.length}\n`;
h += `static const u8 song_order[4][SONG_BARS] = {\n${order.map(o => '  {' + o.join(',') + '}').join(',\n')}\n};\n`;
h += `static const u8 song_pat[${pats.length}][16][3] = {\n${pats.map(p => '  {' + p.map(e => `{${e.join(',')}}`).join(',') + '}').join(',\n')}\n};\n`;
const here = dirname(fileURLToPath(import.meta.url));
writeFileSync(join(here, '../src/song.h'), h);
console.log(`song.h: ${bars.length} bars, ${pats.length} patterns, ${(bars.length * 1.92).toFixed(1)} s`);
