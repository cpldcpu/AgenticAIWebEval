// Developer song: darkroom trip-hop in A minor, 107 BPM (7 frames per row), 64 bars, written as
// one-bar patterns per channel. Channels: 0 drums (the timer's tick is the hi-hat), 1 sub bass,
// 2 pads, 3 electric piano, water drips and the timer bell. It follows the intro's parts:
//   0-8 safelight title    8-20 negatives      20-36 developer tray   36-48 contact sheet
//   48-56 enlarger (bell at bar 53, lamp off)  56-64 drying line, credits, lights off
// The synth renders in the background: the tick and kick first, then bass, snare, drips, pads,
// piano, bell. Notes for instruments not yet rendered are skipped, so each enters a little after
// it is rendered (see the comments at the sections). Writes ../src/song.h.
import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const I = { KICK: 1, TICK: 2, KT: 3, BASS: 4, SNARE: 5, ST: 6, DRIP: 7, PADM: 8, EP: 9, PADMAJ: 10, BELL: 11, NOISE: 12 };
const FX = { NONE: 0, ARP: 1, UP: 2, DN: 3, PORTA: 4, VIB: 5, RETRIG: 6, OFFSET: 7, VOLDN: 8, DROP: 9 };
const ev = (note = 0, ins = 0, vol = 0, fx = 0, par = 0) => [note, (ins << 4) | vol, (fx << 4) | par];
const EMPTY = () => Array.from({ length: 16 }, () => ev());

