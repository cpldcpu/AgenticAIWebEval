// CREASE song: 80 bars at 125 BPM (6 frames per row) in D minor, one-bar patterns per channel.
// Channels: 0 paper percussion, 1 plucked bass, 2 pad and tearing paper, 3 koto and flute.
// Bars follow the show: 0 title, 10 sheet, 20 sea, 32 dragon (tiles at 37), 46 ring, 56 the dart
// (its folds end on every half bar of 57 and 58, it takes off in 59, flies from 60), 72 end.
// Writes ../src/song.h.
import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const I = { KICK: 1, HAT: 2, KH: 3, SNAP: 4, BASS: 5, KLO: 6, KHI: 7, PAD: 8, FLUTE: 9, TEAR: 10 };
const FX = { NONE: 0, ARP: 1, UP: 2, DN: 3, PORTA: 4, VIB: 5, RETRIG: 6, OFFSET: 7, VOLDN: 8, DROP: 9 };
const ev = (note = 0, ins = 0, vol = 0, fx = 0, par = 0) => [note, (ins << 4) | vol, (fx << 4) | par];
const EMPTY = () => Array.from({ length: 16 }, () => ev());
const NOTE = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
function midi(s) {
  const m = s.match(/^([A-G])(#|b)?(\d)$/);
  if (!m) throw new Error('bad note ' + s);
  return NOTE[m[1]] + (m[2] === '#' ? 1 : m[2] === 'b' ? -1 : 0) + 12 * (Number(m[3]) + 1);
}
// D minor with Bb: every melody note is checked against it
const SCALE = new Set([2, 4, 5, 7, 9, 10, 0]);
const CH = { Dm: { b: 38, p: 62 }, Bb: { b: 34, p: 58 }, F: { b: 29, p: 53 }, C: { b: 36, p: 60 }, Gm: { b: 31, p: 55 } };

function drums(str) {
  const p = EMPTY(), s = str.replace(/ /g, '');
  if (s.length !== 16) throw new Error('drum bar needs 16 steps: ' + str);
  [...s].forEach((c, i) => {
    if (c === 'K') p[i] = ev(60, I.KH, 15);
    if (c === 'k') p[i] = ev(60, I.KICK, 14);
    if (c === 'S') p[i] = ev(60, I.SNAP, 13);
    if (c === 's') p[i] = ev(60, I.SNAP, 8);
    if (c === 'h') p[i] = ev(60, I.HAT, 12);
    if (c === 't') p[i] = ev(60, I.HAT, 8);
  });
  return p;
}
const D = {
  beat: 'K.ht S.hk h.Kt S.ht', beat2: 'K.ht S.kt h.Kt S.hs', half: 'K.h. t.h. S.h. t.hk',
  soft: 'k... t... s... t.t.', tick: 'h... t... h... t...', eighth: 'h.t. h.t. h.t. h.t.',
  roll: 'h.t. h.t. hths hsss', fill: 'K.ht S.hk S.sS s.SS', stop: 'K... .... .... ....', four: 'K.h. K.h. K.h. K.hs',
};
function bass(chord, style) {
  const r = CH[chord].b, p = EMPTY(), up = r + 12 <= 47 ? 12 : 7;
  const n = (i, d, v = 13) => { p[i] = ev(r + d, I.BASS, v); };
  if (style === 'long') n(0, 0);
  if (style === 'two') { n(0, 0); n(10, 0, 11); }
  if (style === 'groove') { n(0, 0); n(3, 0, 10); n(6, up, 12); n(10, 0, 13); n(13, 7, 11); }
  if (style === 'run') { n(0, 0); n(2, 0, 9); n(4, up, 12); n(6, 0, 10); n(8, 0); n(10, 7, 11); n(12, up, 12); n(14, 7, 10); }
  return p;
}
const pad = (chord, vol = 9) => { const p = EMPTY(); p[0] = ev(CH[chord].p, I.PAD, vol); return p; };
function tear(vol) {                     // paper sliding and tearing, rising over the bar
  const p = EMPTY();
  p[0] = ev(56, I.TEAR, vol); p[8] = ev(60, I.TEAR, vol + 2);
  return p;
}
// koto: 16 tokens, a note, '.' lets it ring, 'x' stops it; f + note: the flute, '-' holds it with vibrato
function keys(str, vol = 13) {
  const t = str.trim().split(/\s+/);
  if (t.length !== 16) throw new Error(`bar needs 16 tokens, has ${t.length}: ` + str);
  const p = EMPTY(); let flute = false;
  t.forEach((s, i) => {
    if (s === '.') return;
    if (s === '-') { p[i] = flute ? ev(0, 0, 0, FX.VIB, 3) : ev(); return; }
    if (s === 'x') { p[i] = ev(0xff); return; }
    if (s === 'v') { p[i] = ev(0, 0, 0, FX.VOLDN, 1); return; }
    const f = s[0] === 'f', g = s[0] === '~', m = midi(f || g ? s.slice(1) : s);
    if (!SCALE.has(m % 12)) throw new Error('out of the scale: ' + s);
    flute = f || g;
    if (f) p[i] = ev(m, I.FLUTE, vol - 3);
    else if (g) p[i] = ev(m, I.FLUTE, vol - 3, FX.PORTA, 9);
    else p[i] = ev(m, m >= 69 ? I.KHI : I.KLO, Math.min(15, i % 4 ? vol : vol + 1));
  });
  return p;
}
const REST = EMPTY;
const CUT = () => { const p = EMPTY(); p[0] = ev(0xff); return p; };

const PA = ['Dm', 'Bb', 'F', 'C'], PB = ['Gm', 'Dm', 'Bb', 'C'];
const A = [
  'D5 . . A4 . . D5 . E5 . F5 . E5 . D5 .',
  'F5 . . D5 . . F5 . A5 . G5 . F5 . D5 .',
  'C5 . . A4 . . C5 . F5 . E5 . C5 . A4 .',
  'E5 . . C5 . . E5 . G5 . E5 . D5 . C5 .',
];
const B = [
  'D5 . G5 . Bb5 . . A5 . . G5 . D5 . . .',
  'A5 . . F5 . . D5 . A4 . D5 . F5 . E5 .',
  'F5 . Bb5 . A5 . . F5 . . D5 . F5 . . .',
  'G5 . . E5 . . C5 . E5 . G5 . E5 . C5 .',
];
const arp = {
  Dm: ['D4', 'A4', 'D5', 'E5', 'F5', 'E5', 'D5', 'A4'], Bb: ['D4', 'F4', 'Bb4', 'D5', 'F5', 'D5', 'Bb4', 'F4'],
  F: ['C4', 'F4', 'A4', 'C5', 'F5', 'C5', 'A4', 'F4'], C: ['C4', 'G4', 'C5', 'D5', 'E5', 'D5', 'C5', 'G4'],
  Gm: ['D4', 'G4', 'Bb4', 'D5', 'G5', 'D5', 'Bb4', 'G4'],
};
// the arpeggio folded open: 1, 2, 4, 8 or 16 notes a bar
const fold = (c, n) => Array.from({ length: 16 }, (_, i) => i % (16 / n) ? '.' : arp[c][(i * n / 16) % 8]).join(' ');
const F1 = [
  'fA4 - - - - - - - ~D5 - - - ~E5 - - -', '~F5 - - - - - - - ~D5 - - - - - - -',
  '~C5 - - - - - ~A4 - - - ~C5 - - - - -', '~G4 - - - - - - - v v v v v v v v',
];
const F2 = [
  'fD5 - - - ~G4 - - - ~Bb4 - - - ~D5 - - -', '~F5 - - - - - ~E5 - ~D5 - - - ~A4 - - -',
  '~Bb4 - - - - - - - ~D5 - - - ~F5 - - -', '~E5 - - - - - - - ~C5 - - - v v v v',
];

const bars = [];
const add = (...p) => bars.push(p);
// 0-9 the title: a note and a snap of paper for each fold, then the theme comes in
add(drums('.... .... s... s...'), REST(), REST(), keys('. . . . . . . . D4 . . . F4 . . .'));
add(drums('s... s... .... ....'), REST(), REST(), keys('G4 . . . F4 . . . . . . . . . . .'));
add(drums('s... s... s... s...'), bass('Bb', 'long'), REST(), keys('Bb4 . . . D5 . . . F5 . . . G5 . . .'));
add(drums('s... ..t. ..t. ..t.'), bass('C', 'long'), REST(), keys('A5 . . . . . . . G5 . E5 . C5 . . .'));
for (let i = 0; i < 4; i++) add(drums(i < 2 ? D.half : D.beat), bass(PA[i], i < 2 ? 'two' : 'groove'), i ? pad(PA[i], 8) : REST(), keys(A[i], 12));
add(drums(D.beat), bass('Gm', 'groove'), tear(9), keys(B[0]));
add(drums(D.fill), bass('C', 'run'), tear(11), keys(B[3]));
// 10-19 the sheet
for (let i = 0; i < 10; i++) {
  const c = i < 4 ? PA[i] : i < 8 ? PB[i - 4] : PA[i - 6];
  add(drums(i === 9 ? D.fill : i & 1 ? D.beat2 : D.beat), bass(c, i & 1 ? 'run' : 'groove'), pad(c), keys(i < 4 ? A[i] : i < 8 ? B[i - 4] : fold(c, 16)));
}
// 20-31 the sea: the flute, few drums; the moon at 23, morning from 27
const SC = ['Dm', 'Bb', 'F', 'C', 'Gm', 'Dm', 'Bb', 'C', 'Dm', 'Bb'];
for (let i = 0; i < 10; i++)
  add(drums(i < 2 ? D.stop : i < 6 ? D.soft : D.half), bass(SC[i], i < 4 ? 'long' : 'two'), pad(SC[i], 8),
    keys(i < 4 ? F1[i] : i < 8 ? F2[i - 4] : F1[i - 8], 12));
add(drums(D.eighth), bass('F', 'two'), tear(9), keys(fold('F', 8), 11));
add(drums(D.roll), bass('C', 'two'), tear(12), keys(fold('C', 16), 12));
// 32-36 the strip: the arpeggio unfolds like the paper, twice as many notes each bar
add(drums(D.stop), bass('Dm', 'long'), pad('Dm', 7), keys(fold('Dm', 2)));
add(drums(D.tick), bass('Bb', 'long'), pad('Bb', 7), keys(fold('Bb', 4)));
add(drums(D.eighth), bass('F', 'long'), pad('F', 8), keys(fold('F', 8)));
add(drums(D.eighth), bass('C', 'two'), pad('C', 8), keys(fold('C', 8)));
add(drums(D.roll), bass('C', 'run'), tear(12), keys(fold('C', 16)));
// 37-45 the tiles: everything
for (let i = 0; i < 9; i++) {
  const c = i < 4 ? PA[i] : i < 8 ? PB[i - 4] : 'C';
  add(drums(i === 8 ? D.fill : i & 1 ? D.beat2 : D.four), bass(c, 'run'), i === 8 ? tear(11) : pad(c, 10), keys(i & 1 ? fold(c, 16) : i < 4 ? A[i] : i < 8 ? B[i - 4] : fold(c, 16), 14));
}
// 46-55 the ring: half time, the flute over the groove
const RC = ['Dm', 'Bb', 'F', 'C', 'Gm', 'Dm', 'Bb', 'C', 'Bb', 'C'];
for (let i = 0; i < 10; i++)
  add(drums(i < 8 ? D.half : i === 8 ? D.beat : D.fill), bass(RC[i], i & 1 ? 'groove' : 'two'), i === 9 ? tear(10) : pad(RC[i], 9),
    keys(i < 4 ? A[i] : i < 8 ? F2[i - 4] : fold(RC[i], 16), 13));
// 56-59 the sheet on the mat: a snap where each fold is pressed down, the motif climbs with the folds
add(drums('k... .... t... t...'), bass('Dm', 'long'), pad('Dm', 7), keys('A4 . . . . . . . D5 . . . . . . .', 11));
add(drums('t.t. t... S... ..t.'), bass('Dm', 'long'), REST(), keys('E5 . . . . . . . F5 . . . . . . .', 12));
add(drums('S.t. t... S.t. t...'), bass('Bb', 'two'), pad('Bb', 7), keys('F5 . . . D5 . . . G5 . . . F5 . . .', 12));
add(drums('S... h.t. h.h. hhhh'), bass('C', 'two'), tear(12), keys('C4 . E5 . G4 . G5 . C5 E5 G5 C5 E5 G5 A5 Bb5', 13));
// 60-71 the flight: a wide melody over the full beat, the arpeggio takes over for the roll at 65 and the circle
const FC = ['F', 'C', 'Dm', 'Bb', 'F', 'C', 'Bb', 'C', 'Dm', 'Bb', 'F', 'C'];
const FL = [
  'fA4 - - - - - ~C5 - ~F5 - - - - - - -', '~E5 - - - - - ~D5 - ~C5 - - - ~G4 - - -',
  '~A4 - - - - - ~D5 - ~F5 - - - ~E5 - ~F5 -', '~D5 - - - - - - - ~Bb4 - - - ~C5 - ~D5 -',
  '~C5 - - - - - ~F5 - - - ~E5 - ~D5 - ~C5 -',
];
for (let i = 0; i < 12; i++) {
  const c = FC[i];
  add(drums(i === 0 ? D.four : i === 5 ? D.fill : i === 11 ? D.roll : i & 1 ? D.beat2 : D.beat), bass(c, i & 1 || i > 5 ? 'run' : 'groove'),
    i === 5 || i === 11 ? tear(10) : pad(c, 10),
    keys(i < 5 ? FL[i] : i === 5 ? fold('C', 16) : i < 8 ? B[i - 4] : i === 8 ? A[0] : i === 9 ? A[1] : fold(c, 16), i < 5 ? 14 : 13));
}
// 72-79 the end
for (let i = 0; i < 4; i++) add(drums(i < 2 ? D.beat : D.half), bass(PA[i], i < 2 ? 'groove' : 'two'), pad(PA[i], 8), keys(A[i], 12));
add(drums('S... S... S... S...'), bass('Gm', 'long'), pad('Gm', 7), keys('D5 . . . G5 . . . A5 . . . Bb5 . . .', 12));
add(drums('S... t... ....t...'), bass('C', 'long'), pad('C', 7), keys('G5 . . . E5 . . . C5 . . . . . . .', 11));
add(drums('k... .... .... ....'), bass('Dm', 'long'), pad('Dm', 7), keys('D5 . . . A4 . . . F4 . . . D4 . . .', 11));
add(REST(), REST(), EMPTY().map((e, i) => ev(0, 0, 0, i & 1 ? 0 : FX.VOLDN, 1)), keys('D4 . . . . . . . . . . . . . . .', 9));

if (bars.length !== 80) throw new Error('the song must be 80 bars, not ' + bars.length);
const pats = [], index = new Map(), order = [[], [], [], []];
for (const b of bars) b.forEach((p, c) => {
  const k = JSON.stringify(p);
  if (!index.has(k)) { index.set(k, pats.length); pats.push(p); }
  order[c].push(index.get(k));
});
if (pats.length > 255) throw new Error('too many patterns');
let h = `// generated by song/song.mjs: ${bars.length} bars, ${pats.length} patterns\n#pragma once\n#define SONG_BARS ${bars.length}\n`;
h += `static const u8 song_order[4][SONG_BARS] = {\n${order.map(o => '  {' + o.join(',') + '}').join(',\n')}\n};\n`;
h += `static const u8 song_pat[${pats.length}][16][3] = {\n${pats.map(p => '  {' + p.map(e => `{${e.join(',')}}`).join(',') + '}').join(',\n')}\n};\n`;
writeFileSync(join(dirname(fileURLToPath(import.meta.url)), '../src/song.h'), h);
console.log(`song.h: ${bars.length} bars, ${pats.length} patterns, ${(bars.length * 16 * 6 / 50).toFixed(1)} s`);
