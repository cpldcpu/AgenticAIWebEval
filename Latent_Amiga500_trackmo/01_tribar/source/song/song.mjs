// Tribar song: D minor, 125 BPM (6 frames a row), 64 bars of one-bar patterns per channel.
//
// Five channels. Two play on Paula directly, three go into the mixed stereo stream (mixer.c):
//   0 hats   Paula 2 (right): closed and open hats, shaker, the snare's crack, at the full rate
//   1 drums  stream, centre: kick, snare with clap
//   2 bass   stream, centre: one pre-rendered note per pitch
//   3 pad    stream, stereo: one-beat chord loops; 'W' plain, 'P' pumped on every beat with
//            16th-note plucks alternating left and right (the stairs keep 'W': the lead's arpeggio
//            is the motion there). Its volume nibble sets the stream volume
//   4 lead   Paula 3 (left): pluck, chip arpeggios, glass bell, noise riser; its echo, three rows
//            later, comes back in the stream on the right
//
// The parts: 0-8 logo, 8-24 tribar (a break at 16-20), 24-40 stairs (the endless ascent: an
// arpeggio that climbs a whole tone every bar through six minor chords and arrives where it
// began), 40-56 zoom, 56-64 end.
//
// Writes ../src/song.h: the patterns, the stream's pad and bass tables (cycle counts and phase
// steps worked out here, so the Amiga needs no floating point) and the synth's render plan, in
// the order the song first needs each sound.
import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const RS = 3546895 / 313;               // stream rate: 227 samples a PAL frame (227 x 313 colour clocks)
const PADL = 5448;                      // one beat at the stream rate (24 frames)
const ROW = 1362;
const hz = m => 440 * 2 ** ((m - 69) / 12);
const inc27 = f => Math.round(f / RS * 2 ** 27);    // phase step: one table cycle is 2^27

// Paula instruments, 16574 Hz in chip RAM
const I = { HAT: 1, OHAT: 2, SHK: 3, CRK: 4, PLUCK: 5, BELL: 6, NOISE: 7 };
const FX = { NONE: 0, ARP: 1, UP: 2, DN: 3, PORTA: 4, VIB: 5, RETRIG: 6, OFFSET: 7, VOLDN: 8, DROP: 9 };
const ev = (note = 0, ins = 0, vol = 0, fx = 0, par = 0) => [note, (ins << 4) | vol, (fx << 4) | par];
const EMPTY = () => Array.from({ length: 16 }, () => ev());