const NOTE = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
function midi(s) {
  const m = s.match(/^([A-G])(#|b)?(\d)$/);
  if (!m) throw new Error('bad note ' + s);
  return NOTE[m[1]] + (m[2] === '#' ? 1 : m[2] === 'b' ? -1 : 0) + 12 * (Number(m[3]) + 1);
}

// chords: bass root (around A1), pad root (around A3) and which pad (minor or major ninth)
const CH = {
  Am: { b: 33, p: 57, m: true }, F: { b: 29, p: 53, m: false }, Dm: { b: 38, p: 62, m: true },
  Em: { b: 28, p: 52, m: true }, C: { b: 36, p: 60, m: false }, G: { b: 31, p: 55, m: false },
};

// ---- drums: K kick+tick, k kick, S snare+tick, s ghost snare, h tick, t soft tick, x loud tick
function drums(str) {
  const p = EMPTY();
  if (str.length !== 16) throw new Error('drum bar needs 16 steps: ' + str);
  [...str].forEach((c, i) => {
    switch (c) {
      case 'K': p[i] = ev(60, I.KT, 15); break;
      case 'k': p[i] = ev(60, I.KICK, 14); break;
      case 'S': p[i] = ev(60, I.ST, 14); break;
      case 's': p[i] = ev(60, I.SNARE, 6); break;
      case 'h': p[i] = ev(60, I.TICK, (i & 3) === 0 ? 14 : 11); break;
      case 't': p[i] = ev(60, I.TICK, 9); break;
      case 'x': p[i] = ev(60, I.TICK, 15); break;
    }
  });
  return p;
}
const D = {
  timer: 't.t.t.t.t.t.t.t.',
  timer2: 'h.h.h.h.h.h.h.h.',
  heart: 'k.h.h.h.h.hkh.h.',
  beat: 'K.h.h.khS.h.h.h.',
  beat2: 'K.h.h.khS.h.hKh.',
  ghost: 'K.h.hskhS.h.hKhs',
  busy: 'K.hhh.khS.hhhKhs',
  fill: 'K.h.h.khS.h.SsSS',
  stop: 'K.h.h.khS.......',
  rush: 'hhhhhhhhhhhhhhhh',
};

// ---- bass: trip-hop root movement, long notes that fade
function bass(chord, style) {
  const r = CH[chord].b, p = EMPTY();
  const n = (i, d, v = 13, par = 0) => { p[i] = ev(r + d, I.BASS, v, par ? FX.VOLDN : FX.NONE, par); };
  if (style === 'long') n(0, 0, 11);
  if (style === 'groove') { n(0, 0, 11); n(6, 0, 10); n(10, 12, 8, 1); n(14, 7, 9, 1); }
  if (style === 'walk') { n(0, 0, 11); n(6, 0, 10); n(8, 7, 9); n(12, 10, 9, 1); n(14, 12, 8, 1); }
  if (style === 'pulse') { n(0, 0, 11, 1); n(8, 0, 10, 1); }
  // a held note fades: one volume step a frame on every fourth row it is held
  let held = false;
  for (let i = 0; i < 16; i++) {
    if (p[i][0]) { held = (p[i][2] >> 4) !== FX.VOLDN; continue; }
    if (held && (i & 3) === 3) p[i] = ev(0, 0, 0, FX.VOLDN, 1);
  }
  return p;
}

// ---- pads (one chord a bar) and the noise wash
function pad(chord, vol = 9) {
  const c = CH[chord], p = EMPTY();
  p[0] = ev(c.p, c.m ? I.PADM : I.PADMAJ, vol);
  return p;
}
function wash(vol = 10) {           // noise rising in pitch and volume over a bar
  const p = EMPTY();
  for (let i = 0; i < 16; i++) p[i] = ev(0, 0, 0, FX.UP, 2);
  p[0] = ev(48, I.NOISE, 3, FX.UP, 2);
  p[8] = ev(0xfe, I.NOISE, Math.min(15, vol - 3), FX.UP, 3);
  p[12] = ev(0xfe, I.NOISE, vol, FX.UP, 4);
  return p;
}

// ---- electric piano: 16 tokens: note, '-' hold (the tone fades), '.' rest, 'x' cut, 'd' + note:
// a drip (e.g. dD6), 'B' the timer bell, ringing (retriggered every 2 frames) for 8 rows
function keys(str, vol = 14, shift = 0) {
  const t = str.trim().split(/\s+/);
  if (t.length !== 16) throw new Error('bar needs 16 tokens: ' + str);
  const p = EMPTY();
  let age = 0, ring = 0;
  t.forEach((s, i) => {
    if (ring) { ring--; p[i] = ev(0, 0, 0, ring ? FX.RETRIG : FX.NONE, 2); if (s === '.') return; }
    if (s === '-') { age++; p[i] = ev(0, 0, 0, age & 1 ? FX.VOLDN : FX.NONE, 1); return; }
    if (s === 'x') { p[i] = ev(0xff); age = 0; return; }
    if (s === '.') return;
    if (s === 'B') { p[i] = ev(88, I.BELL, 15, FX.RETRIG, 2); ring = 8; return; }
    if (s[0] === 'd') { p[i] = ev(midi(s.slice(1)), I.DRIP, 9); return; }
    p[i] = ev(midi(s) + shift, I.EP, vol); age = 0;
  });
  return p;
}
const REST = () => EMPTY();
const CUT = () => { const p = EMPTY(); p[0] = ev(0xff); return p; };
const FADE = () => EMPTY().map((e, i) => ev(0, 0, 0, i & 1 ? FX.NONE : FX.VOLDN, 1));   // a loop fades over the bar

// ---- phrases (one bar = 16 rows = 16th notes)
const A = [                       // over Am9 F Dm9 Em9
  'E5 - - - . . A5 - G5 - E5 - - - . .',
  'C5 - - - . . F5 - E5 - C5 - - - . .',
  'D5 - - - F5 - A5 - - - G5 - F5 - E5 -',
  'B4 - - - - - - - . . . . dE6 . . .',
];
const A2 = [
  'A5 - - - G5 - E5 - - - D5 - E5 - - -',
  'C6 - - - B5 - A5 - - - G5 - A5 - - -',
  'F5 - - - A5 - D6 - - - C6 - A5 - - -',
  'G5 - - - - - E5 - - - - - B4 - - -',
];
const B = [                       // over F C Am9 Em9
  'A5 - - - - - C6 - - - B5 - A5 - G5 -',
  'G5 - - - - - E5 - - - D5 - E5 - - -',
  'E5 - - - - - A5 - - - - - C6 - B5 -',
  'B5 - - - - - - - G5 - - - E5 - - -',
];
const DRIPS = [
  '. . . . . . dA5 . . . . . . . . .',
  '. . . . . . . . . . dE6 . . . . .',
  '. . dC6 . . . . . . . . . . . dG5 .',
  '. . . . . . . . dD6 . . . . . . .',
];

// ---- arrangement
const bars = [];   // each: [drums, bass, pads, keys]
const PA = ['Am', 'F', 'Dm', 'Em'], PB = ['F', 'C', 'Am', 'Em'];
const add = (d, b, c, l) => bars.push([d, b, c, l]);

// 0-7 safelight title: the timer ticking alone, the kick's heartbeat from bar 2, the bass and
// snare from bar 4 (rendered by then), drips and the first pad as they arrive
for (let i = 0; i < 8; i++) {
  const c = PA[i & 3];
  const d = i < 2 ? drums(D.timer) : i < 4 ? drums(D.heart) : i === 7 ? drums(D.fill) : drums(D.beat);
  add(d, i < 4 ? REST() : bass(c, 'long'), i >= 6 ? pad(c, 8) : REST(), i >= 2 ? keys(DRIPS[i & 3]) : REST());
}
// 8-19 the negatives on the light table: the groove (the Am pad rings on through bar 9, before
// the major pad is rendered); the piano from bar 16, as the grease pencil starts its circle
for (let i = 0; i < 12; i++) {
  const c = PA[i & 3];
  const d = i === 11 ? drums(D.fill) : drums((i & 3) === 3 ? D.beat2 : D.beat);
  add(d, bass(c, 'groove'), i === 1 ? REST() : pad(c), i < 8 ? keys(DRIPS[i & 3]) : keys(A[i & 3]));
}
// 20-35 the developer tray: theme, then the second print (bar 28) on the B progression
for (let i = 0; i < 8; i++) {
  const c = PA[i & 3];
  const d = i === 7 ? drums(D.stop) : drums(i & 1 ? D.ghost : D.beat);
  add(d, bass(c, 'groove'), pad(c), keys(i < 4 ? A[i & 3] : A2[i & 3]));
}
for (let i = 0; i < 8; i++) {
  const c = PB[i & 3];
  const d = i === 0 ? drums('k.h.h.h.S.h.h.h.') : i === 7 ? drums(D.fill) : drums(i & 1 ? D.beat2 : D.ghost);
  add(d, bass(c, 'walk'), pad(c), keys(B[i & 3]));
}
// 36-47 the contact sheet, the lights on: brighter, busier; the circle is drawn at 44
for (let i = 0; i < 12; i++) {
  const c = PA[i & 3];
  const d = i === 11 ? drums(D.stop) : drums(i & 1 ? D.busy : D.ghost);
  add(d, bass(c, i < 8 ? 'groove' : 'walk'), pad(c, 10), keys(i < 4 ? A2[i & 3] : i < 8 ? A[i & 3] : A2[i & 3], 15));
}
// 48-52 the enlarger: no drums but the timer, faster; long bass; the wash rises as focus comes
const PE = ['Am', 'Am', 'F', 'F', 'Em'];
for (let i = 0; i < 5; i++) {
  const d = i < 2 ? drums(D.timer) : i < 4 ? drums(D.timer2) : drums(D.rush);
  add(d, bass(PE[i], 'long'), i >= 3 ? wash(i === 3 ? 7 : 11) : pad(PE[i], 8), keys(DRIPS[i & 3]));
}
// 53: the bell; the lamp is off. 53-55 the print develops under the safelight; 55 the lights
add(REST(), CUT(), pad('Am', 7), keys('B . . . . . . . . . . . . . . .'));
add(drums(D.heart), bass('Am', 'long'), pad('Am', 8), keys('. . . . E5 - - - . . . . A5 - - -', 10));
add(drums(D.heart), bass('F', 'long'), pad('F', 8), keys('. . . . C5 - - - . . . . F5 - - -', 10));
// 56-63 the drying line and the credits: the theme once more; lights off at 62
for (let i = 0; i < 6; i++) {
  const c = PA[i & 3];
  const d = i === 5 ? drums(D.stop) : drums(i & 1 ? D.beat2 : D.beat);
  add(d, bass(c, 'groove'), pad(c), keys(i < 4 ? A[i & 3] : A2[i & 3]));
}
add(drums(D.timer), bass('Am', 'long'), pad('Am', 8), keys('E5 - - - - - - - . . . . dA5 . . .', 9));
add(drums('t.t.t.t.t.......'), CUT(), FADE(), FADE());

if (bars.length !== 64) throw new Error('the song must be 64 bars, not ' + bars.length);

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
console.log(`song.h: ${bars.length} bars, ${pats.length} patterns, ${(bars.length * 16 * 7 / 50).toFixed(1)} s`);
