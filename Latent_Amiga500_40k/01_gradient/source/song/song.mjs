// Composes the Gradient soundtrack and writes ../src/song.h.
// 166 BPM swung 16ths, one pattern = one bar of 16 rows, E Phrygian.
// Each bar carries a "loss" (0..15): the replayer plays wrong notes, late notes and unstable pitch
// in proportion, so the track starts untrained and converges with the intro's network.
import { writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const I = { BREAK_A: 1, BREAK_B: 2, KICK: 3, SNARE: 4, HAT: 5, REESE: 6, ACID: 7, PULSE: 8, STAB: 9, PAD: 10, NOISE: 11 };
const FX = { NONE: 0, ARP: 1, UP: 2, DN: 3, PORTA: 4, VIB: 5, RETRIG: 6, OFFSET: 7, VOLDN: 8, DROP: 9 };
const DRUM = 60;                                    // native pitch for drums
const empty = () => Array.from({ length: 16 }, () => [0, 0, 0]);
const ev = (note, ins, vol, fx = 0, par = 0) => [note, (ins << 4) | vol, (fx << 4) | par];
const CUT = [0xff, 0, 0];

// pattern from [row, event] pairs; an event's effect carries on over following empty rows
// (hold = true) so held notes keep their arpeggio / vibrato / slide
function pat(list, hold = true) {
  const p = empty();
  for (const [r, e] of list) p[r] = e;
  if (hold) {
    let fx = 0;
    for (let r = 0; r < 16; r++) {
      if (p[r][0]) fx = p[r][2];
      else if (fx && !p[r][2]) p[r] = [0, 0, fx];
    }
  }
  return p;
}

// ---- drums (channel 0) ----------------------------------------------------------------
const brk = (part, slot, vol = 15, fx = 0, par = 0) => ev(0x80 + slot, part === 'A' ? I.BREAK_A : I.BREAK_B, vol, fx, par);
const breakA = pat([[0, brk('A', 0)]], false);
const breakB = pat([[0, brk('B', 0)]], false);
const chop = (list) => pat(list.map(([r, p, s, fx = 0, par = 0]) => [r, brk(p, s, 15, fx, par)]), false);
const chops = [
  chop([[0, 'A', 0], [2, 'A', 2], [4, 'A', 4], [6, 'A', 6], [8, 'A', 0], [10, 'A', 10], [12, 'B', 12, FX.RETRIG, 2], [14, 'B', 14], [15, 'B', 15]]),
  chop([[0, 'A', 0], [4, 'A', 4], [7, 'A', 4], [8, 'A', 8], [10, 'A', 10], [12, 'A', 4, FX.RETRIG, 3], [14, 'A', 4], [15, 'A', 4]]),
  chop([[0, 'B', 0], [2, 'A', 10], [4, 'A', 4], [6, 'B', 10], [8, 'A', 0], [9, 'A', 1], [10, 'B', 12], [12, 'A', 4, FX.RETRIG, 1]]),
  chop([[0, 'A', 0], [3, 'A', 0], [6, 'A', 4], [8, 'B', 8], [10, 'B', 10], [11, 'B', 10], [12, 'A', 4, FX.DROP, 1], [14, 'A', 4, FX.DROP, 3]]),
];
const K = (v = 15, fx = 0, par = 0) => ev(DRUM, I.KICK, v, fx, par);
const S = (v = 14, fx = 0, par = 0) => ev(DRUM, I.SNARE, v, fx, par);
const H = (v = 9) => ev(DRUM, I.HAT, v);
const kicksOnly = (v) => pat([[0, K(v)], [10, K(v - 2)]], false);
const beat1 = pat([[0, K()], [2, H(8)], [4, S(12)], [6, H(9)], [8, H(6)], [10, K(13)], [12, S(13)], [14, H(9)], [15, H(5)]], false);
const beat2 = pat([[0, K()], [2, H(8)], [3, K(9)], [4, S(13)], [6, H(9)], [7, S(6)], [10, K(13)], [12, S(14)], [13, S(6)], [14, H(9)]], false);
const roll = (v0, step) => pat(Array.from({ length: 16 / step }, (_, i) => [i * step, S(Math.min(15, v0 + (i * step >> 2)))]), false);
const rollRetrig = pat([[0, S(10, FX.RETRIG, 3)], [4, S(11, FX.RETRIG, 2)], [8, S(13, FX.RETRIG, 2)], [12, S(15, FX.RETRIG, 1)]]);
const hatsSparse = pat([[2, H(7)], [6, H(8)], [10, H(7)], [14, H(9)]], false);

// ---- bass (channel 1) -------------------------------------------------------------------
// acid riff: [row, note, vol, fx, par]; FX.OFFSET darkens ghost notes, PORTA slides
const acidRiffA = [[0, 40, 15], [1, 40, 9, FX.OFFSET, 10], [2, 52, 13], [4, 41, 14], [5, 40, 8, FX.OFFSET, 12],
  [7, 43, 12], [8, 40, 15], [9, 52, 10, FX.OFFSET, 6], [10, 41, 13], [12, 50, 14], [13, 40, 9, FX.OFFSET, 10],
  [14, 47, 12], [15, 43, 11, FX.PORTA, 6]];
const acidRiffB = [[0, 40, 15], [1, 40, 9, FX.OFFSET, 10], [2, 52, 13], [4, 41, 14], [5, 40, 8, FX.OFFSET, 12],
  [7, 43, 12], [8, 40, 15], [10, 53, 13], [11, 52, 11, FX.PORTA, 8], [12, 48, 14], [13, 47, 11],
  [14, 41, 13], [15, 40, 12, FX.PORTA, 5]];
const acid = (riff, dv = 0) => pat(riff.map(([r, n, v, fx = 0, par = 0]) => [r, ev(n, I.ACID, Math.max(1, v - dv), fx, par)]));
const REESE_ROOTS = [40, 36, 38, 41];               // E C D F (F falls back to E: Phrygian cadence)
const reeseBar = (c, v = 14) => pat([[0, ev(REESE_ROOTS[c], I.REESE, v)],
  [12, ev(REESE_ROOTS[(c + 1) % 4], I.REESE, v - 1, FX.PORTA, 2)]]);
const reeseHold = (n, v) => pat([[0, ev(n, I.REESE, v)]], false);

// ---- chords (channel 2) -----------------------------------------------------------------
const PULSE_V = 11;
const ARP_SEQ = [[64, 0], [65, 1], [62, 0], [64, 5]];       // Em, F, Dm, Em7 (note, arp table)
const arpBar = (c, v = PULSE_V) => {
  const [n, a] = ARP_SEQ[c];
  return pat([[0, ev(n, I.PULSE, v, FX.ARP, a)], [6, ev(n + 12, I.PULSE, v - 3, FX.ARP, a)],
    [8, ev(n, I.PULSE, v - 1, FX.ARP, a)], [12, ev(n, I.PULSE, v - 2, FX.ARP, a)], [14, ev(n + 12, I.PULSE, v - 4, FX.ARP, a)]]);
};
const blips = (seed) => pat([0, 3, 6, 10, 13].filter((r, i) => (seed >> i) & 1)
  .map((r, i) => [r, ev([64, 71, 76, 67, 77][(i + seed) % 5], I.PULSE, 8, FX.ARP, 2)]));
const STAB_T = [0, 0, 3, 1];                                // parallel minor 7ths: Em Em Gm Fm
const stabBar = (c, v = 13) => pat([0, 3, 6, 10, 13].map(r => [r, ev(52 + STAB_T[c], I.STAB, r ? v - 2 : v)]), false);
const stabSparse = (c, v = 12) => pat([[0, ev(52 + STAB_T[c], I.STAB, v)], [10, ev(52 + STAB_T[c], I.STAB, v - 3)]], false);
const PAD_T = [52, 52, 53, 50];
const padBar = (c, v) => pat([[0, ev(PAD_T[c], I.PAD, v)]], false);

// ---- lead (channel 3) -------------------------------------------------------------------
const LEAD_V = 12;
const theme = [
  [[0, 71], [2, 76], [5, 77], [6, 76], [8, 74], [10, 76, FX.VIB, 4], [14, 72]],
  [[0, 71], [3, 74], [6, 77], [8, 79, FX.VIB, 3], [11, 77], [12, 76, FX.VIB, 5]],
  [[0, 79], [2, 77], [4, 76], [6, 74], [8, 76, FX.VIB, 4], [12, 71], [14, 72]],
  [[0, 71], [2, 76, FX.PORTA, 3], [8, 76, FX.VIB, 4], [14, 0xff]],
];
const lead = (bar, v = LEAD_V, oct = 0) => pat(bar.map(([r, n, fx = 0, par = 0]) =>
  [r, n === 0xff ? CUT : ev(n + oct, I.PULSE, v, fx, par)]));
const noiseBed = (v) => pat([[0, ev(60, I.NOISE, v)]], false);
const riser = (half) => pat(Array.from({ length: 4 }, (_, i) => {
  const t = half * 4 + i;
  return [i * 4, ev(36 + t * 3, I.NOISE, Math.min(15, 5 + t), FX.UP, 1)];
}));
const ping = pat([[12, ev(76, I.PULSE, 9, FX.VIB, 3)]]);

// ---- arrangement ------------------------------------------------------------------------
const BARS = 91;
const ch = [[], [], [], []], loss = [];
const lerp = (a, b, t) => Math.round(a + (b - a) * t);
for (let b = 0; b < BARS; b++) {
  const c = b % 4, h = b % 2;
  let d = empty(), bs = empty(), hm = empty(), ld = empty(), L = 0;
  if (b < 8) {                                           // INIT: untrained noise
    L = [15, 15, 14, 13, 12, 11, 10, 9][b];
    hm = blips(b * 7 + 3);
    ld = noiseBed(Math.max(4, 12 - b));
    if (b >= 4) d = kicksOnly(13);
  } else if (b < 24) {                                   // WEIGHTS: the groove assembles
    const i = b - 8; L = lerp(9, 4, i / 15);
    d = i < 8 ? (i % 4 === 3 ? beat2 : beat1) : i < 12 ? (h ? breakB : breakA) : i < 14 ? beat2 : i === 14 ? roll(9, 2) : rollRetrig;
    bs = acid(h ? acidRiffB : acidRiffA, i < 4 ? 3 : 0);
    hm = arpBar(c);
    if (i >= 12) ld = riser(i - 12 >= 2 ? 1 : 0);
    else if (i % 4 === 3) ld = ping;
  } else if (b < 40) {                                   // LOSS LANDSCAPE: break, reese slides, stabs
    const i = b - 24; L = lerp(4, 2, i / 15);
    d = (i % 4 === 3) ? chops[(i >> 2) % 4] : (h ? breakB : breakA);
    bs = reeseBar(c);
    hm = i < 8 ? stabSparse(c) : stabBar(c);
    if (i >= 4) ld = lead(theme[i % 2], LEAD_V - 1);
  } else if (b < 56) {                                   // EMBEDDINGS: the drop
    const i = b - 40; L = lerp(2, 1, i / 15);
    d = (i % 2 === 1) ? chops[(i >> 1) % 4] : (h ? breakB : breakA);
    bs = acid(h ? acidRiffB : acidRiffA);
    hm = (i >> 2) % 2 ? arpBar(c, 10) : stabBar(c, 14);
    ld = lead(theme[i % 4], LEAD_V);
  } else if (b < 68) {                                   // ATTENTION: breakdown, call and response
    const i = b - 56; L = i < 6 ? 1 : 0;
    if (i >= 4) d = i < 8 ? hatsSparse : i < 10 ? beat1 : i === 10 ? roll(10, 2) : rollRetrig;
    bs = reeseHold(REESE_ROOTS[c], 11);
    hm = h ? arpBar(c, 9) : padBar(c, 12);
    if (!h) ld = lead(theme[(i >> 1) % 4], 11);
  } else if (b < 84) {                                   // CONVERGED: clean final drop
    const i = b - 68; L = 0;
    d = (i % 4 === 3) ? chops[(i >> 2) % 4] : (h ? breakB : breakA);
    bs = i < 8 ? reeseBar(c, 15) : acid(h ? acidRiffB : acidRiffA);
    hm = stabBar(c, 14);
    ld = lead(theme[i % 4], 13, i >= 8 ? 12 : 0);
  } else if (b < 88) {                                   // OUTRO
    const i = b - 84;
    d = i < 2 ? (h ? breakB : breakA) : hatsSparse;
    bs = reeseHold(40, 12 - i * 2);
    hm = padBar(0, 12 - i);
    ld = i === 0 ? pat([[0, ev(76, I.PULSE, 12, FX.VIB, 4)]]) : i === 3 ? pat([[0, ev(76, I.PULSE, 10, FX.VOLDN, 1)]]) : empty();
  } else if (b === 88) {                                 // final hit
    d = pat([[0, brk('A', 0)], [3, CUT]], false);
    bs = pat([[0, ev(28, I.REESE, 15, FX.DROP, 0)], [12, CUT]], false);
    hm = pat([[0, ev(52, I.STAB, 15)]], false);
    ld = pat([[0, ev(64, I.PULSE, 12, FX.VOLDN, 1)]]);
  }
  ch[0].push(d); ch[1].push(bs); ch[2].push(hm); ch[3].push(ld); loss.push(L);
}

// ---- dedupe and emit --------------------------------------------------------------------
const pats = [], index = new Map();
const order = ch.map(list => list.map(p => {
  const k = JSON.stringify(p);
  if (!index.has(k)) { index.set(k, pats.length); pats.push(p); }
  return index.get(k);
}));
if (pats.length > 255) throw new Error('too many patterns');
const hex = (v) => '0x' + v.toString(16).padStart(2, '0');
let out = `// generated by song/song.mjs: do not edit\n#pragma once\n#define SONG_BARS ${BARS}\n`;
out += `static const u8 song_lossv[SONG_BARS] = { ${loss.join(',')} };\n`;
out += `static const u8 song_order[4][SONG_BARS] = {\n${order.map(o => '  { ' + o.join(',') + ' }').join(',\n')}\n};\n`;
out += `static const u8 song_pat[${pats.length}][16][3] = {\n${pats.map(p => '  {' + p.map(e => '{' + e.map(hex).join(',') + '}').join(',') + '}').join(',\n')}\n};\n`;
const here = dirname(fileURLToPath(import.meta.url));
writeFileSync(join(here, '..', 'src', 'song.h'), out);
console.log(`song: ${BARS} bars, ${pats.length} patterns, ${BARS * 5 + pats.length * 48} bytes`);