const NOTE = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
function midi(s) {
  const m = s.match(/^([A-G])(#|b)?(\d)$/);
  if (!m) throw new Error('bad note ' + s);
  return NOTE[m[1]] + (m[2] === '#' ? 1 : m[2] === 'b' ? -1 : 0) + 12 * (Number(m[3]) + 1);
}

// ---- stream tables: pads and bass notes, numbered as the song first uses them
const pads = [], padIx = new Map();
function padId(root, minor, variant) {
  const k = `${root}${minor ? 'm' : 'M'}${variant}`;
  if (!padIx.has(k)) { padIx.set(k, pads.length); pads.push({ root, minor, variant, k }); }
  return padIx.get(k);
}
const basses = [], bassIx = new Map();
function bassId(m) {
  if (!bassIx.has(m)) { bassIx.set(m, basses.length); basses.push(m); }
  return bassIx.get(m);
}

// chords: bass root, pad root
const CH = {
  Dm: { b: 38, p: 62, m: true }, Bb: { b: 34, p: 58, m: false }, F: { b: 41, p: 53, m: false },
  C: { b: 36, p: 60, m: false },
};

// ---- drums: ks for the stream (k kick, s snare), hh for Paula (h hat, t soft hat, o open hat,
// x shaker, c crack); a snare gets the crack on Paula unless hh has something else there
function drums(ks, hh) {
  if (ks.length !== 16 || hh.length !== 16) throw new Error('drum bar needs 16 steps');
  const d = EMPTY(), h = EMPTY();
  [...ks].forEach((c, i) => { if (c === 'k') d[i] = ev(1); if (c === 's') d[i] = ev(2); });
  [...hh].forEach((c, i) => {
    switch (c) {
      case 'h': h[i] = ev(60, I.HAT, (i & 3) === 2 ? 15 : 11); break;
      case 't': h[i] = ev(60, I.HAT, 8); break;
      case 'o': h[i] = ev(60, I.OHAT, 11); break;
      case 'x': h[i] = ev(60, I.SHK, (i & 1) ? 9 : 6); break;
      case 'c': h[i] = ev(60, I.CRK, 13); break;
      case '.': if (ks[i] === 's') h[i] = ev(60, I.CRK, 13); break;
    }
  });
  return { d, h };
}
const D = {
  none: ['................', '................'],
  shaker: ['................', '.x.x.x.x.x.x.x.x'],
  hats: ['................', 'xxtxxxtxxxtxxxtx'],
  four: ['k...k...k...k...', 'x.h.x.h.x.h.x.h.'],
  drop: ['k...k...k.k.ssss', 'x.h.x.h.x.h.....'],
  beat: ['k...s...k...s...', 'x.h.x.hoxth.x.ho'],
  beat2: ['k...s...k.k.s...', 'x.h.x.hoxth.x.hx'],
  fill: ['k...s...k.s.ssss', 'x.h.x.hox.h.....'],
  brk: ['................', 'h.x.h.x.h.x.h.xo'],
  brk4: ['............k.kk', 'h.x.h.x.h.x.h...'],
  heart: ['k.......k.......', '................'],
  half: ['k.......s.......', 'x.h.x.h.x.h.x.ho'],
  half2: ['k......ks.....k.', 'x.h.x.h.x.h.x.ho'],
  stop: ['k...s...........', 'x.h.x.h.........'],
  busy: ['k...s...k...s...', 'hhhohhhohhhohhho'],
  busy2: ['k...s...k..ks...', 'hhhohhhohhhohhxo'],
  build: ['k...k...k.k.kkkk', 'x.x.x.x.xxxxxxxx'],
};
const DR = (n) => drums(...D[n]);

// ---- bass (stream): each note is a pre-rendered pitch; a new note cuts the last
function bass(root, style) {
  const p = EMPTY();
  const n = (i, d) => { p[i] = ev(bassId(root + d) + 1); };
  if (style === 'long') { n(0, 0); n(8, 0); }
  if (style === 'groove') { n(0, 0); n(3, 0); n(6, 12); n(8, 0); n(11, 0); n(14, 7); }
  if (style === 'pulse') { n(0, 0); n(8, 0); }
  if (style === 'roll') { n(0, 0); n(2, 0); n(4, 12); n(6, 0); n(8, 0); n(10, 0); n(12, 12); n(14, 7); }
  if (style === 'off') { n(2, 0); n(6, 0); n(10, 0); n(14, 0); }
  return p;
}
const B = (c, style) => bass(CH[c].b, style);
const BCUT = () => { const p = EMPTY(); p[0] = ev(0xff); return p; };

// ---- pads (stream): one chord a bar; the volume nibble is the stream's volume
function pad(chord, variant, vol = 15) {
  const c = CH[chord], p = EMPTY();
  p[0] = ev(padId(c.p, c.m, variant) + 1, 0, vol);
  return p;
}
function padAt(root, variant, vol = 15) { const p = EMPTY(); p[0] = ev(padId(root, true, variant) + 1, 0, vol); return p; }
function padFade(chord, from) {           // the stream fades over the bar
  const p = pad(chord, 'W', from);
  for (let i = 2; i < 16; i += 2) p[i] = ev(0xfe, 0, Math.max(0, from - (i >> 1) * 2));
  return p;
}

// ---- lead (Paula 3): 16 tokens: note (a pluck that fades), '.' let it fade on, 'x' cut, 'B' +
// note: the glass bell, note + 'm' or 'M': a held minor or major chip arpeggio, '-' hold it
function lead(str, vol = 13, decay = 1) {
  const t = str.trim().split(/\s+/);
  if (t.length !== 16) throw new Error('bar needs 16 tokens: ' + str);
  const p = EMPTY();
  let mode = 'none', arp = 0;
  t.forEach((s, i) => {
    if (s === '.') { if (mode === 'pluck') p[i] = ev(0, 0, 0, FX.VOLDN, decay); return; }
    if (s === '-') { if (mode === 'arp') p[i] = ev(0, 0, 0, FX.ARP, arp); return; }
    if (s === 'x') { p[i] = ev(0xff); mode = 'none'; return; }
    if (s[0] === 'B') { p[i] = ev(midi(s.slice(1)), I.BELL, 12); mode = 'none'; return; }
    const m = s.match(/^([A-G][#b]?\d)([mM]?)$/);
    if (!m) throw new Error('bad token ' + s);
    if (m[2]) { arp = m[2] === 'm' ? 0 : 1; p[i] = ev(midi(m[1]), I.PLUCK, vol - 2, FX.ARP, arp); mode = 'arp'; return; }
    p[i] = ev(midi(m[1]), I.PLUCK, vol, FX.VOLDN, decay); mode = 'pluck';
  });
  return p;
}
const REST = () => EMPTY();
function riser(vol = 12) {              // noise rising in pitch and volume over a bar
  const p = EMPTY();
  for (let i = 0; i < 16; i++) p[i] = ev(0, 0, 0, FX.UP, 3);
  p[0] = ev(48, I.NOISE, 3, FX.UP, 3);
  p[6] = ev(0xfe, I.NOISE, Math.min(15, vol - 5), FX.UP, 4);
  p[11] = ev(0xfe, I.NOISE, vol, FX.UP, 6);
  p[15] = ev(0xff);
  return p;
}

// ---- phrases over Dm Bb F C
const PROG = ['Dm', 'Bb', 'F', 'C'];
const INTRO = [
  'D5 . . . . . A5 . . . . . F5 . . .',
  'D5 . . . . . F5 . . . . . A#4 . . .',
  'C5 . . . . . F5 . . . . . A5 . . .',
  'E5 . . . . . G5 . . . . . C6 . . .',
];
const THEME = [
  'D5 . . F5 . . A5 . . . G5 . F5 . E5 .',
  'D5 . . . . . F5 . . . D5 . C5 . . .',
  'C5 . . F5 . . A5 . . . C6 . A5 . G5 .',
  'E5 . . . . . G5 . . . E5 . D5 . . .',
];
const THEME2 = [
  'A5 . . . G5 . F5 . . . E5 . F5 . A5 .',
  'D6 . . . . . C6 . . . A#5 . A5 . . .',
  'C6 . . . A5 . F5 . . . G5 . A5 . . .',
  'G5 . . . . . E5 . . . C5 . . . . .',
];
const ARPS = [
  'D5m - - - - - - - A4m - - - - - - -',
  'A#4M - - - - - - - F4M - - - - - - -',
  'F5M - - - - - - - C5M - - - - - - -',
  'C5M - - - - - - - G4M - - - - - - -',
];
const BREAK = [
  'BE6 . . . . . . . . . . . . . . .',
  '. . . . . . . . BA5 . . . . . . .',
  'BC6 . . . . . . . . . . . . . . .',
  '. . . . . . . . BE6 . . . . . . .',
];

// ---- the endless ascent: six minor chords a whole tone apart (D E F# G# A# C); each bar's
// arpeggio climbs, and after six bars the cycle is back on D
const ASC = [50, 52, 54, 56, 58, 60];
function ascent(k, vol = 12) {
  const r = ASC[k % 6], p = EMPTY(), steps = [12, 15, 19, 24, 15, 19, 24, 27];
  steps.forEach((d, j) => {
    p[j * 2] = ev(r + d, I.PLUCK, vol - (j === 0 ? 0 : 2), FX.VOLDN, 2);
    p[j * 2 + 1] = ev(0, 0, 0, FX.VOLDN, 2);
  });
  return p;
}

// ---- arrangement
const bars = [];   // each: [hats, drums, bass, pad, lead]
const add = (dr, b, c, l) => bars.push([dr.h, dr.d, b, c, l]);

// 0-7 logo: plain pads and the pluck; shaker at 2, hats and kick at 4, the drop at 7
for (let i = 0; i < 8; i++) {
  const c = PROG[i & 3];
  const d = i < 2 ? DR('none') : i < 4 ? DR('shaker') : i === 7 ? DR('drop') : DR('four');
  add(d, i < 4 ? REST() : B(c, 'long'), pad(c, 'W', i < 2 ? 11 : 13),
    i < 4 ? lead(INTRO[i & 3], 11) : lead(THEME[i & 3], 12));
}
// 8-15 tribar: the groove, pumping pads, the theme
for (let i = 0; i < 8; i++) {
  const c = PROG[i & 3];
  const d = i === 7 ? DR('fill') : DR(i & 1 ? 'beat2' : 'beat');
  add(d, B(c, 'groove'), pad(c, 'P'), lead(i < 4 ? THEME[i & 3] : THEME2[i & 3], 13));
}
// 16-19 the break: plain pads, shaker and hats, long bass, glass bells and their echoes
for (let i = 0; i < 4; i++) {
  const c = PROG[i & 3];
  add(DR(i === 3 ? 'brk4' : 'brk'), B(c, 'long'), pad(c, 'W', 14), lead(BREAK[i], 12));
}
// 20-23 back together; a riser into the stairs
for (let i = 0; i < 4; i++) {
  const c = PROG[i & 3];
  add(DR(i === 3 ? 'stop' : i & 1 ? 'beat2' : 'beat'), B(c, 'groove'), pad(c, 'P'),
    i === 3 ? riser(12) : lead(THEME2[i & 3], 13));
}
// 24-39 stairs: 24-25 the steps rise (heartbeat), 26-37 the climbers (half time), 38 stop, 39 the
// steps fall (a build)
for (let i = 0; i < 16; i++) {
  const r = ASC[i % 6];
  const d = i < 2 ? DR('heart') : i === 14 ? DR('stop') : i === 15 ? DR('build') : DR(i & 1 ? 'half2' : 'half');
  const bs = i === 15 ? bass(r - 12, 'pulse') : bass(r - 12, i < 2 ? 'long' : 'pulse');
  add(d, bs, padAt(r, 'W', i < 2 ? 12 : 15), i === 15 ? riser(13) : ascent(i, i < 2 ? 10 : 12));
}
// 40-55 zoom: driving: busy hats, rolling bass, chip arpeggios, then the theme
for (let i = 0; i < 16; i++) {
  const c = PROG[i & 3];
  const d = i === 7 ? DR('fill') : i === 15 ? DR('stop') : DR(i & 1 ? 'busy2' : 'busy');
  const l = i === 15 ? riser(12) : i < 8 ? lead(ARPS[i & 3], 13) : lead(i < 12 ? THEME[i & 3] : THEME2[i & 3], 13);
  add(d, B(c, i < 8 ? 'roll' : 'off'), pad(c, 'P'), l);
}
// 56-63 end: the theme under the credits, the drums thin out, the stream fades over the last bar
for (let i = 0; i < 8; i++) {
  const c = PROG[i & 3];
  const d = i < 4 ? DR(i & 1 ? 'half2' : 'half') : i < 6 ? DR('hats') : i === 6 ? DR('shaker') : DR('none');
  const bs = i < 7 ? B(c, 'long') : BCUT();
  const pd = i === 7 ? padFade(c, 13) : pad(c, i < 4 ? 'P' : 'W', 14);
  const l = i < 4 ? lead(THEME[i & 3], 12) : i < 7 ? lead(INTRO[i & 3], 10) : lead('BD6 . . . . . . . . . . . . . . .', 10);
  add(d, bs, pd, l);
}

if (bars.length !== 64) throw new Error('the song must be 64 bars, not ' + bars.length);

// ---- the synth's render plan: each sound in the order the song first needs it
// kinds: 0 tables, 1 Paula instrument, 2 pad, 3 bass note, 4 stream drum (0 kick, 1 snare)
const first = new Map();
const need = (k, row) => { if (!first.has(k) || first.get(k) > row) first.set(k, row); };
bars.forEach((b, bar) => b.forEach((p, c) => p.forEach((e, r) => {
  const row = bar * 16 + r, note = e[0], ins = e[1] >> 4;
  if (c === 0 || c === 4) { if (note && note < 0xfe && ins) need(`1:${ins}`, row); if (note === 0xfe && ins) need(`1:${ins}`, row); }
  if (c === 1 && note) need(`4:${note - 1}`, row);
  if (c === 2 && note && note < 0xfe) need(`3:${note - 1}`, row);
  if (c === 3 && note && note < 0xfe) need(`2:${note - 1}`, row);
})));
const plan = [[0, 0, -1], ...[...first].map(([k, row]) => { const [a, b] = k.split(':').map(Number); return [a, b, row]; })];
// the plan is ordered by need; Paula's pluck before pads at the same row (it is small)
plan.sort((x, y) => x[2] - y[2] || (x[0] === 1 ? -1 : 0) - (y[0] === 1 ? -1 : 0));
const PRE = plan.filter(p => p[2] < 5 * 16).length;   // rendered before the music starts: bars 0-4
// (the tribar movie loads right after the start, while the synth waits)

// ---- pad and bass parameters
const padRows = pads.map(p => {
  const iv = p.minor ? [0, 3, 7, 10, 14] : [0, 4, 7, 11, 14];
  const voices = iv.map(d => {
    // a whole number of cycles in the beat, so the loop closes: n on the left, n + 1 on the right
    // (they straddle the pitch: the two sides beat against each other, a wide chorus)
    const f = hz(p.root + d), n = Math.floor(f * PADL / RS);
    const tab = f < 233 ? 0 : f < 466 ? 1 : 2;          // saw with 24, 12 or 6 harmonics: below 5.6 kHz
    return [Math.round(n * 2 ** 27 / PADL), Math.round((n + 1) * 2 ** 27 / PADL), tab];
  });
  const arp = (p.minor ? [12, 15, 19, 24] : [12, 16, 19, 24]).map(d => inc27(hz(p.root + d)));
  return { voices, arp, P: p.variant === 'P' ? 1 : 0, base: p.root * 2 + (p.minor ? 1 : 0) };
});
// chords that have both variants share one rendered base: give them a cache slot (4 at most)
const slotOf = new Map();
for (const r of padRows) {
  const both = padRows.filter(q => q.base === r.base).length > 1;
  r.slot = both ? (slotOf.has(r.base) ? slotOf.get(r.base) : (slotOf.set(r.base, slotOf.size), slotOf.size - 1)) : 255;
}
if (slotOf.size > 4) throw new Error('more than 4 shared pad bases');

// ---- dedupe the patterns and write
const pats = [], index = new Map();
const order = [[], [], [], [], []];
for (const b of bars) b.forEach((p, c) => {
  const k = JSON.stringify(p);
  if (!index.has(k)) { index.set(k, pats.length); pats.push(p); }
  order[c].push(index.get(k));
});
if (pats.length > 255) throw new Error('too many patterns');
let h = `// generated by song/song.mjs: ${bars.length} bars, ${pats.length} patterns, ${pads.length} pads, ${basses.length} bass notes\n#pragma once\n`;
h += `// the data is defined where SONG_DATA is defined (player.c), declared everywhere else\n`;
h += `#define SONG_BARS ${bars.length}\n#define NPAT ${pats.length}\n#define NPAD ${pads.length}\n#define NBASS ${basses.length}\n#define NPLAN ${plan.length}\n#define PLAN_PRE ${PRE}\n`;
h += `// pads: phase steps (one table cycle is 2^27) left and right, and table (0: 24, 1: 12, 2: 6 harmonics) per voice\n`;
h += `typedef struct { u32 inc[5][2]; u8 tab[5]; u8 pumped, slot; u32 arp[4]; } PadDef;\n`;
h += `extern const u8 song_order[5][SONG_BARS];\nextern const u8 song_pat[NPAT][16][3];\nextern const PadDef pad_def[NPAD];\n`;
h += `extern const u32 bass_def[NBASS][2];\nextern const u16 synth_plan[NPLAN][3];\n#ifdef SONG_DATA\n`;
h += `const u8 song_order[5][SONG_BARS] = {\n${order.map(o => '  {' + o.join(',') + '}').join(',\n')}\n};\n`;
h += `const u8 song_pat[NPAT][16][3] = {\n${pats.map(p => '  {' + p.map(e => `{${e.join(',')}}`).join(',') + '}').join(',\n')}\n};\n`;
h += `const PadDef pad_def[NPAD] = {\n${padRows.map((r, i) => `  {{${r.voices.map(v => `{${v[0]},${v[1]}}`).join(',')}}, {${r.voices.map(v => v[2]).join(',')}}, ${r.P}, ${r.slot}, {${r.arp.join(',')}}}, // ${pads[i].k}`).join('\n')}\n};\n`;
h += `// bass notes: phase steps of the bright saw and of the soft one (3 cents apart: a slow beat)\n`;
h += `const u32 bass_def[NBASS][2] = {\n${basses.map(m => `  {${inc27(hz(m))}, ${inc27(hz(m) * 1.0019)}}, // ${m}`).join('\n')}\n};\n`;
h += `// render plan: kind (0 tables, 1 Paula instrument, 2 pad, 3 bass, 4 stream drum), index, frame needed\n`;
h += `const u16 synth_plan[NPLAN][3] = {\n${plan.map(p => `  {${p[0]}, ${p[1]}, ${p[2] < 0 ? 0 : p[2] * 6}}`).join(',\n')}\n};\n#endif\n`;
const here = dirname(fileURLToPath(import.meta.url));
writeFileSync(join(here, '../src/song.h'), h);
console.log(`song.h: ${bars.length} bars, ${pats.length} patterns, ${pads.length} pads, ${basses.length} bass notes, ` +
  `plan ${plan.length} (${PRE} before the start), ${(bars.length * 16 * 6 / 50).toFixed(1)} s`);
console.log('plan:', plan.map(p => `${['T', 'I', 'P', 'B', 'D'][p[0]]}${p[1]}@${p[2] < 0 ? 0 : p[2] >> 4}`).join(' '));
