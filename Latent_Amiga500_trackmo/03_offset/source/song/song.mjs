// OFFSET song "Four Passes": A major, swung funk, 76 bars of 16 rows (rows alternate 7 and 6 frames).
//
// Tracks (one slot a row; null = nothing happens, an effect keeps running):
//   lead   Paula 3 (left): mallet, synth brass, clav, whistle.  Its echo (stream, right) is the same
//          events three rows later.
//   top    Paula 2 (right): hats, shaker, tambourine, ride, bell, glockenspiel, riser.
//   bass   stream, centre, resampled (free pitch, 16 volumes)
//   kick   stream slot: kick1 kick2 tomHi tomLo thud      snare  stream slot: snare1 snare2 clap rim clank
//   aux    stream slot: crash revCrash hiss impact
//   pad    stream pad (stereo loop of one beat), events only on rows 0, 4, 8, 12
//   keys   stream stab {chord, side L|R}
// Paula / bass event: { note (midi, 0 = effect only, 0xff = cut), ins, per, vol (0..64), fx, par }.
import { writeFileSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { paulaFor, hz } from './synth.mjs';

export const BARS = 76, ROWS = BARS * 16, FRAMES = BARS * 104;
export const rowStartFrame = row => (row >> 4) * 104 + ((row & 15) >> 1) * 13 + ((row & 1) ? 7 : 0);
export const rowFrames = row => ((row & 1) ? 6 : 7);
// effects of the replayer (each runs from the second frame of the row until the next event)
export const FX = { NONE: 0, SLIDE_UP: 2, SLIDE_DN: 3, PORTA: 4, VIB: 5, VOLDN: 8, VOLUP: 10 };

export const SECTIONS = [
  ['makeready', 0, 8], ['verse', 8, 16], ['break', 16, 20], ['build', 20, 24], ['chorus1', 24, 36],
  ['bridge', 36, 48], ['chorus2', 48, 60], ['outro', 60, 72], ['tail', 72, 76],
];
const sectionOf = bar => SECTIONS.find(s => bar >= s[1] && bar < s[2])[0];

// ------------------------------------------------------------ chords
// pcs: pad pitch classes (the bank places each in the octave where the loop tunes best);
// keys: stab voicing; bass: root (midi)
export const CHORDS = {
  Dmaj7: { pcs: [2, 6, 9, 1], keys: [62, 66, 69, 73], bass: 38 },
  'C#m7': { pcs: [1, 4, 8, 11], keys: [61, 64, 68, 71], bass: 37 },
  Bm7: { pcs: [11, 2, 6, 9], keys: [59, 62, 66, 69], bass: 35 },
  E9sus: { pcs: [4, 9, 11, 2, 6], keys: [64, 69, 71, 74, 78], bass: 40 },
  E: { pcs: [4, 8, 11, 4], keys: [64, 68, 71, 76], bass: 40 },
  'F#m7': { pcs: [6, 9, 1, 4], keys: [66, 69, 73, 76], bass: 42 },
  Aadd9: { pcs: [9, 1, 4, 11], keys: [69, 71, 73, 76], bass: 33 },
  Fmaj7: { pcs: [5, 9, 0, 4], keys: [65, 69, 72, 76], bass: 41 },
  G6: { pcs: [7, 11, 2, 4], keys: [67, 71, 74, 76], bass: 43 },
};
const VERSE = ['Dmaj7', 'C#m7', 'Bm7', 'E9sus'];
const CHOR = ['F#m7', 'Dmaj7', 'Aadd9', 'E'];
const BRID = ['Fmaj7', 'Fmaj7', 'G6', 'G6'];
const chordOfBar = [];
for (let b = 0; b < BARS; b++) {
  let c = null;
  if (b >= 2 && b < 8) c = ['Dmaj7', 'C#m7', 'Bm7', 'E9sus', 'Bm7', 'E9sus'][b - 2];
  else if (b >= 8 && b < 20) c = VERSE[b & 3];
  else if (b >= 20 && b < 24) c = ['Bm7', 'C#m7', 'Dmaj7', 'E'][b - 20];
  else if (b >= 24 && b < 36) c = CHOR[b & 3];
  else if (b >= 36 && b < 48) c = b === 47 ? 'E' : BRID[b & 3];
  else if (b >= 48 && b < 60) c = CHOR[b & 3];
  else if (b >= 60 && b < 68) c = VERSE[b & 3];
  else if (b >= 68 && b < 72) c = ['Dmaj7', 'E', 'Aadd9', 'Aadd9'][b - 68];
  chordOfBar.push(c);
}

// ------------------------------------------------------------ track helpers
export const GAIN = { brass: 0.66, mallet: 0.95, clav: 0.85, whistle: 0.28, hat_c: 3.1, hat_o: 2.8, shaker: 3.2, tamb: 3.4, ride: 3.4, glock: 1.4, bell: 1.4, riser: 0.9 };
const T = n => Array.from({ length: n }, () => null);
export function buildSong() {
  const tr = { lead: T(ROWS + 8), top: T(ROWS + 8), bass: T(ROWS + 8), kick: T(ROWS + 8), snare: T(ROWS + 8), aux: T(ROWS + 8),
    pad: T(ROWS + 8), keys: T(ROWS + 8) };
  const put = (t, row, e) => { if (row >= 0 && row < ROWS) tr[t][row] = e; };
  const putNew = (t, row, e) => { if (row >= 0 && row < ROWS && !tr[t][row]) tr[t][row] = e; };
  const B = (bar, r) => bar * 16 + r;

  // a Paula or bass note. len in rows; o.fx/par run after the trigger; o.end: 'cut' | par of a decay
  function note(t, row, name, midi, vol, len, o = {}) {
    let per = 0, key = name;
    if (t !== 'bass') ({ key, period: per } = paulaFor(name, midi));
    if (GAIN[name]) vol = Math.min(64, Math.round(vol * GAIN[name]));
    const e = { note: midi, ins: key, per, vol, fx: o.fx || 0, par: o.par || 0 };
    put(t, row, e);
    if (o.vib) putNew(t, row + o.vib[0], { note: 0, fx: FX.VIB, par: o.vib[1] });
    if (len) {
      if (o.end > 0) putNew(t, Math.round(row + len), { note: 0, fx: FX.VOLDN, par: o.end });
      else putNew(t, Math.round(row + len), { note: 0xff });
    }
  }
  const hit = (t, row, slot) => put(t, row, { slot });
  const cut = (t, row) => put(t, row, { note: 0xff });
  const mallet = (row, m, len = 2, vol = 46) => note('lead', row, 'mallet', m, vol, 0, { fx: FX.VOLDN, par: 3 });

  // ---------------------------------------------------------- pads
  for (let b = 0; b < BARS; b++) {
    const c = chordOfBar[b], sec = sectionOf(b);
    if (!c) continue;
    let kind = 'dv';                                  // d = ducked, p = plain; v = verse tone, c = chorus tone
    if (b < 8 || (b >= 16 && b < 20) || (b >= 64 && b < 72)) kind = 'pv';
    if (sec === 'chorus1' || sec === 'chorus2' || sec === 'bridge' || b === 23) kind = 'dc';
    if (b === 23) kind = 'dc';
    if (b >= 68) kind = 'pv';
    put('pad', B(b, 0), { pad: `${c}:${kind}` });
    if (b === 47) { put('pad', B(b, 12), { pad: null }); }
  }

  // ---------------------------------------------------------- drums (stream slots) and top (Paula 2)
  const hatVol = [36, 14, 26, 14, 34, 16, 28, 16, 36, 14, 26, 16, 34, 16, 30, 18];
  const hats = (b, vols, skipRows = [], open = []) => {
    for (let r = 0; r < 16; r++) {
      if (skipRows.includes(r) || tr.top[B(b, r)]) continue;
      if (open.includes(r)) note('top', B(b, r), 'hat_o', 60, Math.min(64, vols[r] + 8), 0);
      else note('top', B(b, r), 'hat_c', 60, vols[r], 0);
    }
  };
  const kickRows = (b, rows, slot = 'kick1') => rows.forEach(r => hit('kick', B(b, r), slot));

  // 0-1: press loop
  for (let b = 0; b < 2; b++) {
    hit('kick', B(b, 0), 'thud'); hit('kick', B(b, 8), 'thud');
    hit('snare', B(b, 4), 'clank'); hit('snare', B(b, 12), 'clank');
    hit('aux', B(b, 2), 'hiss'); hit('aux', B(b, 10), 'hiss');
  }
  // 2-4: pad (bar 2) and bass (3), keys (4) join; press loop continues thinly
  for (let b = 2; b < 5; b++) { hit('kick', B(b, 0), 'thud'); hit('snare', B(b, 12), 'clank'); if (b < 4) hit('aux', B(b, 10), 'hiss'); }
  // 5-7: drums
  for (let b = 5; b < 8; b++) {
    kickRows(b, [0, 7, 10]); [4, 12].forEach(r => hit('snare', B(b, r), 'snare1'));
    hats(b, hatVol.map(v => v - 8), [], b === 7 ? [] : [14]);
  }
  hit('aux', B(5, 0), 'impact');
  // bars 6 and 7: snare fill
  [8, 10, 12, 13, 14, 15].forEach(r => hit('snare', B(7, r), 'snare1'));
  [9, 11].forEach(r => hit('snare', B(6, r), 'rim')); hit('snare', B(6, 15), 'rim');
  hit('aux', B(7, 6), 'revCrash');
  // 8-15 verse
  for (let b = 8; b < 16; b++) {
    kickRows(b, [0, 7, 10]); if (b & 1) hit('kick', B(b, 14), 'kick2');
    [4, 12].forEach(r => hit('snare', B(b, r), 'snare1'));
    hit('snare', B(b, 9), 'rim'); if (b & 1) hit('snare', B(b, 15), 'rim');
    hats(b, hatVol, [], (b & 1) ? [14] : [6, 14]);
  }
  hit('aux', B(8, 0), 'crash');
  // verse fill on 15
  [8, 10, 12, 13, 14, 15].forEach(r => { hit('snare', B(15, r), 'snare1'); });
  hit('kick', B(15, 6), 'tomHi'); hit('kick', B(15, 10), 'tomLo');
  // 16-19 break: half time, no kick; shaker and soft hats
  for (let b = 16; b < 20; b++) {
    hit('snare', B(b, 8), 'snare2'); hit('snare', B(b, 4), 'rim'); hit('snare', B(b, 12), 'rim');
    for (let r = 0; r < 16; r += 2) note('top', B(b, r), r % 4 === 2 ? 'hat_c' : 'shaker', 60, r % 4 === 2 ? 22 : 22, 0);
  }
  hit('kick', B(19, 12), 'kick2'); hit('kick', B(19, 14), 'kick2');
  // 20-23 build: 16th hats growing, toms, snare roll, riser, reverse crash
  for (let b = 20; b < 24; b++) {
    kickRows(b, b === 20 ? [0, 8] : [0, 4, 8, 12]);
    [4, 12].forEach(r => b < 23 && hit('snare', B(b, r), 'snare1'));
    if (b < 23) hats(b, hatVol.map(v => Math.min(60, v + 8 + (b - 20) * 6)), [], b === 22 ? [14] : []);
  }
  hit('kick', B(22, 12), 'tomHi'); hit('kick', B(22, 14), 'tomLo'); hit('kick', B(22, 15), 'tomLo');
  hit('kick', B(23, 0), 'kick1'); hit('kick', B(23, 4), 'tomHi'); hit('kick', B(23, 6), 'tomHi'); hit('kick', B(23, 8), 'tomLo'); hit('kick', B(23, 10), 'tomLo'); hit('kick', B(23, 12), 'kick1');
  [8, 10, 12, 13, 14, 15].forEach(r => hit('snare', B(23, r), 'snare1'));
  hit('aux', B(23, 10), 'revCrash');
  note('top', B(23, 0), 'riser', 60, 6, 0, { fx: FX.VOLUP, par: 1 });
  put('top', B(23, 8), { note: 0, fx: FX.SLIDE_UP, par: 1 });
  put('top', B(23, 15), { note: 0xff });
  hit('aux', B(24, 0), 'crash');
  // 24-36 chorus: driving
  const chorusDrums = (b, pass) => {
    const kr = (b & 3) === 3 ? [0, 6, 8, 10, 14] : [0, 6, 8, 11];
    kickRows(b, kr, 'kick1'); if ((b & 3) === 3) hit('kick', B(b, 14), 'kick2');
    [4, 12].forEach(r => hit('snare', B(b, r), pass ? (r === 12 ? 'clap' : 'snare2') : 'snare1'));
    if ((b & 3) === 3) [13, 15].forEach(r => hit('snare', B(b, r), 'rim'));
    for (let r = 0; r < 16; r++) {
      if (r === 4 || r === 12) note('top', B(b, r), 'tamb', 60, 38, 0);
      else if (r % 2 === 0) note('top', B(b, r), pass === 2 && (b & 3) < 3 ? 'hat_o' : 'ride', 60, r % 4 === 0 ? 32 : 24, 0);
      else if (r % 4 === 3) note('top', B(b, r), 'hat_c', 60, 22, 0);
    }
  };
  for (let b = 24; b < 36; b++) chorusDrums(b, 0);
  // bridge: kick every beat, snare on 2 and 4, soft shaker, press bell (the clank stays in the intro and tail)
  for (let b = 36; b < 48; b++) {
    kickRows(b, [0, 4, 8, 12]); [4, 12].forEach(r => hit('snare', B(b, r), 'snare2'));
    if (b !== 47) {
      for (let r = 0; r < 16; r += 1) if (r % 2 === 0 || r % 4 === 3) note('top', B(b, r), 'shaker', 60, r % 4 === 0 ? 24 : 14, 0);
      if ((b & 3) === 0) note('top', B(b, 0), 'bell', 81, 34, 0, { fx: FX.VOLDN, par: 2 });
    }
    if ((b & 3) === 3) { hit('snare', B(b, 15), 'rim'); hit('kick', B(b, 14), 'kick2'); }
  }
  hit('aux', B(36, 0), 'impact');
  [43, 47].forEach(b => { [8, 10, 12, 13, 14, 15].forEach(r => b === 43 && hit('snare', B(b, r), 'snare1')); });
  hit('aux', B(43, 8), 'revCrash');
  // 47: the stop on beat 4
  for (let r = 12; r < 16; r++) { tr.kick[B(47, r)] = null; tr.snare[B(47, r)] = null; tr.top[B(47, r)] = null; }
  hit('kick', B(47, 11), 'tomLo'); hit('aux', B(47, 12), 'impact'); cut('top', B(47, 12));
  // 48-60 final chorus
  for (let b = 48; b < 60; b++) chorusDrums(b, 2);
  hit('aux', B(48, 0), 'crash'); hit('aux', B(52, 0), 'crash'); hit('aux', B(56, 0), 'crash');
  hit('aux', B(51, 8), 'revCrash'); hit('aux', B(55, 8), 'revCrash'); hit('aux', B(59, 8), 'revCrash');
  [8, 10, 12, 13, 14, 15].forEach(r => hit('snare', B(59, r), 'snare2')); hit('kick', B(59, 12), 'tomHi'); hit('kick', B(59, 14), 'tomLo');
  // 60-72 outro: drums thin out
  for (let b = 60; b < 72; b++) {
    if (b < 64) { kickRows(b, [0, 7, 10]); for (let r = 0; r < 16; r += 2) note('top', B(b, r), r % 4 ? 'hat_c' : 'shaker', 60, 22, 0); hit('snare', B(b, 12), 'rim'); }
    else if (b < 68) { kickRows(b, [0, 8]); for (let r = 0; r < 16; r += 4) note('top', B(b, r), 'shaker', 60, 22, 0); }
    else if (b < 70) { hit('kick', B(b, 0), 'thud'); }
  }
  hit('aux', B(60, 0), 'crash'); hit('aux', B(68, 0), 'hiss'); hit('aux', B(71, 0), 'hiss');
  // 72-76 press loop alone, slowing
  {
    const rows = [0, 4, 8, 12, 16, 20, 24, 28, 33, 38, 44, 51, 59];
    rows.forEach((r, i) => { const row = B(72, 0) + r; if (i & 1) hit('snare', row, 'clank'); else hit('kick', row, 'thud'); if (i % 2 === 1) hit('aux', row + 2, 'hiss'); });
  }

  // ---------------------------------------------------------- bass
  const decayPar = (vol, rows) => Math.max(1, Math.round(vol / Math.max(2, rows * 6.5)));
  const bn = (row, midi, vol, rows) => note('bass', row, 'bass', midi, vol, 0, { fx: FX.VOLDN, par: decayPar(vol, rows) });
  const approach = (b) => {
    const cur = CHORDS[chordOfBar[b]].bass, nx = chordOfBar[b + 1] ? CHORDS[chordOfBar[b + 1]].bass : cur;
    return nx > cur ? nx - 1 : nx < cur ? nx + 1 : cur + 7;
  };
  const bassBar = (b, style) => {
    const c = chordOfBar[b]; if (!c) return;
    const r = CHORDS[c].bass, f = r + 7, o = r + 12, b7 = r + 10, a = approach(b);
    const w = row => B(b, row);
    if (style === 'long') { bn(w(0), r, 60, 8); bn(w(8), r, 54, 7); }
    else if (style === 'f1') { bn(w(0), r, 60, 3.5); bn(w(3), r, 34, 1); bn(w(6), o, 50, 1.4); bn(w(8), r, 58, 2.4); bn(w(11), f, 42, 1.2); bn(w(14), a, 48, 1.4); }
    else if (style === 'f2') { bn(w(0), r, 60, 2.6); bn(w(2), r, 36, 1); bn(w(5), o, 48, 1.2); bn(w(7), f, 44, 1); bn(w(8), r, 58, 3); bn(w(12), b7, 46, 1.6); bn(w(14), a, 50, 1.4); }
    else if (style === 'drive') { bn(w(0), r, 62, 2); bn(w(2), r, 44, 1); bn(w(3), o, 52, 1); bn(w(6), r, 50, 1.4); bn(w(8), r, 60, 2); bn(w(10), r, 44, 1); bn(w(11), o, 52, 1); bn(w(14), (b & 3) === 3 ? a : f, 52, 1.4); }
    else if (style === 'stac') { bn(w(0), r, 62, 1.4); bn(w(3), r, 40, .8); bn(w(4), r, 56, 1.4); bn(w(6), o, 50, 1); bn(w(8), r, 60, 1.4); bn(w(11), f, 44, 1); bn(w(12), r, 56, 1.4); bn(w(14), (b & 3) === 3 ? a : b7, 46, 1.2); }
    else if (style === 'build') { bn(w(0), r, 60, 2); bn(w(2), r, 44, 1); bn(w(4), r, 58, 2); bn(w(6), o, 50, 1); bn(w(8), r, 60, 2); bn(w(10), r, 46, 1); bn(w(12), o, 54, 1.4); bn(w(14), r, 50, 1); }
  };
  // 3-7 intro (enters on 3)
  for (let b = 3; b < 8; b++) bassBar(b, b < 5 ? 'long' : 'f1');
  for (let b = 8; b < 16; b++) bassBar(b, b & 1 ? 'f2' : 'f1');
  for (let b = 16; b < 20; b++) bassBar(b, 'long');
  for (let b = 20; b < 24; b++) bassBar(b, 'build');
  for (let b = 24; b < 36; b++) bassBar(b, 'drive');
  for (let b = 36; b < 47; b++) bassBar(b, 'stac');
  { const r = CHORDS.E.bass; bn(B(47, 0), r, 62, 1.4); bn(B(47, 3), r, 40, .8); bn(B(47, 4), r, 56, 1.4); bn(B(47, 6), r + 12, 50, 1); bn(B(47, 8), r, 60, 1.4); bn(B(47, 11), r + 7, 44, 1); cut('bass', B(47, 12)); }
  for (let b = 48; b < 60; b++) bassBar(b, 'drive');
  for (let b = 60; b < 64; b++) bassBar(b, b & 1 ? 'f2' : 'f1');
  for (let b = 64; b < 68; b++) if (b === 64) { /* bass leaves */ cut('bass', B(64, 0)); }
  // bar 3's bass enters with the pad, and plays out on the last cadence bar
  // ---------------------------------------------------------- keys
  const keyPat = {
    sparse: [[6, 'R'], [14, 'L']],
    verse: [[3, 'L'], [6, 'R'], [11, 'L'], [14, 'R']],
    chorus: [[0, 'R'], [3, 'R'], [6, 'L'], [10, 'R'], [12, 'R'], [14, 'L']],
    bridge: [[2, 'L'], [3, 'R'], [6, 'L'], [10, 'R'], [11, 'L'], [14, 'R']],
    build: [[0, 'L'], [2, 'R'], [4, 'L'], [6, 'R'], [8, 'L'], [10, 'R'], [12, 'L'], [14, 'R']],
  };
  const keysBar = (b, pat) => { const c = chordOfBar[b]; if (!c) return; for (const [r, s] of keyPat[pat]) put('keys', B(b, r), { chord: c, side: s }); };
  for (let b = 4; b < 8; b++) keysBar(b, 'sparse');
  for (let b = 8; b < 16; b++) keysBar(b, 'verse');
  for (let b = 16; b < 20; b++) if (b & 1) keysBar(b, 'sparse');
  for (let b = 20; b < 24; b++) keysBar(b, 'build');
  for (let b = 24; b < 36; b++) keysBar(b, 'chorus');
  for (let b = 36; b < 47; b++) keysBar(b, 'bridge');
  for (let b = 48; b < 60; b++) keysBar(b, 'chorus');
  for (let b = 60; b < 68; b++) keysBar(b, 'verse');
  // ---------------------------------------------------------- lead melodies
  // verse riff for the mallet: [row, midi] per bar
  const riff = [
    [[0, 78], [3, 81], [6, 85], [8, 81], [11, 78], [14, 76]],
    [[0, 76], [3, 80], [6, 76], [8, 71], [11, 73], [14, 76]],
    [[0, 74], [3, 78], [6, 81], [8, 78], [11, 74], [14, 71]],
    [[0, 71], [3, 74], [6, 78], [8, 76], [11, 74], [14, 71]],
  ];
  const riff2 = [riff[0], [[0, 76], [3, 80], [6, 83], [8, 80], [11, 76], [14, 73]], riff[2], [[0, 71], [3, 74], [6, 78], [8, 76], [10, 78], [11, 81], [12, 83], [14, 85]]];
  const playRiff = (b0, nbars, version, vol) => {
    for (let k = 0; k < nbars; k++) {
      const set = (version === 2 && ((k >> 2) & 1)) ? riff2 : riff;
      for (const [r, m] of set[k & 3]) mallet(B(b0 + k, r), m, 2, vol);
    }
  };
  // intro pickups
  [[6, 8, 74], [6, 11, 76], [6, 14, 78], [7, 0, 81], [7, 3, 78], [7, 6, 76], [7, 8, 74], [7, 10, 76], [7, 12, 78], [7, 14, 81], [7, 15, 85]]
    .forEach(([b, r, m]) => mallet(B(b, r), m, 2, 34 + (b - 6) * 6));
  // verse
  playRiff(8, 4, 1, 46);
  playRiff(12, 4, 2, 50);
  // glockenspiel answers at the ends of the phrases (replace hats there)
  const glock = (row, m, vol = 40) => note('top', row, 'glock', m, vol, 0, { fx: FX.VOLDN, par: 2 });
  for (const b of [11, 15]) {
    for (let r = 12; r < 16; r++) tr.top[B(b, r)] = null;
    glock(B(b, 12), 88); glock(B(b, 13), 85, 36); glock(B(b, 14), 83, 36); glock(B(b, 15), 81, 34);
  }
  // break: whistle previews the hook
  const whistle = (row, m, len, vol = 30) => note('lead', row, 'whistle', m, vol, len, { vib: [2, 2], end: 6 });
  whistle(B(16, 0), 73, 7); whistle(B(16, 8), 76, 7); whistle(B(17, 0), 78, 14, 30); whistle(B(18, 0), 73, 6); whistle(B(18, 6), 76, 5); whistle(B(18, 11), 81, 4.5);
  whistle(B(19, 0), 80, 4, 32); whistle(B(19, 4), 78, 4, 32); whistle(B(19, 8), 76, 4, 32); whistle(B(19, 12), 71, 4, 34);
  // build: the mallet climbs
  [[20, 0, 69], [20, 3, 73], [20, 6, 76], [20, 8, 78], [20, 11, 76], [21, 0, 73], [21, 3, 76], [21, 6, 80], [21, 8, 81], [21, 11, 80],
    [22, 0, 78], [22, 3, 81], [22, 6, 85], [22, 8, 86], [22, 11, 85], [23, 0, 88], [23, 2, 85], [23, 4, 88], [23, 6, 90], [23, 8, 93]]
    .forEach(([b, r, m]) => mallet(B(b, r), m, 2, 44 + (b - 20) * 3));
  // the hook, brass
  const brass = (row, m, len, vol, vib = 0) => note('lead', row, 'brass', m, vol, len, { vib: vib ? [2, vib] : 0, end: 8 });
  const hook = (b0, pass) => {
    const V = pass === 2 ? 58 : 54;
    brass(B(b0, 0), 73, 2.6, V); brass(B(b0, 3), 76, 2.6, V); brass(B(b0, 6), 78, 7.6, V + 2, 2); brass(B(b0, 14), 76, 1.6, V - 4);
    brass(B(b0 + 1, 0), 73, 2.6, V); brass(B(b0 + 1, 3), 69, 2.6, V); brass(B(b0 + 1, 6), 71, 9.4, V, 2);
    if (pass < 2) { brass(B(b0 + 2, 0), 73, 2.6, V); brass(B(b0 + 2, 3), 76, 2.6, V); brass(B(b0 + 2, 6), 81, 7.6, V + 4, 2); brass(B(b0 + 2, 14), 80, 1.6, V - 4); }
    else { brass(B(b0 + 2, 0), 76, 2.6, V); brass(B(b0 + 2, 3), 81, 2.6, V + 2); brass(B(b0 + 2, 6), 93, 7.6, V + 6, 3); brass(B(b0 + 2, 14), 92, 1.6, V); }
    brass(B(b0 + 3, 0), 78, 2.6, V); brass(B(b0 + 3, 3), 76, 2.6, V); brass(B(b0 + 3, 6), 71, 9.4, V, 2);
  };
  for (let p = 0; p < 3; p++) hook(24 + 4 * p, p);
  for (let p = 0; p < 3; p++) hook(48 + 4 * p, p);
  // chorus pass 2 (bars 28-31): glock doubles an octave up; pass 3 (32-35): glock doubles and
  // hats open.  Final chorus: counter-line E D C# B on the glock over bars 1 and 3 of each pass
  const glockDouble = (b0, vol) => {
    for (let k = 0; k < 4; k++) {
      const set = [[[0, 85], [3, 88], [6, 90]], [[0, 85], [3, 81], [6, 83]], [[0, 85], [3, 88], [6, 93]], [[0, 90], [3, 88], [6, 83]]][k];
      for (const [r, m] of set) {
        for (let q = 0; q < (r === 6 ? 6 : 3); q++) tr.top[B(b0 + k, r + q)] = null;
        glock(B(b0 + k, r), m, vol);
      }
    }
  };
  glockDouble(28, 42); glockDouble(32, 46);
  for (let p = 0; p < 3; p++) {
    for (const k of [1, 3]) {
      const b = 48 + 4 * p + k;
      for (let r = 0; r < 16; r++) tr.top[B(b, r)] = null;
      [[0, 88], [4, 86], [8, 85], [12, 83]].forEach(([r, m]) => glock(B(b, r), m, 44));
    }
  }
  // bridge: clav riff
  const clavRiff = [
    [[0, 69], [2, 72], [3, 76], [6, 72], [8, 77], [10, 76], [11, 72], [14, 69]],
    [[0, 72], [2, 76], [3, 77], [6, 81], [8, 77], [10, 76], [11, 72], [14, 76]],
    [[0, 71], [2, 74], [3, 76], [6, 79], [8, 74], [10, 71], [11, 76], [14, 74]],
    [[0, 79], [2, 76], [3, 74], [6, 71], [8, 74], [10, 76], [11, 79], [14, 83]],
  ];
  for (let p = 0; p < 3; p++) for (let k = 0; k < 4; k++) {
    const b = 36 + 4 * p + k;
    if (b === 47) { for (const [r, m] of [[0, 73], [2, 76], [3, 80], [6, 76], [8, 83]]) note('lead', B(b, r), 'clav', m, 52, 0, { fx: FX.VOLDN, par: 5 }); cut('lead', B(b, 12)); continue; }
    for (const [r, m] of clavRiff[k]) note('lead', B(b, r), 'clav', m + (p === 2 && k >= 2 ? 12 * (r === 14) : 0), 46 + p * 3 + (r % 4 === 0 ? 6 : 0), 0, { fx: FX.VOLDN, par: 5 });
  }
  // outro: mallet riff reprise, then the cadence
  playRiff(60, 8, 1, 40);
  [[68, 0, 78], [68, 4, 81], [68, 8, 85], [68, 12, 81], [69, 0, 80], [69, 3, 83], [69, 6, 80], [69, 8, 76], [69, 12, 71],
    [70, 0, 85], [70, 4, 81], [70, 8, 76], [70, 12, 73], [71, 0, 69]]
    .forEach(([b, r, m]) => mallet(B(b, r), m, 2, b === 71 ? 38 : 42));
  put('lead', B(71, 0), { ...tr.lead[B(71, 0)], fx: FX.VOLDN, par: 1 });
  cut('lead', B(72, 0)); put('pad', B(72, 0), { pad: null });

  // ---------------------------------------------------------- stream volume
  const sv = new Array(ROWS).fill(0);
  const lerp = (row, r0, r1, v0, v1) => v0 + (v1 - v0) * (row - r0) / (r1 - r0);
  for (let row = 0; row < ROWS; row++) {
    const b = row >> 4;
    sv[row] = b < 8 ? lerp(row, 0, 128, 40, 56) : b < 16 ? 56 : b < 20 ? 44 : b < 24 ? lerp(row, 320, 384, 48, 64) : b < 36 ? 64
      : b < 48 ? lerp(row, 576, 768, 52, 64) : b < 60 ? 64 : b < 72 ? lerp(row, 960, 1152, 56, 36) : row < 1200 ? 44 : 44 * (1215 - row) / 15;
    sv[row] = Math.round(sv[row]);
  }
  return { tr, sv, chordOfBar };
}

// ------------------------------------------------------------ cue table and sample plan
export function cueTable(song) {
  const { tr, chordOfBar } = song, cue = [];
  for (let row = 0; row < ROWS; row++) {
    const b = row >> 4, r = row & 15, c = { row, bar: b, r, frame: rowStartFrame(row) };
    if (r === 0 && SECTIONS.some(s => s[1] === b)) c.section = sectionOf(b);
    if (r === 0) c.chord = chordOfBar[b];
    const k = tr.kick[row], s = tr.snare[row], a = tr.aux[row], bs = tr.bass[row], ky = tr.keys[row], ld = tr.lead[row], tp = tr.top[row];
    if (k) c.kick = k.slot;
    if (s) c.snare = s.slot;
    if (a) c.aux = a.slot;
    if (bs && bs.note && bs.note < 0xfe) c.bass = bs.note;
    if (ky) c.key = ky.side;
    if (ld && ld.note && ld.note < 0xfe) c.melody = ld.note;
    if (tp && tp.note && tp.note < 0xfe && tp.ins !== 'hat_c' && tp.ins !== 'shaker') c.top = tp.ins;
    if (Object.keys(c).length > 4 || r === 0) cue.push(c);
  }
  return cue;
}

if (process.argv[1] && import.meta.url.endsWith(process.argv[1].split(/[\\/]/).pop())) {
  const here = dirname(fileURLToPath(import.meta.url)), out = join(here, 'out');
  mkdirSync(out, { recursive: true });
  const s = buildSong(), cue = cueTable(s);
  writeFileSync(join(out, 'cue.json'), JSON.stringify(cue));
  const ev = {};
  for (const k of Object.keys(s.tr)) ev[k] = s.tr[k].map((e, i) => e && { row: i, ...e }).filter(Boolean);
  writeFileSync(join(out, 'song.json'), JSON.stringify({ bars: BARS, rows: ROWS, chordOfBar: s.chordOfBar, streamVolume: s.sv, tracks: ev }));
  console.log('song.json, cue.json:', cue.length, 'cue rows,', Object.entries(ev).map(([k, v]) => `${k} ${v.length}`).join(', '));
}
